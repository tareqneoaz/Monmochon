"""STEP 2 data: transcript.json -> captions/captions.json + captions/captions.srt

Rules implemented (see style_bible.md / the brief):
  * split only at phrase boundaries (। , — ? ! ; closing quote, before a conjunction); never
    inside a word; a caption never spans a pause >= HARD_PAUSE (0.9 s) - every sentence
    boundary of this voice is such a pause; shorter dramatic beats (0.3-0.9 s) are preferred
    split points but never produce sub-1.3 s or one-word fragments
  * <= 2 lines x 38 grapheme clusters, balanced, no single-word orphan on line 2
  * start = first spoken word - 100 ms; exit fade starts when the last word ends
  * 1.2 s <= on-screen <= 5.5 s, <= 13 graphemes/s, >= 80 ms between captions
  * one mood per caption (from MOODS by sentence id); emphasis from EMPHASIS, max ~1 in 5
  * typographic quotes “ ”, no double spaces
Hand edits: change captions.json directly afterwards. Re-running this script REBUILDS it from
the transcript (the previous file is kept as captions_vN.json).
Usage: python captions/make_captions.py
"""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from align import graphemes  # noqa: E402  (same grapheme counter as the transcript)

FPS = 30
LEAD = 0.10
MAX_LINE = 38
MAX_DUR = 5.5
MIN_DUR = 1.2
MAX_CPS = 13.0
GAP = 0.08
HARD_PAUSE = 0.9   # a pause this long always takes the caption off screen
SOFT_PAUSE = 0.3   # shorter pauses are preferred split points, not forced ones
EXIT = {"calm": 0.20, "tension": 0.14, "whisper": 0.30, "reveal": 0.30, "release": 0.30}
CONJ = {"আর", "কিন্তু", "তবে", "নাকি", "কারণ", "তারপর", "নইলে", "তাই"}

# mood by sentence id (story beats; aligned with story_map.md)
MOODS = {}
for rng, mood in [((1, 6), "tension"), ((7, 23), "calm"), ((24, 25), "tension"),
                  ((26, 26), "calm"), ((27, 28), "tension"), ((29, 33), "calm"),
                  ((34, 39), "tension"), ((40, 40), "whisper"), ((41, 53), "tension"),
                  ((54, 54), "reveal"), ((55, 56), "tension"), ((57, 59), "reveal"),
                  ((60, 64), "tension"), ((65, 78), "release"), ((79, 81), "calm")]:
    for i in range(rng[0], rng[1] + 1):
        MOODS[i] = mood

# emphasis candidates: sentence id -> (word core, accent?)
EMPHASIS = {1: ("কোণঠাসা", False), 8: ("মরণফাঁদে", False), 19: ("লাল", False),
            25: ("মতিন", False), 26: ("ফাঁদ", False), 27: ("নেই", False),
            31: ("ভুয়া", False), 33: ("বুদ্ধি", False), 43: ("আটকে", False),
            52: ("খালি", False), 65: ("অক্ষত", True), 71: ("সৎ", True),
            76: ("দারুণ", False)}

PUNCT_TAIL = re.compile(r"[।,!?;—”\"]+$")


def core(tok: str) -> str:
    return re.sub(r"[^ঀ-৿‌‍-]", "", tok)


def gcount(text: str) -> int:
    return sum(graphemes(t) for t in text.split()) + max(len(text.split()) - 1, 0)


def silences() -> list[tuple[float, float]]:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(ROOT / "voice.wav"), "-af",
                          f"silencedetect=n=-40dB:d={SOFT_PAUSE}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def typographic(sentences: list[dict]) -> None:
    """ASCII quotes -> “ ” (alternating within each paragraph)."""
    open_q, para = False, None
    for s in sentences:
        if s["paragraph"] != para:
            para, open_q = s["paragraph"], False
        for w in s["words"]:
            t = w["text"]
            out = ""
            for ch in t:
                if ch == '"':
                    out += "”" if open_q else "“"
                    open_q = not open_q
                else:
                    out += ch
            w["disp"] = re.sub(r"\s+", " ", out).strip()


