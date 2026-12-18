#!/usr/bin/env python3
"""Mechanical checks for a Bengali Monmochon script.

Usage:
    python script_stats.py script.txt [--wpm 125] [--json] [--stock extra_phrases.txt]
    cat script.txt | python script_stats.py -

Reports: Bengali word count, approximate duration, sentence length, dialogue share,
repeated 4-word phrases, stock/cliche phrases, written-register (sadhu) slips,
Latin-letter and digit tokens, and the opening line check.

These are screening aids, not a quality verdict. Duration is approximate: it
divides word count by a words-per-minute pace (default 125, adjustable).
Targets from the channel brief: 25-35 minutes, about 3,000-4,500 words.
"""
import argparse
import json
import re
import sys
from collections import Counter

WORD_RE = re.compile(r"[\u0980-\u09FF\u200c\u200d]+")
LATIN_RE = re.compile(r"[A-Za-z]+")
DIGIT_RE = re.compile(r"[0-9\u09E6-\u09EF]+")
SENT_SPLIT = re.compile(r"[\u0964?!]+|\n{2,}")  # danda, ?, !, blank line
QUOTE_RE = re.compile(r"\u201c[^\u201d]*\u201d|\"[^\"]*\"")

STOCK_PHRASES = [
    "গভীর শ্বাস", "দীর্ঘশ্বাস", "হৃদয় ভেঙে", "বুকটা ভেঙে", "সময় যেন থমকে",
    "অশ্রুসিক্ত", "কম্পিত কণ্ঠে", "অজানা এক ভয়", "হঠাৎ করে", "কেমন যেন",
    "জীবন একটি যাত্রা", "মানুষের জীবন বড় অদ্ভুত", "কিছু গল্প আমাদের ভাবিয়ে তোলে",
    "শিক্ষণীয় গল্প", "আপনার মতামত কমেন্টে জানান",
]
STOCK_OPENERS = ["মানুষের জীবন বড় অদ্ভুত", "কিছু গল্প আমাদের ভাবিয়ে তোলে", "আজকের গল্পটি একটি শিক্ষণীয় গল্প"]
SADHU_TOKENS = {"তাহার", "ইহা", "ইহার", "করিল", "করিলেন", "হইল", "হইয়া", "করিয়া",
                "যাইতে", "কহিল", "বলিল", "দেখিল", "আসিল"}
# Ordinary forms such as "একটি" and "এটি" are not archaic by themselves;
# idiom and spoken naturalness require human review rather than a token-level flag.


def analyse(text, wpm, extra_stock):
    words = WORD_RE.findall(text)
    n = len(words)
    sentences = [s.strip() for s in SENT_SPLIT.split(text) if s.strip()]
    sent_lens = [len(WORD_RE.findall(s)) for s in sentences]
    sent_lens_nz = [x for x in sent_lens if x]
    long_sents = [(l, s[:70]) for l, s in zip(sent_lens, sentences) if l > 30]

    quoted = " ".join(QUOTE_RE.findall(text))
    qwords = len(WORD_RE.findall(quoted))

    grams = Counter(tuple(words[i:i + 4]) for i in range(max(0, n - 3)))
    repeats = [(" ".join(g), c) for g, c in grams.most_common(60) if c >= 3][:10]
    grams6 = Counter(tuple(words[i:i + 6]) for i in range(max(0, n - 5)))
    repeats6 = [(" ".join(g), c) for g, c in grams6.most_common(40) if c >= 2][:10]

    stock = {}
    for p in STOCK_PHRASES + extra_stock:
        c = text.count(p)
        if c:
            stock[p] = c

    tokens = Counter(words)
    sadhu = {t: tokens[t] for t in SADHU_TOKENS if tokens.get(t)}
    latin = Counter(LATIN_RE.findall(text))
    digits = DIGIT_RE.findall(text)

    first = next((s for s in sentences if s), "")
    opener_hit = any(o in first for o in STOCK_OPENERS)

    paragraphs = [p for p in re.split(r"\n\s*\n", text) if p.strip()]
    return {
        "bengali_words": n,
        "approx_duration_minutes": round(n / wpm, 1) if wpm else None,
        "wpm_assumed": wpm,
        "target_words": "3000-4500 (guide, not a quota)",
        "within_word_target": 3000 <= n <= 4500,
        "sentences": len(sentences),
        "avg_sentence_words": round(sum(sent_lens_nz) / len(sent_lens_nz), 1) if sent_lens_nz else 0,
        "max_sentence_words": max(sent_lens_nz) if sent_lens_nz else 0,
        "sentences_over_30_words": len(long_sents),
        "long_sentence_samples": long_sents[:5],
        "paragraphs": len(paragraphs),
        "question_marks": text.count("?"),
        "dialogue_word_share_pct": round(100 * qwords / n, 1) if n else 0,
        "repeated_4word_phrases_3plus": repeats,
        "repeated_6word_phrases_2plus": repeats6,
        "stock_phrase_hits": stock,
        "yen_simile_marker_count": tokens.get("যেন", 0),
        "written_register_tokens": sadhu,
        "latin_letter_words": dict(latin.most_common(15)),
        "digit_tokens": len(digits),
        "first_sentence": first[:100],
        "stock_opener_detected": opener_hit,
    }


