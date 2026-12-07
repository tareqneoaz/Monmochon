"""Object & architecture SVG library (pixel units of the 2266x1274 layer canvas).

Every function returns an SVG fragment. Fill colours are *albedo* (how much light the
surface reflects); the lighting pass in scene.py turns albedo into the lit image.
No text, numbers or logos anywhere. Shapes are clean and slightly stylised.
"""
import math
from figures import figure_shapes, CHARS, smooth, poly, capsule, ellipse, circle

# albedo materials (sRGB hex)
INK = "#070A10"        # silhouettes, deepest shadow
CHAR = "#15181D"       # furniture masses
WALL = "#3A3F47"       # painted plaster (lit by the key light it reads mid-grey)
WALL_D = "#2A2F37"
FLOOR = "#2E2C2A"      # terrazzo / cement
WOOD = "#2B211B"
METAL = "#4A5058"
STEEL = "#5C636B"      # almirah
GLASS = "#1D2630"
PAPER = "#D8CFBB"      # forged letter, voucher (the brightest objects)
KHAKI = "#8A7A5A"      # khaki file
SINDOOR = "#7A2420"    # red ribbon / red card / benarasi
GOLD = "#8C7346"       # the photo's date strip, dim gold
CLOTH = "#3B3A3A"


def g(inner, tx=0, ty=0, s=1.0, fill=None, extra=""):
    f = f' fill="{fill}"' if fill else ""
    return f'<g transform="translate({tx:.2f},{ty:.2f}) scale({s:.4f})"{f} {extra}>{inner}</g>'


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" {extra}/>'


def path(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}" {extra}/>'


# ---------------------------------------------------------------- characters placed in pixel space
def person(name, pose, x, ground_y, height_px, flip=False, fill=INK):
    """place a character: feet at (x, ground_y), total height ~height_px (for its own height in heads)."""
    s = height_px / CHARS[name]["height"]
    sx = -s if flip else s
    body = "".join(figure_shapes(name, pose))
    return f'<g transform="translate({x:.2f},{ground_y:.2f}) scale({sx:.4f},{-s:.4f})" fill="{fill}">{body}</g>'


# ---------------------------------------------------------------- architecture
def window_grille(x, y, w, h, bar=7, fill=INK):
    """Bangladeshi window grille: frame, vertical bars, two rails and a diamond row."""
    out = [rect(x - 14, y - 14, w + 28, 14, fill), rect(x - 14, y + h, w + 28, 16, fill),
           rect(x - 14, y, 14, h, fill), rect(x + w, y, 14, h, fill)]
    nv = 7
    for i in range(1, nv):
        xx = x + w * i / nv
        out.append(rect(xx - bar / 2, y, bar, h, fill))
    for r in (0.33, 0.66):
        out.append(rect(x, y + h * r - bar / 2, w, bar, fill))
    # diamond motif along the middle band
    cy = y + h * 0.5
    for i in range(nv):
        cx = x + w * (i + 0.5) / nv
        d = w / nv * 0.32
        out.append(path(f"M{cx - d},{cy} L{cx},{cy - d * 1.3} L{cx + d},{cy} L{cx},{cy + d * 1.3} Z "
                        f"M{cx - d + bar},{cy} L{cx},{cy + d * 1.3 - bar * 1.2} L{cx + d - bar},{cy} "
                        f"L{cx},{cy - d * 1.3 + bar * 1.2} Z", fill, 'fill-rule="evenodd"'))
    # central mullion of the shutters
    out.append(rect(x + w / 2 - 5, y, 10, h, fill))
    return "".join(out)


def window_bars_only(x, y, w, h, bar=7, fill=INK):
    return window_grille(x, y, w, h, bar, fill)


def door_frame(x, y, w, h, fill=INK, open_frac=0.0):
    out = [rect(x - 22, y - 22, 22, h + 22, fill), rect(x + w, y - 22, 22, h + 22, fill), rect(x - 22, y - 22, w + 44, 22, fill)]
    if open_frac < 1:
        out.append(rect(x, y, w * (1 - open_frac), h, WOOD))
    return "".join(out)


