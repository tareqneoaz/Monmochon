"""Two thumbnails (1280x720 JPG): a frame rendered from layers/ + the title in Hind Siliguri SemiBold (Bone).
Usage: thumbnails.py   -> final/thumbnail_1.jpg, final/thumbnail_2.jpg"""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from layers_io import load_renderer
from compose import cam_from_shot, finish

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TITLE = "নিখুঁত পাপ"
BONE = (241, 235, 221)
FONT = os.path.join(ROOT, "fonts", "HindSiliguri-SemiBold.ttf")
# (shot, time fraction, title anchor x, y (1920x1080), font px, align)
THUMBS = [("S001", 0.6, 150, 700, 190, "left"), ("S339", 0.92, 120, 800, 170, "left")]


def main():
    shots = {s["id"]: s for s in json.load(open(os.path.join(ROOT, "shot_list.json")))["shots"]}
    os.makedirs(os.path.join(ROOT, "final"), exist_ok=True)
    for k, (sid, f, x, y, px, al) in enumerate(THUMBS, 1):
        s = shots[sid]
        r = load_renderer(sid, s)
        img = Image.fromarray(finish(r.frame_linear(s["duration"] * f, cam_from_shot(s), s["duration"]), 11, 0.010))
        font = ImageFont.truetype(FONT, px, layout_engine=ImageFont.Layout.RAQM)
        shadow = Image.new("L", img.size, 0)
        ImageDraw.Draw(shadow).text((x, y), TITLE, font=font, fill=200, language="bn")
        shadow = shadow.filter(ImageFilter.GaussianBlur(18))
        img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, shadow)
        ImageDraw.Draw(img).text((x, y), TITLE, font=font, fill=BONE, language="bn")
        out = os.path.join(ROOT, "final", f"thumbnail_{k}.jpg")
        img.resize((1280, 720), Image.LANCZOS).save(out, quality=92)
        print(out)


if __name__ == "__main__":
    main()
