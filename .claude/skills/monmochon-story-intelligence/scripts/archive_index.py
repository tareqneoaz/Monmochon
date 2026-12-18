#!/usr/bin/env python3
"""Index a large story archive and screen for lexical near-duplicates.

Standard library only (python-docx is used for .docx files if it is installed).

Commands:
    build  <folder> --out archive-index.json [--exts .txt,.md,.docx]
    compare <archive-index.json> <new_story_file> [--top 10]
    dupes  <archive-index.json> [--threshold 0.15]
    facets <fingerprints.csv> [--cols pillar,protagonist_type,...] [--top 8]

What this does: records each story's title, length, opening excerpt and a
bottom-k MinHash-style sketch of its word 3-grams, then estimates Jaccard
similarity between stories. That catches shared wording and obvious reuse.

What it cannot do: detect a paraphrased plot. Semantic and structural comparison
must be done with fingerprints (assets/archive-fingerprint-schema.md) and
judgment (references/archive-and-originality.md). Treat scores as a screening
signal, never as a plagiarism verdict.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

WORD_RE = re.compile(r"[\u0980-\u09FF\u200c\u200d]+|[A-Za-z]+")
K = 128          # sketch size
SHINGLE = 3      # words per shingle
DEFAULT_EXTS = (".txt", ".md", ".docx")


def read_text(path):
    p = Path(path)
    if p.suffix.lower() == ".docx":
        try:
            import docx  # type: ignore
        except ImportError:
            return None
        return "\n".join(par.text for par in docx.Document(str(p)).paragraphs)
    return p.read_text(encoding="utf-8", errors="replace")


def words_of(text):
    return WORD_RE.findall(text)


def h64(s):
    return int.from_bytes(hashlib.blake2b(s.encode("utf-8"), digest_size=8).digest(), "big")


def sketch(words):
    n = SHINGLE if len(words) >= SHINGLE * 3 else max(1, min(2, len(words)))
    hashes = {h64(" ".join(words[i:i + n])) for i in range(max(1, len(words) - n + 1))} if words else set()
    return sorted(hashes)[:K]


def jaccard_est(a, b):
    """Bottom-k estimate: among the k smallest values of the union, the share present in both."""
    if not a or not b:
        return 0.0
    k = min(K, len(a), len(b)) if min(len(a), len(b)) < K else K
    union_k = sorted(set(a) | set(b))[:k]
    sa, sb = set(a), set(b)
    both = sum(1 for v in union_k if v in sa and v in sb)
    return both / len(union_k)


def title_of(text, fallback):
    for line in text.splitlines():
        t = line.strip().lstrip("#").strip()
        if t:
            return t[:120]
    return fallback


def cmd_build(a):
    root = Path(a.folder)
    if not root.exists() or not root.is_dir():
        print(f"Archive folder does not exist or is not a directory: {root}", file=sys.stderr)
        return 2
    exts = tuple(e.strip().lower() for e in a.exts.split(",")) if a.exts else DEFAULT_EXTS
    entries, skipped = [], []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        try:
            text = read_text(p)
        except Exception as e:  # unreadable file: record, do not invent
            skipped.append({"file": str(p.relative_to(root)), "reason": str(e)[:80]})
            continue
        if text is None:
            skipped.append({"file": str(p.relative_to(root)), "reason": "python-docx not installed"})
            continue
        w = words_of(text)
        if not w:
            skipped.append({"file": str(p.relative_to(root)), "reason": "no words found"})
            continue
        rel = str(p.relative_to(root))
        entries.append({
            "id": rel, "title": title_of(text, p.stem), "words": len(w),
            "excerpt": " ".join(w[:40]), "sketch": sketch(w),
        })
    out = {"version": 1, "k": K, "shingle": SHINGLE, "root": str(root),
           "count": len(entries), "skipped": skipped, "entries": entries}
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    print(f"Indexed {len(entries)} stories; skipped {len(skipped)}. Wrote {a.out}")
    for s in skipped[:10]:
        print(f"  skipped: {s['file']} ({s['reason']})")
    return 0


def load_index(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def label(j):
    if j >= 0.25:
        return "HIGH lexical overlap: inspect both texts"
    if j >= 0.08:
        return "some shared passages: inspect"
    return "low lexical overlap"


def cmd_compare(a):
    idx = load_index(a.index)
    text = read_text(a.story)
    if text is None:
        print("Cannot read this file type (python-docx missing).", file=sys.stderr)
        return 2
    w = words_of(text)
    sk = sketch(w)
    title_words = set(words_of(title_of(text, "")))
    rows = []
    for e in idx["entries"]:
        j = jaccard_est(sk, e["sketch"])
        tw = set(words_of(e["title"]))
        tj = len(title_words & tw) / len(title_words | tw) if title_words | tw else 0
        rows.append((j, tj, e))
    rows.sort(key=lambda r: (-r[0], -r[1]))
    print(f"Compared against {idx['count']} indexed stories (lexical, word 3-grams). Heuristic thresholds only.")
    print("| Rank | Story | Est. Jaccard | Title word overlap | Reading |")
    print("|---|---|---:|---:|---|")
    for i, (j, tj, e) in enumerate(rows[: a.top], 1):
        print(f"| {i} | {e['id']} ({e['title'][:40]}) | {j:.3f} | {tj:.2f} | {label(j)} |")
    print("\nNote: lexical similarity cannot see a paraphrased plot. Compare structural fingerprints too.")
    return 0


def cmd_dupes(a):
    idx = load_index(a.index)
    entries = idx["entries"]
    inverted = defaultdict(list)
    for i, e in enumerate(entries):
        for v in e["sketch"]:
            inverted[v].append(i)
    shared = Counter()
    for docs in inverted.values():
        if 1 < len(docs) <= 50:
            for x in range(len(docs)):
                for y in range(x + 1, len(docs)):
                    shared[(docs[x], docs[y])] += 1
    pairs = []
    for (i, j), c in shared.items():
        if c >= 3:
            est = jaccard_est(entries[i]["sketch"], entries[j]["sketch"])
            if est >= a.threshold:
                pairs.append((est, i, j))
    pairs.sort(reverse=True)
    print(f"{len(pairs)} pair(s) at or above estimated Jaccard {a.threshold} among {len(entries)} stories.")
    for est, i, j in pairs[:50]:
        print(f"  {est:.3f}  {entries[i]['id']}  <->  {entries[j]['id']}")
    print("\nScreening signal only. It does not detect paraphrased or restructured plots.")
    return 0


def cmd_facets(a):
    with open(a.csv, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        print("No rows.")
        return 0
    cols = [c.strip() for c in a.cols.split(",")] if a.cols else [
        "pillar", "protagonist_type", "relationship_dynamic", "central_conflict",
        "setting", "narrative_device", "revelation", "ending_emotion"]
    print(f"{len(rows)} fingerprint rows.")
    for c in cols:
        if c not in rows[0]:
            print(f"\n{c}: column not found")
            continue
        cnt = Counter((r.get(c) or "").strip().lower() for r in rows if (r.get(c) or "").strip())
        total = sum(cnt.values())
        print(f"\n{c} ({total} filled):")
        for val, n in cnt.most_common(a.top):
            flag = "  <- frequent" if total >= 12 and n / total > 0.25 else ""
            print(f"  {n:4d}  {100 * n / total:4.0f}%  {val}{flag}")
    partial = sum(1 for r in rows if (r.get("partial_read") or "").strip().lower() == "yes")
    if partial:
        print(f"\nNote: {partial} row(s) were only partly read.")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("folder"); b.add_argument("--out", default="archive-index.json")
    b.add_argument("--exts", default=",".join(DEFAULT_EXTS)); b.set_defaults(fn=cmd_build)
    c = sub.add_parser("compare"); c.add_argument("index"); c.add_argument("story")
    c.add_argument("--top", type=int, default=10); c.set_defaults(fn=cmd_compare)
    d = sub.add_parser("dupes"); d.add_argument("index"); d.add_argument("--threshold", type=float, default=0.15)
    d.set_defaults(fn=cmd_dupes)
    f = sub.add_parser("facets"); f.add_argument("csv"); f.add_argument("--cols"); f.add_argument("--top", type=int, default=8)
    f.set_defaults(fn=cmd_facets)
    a = ap.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
