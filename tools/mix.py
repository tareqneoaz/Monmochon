"""Monmochon audio engine v3.1: voice, cue sheet, mix and master. Free, makes no sounds of its own.
  python tools/mix.py productions/<episode>
Reads design/time_map.json (cuts, added pauses), design/cue_sheet.csv, design/key_lines.json and analysis/words.json (word times on the upload).
Writes work/voice_clean.wav, the stems, the master WAV and MP3, and qc/mix.json. Levels of music and ambience are LU below the voice, sentence by sentence."""
import csv, json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
from scipy.signal import butter, lfilter, sosfiltfilt
sys.path.insert(0, str(Path(__file__).resolve().parent))
from soundstage import SR, amp, eq, even, fades, load, onset, place, reverb, steady
TARGET, CEILING = -14.0, -1.6            # the ceiling leaves room for the MP3, which peaks a little higher
TONES = {"wood": [(60, 0), (180, 4), (900, 0), (6000, 0), (12000, -8)], "far": [(120, -8), (350, 0), (1600, -4), (3500, -20)],
         "buzz": [(60, -6), (170, 0), (700, 5), (2500, 8), (9000, 0)],
         "window": [(90, -12), (250, 0), (1200, -4), (3500, -22)], "": None}
SET = {"version": 1, "music_raise": 0.0, "music_floor": None, "music_pause": [13, 9], "last_word_floor": 13.5, "voice_floor": 16.0}   # design/settings.json overrides
db = lambda p: 10 * np.log10(p + 1e-15)


def kpower(x):
    """K-weighted power summed over both channels (BS.1770), so level differences are in LU."""
    x = np.atleast_2d(x)
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)
    x = lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x)
    return (x ** 2).sum(0) * (2 if len(x) == 1 else 1)


class Meter:
    def __init__(self, x): self.c = np.concatenate([[0], np.cumsum(kpower(x), dtype=np.float64)])
    def __call__(self, a, b):
        i, j = max(0, int(a * SR)), min(len(self.c) - 1, int(b * SR)); return float(db((self.c[j] - self.c[i]) / max(1, j - i)))


def write(path, x, codec="pcm_f32le", extra=()):
    x = np.atleast_2d(x)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(len(x)), "-i", "-", "-c:a", codec, *extra, str(path)],
                   input=x.T.astype(np.float32).tobytes(), check=True)


