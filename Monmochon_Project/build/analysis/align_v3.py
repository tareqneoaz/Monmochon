"""Step 1b (v3): partition the script over measured speech chunks, snap sentence starts to measured pauses.

v2 timed each sentence from its own matched characters, so short or badly-recognised sentences got no
time or out-of-order times. v3 instead:
  1. Recomputes the speech runs (20 ms RMS > PAUSE_DB, gaps >= MIN_PAUSE are pauses) with the same
     parameters as transcribe_chunks.py, so every pause inside a chunk is a *measured* boundary.
  2. Character-aligns script vs ASR (difflib, monotone). Each chunk gets the script span of its matched
     characters; the script text between two chunk spans is split at the last sentence/clause
     punctuation in that gap (pauses follow punctuation), else at the gap midpoint. Chunks with no
     matched characters share the gap in proportion to their duration. Result: every script character
     belongs to exactly one chunk, in order.
  3. Inside a chunk, a script position's time is proportional to its character position across the
     chunk's *speech* time (pauses excluded). A sentence start within MAX_SNAP s of a measured pause
     end (chunk start or internal pause) is snapped to it -> timing_basis "pause"; otherwise
     "interpolated". Ends likewise snap to a pause start.
confidence = share of the sentence's characters matched by ASR (0-1). Status: aligned (>=0.6),
partial (0.3-0.6), estimated (<0.3: time comes from the partition only; treat as approximate).

Usage: python align_v3.py <script.txt> <asr_chunks_dir> <parts_dir> <out transcript.json>
"""
import json
import re
import subprocess
import sys
import unicodedata
from bisect import bisect_right
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

script_path, asr_dir, parts_dir, out_path = map(Path, sys.argv[1:5])
PARTS = ["s1", "s2", "s3", "s4", "s5"]
SR = 16000
PAUSE_DB, MIN_PAUSE = -45.0, 0.30
MAX_SNAP = 1.0
KEEP = re.compile(r"[ঀ-৿]")
DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
BREAK = re.compile(r"[।?!,;:—\n]")


