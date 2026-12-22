"""Burns Bangla captions into the finished video, in short phrases timed to the voice.
  python tools/captions.py <video folder>            -> video_captions.mp4 (sound copied unchanged)
  python tools/captions.py <video folder> --test 5 60 ...   -> caption_test_N.png at those seconds"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_ep import render
from common import config, workspace
MOST = 34                                      # letters on screen at once (vowel signs not counted)
d = Path(sys.argv[1]).resolve()
font = config(workspace(d))["font"]
n = render.letters


def phrases(text):
    """Break at punctuation first, then into even groups that fit on one line."""
    out = []
    for part in re.findall(r".+?(?:[—–]+|[,;]+[\"”]?|\.{3}[\"”]?|$)\s*", text):
        part = part.strip()
        if not part: continue
        words, k = part.split(), max(1, -(-n(part) // MOST))
        want, line = n(part) / k, ""
        for w in words:
            if line and n(line) + n(w) / 2 > want and n(line) >= 8:
                out.append(line); line = w
            else:
                line = (line + " " + w).strip()
        out.append(line)
    joined = []
    for p in out:                              # no lonely short words
        if joined and (n(p) < 9 or n(joined[-1]) < 9) and n(joined[-1]) + n(p) <= MOST:
            joined[-1] += ("" if joined[-1].endswith("—") else " ") + p
        else:
            joined.append(p)
    return joined


events = []
for s in json.loads((d / "timings.json").read_text(encoding="utf-8"))["sentences"]:
    ps = phrases(s["text"]); a = s["start"]; total = sum(n(p) for p in ps)
    for i, p in enumerate(ps):
        b = a + (s["end"] - s["start"]) * n(p) / total
        z = b + (.12 if i == len(ps) - 1 else 0)
        events.append((a, z, p)); a = b
cache = d / "render_cache"; cache.mkdir(exist_ok=True); render.copy_fonts(cache)
render.ass_file(cache / "captions.ass", 1920, 1080, font,
                [f"Dialogue: 0,{render.ass_time(a)},{render.ass_time(z)},S,{{\\bord5}}{p}\n" for a, z, p in events], 78, 56)
vf = "ass=captions.ass:fontsdir=fonts"
if "--test" in sys.argv:
    def one(t): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", t, "-copyts", "-i", "../video.mp4", "-vf", vf, "-frames:v", "1", "-update", "1", f"../caption_test_{float(t):05.1f}.png"], cwd=cache, check=True)
    with ThreadPoolExecutor(4) as pool: list(pool.map(one, sys.argv[sys.argv.index("--test") + 1:]))
    print(len(events), "captions, longest", max(n(p) for *_, p in events), "letters; shortest", round(min(z - a for a, z, _ in events), 2), "s")
    for a, z, p in events:
        if z - a < .7 or n(p) > MOST: print("  look:", round(a, 1), round(z - a, 2), p)
else:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "../video.mp4", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
                    "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", "../video_captions.mp4"], cwd=cache, check=True)
    print("wrote", d / "video_captions.mp4")