def break_score(words: list[dict], i: int) -> int:
    """Score for a break between words[i-1] and words[i] (higher is better)."""
    prev, nxt = words[i - 1]["disp"], words[i]["disp"]
    if re.search(r"[।?!]”?$", prev):
        return 4
    if re.search(r"[,;—]”?$", prev) or prev.endswith("”"):
        return 3
    if core(nxt) in CONJ or re.search(r"লে$", core(prev)):
        return 2  # before a conjunction / after a conditional "-লে" clause
    return 0


def inner_pause(words: list[dict], sil) -> bool:
    a, b = words[0]["start"], words[-1]["end"]
    return any(a + 0.05 < s0 and s1 < b - 0.05 and s1 - s0 >= HARD_PAUSE for s0, s1 in sil)


def pause_between(words: list[dict], i: int, sil) -> float:
    """Length of the pause between words[i-1] and words[i] (0 if none)."""
    a, b = words[i - 1]["end"], words[i]["start"]
    best = max(b - a, 0.0)
    for s0, s1 in sil:
        if a - 0.15 <= s0 and s1 <= b + 0.15:
            best = max(best, s1 - s0)
    return best


def in_quote(words: list[dict], i: int) -> bool:
    before = "".join(w["disp"] for w in words[:i])
    return before.count("“") > before.count("”")


def fits(words: list[dict], sil) -> bool:
    text = " ".join(w["disp"] for w in words)
    dur = words[-1]["end"] - words[0]["start"] + LEAD
    return gcount(text) <= 2 * MAX_LINE and dur <= MAX_DUR and not inner_pause(words, sil)


def split(words: list[dict], sil) -> list[list[dict]]:
    if fits(words, sil) or len(words) == 1:
        return [words]
    best, best_val = None, None
    t0, t1 = words[0]["start"], words[-1]["end"]
    for i in range(1, len(words)):
        pz = pause_between(words, i, sil)
        mid = (words[i]["start"] - t0) / max(t1 - t0, 1e-6)
        val = break_score(words, i) * 10 - abs(mid - 0.5) * 30
        if pz >= HARD_PAUSE:
            val += 200  # must cut here
        elif pz >= 0.5:
            val += 25
        elif pz >= SOFT_PAUSE:
            val += 10
        left_d = words[i - 1]["end"] - t0 + LEAD
        right_d = t1 - words[i]["start"] + LEAD
        if i < 2 or len(words) - i < 2 or min(left_d, right_d) < 1.3:
            val -= 60  # no one-word or flicker fragments
        if in_quote(words, i):
            val -= 8
        if best_val is None or val > best_val:
            best, best_val = i, val
    return split(words[:best], sil) + split(words[best:], sil)


def lines_for(words: list[dict]) -> list[str]:
    toks = [w["disp"] for w in words]
    text = " ".join(toks)
    if gcount(text) <= MAX_LINE:
        return [text]
    best, best_val = None, None
    for i in range(1, len(toks)):
        a, b = " ".join(toks[:i]), " ".join(toks[i:])
        ga, gb = gcount(a), gcount(b)
        val = abs(ga - gb)
        if max(ga, gb) > MAX_LINE:
            val += 100 + 5 * (max(ga, gb) - MAX_LINE)
        if len(toks) - i < 2:
            val += 1000  # no single-word orphan on line 2
        if re.search(r"[।,!?;—]”?$", toks[i - 1]):
            val -= 6
        if best_val is None or val < best_val:
            best, best_val = i, val
    return [" ".join(toks[:best]), " ".join(toks[best:])]