def render(r):
    out = []
    out.append(f"Bengali words: {r['bengali_words']}  (guide 3,000-4,500; in range: {r['within_word_target']})")
    out.append(f"Approx. duration: {r['approx_duration_minutes']} min at {r['wpm_assumed']} wpm (approximate)")
    out.append(f"Sentences: {r['sentences']}  avg {r['avg_sentence_words']} words  max {r['max_sentence_words']}  "
               f"over 30 words: {r['sentences_over_30_words']}")
    for l, s in r["long_sentence_samples"]:
        out.append(f"   long ({l}): {s}...")
    out.append(f"Paragraphs: {r['paragraphs']}  question marks: {r['question_marks']}  "
               f"dialogue share (quoted words): {r['dialogue_word_share_pct']}%")
    out.append(f"'যেন' count (simile marker): {r['yen_simile_marker_count']}")
    out.append("Repeated 4-word phrases (3+): " + (", ".join(f"'{p}' x{c}" for p, c in r["repeated_4word_phrases_3plus"]) or "none"))
    out.append("Repeated 6-word phrases (2+): " + (", ".join(f"'{p}' x{c}" for p, c in r["repeated_6word_phrases_2plus"]) or "none"))
    out.append("Stock phrases: " + (", ".join(f"'{p}' x{c}" for p, c in r["stock_phrase_hits"].items()) or "none"))
    out.append("Written-register tokens: " + (", ".join(f"{t} x{c}" for t, c in r["written_register_tokens"].items()) or "none"))
    out.append("Latin-letter words: " + (", ".join(f"{t} x{c}" for t, c in r["latin_letter_words"].items()) or "none"))
    out.append(f"Digit tokens: {r['digit_tokens']} (write ages, times, amounts in words for narration)")
    out.append(f"First sentence: {r['first_sentence']}")
    if r["stock_opener_detected"]:
        out.append("WARNING: stock opener detected in the first sentence.")
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", help="script text file ('-' for stdin)")
    ap.add_argument("--wpm", type=float, default=125, help="narration pace, words per minute (default 125)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--stock", help="file with extra stock phrases, one per line")
    a = ap.parse_args()
    if a.wpm <= 0:
        ap.error("--wpm must be greater than zero")
    text = sys.stdin.read() if a.file == "-" else open(a.file, encoding="utf-8").read()
    extra = []
    if a.stock:
        extra = [l.strip() for l in open(a.stock, encoding="utf-8") if l.strip()]
    r = analyse(text, a.wpm, extra)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r))


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
