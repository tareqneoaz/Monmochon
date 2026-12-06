"""Step 1b (v2): align script.txt sentences to pause-chunked ASR.

Timeline: parts s1..s5 joined back-to-back (offset = cumulative measured part durations).
Script text and ASR text are normalised (NFC, Bengali letters/digits only, ASCII digits mapped to
Bengali digits) and character-aligned with difflib.

Per sentence:
  start = start of the chunk holding the sentence's first matched char, when that char sits within the
          first SNAP fraction of the chunk text  -> timing_basis "pause" (measured boundary);
          otherwise linear interpolation inside the chunk -> timing_basis "interpolated".
  end   = analogous with chunk end.
  alignment_status: aligned (coverage >= 0.6), partial (0.3-0.6), unaligned (< 0.3: times null,
          interpolation_window given from neighbours).
confidence = matched-character coverage of the sentence (0-1).

Usage: python align_chunks.py <script.txt> <asr_chunks_dir> <parts_dir> <out transcript.json>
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
SNAP = 0.15
KEEP = re.compile(r"[ঀ-৿]")
DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def norm_chars(text):
    text = unicodedata.normalize("NFC", text).translate(DIGITS)
    return [(c, i) for i, c in enumerate(text) if KEEP.match(c)]


raw = unicodedata.normalize("NFC", script_path.read_text(encoding="utf-8"))
sentences, pos = [], 0
for ln, line in enumerate(raw.split("\n"), 1):
    if line.strip():
        for m in re.finditer(r"[^।?!]+[।?!]*", line):
            s = m.group().strip()
            if KEEP.search(s):
                st = pos + m.start() + (len(m.group()) - len(m.group().lstrip()))
                sentences.append({"paragraph_line": ln, "text": s, "span": (st, st + len(s))})
    pos += len(line) + 1
script_nc = norm_chars(raw)
script_str = "".join(c for c, _ in script_nc)
orig_to_norm = {i: k for k, (_, i) in enumerate(script_nc)}

# ASR chunk characters with per-char time
chunks, offset, part_info = [], 0.0, []
for p in PARTS:
    with wave.open(str(parts_dir / f"{p}.wav")) as w:
        dur = w.getnframes() / w.getframerate()
    for c in json.loads((asr_dir / f"{p}.json").read_text(encoding="utf-8"))["chunks"]:
        chunks.append({"start": c["start"] + offset, "end": c["end"] + offset, "text": c["text"], "part": p})
    part_info.append({"part": p, "offset": round(offset, 3), "duration": round(dur, 3)})
    offset += dur
total = offset

asr_chars, owner, rel = [], [], []
for ci, c in enumerate(chunks):
    nc = norm_chars(c["text"])
    for k, (ch, _) in enumerate(nc):
        asr_chars.append(ch)
        owner.append(ci)
        rel.append((k + 0.5) / len(nc))
asr_str = "".join(asr_chars)

sm = SequenceMatcher(None, script_str, asr_str, autojunk=False)
s2a = {}
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        s2a[a + k] = b + k


def char_time(ai, edge):
    c = chunks[owner[ai]]
    r = rel[ai]
    if edge == "start" and r <= SNAP:
        return c["start"], "pause", c["part"]
    if edge == "end" and r >= 1 - SNAP:
        return c["end"], "pause", c["part"]
    return c["start"] + r * (c["end"] - c["start"]), "interpolated", c["part"]


out = []
for sid, s in enumerate(sentences, 1):
    idx = [orig_to_norm[i] for i in range(*s["span"]) if i in orig_to_norm]
    matched = [s2a[k] for k in idx if k in s2a]
    cov = len(matched) / len(idx) if idx else 0.0
    rec = {"sentence_id": sid, "paragraph_line": s["paragraph_line"], "text": s["text"],
           "start": None, "end": None, "confidence": round(cov, 3), "alignment_status": "unaligned"}
    if matched and cov >= 0.3:
        st, sb, part = char_time(min(matched), "start")
        en, eb, _ = char_time(max(matched), "end")
        rec.update(start=round(st, 3), end=round(max(en, st + 0.2), 3), part=part,
                   timing_basis={"start": sb, "end": eb},
                   alignment_status="aligned" if cov >= 0.6 else "partial")
    out.append(rec)

last_end = 0.0
for r in out:
    if r["start"] is not None:
        if r["start"] < last_end - 0.5:
            r["alignment_status"] = "suspect_order"
        else:
            last_end = r["end"]
good = ("aligned", "partial")
for i, r in enumerate(out):
    if r["alignment_status"] not in good:
        prev = next((o["end"] for o in reversed(out[:i]) if o["alignment_status"] in good), 0.0)
        nxt = next((o["start"] for o in out[i + 1:] if o["alignment_status"] in good), total)
        r["interpolation_window"] = [round(prev, 3), round(nxt, 3)]

summary = {k: sum(r["alignment_status"] == k for r in out) for k in ("aligned", "partial", "unaligned", "suspect_order")}
summary["start_on_pause"] = sum(1 for r in out if r.get("timing_basis", {}).get("start") == "pause")
out_path.write_text(json.dumps({"timeline": {"parts": part_info, "total_duration": round(total, 3),
                                             "join": "back-to-back, no added gap"},
                                "method": "pause-chunked ASR (faster-whisper large-v3, CPU int8) + char alignment to script",
                                "summary": summary, "sentences": out}, ensure_ascii=False, indent=1),
                    encoding="utf-8")
print(json.dumps(summary), f"sentences={len(out)}", f"total={total:.2f}s")
