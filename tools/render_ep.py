"""Runs the Monmochon Engine renderer with extra drawings, without changing the engine itself.
  python tools/render_ep.py <video folder> --check | --preview | --draft | (nothing for the final video)
Adds: props and sets listed below, people sitting on the floor (cast "drop"), and shots that begin
in the middle of a sentence ("begin": seconds)."""
import glob, json, math, os, sys
from pathlib import Path
ENGINE = os.environ.get("MONMOCHON_ENGINE") or (glob.glob(
    "/root/.claude/plugins/synced/*/monmochon-engine*/skills/monmochon-engine/scripts") or [""])[0]
sys.path.insert(0, ENGINE)
import skia
import kit, render
from kit import RED, RED_D, fill, line, mix, oval, path, rect, shade, stroke
from common import sha

ART = Path(__file__).resolve().parent.parent / "videos/001-chhoyta-shari/art"
SKY, SKY_D, CLOTH = "#86bcd6", "#5f97b4", "#ece8dd"
_last = json.loads((ART.parent / "timings.json").read_text(encoding="utf-8"))["sentences"][-1]["end"]
RIBBON = (_last + .35, _last + 2.9)           # the last ribbon is pulled together with its sound
WOMAN_SKIN = "#d29c76"
BOXES = {"gift_plum": "#6d4560", "gift_gold": "#c39a4a", "gift_green": "#4f7a68", "gift_teal": "#3f7082",
         "gift_grey": "#8b8fa3", "gift_cream": "#d9c8a4", "gift_jamdani": "#efe3c8"}
_img = {}


def picture(name):
    if name not in _img:
        _img[name] = skia.Image.open(str(ART / name))
    return _img[name]


def bow(cv, x, y, s=1.0):
    fill(cv, f"M {x} {y} Q {x-34*s} {y-30*s} {x-38*s} {y-4*s} Q {x-32*s} {y+12*s} {x} {y} Z", RED)
    fill(cv, f"M {x} {y} Q {x+34*s} {y-30*s} {x+38*s} {y-4*s} Q {x+32*s} {y+12*s} {x} {y} Z", RED)
    oval(cv, x, y, 8 * s, 7 * s, RED_D)


def gift(cv, colour, tag=False, ribbon=True):
    rect(cv, -66, -26, 132, 62, colour, 4)
    rect(cv, -71, -40, 142, 22, mix(colour, "#ffffff", 0.16), 4)
    rect(cv, -66, -18, 132, 5, shade(colour, 0.35))
    if ribbon:
        rect(cv, -9, -40, 18, 76, RED)
        rect(cv, -9, -18, 18, 5, RED_D)
        bow(cv, 0, -43)
    if tag:
        line(cv, "M 44 -20 L 50 2", "#e9e1cc", 2)
        rect(cv, 36, 2, 30, 20, "#f4f1e8", 3)
        rect(cv, 41, 8, 20, 3, "#8c8574"); rect(cv, 41, 14, 14, 3, "#8c8574")


def folded(cv, c, d, border):
    for i in range(3):
        rect(cv, -70 + i * 3, 14 - i * 20, 140 - i * 6, 21, c if i % 2 == 0 else mix(c, d, 0.35), 9)
    rect(cv, -64, -26, 128, 7, border, 3)
    line(cv, "M -58 5 L 58 5", d, 2, 0.6)
    line(cv, "M -56 25 L 58 25", d, 2, 0.6)


def pull(t):
    return render.ease((t - RIBBON[0]) / (RIBBON[1] - RIBBON[0]))


def hand(cv, x, y, side, skin=WOMAN_SKIN):
    line(cv, f"M {x + side*70} {y+130} Q {x+side*50} {y+50} {x+side*8} {y+8}", shade(skin, 0.12), 25)
    oval(cv, x, y, 19, 15, skin)


