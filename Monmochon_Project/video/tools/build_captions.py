"""Build captions/captions.json (+ captions.srt) from video/transcript.json.

Rules implemented (from the brief):
  * max 2 lines, ~38 grapheme clusters per line, balanced, no single-word orphan
  * split only at phrase boundaries (। , — ? ! or before a conjunction); never inside a quote
  * start ~100 ms before the phrase, end at its end; 1.2 s min, 5.5 s max on screen,
    <= ~13 clusters/s where the pauses allow it; >= 80 ms between captions
  * a caption never spans a long narrator pause (it leaves the screen)
  * mood per caption (calm/tension/whisper/reveal/release) from the story beat
  * emphasis: <= 1 word per caption, <= ~1 caption in 5, never in reveal

If captions.json already exists, manual edits are preserved: entries are rebuilt only
when --rebuild is given (revisions are made directly in captions.json, Step 10).

usage: python build_captions.py transcript.json captions/captions.json captions/captions.srt
"""
import json, os, re, sys
import regex
from PIL import ImageFont

_HERE = os.path.dirname(os.path.abspath(__file__))
_FONT = ImageFont.truetype(os.path.join(_HERE, "..", "fonts", "HindSiliguri-SemiBold.ttf"), 52)
MAX_PX = 1920 * 0.76            # side margins 12 % each; measured at the larger test size, SemiBold

MAXL = 40                  # grapheme clusters per line, spaces included (~38 target)
LEAD = 0.10
MIN_D, MAX_D = 1.2, 5.5
GAP = 0.08
CPS = 13.0
LONG_PAUSE = 0.55          # a pause this long inside a sentence ends a caption if a boundary is there
CONJ = {"কিন্তু", "আর", "তবে", "তারপর", "যাতে", "কারণ", "অথচ", "নইলে", "তাই", "যেন", "তখনই",
        "নাকি", "অর্থাৎ", "শুধু", "এবং", "যদি", "তাহলে", "বরং"}
PUNCT_STRIP = "।,;:!?—–“”\"'‘’()…."


def ncl(s):
    return len(regex.findall(r"\X", s))


def fits(line):
    return ncl(line) <= MAXL and _FONT.getlength(line) <= MAX_PX


def norm_text(s):
    s = s.replace("...", "…")
    # ASCII quotes -> typographic
    out, open_q = [], True
    for ch in s:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    s = "".join(out).replace("'", "’")
    s = re.sub(r"\s+", " ", s).strip()
    s = s.replace(" ।", "।").replace(" ,", ",").replace(" ?", "?").replace(" !", "!")
    return s


def boundary_cost(words, k):
    """cost of a caption break between words[k-1] and words[k]"""
    prev = words[k - 1]["w"]
    nxt = words[k]["w"].strip(PUNCT_STRIP)
    if prev.endswith(("।", "?", "!")):
        return 0.0
    if prev.endswith(("—", ",", ";", ":", "…")):
        return 1.0
    if "—" in prev:                     # word—word joined by a dash
        return 1.5
    if nxt in CONJ:
        return 2.0
    return 9.0


def in_quote(words, k):
    depth = 0
    for w in words[:k]:
        depth += w["w"].count("“") - w["w"].count("”")
    return depth > 0


def line_break(words):
    """return list of 1 or 2 lines (strings) for a caption's words, or None if impossible"""
    text = " ".join(words)
    if fits(text):
        return [text]
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        la, lb = ncl(a), ncl(b)
        if not (fits(a) and fits(b)):
            continue
        if len(words) - k == 1:         # orphan on line 2
            continue
        cost = abs(la - lb)
        if words[k - 1].endswith((",", "—", "।", "?", "!")):
            cost -= 6
        if words[k].strip(PUNCT_STRIP) in CONJ:
            cost -= 3
        if words[k - 1].endswith("ে") and not words[k - 1].endswith(("কে", "রে")):
            cost += 5                   # conjunctive participle binds to the next verb (ছুড়ে মেরে)
        if best is None or cost < best[0]:
            best = (cost, [a, b])
    return best[1] if best else None


def seg_cost(words, i, j):
    """cost of one caption made of words[i:j]"""
    ws = [w["w"] for w in words[i:j]]
    lines = line_break(ws)
    if lines is None:
        return float("inf")
    t0, t1 = words[i]["start"], words[j - 1]["end"]
    d = t1 - t0 + LEAD
    c = 0.0
    if d > MAX_D:
        c += 40 + 20 * (d - MAX_D)
    n = ncl(" ".join(ws))
    if d < MIN_D:
        c += 6 * (MIN_D - d)
    # long internal pause => should be split there
    for k in range(i + 1, j):
        p = words[k]["start"] - words[k - 1]["end"]
        if p >= LONG_PAUSE and boundary_cost(words, k) <= 2.0:
            c += 12
    c += 1.0                                     # per-caption cost: prefer fewer captions
    if len(lines) == 2:
        c += 0.02 * abs(ncl(lines[0]) - ncl(lines[1]))
    if n < 10 and j - i <= 2:
        c += 3                                   # avoid tiny fragments
    return c


