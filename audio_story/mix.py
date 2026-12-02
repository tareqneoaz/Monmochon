"""Mixer: voice.wav + cue_sheet.json + selections.json -> final/ (or a test range in build/).

  python mix.py                      full mix -> final/story_final.wav/.mp3, final/stems/*, report
  python mix.py --range 205 295      same mix (same master gain), exported only for that range

Rules: the timeline is identical to voice.wav (no offset/intro/outro). The voice is only
level-changed (and upsampled 24 -> 48 kHz for the 48 kHz master). Music and ambience duck under
the voice; per-cue gain is relative to the voice's integrated loudness.
Sources per cue, in order: sounds/library/<cue_id>.(wav|flac|mp3|ogg) if present, else the
selection in selections.json ("a"/"b" = sounds/generated/<sound>_<var>.wav, or {"file": path}),
null = cue left silent.
"""
import argparse
import json
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parent
SR = 48000
TARGET_LUFS, TP_CEIL = -16.0, -1.0
ATTACK, RELEASE = 0.15, 0.6


def load_audio(path: Path) -> np.ndarray:
    """Any audio -> float32 stereo 48 kHz (ffmpeg decode; resampling by soxr)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR),
                          "-af", "aresample=resampler=soxr", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write_wav(path: Path, y: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        wavfile.write(t.name, SR, y.astype(np.float32))
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", t.name, "-c:a", "pcm_s24le", str(path)], check=True)
    Path(t.name).unlink()


def ebur128(path: Path) -> dict:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    tail = log[log.rfind("Summary:"):]
    g = lambda pat: float(re.search(pat, tail).group(1))  # noqa: E731
    return {"integrated_lufs": g(r"I:\s+(-?[\d.]+) LUFS"), "lra_lu": g(r"LRA:\s+(-?[\d.]+) LU"),
            "true_peak_dbtp": g(r"Peak:\s+(-?[\d.inf]+) dBFS")}


def lufs_of(y: np.ndarray) -> float:
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as t:
        wavfile.write(t.name, SR, y.astype(np.float32))
        v = ebur128(Path(t.name))["integrated_lufs"]
    Path(t.name).unlink()
    return v


# ------------------------------------------------------------------ K-weighting (BS.1770, 48 kHz)
K1 = ([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585])
K2 = ([1.0, -2.0, 1.0], [1, -1.99004745483398, 0.99007225036621])


def short_term(y: np.ndarray, win=0.4, hop=0.1) -> np.ndarray:
    k = signal.lfilter(*K2, signal.lfilter(*K1, y, axis=0), axis=0)
    p = (k ** 2).sum(axis=1)
    w, h = int(win * SR), int(hop * SR)
    c = np.concatenate([[0], np.cumsum(p)])
    idx = np.arange(0, len(p) - w, h)
    ms = (c[idx + w] - c[idx]) / w
    return -0.691 + 10 * np.log10(ms + 1e-12)


# ------------------------------------------------------------------ ducking
def speech_activity(voice: np.ndarray, thr_db=-42.0) -> np.ndarray:
    """0..1 per sample: 1 while the narrator speaks (20 ms RMS gate, 150 ms hold, smoothed)."""
    m = voice.mean(axis=1)
    w = int(0.02 * SR)
    rms = np.sqrt(np.maximum(signal.convolve(m ** 2, np.ones(w) / w, mode="same"), 0) + 1e-12)
    act = (20 * np.log10(rms) > thr_db).astype(np.float32)
    hold = int(0.15 * SR)
    act = np.minimum(1, signal.convolve(act, np.ones(hold), mode="same"))   # bridge tiny gaps
    out = np.empty_like(act)
    a_up, a_dn = np.exp(-1 / (ATTACK * SR)), np.exp(-1 / (RELEASE * SR))
    # one-pole attack/release follower (vectorized in blocks for speed)
    s = 0.0
    step = 480
    for i in range(0, len(act), step):
        blk = act[i:i + step]
        tgt = blk.max()
        coef = a_up ** step if tgt > s else a_dn ** step
        s_new = tgt + (s - tgt) * coef
        out[i:i + step] = np.linspace(s, s_new, len(blk))
        s = s_new
    return out


# ------------------------------------------------------------------ limiter
def true_peak_limiter(y: np.ndarray, ceil_db=TP_CEIL, look=0.005, release=0.12) -> np.ndarray:
    """Gain curve keeping 4x-oversampled peaks under the ceiling. Returns per-sample gain."""
    ceil = 10 ** (ceil_db / 20) * 0.995
    up = signal.resample_poly(y, 4, 1, axis=0)
    pk = np.abs(up).max(axis=1).reshape(-1, 4).max(axis=1)[:len(y)]
    need = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    L = int(look * SR)
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(need, size=2 * L + 1, mode="nearest")
    # smooth: instant-ish attack (already looked ahead), exponential release
    rel = np.exp(-1 / (release * SR))
    out = g.copy()
    step = 64
    s = 1.0
    for i in range(0, len(g), step):
        blk = g[i:i + step]
        m = blk.min()
        s = m if m < s else min(1.0, m + (s - m) * rel ** step)
        out[i:i + step] = np.minimum(blk, s)
    return signal.convolve(out, np.ones(L) / L, mode="same").clip(0, 1)


# ------------------------------------------------------------------ cues
def env(n, fi, fo):
    e = np.ones(n, np.float32)
    a, b = int(fi * SR), int(fo * SR)
    if a:
        e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b:
        e[-b:] = np.minimum(e[-b:], np.cos(np.linspace(0, np.pi / 2, b)) ** 2)
    return e


def source_for(cue, sel, smap):
    for ext in ("wav", "flac", "mp3", "ogg", "aif", "aiff"):
        p = ROOT / "sounds" / "library" / f"{cue['id']}.{ext}"
        if p.exists():
            return p, "library"
    s = sel.get(cue["id"])
    if s is None:
        return None, None
    if isinstance(s, dict):
        return ROOT / s["file"], "selected file"
    key = smap.get(cue["id"])
    p = ROOT / "sounds" / "generated" / f"{key}_{s}.wav"
    return (p, f"generated/{key}_{s}") if p.exists() else (None, None)


def build(cue_sheet: Path, selections: Path):
    cs = json.loads(cue_sheet.read_text(encoding="utf-8"))
    sel = json.loads(selections.read_text(encoding="utf-8"))["selections"]
    smap = json.loads((ROOT / "sounds" / "generated" / "cue_sound_map.json").read_text())
    voice = load_audio(ROOT / cs["voice"])
    n = len(voice)
    v_lufs = lufs_of(voice)
    act = speech_activity(voice)
    stems = {k: np.zeros((n, 2), np.float32) for k in ("voice", "ambience", "sfx", "music")}
    stems["voice"][:] = voice
    used, silent = [], []
    cache = {}
    for c in cs["cues"]:
        src, how = source_for(c, sel, smap)
        if src is None:
            silent.append(c["id"])
            continue
        if src not in cache:
            y = load_audio(src)
            cache[src] = (y, lufs_of(y))
        y, f_lufs = cache[src]
        s0, s1 = int(round(c["start"] * SR)), min(n, int(round(c["end"] * SR)))
        L = s1 - s0
        if L <= 0:
            continue
        if c.get("loop") and len(y) < L:
            y = np.concatenate([y] * (L // len(y) + 1))
        seg = np.zeros((L, 2), np.float32)
        m = min(L, len(y))
        seg[:m] = y[:m]
        g = 10 ** ((v_lufs + c["gain_db"] - f_lufs) / 20)
        seg *= (g * env(L, c["fade_in"], c["fade_out"]))[:, None]
        if c["layer"] in ("music", "ambience"):
            d = c.get("duck_db", cs["ducking"]["music_db" if c["layer"] == "music" else "ambience_db"])
            seg *= (10 ** (-d * act[s0:s1] / 20))[:, None]
        stems[c["layer"]][s0:s1] += seg
        used.append({"cue": c["id"], "source": str(src.relative_to(ROOT)), "how": how})
    # spectral ducking: carve the voice's presence band (1.5-4.5 kHz) out of the beds while it speaks
    band_sos = signal.butter(2, [1500, 4500], btype="bandpass", fs=SR, output="sos")
    carve = (1 - 10 ** (-4.0 * act / 20))[:, None]
    for k in ("music", "ambience"):
        band = signal.sosfiltfilt(band_sos, stems[k], axis=0).astype(np.float32)
        stems[k] -= band * carve
    return stems, v_lufs, act, used, silent


def master(stems):
    mix = sum(stems.values())
    g = 10 ** ((TARGET_LUFS - lufs_of(mix)) / 20)
    for _ in range(3):                      # limiter costs a little loudness: re-aim twice
        lim = true_peak_limiter(mix * g)
        out = mix * g * lim[:, None]
        miss = TARGET_LUFS - lufs_of(out)
        if abs(miss) < 0.1:
            break
        g *= 10 ** (miss / 20)
    return {k: v * g * lim[:, None] for k, v in stems.items()}, g, lim


def voice_to_bed(st, act):
    v = short_term(st["voice"])
    out = {}
    a = act[::int(0.1 * SR)][:len(v)] > 0.9
    for k in ("music", "ambience"):
        b = short_term(st[k])
        mask = a & (b > -70) & (v > -60)
        out[k] = round(float(np.mean(v[mask] - b[mask])), 1) if mask.any() else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--range", nargs=2, type=float)
    ap.add_argument("--cues", default=str(ROOT / "cue_sheet.json"))
    ap.add_argument("--selections", default=str(ROOT / "selections.json"))
    a = ap.parse_args()
    stems, v_lufs, act, used, silent = build(Path(a.cues), Path(a.selections))
    st, g, lim = master(stems)
    mix = sum(st.values())
    if a.range:
        s0, s1 = int(a.range[0] * SR), int(a.range[1] * SR)
        tag = f"test_mix_{int(a.range[0])}-{int(a.range[1])}"
        out = ROOT / "build" / f"{tag}.wav"
        write_wav(out, mix[s0:s1])
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-c:a", "libmp3lame", "-b:a", "192k",
                        str(out.with_suffix(".mp3"))], check=True)
        rep = {"range_s": a.range, "file": str(out.relative_to(ROOT)), "range_measure": ebur128(out),
               "voice_to_bed_db_in_range": voice_to_bed({k: v[s0:s1] for k, v in st.items()}, act[s0:s1]),
               "silent_cues_in_range": [c["id"] for c in json.loads(Path(a.cues).read_text(encoding="utf-8"))["cues"]
                                        if c["id"] in silent and c["start"] < a.range[1] and c["end"] > a.range[0]],
               "master_gain_db": round(20 * np.log10(g), 2)}
    else:
        fin = ROOT / "final"
        write_wav(fin / "story_final.wav", mix)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(fin / "story_final.wav"), "-c:a", "libmp3lame",
                        "-b:a", "192k", str(fin / "story_final.mp3")], check=True)
        for k, v in st.items():
            write_wav(fin / "stems" / f"{k}.wav", v)
        rep = {"final": ebur128(fin / "story_final.wav"), "voice_to_bed_db_during_speech": voice_to_bed(st, act),
               "targets": {"integrated_lufs": TARGET_LUFS, "true_peak_max_dbtp": TP_CEIL,
                           "voice_over_music_db": 15, "voice_over_ambience_db": 20},
               "voice_lufs_source": round(v_lufs, 1), "master_gain_db": round(20 * np.log10(g), 2),
               "limiter_max_reduction_db": round(float(-20 * np.log10(lim.min())), 1),
               "samples": len(mix), "duration_s": round(len(mix) / SR, 3), "silent_cues": silent, "sources": used}
        (fin / "mix_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in rep.items() if k != "sources"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
