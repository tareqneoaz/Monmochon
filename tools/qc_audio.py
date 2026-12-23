"""Quality control of an exported episode (engine v3.1, section 11), measured on the final files.  python tools/qc_audio.py productions/<episode>
Check 2 (phone test) needs a speech recogniser and is filled in by the caller through qc/phone.json."""
import csv, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mix import Meter, db, load, SR, measure
P = Path(sys.argv[1]).resolve(); root = Path(__file__).resolve().parents[1]
S = json.loads((P / "work/words_final.json").read_text()); tm = json.loads((P / "design/time_map.json").read_text()); cues = list(csv.DictReader(open(P / "design/cue_sheet.csv", encoding="utf-8")))
f = P / "design/settings.json"; cfg = json.loads(f.read_text()) if f.exists() else {}; tag = f"_v{cfg['version']}" if cfg.get("version", 1) > 1 else ""; floor = cfg.get("voice_floor", 16.0)
keys = json.loads((P / "design/key_lines.json").read_text()); log = json.loads((P / "qc/mix.json").read_text()); D = P / f"MONMOCHON_AUDIO_STEMS{tag}"; R = {}
st = {k: load(D / f"{k}.wav") for k in ("narration", "music", "ambience", "foley", "cinematic_sfx")}; final = load(P / f"MONMOCHON_FINAL_AUDIO{tag}.wav"); n = final.shape[1]; tc = lambda t: f"{int(t // 60)}:{t % 60:04.1f}"


def put(k, name, ok, value): R[k] = dict(check=name, status="PASS" if ok else "FAIL", value=value); print(f"{k:3} {R[k]['status']}  {name}: {value}")