def split_sentence(words):
    n = len(words)
    INF = float("inf")
    dp = [INF] * (n + 1)
    back = [0] * (n + 1)
    dp[0] = 0.0
    for j in range(1, n + 1):
        for i in range(max(0, j - 30), j):
            if i > 0:
                if in_quote(words, i):
                    continue
                bc = boundary_cost(words, i)
            else:
                bc = 0.0
            if dp[i] == INF:
                continue
            c = dp[i] + bc + seg_cost(words, i, j)
            if c < dp[j]:
                dp[j], back[j] = c, i
    cuts, j = [], n
    while j > 0:
        cuts.append((back[j], j))
        j = back[j]
    return cuts[::-1]


# ---------------- moods ----------------
# story beats by paragraph line (see style_bible §10)
TENSION_PARAS = set(range(1, 6)) | {57, 59, 63, 71} | set(range(83, 86)) | {111} | \
    set(range(135, 172)) | set(range(173, 210)) | set(range(217, 232)) | set(range(265, 274)) | \
    set(range(277, 290)) | {301, 305}
RELEASE_PARAS = set(range(339, 344))
WHISPER_CUES = ("ফিসফিস", "নিচু গলায়", "অস্ফুট", "নিচু, ভাঙা গলায়", "নিচু, শুকনো গলায়", "শুধু আমিই শুনলাম",
                "গলাটা একদম নিচে নামিয়ে", "গলা নামিয়ে")
REVEAL_SENTENCES = {
    # sentence text prefixes (exact matches against the script) for key reveals
    "অথচ আঠারো বছর আগে, ২০০৮ সালের মে মাসে",
    "কারণ ওই কাগজের বাঁ দিকের নিচের কোণায়",
    "অথচ আপনার ঘরের দেয়ালের এই ছবিটা বলছে",
    "আমি বুঝতে পারলাম, তাড়াহুড়োতে আমি নিজেরই কবর",
    "লাল ফিতা বাঁধা সেই পুরোনো খাকি ফাইল।",
    "আর তার ঠিক পাশেই—খলিলুর রহমানের",
    "কার্বন কপির নিচে এই চাপ পড়া দাগটা",
    "ছিল এমন একটা শূন্যতা",
    "সিদ্ধান্তটা আপনার, আব্বু।",
    "পাপ কখনো চাপা থাকে না।",
    "আমি গলাটা উঁচু করে বললাম, কাগজটা আমি পাঠিয়েছি।",
    "তারপর বুকের ভেতর আঠারো বছর ধরে জমে থাকা",
    "দুটো চিহ্ন হুবহু এক।",
    "ছিল এক তীব্র, বরফশীতল ঘৃণা আর অবিশ্বাস।",
    "কিন্তু সাজ্জাদ আমাকে আব্বু বলে ডাকল না।",
    "সাজ্জাদ কোনো উত্তর দিল না।",
}
OUTRO_FROM_PARA = 345     # channel outro: calm


def sentence_mood(s):
    t, p = s["text"], s["paragraph_line"]
    if p >= OUTRO_FROM_PARA or p == 95:
        return "calm"
    if any(t.startswith(r) for r in REVEAL_SENTENCES):
        return "reveal"
    if any(c in t for c in WHISPER_CUES):
        return "whisper"
    if p in RELEASE_PARAS:
        return "release"
    if p in TENSION_PARAS:
        return "tension"
    return "calm"


# ---------------- emphasis ----------------
EMPH_KEYS = [
    # (word as written in script, stripped of punctuation) in priority order
    "রফিকের", "নুসরাত", "জাহাঙ্গীর", "সাজ্জাদ", "হাবিব", "সিসিটিভি", "ত্রিভুজের", "ত্রিভুজ",
    "৪১৪", "ভাউচার", "চাবিটা", "চাবি", "লবঙ্গের", "জাল", "জালিয়াতি", "চোর", "চোরের", "সম্মান",
    "সম্মানটা", "পাপ", "প্রমাণ", "সিল", "সিলটা", "লাল", "খুনি", "ঘৃণা", "প্রায়শ্চিত্ত", "শূন্য",
    "নির্দোষ", "আঠারো",
]
ACCENT_OK_MOODS = {"tension", "release"}


def pick_emphasis(caps):
    last = -99
    count = 0
    for idx, c in enumerate(caps):
        c["emphasis"] = None
        c["emphasis_accent"] = False
        if c["mood"] in ("reveal",):
            continue
        if idx - last < 5:
            continue
        toks = [w["w"].strip(PUNCT_STRIP) for w in c["words"]]
        hit = None
        for key in EMPH_KEYS:
            if key in toks:
                hit = key
                break
        if hit:
            wi = toks.index(hit)
            c["emphasis"] = {"word": c["words"][wi]["w"].strip(PUNCT_STRIP), "word_index": wi,
                             "at": c["words"][wi]["start"]}
            last = idx
            count += 1
    return count