def extra_prop(cv, kind, t):
    if kind in BOXES:
        gift(cv, BOXES[kind], tag=kind in ("gift_gold", "gift_teal", "gift_grey"))
    elif kind == "gift_last":                 # the seventh box: her hand pulls the ribbon loose
        k = pull(t)
        gift(cv, BOXES["gift_jamdani"], ribbon=False)
        for y in (0, 14, 28):
            for x in range(-54, 60, 18):
                oval(cv, x, y, 2.4, 2.4, "#b89b5e", 0.7)
        drop = 26 * k
        if k < 0.98:
            rect(cv, -9, -40, 18, 76 * (1 - k), RED)
            cv.save(); cv.translate(0, -43); cv.scale(max(0.05, 1 - k * 1.05), max(0.05, 1 - k)); bow(cv, 0, 0); cv.restore()
        hx, hy = 34 + 74 * k, -40 + drop
        line(cv, f"M {-60*k} {-41+4*k} Q {20*k} {-58+30*k} {hx} {hy}", RED, 11)
        line(cv, f"M {hx} {hy} Q {hx+10} {hy+30} {hx-8} {hy+30+44*k}", RED, 11)
        hand(cv, hx, hy, 1)
        hand(cv, -72, 22, -1)
    elif kind == "saree_blue":
        folded(cv, SKY, SKY_D, "#e8dcc0")
    elif kind == "saree_white":               # the blue saree wrapped in white cloth
        rect(cv, -64, -24, 128, 56, SKY, 9)
        fill(cv, "M -74 40 L -70 -18 Q -40 -34 -8 -16 L 18 40 Z", CLOTH)
        fill(cv, "M 76 40 L 72 -6 Q 48 -14 30 4 L 6 40 Z", shade(CLOTH, 0.10))
        line(cv, "M -54 -14 Q -30 6 -18 36", shade(CLOTH, 0.25), 2.5)
    elif kind == "saree_tant":
        folded(cv, "#b9a58a", "#8f7b60", "#5f7f6a")
    elif kind == "diary":
        cv.rotate(-5)
        rect(cv, -36, -48, 74, 98, "#dcd2b8", 4)
        rect(cv, -40, -52, 74, 98, "#7a6a58", 5)
        rect(cv, -40, -52, 11, 98, "#5d5044", 4)
        rect(cv, -18, -32, 40, 18, "#cfc3a6", 2)
        line(cv, "M 36 -40 L 36 40", "#4d4238", 3)
    elif kind.startswith("page_"):
        cv.rotate(-2)
        rect(cv, -54, -66, 112, 134, "#5d5044", 5)
        rect(cv, -48, -62, 102, 126, "#efe7d2", 3)
        for i in range(9):
            line(cv, f"M -40 {-34+i*11.5} L 46 {-34+i*11.5}", "#a9b7c2", 0.8, 0.7)
        line(cv, "M -47 -60 L -47 62", "#c9bd9f", 4)
        im = picture(kind + ".png")
        cv.drawImageRect(im, skia.Rect.MakeXYWH(-42, -58, 92, 92 * im.height() / im.width()),
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
                         skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kMultiply))
    elif kind == "covered_food":
        oval(cv, 0, 22, 74, 14, "#b9c0c6")
        fill(cv, "M -58 20 Q -52 -34 0 -36 Q 52 -34 58 20 Z", "#8d98a3")
        fill(cv, "M 8 -34 Q 50 -30 58 20 L 20 20 Q 30 -10 8 -34 Z", "#74808c")
        oval(cv, 0, -40, 8, 7, "#59646e")
    elif kind == "bowl":
        oval(cv, 0, -6, 46, 13, "#efe6cf")
        fill(cv, "M -50 -6 Q -44 34 0 36 Q 44 34 50 -6 Q 0 12 -50 -6 Z", "#9fb0bd")
        for x in (-16, 4, 18):
            oval(cv, x, -7, 4, 2.4, "#a97844")
    elif kind == "fuchka":
        oval(cv, 0, 16, 72, 18, "#cfd5da")
        for x, y in ((-40, 4), (-13, 8), (14, 8), (41, 4), (-26, -12), (2, -10), (28, -12)):
            oval(cv, x, y, 15, 13, "#c98f45"); oval(cv, x, y - 6, 7, 4, "#5d4a2c")
    elif kind == "khichuri":
        oval(cv, 0, 10, 78, 24, "#d6dbe0"); oval(cv, -10, 2, 46, 17, "#d9a441")
        oval(cv, 34, 2, 24, 11, "#f3ead6"); oval(cv, 34, 1, 9, 5, "#e2a02f")
    elif kind == "phone_down":
        fill(cv, "M -46 8 L 34 -10 L 50 4 L -30 24 Z", "#252b38")
        oval(cv, 26, -1, 5, 3, "#4a5366")
    elif kind == "phone_ring":
        cv.translate(3 * math.sin(t * 60) * (1 if math.sin(t * 5) > 0 else 0), 0)
        fill(cv, "M -46 8 L 34 -10 L 50 4 L -30 24 Z", "#10141d")
        fill(cv, "M -38 8 L 32 -7 L 42 3 L -28 19 Z", "#bfe0f2")
    elif kind == "umbrella":
        line(cv, "M 0 -40 L 0 74", "#3a3f4c", 2.6)
        fill(cv, "M -92 -14 Q -76 -72 0 -76 Q 76 -72 92 -14 Q 70 -26 50 -15 L 36 -26 L 24 -13 Q 0 -26 -24 -13 Q -48 -26 -92 -14 Z", "#3d4660")
        fill(cv, "M 0 -76 Q 76 -72 92 -14 Q 70 -26 50 -15 Q 38 -56 0 -76 Z", "#303850")
        line(cv, "M 50 -15 L 60 6", "#8a90a0", 1.6)
    elif kind == "car":
        fill(cv, "M -96 20 L -92 -8 Q -60 -14 -44 -44 L 34 -44 Q 56 -20 90 -8 L 96 20 Z", "#59708a")
        fill(cv, "M -56 -12 L -38 -37 L -8 -37 L -8 -12 Z", "#c9d9e4"); fill(cv, "M 0 -12 L 0 -37 L 30 -37 L 50 -12 Z", "#c9d9e4")
        for x in (-54, 54):
            oval(cv, x, 22, 18, 18, "#14171f"); oval(cv, x, 22, 8, 8, "#8d98a3")
        oval(cv, 90, 2, 5, 5, "#ffe3a0")
    elif kind == "tag":
        line(cv, "M -4 -66 Q 12 -46 -6 -28", "#d8ccb0", 3)
        fill(cv, "M -50 -8 L -26 -34 L 14 -34 L 38 -8 L 38 60 L -50 60 Z", "#f4f1e8")
        oval(cv, -6, -20, 6, 6, "#8c8574")
        im = picture("tag.png")
        cv.drawImageRect(im, skia.Rect.MakeXYWH(-42, -2, 72, 72 * im.height() / im.width()),
                         skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear),
                         skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kMultiply))


