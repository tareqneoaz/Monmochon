"""Step 1b: align script.txt sentences (source of truth) to ASR word timings.

Global timeline = parts s1..s5 joined back-to-back (offset = cumulative part durations).
Character-level alignment of normalised script text vs normalised ASR text (difflib, no autojunk).
For each sentence, start/end come from the ASR words that hold its first/last matched character.
Sentences with weak coverage are flagged; nothing is invented: unaligned sentences get null times
plus an explicit interpolation window from their aligned neighbours.

Usage: python align.py <script.txt> <asr_dir> <parts_dir> <out transcript.json>
"""
import json
import re
import sys
import unicodedata
import wave
from difflib import SequenceMatcher
from pathlib import Path

script_path, asr_dir, parts_dir, out_path = map(Path, sys.argv[1:5])
PARTS = ["s1", "s2", "s3", "s4", "s5"]
KEEP = re.compile(r"[ঀ-৿A-Za-z0-9]")


def norm_chars(text):
    """Return list of (char, original_index) for alignable characters only."""
    text = unicodedata.normalize("NFC", text)
    return [(c, i) for i, c in enumerate(text) if KEEP.match(c)]


# ---- script sentences -------------------------------------------------------------------
raw = unicodedata.normalize("NFC", script_path.read_text(encoding="utf-8"))
lines = raw.split("\n")
sentences = []  # dicts with paragraph line number, text, char span in `raw`
pos = 0
for ln, line in enumerate(lines, 1):
    if line.strip():
        for m in re.finditer(r"[^।?!]+[।?!]*", line):
            s = m.group().strip()
            if KEEP.search(s):
                start = pos + m.start() + (len(m.group()) - len(m.group().lstrip()))
                sentences.append({"paragraph_line": ln, "text": s, "span": (start, start + len(s))})
    pos += len(line) + 1

script_nc = norm_chars(raw)
script_str = "".join(c for c, _ in script_nc)
orig_to_norm = {}
for k, (_, i) in enumerate(script_nc):
    orig_to_norm[i] = k

# ---- ASR words on the global timeline ---------------------------------------------------
words, offset, part_info = [], 0.0, []
for p in PARTS:
    with wave.open(str(parts_dir / f"{p}.wav")) as w:
        dur = w.getnframes() / w.getframerate()
    data = json.loads((asr_dir / f"{p}.json").read_text(encoding="utf-8"))
    for seg in data["segments"]:
        for wd in seg["words"]:
            words.append({"start": wd["start"] + offset, "end": wd["end"] + offset,
                          "word": wd["word"], "p": wd["p"], "part": p})
    part_info.append({"part": p, "offset": round(offset, 3), "duration": round(dur, 3)})
    offset += dur
total = offset

asr_chars, asr_owner = [], []
for wi, wd in enumerate(words):
    for c, _ in norm_chars(wd["word"]):
        asr_chars.append(c)
        asr_owner.append(wi)
asr_str = "".join(asr_chars)

sm = SequenceMatcher(None, script_str, asr_str, autojunk=False)
s2a = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        s2a[a + k] = b + k

# ---- per-sentence timing -----------------------------------------------------------------
out = []
for sid, s in enumerate(sentences, 1):
    idx = [orig_to_norm[i] for i in range(*s["span"]) if i in orig_to_norm]
    matched = [s2a[k] for k in idx if k in s2a]
    cov = len(matched) / len(idx) if idx else 0.0
    rec = {"sentence_id": sid, "paragraph_line": s["paragraph_line"], "text": s["text"],
           "start": None, "end": None, "confidence": round(cov, 3), "alignment_status": "unaligned"}
    if matched and cov >= 0.3:
        w0, w1 = words[asr_owner[min(matched)]], words[asr_owner[max(matched)]]
        span_words = words[asr_owner[min(matched)]:asr_owner[max(matched)] + 1]
        mean_p = sum(w["p"] for w in span_words) / len(span_words)
        rec.update(start=round(w0["start"], 3), end=round(w1["end"], 3), part=w0["part"],
                   confidence=round(cov * mean_p, 3),
                   alignment_status="aligned" if cov >= 0.6 else "partial")
    out.append(rec)

# monotonicity check + interpolation windows for gaps (flagged, never presented as measured)
last_end = 0.0
for i, r in enumerate(out):
    if r["start"] is not None and r["start"] < last_end - 0.5:
        r["alignment_status"] = "suspect_order"
    if r["end"] is not None and r["alignment_status"] != "suspect_order":
        last_end = r["end"]
for i, r in enumerate(out):
    if r["alignment_status"] in ("unaligned", "suspect_order"):
        prev = next((o["end"] for o in reversed(out[:i]) if o["alignment_status"] in ("aligned", "partial")), 0.0)
        nxt = next((o["start"] for o in out[i + 1:] if o["alignment_status"] in ("aligned", "partial")), total)
        r["interpolation_window"] = [round(prev, 3), round(nxt, 3)]

summary = {k: sum(r["alignment_status"] == k for r in out)
           for k in ("aligned", "partial", "unaligned", "suspect_order")}
out_path.write_text(json.dumps({"timeline": {"parts": part_info, "total_duration": round(total, 3),
                                             "join": "back-to-back, no added gap"},
                                "summary": summary, "sentences": out},
                               ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(summary), f"sentences={len(out)}", f"total={total:.2f}s")
