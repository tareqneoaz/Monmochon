"""Step 1a: Bengali ASR of each narration part with word timestamps (faster-whisper large-v3, CPU int8).

ASR text is only used as timing anchors; input/script.txt remains the source of truth.
Usage: python transcribe.py <model_dir> <out_dir> <vad:0|1> <wav> [<wav> ...]
vad=1 splits speech at pauses first (Silero VAD) so long windows are not skipped; timestamps
stay on the original file timeline.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel


def load_16k(path):
    # Decode with system FFmpeg (the bundled PyAV build is incompatible) to 16 kHz mono float32.
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)

PROMPT = ("শফিকুল, সাজ্জাদ, নুসরাত, রফিক, জাহাঙ্গীর চৌধুরী, হাবিব, খলিলুর রহমান, "
          "সাহেব বাজার, লক্ষ্মীপুর, ভাউচার নম্বর ৪১৪, প্রত্যয়নপত্র।")

model_dir, out_dir, use_vad, wavs = sys.argv[1], Path(sys.argv[2]), sys.argv[3] == "1", sys.argv[4:]
out_dir.mkdir(parents=True, exist_ok=True)
model = WhisperModel(model_dir, device="cpu", compute_type="int8", cpu_threads=4)

for wav in wavs:
    name = Path(wav).stem
    out = out_dir / f"{name}.json"
    if out.exists():
        print(f"skip {name} (done)", flush=True)
        continue
    t0 = time.time()
    segments, info = model.transcribe(
        load_16k(wav), language="bn", beam_size=1, word_timestamps=True, vad_filter=use_vad,
        vad_parameters={"min_silence_duration_ms": 400, "speech_pad_ms": 150, "max_speech_duration_s": 20},
        condition_on_previous_text=False, initial_prompt=PROMPT, temperature=0.0)
    segs = []
    for s in segments:
        segs.append({"start": s.start, "end": s.end, "text": s.text, "avg_logprob": s.avg_logprob,
                     "no_speech_prob": s.no_speech_prob,
                     "words": [{"start": w.start, "end": w.end, "word": w.word, "p": w.probability}
                               for w in (s.words or [])]})
        print(f"  {name} {s.end:7.1f}/{info.duration:.1f}s", flush=True)
    out.write_text(json.dumps({"file": wav, "duration": info.duration, "segments": segs},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done {name} in {time.time() - t0:.0f}s", flush=True)
