"""Episode 001, sound design under engine v3.1 (free remix: no generation). Writes time_map.json and cue_sheet.csv.
The timing is the one already animated (videos/001-chhoyta-shari/timings.json) and must not change."""
import csv, json, sys
from pathlib import Path
import numpy as np
here = Path(__file__).resolve().parent; root = here.parents[2]
sys.path.insert(0, str(root / "tools"))
from soundstage import load, SR
old = root / "videos/001-chhoyta-shari"
dry = json.loads((old / "timings_dry.json").read_text())["sentences"]
fin = json.loads((old / "timings.json").read_text())
AIR = {1: 1.0, 4: .5, 9: 1.1, 13: .5, 14: .9, 15: .5, 24: .7, 26: 1.1, 28: .3, 31: .8, 33: 1.2, 36: .3, 38: 1.0, 40: .7, 43: .4, 49: .9, 53: .9,
       56: .5, 60: .6, 61: 1.3, 71: .4, 79: 1.6, 81: .4, 85: 1.2, 88: 1.6, 90: 1.0, 92: 1.0, 98: .8, 100: .5}
v = load(old / "voice_original.mp3", 1); v = np.concatenate([v, np.zeros(12 * SR, np.float32)])


def quiet(a, b, w):
    i, j = int(a * SR), int(b * SR); return (i + w // 2 + int(np.argmin(np.convolve(np.abs(v[i:j]), np.ones(w) / w, "valid")))) / SR


D = {s["i"]: s for s in dry}
cut = [quiet(D[28]["end"], D[29]["start"], 4800), quiet(D[29]["end"], D[30]["start"], 4800)]
F = {s["i"]: s for s in fin["sentences"]}; ids = [s["i"] for s in fin["sentences"]]
pauses = [dict(after_sentence=n, at=round(quiet(D[n]["end"], D[ids[ids.index(n) + 1]]["start"], 960) if n != 28 else cut[0] - .02, 4), add=a) for n, a in AIR.items()]
new = lambda t: t - (cut[1] - cut[0] if t >= cut[1] else 0) + sum(p["add"] for p in pauses if p["at"] < t)
# the cut length is taken from the animated timing itself, so every sentence lands exactly where the picture has it
want = D[30]["start"] - F[30]["start"] + sum(p["add"] for p in pauses if p["at"] < D[30]["start"])
cut[1] = round(cut[0] + want, 4); cut[0] = round(cut[0], 4)
err = max(abs(new(D[i]["start"]) - F[i]["start"]) for i in ids); print("largest timing difference against the animated version: %.4f s" % err); assert err < .002
json.dump(dict(note="Owner's decision 2026-12-23: keep the timing already animated (29 lengthened pauses, sentence 29 left out) instead of the v3.1 limit of 5.",
               source="videos/001-chhoyta-shari/voice_original.mp3", duration=fin["duration"], room_tone=[D[84]["end"] + .35, D[85]["start"] - .3],
               cuts=[dict(sentence=29, start=cut[0], end=cut[1], why="contradicts the opening")], pauses=pauses,
               sentences=[dict(i=i, old_start=D[i]["start"], old_end=D[i]["end"], start=F[i]["start"], end=F[i]["end"]) for i in ids]),
          open(here / "time_map.json", "w"), indent=1)

A = lambda n: F[n]["start"]
Z = lambda n: F[n]["end"]
SEC = json.loads((old / "sounds/music/score.json").read_text())["sections"]
rows = []


def cue(track, name, src, start, end, level, why, src_start=0, fi=0, fo=0, **k):
    rows.append(dict(id=f"{track[0].upper()}{sum(r['track'] == track for r in rows) + 1:02}", track=track, name=name, start=round(start, 3), end=round(end, 3), level=level,
                     fade_in=fi, fade_out=fo, src_start=round(src_start, 2), pan=k.get("pan", 0), space=k.get("space", ""), wet=k.get("wet", 0), tone=k.get("tone", ""),
                     speed=k.get("speed", 1), ending=k.get("ending", ""), reason="This sound is here because in this story " + why, source_file=src))


def M(sec, skip, a, b, level, why, fi, fo, ending):
    assert skip + b - a <= SEC[sec]["seconds"] + .05, (sec, skip + b - a)
    cue("music", sec, "assets/music/score.mp3", a, b, level, why, SEC[sec]["start"] + skip, fi, fo, ending=ending)


# music: level = LU below the voice while speaking
M("untouched", 0, Z(3) + .3, A(9) + 5.4, 18.4, "a man comes home late to boxes nobody has opened; the plucked theme enters once the price tags are known.", .3, 3, "fades mid-phrase")
M("untouched", 0, A(11) - .2, Z(14) + .6, 18.4, "the same theme finds the one saree she did wrap with care.", .8, 1.5, "fades mid-phrase")
M("mother", 0, A(16) - .3, Z(24) + .15, 18.6, "his mother gave a saree back for want of 200 taka, and every gift since comes from that day.", .6, 1.5, "fades, open")
M("counting", 0, A(27) - .15, A(31) - 1.4, 18.0, "he matches each box with the evening he missed; thins out before the word 'fines'.", .8, 6, "removed before a key line")
M("counting", 26, Z(31) + 1.6, Z(33) + .2, 20.5, "he now knows what the boxes were and reaches for the old blue saree.", 1.5, 1.5, "fades mid-phrase")
M("rain_evening", 0, A(34) - .2, Z(38) + 1.3, 18.2, "the 650-taka saree belongs to their happiest evening, one umbrella and two teas.", .4, 2, "fades mid-phrase")
M("eleven_dates", 0, A(42) - .25, A(58) - 1.4, 18.4, "the diary holds no complaint, only the eleven days he came home.", .4, 7, "removed before a key line")
M("eleven_dates", 51, Z(58) + 1.7, Z(60) + .45, 20.0, "she kept a few spare hours like gold.", 2.5, 2.5, "fades mid-phrase")
M("she_speaks", 0, A(69) - .2, A(78) - 1.5, 18.6, "Nabila answers for the first time in three years, without blame.", .8, 7, "removed before a key line")
M("blue_evening", 0, Z(79) + 3.4, Z(84) + 1.4, 20.0, "the cheap saree was the one evening he looked at her and not at his phone.", 1.8, 2, "fades, then the room is silent")
M("blue_evening", 17.8, A(86) - .3, Z(88) + .9, 18.8, "he makes no unreal promise; the salary is still needed.", 1.2, 2.5, "fades, open")
M("ribbon", 0, A(93) - .2, Z(100) + .7, 18.2, "he gives her every Friday evening, in plain words.", .8, 2, "fades before the ribbon")
M("ribbon", 31.0, Z(101) + 3.3, fin["duration"], 9.0, "the first box in three years has been opened, so the theme may finally come to rest.", .15, .4, "RESOLVED (only here)")

fan, shop, rain, dawn = (f"assets/ambience/{n}.mp3" for n in ("night_flat_fan", "cloth_shop", "rain_on_tin", "morning_flat"))
cue("ambience", "night flat, fan", fan, A(5) - 1, A(16) - .1, 28, "he comes home to a dark flat where she is already asleep.", 0, 2, 2)
cue("ambience", "cloth shop", shop, A(16) - 1.2, Z(19) + 1.2, 28, "his mother once handed a saree back across this shop's counter.", 0, 2, 2)
cue("ambience", "night flat, fan", fan, A(26) - .8, A(37) - 1.0, 28, "he is on the bedroom floor pulling out the boxes.", 9, 2, 3)
cue("ambience", "rain at the tea stall", rain, Z(36) - 1.5, Z(38) + 2.0, 27, "the script says sudden rain, a broken umbrella and tea at a stall.", 0, 2, 2)
cue("ambience", "night flat, fan", fan, Z(38) + .3, Z(43) + 1.0, 28, "the memory ends and he is back on the floor with the diary.", 4, 2, 2)
cue("ambience", "rain outside the window", rain, A(51) - .8, Z(53) + 1.0, 28.5, "a storm sent him home early on 9 July.", 5, 2, 2, tone="window")
cue("ambience", "night flat, fan", fan, A(61) - 1.2, Z(85) + 1.7, 28, "she is awake now and they are both in that room.", 13, 2, 2)
cue("ambience", "morning flat", dawn, Z(88) + .5, fin["duration"], 28, "the change shows the next morning at the ordinary breakfast table.", 0, 2, 3)

box = "assets/effects/box_on_shelf.mp3"
fx = lambda n: f"assets/effects/{n}.mp3"


def Fx(name, src, n, off, level, why, **k):
    cue("cinematic" if k.pop("cine", 0) else "foley", name, src, Z(n) + off, Z(n) + off + 1.5, level, why, **k)


# foley: level = dB between the voice's peaks and the sound's peak
Fx("box on shelf", box, 1, .28, 10, "every gift ended on a shelf with this knock.", pan=.10, space="bedroom", wet=.3, tone="wood")
Fx("wardrobe door", fx("almirah_door"), 9, .12, 10, "opening this shelf starts everything.", pan=-.35, space="bedroom", wet=.4)
Fx("box on shelf, remembered", box, 24, .22, 12, "she put each new box away the same quiet way.", pan=.2, space="memory", wet=.7, tone="far", cine=1)
Fx("boxes dragged", fx("boxes_dragged"), 26, .10, 10, "he pulls out three years of boxes.", pan=-.2, space="bedroom", wet=.4)
Fx("diary falls", fx("diary_falls"), 33, .30, 10, "the diary slips out of the saree she did care for.", pan=.15, space="bedroom", wet=.4)
Fx("page turned", fx("page_turn"), 40, .30, 11, "he expects complaints on this page.", pan=.05, space="bedroom", wet=.3)
Fx("page turned", fx("page_turn"), 49, .20, 10, "he moves on to the next of only eleven dates.", pan=.12, space="bedroom", wet=.3, speed=1.08)
Fx("bare feet", fx("bare_steps"), 61, .20, 11, "Nabila has woken and is standing there.", pan=.4, space="bedroom", wet=.4)
Fx("phone buzzes", fx("phone_buzz"), 90, .20, 10, "the office calls again, at breakfast.", pan=.25, space="dining", wet=.3, tone="buzz")
Fx("phone laid face down", fx("phone_face_down"), 92, .30, 10, "for the first time he does not answer it.", pan=.3, space="dining", wet=.3, tone="wood")
Fx("box on her table", box, 98, .35, 10, "the shelf knock returns, now beside her cup.", pan=-.10, space="dining", wet=.3, tone="wood")
Fx("ribbon pulled open", fx("ribbon_pulled"), 101, .35, 10, "it is the first ribbon ever opened.", pan=.08, space="dining", wet=.2)
rows.sort(key=lambda r: r["start"])
with open(here / "cue_sheet.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
m = np.zeros(int(fin["duration"] * 10))
for r in rows:
    if r["track"] == "music": m[int(r["start"] * 10):int(r["end"] * 10)] = 1
print(f"{len(rows)} cues; no music for {100 * (1 - m.mean()):.0f}% of {fin['duration']:.0f} s; foley+texture {sum(r['track'] in ('foley', 'cinematic') for r in rows)}")
marks = sorted([0] + [r[k] for r in rows if r["track"] in ("music", "ambience") for k in ("start", "end")]); print("longest stretch without a change in the bed: %.0f s" % max(b - a for a, b in zip(marks, marks[1:])))