def wall_clock(cx, cy, r, hour=4.0, minute=0.0, fill=INK, face="#4B4F55"):
    a_h = math.radians((hour % 12 + minute / 60) * 30 - 90)
    a_m = math.radians(minute * 6 - 90)
    out = [circle((cx, cy), r).replace("<circle", f'<circle fill="{fill}"'),
           circle((cx, cy), r * 0.86).replace("<circle", f'<circle fill="{face}"')]
    for i in range(12):
        a = math.radians(i * 30)
        x0, y0 = cx + math.cos(a) * r * 0.74, cy + math.sin(a) * r * 0.74
        out.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="{r * (0.05 if i % 3 == 0 else 0.028):.1f}" fill="{fill}"/>')
    out.append(capsule((cx, cy), (cx + math.cos(a_h) * r * 0.46, cy + math.sin(a_h) * r * 0.46), r * 0.06, r * 0.035)
               .replace("<path", f'<path fill="{fill}"').replace("<circle", f'<circle fill="{fill}"'))
    out.append(capsule((cx, cy), (cx + math.cos(a_m) * r * 0.68, cy + math.sin(a_m) * r * 0.68), r * 0.045, r * 0.025)
               .replace("<path", f'<path fill="{fill}"').replace("<circle", f'<circle fill="{fill}"'))
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r * 0.07:.1f}" fill="{fill}"/>')
    return "".join(out)


def framed_photo(x, y, w, h, empty_chair=True, fill=INK, mat="#4A4E54", gold=True):
    """The 2008 farewell photo: frame, a row of tiny standing figures, an empty chair in one corner,
    a dim-gold date strip under it (no readable characters)."""
    out = [rect(x, y, w, h, fill), rect(x + w * 0.06, y + h * 0.08, w * 0.88, h * 0.84, mat)]
    ground = y + h * 0.86
    names = ["man_a", "man_b", "shafiqul", "man_a", "man_b"]
    n = len(names)
    for i, nm in enumerate(names):
        px = x + w * (0.15 + 0.52 * i / (n - 1))
        out.append(person(nm, "standing_back", px, ground, h * 0.56, fill="#33363B"))
    if empty_chair:   # Rafiq's empty chair, alone in the corner
        out.append(g(chair_svg("#33363B"), x + w * 0.84, ground, h * 0.0036))
    if gold:
        out.append(rect(x + w * 0.30, y + h + h * 0.05, w * 0.40, h * 0.07, GOLD, rx=2))
    return "".join(out)


def chair_svg(fill=INK):
    """simple wooden chair in side view, ground at y=0, ~100 units tall (scale to taste)."""
    return (f'<g fill="{fill}">' + rect(-22, -46, 48, 6, fill) + rect(-22, -100, 6, 100, fill) + rect(20, -46, 6, 46, fill) +
            rect(-22, -96, 6, 50, fill) + rect(-19, -92, 6, 46, fill) + '</g>')


def cane_chair(x, ground, h, fill=INK):
    s = h / 100.0
    pts = [(-40, 0), (-30, -48), (-46, -100), (-40, -104), (-20, -55), (40, -55), (45, -50), (38, 0), (32, 0),
           (30, -44), (-22, -44), (-32, 0)]
    return g(smooth(pts, True, 0.25).replace("<path", f'<path fill="{fill}"'), x, ground, s)


def glass_table(x, top_y, w, depth_px=26, leg_h=150, fill=INK, glass=GLASS):
    """low glass-top centre table seen from the side, slightly above table height."""
    out = [rect(x, top_y, w, depth_px * 0.45, glass, extra='opacity="0.85"'),
           rect(x, top_y + depth_px * 0.45, w, 4, "#6B7680"),          # the glass edge catches light
           rect(x + 10, top_y + depth_px * 0.45 + 4, w - 20, 10, fill)]
    for lx in (x + 18, x + w - 30):
        out.append(rect(lx, top_y + depth_px * 0.45 + 10, 12, leg_h, fill))
    out.append(rect(x + 26, top_y + depth_px * 0.45 + leg_h * 0.75, w - 52, 8, fill))   # lower shelf
    return "".join(out)