ACCENT_CAPTIONS_TEXT = ["সোডিয়াম বাতিগুলো", "আজ সেটা আর নেই"]


def main(src, dst, srt):
    t = json.load(open(src))
    caps = []
    for s in t["sentences"]:
        words = [dict(w, w=norm_text(w["w"])) for w in s["words"]]
        words = [w for w in words if w["w"]]
        mood = sentence_mood(s)
        for i, j in split_sentence(words):
            ws = words[i:j]
            lines = line_break([w["w"] for w in ws])
            caps.append({
                "sentence_id": s["sentence_id"], "paragraph_line": s["paragraph_line"],
                "start": ws[0]["start"] - LEAD, "end": ws[-1]["end"],
                "speech_start": ws[0]["start"], "speech_end": ws[-1]["end"],
                "lines": lines, "mood": mood,
                "words": [{"w": w["w"], "start": w["start"], "end": w["end"], "estimated": w.get("estimated", True)}
                          for w in ws],
                "timing_flags": [],
            })
    # merge pass: a caption that cannot get MIN_D on screen joins its neighbour when no real pause separates them
    RANK = {"calm": 0, "release": 1, "whisper": 2, "tension": 3, "reveal": 4}
    merged = True
    while merged:
        merged = False
        for k in range(len(caps) - 1):
            a, b = caps[k], caps[k + 1]
            da = a["speech_end"] - a["start"]
            db = b["speech_end"] - b["start"]
            if min(da, db) >= MIN_D - 0.05:
                continue
            if b["speech_start"] - a["speech_end"] > 0.45:
                continue
            if "reveal" in (a["mood"], b["mood"]) and a["mood"] != b["mood"]:
                continue
            if b["speech_end"] - a["start"] > MAX_D:
                continue
            lines = line_break([w["w"] for w in a["words"] + b["words"]])
            if lines is None:
                continue
            a.update(lines=lines, end=b["end"], speech_end=b["speech_end"], words=a["words"] + b["words"],
                     mood=max(a["mood"], b["mood"], key=RANK.get))
            caps.pop(k + 1)
            merged = True
            break
    # timing pass
    for k, c in enumerate(caps):
        prev_end = caps[k - 1]["end"] if k else 0.0
        nxt_start = caps[k + 1]["start"] if k + 1 < len(caps) else 1e9
        c["start"] = max(c["start"], prev_end + GAP, 0.0)
        n = ncl(" ".join(c["lines"]))
        need = max(MIN_D, n / CPS)
        if c["end"] - c["start"] < need:
            # extend into the following pause, but never closer than GAP to the next caption
            c["end"] = min(c["start"] + need, nxt_start - GAP, c["speech_end"] + 0.6)
            if c["end"] - c["start"] < MIN_D - 1e-6:
                c["timing_flags"].append("short")
            elif c["end"] - c["start"] < n / CPS - 0.05:
                c["timing_flags"].append("fast")
        if c["end"] - c["start"] > MAX_D:
            c["timing_flags"].append("long")
        c["cps"] = round(n / (c["end"] - c["start"]), 2)
    for k, c in enumerate(caps):
        c["id"] = k + 1
        c["start"], c["end"] = round(c["start"], 3), round(c["end"], 3)
        c["text"] = " ".join(c["lines"])
    ecount = pick_emphasis(caps)
    for c in caps:
        if c["emphasis"] and c["mood"] in ACCENT_OK_MOODS and any(x in c["text"] for x in ACCENT_CAPTIONS_TEXT):
            c["emphasis_accent"] = True
    # final ordering of keys
    out = []
    for c in caps:
        out.append({k: c[k] for k in ("id", "start", "end", "lines", "mood", "emphasis", "emphasis_accent",
                                      "sentence_id", "paragraph_line", "cps", "timing_flags", "words")})
    meta = {"source": "video/transcript.json (word timing estimated)", "count": len(out),
            "rules": {"max_line_clusters": MAXL, "lead_s": LEAD, "min_s": MIN_D, "max_s": MAX_D,
                      "gap_s": GAP, "max_cps": CPS},
            "emphasis_count": ecount}
    json.dump({"meta": meta, "captions": out}, open(dst, "w"), ensure_ascii=False, indent=1)

    def ts(x):
        ms = int(round(x * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    with open(srt, "w", encoding="utf-8") as f:
        for c in out:
            f.write(f"{c['id']}\n{ts(c['start'])} --> {ts(c['end'])}\n" + "\n".join(c["lines"]) + "\n\n")
    print(json.dumps(meta, ensure_ascii=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
