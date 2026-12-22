"""Mix the episode, then measure how far the voice sits above everything else in every sentence.
  python voice_clarity.py <engine scripts folder> <video folder> [--from S --to S]"""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, sys.argv.pop(1))
import numpy as np
import mix
from common import read_json, duration, run as real_run
folder = Path(sys.argv[1]).resolve()
bg = folder / "background_check.f32"


def run(cmd, cwd=None):                       # also make the same mix with the voice muted
    if any(str(c).endswith("premix.wav") for c in cmd) and "-filter_complex" in cmd:
        c = [str(x) for x in cmd]
        i = c.index("-filter_complex") + 1
        c[i] = c[i].replace("asplit=2[voice][key]", "asplit=2[v0][key];[v0]volume=0[voice]")
        c = c[:c.index("-map") + 2] + ["-t", c[c.index("-t", c.index("-map")) + 1], "-ac", "1", "-ar", "16000", "-f", "f32le", str(bg)]
        real_run(c)
    return real_run(cmd, cwd)


mix.run = run
mix.main()
b = np.fromfile(bg, np.float32); bg.unlink()
v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(folder / "voice.wav"), "-ar", "16000", "-f", "f32le", "-"],
                                 capture_output=True).stdout, np.float32)


def speech_band(x):                           # 300-4000 Hz, where words are understood
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / 16000)
    X[(f < 300) | (f > 4000)] = 0
    return np.fft.irfft(X, len(x))


v, b = speech_band(v), speech_band(b)
db = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12)
rows = []
for s in read_json(folder / "timings.json")["sentences"]:
    i, j = int(s["start"] * 16000), int(s["end"] * 16000)
    worst = min(db(v[k:k + 3200]) - db(b[k:k + 3200]) for k in range(i, max(i + 1, j - 3200), 1600)
                if db(v[k:k + 3200]) > -40)
    rows.append((db(v[i:j]) - db(b[i:j]), worst, s["i"]))
print(f"voice above background in the speech band: lowest sentence {min(rows)[0]:.0f} dB, median {np.median([r[0] for r in rows]):.0f} dB")
print("closest sentences (average, worst 0.2 s, number):", [(round(a), round(w), n) for a, w, n in sorted(rows)[:6]])
print("worst moments:", [(round(w), n) for a, w, n in sorted(rows, key=lambda r: r[1])[:8]])
