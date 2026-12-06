"""Retry anomalous chunks (Latin-script output, cut-off text or < 5 Bengali chars/s) with a short
Bengali-script prompt and beam 5. A retry replaces the original text only if it has more Bengali
characters. Edits <asr_dir>/<part>.json in place and records each retry under "retries".

Usage: python retry_chunks.py <model_dir> <asr_dir> <parts_dir>
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

model_dir, asr_dir, parts_dir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
SR = 16000
K = re.compile(r"[ঀ-৿]")
LAT = re.compile(r"[A-Za-z]")
PROMPT = "আমি শফিকুল। বাংলা গল্প।"
model = WhisperModel(model_dir, device="cpu", compute_type="int8", cpu_threads=4)
for p in ["s1", "s2", "s3", "s4", "s5"]:
    f = asr_dir / f"{p}.json"
    d = json.loads(f.read_text(encoding="utf-8"))
    bad = [i for i, c in enumerate(d["chunks"])
           if LAT.search(c["text"]) or c["text"].endswith("�")
           or len(K.findall(c["text"])) / (c["end"] - c["start"]) < 5]
    if not bad or "retries" in d:
        continue
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(parts_dir / f"{p}.wav"), "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], check=True, capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    d.setdefault("retries", [])
    for i in bad:
        c = d["chunks"][i]
        seg = x[max(0, int((c["start"] - 0.1) * SR)):int((c["end"] + 0.1) * SR)]
        segs, _ = model.transcribe(seg, language="bn", beam_size=5, without_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False, initial_prompt=PROMPT, temperature=0.0)
        t = "".join(s.text for s in segs).strip()
        keep = len(K.findall(t)) > len(K.findall(c["text"])) and not LAT.search(t)
        d["retries"].append({"chunk": i, "old": c["text"], "new": t, "kept": keep})
        if keep:
            c["text"] = t
        print(p, i, "kept" if keep else "orig", t[:70], flush=True)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