def ceiling_fan(cx, cy, r, angle=0.0, fill=INK):
    out = [rect(cx - 4, cy - 140, 8, 140, fill), ellipse((cx, cy), r * 0.12, r * 0.06).replace("<ellipse", f'<ellipse fill="{fill}"')]
    for i in range(3):
        a = math.radians(angle + i * 120)
        # blades seen from slightly below: flattened ellipse
        bx, by = cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.10
        out.append(ellipse((bx, by), r * 0.48 * abs(math.cos(a)) + r * 0.06, r * 0.035,
                           0).replace("<ellipse", f'<ellipse fill="{fill}"'))
    return "".join(out)


def sofa(x, ground, w, h, fill=INK):
    pts = [(0, 0), (0, -h * 0.55), (w * 0.05, -h), (w * 0.95, -h), (w, -h * 0.55), (w, 0)]
    return g(smooth(pts, True, 0.15).replace("<path", f'<path fill="{fill}"'), x, ground)


def folded_letter(cx, cy, w, h, ang=0.0, fill=PAPER, fold="#A99F8A"):
    """the folded, yellowed forged letter seen from above-ish; a fold line, no text."""
    out = (f'<g transform="rotate({ang} {cx} {cy})">' + rect(cx - w / 2, cy - h / 2, w, h, fill, rx=2) +
           rect(cx - w / 2, cy - 1.5, w, 3, fold) +
           rect(cx - w / 2 + w * 0.08, cy - h * 0.32, w * 0.6, 3, "#BDB39E") +
           rect(cx - w / 2 + w * 0.08, cy - h * 0.20, w * 0.7, 3, "#BDB39E") + '</g>')
    return out


def tick_mark(x, y, s, fill="#2B3F6B"):
    """the bent, triangle-like tick: a hooked stroke that almost closes into a triangle."""
    d = (f"M{x},{y} L{x + 0.55 * s},{y + 0.62 * s} L{x + 1.25 * s},{y - 0.75 * s} "
         f"L{x + 0.95 * s},{y - 0.55 * s} L{x + 0.15 * s},{y - 0.30 * s}")
    return f'<path d="{d}" fill="none" stroke="{fill}" stroke-width="{0.12 * s:.2f}" stroke-linejoin="round" stroke-linecap="round"/>'


# ---------------------------------------------------------------- hands (close-up assets)
def _hand_path(pts):
    return smooth(pts, True, 0.42)


HAND_POINT = [  # side view from the thumb side, pointing left (-x); wrist at x=0; units ~ px at s=1
    (0, -24), (-30, -30), (-62, -30), (-80, -26),                 # back of the hand to the index knuckle
    (-112, -22), (-140, -17), (-160, -12), (-167, -6),            # index finger, top edge to the tip
    (-163, 0), (-140, -3), (-112, -5), (-94, -4),                 # underside of the index finger
    (-99, 6), (-97, 16), (-86, 21),                               # curled middle finger
    (-82, 27), (-72, 32), (-60, 31),                              # curled ring finger
    (-50, 34), (-36, 33), (-24, 30), (0, 27)]                     # little finger, heel of the palm, wrist
HAND_THUMB = [(-22, 2), (-46, -2), (-70, 0), (-84, 6), (-80, 12), (-58, 12), (-34, 14), (-18, 14)]
FIST = [  # side view from the thumb side, knuckles to the left
    (0, -26), (-34, -32), (-62, -31), (-82, -24),                 # back of the hand
    (-94, -12), (-97, 0), (-95, 12), (-88, 24),                   # curled fingers (front)
    (-78, 31), (-62, 34), (-44, 34), (-24, 31), (0, 28)]