def main() -> None:
    tr = json.loads((ROOT / "transcript.json").read_text(encoding="utf-8"))
    sents = tr["sentences"]
    typographic(sents)
    sil = silences()
    for s in sents:
        for w in s["words"]:
            w["sid"] = s["id"]

    # 1. split each sentence; 2. merge short neighbours (same paragraph + mood, no pause)
    groups = []
    for s in sents:
        groups += split(s["words"], sil)
    merged = []
    for g in groups:
        if merged:
            p = merged[-1]
            same = (MOODS[p[0]["sid"]] == MOODS[g[0]["sid"]] and
                    next(x for x in sents if x["id"] == p[0]["sid"])["paragraph"] ==
                    next(x for x in sents if x["id"] == g[0]["sid"])["paragraph"])
            short = (p[-1]["end"] - p[0]["start"] < MIN_DUR or g[-1]["end"] - g[0]["start"] < MIN_DUR)
            if same and short and fits(p + g, sil):
                merged[-1] = p + g
                continue
        merged.append(g)

    caps = []
    for n, g in enumerate(merged, 1):
        mood = MOODS[g[0]["sid"]]
        caps.append({"id": n, "speech_start": g[0]["start"], "speech_end": g[-1]["end"],
                     "start": round(max(g[0]["start"] - LEAD, 0.0), 3),
                     "end": round(g[-1]["end"] + EXIT[mood], 3),
                     "lines": lines_for(g), "mood": mood, "emphasis": None,
                     "sentence_ids": sorted({w["sid"] for w in g}),
                     "words": [{"text": w["disp"], "start": w["start"], "end": w["end"],
                                "estimated": w["estimated"]} for w in g],
                     "bottom_gradient": False})

    # timing repair: min duration / reading speed (extend into the following silence only)
    notes = []
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["start"] if i + 1 < len(caps) else tr["duration"]
        room = nxt - GAP
        g = gcount(" ".join(c["lines"]))
        need = max(MIN_DUR, g / MAX_CPS)
        if c["end"] - c["start"] < need:
            c["end"] = round(min(c["start"] + need, max(room, c["end"])), 3)
        if c["end"] > room:
            c["end"] = round(room, 3)
        dur = c["end"] - c["start"]
        if dur < MIN_DUR - 1e-3:
            notes.append(f"#{c['id']} {dur:.2f}s < {MIN_DUR}s (next caption too close)")
        if g / dur > MAX_CPS + 1e-3:
            notes.append(f"#{c['id']} {g / dur:.1f} graphemes/s > {MAX_CPS}")
        if dur > MAX_DUR + 0.35:
            notes.append(f"#{c['id']} {dur:.2f}s > {MAX_DUR}s")

    # emphasis: at most one per caption, never in reveal, at least 4 captions apart
    last = -99
    for c in caps:
        for sid in c["sentence_ids"]:
            if sid not in EMPHASIS or c["mood"] == "reveal" or c["id"] - last < 5:
                continue
            word, accent = EMPHASIS[sid]
            hit = next((k for k, w in enumerate(c["words"]) if core(w["text"]) == word or
                        core(w["text"]).startswith(word)), None)
            if hit is None:
                continue
            w = c["words"][hit]
            c["emphasis"] = {"word_index": hit, "text": w["text"], "start": w["start"],
                             "accent": accent and c["mood"] in ("tension", "release"),
                             "estimated": w["estimated"]}
            last = c["id"]
            break

    for c in caps:
        c["hash"] = hashlib.sha1(json.dumps({k: c[k] for k in c if k != "hash"},
                                            ensure_ascii=False, sort_keys=True)
                                 .encode()).hexdigest()[:12]

    out = ROOT / "captions" / "captions.json"
    if out.exists():
        v = 1
        while (ROOT / "captions" / f"captions_v{v}.json").exists():
            v += 1
        out.rename(ROOT / "captions" / f"captions_v{v}.json")
    doc = {"fps": FPS, "frame": [1920, 1080], "strip": {"y": 777, "height": 303},
           "font": "Hind Siliguri (fonts/), 500 normal / 400 whisper / 600 emphasis",
           "size_px": 48, "color": "#F1EBDD", "timing_note":
           "start = first word - 100 ms; exit fade starts at the last word's end and is done "
           "by `end`", "captions": caps}
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    def ts(t: float) -> str:
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"
    srt = "\n".join(f"{c['id']}\n{ts(c['start'])} --> {ts(c['end'])}\n" + "\n".join(c["lines"]) + "\n"
                    for c in caps)
    (ROOT / "captions" / "captions.srt").write_text(srt, encoding="utf-8")

    from collections import Counter
    print(f"{len(caps)} captions; moods {dict(Counter(c['mood'] for c in caps))}; "
          f"emphasis {sum(1 for c in caps if c['emphasis'])}")
    for n in notes:
        print("  note:", n)


if __name__ == "__main__":
    main()
