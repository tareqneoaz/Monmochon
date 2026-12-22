"""Is there real, phone-audible music in every section of a generated score?  python check_score.py <video folder>"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from soundstage import *
d = Path(sys.argv[1]) / "sounds/music"
s = load(d / "score.mp3")
print(f"score {s.shape[1]/SR:.1f}s")
for k, v in json.loads((d / "score.json").read_text())["sections"].items():
    z = s[:, int(v["start"] * SR):int((v["start"] + v["seconds"]) * SR)]
    h = on_phone(z)
    line = [round(rms_db(h[:, i:i + 2 * SR])) for i in range(0, h.shape[1] - SR, 2 * SR)]
    ok = rms_db(h) - rms_db(z) > -6 and note_starts(z) >= 1.5
    print(f"{'OK  ' if ok else 'WEAK'} {k:14} phone {rms_db(h)-rms_db(z):+.0f} dB, notes per 10 s {note_starts(z):.1f}, level every 2 s {line}")