NEW = (*BOXES, "gift_last", "saree_blue", "saree_white", "saree_tant", "diary", "page_title", "page_feb", "page_jul",
       "page_oct", "covered_food", "bowl", "fuchka", "khichuri", "phone_down", "phone_ring", "umbrella", "car", "tag")
_draw = kit.draw_prop


def draw_prop(cv, kind, x, y, s=1.0, hero=False, t=0.0):
    if kind not in NEW:
        return _draw(cv, kind, x, y, s, hero, t)
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    extra_prop(cv, kind, t)
    cv.restore()


kit.draw_prop = draw_prop
kit.PROPS = (*kit.PROPS, *NEW)

# ---------------------------------------------------------------- people
_init, _legs, _pdraw, _head_xy = kit.Person.__init__, kit.Person._legs, kit.Person.draw, kit.Person.head_xy


def init(self, spec, seed=1):
    _init(self, spec, seed)
    self.drop = spec.get("drop", 0)


def legs(self, cv, pose):
    if pose == "sit" and self.drop:           # cross-legged on the floor
        c = self._lower()
        oval(cv, 0, -112, 150, 48, shade(c, 0.2))
        cv.drawPath(path("M -70 -140 Q -170 -110 -20 -84"), stroke(c, 50))
        cv.drawPath(path("M 70 -140 Q 170 -110 20 -84"), stroke(shade(c, 0.12), 50))
        return
    _legs(self, cv, pose)


kit.Person.__init__ = init
kit.Person._legs = legs
kit.Person.draw = lambda self, cv, x, ground, *a, **k: _pdraw(self, cv, x, ground + self.drop, *a, **k)
kit.Person.head_xy = lambda self, x, ground, pose, s: _head_xy(self, x, ground + self.drop, pose, s)


