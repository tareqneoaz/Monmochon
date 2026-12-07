"""Re-master an existing mix with a hard cap on limiter gain reduction (no remix).

Rebuilds the pre-master mix from the narration parts (same clip gains) + the v1 layer stems (which were
written at v1's iteration-0 master gain, undone here), then masters with:
  master gain g, true-peak limiter (ceiling, 5 ms lookahead, 100 ms release) whose gain reduction may
  never exceed MAX_GR dB. g is chosen as the largest gain for which no peak needs more than MAX_GR
  (and never above the loudness target). Verified with FFmpeg on the written file.

Usage: python remaster.py <v1_report.json> <transcript.json> <parts_dir> <stems_prefix> <out_dir> <name>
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
rep1 = json.load(open(rep1_p))
tr = json.load(open(tr_p))
CLIP = rep1["voice"]["clip_gain_db"]
G_STEM = rep1["master_iterations"][0]["gain_db"]
CH = secs(60.0)
LAYERS = ["ambience", "foley", "sfx", "music", "psychological_texture"]


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


N = sum(int(round(p["duration"] * SR)) for p in tr["timeline"]["parts"])
pre = np.zeros((N, 2), dtype=np.float32)
k = 0
for p in tr["timeline"]["parts"]:
    want = int(round(p["duration"] * SR))
    x = dsp.read_audio(parts_dir / f"{p['part']}.wav")
    x = np.pad(x, (0, max(0, want - len(x))))[:want] * dsp.undb(CLIP[p["part"]])
    pre[k:k + want] = np.stack([x, x], 1).astype(np.float32)
    k += want
for L in LAYERS:
    s = dsp.read_audio(f"{stems_prefix}{L}.wav", mono=False)
    if len(s) != N:
        raise SystemExit(f"stem {L} length {len(s)} != {N}")
    pre += (s * dsp.undb(-G_STEM)).astype(np.float32)
    del s
log("pre-master rebuilt", N / SR, "s")


def gated_lufs(x):
    Ls = []
    w, h = secs(0.4), secs(0.1)
    for a in range(0, len(x), CH):
        b = min(len(x), a + CH)
        lo = max(0, a - secs(1))
        L, st = dsp.loudness_blocks(x[lo:min(len(x), b + secs(1.4))].astype(np.float64))
        st = st + lo
        m = (st >= a) & (st < b) & (st % h == 0) & (st + w <= len(x))
        Ls.append(L[m])
    L = np.concatenate(Ls)
    L = L[L > -70]
    rel = 10 * np.log10(np.mean(10 ** (L / 10))) - 10
    L = L[L > rel]
    return 10 * np.log10(np.mean(10 ** (L / 10)))


def tp_curve_ms(x):
    n = len(x)
    out = np.zeros(int(np.ceil(n / 48)))
    for a in range(0, n, CH):
        b = min(n, a + CH)
        lo, hi = max(0, a - 4800), min(n, b + 4800)
        X = np.fft.rfft(x[lo:hi].astype(np.float64), axis=0)
        Y = np.zeros(((hi - lo) * 4 // 2 + 1, 2), dtype=complex)
        Y[:X.shape[0]] = X
        up = np.abs(np.fft.irfft(Y, (hi - lo) * 4, axis=0) * 4).max(axis=1)[(a - lo) * 4:(b - lo) * 4]
        m = len(up) // 192
        blk = up[:m * 192].reshape(m, 192).max(1)
        if len(up) > m * 192:
            blk = np.append(blk, up[m * 192:].max())
        out[a // 48:a // 48 + len(blk)] = blk
    return out


def limiter_gain_ms(peaks_ms, ceiling_db, floor_db, look=5, release_ms=100.0):
    need = np.minimum(1.0, dsp.undb(ceiling_db) / np.maximum(peaks_ms, 1e-9))
    need = np.maximum(need, dsp.undb(-floor_db))          # hard cap on gain reduction
    g = need.copy()
    for s in range(1, look + 1):
        g[:-s] = np.minimum(g[:-s], need[s:])
    rel = np.exp(-1 / release_ms)
    out = np.empty_like(g)
    e = 1.0
    for i, v in enumerate(g):
        e = v if v < e else v + (e - v) * rel
        out[i] = e
    out = np.minimum(out, np.concatenate([[1.0], out[:-1]]))
    out = np.minimum(out, np.concatenate([out[1:], [1.0]]))
    return out


def write_stream(path, get, n):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                          "-c:a", "pcm_s24le", str(path)], stdin=subprocess.PIPE)
    for a in range(0, n, CH):
        p.stdin.write(get(a, min(n, a + CH)).astype("<f4").tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg write failed")


def ffmeasure(path):
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return (float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", o)[-1]),
            float(re.findall(r"LRA:\s+([\d.]+) LU", o)[-1]))


L_pre = gated_lufs(pre)
peaks0 = tp_curve_ms(pre)
tp_pre = float(dsp.db(peaks0.max()))
log("pre-master LUFS", round(L_pre, 2), "pre-master true peak", round(tp_pre, 2))
ceiling = CEIL
out_dir.mkdir(parents=True, exist_ok=True)
final = out_dir / f"{name}.wav"
hist = []
for it in range(5):
    g_db = min(TARGET - L_pre, ceiling + MAX_GR - tp_pre - 0.05)   # largest gain the cap allows
    gm = limiter_gain_ms(peaks0 * dsp.undb(g_db), ceiling, MAX_GR)
    gs = lambda a, b: np.interp(np.arange(a, b) / 48.0, np.arange(len(gm)), gm)
    write_stream(final, lambda a, b: pre[a:b] * (dsp.undb(g_db) * gs(a, b))[:, None], N)
    I, TP, LRA = ffmeasure(final)
    gr = -dsp.db(gm)
    hist.append({"iter": it, "gain_db": round(float(g_db), 2), "ceiling_db": round(ceiling, 2), "I": I, "TP": TP,
                 "LRA": LRA, "max_gr_db": round(float(gr.max()), 2),
                 "pct_time_gr_over_1db": round(float((gr > 1).mean() * 100), 2),
                 "pct_time_gr_over_2db": round(float((gr > 2).mean() * 100), 3)})
    log("iter", hist[-1])
    if TP <= -1.0:
        break
    ceiling -= (TP + 1.0) + 0.1
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(final), "-c:a", "libmp3lame", "-b:a", "192k",
                str(out_dir / f"{name}.mp3")], check=True)
I3, TP3, _ = ffmeasure(out_dir / f"{name}.mp3")
rep = {"source_mix": "v1 mix (cue_sheet_v3), remastered only", "max_gr_cap_db": MAX_GR, "target_lufs": TARGET,
       "pre_master_lufs": round(L_pre, 2), "pre_master_true_peak_dbtp": round(tp_pre, 2),
       "loudness_ceiling_given_cap_lufs": round(L_pre + CEIL + MAX_GR - tp_pre, 2),
       "iterations": hist, "final_wav": {"integrated_lufs": hist[-1]["I"], "true_peak_dbtp": hist[-1]["TP"],
                                          "lra_lu": hist[-1]["LRA"]},
       "final_mp3": {"integrated_lufs": I3, "true_peak_dbtp": TP3}}
(out_dir / f"{name}_report.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
log("done", json.dumps(rep["final_wav"]), "mp3", I3, TP3)
