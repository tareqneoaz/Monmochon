"""The three thumbnails of episode 001. Run: python thumbs.py"""
import subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent.parent / "tools"))
import render_ep
from render_ep import kit, render
from common import config, workspace
W, H = 1280, 720
VIEW = [0, 0, 1, 1]                             # what the camera sees, so the cupboard can be placed inside the picture


def cupboard(cv, p):
    x, y, w, h = VIEW
    wood = kit.mix("#8a5f45", p.wall, .25)
    kit.rect(cv, 0, 0, kit.W, kit.H, p.wall)
    l, r, top, base = x + .025 * w, x + .555 * w, y + .03 * h, y + .575 * h
    kit.rect(cv, l - 9, top - 9, r - l + 18, base - top + 22, wood, 4)
    kit.rect(cv, l, top, r - l, base - top, kit.shade(wood, .62))
    step, s = (r - l) / 3, (r - l) / 3 / 142 * .86
    mid = (top + base) / 2
    kit.rect(cv, l, mid, r - l, 6, wood)
    for i, name in enumerate(render_ep.SHELF):
        render_ep.tiny(cv, name, l + step * (i % 3 + .5), (mid if i < 3 else base) - 36 * s, s)


render_ep.kit.SETS["cupboard"] = (cupboard, None)
render_ep.kit.LIGHT_AT["cupboard"] = (900, 330)
A = lambda who, face, **k: dict(id=who, x=.5, face=face, arms="show", **k)
THUMBS = [
    ("A", dict(set="cupboard", light="warm", frame="close", actors=[A("rafiq", "sad", turn=-.1, look=-.2, holds="saree_blue")]), [r"{\c&H00FFFFFF}অথচ {\c&H0066D1FF}৬৫০", r"{\c&H0066D1FF}টাকারটা {\c&H00FFFFFF}যত্নে"]),
    ("B", dict(set="cupboard", light="day", frame="close", actors=[A("nabila", "sad", turn=-.1, look=.1, holds="saree_blue")]), ["একটাও", "পরেনি কেন?"]),
    ("C", dict(set="bedroom_out", light="blue", frame="close", actors=[A("rafiq", "sad", turn=-.1, look=-.3, holds="diary")]), ["কোন", "১১ দিন?"]),
]
font = config(workspace(here))["font"]
data, people = render.load(here)
for q in people.values(): q.blinks = False
canvas, cache = render.Canvas(W, H), here / "render_cache"
cache.mkdir(exist_ok=True); render.copy_fonts(cache)
for letter, shot, words in THUMBS:
    cx, cy, vw, vh = render.camera(shot, people, 1.0, False, "left", True, 0.0)
    VIEW[:] = [cx - vw / 2, cy - vh / 2, vw, vh]
    canvas.draw(shot, people, 0.0, 1.0, W, H, data.get("hero_prop"), thumb=True, side="left")
    canvas.save(cache / "base.png")
    big = letter == "C"
    size, step, y = (190, 205, 170) if big else (128, 132, 432)
    ev = [f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\an7\\pos(40,{y + i * step})\\fs{render.type_size(font, size)}\\c&H{'0066D1FF' if i == (1 if big else 0) else '00FFFFFF'}\\bord13\\q2}}{t}\n"
          for i, t in enumerate(words)]
    render.ass_file(cache / "t.ass", W, H, font, ev, 100)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "base.png", "-vf", "ass=t.ass:fontsdir=fonts", "-frames:v", "1", "-update", "1", str(here / f"thumbnail_{letter}.png")], cwd=cache, check=True)
