"""Widen the pauses in a generated narration, for free, without touching the TTS.

  python pace_voice.py <video folder> [--sentence 0.30] [--paragraph 0.75] [--inquote 0.12] [--from S --to S --out NAME]

Reads voice.wav + timings.json + script.txt (all kept untouched) and writes
voice_paced.wav and timings_paced.json (and captions_paced.srt). Silence is inserted at the
quietest 10 ms point between two sentences, so no word is cut. Run it again after any
voice regeneration, since voice.py rebuilds voice.wav from its parts.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path
import numpy as np

SR = 48000


def paragraphs(text):
    paras = []
    for block in re.split(r"\n\s*\n|\r?\n", text.strip()):
        block = block.strip()
        if block:
            parts = re.findall(r".+?(?:[।!?…]+[\"”’')]*(?=\s|$)|$)", block)
            paras.append([p.strip() for p in parts if p.strip()])
    return paras


def srt_time(t):
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--sentence", type=float, default=0.30, help="seconds added between sentences")
    ap.add_argument("--paragraph", type=float, default=0.75, help="seconds added at a paragraph end")
    ap.add_argument("--inquote", type=float, default=0.12, help="seconds added between sentences of one quote")
    ap.add_argument("--from", dest="t0", type=float, default=0.0, help="only write this stretch (seconds, paced time)")
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--out", default="voice_paced.wav")
    a = ap.parse_args()
    f = Path(a.folder)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f / "voice.wav", "-f", "s16le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    sents = json.loads((f / "timings.json").read_text(encoding="utf-8"))["sentences"]
    ends_para, n = set(), 0
    for p in paragraphs((f / "script.txt").read_text(encoding="utf-8-sig")):
        n += len(p)
        ends_para.add(n)
    if n != len(sents):
        sys.exit(f"script has {n} sentences but timings.json has {len(sents)}: regenerate first")

    frame = SR // 100
    pieces, shifts, cursor, added = [], [], 0, 0.0
    for k, s in enumerate(sents):
        shifts.append(added)
        if k + 1 == len(sents):
            break
        nxt = sents[k + 1]
        if s["i"] in ends_para:
            extra = a.paragraph
        elif s["text"].count('"') % 2 == 1 or (s["text"].count('"') == 0 and nxt["text"].endswith('"') and nxt["text"].count('"') == 1):
            extra = a.inquote          # the sentence opens a quote that the next one continues
        else:
            extra = a.sentence
        lo = int(max(s["end"] - 0.05, 0) * SR)
        hi = int(min(nxt["start"] + 0.10, len(x) / SR) * SR)
        if hi - lo < frame:
            lo, hi = int(s["end"] * SR) - frame, int(s["end"] * SR) + frame
        win = x[lo:hi]
        nfr = max(1, len(win) // frame)
        rms = [np.sqrt(np.mean(win[j * frame:(j + 1) * frame] ** 2) + 1e-9) for j in range(nfr)]
        cut = lo + int(np.argmin(rms)) * frame + frame // 2
        pieces.append(x[cursor:cut])
        pieces.append(np.zeros(int(extra * SR), dtype=np.float32))
        cursor = cut
        added += extra
    pieces.append(x[cursor:])
    y = np.concatenate(pieces)

    out_s = [dict(s, start=round(s["start"] + sh, 3), end=round(s["end"] + sh, 3)) for s, sh in zip(sents, shifts)]
    total = len(y) / SR
    t0, t1 = int(a.t0 * SR), int((a.t1 if a.t1 else total) * SR)
    enc = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          f / a.out], input=np.clip(y[t0:t1], -32768, 32767).astype(np.int16).tobytes())
    if enc.returncode:
        sys.exit("ffmpeg failed")
    if a.t0 == 0 and a.t1 is None:
        (f / "timings_paced.json").write_text(json.dumps({"duration": round(total, 3), "paced": vars(a),
                                                          "sentences": out_s}, ensure_ascii=False, indent=1), encoding="utf-8")
        (f / "captions_paced.srt").write_text("".join(f"{j+1}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n"
                                                      for j, s in enumerate(out_s)), encoding="utf-8")
    words = sum(len(s["text"].split()) for s in sents)
    print(f"{len(sents)} sentences, {len(ends_para)} paragraphs | {len(x)/SR:.1f}s -> {total:.1f}s "
          f"({total/60:.1f} min, {words/(total/60):.0f} wpm) | wrote {a.out}")


if __name__ == "__main__":
    main()
