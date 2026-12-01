"""Step 1a: raw Whisper transcription with word timestamps -> build/whisper_raw.json.

The voice is cut at its own pauses into clips of at most MAX_CHUNK seconds and each clip is
transcribed on its own (a single full pass made Whisper skip whole 30 s windows in Bengali).
Word times are shifted back to the original timeline.
Cached: skipped if the output already exists (delete it to force a re-run).
Usage: python transcribe.py [--model large-v3]
"""
import argparse
import json
import subprocess
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

BASE = Path(__file__).resolve().parent
OUT = BASE / "build" / "whisper_raw.json"
SR = 16000
MAX_CHUNK = 14.0
MIN_GAP = 0.18  # s of silence (-40 dB) counted as a pause


def pauses(path: str) -> list[tuple[float, float]]:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af",
                          f"silencedetect=n=-40dB:d={MIN_GAP}", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    import re
    st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    return list(zip(st, en))


def chunks(duration: float, sil: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Cut points at pause midpoints; greedily pack speech into clips <= MAX_CHUNK."""
    cuts = [(a + b) / 2 for a, b in sil if 0 < (a + b) / 2 < duration]
    out, start, last = [], 0.0, 0.0
    for c in cuts + [duration]:
        if c - start > MAX_CHUNK and last > start:
            out.append((start, last))
            start = last
        last = c
    out.append((start, duration))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="large-v3")
    ap.add_argument("--voice", default=str(BASE / "voice.wav"))
    args = ap.parse_args()
    if OUT.exists():
        print(f"cached: {OUT.relative_to(BASE)}")
        return
    OUT.parent.mkdir(exist_ok=True)
    t0 = time.time()
    model = WhisperModel(args.model, device="cpu", compute_type="int8", cpu_threads=4)
    # decode with ffmpeg (16 kHz mono float) instead of PyAV
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", args.voice, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, dtype=np.float32)
    duration = len(audio) / SR
    clips = chunks(duration, pauses(args.voice))
    data = {"model": args.model, "language": "bn", "duration": duration,
            "method": f"per-clip (<= {MAX_CHUNK}s at pauses)", "clips": clips, "segments": []}
    for c0, c1 in clips:
        segments, _ = model.transcribe(
            audio[int(c0 * SR):int(c1 * SR)], language="bn", beam_size=5,
            word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
        for s in segments:
            data["segments"].append({
                "start": c0 + s.start, "end": c0 + s.end, "text": s.text,
                "avg_logprob": s.avg_logprob,
                "words": [{"start": c0 + w.start, "end": c0 + w.end, "word": w.word,
                           "prob": w.probability} for w in (s.words or [])],
            })
            print(f"{c0 + s.start:7.2f}-{c0 + s.end:7.2f} {s.text}", flush=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done in {time.time() - t0:.0f}s -> {OUT.relative_to(BASE)}")


if __name__ == "__main__":
    main()