# a rainy afternoon: like "blue" but without moon, stars or lit windows
kit.LIGHTS["storm"] = ("#56707c", "#668290", "#3a4c56", "#8199a6", "#2b3a43", "#d3e2e6", 0.35, 0.50)


# ---------------------------------------------------------------- sets
def tiny(cv, kind, x, y, s):
    draw_prop(cv, kind, x, y, s)


SHELF = ("gift_plum", "gift_gold", "gift_green", "gift_teal", "gift_grey", "gift_cream")


def almirah_open(cv, p, full):
    dark = shade(p.frame, 0.25)
    rect(cv, 140, 300, 300, 560, p.frame, 10)
    rect(cv, 158, 320, 264, 508, dark)
    fill(cv, "M 158 320 L 84 344 L 84 850 L 158 828 Z", p.trim)
    fill(cv, "M 422 320 L 496 344 L 496 850 L 422 828 Z", shade(p.trim, 0.2))
    for i, c in enumerate(("#7a6f86", "#5e7f86", "#8c7a5f", "#6a7590", "#7f6470")):
        fill(cv, f"M {178+i*48} 372 L {216+i*48} 372 L {222+i*48} 570 L {172+i*48} 570 Z", mix(c, p.wall, 0.4))
    line(cv, "M 160 362 L 420 362", p.trim, 7)
    rect(cv, 158, 604, 264, 12, p.trim)
    if full:
        for i, k in enumerate(SHELF):
            tiny(cv, k, 206 + (i % 3) * 78, 800 - (i // 3) * 58, 0.50)
        tiny(cv, "saree_white", 382, 690, 0.42)


def sleeper(cv, p):
    him = kit.Person({"type": "woman", "hair": "bun", "skin": shade(WOMAN_SKIN, 0.30), "hair_color": "#0b090d", "color": "#6b8a80"}, 3)
    him.blinks = False
    cv.save(); cv.translate(1668, 676); cv.rotate(72); cv.scale(0.82, 0.82)
    him.head(cv, "eyes_closed", 0.0)
    cv.restore()
    fill(cv, "M 1180 800 L 1186 720 Q 1300 640 1440 668 Q 1560 640 1622 690 Q 1640 740 1622 806 Z", mix("#8b7f9e", p.floor, 0.25))
    line(cv, "M 1300 700 Q 1420 700 1520 760", shade("#8b7f9e", 0.35), 5, 0.6)


def bedroom(opened=False, full=False, asleep=False):
    def back(cv, p):
        kit.back_bedroom(cv, p)
        if opened:
            almirah_open(cv, p, full)
        if asleep:
            sleeper(cv, p)
    return back


def shelf(cv, p):                             # looking straight into the lower shelf
    wood = mix("#5b4132", p.wall, 0.45)
    rect(cv, 0, 0, kit.W, kit.H, shade(wood, 0.55))
    rect(cv, 0, 0, kit.W, 130, wood); rect(cv, 0, 130, kit.W, 16, shade(wood, 0.35))
    rect(cv, 0, 0, 120, kit.H, wood); rect(cv, 1800, 0, 120, kit.H, wood)
    rect(cv, 0, 880, kit.W, 200, wood); rect(cv, 0, 880, kit.W, 14, mix(wood, "#ffffff", 0.12))
    for i, k in enumerate(SHELF):
        tiny(cv, k, 350 + (i % 3) * 370, 795 - (i // 3) * 262, 2.35)
    tiny(cv, "saree_white", 1540, 800, 2.0)


def shop_back(cv, p):
    kit.interior(cv, p)
    cs = ("#8a6d7b", "#6f8a86", "#b08d57", "#7886a5", "#9a7f66", "#a39a7a")
    for r in range(4):
        rect(cv, 120, 270 + r * 145, 1680, 14, p.frame)
        for i in range(21):
            h = 84 + (i * 7 + r * 5) % 4 * 9
            for j in range(4):
                rect(cv, 140 + i * 79, 268 + r * 145 - (j + 1) * h / 4, 68, h / 4 - 3,
                     mix(cs[(i * 3 + j + r) % 6], p.wall, 0.35), 4)


def shop_front(cv, p):
    top = mix("#8a6242", p.floor, 0.2)
    rect(cv, 760, 790, 1160, 40, top, 6); rect(cv, 790, 830, 1130, 250, shade(top, 0.35))


def balcony(cv, p):
    kit.sky_bg(cv, p)
    import random
    rnd = random.Random(19)
    for x in range(0, kit.W, 170):
        h = rnd.randint(180, 420)
        rect(cv, x, 800 - h, 156, h, shade(p.sky, 0.5))
    rect(cv, 0, 0, kit.W, 150, p.frame); rect(cv, 0, 0, 210, kit.H, p.wall); rect(cv, 210, 0, 18, kit.H, p.trim)
    rect(cv, 0, 860, kit.W, 220, p.floor)
    rect(cv, 210, 690, kit.W, 18, p.frame)
    for x in range(250, kit.W, 62):
        rect(cv, x, 706, 9, 160, p.frame)


NIGHT_TABLE = lambda cv, p: kit.front_dining(cv, p)


def morning_front(cv, p):
    top = mix("#a77450", p.floor, 0.10)
    fill(cv, "M 420 800 L 1500 800 L 1560 848 L 360 848 Z", top)
    rect(cv, 360, 848, 1200, 34, shade(top, 0.3))
    for x in (400, 1484):
        rect(cv, x, 882, 36, 198, shade(top, 0.3))


def table_top(cv, p):                         # close on the breakfast table
    kit.rect(cv, 0, 0, kit.W, kit.H, p.wall)
    top = mix("#a77450", p.floor, 0.10)
    rect(cv, 0, 470, kit.W, 610, top); rect(cv, 0, 470, kit.W, 10, mix(top, "#ffffff", 0.25))
    for y in (600, 760, 950):
        line(cv, f"M 0 {y} Q 960 {y+14} 1920 {y-6}", shade(top, 0.12), 3, 0.5)


kit.SETS.update({"bedroom_open": (bedroom(True, True), None), "bedroom_out": (bedroom(True), None),
                 "bedroom_sleep": (bedroom(asleep=True), None), "bedroom_open_sleep": (bedroom(True, True, True), None),
                 "bedroom_out_sleep": (bedroom(True, False, True), None),
                 "shelf": (shelf, None), "shop": (shop_back, shop_front), "balcony": (balcony, None),
                 "morning": (kit.back_dining, morning_front), "table_top": (table_top, None)})
for name in ("bedroom_open", "bedroom_out", "bedroom_sleep", "bedroom_open_sleep", "bedroom_out_sleep"):
    kit.LIGHT_AT[name] = kit.LIGHT_AT["bedroom"]
kit.LIGHT_AT.update({"shelf": (700, 420), "shop": (900, 380), "balcony": (500, 420), "morning": (420, 420),
                     "table_top": (520, 380)})

# ---------------------------------------------------------------- shots that begin inside a sentence
_check, _timeline = render.check, render.timeline


def check(data, timings):
    shots = [s for s in data["shots"] if "begin" not in s]
    if timings:                               # sentences cut from the narration keep their number, so fill the gap for the engine's check
        kept = {s["i"] for s in timings["sentences"]}
        shots += [{"from": i, "to": i, "frame": "insert", "prop": "tag"} for i in range(1, max(kept)) if i not in kept]
        shots.sort(key=lambda s: s["from"])
    errors, warnings = _check({**data, "shots": shots}, timings)
    for n, sh in enumerate(data["shots"], 1):
        render.check_shot(sh, f"shot {n}", data["cast"], errors)
    return list(dict.fromkeys(errors)), warnings


def timeline(data, timings):
    spans = _timeline(data, timings)
    begins = [sh.get("begin", a) for sh, (a, _) in zip(data["shots"], spans)]
    out = list(zip(begins, begins[1:] + [spans[-1][1]]))
    for n, (a, b) in enumerate(out, 1):
        if b <= a:
            raise SystemExit(f"STOP: shot {n} has no length ({a} to {b})")
    return out


render.check, render.timeline = check, timeline
_version = render.code_version
render.code_version = lambda: sha(_version(), str(RIBBON), Path(__file__).read_text(encoding="utf-8"),
                                  *[f"{f.name}{f.stat().st_size}" for f in sorted(ART.glob("*.png"))])

if __name__ == "__main__":
    render.main()
