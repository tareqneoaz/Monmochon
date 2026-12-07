"""Full-length mix + master for নিখুঁত পাপ (Steps 6-7).

Narration: per-part clip gain + overall gain only, then (approved 2026-12-07) a transparent true-peak
limiter on the master bus. Voice timeline preserved exactly (parts back-to-back, sample-accurate).
Layers: cue gain relative to the narration (V), speech-aware ducking, silence cues (with exceptions),
cue mix automation, then per-chunk dominance automation so that during speech the voice is >= 15 dB
over music and >= 20 dB over ambience. Master: gain to -16 LUFS + true-peak limiter at -1 dBTP,
iterated against FFmpeg's own measurement of the written file.

Usage: python full_mix.py <cue_sheet.json> <transcript.json> <assets_dir> <parts_dir> <out_dir> <name>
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
cs_p, tr_p, assets, parts_dir, out_dir = map(Path, sys.argv[1:6])
name = sys.argv[6]
out_dir.mkdir(parents=True, exist_ok=True)
cs = json.load(open(cs_p, encoding="utf-8"))
tr = json.load(open(tr_p, encoding="utf-8"))
sents = tr["sentences"]
PART_LUFS = {"s1": -20.7, "s2": -22.4, "s3": -21.4, "s4": -22.4, "s5": -22.6}   # Step 0 audit (FFmpeg)
REF = float(np.median(list(PART_LUFS.values())))
CLIP = {p: round(REF - v, 2) for p, v in PART_LUFS.items()}
LAYERS = ["ambience", "foley", "sfx", "music", "psychological_texture"]
REQ = {"ambience": 21.0, "music": 16.0, "psychological_texture": 21.0, "foley": 12.0, "sfx": 12.0}
CH = secs(60.0)          # processing chunk
PADC = secs(1.0)         # context either side of a chunk


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def para(p, edge):
    ss = [s for s in sents if s["paragraph_line"] == p]
    return ss[0]["start"] if edge == "start" else ss[-1]["end"]


# ---------------------------------------------------------------- voice (format conversion + clip gain only)
parts = tr["timeline"]["parts"]
N = sum(int(round(p["duration"] * SR)) for p in parts)
voice = np.zeros(N, dtype=np.float32)
k = 0
part_bounds = []
for p in parts:
    x = dsp.read_audio(parts_dir / f"{p['part']}.wav")
    want = int(round(p["duration"] * SR))
    if abs(len(x) - want) > 2:
        raise SystemExit(f"{p['part']}: resampled length {len(x)} != {want}")
    x = np.pad(x, (0, max(0, want - len(x))))[:want]          # exact sample length: timeline cannot drift
    voice[k:k + want] = (x * dsp.undb(CLIP[p["part"]])).astype(np.float32)
    part_bounds.append((p["part"], k, k + want))
    k += want
N = k
log("voice", N / SR, "s")

# speech activity at 1 kHz control rate (20 ms RMS > -45 dBFS on the un-gained part level), smoothed
hop = secs(0.02)
nb = N // hop
rms = np.sqrt(np.mean(voice[:nb * hop].astype(np.float64).reshape(nb, hop) ** 2, axis=1))
thr = np.zeros(nb)
for pn, a, b in part_bounds:
    thr[a // hop:b // hop] = -45 + CLIP[pn]
act20 = (dsp.db(rms) > thr).astype(float)
act_ms = np.repeat(act20, 20)
env_ms = np.zeros_like(act_ms)
e = 0.0
ca, cr = np.exp(-1 / 60), np.exp(-1 / 450)      # 60 ms attack, 450 ms release (1 kHz steps)
for i, tgt in enumerate(act_ms):
    e = tgt + (e - tgt) * (ca if tgt > e else cr)
    env_ms[i] = e


def env_at(i0, n):
    t = (np.arange(n) + i0) / SR * 1000
    return np.interp(t, np.arange(len(env_ms)), env_ms)


# global voice loudness V (dual-mono stereo, gated), from block energies of every chunk
def blocks(x2):
    L, st = dsp.loudness_blocks(x2)
    return L, st


def global_blocks(get, n):
    """Block loudness on a global 100 ms grid, computed chunkwise with context."""
    out_L, out_s = [], []
    w = secs(0.4)
    h = secs(0.1)
    for a in range(0, n, CH):
        b = min(n, a + CH)
        lo = max(0, a - PADC)
        seg = get(lo, min(n, b + PADC + w))
        L, st = dsp.loudness_blocks(seg)
        st = st + lo
        m = (st >= a) & (st < b) & (st % h == 0) & (st + w <= n)
        out_L.append(L[m])
        out_s.append(st[m])
    return np.concatenate(out_L), np.concatenate(out_s)


def gated(L):
    L = L[L > -70]
    rel = 10 * np.log10(np.mean(10 ** (L / 10))) - 10
    L = L[L > rel]
    return 10 * np.log10(np.mean(10 ** (L / 10)))


def v2(a, b):
    v = voice[a:b].astype(np.float64)
    return np.stack([v, v], 1)


VB, VS = global_blocks(v2, N)
V = gated(VB)
log("V (voice LUFS, stereo dual-mono) =", round(V, 2))

# ---------------------------------------------------------------- cues -> stems
stems = {L: np.zeros((N, 2), dtype=np.float32) for L in LAYERS}
sil = [c for c in cs["cues"] if c["layer"] == "silence"]
placed, missing = [], []


def cue_shape(c, i0, n):
    """Per-cue gain: silence cues (with exceptions) and cue mix automation."""
    g = np.ones(n)
    t = (np.arange(n) + i0) / SR
    for z in sil:
        if c["id"] in z.get("except", []):
            continue
        music_free = "Music-free" in z["source_description"]
        if music_free and c["layer"] not in ("music", "psychological_texture"):
            continue
        ramp = z.get("fade_in") or 0.5
        lo = 0.0 if music_free else dsp.undb(-30)
        d = np.minimum(np.clip((t - (z["start"] - ramp)) / ramp, 0, 1), np.clip(((z["end"] + ramp) - t) / ramp, 0, 1))
        g *= 1 - d * (1 - lo)
    for au in c.get("mix_automation", []):
        a = para(au["from_paragraph"], "start")
        p04 = next(x for x in cs["cues"] if x["id"] == "P04")
        b = p04["end"]
        d = np.minimum(np.clip((t - (a - 1)) / 2, 0, 1), np.clip(((b + 2) - t) / 3, 0, 1))
        g *= dsp.undb(au["gain_db"] * d)
    return g


for c in cs["cues"]:
    if c["layer"] == "silence":
        continue
    f = assets / f"{c['id']}_v1.wav"
    if not f.exists():
        missing.append(c["id"])
        continue
    x = dsp.read_audio(f, mono=False)
    g = V + c["gain_db"] - (dsp.max_momentary(x) if c["layer"] in ("foley", "sfx") else dsp.lufs(x))
    i0 = secs(c["start"])
    x = x[:max(0, N - i0)]
    n = len(x)
    m = re.search(r"(\d+(?:\.\d+)?) dB", c.get("ducking_behavior") or "")
    duck = float(m.group(1)) if m and c["layer"] not in ("foley", "sfx") else 0.0
    gain = dsp.undb(g) * cue_shape(c, i0, n)
    if duck:
        gain = gain * dsp.undb(-duck * env_at(i0, n))
    stems[c["layer"]][i0:i0 + n] += (x * gain[:, None]).astype(np.float32)
    placed.append({"id": c["id"], "layer": c["layer"], "start": c["start"], "len_s": round(n / SR, 2),
                   "gain_db": round(float(g), 2), "duck_db": duck})
log("placed", len(placed), "cues; missing", missing)

# ---------------------------------------------------------------- dominance automation (chunked)
autom = {L: 0.0 for L in LAYERS}
w = secs(0.4)
for L in LAYERS:
    for a in range(0, N, CH):
        b = min(N, a + CH)
        lo, hi = max(0, a - PADC), min(N, b + PADC)
        vseg = v2(lo, hi)
        vb, st = dsp.loudness_blocks(vseg)
        speech = vb > V - 10
        for _ in range(3):
            sb, _ = dsp.loudness_blocks(stems[L][lo:hi].astype(np.float64))
            deficit = np.where(speech & (sb > -90), np.maximum(0.0, REQ[L] - (vb - sb)), 0.0)
            if deficit.max() <= 0.05:
                break
            att = np.zeros(hi - lo)
            for d, s0 in zip(deficit, st):
                if d > 0:
                    att[s0:s0 + w] = np.maximum(att[s0:s0 + w], d + 0.5)
            kk = secs(0.15)
            att = np.convolve(att, np.ones(kk) / kk, mode="same")
            sl = slice(a - lo, b - lo)                       # apply only inside this chunk
            stems[L][a:b] *= dsp.undb(-att[sl])[:, None].astype(np.float32)
            autom[L] = max(autom[L], float(att[sl].max()))
log("dominance automation max cut (dB):", {k: round(v, 1) for k, v in autom.items()})
ratios = {}
for L in LAYERS:
    sb, ss = global_blocks(lambda a, b, L=L: stems[L][a:b].astype(np.float64), N)
    m = (VB > V - 10) & (sb > -90)
    d = VB[m] - sb[m]
    ratios[L] = ({"min_db": round(float(d.min()), 1), "p5_db": round(float(np.percentile(d, 5)), 1),
                  "median_db": round(float(np.median(d)), 1), "blocks": int(m.sum())} if m.any() else None)
log("voice over layer during speech:", ratios)


# ---------------------------------------------------------------- master
def mix_get(a, b):
    y = v2(a, b)
    for L in LAYERS:
        y += stems[L][a:b]
    return y


MB, _ = global_blocks(mix_get, N)
L_pre = gated(MB)
log("pre-master LUFS", round(L_pre, 2))


def tp_curve_ms(x):
    """Per-ms max of the 4x-oversampled |x| (true-peak estimate), chunked."""
    n = len(x)
    out = np.zeros(int(np.ceil(n / 48)))
    over = 4
    for a in range(0, n, CH):
        b = min(n, a + CH)
        lo, hi = max(0, a - 4800), min(n, b + 4800)
        seg = x[lo:hi]
        X = np.fft.rfft(seg, axis=0)
        Y = np.zeros(((hi - lo) * over // 2 + 1, 2), dtype=complex)
        Y[:X.shape[0]] = X
        up = np.abs(np.fft.irfft(Y, (hi - lo) * over, axis=0) * over).max(axis=1)
        up = up[(a - lo) * over:(b - lo) * over]
        m = len(up) // (48 * over)
        blk = up[:m * 48 * over].reshape(m, 48 * over).max(1)
        rem = up[m * 48 * over:]
        if len(rem):
            blk = np.append(blk, rem.max())
        out[a // 48:a // 48 + len(blk)] = blk
    return out


def limiter_gain_ms(peaks_ms, ceiling_db, look=5, release_ms=100.0):
    c = dsp.undb(ceiling_db)
    need = np.minimum(1.0, c / np.maximum(peaks_ms, 1e-9))
    g = need.copy()
    for s in range(1, look + 1):                     # lookahead: reach the target before the peak
        g[:-s] = np.minimum(g[:-s], need[s:])
    rel = np.exp(-1 / release_ms)
    out = np.empty_like(g)
    e = 1.0
    for i, v in enumerate(g):
        e = v if v < e else v + (e - v) * rel
        out[i] = e
    out = np.minimum(out, np.concatenate([[1.0], out[:-1]]))   # guard interpolation between ms points
    out = np.minimum(out, np.concatenate([out[1:], [1.0]]))
    return out


def write_stream(path, get, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_s24le", str(path)], stdin=subprocess.PIPE)
    for a in range(0, n, CH):
        p.stdin.write(get(a, min(n, a + CH)).astype("<f4").tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit(f"ffmpeg failed writing {path}")


def ffmeasure(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1]),
            float(re.findall(r"LRA:\s+([\d.]+) LU", o)[-1]))


g_db, ceiling = -16.0 - L_pre, -1.3
final = out_dir / f"{name}.wav"
pre_mix = np.zeros((N, 2), dtype=np.float32)
for a in range(0, N, CH):
    pre_mix[a:a + CH] = mix_get(a, min(N, a + CH)).astype(np.float32)
for L in LAYERS:                                     # stems -> 24-bit files, then free memory
    write_stream(out_dir / f"{name}_stem_{L}.wav", lambda a, b, L=L: stems[L][a:b] * dsp.undb(g_db), N)
stems.clear()
history = []
for it in range(5):
    gl = dsp.undb(g_db)
    peaks = tp_curve_ms(pre_mix) * gl
    gm = limiter_gain_ms(peaks, ceiling)
    gs = lambda a, b: np.interp(np.arange(a, b) / 48.0, np.arange(len(gm)), gm)
    write_stream(final, lambda a, b: pre_mix[a:b] * (gl * gs(a, b))[:, None], N)
    I, TP, LRA = ffmeasure(final)
    gr = -dsp.db(gm)
    history.append({"iter": it, "gain_db": round(g_db, 2), "ceiling_db": ceiling, "I": I, "TP": TP, "LRA": LRA,
                    "max_gr_db": round(float(gr.max()), 2), "pct_time_gr_over_1db": round(float((gr > 1).mean() * 100), 2)})
    log("master iter", history[-1])
    ok_I, ok_TP = abs(I + 16.0) <= 0.1, TP <= -1.0
    if ok_I and ok_TP:
        break
    if not ok_TP:
        ceiling -= (TP + 1.0) + 0.1
    if not ok_I:
        g_db += -16.0 - I

subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-c:a", "libmp3lame", "-b:a", "192k",
                str(out_dir / f"{name}.mp3")], check=True)
I_mp3, TP_mp3, _ = ffmeasure(out_dir / f"{name}.mp3")

# ---------------------------------------------------------------- verification
y_dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                              str(final)], capture_output=True, text=True).stdout)
# voice timeline check: the voice must sit at lag 0 in the final mix at points spread over every part
lags = []
fin = None
for pn, a, b in part_bounds:
    for frac in (0.2, 0.5, 0.8):
        c0 = a + int((b - a) * frac)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{c0 / SR:.6f}", "-t", "4", "-i", str(final),
                              "-ac", "1", "-f", "f64le", "-"], capture_output=True).stdout
        seg = np.frombuffer(raw, dtype=np.float64)
        ref = voice[c0:c0 + len(seg)].astype(np.float64)
        xc = np.fft.irfft(np.fft.rfft(seg, 2 * len(seg)) * np.conj(np.fft.rfft(ref, 2 * len(seg))))
        lag = int(np.argmax(np.abs(xc)))
        lag = lag if lag < len(seg) else lag - 2 * len(seg)
        lags.append({"part": pn, "at_s": round(c0 / SR, 2), "lag_samples": lag})


rep = {
    "cue_sheet": cs_p.name, "duration_s": round(N / SR, 3), "file_duration_s": y_dur,
    "voice": {"clip_gain_db": CLIP, "reference_part_lufs": REF, "V_lufs_stereo": round(V, 2),
              "processing": "clip/overall gain + approved master true-peak limiter; nothing else"},
    "placed": placed, "missing_assets": missing, "dominance_automation_max_cut_db": autom,
    "voice_over_layer_during_speech": ratios, "requirements_db": {"music": 15, "ambience": 20},
    "pre_master_lufs": round(L_pre, 2), "master_iterations": history,
    "final_wav": {"integrated_lufs": history[-1]["I"], "true_peak_dbtp": history[-1]["TP"],
                  "lra_lu": history[-1]["LRA"]},
    "final_mp3": {"integrated_lufs": I_mp3, "true_peak_dbtp": TP_mp3},
    "voice_alignment_lags": lags,
}
(out_dir / f"{name}_report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
log("done", json.dumps(rep["final_wav"]), "mp3", I_mp3, TP_mp3, "lags", sorted({l["lag_samples"] for l in lags}))
