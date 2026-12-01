"""Step 1b: align script.txt sentences to the voice -> transcript.json.

The script is the source of truth for the text. Timing comes from two measurements:
  1. Whisper word timings (build/whisper_raw.json), mapped onto the script with a
     character-level diff of the normalized Bengali text.
  2. Real pauses in voice.wav (ffmpeg silencedetect).
Each boundary between two sentences is estimated from (1) - or, where Whisper missed the
words, interpolated by text length between the nearest reliable boundaries - and then
snapped to the best pause nearby. Sentence end = pause start, next start = pause end.

Flags per sentence (review these by ear):
  low_confidence  under 60% of the sentence's letters matched what Whisper heard
  estimated       a boundary had to be interpolated (Whisper did not hear that part)
  no_pause        no pause found near a boundary; the boundary is the raw estimate
  drift           the snap moved a boundary more than DRIFT_WARN from the estimate
  manual          start/end set by hand in alignment_overrides.json (wins over the above)
Usage: python align.py
"""
import bisect
import difflib
import json
import re
import subprocess
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent
SILENCE_DB = -40
SILENCE_MIN = 0.15   # s
WIN_ANCHORED = 0.8   # s: search radius around a Whisper-based boundary
WIN_ESTIMATED = 1.6  # s: search radius around an interpolated boundary
DRIFT_WARN = 0.5     # s
MIN_MATCH = 0.6
SEC_PER_LETTER = 0.15  # cap on a word's duration: Whisper sometimes stretches a word over
WORD_PAD = 0.3         # the following unheard speech

LETTER = re.compile(r"[ঀ-৿]")


def norm(text: str) -> str:
    return "".join(LETTER.findall(text))


def graphemes(word: str) -> int:
    """Approximate grapheme-cluster count for Bengali (no `regex` module needed):
    count characters that start a cluster - not combining marks, not after a virama/ZWJ."""
    n, prev = 0, ""
    for ch in word:
        if unicodedata.category(ch).startswith("M") or ch in "\u200c\u200d" \
                or prev in ("\u09cd", "\u200d"):
            prev = ch
            continue
        if unicodedata.category(ch)[0] in "LN":
            n += 1
        prev = ch
    return max(n, 1)


def speech_map(a: float, b: float, sil, min_len: float = 0.25):
    """Speech-only time inside [a, b] (pauses removed) and a function that maps a speech-time
    offset back to clock time, so estimated words never land inside a pause."""
    gaps = [(max(s0, a), min(s1, b)) for s0, s1 in sil
            if s1 - s0 >= min_len and s1 > a and s0 < b]
    segs, t = [], a
    for g0, g1 in gaps:
        if g0 > t:
            segs.append((t, g0))
        t = max(t, g1)
    if t < b:
        segs.append((t, b))
    # islands of sound shorter than 0.3 s between pauses are breaths, not words
    segs = [g for g in segs if g[1] - g[0] >= 0.3] or segs
    if not segs:
        segs = [(a, b)]
    total = sum(y - x for x, y in segs)

    def at(off: float) -> float:
        for x, y in segs:
            if off <= y - x:
                return x + off
            off -= y - x
        return segs[-1][1]
    return total, at


def word_timings(text: str, letter_idx: list[int], s2w, w_t0, w_t1,
                 t_start: float, t_end: float, sil=()) -> list[dict]:
    """Words of one sentence with start/end. Measured where Whisper heard at least half of
    the word's letters, else spread by grapheme count between measured neighbours."""
    words, k = [], 0
    for tok in text.split():
        nl = len(norm(tok))
        idx = letter_idx[k:k + nl]
        k += nl
        hit = [s2w[i] for i in idx if s2w[i] is not None]
        w = {"text": tok, "graphemes": graphemes(norm(tok) or tok)}
        if nl and len(hit) >= max(1, nl / 2):
            w["start"], w["end"], w["estimated"] = w_t0[min(hit)], w_t1[max(hit)], False
        else:
            w["start"] = w["end"] = None
            w["estimated"] = True
        words.append(w)
    # measured words must be monotonic and inside the sentence; demote outliers
    last = t_start
    for w in words:
        if w["start"] is None:
            continue
        if w["start"] < last - 0.05 or w["end"] > t_end + 0.3 or w["start"] > t_end:
            w["start"] = w["end"] = None
            w["estimated"] = True
            continue
        w["start"] = max(w["start"], last, t_start)
        w["end"] = min(max(w["end"], w["start"] + 0.08), t_end)
        last = w["end"]
    # fill unmeasured runs between anchors in proportion to grapheme count
    i = 0
    while i < len(words):
        if words[i]["start"] is not None:
            i += 1
            continue
        j = i
        while j < len(words) and words[j]["start"] is None:
            j += 1
        a = words[i - 1]["end"] if i > 0 else t_start
        b = words[j]["start"] if j < len(words) else t_end
        b = max(b, a + 0.05 * (j - i))
        total = sum(words[x]["graphemes"] for x in range(i, j))
        speech, at = speech_map(a, b, sil)
        off = 0.0
        for x in range(i, j):
            d = speech * words[x]["graphemes"] / total
            words[x]["start"], words[x]["end"] = at(off + 1e-4), at(off + d)
            off += d
        i = j
    for x, y in zip(words, words[1:]):  # final guard: strictly forward in time
        if y["start"] < x["end"]:
            y["start"] = x["end"]
            y["end"] = min(max(y["end"], y["start"] + 0.03), max(t_end, y["start"] + 0.03))
    for w in words:
        w["start"], w["end"] = round(w["start"], 3), round(w["end"], 3)
        del w["graphemes"]
    return words