FIST_KNUCKLE_NOTCHES = [(-96, -6), (-97, 6), (-92, 18)]
FIST_THUMB = [(-26, -6), (-50, -12), (-76, -10), (-90, -2), (-86, 6), (-64, 4), (-40, 6), (-24, 8)]


def cuff(length=120, w=34, taper=1.0):
    e = w * taper + 4
    return smooth([(0, -w), (length, -e), (length + 6, e), (0, w), (-6, 0)], True, 0.2)


def hand_point(x, y, s=1.0, ang=0.0, fill=INK, sleeve=150, taper=1.0):
    body = _hand_path(HAND_POINT) + _hand_path(HAND_THUMB) + f'<g transform="translate(-6,0)">{cuff(sleeve, 34, taper)}</g>'
    return f'<g transform="translate({x},{y}) rotate({ang}) scale({s})" fill="{fill}">{body}</g>'


def fist(x, y, s=1.0, ang=0.0, fill=INK, sleeve=150, taper=1.0):
    body = _hand_path(FIST) + _hand_path(FIST_THUMB) + f'<g transform="translate(-6,0)">{cuff(sleeve, 36, taper)}</g>'
    return f'<g transform="translate({x},{y}) rotate({ang}) scale({s})" fill="{fill}">{body}</g>'


def hand_top(x, y, s=1.0, ang=0.0, fill=INK, sleeve=220, taper=1.0):
    """a man's right hand seen from above, index finger extended toward -x, other fingers curled under."""
    back = smooth([(0, -42), (-50, -48), (-92, -44), (-108, -22), (-110, 4), (-106, 26), (-92, 42), (-50, 44), (0, 40)],
                  True, 0.4)
    index = capsule((-98, -30), (-205, -24), 14, 10.5) + circle((-205, -24), 10.5)
    knuckles = circle((-110, -6), 13) + circle((-108, 15), 12.5) + circle((-100, 33), 11.5)
    thumb = capsule((-36, -44), (-92, -58), 14, 11) + capsule((-92, -58), (-112, -50), 11, 9.5)
    sl = smooth([(-4, -50), (sleeve, -62 * taper), (sleeve, 62 * taper), (-4, 50), (-12, 0)], True, 0.15)
    body = back + index + knuckles + thumb + sl
    return f'<g transform="translate({x},{y}) rotate({ang}) scale({s})" fill="{fill}">{body}</g>'


def khaki_file(cx, cy, w, h, ribbon=True, untied=False, ang=0.0):
    out = [rect(cx - w / 2, cy - h / 2, w, h, KHAKI, rx=3), rect(cx - w / 2, cy - h / 2, w, h * 0.06, "#6E6248")]
    if ribbon:
        if untied:
            out.append(path(f"M{cx - w * 0.05},{cy} C{cx + w * 0.2},{cy + h * 0.1} {cx + w * 0.3},{cy + h * 0.6} {cx + w * 0.55},{cy + h * 0.55}",
                            "none", f'stroke="{SINDOOR}" stroke-width="{h * 0.035:.1f}"'))
        else:
            out.append(rect(cx - w / 2, cy - h * 0.02, w, h * 0.05, SINDOOR))
            out.append(rect(cx - w * 0.02, cy - h / 2, w * 0.035, h, SINDOOR))
    return f'<g transform="rotate({ang} {cx} {cy})">' + "".join(out) + "</g>"


def rubber_seal(x, ground, h, fill=INK):
    s = h / 100.0
    inner = (smooth([(-16, -100), (16, -100), (20, -80), (10, -50), (-10, -50), (-20, -80)], True, 0.4) +
             rect(-8, -52, 16, 22, fill) + rect(-30, -30, 60, 18, fill) + rect(-34, -12, 68, 12, "#2A2A2A"))
    return g(inner.replace("<path", f'<path fill="{fill}"'), x, ground, s)
