"""Step 1a (v2): pause-chunked Bengali ASR.

Long-window decoding of this narration skipped most sentences (v1). Here each part is cut at
*measured* pauses (20 ms RMS envelope below PAUSE_DB for >= MIN_PAUSE s) into utterances, merged up
to MAX_CHUNK s, and every chunk is transcribed on its own. Chunk start/end are measurement-based
(not ASR timestamps); ASR text only identifies WHICH script words each chunk contains.

Usage: python transcribe_chunks.py <model_dir> <out_dir> <wav> [<wav> ...]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

SR = 16000
PAUSE_DB = -45.0
MIN_PAUSE = 0.30
MAX_CHUNK = float(__import__("os").environ.get("MAX_CHUNK", "14.0"))
USE_PROMPT = __import__("os").environ.get("USE_PROMPT", "1") == "1"
# v2 finding: Whisper's ~448-token text window is shared with initial_prompt; Bengali needs several tokens
# per character, so 12-14 s chunks were cut off at ~120 chars. Use MAX_CHUNK=6 USE_PROMPT=0.
MIN_CHUNK = 0.6
PROMPT = ("শফিকুল, সাজ্জাদ, নুসরাত, রফিক, জাহাঙ্গীর চৌধুরী, হাবিব, খলিলুর রহমান, "
          "সাহেব বাজার, লক্ষ্মীপুর, ভাউচার নম্বর ৪১৪, প্রত্যয়নপত্র।")


def load_16k(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def speech_runs(x):
    hop = int(0.02 * SR)
    n = len(x) // hop
    db = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)
    speech = db > PAUSE_DB
    runs, i = [], 0
    while i < n:
        if speech[i]:
            j = i
            while j < n and speech[j]:
                j += 1
            runs.append([i * 0.02, j * 0.02])
            i = j
        else:
            i += 1
    # merge runs separated by short (non-pause) gaps
    merged = []
    for r in runs:
        if merged and r[0] - merged[-1][1] < MIN_PAUSE:
            merged[-1][1] = r[1]
        else:
            merged.append(r)
    return merged


def chunks_from(runs):
    out = []
    for r in runs:
        if out and (r[1] - out[-1][0] <= MAX_CHUNK or r[1] - r[0] < MIN_CHUNK):
            out[-1][1] = r[1]
        else:
            out.append(list(r))
    return out


model_dir, out_dir, wavs = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
out_dir.mkdir(parents=True, exist_ok=True)
model = WhisperModel(model_dir, device="cpu", compute_type="int8", cpu_threads=4)

for wav in wavs:
    name = Path(wav).stem
    out = out_dir / f"{name}.json"
    if out.exists():
        print(f"skip {name} (done)", flush=True)
        continue
    t0 = time.time()
    x = load_16k(wav)
    chunks = chunks_from(speech_runs(x))
    res = []
    for k, (a, b) in enumerate(chunks):
        seg = x[max(0, int((a - 0.1) * SR)):min(len(x), int((b + 0.1) * SR))]
        segments, _ = model.transcribe(seg, language="bn", beam_size=1, without_timestamps=True,
                                       vad_filter=False, condition_on_previous_text=False,
                                       initial_prompt=PROMPT if USE_PROMPT else None, temperature=0.0)
        text = "".join(s.text for s in segments).strip()
        res.append({"start": round(a, 3), "end": round(b, 3), "text": text})
        if k % 20 == 0:
            print(f"  {name} chunk {k + 1}/{len(chunks)} @ {b:.1f}s", flush=True)
    out.write_text(json.dumps({"file": wav, "duration": len(x) / SR, "method": "pause-chunked",
                               "params": {"pause_db": PAUSE_DB, "min_pause": MIN_PAUSE,
                                          "max_chunk": MAX_CHUNK, "prompt": USE_PROMPT}, "chunks": res},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"done {name}: {len(res)} chunks in {time.time() - t0:.0f}s", flush=True)