sets = {**st, "bed": st["music"] + st["ambience"], "rest": sum(v for k, v in st.items() if k != "narration"), "fx": st["foley"] + st["cinematic_sfx"], "mix": final}
sets.update({k + "/mono": x.mean(0) for k, x in {"mix": final, **st}.items()})
with ThreadPoolExecutor(4) as pool: M = dict(zip(sets, pool.map(Meter, sets.values())))
bedm = M["bed"]
r = [(M["narration"](s["start"], s["end"]) - bedm(s["start"], s["end"]), s) for s in S]; low = sorted(r, key=lambda x: x[0]); med = float(np.median([x[0] for x in r]))
put(1, f"voice above music+ambience, LU (floor {floor:g})", low[0][0] >= floor and (med >= 19 or floor < 16), dict(meets_v31=bool(low[0][0] >= 16 and med >= 19), lowest=round(low[0][0], 1), median=round(med, 1), five_lowest=[(tc(s["start"]), s["i"], round(x, 1)) for x, s in low[:5]]))
mr = [M["narration"](s["start"], s["end"]) - M["music"](s["start"], s["end"]) for s in S]; mr = [x for x in mr if x < 40]; ar = [M["narration"](s["start"], s["end"]) - M["ambience"](s["start"], s["end"]) for s in S]; ar = [x for x in ar if x < 45]
print("    music under speech %.1f..%.1f median %.1f | ambience %.1f..%.1f median %.1f" % (min(mr), max(mr), np.median(mr), min(ar), max(ar), np.median(ar)))
al = M["rest"]; lw = sorted([(M["narration"](s["words"][-1]["start"], s["words"][-1]["end"]) - al(s["words"][-1]["start"], s["words"][-1]["end"]), tc(s["words"][-1]["start"]), s["i"], s["words"][-1]["w"]) for s in S])
put(3, "last words clear of everything else, LU", lw[0][0] >= 10, dict(lowest=[(round(a, 1), *b) for a, *b in lw[:4]]))
v = st["narration"][0]; f = np.sqrt(np.convolve(v[:3 * SR] ** 2, np.ones(480) / 480, "same")); start = float(np.argmax(f > 10 ** (-40 / 20)) / SR); put(4, "voice starts, s", start < 1, round(start, 2))
marks = sorted({0.0, n / SR} | {float(c[k]) for c in cues if c["track"] in ("music", "ambience") for k in ("start", "end")}); gap = max((b - a, a) for a, b in zip(marks, marks[1:])); put(5, "longest unchanged bed, s", gap[0] <= 90, [round(gap[0], 1), tc(gap[1])])
sec = n // SR; ml = np.array([M["music"](i, i + 1) for i in range(sec)]); voice_med = np.median([M["narration"](s["start"], s["end"]) for s in S]); free = float(np.mean(ml < voice_med - 40) * 100); put(6, "music-free, percent", 15 <= free <= 30, round(free, 1))
F = {s["i"]: s for s in S}; g = []
for k in keys: a, b = F[k["sentences"][0]]["start"], F[k["sentences"][-1]]["end"]; back = next((i / 10 for i in range(int(b * 10), int(b * 10) + 80) if M["music"](i / 10, i / 10 + .1) > voice_med - 40), None); g.append((k["name"], tc(a), round(M["music"](a - 1, b + 1.2) - voice_med, 0), None if back is None else round(back - b, 1)))
put(7, "key lines without music (level from 1 s before to 1.2 s after; s until it returns)", all(x[2] < -45 and x[3] and 1.5 <= x[3] <= 4.2 for x in g), g)
res = [c["id"] for c in cues if "RESOLVED" in c["ending"]]; put(8, "resolved endings, by design", len(res) == 1 and res[0] == [c["id"] for c in cues if c["track"] == "music"][-1], res)
W, Q = log["wav"], log["mp3"]; put(9, "loudness / true peak / range", all(abs(x["lufs"] + 14) <= .5 and x["true_peak"] <= -1.5 and 5 <= x["lra"] <= 10 for x in (W, Q)) and log["limiter_max_db"] <= 4, dict(wav=W, mp3=Q, limiter_max_db=log["limiter_max_db"], voice_compression_db=log["compressor"]["reduction_on_loud_words_db"]))
clip = int((np.abs(final) >= .999).sum()); e = np.sqrt(np.add.reduceat((final ** 2).mean(0), np.arange(0, n, SR // 20)) / (SR // 20)); q = e < 10 ** (-70 / 20); run = best = at = 0
for i, z in enumerate(q):
    run = run + 1 if z else 0
    if run > best: best, at = run, i
zero = float((np.abs(final).max(0) == 0).mean() * 100); put(10, "clipped samples / longest silence s", clip == 0 and best / 20 <= 2, dict(clipped=clip, longest_below_minus70=[best / 20, tc((at - best) / 20)], digital_silence_percent=round(zero, 2)))
o = load(root / tm["source"], 1); off = []; mono = final.mean(0)
for s in tm["sentences"]:
    a = o[int(s["old_start"] * SR):int(min(s["old_end"], s["old_start"] + 3) * SR)]; i = int(s["start"] * SR) - 2400; b = mono[max(0, i):i + 4800 + len(a)]; a = np.diff(a); b = np.diff(b); k = 1 << int(np.ceil(np.log2(len(a) + len(b))))
    A, B = np.fft.rfft(a, k), np.fft.rfft(b, k); c = np.fft.irfft(B * np.conj(A), k)[:max(1, len(b) - len(a) + 1)]; off.append((np.argmax(c) - (2400 if i >= 0 else 2400 + i)) / SR * 1000)
off = np.array(off); put(11, "duration s / sentence timing error ms", abs(n / SR - tm["duration"]) < .01 and np.abs(off).max() <= 20, dict(duration=round(n / SR, 3), worst_ms=round(float(np.abs(off).max()), 1), added=round(sum(p["add"] for p in tm["pauses"]), 1)))
loss = {k: round(M[k](0, n / SR) - M[k + "/mono"](0, n / SR), 1) for k in ("mix", *st)}
put(12, "loss when folded to mono, LU", loss["mix"] <= 1.5 and max(loss.values()) < 6, loss)
pl = load(P / "work/prelimit.wav"); d = 20 * np.log10(np.abs(sum(st.values()) - pl).max() + 1e-12); put(13, "stems add up, peak difference dBFS", d < -60, round(float(d), 1))
if (P / "qc/phone.json").exists(): R[2] = json.loads((P / "qc/phone.json").read_text()); print("  2", R[2]["status"], R[2]["check"], R[2]["value"])
fx = []
for c in cues:
    if c["track"] in ("foley", "cinematic"):
        a = float(c["start"]); x = M["fx"]; lv = max(x(a + i / 50, a + i / 50 + .1) for i in range(60)); fx.append((c["name"], tc(a), "vs voice", round(lv - voice_med, 1), "over bed", round(lv - bedm(a, a + 1), 1)))
print("    foley", *fx, sep="\n      ")
json.dump(dict(checks={k: R[k] for k in sorted(R)}, foley=fx), open(P / "qc/qc.json", "w"), indent=1, ensure_ascii=False, default=float)