def measure(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    r = r[r.rfind("Summary:"):]; g = lambda k: float(re.search(k + r":\s*(-?[\d.]+)", r)[1])
    return dict(lufs=g("I"), lra=g("LRA"), true_peak=g("Peak"))


def filt(x, chain):
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", chain, "-f", "f32le", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    y = np.frombuffer(r, np.float32).copy(); return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]


def ramped(points, n, start=0.0):
    """dB curve through (time, dB) points with rounded corners, as linear gain."""
    points = sorted(points); q = SR // 100
    t = np.arange(n // q + 2) / 100
    g = np.interp(t, [p[0] - start for p in points], [p[1] for p in points])
    w = np.hanning(17)[1:-1]; g = np.convolve(np.pad(g, 7, "edge"), w / w.sum(), "valid")
    return amp(np.interp(np.arange(n) / SR, t, g)).astype(np.float32)


# ---------------------------------------------------------------- voice
def voice(root, prod, tm, words):
    x = load(root / tm["source"], 1); S = [s for s in words if s["i"] not in {c["sentence"] for c in tm["cuts"]}]
    log = {}
    x = filt(x, "highpass=f=75:p=2,equalizer=f=300:t=q:w=1:g=-2")
    # sentences halfway toward the median, dropped last words lifted
    m = Meter(x); L = {s["i"]: m(s["start"], s["end"]) for s in S}; mid = np.median(list(L.values())); pts, lifted = [(0, 0)], []
    for s in S:
        g = float(np.clip((mid - L[s["i"]]) / 2, -3, 3)); a, b = s["start"], s["end"]; w = s["words"][-1]
        drop = m(a, w["start"]) - m(w["start"], w["end"]) if len(s["words"]) > 1 else 0
        lift = float(np.clip(drop - 6, 0, 3))
        pts += [(a - .11, g), (a, g)]
        if lift: pts += [(w["start"] - .05, g), (w["start"] + .05, g + lift)]; lifted.append((s["i"], round(lift, 1)))
        pts += [(b + .02, g + lift)]
    x = x * ramped(pts, len(x)); log["last_words_lifted"] = lifted
    # de-ess: only words with sh, s, chh; 5-8 kHz; 4 dB at most
    band = sosfiltfilt(butter(4, [5000, 8000], "band", fs=SR, output="sos"), x).astype(np.float32); q = SR // 200
    e = lambda y: np.convolve(np.add.reduceat(y ** 2, np.arange(0, len(y), q)), np.ones(3) / 3, "same")
    over = db(e(band)) - db(e(x)); loud = db(e(x) / q) > db(np.mean(x ** 2)) - 25; mask = np.zeros(len(over))
    for s in S:
        for w in s["words"]:
            if re.search("[শষসছ]", w["w"]): mask[int(w["start"] * 200):int(w["end"] * 200) + 1] = 1
    red = np.clip((over + 7) * .7, 0, 4) * mask * loud; red = np.convolve(red, np.hanning(7)[1:-1] / 3, "same")
    x = x + band * (amp(-np.interp(np.arange(len(x)), np.arange(len(red)) * q, np.minimum(red, 4))) - 1).astype(np.float32); log["deess_max_db"] = round(float(red.max()), 1)
    # compression: threshold from this voice, 3 to 5 dB on the loudest words
    W = [w for s in S for w in s["words"]]
    rms = lambda y, w: 10 * np.log10(np.mean(y[int(w["start"] * SR):int(w["end"] * SR) + 1] ** 2) + 1e-12)
    lw = np.array([rms(x, w) for w in W]); top = np.argsort(lw)[-len(lw) // 10:]; thr = float(np.percentile(lw, 95))
    y = filt(x, f"acompressor=threshold={amp(thr):.5f}:ratio=2.5:attack=6:release=120:knee=6:makeup=1:detection=rms")
    log["compressor"] = dict(threshold_db=round(thr, 1), reduction_on_loud_words_db=round(float(np.median([rms(x, W[i]) - rms(y, W[i]) for i in top])), 1))
    y = filt(y, "equalizer=f=3000:t=q:w=0.9:g=2")
    # time map: cuts, then pauses filled with the recording's own room tone
    a, b = tm["room_tone"]; tone = y[int(a * SR):int(b * SR)]; c = int(.03 * SR); up = np.sin(np.linspace(0, np.pi / 2, c)).astype(np.float32)

    def air(n):
        out = np.zeros(n + len(tone), np.float32); at = 0; k = min(len(tone) // 4, int(.2 * SR)); r = np.sin(np.linspace(0, np.pi / 2, k))
        while at < n: t = tone.copy(); t[:k] *= r; t[-k:] *= r[::-1]; out[at:at + len(t)] += t; at += len(t) - k
        return out[:n]
    ev = sorted([("cut", d["start"], d["end"]) for d in tm["cuts"]] + [("add", p["at"], p["add"]) for p in tm["pauses"]], key=lambda e: e[1])
    parts, last = [], 0
    for kind, t, v in ev:
        i = int(round(t * SR))
        if kind == "cut":
            j = int(round(v * SR)); f = np.linspace(0, 1, c, dtype=np.float32); parts += [y[last:i - c], y[i - c:i] * f[::-1] + y[j - c:j] * f]; last = j
        else:
            n = int(round(v * SR)); t_ = air(n + 2 * c); t_[:c] *= up; t_[-c:] *= up[::-1]
            head = y[last:i].copy(); head[-c:] = head[-c:] * up[::-1] + t_[:c]; nxt = y[i:i + c] * up + t_[-c:]; y = y.copy(); y[i:i + c] = nxt; parts += [head, t_[c:-c]]; last = i
    out = np.concatenate([*parts, y[last:]]); n = int(round(tm["duration"] * SR))
    if len(out) < n:
        k = n - len(out); t_ = air(k + c); t_[:c] *= up; out[-c:] = out[-c:] * up[::-1] + t_[:c]; out = np.concatenate([out, t_[c:]])
    return out[:n], log


def final_words(tm, words):
    """Word times on the finished master."""
    F = {s["i"]: s for s in tm["sentences"]}; out = []
    for s in words:
        if s["i"] in F:
            d = F[s["i"]]["start"] - s["start"]; f = F[s["i"]]
            out.append(dict(i=s["i"], start=f["start"], end=f["end"], text=s["text"], words=[dict(w=w["w"], start=round(w["start"] + d, 3), end=round(w["end"] + d, 3), confidence=w["p"]) for w in s["words"]]))
    return out


# ---------------------------------------------------------------- cues
def tile(x, n, cross=4.0):
    """Long bed from one take: equal-power crossfades and a new start point each time, so no repeat is noticed."""
    c = min(int(cross * SR), x.shape[1] // 3); r = np.sin(np.linspace(0, np.pi / 2, c)); out = np.zeros((2, n + x.shape[1] * 2), np.float32); at = k = 0
    while at < n:
        y = x[:, int([0, .27, .12, .4][k % 4] * x.shape[1]):].copy()
        if y.shape[1] < 2.5 * c: y = x.copy()
        if at: y[:, :c] *= r
        y[:, -c:] *= r[::-1]; out[:, at:at + y.shape[1]] += y; at += y.shape[1] - c; k += 1
    return out[:, :n]


def pause_level(track, gap):
    if gap < 1.2: return None
    return SET["music_pause"][gap > 3] if track == "music" else (22 if gap <= 3 else 19)


def bed(cue, x, S, mv, med, keys, busy, n, log):
    a, b, lv = float(cue["start"]), float(cue["end"]), float(cue["level"]) - (SET["music_raise"] if cue["track"] == "music" else 0); k = int((b - a) * SR)
    music = cue["track"] == "music"; y = np.zeros((2, k), np.float32); s0 = int(float(cue["src_start"]) * SR)
    if music:
        y = even(x[:, s0:s0 + k])
        y = eq(y, [(30, -40), (45, -6), (90, 0), (200, 0), (350, -1.5), (600, 0), (1000, -1.5), (2200, -4), (4500, -1.5), (8000, 0)])
    else:
        y = tile(np.roll(steady(x), -s0, 1), k); y = eq(y, TONES[cue["tone"]] or [(60, -24), (120, 0), (9000, 0), (15000, -6)])
    y = place(np.pad(y, ((0, 0), (0, k - y.shape[1]))), 0, 1.4)
    m = Meter(y); base = m(0, b - a); pts = []; inside = [s for s in S if s["end"] > a + .2 and s["start"] < b - .2]
    if not inside: pts = [(a, med - lv - base)]
    for s in inside:
        p, q = max(a, s["start"]), min(b, s["end"]); want = lv + (3 if not music and s["i"] in keys else 0)
        if music:                               # follow the voice, but never by more than 3.5 dB, so the music keeps its own line
            g = np.clip(mv(s["start"], s["end"]) - want - m(p - a, q - a), med - want - base - 3.5, med - want - base + 3.5); g = min(g, mv(s["start"], s["end"]) - (SET["music_floor"] or want - .7) - m(p - a, q - a))
        else: g = min(med - want - base, mv(s["start"], s["end"]) - 26 - m(p - a, q - a))
        pts += [(s["start"] - .02, float(g))]; w = s["words"][-1]; g2 = g
        if music and a < w["start"] < b - .1:   # the verb comes last and is often soft: the music steps back for it
            g2 = min(g, mv(w["start"], w["end"]) - SET["last_word_floor"] - m(w["start"] - a, min(b, w["end"]) - a))
            if g2 < g and w["start"] - .35 > s["start"]: pts += [(w["start"] - .35, float(g)), (w["start"] - .03, float(g2))]
        nxt = min([t["start"] for t in S if t["start"] >= s["end"]], default=1e9)          # in a short pause, settle on the next sentence's level before it starts
        pts += [(max(s["end"] + .01, min(s["end"] + .5, nxt - .3)), float(g2))]
    g0 = lambda t: float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))
    for s, t in zip(S, S[1:]):                  # pauses open up; never before 0.5 s after the voice, back down 0.35 s before it
        gap = t["start"] - s["end"]; up = pause_level(cue["track"], gap)
        if up is None or s["end"] < a - .1 or t["start"] > b + .1 or (music and any(s["end"] - .1 < f < t["start"] for f in busy)): continue
        lo, hi = s["end"] + .5, t["start"] - .35; r = min(.4, max(.25, (hi - lo) / 2))
        if hi - lo < .3: continue
        g = med - up - m(max(a, lo) - a, min(b, hi) - a) if min(b, hi) - max(a, lo) > .2 else med - up - base
        g = max(g0(lo), min(g, med - up - base + 4)); pts += [(lo + r, g), (max(lo + r, hi), g)]
    pts = [(-1e3, sorted(pts)[0][1]), *pts, (1e5, sorted(pts)[-1][1])]
    for f in busy:                              # step aside for a story sound, so it is heard on a phone without being loud
        if a - .5 < f < b: d = -6 if music else -3; y = y * ramped([(-1e3, 0), (f - .3, 0), (f - .04, d), (f + .8, d), (f + 1.2, 0), (1e5, 0)], k, a)
    y = fades(y * ramped(pts, k, a), float(cue["fade_in"]), float(cue["fade_out"])); out = np.zeros((2, n), np.float32); i = int(a * SR); y = y[:, :n - i]; out[:, i:i + y.shape[1]] = y
    return out


def spot(cue, x, voice_peak, n):
    x = x[:, onset(x):].copy(); sp = float(cue["speed"])
    if sp != 1: k = np.arange(0, x.shape[1] - 1, sp); x = np.stack([np.interp(k, np.arange(x.shape[1]), c) for c in x]).astype(np.float32)
    if TONES[cue["tone"]]: x = eq(x, TONES[cue["tone"]])
    x = place(fades(x, .004, .12), float(cue["pan"]), .8)
    if cue["space"]: x = reverb(x, cue["space"], float(cue["wet"]))
    x = x * amp(voice_peak - float(cue["level"]) - 20 * np.log10(np.abs(x).max())); out = np.zeros((2, n), np.float32); i = int(float(cue["start"]) * SR); x = x[:, :n - i]; out[:, i:i + x.shape[1]] = x
    return out


def main(prod):
    prod = Path(prod).resolve(); root = Path(__file__).resolve().parents[1]
    tm = json.loads((prod / "design/time_map.json").read_text()); words = json.loads((prod / "analysis/words.json").read_text())
    keys = {i for k in json.loads((prod / "design/key_lines.json").read_text()) for i in k["sentences"]}; cues = list(csv.DictReader(open(prod / "design/cue_sheet.csv", encoding="utf-8")))
    f = prod / "design/settings.json"; SET.update(json.loads(f.read_text()) if f.exists() else {}); tag = f"_v{SET['version']}" if SET["version"] > 1 else ""
    v, log = voice(root, prod, tm, words); n = len(v); write(prod / "work/voice_clean.wav", v); S = final_words(tm, words)
    mv = Meter(v); med = float(np.median([mv(s["start"], s["end"]) for s in S])); peak = 20 * np.log10(np.percentile([np.abs(v[int(s["start"] * SR):int(s["end"] * SR)]).max() for s in S], 50))
    bus = {k: np.zeros((2, n), np.float32) for k in ("music", "ambience", "foley", "cinematic")}; busy = [float(c["start"]) for c in cues if c["track"] in ("foley", "cinematic")]; src = {}
    for f in {c["source_file"] for c in cues}: src[f] = load(prod / f)
    make = lambda c: bed(c, src[c["source_file"]], S, mv, med, keys, busy, n, log) if c["track"] in ("music", "ambience") else spot(c, src[c["source_file"]], peak, n)
    with ThreadPoolExecutor(4) as pool:
        for c, y in zip(cues, pool.map(make, cues)): bus[c["track"]] += y
    mix = np.stack([v, v]) + sum(bus.values()); write(prod / "work/premix.wav", mix)
    pre = measure(prod / "work/premix.wav"); gain = TARGET - pre["lufs"]
    for _ in range(3):                          # one fixed gain, then a limiter; the gain is corrected for what the limiter takes away
        chain = f"volume={gain:.3f}dB,aresample=192000,alimiter=limit={amp(CEILING):.4f}:attack=5:release=80:level=disabled,aresample=48000"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prod / "work/premix.wav"), "-af", chain, "-c:a", "pcm_s24le", "-ar", "48000", str(prod / f"MONMOCHON_FINAL_AUDIO{tag}.wav")], check=True)
        got = measure(prod / f"MONMOCHON_FINAL_AUDIO{tag}.wav")
        if abs(got["lufs"] - TARGET) < .15: break
        gain += TARGET - got["lufs"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(prod / f"MONMOCHON_FINAL_AUDIO{tag}.wav"), "-c:a", "libmp3lame", "-b:a", "320k", str(prod / f"MONMOCHON_FINAL_AUDIO{tag}.mp3")], check=True)
    st = prod / f"MONMOCHON_AUDIO_STEMS{tag}"; st.mkdir(exist_ok=True); g = amp(gain)
    for k, x in dict(narration=np.stack([v, v]), music=bus["music"], ambience=bus["ambience"], foley=bus["foley"], cinematic_sfx=bus["cinematic"]).items(): write(st / f"{k}.wav", x * g)
    write(prod / "work/prelimit.wav", mix * g)
    log.update(gain_db=round(gain, 2), premix=pre, wav=got, mp3=measure(prod / f"MONMOCHON_FINAL_AUDIO{tag}.mp3"), limiter_max_db=round(max(0., pre["true_peak"] + gain - CEILING), 1))
    (prod / "qc/mix.json").write_text(json.dumps(log, indent=1)); (prod / "work/words_final.json").write_text(json.dumps(S, ensure_ascii=False, indent=1)); print(json.dumps(log))


if __name__ == "__main__": main(sys.argv[1])
