"""Widen the pauses in a generated narration, for free, without touching the TTS.

  python pace_voice.py <video folder> [--install] [--from S --to S --out NAME]

Settings live in <video folder>/pace.json (written with defaults on first run):
  {"sentence": 0.30, "paragraph": 0.75, "inquote": 0.12, "holds": {"56": 1.5}}
"holds" are the story's deliberate long silences: extra seconds after sentence N.

Without --install: reads voice.wav + timings.json and writes voice_paced.wav, timings_paced.json,
captions_paced.srt. With --install: the TTS output is kept as voice_tts.wav / timings_tts.json /
captions_tts.srt and the paced version becomes voice.wav / timings.json / captions.srt, the
master timeline that mix.py, sound.py and render.py read. Safe to repeat: it always paces from
the TTS copy. After a voice.py regeneration (which rewrites voice.wav unpaced), run --install again.
Silence is inserted at the quietest 10 ms point between two sentences, so no word is cut.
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
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--from", dest="t0", type=float, default=0.0, help="only write this stretch (seconds, paced time)")
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--out", default="voice_paced.wav")
    a = ap.parse_args()
    f = Path(a.folder)
    cfgp = f / "pace.json"
    if not cfgp.exists():
        cfgp.write_text(json.dumps({"sentence": 0.30, "paragraph": 0.75, "inquote": 0.12, "holds": {}}, indent=1))
    cfg = json.loads(cfgp.read_text())
    holds = {int(k): float(v) for k, v in cfg.get("holds", {}).items()}
    cur = json.loads((f / "timings.json").read_text(encoding="utf-8"))
    if "paced" in cur:                     # voice.wav is already a paced master: pace from the TTS copy
        src_wav, src_tm = f / "voice_tts.wav", f / "timings_tts.json"
    else:
        src_wav, src_tm = f / "voice.wav", f / "timings.json"
        if a.install:
            import shutil
            for n in ("voice", "timings", "captions"):
                ext = {"voice": ".wav", "timings": ".json", "captions": ".srt"}[n]
                shutil.copy2(f / (n + ext), f / (n + "_tts" + ext))
            src_wav, src_tm = f / "voice_tts.wav", f / "timings_tts.json"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", src_wav, "-f", "s16le", "-ac", "1",
                          "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
    sents = json.loads(src_tm.read_text(encoding="utf-8"))["sentences"]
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
            extra = cfg["paragraph"]
        elif s["text"].count('"') % 2 == 1 or (s["text"].count('"') == 0 and nxt["text"].endswith('"') and nxt["text"].count('"') == 1):
            extra = cfg["inquote"]         # the sentence opens a quote that the next one continues
        else:
            extra = cfg["sentence"]
        extra += holds.get(s["i"], 0.0)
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
    whole = a.t0 == 0 and a.t1 is None
    wav_out, tm_out, srt_out = ((f / "voice.wav", f / "timings.json", f / "captions.srt") if a.install and whole
                                else (f / a.out, f / "timings_paced.json", f / "captions_paced.srt"))
    t0, t1 = int(a.t0 * SR), int((a.t1 if a.t1 else total) * SR)
    enc = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-",
                          wav_out], input=np.clip(y[t0:t1], -32768, 32767).astype(np.int16).tobytes())
    if enc.returncode:
        sys.exit("ffmpeg failed")
    if whole:
        tm_out.write_text(json.dumps({"duration": round(total, 3), "paced": cfg,
                                                          "sentences": out_s}, ensure_ascii=False, indent=1), encoding="utf-8")
        srt_out.write_text("".join(f"{j+1}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n"
                                                      for j, s in enumerate(out_s)), encoding="utf-8")
    words = sum(len(s["text"].split()) for s in sents)
    print(f"{len(sents)} sentences, {len(ends_para)} paragraphs | {len(x)/SR:.1f}s -> {total:.1f}s "
          f"({total/60:.1f} min, {words/(total/60):.0f} wpm) | wrote {wav_out.name}, holds {holds}")


if __name__ == "__main__":
    main()
