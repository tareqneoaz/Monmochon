"""v3 master: word-level clip gain on the narration's sharpest peaks + true-peak limiter capped at MAX_GR.

Same v1 mix (voice parts with v1 clip gains + v1 layer stems). Steps, iterated:
  1. master gain g = target - loudness; per-ms required limiter GR = true peak + g - ceiling.
  2. Where required GR > MAX_GR - MARGIN, find the region (dilated by PAD, merged across short gaps) and
     lower the NARRATION ONLY there by a flat clip gain (excess + 0.3 dB), with RAMP raised-cosine fades.
  3. Re-check voice-over-layer ratios in affected blocks; any layer short of its requirement is lowered there.
  4. Master: g + limiter (5 ms lookahead, 100 ms release), GR hard-capped at MAX_GR; verify with FFmpeg.
Every clip-gain region is logged with time, length, gain and the script sentence it falls in.

Usage: python remaster_v3.py <v1_report.json> <transcript.json> <parts_dir> <stems_prefix> <out_dir> <name>
                             <max_gr_db> <ceiling_dbtp> <target_lufs>
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import dsp  # noqa: E402
from dsp import SR, secs  # noqa: E402

T0 = time.time()
rep1_p, tr_p, parts_dir, stems_prefix, out_dir = map(Path, sys.argv[1:6])
name = sys.argv[6]
MAX_GR, CEIL, TARGET = float(sys.argv[7]), float(sys.argv[8]), float(sys.argv[9])
MARGIN, PAD, RAMP, MERGE = 0.5, 0.06, 0.02, 0.15
REQ = {"ambience": 20.0, "music": 15.0}
rep1 = json.load(open(rep1_p))
tr = json.load(open(tr_p))
sents = tr["sentences"]
CLIP = rep1["voice"]["clip_gain_db"]
G_STEM = rep1["master_iterations"][0]["gain_db"]
CH = secs(60.0)
LAYERS = ["ambience", "foley", "sfx", "music", "psychological_texture"]


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


N = sum(int(round(p["duration"] * SR)) for p in tr["timeline"]["parts"])
voice = np.zeros(N, dtype=np.float32)
k = 0
for p in tr["timeline"]["parts"]:
    want = int(round(p["duration"] * SR))
    x = dsp.read_audio(parts_dir / f"{p['part']}.wav")
    voice[k:k + want] = (np.pad(x, (0, max(0, want - len(x))))[:want] * dsp.undb(CLIP[p["part"]])).astype(np.float32)
    k += want
stems = {}
for L in LAYERS:
    s = dsp.read_audio(f"{stems_prefix}{L}.wav", mono=False)
    stems[L] = (s * dsp.undb(-G_STEM)).astype(np.float32)
    del s
log("loaded voice + stems", N / SR, "s")
vgain = np.ones(N, dtype=np.float32)          # narration clip-gain automation (the only new voice change)
lgain = {L: np.ones(N, dtype=np.float32) for L in LAYERS}


def mix(a, b):
    v = voice[a:b] * vgain[a:b]
    y = np.stack([v, v], 1).astype(np.float64)
    for L in LAYERS:
        y += stems[L][a:b] * lgain[L][a:b, None]
    return y


def gated_lufs(get):
    Ls = []
    w, h = secs(0.4), secs(0.1)
    for a in range(0, N, CH):
        b = min(N, a + CH)
        lo = max(0, a - secs(1))
        L, st = dsp.loudness_blocks(get(lo, min(N, b + secs(1.4))))
        st = st + lo
        m = (st >= a) & (st < b) & (st % h == 0) & (st + w <= N)
        Ls.append(L[m])
    L = np.concatenate(Ls)
    L = L[L > -70]
    rel = 10 * np.log10(np.mean(10 ** (L / 10))) - 10
    L = L[L > rel]
    return 10 * np.log10(np.mean(10 ** (L / 10)))


def tp_curve_ms(get):
    out = np.zeros(int(np.ceil(N / 48)))
    for a in range(0, N, CH):
        b = min(N, a + CH)
        lo, hi = max(0, a - 4800), min(N, b + 4800)
        X = np.fft.rfft(get(lo, hi), axis=0)
        Y = np.zeros(((hi - lo) * 4 // 2 + 1, 2), dtype=complex)
        Y[:X.shape[0]] = X
        up = np.abs(np.fft.irfft(Y, (hi - lo) * 4, axis=0) * 4).max(axis=1)[(a - lo) * 4:(b - lo) * 4]
        m = len(up) // 192
        blk = up[:m * 192].reshape(m, 192).max(1)
        if len(up) > m * 192:
            blk = np.append(blk, up[m * 192:].max())
        out[a // 48:a // 48 + len(blk)] = blk
    return out


def sentence_at(t):
    for s in sents:
        if s["start"] - 0.3 <= t <= s["end"] + 0.3:
            return s["sentence_id"], s["text"]
    return None, ""


regions = []
for it in range(4):
    L_now = gated_lufs(mix)
    g_db = TARGET - L_now
    peaks = tp_curve_ms(mix)
    need = dsp.db(peaks) + g_db - CEIL                     # dB of GR needed per ms
    over = need > MAX_GR - MARGIN
    log(f"pass {it}: loudness {L_now:.2f}, gain {g_db:.2f}, ms over cap {int(over.sum())}, max need {need.max():.2f}")
    if not over.any():
        break
    idx = np.flatnonzero(over)
    runs = []
    s0 = p0 = idx[0]
    for i in idx[1:]:
        if i - p0 > MERGE * 1000:
            runs.append((s0, p0))
            s0 = i
        p0 = i
    runs.append((s0, p0))
    for a_ms, b_ms in runs:
        excess = float(need[a_ms:b_ms + 1].max() - (MAX_GR - MARGIN)) + 0.3
        a = max(0, secs(a_ms / 1000 - PAD))
        b = min(N, secs((b_ms + 1) / 1000 + PAD))
        r = secs(RAMP)
        env = np.ones(b - a + 2 * r)
        env[:r] = np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        env[-r:] = np.sin(np.linspace(0, np.pi / 2, r)) ** 2
        env[:r] = 1 - env[:r]
        env[-r:] = 1 - env[-r:]
        shape = 1 - env * (1 - dsp.undb(-excess))                 # 1 outside, undb(-excess) inside
        lo = max(0, a - r)
        hi = min(N, b + r)
        vgain[lo:hi] *= shape[(lo - (a - r)):(lo - (a - r)) + (hi - lo)].astype(np.float32)
        sid, txt = sentence_at(a / SR)
        regions.append({"pass": it, "start_s": round(a / SR, 3), "len_ms": round((b - a) / SR * 1000),
                        "clip_gain_db": round(-excess, 2), "sentence_id": sid, "text": txt[:80]})

# voice-over-layer check in every affected region (+-0.5 s); lower a layer there if needed
fixes = []
for rg in regions:
    a = max(0, secs(rg["start_s"] - 0.5))
    b = min(N, secs(rg["start_s"] + rg["len_ms"] / 1000 + 0.5))
    v = voice[a:b] * vgain[a:b]
    vb, st = dsp.loudness_blocks(np.stack([v, v], 1).astype(np.float64))
    for L, req in REQ.items():
        sb, _ = dsp.loudness_blocks((stems[L][a:b] * lgain[L][a:b, None]).astype(np.float64))
        d = vb - sb
        bad = (vb > -40) & (sb > -90) & (d < req)
        if bad.any():
            cut = float((req - d[bad]).max()) + 0.5
            lgain[L][a:b] *= np.float32(dsp.undb(-cut))
            fixes.append({"layer": L, "start_s": round(a / SR, 2), "cut_db": round(cut, 2)})
log("clip-gain regions", len(regions), "layer fixes", len(fixes))


def limiter_gain_ms(peaks_ms, ceiling_db, floor_db, look=5, release_ms=100.0):
    nd = np.minimum(1.0, dsp.undb(ceiling_db) / np.maximum(peaks_ms, 1e-9))
    nd = np.maximum(nd, dsp.undb(-floor_db))
    g = nd.copy()
    for s in range(1, look + 1):
        g[:-s] = np.minimum(g[:-s], nd[s:])
    rel = np.exp(-1 / release_ms)
    out = np.empty_like(g)
    e = 1.0
    for i, v in enumerate(g):
        e = v if v < e else v + (e - v) * rel
        out[i] = e
    out = np.minimum(out, np.concatenate([[1.0], out[:-1]]))
    return np.minimum(out, np.concatenate([out[1:], [1.0]]))


def write_stream(path, get):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_s24le", str(path)], stdin=subprocess.PIPE)
    for a in range(0, N, CH):
        p.stdin.write(get(a, min(N, a + CH)).astype("<f4").tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg write failed")


def ffmeasure(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1]),
            float(re.findall(r"LRA:\s+([\d.]+) LU", o)[-1]))


out_dir.mkdir(parents=True, exist_ok=True)
final = out_dir / f"{name}.wav"
L_pre = gated_lufs(mix)
peaks0 = tp_curve_ms(mix)
g_db, ceiling, hist = TARGET - L_pre, CEIL, []
for it in range(5):
    gm = limiter_gain_ms(peaks0 * dsp.undb(g_db), ceiling, MAX_GR)
    gs = lambda a, b: np.interp(np.arange(a, b) / 48.0, np.arange(len(gm)), gm)
    write_stream(final, lambda a, b: mix(a, b) * (dsp.undb(g_db) * gs(a, b))[:, None])
    I, TP, LRA = ffmeasure(final)
    gr = -dsp.db(gm)
    hist.append({"iter": it, "gain_db": round(float(g_db), 2), "ceiling_db": round(ceiling, 2), "I": I, "TP": TP,
                 "LRA": LRA, "max_gr_db": round(float(gr.max()), 2),
                 "pct_time_gr_over_1db": round(float((gr > 1).mean() * 100), 2),
                 "pct_time_gr_over_2db": round(float((gr > 2).mean() * 100), 3)})
    log("master", hist[-1])
    ok_I, ok_TP = abs(I - TARGET) <= 0.1, TP <= -1.0
    if ok_I and ok_TP:
        break
    if not ok_TP:
        ceiling -= (TP + 1.0) + 0.1
    if not ok_I:
        g_db += TARGET - I
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-c:a", "libmp3lame", "-b:a", "192k",
                str(out_dir / f"{name}.mp3")], check=True)
I3, TP3, _ = ffmeasure(out_dir / f"{name}.mp3")
cg = np.array([r["clip_gain_db"] for r in regions]) if regions else np.zeros(1)
rep = {"source_mix": "v1 mix (cue_sheet_v3); narration word-level clip gain + capped limiter",
       "max_gr_cap_db": MAX_GR, "target_lufs": TARGET,
       "clip_gain_summary": {"regions": len(regions), "total_s": round(sum(r["len_ms"] for r in regions) / 1000, 2),
                             "min_db": round(float(cg.min()), 2), "median_db": round(float(np.median(cg)), 2)},
       "clip_gain_regions": regions, "layer_fixes": fixes, "master_iterations": hist,
       "final_wav": {"integrated_lufs": hist[-1]["I"], "true_peak_dbtp": hist[-1]["TP"], "lra_lu": hist[-1]["LRA"]},
       "final_mp3": {"integrated_lufs": I3, "true_peak_dbtp": TP3}}
(out_dir / f"{name}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
log("done", json.dumps(rep["final_wav"]), "mp3", I3, TP3, json.dumps(rep["clip_gain_summary"]))
