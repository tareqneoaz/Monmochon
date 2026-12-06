"""Independent spot-check of transcript.json: cut each sampled sentence window out of its part,
transcribe only that slice, and score how much of the script sentence appears in it.

score = share of the sentence's normalised characters found (in order) in the slice's ASR text.
A wrong window gives a low score; ASR spelling noise alone typically keeps it >= ~0.5.

Usage: python verify_alignment.py <model_dir> <transcript.json> <parts_dir> <out.json> [n_random]
"""
import json
import random
import re
import subprocess
import sys
import unicodedata
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

model_dir, tpath, parts_dir, out_path = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
n_random = int(sys.argv[5]) if len(sys.argv) > 5 else 40
SR = 16000
KEEP = re.compile(r"[ঀ-৿]")
DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")


def norm(t):
    return "".join(c for c in unicodedata.normalize("NFC", t).translate(DIGITS) if KEEP.match(c))


d = json.loads(tpath.read_text(encoding="utf-8"))
S = d["sentences"]
offs = {p["part"]: p["offset"] for p in d["timeline"]["parts"]}
K = re.compile(r"[ঀ-৿]")
rate = lambda r: len(K.findall(r["text"])) / (r["end"] - r["start"])
random.seed(7)
pick = sorted(set(random.sample(range(len(S)), n_random)) |
              {i for i, r in enumerate(S) if rate(r) > 30 or r["alignment_status"] == "estimated" and random.random() < 0.15})
audio = {}
model = WhisperModel(model_dir, device="cpu", compute_type="int8", cpu_threads=4)
res = []
for i in pick:
    r = S[i]
    p = r["part"]
    if p not in audio:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(parts_dir / f"{p}.wav"), "-ac", "1", "-ar",
                              str(SR), "-f", "f32le", "-"], check=True, capture_output=True).stdout
        audio[p] = np.frombuffer(raw, dtype=np.float32)
    a, b = r["start"] - offs[p], r["end"] - offs[p]
    seg = audio[p][max(0, int((a - 0.05) * SR)):int((b + 0.05) * SR)]
    segs, _ = model.transcribe(seg, language="bn", beam_size=1, without_timestamps=True, vad_filter=False,
                               condition_on_previous_text=False, temperature=0.0)
    hyp = "".join(s.text for s in segs).strip()
    ref = norm(r["text"])
    m = sum(n for _, _, n in SequenceMatcher(None, ref, norm(hyp), autojunk=False).get_matching_blocks())
    res.append({"sentence_id": r["sentence_id"], "status": r["alignment_status"], "start": r["start"],
                "end": r["end"], "score": round(m / max(len(ref), 1), 3), "text": r["text"], "asr": hyp})
    print(r["sentence_id"], r["alignment_status"], round(m / max(len(ref), 1), 2), flush=True)
sc = [x["score"] for x in res]
summary = {"n": len(res), "score_ge_0.5": sum(x >= 0.5 for x in sc), "score_lt_0.3": sum(x < 0.3 for x in sc),
           "median": float(np.median(sc))}
out_path.write_text(json.dumps({"summary": summary, "checks": res}, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(summary))