def find_script() -> Path:
    p = BASE / "script.txt"
    if p.exists():
        return p
    txts = [t for t in BASE.glob("*.txt") if t.name != "licenses.txt"]
    if len(txts) != 1:
        raise SystemExit(f"cannot pick a script among {txts}")
    return txts[0]


def split_sentences(script: str) -> list[dict]:
    out = []
    for pi, para in enumerate(p.strip() for p in re.split(r"\n\s*\n", script)):
        for s in re.findall(r'.+?(?:[।?!]+["”’]?(?=\s|$)|$)', para):
            s = s.strip()
            if norm(s):
                out.append({"paragraph": pi + 1, "text": s})
    return out


def silences(voice: Path) -> list[tuple[float, float]]:
    log = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(voice), "-af",
         f"silencedetect=n={SILENCE_DB}dB:d={SILENCE_MIN}", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def main() -> None:
    raw = json.loads((BASE / "build" / "whisper_raw.json").read_text(encoding="utf-8"))
    script_path = find_script()
    voice = BASE / "voice.wav"
    sents = split_sentences(script_path.read_text(encoding="utf-8"))
    duration = raw["duration"]
    sil = silences(voice)

    # Whisper character stream: start/end time of every letter
    w_chars, w_t0, w_t1, w_p = [], [], [], []
    for seg in raw["segments"]:
        for w in seg["words"]:
            letters = norm(w["word"])
            n = max(len(letters), 1)
            end = min(w["end"], w["start"] + SEC_PER_LETTER * n + WORD_PAD)
            for i, ch in enumerate(letters):
                w_chars.append(ch)
                w_t0.append(w["start"] + (end - w["start"]) * i / n)
                w_t1.append(w["start"] + (end - w["start"]) * (i + 1) / n)
                w_p.append(w["prob"])

    s_chars, owner = [], []
    for si, s in enumerate(sents):
        for ch in norm(s["text"]):
            s_chars.append(ch)
            owner.append(si)

    sm = difflib.SequenceMatcher(None, "".join(s_chars), "".join(w_chars), autojunk=False)
    s2w = [None] * len(s_chars)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            s2w[a + k] = b + k

    info = []
    for si in range(len(sents)):
        idx = [i for i, o in enumerate(owner) if o == si]
        hits = [s2w[i] for i in idx if s2w[i] is not None]
        match = len(hits) / max(len(idx), 1)
        reliable = match >= 0.5 and len(hits) >= 3
        pos = [k for k, i in enumerate(idx) if s2w[i] is not None]
        info.append({
            "head": pos[0] if pos else len(idx),             # unheard letters at the start
            "tail": len(idx) - 1 - pos[-1] if pos else len(idx),  # ... and at the end
            "match": round(match, 2),
            "prob": round(sum(w_p[h] for h in hits) / len(hits), 2) if hits else 0.0,
            "w0": w_t0[min(hits)] if reliable else None,
            "w1": w_t1[max(hits)] if reliable else None,
            "chars": len(idx),
        })

    # Boundary estimates. Boundary k sits between sentence k-1 and k (k = 1..n-1).
    n = len(sents)
    est = [None] * (n + 1)
    est[0], est[n] = None, None
    for k in range(1, n):
        a, b = info[k - 1], info[k]
        if a["w1"] is not None and b["w0"] is not None and a["w1"] <= b["w0"] + 0.3:
            # split the gap by how much unheard text each side still has to say
            share = (a["tail"] + 1) / (a["tail"] + b["head"] + 2)
            est[k] = a["w1"] + max(b["w0"] - a["w1"], 0) * share
    first = info[0]["w0"] if info[0]["w0"] is not None else 0.0
    last = info[-1]["w1"] if info[-1]["w1"] is not None else duration
    cum = [0]
    for x in info:
        cum.append(cum[-1] + x["chars"])
    anchored = [k for k in range(1, n) if est[k] is not None]
    interpolated = set()
    for k in range(1, n):
        if est[k] is not None:
            continue
        lo = max([j for j in anchored if j < k], default=0)
        hi = min([j for j in anchored if j > k], default=n)
        t_lo = est[lo] if lo else first
        t_hi = est[hi] if hi < n else last
        frac = (cum[k] - cum[lo]) / max(cum[hi] - cum[lo], 1)
        est[k] = t_lo + (t_hi - t_lo) * frac
        interpolated.add(k)
    # keep estimates monotonic
    for k in range(2, n):
        est[k] = max(est[k], est[k - 1] + 0.05)

    sil_mid = [(a + b) / 2 for a, b in sil]
    used = set()

    def snap(t: float, win: float) -> tuple[float, float] | None:
        best, score = None, None
        lo = bisect.bisect_left(sil_mid, t - win - 2)
        for j in range(lo, len(sil)):
            a, b = sil[j]
            if sil_mid[j] > t + win + 2:
                break
            if j in used or b < t - win or a > t + win:
                continue
            d = 0.0 if a <= t <= b else min(abs(a - t), abs(b - t))
            sc = d - 0.6 * min(b - a, 1.5)  # prefer near, then longer pauses
            if score is None or sc < score:
                best, score = j, sc
        if best is None:
            return None
        used.add(best)
        return sil[best]

    starts, ends = [0.0] * n, [0.0] * n
    flags = [[] for _ in range(n)]
    # head / tail: speech starts after the leading silence and ends at the trailing one
    lead = next((b for a, b in sil if a <= 0.05), 0.0)
    starts[0] = lead
    tail = next((a for a, b in sil if b >= duration - 0.05 and a > est[n - 1]), duration)
    ends[-1] = tail
    for k in range(1, n):
        win = WIN_ESTIMATED if k in interpolated else WIN_ANCHORED
        p = snap(est[k], win)
        if p is None:
            ends[k - 1] = starts[k] = round(est[k], 2)
            flags[k - 1].append("no_pause")
            flags[k].append("no_pause")
        else:
            ends[k - 1], starts[k] = p
            off = min(abs(p[0] - est[k]), abs(p[1] - est[k])) if not p[0] <= est[k] <= p[1] else 0
            if off > DRIFT_WARN:
                flags[k - 1].append("drift")
                flags[k].append("drift")
        if k in interpolated:
            flags[k - 1].append("estimated")
            flags[k].append("estimated")

    overrides = {}
    ov_path = BASE / "alignment_overrides.json"
    if ov_path.exists():
        overrides = json.loads(ov_path.read_text(encoding="utf-8")).get("sentences", {})
    manual = set()
    for sid, fix in overrides.items():
        i = int(sid) - 1
        if "start" in fix:
            starts[i] = fix["start"]
        if "end" in fix:
            ends[i] = fix["end"]
        manual.add(i)

    out = []
    for i, s in enumerate(sents):
        f = ["manual"] if i in manual else []
        if info[i]["match"] < MIN_MATCH:
            f.append("low_confidence")
        f += [x for x in dict.fromkeys(flags[i]) if x not in f]
        if ends[i] <= starts[i]:
            f.append("bad_span")
        idx = [k for k, o in enumerate(owner) if o == i]
        words = word_timings(s["text"], idx, s2w, w_t0, w_t1, starts[i], ends[i], sil)
        for wi, fix in overrides.get(str(i + 1), {}).get("words", {}).items():
            w = words[int(wi)]
            w.update({k: fix[k] for k in ("start", "end") if k in fix})
            w["estimated"], w["manual"] = False, True
        out.append({"id": i + 1, "paragraph": s["paragraph"], "text": s["text"],
                    "start": round(starts[i], 2), "end": round(ends[i], 2),
                    "text_match": info[i]["match"], "mean_word_prob": info[i]["prob"],
                    "flags": f, "words": words})

    doc = {"source_script": script_path.name, "voice": voice.name,
           "duration": round(duration, 2), "whisper_model": raw["model"],
           "method": raw.get("method", "") + "; char diff to script; pause-snapped boundaries",
           "flag_legend": {
               "low_confidence": "under 60% of letters matched Whisper's hearing",
               "estimated": "a boundary was interpolated by text length",
               "no_pause": "no pause near a boundary; raw estimate used",
               "drift": f"boundary snapped more than {DRIFT_WARN}s from its estimate",
               "bad_span": "end <= start; needs manual fix",
               "manual": "set by hand in alignment_overrides.json"},
           "words_note": "words[].estimated=false: measured from Whisper word timing; "
                         "true: spread by grapheme count between measured neighbours",
           "sentences": out}
    (BASE / "transcript.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1),
                                          encoding="utf-8")
    matched = sum(1 for x in s2w if x is not None) / len(s2w)
    flagged = [s for s in out if s["flags"]]
    print(f"{len(out)} sentences, overall text match {matched:.0%}, {len(flagged)} flagged")
    for s in flagged:
        print(f"  #{s['id']:>3} {s['start']:7.2f}-{s['end']:7.2f} {','.join(s['flags']):34} "
              f"match={s['text_match']:.2f}  {s['text'][:40]}")


if __name__ == "__main__":
    main()