def load_16k(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def speech_runs(x):
    hop = int(0.02 * SR)
    n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    sp = db > PAUSE_DB
    runs, i = [], 0
    while i < n:
        if sp[i]:
            j = i
            while j < n and sp[j]:
                j += 1
            runs.append([i * 0.02, j * 0.02])
            i = j
        else:
            i += 1
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < MIN_PAUSE:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


# ---- script --------------------------------------------------------------------------------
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
norm_idx = [i for i, c in enumerate(raw.translate(DIGITS)) if KEEP.match(c)]  # norm k -> raw index
script_str = "".join(raw.translate(DIGITS)[i] for i in norm_idx)
N = len(script_str)

# ---- chunks + measured runs on the global timeline -------------------------------------------
chunks, offset, part_info = [], 0.0, []
for p in PARTS:
    wav = parts_dir / f"{p}.wav"
    x = load_16k(wav)
    dur = len(x) / SR
    runs = speech_runs(x)
    for c in json.loads((asr_dir / f"{p}.json").read_text(encoding="utf-8"))["chunks"]:
        rr = [[max(a, c["start"]), min(b, c["end"])] for a, b in runs if b > c["start"] and a < c["end"]]
        chunks.append({"start": c["start"] + offset, "end": c["end"] + offset, "text": c["text"], "part": p,
                       "runs": [[a + offset, b + offset] for a, b in rr] or [[c["start"] + offset, c["end"] + offset]]})
    part_info.append({"part": p, "offset": round(offset, 3), "duration": round(dur, 3)})
    offset += dur
total = offset

asr_chars, owner = [], []
for ci, c in enumerate(chunks):
    t = unicodedata.normalize("NFC", c["text"]).translate(DIGITS)
    for ch in t:
        if KEEP.match(ch):
            asr_chars.append(ch)
            owner.append(ci)
sm = SequenceMatcher(None, script_str, "".join(asr_chars), autojunk=False)
matched_script = set()
per_chunk = [[] for _ in chunks]
for a, b, n in sm.get_matching_blocks():
    for k in range(n):
        matched_script.add(a + k)
        per_chunk[owner[b + k]].append(a + k)


def trim(pos, small=6, far=10):
    """Drop small match clusters at either edge that sit far from the rest (stray matches)."""
    pos = sorted(pos)
    clusters, cur = [], [pos[0]] if pos else []
    for q in pos[1:]:
        if q - cur[-1] > far:
            clusters.append(cur)
            cur = [q]
        else:
            cur.append(q)
    if cur:
        clusters.append(cur)
    while len(clusters) > 1 and len(clusters[0]) < small:
        clusters.pop(0)
    while len(clusters) > 1 and len(clusters[-1]) < small:
        clusters.pop()
    return [q for c in clusters for q in c]


span = []
for pos in per_chunk:
    t = trim(pos)
    span.append([t[0], t[-1] + 1] if len(t) >= 3 else [None, None])
# keep spans monotone: a span that starts before the previous span ends is clipped
last = 0
for sp in span:
    if sp[0] is not None:
        sp[0] = max(sp[0], last)
        if sp[1] <= sp[0]:
            sp[0] = sp[1] = None
        else:
            last = sp[1]

# ---- partition the script over chunks ----------------------------------------------------------
def best_cut(lo, hi):
    """Cut point in normalised script [lo, hi]: just after the last punctuation in the raw gap."""
    if hi <= lo:
        return lo
    raw_lo, raw_hi = norm_idx[lo - 1] + 1 if lo > 0 else 0, norm_idx[hi] if hi < N else len(raw)
    gap = raw[raw_lo:raw_hi]
    ms = list(BREAK.finditer(gap))
    if ms:
        cut_raw = raw_lo + ms[-1].end()
        return min(max(bisect_right(norm_idx, cut_raw - 1), lo), hi)
    return (lo + hi) // 2


anchored = [i for i, s in enumerate(span) if s[0] is not None]
bounds = [None] * (len(chunks) + 1)   # bounds[i] = script start of chunk i; bounds[-1] = N
bounds[0], bounds[-1] = 0, N
for i, j in zip(anchored, anchored[1:]):
    lo, hi = span[i][1], span[j][0]
    if j == i + 1:
        bounds[j] = best_cut(lo, hi)
    else:  # unmatched chunks between i and j share the gap by duration
        d = [chunks[k]["end"] - chunks[k]["start"] for k in range(i + 1, j)]
        tot, acc = sum(d) or 1.0, 0.0
        for k, dk in zip(range(i + 1, j), d):
            bounds[k] = lo + int(round((hi - lo) * acc / tot))
            acc += dk
        bounds[j] = hi
if anchored:
    for k in range(1, anchored[0] + 1):
        bounds[k] = bounds[k] if bounds[k] is not None else span[anchored[0]][0] * k // (anchored[0] or 1)
    for k in range(anchored[-1] + 1, len(chunks)):
        bounds[k] = span[anchored[-1]][1]
for k in range(1, len(bounds)):  # monotone safety
    bounds[k] = max(bounds[k], bounds[k - 1])
chunk_of = [0] * N
for ci in range(len(chunks)):
    for k in range(bounds[ci], bounds[ci + 1]):
        chunk_of[k] = ci


def interp_time(k):
    """Interpolated time of the start edge of normalised script char k (speech time only)."""
    ci = chunk_of[min(k, N - 1)]
    c, lo, hi = chunks[ci], bounds[ci], bounds[ci + 1]
    target = (k - lo) / max(hi - lo, 1) * sum(b - a for a, b in c["runs"])
    for a, b in c["runs"]:
        if target <= b - a:
            return a + target, c["part"]
        target -= b - a
    return c["runs"][-1][1], c["part"]


# every measured pause on the global timeline: (pause_start, pause_end)
all_runs = [r for c in chunks for r in c["runs"]]
gaps = [(a[1], b[0]) for a, b in zip(all_runs, all_runs[1:]) if b[0] > a[1]]
gap_mid = [(g0 + g1) / 2 for g0, g1 in gaps]


def assign_boundaries(ts):
    """Monotone one-to-one assignment of interpolated boundary times to measured pauses (DP).
    Snapping boundary t to pause j costs |t - mid_j| and is allowed only if t lies within MAX_SNAP of
    that pause; leaving a boundary unsnapped costs MAX_SNAP. Pauses are used at most once, in order."""
    G = len(gaps)
    mid = np.array(gap_mid)
    g0, g1 = np.array([g[0] for g in gaps]), np.array([g[1] for g in gaps])
    ar = np.arange(G)
    P = np.zeros(G + 1)  # P[j]: min cost so far, every used pause index < j
    back = []
    for t in ts:
        ok = (t >= g0 - MAX_SNAP) & (t <= g1 + MAX_SNAP)
        snap = np.where(ok, P[:-1] + np.abs(mid - t), np.inf)      # snap to pause j
        pm = np.minimum.accumulate(snap)
        parg = np.maximum.accumulate(np.where(snap == pm, ar, 0))
        skip = P + MAX_SNAP
        Q = skip.copy()
        use = np.zeros(G + 1, bool)
        use[1:] = pm < skip[1:]
        Q[1:] = np.where(use[1:], pm, skip[1:])
        src = np.full(G + 1, -1)
        src[1:] = np.where(use[1:], parg, -1)
        back.append(src)
        P = Q
    res, j = [None] * len(ts), G
    for i in range(len(ts) - 1, -1, -1):
        g = back[i][j]
        if g >= 0:
            res[i], j = int(g), int(g)
    return res


raw_to_norm = {r: k for k, r in enumerate(norm_idx)}
first_k = []
for s in sentences:
    ks = [raw_to_norm[i] for i in range(*s["span"]) if i in raw_to_norm]
    first_k.append((ks[0], ks))
_it = [interp_time(k) for k, _ in first_k]
_g = assign_boundaries([t for t, _ in _it])
bnd = [(gaps[g][0], gaps[g][1], "pause", part) if g is not None else (t, t, "interpolated", part)
       for (t, part), g in zip(_it, _g)]
for i, b in enumerate(bnd):  # unsnapped boundaries stay strictly between their neighbours
    if b[2] == "interpolated":
        lo = bnd[i - 1][1] + 0.2 if i else 0.0
        hi = next((x[0] for x in bnd[i + 1:] if x[2] == "pause"), total) - 0.2
        t = min(max(b[1], lo), max(lo, hi))
        bnd[i] = (t, t, "interpolated", b[3])
speech_end = all_runs[-1][1] if all_runs else total
out = []
for sid, (s, (k0, ks), b) in enumerate(zip(sentences, first_k, bnd), 1):
    nxt = bnd[sid] if sid < len(bnd) else (speech_end, None, "pause", None)
    cov = sum(k in matched_script for k in ks) / len(ks)
    out.append({"sentence_id": sid, "paragraph_line": s["paragraph_line"], "text": s["text"],
                "start": round(b[1], 3), "end": round(max(nxt[0], b[1] + 0.2), 3), "part": b[3],
                "confidence": round(cov, 3),
                "alignment_status": "aligned" if cov >= 0.6 else "partial" if cov >= 0.3 else "estimated",
                "timing_basis": {"start": b[2], "end": nxt[2]}})

# order check: starts must not go backwards
prev = -1.0
for r in out:
    if r["start"] < prev - 0.05:
        r["alignment_status"] = "suspect_order"
    prev = max(prev, r["start"])

summary = {k: sum(r["alignment_status"] == k for r in out)
           for k in ("aligned", "partial", "estimated", "suspect_order")}
summary["start_on_pause"] = sum(r["timing_basis"]["start"] == "pause" for r in out)
summary["script_chars_matched"] = round(len(matched_script) / N, 3)
summary["chunks_without_match"] = sum(s[0] is None for s in span)
out_path.write_text(json.dumps({"timeline": {"parts": part_info, "total_duration": round(total, 3),
                                             "join": "back-to-back, no added gap"},
                                "method": "v3: pause-chunked ASR (faster-whisper large-v3, CPU int8); script "
                                          "partitioned over measured chunks; boundaries snapped to measured pauses",
                                "params": {"pause_db": PAUSE_DB, "min_pause": MIN_PAUSE, "max_snap_s": MAX_SNAP},
                                "summary": summary, "sentences": out}, ensure_ascii=False, indent=1),
                    encoding="utf-8")
print(json.dumps(summary), f"sentences={len(out)}", f"total={total:.2f}s")
