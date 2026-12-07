"""Mixer: places generated assets against the narration per the cue sheet and renders a window.

Narration handling (non-negotiable rules): the voice is only resampled 24k->48k (format conversion) and
given per-part clip gain plus overall gain. No EQ, compression, NR, limiting or any other processing.
The voice timeline is preserved exactly (parts joined back-to-back, sample-accurate placement).

Levels: each cue's gain_db is relative to the narration loudness during speech (V = integrated LUFS
of the voice stem in the window). Beds/music/psych: asset integrated LUFS -> V + gain_db.
Foley/SFX: asset max momentary loudness -> V + gain_db.
Ducking: speech-aware gain automation of the bed/music/psych stems (voice untouched).
Master: gain only; never above -1 dBTP. If -16 LUFS cannot be reached by gain alone, the shortfall is
reported (reaching it needs a true-peak limiter, which requires approval).

Usage: python mix.py <cue_sheet.json> <transcript.json> <assets_dir> <parts_dir> <W0> <W1> <out_dir> <name>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import dsp  # noqa: E402
from dsp import SR, secs  # noqa: E402

cs_p, tr_p, assets, parts_dir = map(Path, sys.argv[1:5])
W0, W1 = float(sys.argv[5]), float(sys.argv[6])
out_dir, name = Path(sys.argv[7]), sys.argv[8]
out_dir.mkdir(parents=True, exist_ok=True)
cs = json.load(open(cs_p, encoding="utf-8"))
tr = json.load(open(tr_p, encoding="utf-8"))
N = secs(W1 - W0)

# per-part clip gain: align each part's measured integrated loudness (Step 0 audit) to the median
PART_LUFS = {"s1": -20.7, "s2": -22.4, "s3": -21.4, "s4": -22.4, "s5": -22.6}
REF = float(np.median(list(PART_LUFS.values())))
CLIP = {p: round(REF - v, 2) for p, v in PART_LUFS.items()}

# ---------------------------------------------------------------- voice
voice = np.zeros(N)
active = np.zeros(N, bool)
for p in tr["timeline"]["parts"]:
    a, b = p["offset"], p["offset"] + p["duration"]
    if b <= W0 or a >= W1:
        continue
    x = dsp.read_audio(parts_dir / f"{p['part']}.wav")          # 24k -> 48k, format conversion only
    s0 = max(W0, a)
    s1 = min(W1, b)
    seg = x[secs(s0 - a):secs(s1 - a)] * dsp.undb(CLIP[p["part"]])
    k = secs(s0 - W0)
    voice[k:k + len(seg)] = seg[:N - k]
# speech activity: 20 ms RMS above -45 dBFS (same rule as the alignment), smoothed for ducking
hop = secs(0.02)
nb = N // hop
rms = np.sqrt(np.mean(voice[:nb * hop].reshape(nb, hop) ** 2, axis=1))
act_b = dsp.db(rms) > -45 + min(CLIP.values())
act = np.repeat(act_b, hop)
act = np.concatenate([act, np.zeros(N - len(act), bool)]).astype(float)
att, rel = 0.06, 0.45
env = np.zeros(N)
e = 0.0
ca, cr = np.exp(-1 / (att * SR)), np.exp(-1 / (rel * SR))
for i in range(0, N, 48):                                        # 1 ms steps
    target = act[i]
    c = ca if target > e else cr
    e = target + (e - target) * c ** 48
    env[i:i + 48] = e
V2 = np.stack([voice, voice], 1)
V = dsp.lufs(V2)

# ---------------------------------------------------------------- cues
LAYERS = ["ambience", "foley", "sfx", "music", "psychological_texture"]
stems = {k: np.zeros((N, 2)) for k in LAYERS}
placed, missing = [], []
for c in cs["cues"]:
    if c["layer"] == "silence" or c["end"] <= W0 or c["start"] >= W1:
        continue
    f = assets / f"{c['id']}_v1.wav"
    if not f.exists():
        missing.append(c["id"])
        continue
    x = dsp.read_audio(f, mono=False)
    if c["layer"] in ("foley", "sfx"):
        g = V + c["gain_db"] - dsp.max_momentary(x)
    else:
        g = V + c["gain_db"] - dsp.lufs(x)
    x = x * dsp.undb(g)
    m = re.search(r"(\d+(?:\.\d+)?) dB", c.get("ducking_behavior") or "")
    duck = float(m.group(1)) if m and c["layer"] not in ("foley", "sfx") else 0.0
    i0 = secs(c["start"] - W0)
    a0 = max(0, -i0)
    i0 = max(0, i0)
    seg = x[a0:a0 + N - i0]
    if duck:
        seg = seg * dsp.undb(-duck * env[i0:i0 + len(seg)])[:, None]
    stems[c["layer"]][i0:i0 + len(seg)] += seg
    placed.append({"id": c["id"], "layer": c["layer"], "start": c["start"], "gain_applied_db": round(g, 2),
                   "target_db_re_voice": c["gain_db"], "duck_db": duck})

# ---------------------------------------------------------------- silence cues
for c in cs["cues"]:
    if c["layer"] != "silence" or c["end"] <= W0 or c["start"] >= W1:
        continue
    g = np.ones(N)
    a, b = secs(c["start"] - W0), secs(c["end"] - W0)
    ramp = secs(c.get("fade_in") or 0.5)
    lo = dsp.undb(-30)
    shape = np.ones(N)
    shape[max(a, 0):max(b, 0)] = lo
    k = np.arange(ramp)
    if 0 <= a - ramp:
        shape[a - ramp:a] = np.linspace(1, lo, ramp)
    if b + ramp <= N:
        shape[b:b + ramp] = np.linspace(lo, 1, ramp)
    music_free = "Music-free" in c["source_description"]
    for L in LAYERS:
        if music_free and L not in ("music", "psychological_texture"):
            continue
        stems[L] *= (shape if not music_free else np.where(shape < 1, 0, 1))[:, None]

# ---------------------------------------------------------------- guarantee voice dominance (stem automation)
# Rules: voice >= 15 dB over music and >= 20 dB over ambience during speech; effects must not compete.
REQ = {"ambience": 21.0, "music": 16.0, "psychological_texture": 21.0, "foley": 12.0, "sfx": 12.0}
vb_all, starts = dsp.loudness_blocks(V2)
speech = vb_all > V - 10
w = secs(0.4)
automation = {}
for L, req in REQ.items():
    for _ in range(3):
        sb, _ = dsp.loudness_blocks(stems[L])
        deficit = np.where(speech & (sb > -90), np.maximum(0.0, req - (vb_all - sb)), 0.0)
        if deficit.max() <= 0.05:
            break
        att = np.zeros(N)
        for d, st in zip(deficit, starts):
            if d > 0:
                att[st:st + w] = np.maximum(att[st:st + w], d + 0.5)
        k = secs(0.15)                                  # 150 ms smoothing (no zipper)
        att = np.convolve(att, np.ones(k) / k, mode="same")
        stems[L] *= dsp.undb(-att)[:, None]
        automation[L] = round(float(automation.get(L, 0) + att.max()), 1)

# ---------------------------------------------------------------- master (gain only)
pre = V2 + sum(stems.values())
L_pre, tp_pre = dsp.lufs(pre), dsp.true_peak_db(pre)
g_master = min(-16.0 - L_pre, -1.0 - tp_pre)
mix = pre * dsp.undb(g_master)
wav = out_dir / f"{name}.wav"
dsp.write_wav(wav, mix)
dsp.write_mp3(wav, out_dir / f"{name}.mp3")
sd = out_dir / f"{name}_stems"
sd.mkdir(exist_ok=True)
dsp.write_wav(sd / "voice.wav", V2 * dsp.undb(g_master))
for k, v in stems.items():
    dsp.write_wav(sd / f"{k}.wav", v * dsp.undb(g_master))

# ---------------------------------------------------------------- verification
y = dsp.read_audio(wav, mono=False)
ff = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128=peak=true",
                     "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", ff)[-1])
TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", ff)[-1])
LRA = float(re.findall(r"LRA:\s+([\d.]+) LU", ff)[-1])
vb, _ = dsp.loudness_blocks(V2)
speech_blocks = vb > V - 10


def ratio(stem):
    sb, _ = dsp.loudness_blocks(stem)
    ok = speech_blocks & (sb > -90)
    if not ok.any():
        return None
    d = vb[ok] - sb[ok]
    return {"min_db": round(float(d.min()), 1), "p5_db": round(float(np.percentile(d, 5)), 1),
            "median_db": round(float(np.median(d)), 1), "blocks": int(ok.sum())}


mono = (y[:, 0] + y[:, 1]) / 2
orig = V2 * dsp.undb(g_master)
report = {
    "window": [W0, W1], "duration_s": round(N / SR, 3), "cue_sheet": cs_p.name,
    "voice": {"clip_gain_db": CLIP, "reference_lufs_mono": REF, "processing": "none (gain only)",
              "voice_lufs_in_window_stereo": round(V, 2)},
    "master_gain_db": round(g_master, 2),
    "measured_ffmpeg": {"integrated_lufs": I, "true_peak_dbtp": TP, "lra_lu": LRA},
    "targets": {"integrated_lufs": -16.0, "true_peak_max_dbtp": -1.0},
    "loudness_shortfall_lu": round(-16.0 - I, 2),
    "voice_over_layer_during_speech": {k: ratio(v * dsp.undb(g_master)) for k, v in stems.items()},
    "mono_fold_lufs_change_db": round(dsp.lufs(np.stack([mono, mono], 1)) - dsp.lufs(y), 2),
    "voice_stem_null_max_dbfs": round(float(dsp.db(np.max(np.abs(
        dsp.read_audio(sd / "voice.wav", mono=False) - orig)))), 1),
    "placed": placed, "missing_assets": missing,
    "dominance_automation_max_cut_db": automation, "dominance_requirements_db": REQ,
}
(out_dir / f"{name}_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps({k: report[k] for k in ("dominance_automation_max_cut_db", "master_gain_db", "measured_ffmpeg", "loudness_shortfall_lu",
                                          "voice_over_layer_during_speech", "mono_fold_lufs_change_db",
                                          "voice_stem_null_max_dbfs", "missing_assets")}, indent=1))
