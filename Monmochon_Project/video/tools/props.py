"""More props for the shot kits (SVG fragments in canvas pixels, albedo colours).

Side-view props take (x, ground) with ground = the y where they stand.
Top-down props take a centre (cx, cy) and an angle. No text or numbers anywhere:
writing is implied by thin unreadable strokes.
"""
import math, random
import objects as O
from objects import cane_chair, sofa, glass_table, rect, path, g, INK, CHAR, WOOD, METAL, STEEL, PAPER, KHAKI, SINDOOR, GOLD
from figures import smooth, ellipse, circle, capsule

BLUE_INK = "#2B3F6B"
CREAM = "#CFC5AE"
PAD = "#C9BD9C"        # yellowed pad paper
RICE = "#CFC9BC"


def fillp(svg, fill):
    return svg.replace("<path", f'<path fill="{fill}"').replace("<ellipse", f'<ellipse fill="{fill}"') \
              .replace("<circle", f'<circle fill="{fill}"')


def rot(inner, cx, cy, ang):
    return f'<g transform="rotate({ang:.2f} {cx:.1f} {cy:.1f})">{inner}</g>'


# ------------------------------------------------------------------ furniture / architecture (side view)
def almirah(x, ground, w=300, h=560, open_=0.0, locker=True, fill=STEEL):
    """steel almirah; open_ in 0..1 swings both doors outward (seen as thin slabs)."""
    out = [rect(x, ground - h, w, h, fill, rx=4), rect(x + 6, ground - 14, w - 12, 14, INK)]
    if open_ <= 0:
        out += [rect(x + w / 2 - 2, ground - h + 10, 4, h - 30, "#3A4047"),
                rect(x + w / 2 - 26, ground - h * 0.55, 10, 46, "#8A929B"), rect(x + w / 2 + 16, ground - h * 0.55, 10, 46, "#8A929B")]
    else:
        out.append(rect(x + 10, ground - h + 10, w - 20, h - 30, "#0B0D10"))
        for k in (0.28, 0.52):
            out.append(rect(x + 10, ground - h + h * k, w - 20, 8, "#2A2F35"))
        if locker:
            out.append(rect(x + w * 0.2, ground - h * 0.44, w * 0.6, h * 0.16, "#3E444B"))
            out.append(rect(x + w * 0.45, ground - h * 0.38, w * 0.1, h * 0.03, "#7C848C"))
        d = w * 0.5 * open_
        out.append(path(f"M{x},{ground - h} L{x - d},{ground - h - 20} L{x - d},{ground + 6} L{x},{ground - 14} Z", fill))
        out.append(path(f"M{x + w},{ground - h} L{x + w + d},{ground - h - 20} L{x + w + d},{ground + 6} L{x + w},{ground - 14} Z", fill))
    return "".join(out)


def bed(x, ground, w=760, h=120, head=260, fill=CHAR):
    return (rect(x, ground - h, w, h - 26, fill) + rect(x + 8, ground - 26, 14, 26, fill) + rect(x + w - 22, ground - 26, 14, 26, fill)
            + rect(x - 18, ground - head, 22, head, fill) + rect(x, ground - h - 22, w, 24, "#2A2D31"))


def taktaposh(x, ground, w=640, h=150, fill=WOOD):
    return (rect(x, ground - h, w, 26, fill) + "".join(rect(x + k, ground - h + 20, 18, h - 20, fill) for k in (16, w - 34))
            + rect(x + 10, ground - h - 14, w - 20, 14, "#3A3530"))


def tin_trunk(x, ground, w=260, h=130, lid_open=0.0, fill="#3D4248"):
    out = [rect(x, ground - h, w, h, fill, rx=3)]
    for k in (0.3, 0.62):
        out.append(rect(x, ground - h * k, w, 6, "#2C3035"))
    if lid_open > 0:
        out.append(path(f"M{x},{ground - h} L{x - 18},{ground - h - h * 0.9 * lid_open} "
                        f"L{x + w - 30},{ground - h - h * 1.05 * lid_open} L{x + w},{ground - h} Z", fill))
    else:
        out.append(rect(x - 4, ground - h - 10, w + 8, 14, fill, rx=4))
    return "".join(out)


def desk(x, ground, w=520, h=300, drawer=True, fill=WOOD):
    out = [rect(x, ground - h, w, 24, fill), rect(x + 10, ground - h + 24, 22, h - 24, fill),
           rect(x + w - 32, ground - h + 24, 22, h - 24, fill)]
    if drawer:
        out.append(rect(x + w - 190, ground - h + 24, 158, 90, fill))
        out.append(rect(x + w - 128, ground - h + 64, 34, 8, "#4A3E32"))
    return "".join(out)


def dining_table(x, ground, w=900, h=290, fill=WOOD):
    return (rect(x, ground - h, w, 26, fill) + rect(x + 30, ground - h + 26, 20, h - 26, fill)
            + rect(x + w - 50, ground - h + 26, 20, h - 26, fill) + rect(x + 40, ground - h + 26, w - 80, 30, fill))


def chair(x, ground, s=3.2, flip=False, fill=INK):
    return f'<g transform="translate({x},{ground}) scale({-s if flip else s},{s})">{O.chair_svg(fill)}</g>'


def door(x, top, w=300, h=640, open_frac=0.0, fill=INK):
    return O.door_frame(x, top, w, h, fill, open_frac)


def back_window(x, y, w, h, fill=INK, bar=9):
    return O.window_grille(x, y, w, h, bar=bar, fill=fill)


def collapsible_gate(x, y, w, h, fill=INK, n=9, bar=8):
    """folding lattice gate: vertical bars with X diagonals between them."""
    out = [rect(x, y, w, 16, fill), rect(x, y + h - 16, w, 16, fill)]
    step = w / n
    for i in range(n + 1):
        out.append(rect(x + i * step - bar / 2, y, bar, h, fill))
    for i in range(n):
        x0 = x + i * step
        for k in range(3):
            y0 = y + h * k / 3
            y1 = y + h * (k + 1) / 3
            out.append(f'<path d="M{x0},{y0} L{x0 + step},{y1} M{x0 + step},{y0} L{x0},{y1}" stroke="{fill}" '
                       f'stroke-width="{bar * 0.7:.1f}" fill="none"/>')
    return "".join(out)


def stairs(x, ground, steps=9, rise=62, run=92, fill=CHAR, up_right=True):
    pts = [(x, ground)]
    cx, cy = x, ground
    for i in range(steps):
        cy -= rise
        pts.append((cx, cy))
        cx += run if up_right else -run
        pts.append((cx, cy))
    pts.append((cx, ground))
    return path("M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts) + " Z", fill)


def shelves(x, ground, w=700, h=620, rows=5, fill=CHAR, files=True, seed=3):
    rnd = random.Random(seed)
    out = [rect(x, ground - h, 16, h, fill), rect(x + w - 16, ground - h, 16, h, fill)]
    for r in range(rows):
        yy = ground - h + r * h / rows
        out.append(rect(x, yy, w, 12, fill))
        if files:
            xx = x + 22
            while xx < x + w - 60:
                fw = rnd.randint(18, 46)
                fh = rnd.uniform(0.55, 0.85) * h / rows
                out.append(rect(xx, yy + h / rows - fh, fw, fh, rnd.choice(["#3B3528", "#4A4232", "#2E2A22"])))
                xx += fw + rnd.randint(2, 8)
    return "".join(out)


def counter(x, ground, w=900, h=330, grille=True, fill=WOOD):
    out = [rect(x, ground - h, w, h, fill), rect(x - 10, ground - h - 18, w + 20, 18, "#3A3027")]
    if grille:
        for k in range(14):
            out.append(rect(x + 20 + k * (w - 40) / 13, ground - h - 330, 7, 312, INK))
        out.append(rect(x, ground - h - 340, w, 14, INK))
    return "".join(out)


def bulb(x, y, cord=160, r=16):
    """returns (fixture svg, emissive svg) — the glass glows, the cord/holder are ink."""
    fix = rect(x - 1.5, y - cord, 3, cord - r, INK) + rect(x - 7, y - r - 14, 14, 16, INK)
    glow = ellipse((x, y), r * 0.85, r)
    return fix, glow


def pendant(x, y, cord=300, w=170):
    fix = (rect(x - 2, y - cord, 4, cord, INK) +
           path(f"M{x - w / 2},{y + 60} L{x - 22},{y} L{x + 22},{y} L{x + w / 2},{y + 60} Z", INK))
    glow = ellipse((x, y + 60), w / 2 - 6, 9)
    return fix, glow


def tube_light(x, y, w=420):
    fix = rect(x - 10, y - 8, w + 20, 10, INK) + rect(x + 30, y - 40, 4, 34, INK) + rect(x + w - 34, y - 40, 4, 34, INK)
    glow = rect(x, y, w, 12, "#fff", rx=6)
    return fix, glow


def lamp_post(x, ground, h=760, arm=150, flip=False):
    sgn = -1 if flip else 1
    fix = (rect(x - 7, ground - h, 14, h, INK) + rect(x, ground - h, sgn * arm if not flip else 0, 10, INK)
           + (rect(x - arm, ground - h, arm, 10, INK) if flip else "")
           + rect(x + sgn * arm - 30, ground - h - 4, 60, 18, INK))
    glow = ellipse((x + sgn * arm, ground - h + 18), 26, 8)
    return fix, glow, (x + sgn * arm, ground - h + 22)


def string_lights(x0, x1, y, sag=60, n=26, r=4.5, seed=11):
    """a sagging wire with small bulbs; returns (wire svg, bulbs svg per colour {hex: svg})"""
    wire = f'<path d="M{x0},{y} Q{(x0 + x1) / 2},{y + 2 * sag} {x1},{y}" stroke="{INK}" stroke-width="3" fill="none"/>'
    cols = ["#C8913F", "#9E5A3C", "#7E93A6", "#B9A04A"]
    out = {c: "" for c in cols}
    for i in range(n):
        t = (i + 0.5) / n
        bx = x0 + (x1 - x0) * t
        by = (1 - t) ** 2 * y + 2 * (1 - t) * t * (y + 2 * sag) + t * t * y + 6
        out[cols[i % len(cols)]] += circle((bx, by), r)
    return wire, out


def pillar(x, ground, top, w=90, fill=CHAR):
    return (rect(x, top + 40, w, ground - top - 70, fill) + rect(x - 14, top, w + 28, 42, fill)
            + rect(x - 14, ground - 32, w + 28, 32, fill))


def marigold_strings(x0, x1, top, length=420, n=14, r=9, fill="#8C6A2E", seed=5):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / max(1, n - 1)
        L = length * rnd.uniform(0.75, 1.0)
        k = int(L / (r * 1.7))
        out.append(f'<rect x="{x - 0.8}" y="{top}" width="1.6" height="{L}" fill="{INK}"/>')
        out += [circle((x + rnd.uniform(-1.5, 1.5), top + j * r * 1.7), r * rnd.uniform(0.85, 1.1)) for j in range(k)]
    return fillp("".join(out), fill)


def wires(x0, x1, y, n=5, sag=50, seed=2, w=2.2):
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        ya = y + rnd.uniform(-60, 60)
        yb = y + rnd.uniform(-80, 80)
        s = sag * rnd.uniform(0.5, 1.5)
        out.append(f'<path d="M{x0},{ya:.0f} Q{(x0 + x1) / 2},{(ya + yb) / 2 + s:.0f} {x1},{yb:.0f}" '
                   f'stroke="{INK}" stroke-width="{w * rnd.uniform(0.7, 1.3):.1f}" fill="none"/>')
    return "".join(out)


def skyline(x0, x1, base, seed=4, hmin=120, hmax=360, fill=INK, tanks=True):
    rnd = random.Random(seed)
    pts = [(x0, base + 400)]
    x = x0
    out = []
    while x < x1:
        w = rnd.randint(140, 320)
        h = rnd.randint(hmin, hmax)
        pts += [(x, base - h), (x + w, base - h)]
        if tanks and rnd.random() < 0.5:
            tx = x + rnd.randint(20, max(21, w - 80))
            out.append(rect(tx, base - h - 60, 64, 52, fill, rx=6) + rect(tx + 8, base - h - 8, 6, 8, fill)
                       + rect(tx + 50, base - h - 8, 6, 8, fill))
        if rnd.random() < 0.3:
            out.append(rect(x + w * 0.5, base - h - 110, 4, 110, fill))     # antenna / rod
        x += w
    pts.append((x1, base + 400))
    return path("M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts) + " Z", fill) + "".join(out)


def tin_roof_edge(x0, x1, y, depth=40, tooth=26, fill=INK):
    pts = [(x0, y - depth)]
    x = x0
    while x < x1:
        pts += [(x, y), (x + tooth / 2, y + 8), (x + tooth, y)]
        x += tooth
    pts.append((x1, y - depth))
    return path("M" + " L".join(f"{a:.0f},{b:.0f}" for a, b in pts) + " Z", fill)


def mango_branch(x, y, s=1.0, seed=1, fill=INK):
    rnd = random.Random(seed)
    out = [f'<path d="M{x},{y} C{x + 200 * s},{y + 40 * s} {x + 420 * s},{y - 30 * s} {x + 700 * s},{y + 60 * s}" '
           f'stroke="{fill}" stroke-width="{10 * s:.1f}" fill="none"/>']
    for i in range(16):
        t = i / 15
        bx = x + 700 * s * t
        by = y + (40 * math.sin(t * 3.1)) * s
        ang = rnd.uniform(-70, 70) + (180 if i % 2 else 0)
        L = rnd.uniform(110, 170) * s
        out.append(rot(ellipse((bx + L / 2, by), L / 2, L * 0.16), bx, by, ang).replace("<ellipse", f'<ellipse fill="{fill}"'))
    return "".join(out)


def cctv_dome(x, y, r=60, fill=INK):
    return (rect(x - 50, y - 30, 100, 18, fill) + rect(x - 8, y - 14, 16, 14, fill) +
            fillp(f'<path d="M{x - r},{y} A{r},{r} 0 0 0 {x + r},{y} Z"/>', "#20252B") + rect(x - r - 6, y - 4, 2 * r + 12, 10, fill))


def bag(x, ground, w=360, h=250, open_=False, fill="#1A1C1F"):
    out = [rect(x, ground - h, w, h, fill, rx=18), f'<path d="M{x + 40},{ground - h} C{x + 80},{ground - h - 180} {x + w - 80},{ground - h - 180} {x + w - 40},{ground - h}" stroke="{fill}" stroke-width="14" fill="none"/>']
    out.append(rect(x + 20, ground - h + 22, w - 40, 6, "#5B6067" if not open_ else "#0A0B0D"))
    if open_:
        out.append(rect(x + 30, ground - h + 14, w - 60, 22, "#050608", rx=6))
    return "".join(out)


def tray_glass_biscuits(x, ground, fill=INK):
    return (rect(x, ground - 10, 360, 10, "#3A3530", rx=4) + path(f"M{x + 60},{ground - 10} L{x + 70},{ground - 130} L{x + 140},{ground - 130} L{x + 150},{ground - 10} Z", "#2A3440")
            + rect(x + 64, ground - 80, 82, 66, "#4D5B66") + "".join(ellipse((x + 230 + 34 * k, ground - 16 - 7 * (k % 2)), 32, 8).replace("<ellipse", '<ellipse fill="#5A4A36"') for k in range(3)))


def cup_saucer(x, ground, s=1.0, fill="#3E4246"):
    return g(fillp(ellipse((0, -6), 70, 10), fill) + path("M-46,-12 L-38,-90 L38,-90 L46,-12 Z", fill)
             + f'<path d="M44,-70 C80,-70 80,-30 42,-30" stroke="{fill}" stroke-width="9" fill="none"/>', x, ground, s)


def plate_side(x, ground, s=1.0):
    return g(fillp(ellipse((0, -8), 160, 18), "#53585E") + fillp(ellipse((-30, -26), 90, 30), RICE)
             + fillp(ellipse((70, -22), 58, 18), "#6E5530"), x, ground, s)


def prayer_mat(x, y, w, h):
    return rect(x, y, w, h, "#3B3230") + rect(x + 14, y + 14, w - 28, h - 28, "none", extra='stroke="#5B4A3A" stroke-width="6"')


def bus_rear(x, ground, w=420, h=360):
    fix = rect(x, ground - h, w, h - 30, INK, rx=16) + rect(x + 30, ground - 40, 70, 40, INK) + rect(x + w - 100, ground - 40, 70, 40, INK)
    glow = rect(x + 20, ground - 110, 46, 24, "#fff", rx=6) + rect(x + w - 66, ground - 110, 46, 24, "#fff", rx=6)
    return fix, glow


def phone_side(x, y, w=70, h=140, ang=0):
    return rot(rect(x - w / 2, y - h / 2, w, h, "#0C0E11", rx=10), x, y, ang)


# ------------------------------------------------------------------ top-down paper & objects
def paper_top(cx, cy, w, h, ang=0.0, lines=6, fill=PAPER, line="#B3AA95", seal=False, tick=False, fold=False,
              header=True, sign=False, seed=1):
    rnd = random.Random(seed)
    x0, y0 = cx - w / 2, cy - h / 2
    out = [rect(x0, y0, w, h, fill, rx=2)]
    if fold:
        out.append(rect(x0, cy - 1.5, w, 3, "#A2987F"))
    if header:
        out.append(rect(x0 + w * 0.08, y0 + h * 0.08, w * 0.45, h * 0.025, "#A39983"))
    for i in range(lines):
        ly = y0 + h * (0.24 + 0.62 * i / max(1, lines))
        out.append(rect(x0 + w * 0.08, ly, w * rnd.uniform(0.55, 0.82), max(2.5, h * 0.012), line))
    if seal:
        out.append(f'<circle cx="{x0 + w * 0.72:.1f}" cy="{y0 + h * 0.80:.1f}" r="{h * 0.08:.1f}" fill="none" stroke="#6A5F8A" stroke-width="{max(2, h * 0.01):.1f}" opacity="0.8"/>')
    if sign:
        sx, sy = x0 + w * 0.58, y0 + h * 0.90
        out.append(f'<path d="M{sx},{sy} c20,-26 30,10 46,-8 s22,-20 40,4 s24,6 40,-12" stroke="#2F3550" '
                   f'stroke-width="{max(2, h * 0.008):.1f}" fill="none"/>')
    if tick:
        out.append(O.tick_mark(x0 + w * 0.08, y0 + h * 0.90, h * 0.06, BLUE_INK))
    return rot("".join(out), cx, cy, ang)


def ledger_top(cx, cy, w=900, h=560, ang=0.0, ticks=4, tick_new=False):
    x0, y0 = cx - w / 2, cy - h / 2
    out = [rect(x0 - 10, y0 - 10, w + 20, h + 20, "#2E2A24", rx=6), rect(x0, y0, w / 2 - 4, h, "#C8BFA8"),
           rect(cx + 4, y0, w / 2 - 4, h, "#CDC4AD"), rect(cx - 4, y0, 8, h, "#8C8270")]
    for i in range(14):
        yy = y0 + 30 + i * (h - 60) / 13
        out.append(rect(x0 + 20, yy, w / 2 - 40, 2, "#A8A08C"))
        out.append(rect(cx + 20, yy, w / 2 - 40, 2, "#A8A08C"))
    out.append(rect(cx + w * 0.34, y0, 2, h, "#B07A6A"))       # the money column rule
    # blue figures implied as short strokes in the money column; ticks at the lower-left of sums
    rnd = random.Random(3)
    for i in range(12):
        yy = y0 + 44 + i * (h - 80) / 13
        out.append(rect(cx + w * 0.36, yy - 8, rnd.uniform(40, 70), 3, BLUE_INK))
        out.append(rect(cx + 30, yy - 8, rnd.uniform(90, 190), 3, BLUE_INK))
    for k in range(ticks):
        yy = y0 + 44 + (3 + 3 * k) * (h - 80) / 13
        out.append(O.tick_mark(cx + w * 0.345 - 26, yy + 10, 20, BLUE_INK))
    return rot("".join(out), cx, cy, ang)


def card_top(cx, cy, w=520, h=360, ang=0.0, back=False, figure=False, tick=False):
    out = [rect(cx - w / 2, cy - h / 2, w, h, SINDOOR, rx=4)]
    if not back:
        out.append(rect(cx - w / 2 + 16, cy - h / 2 + 16, w - 32, h - 32, "none", extra=f'stroke="{GOLD}" stroke-width="5"'))
        out.append(fillp(ellipse((cx, cy - h * 0.12), w * 0.12, h * 0.16), GOLD))
        for i in range(3):
            out.append(rect(cx - w * 0.22, cy + h * (0.12 + 0.09 * i), w * 0.44 - i * 30, 4, "#A08A55"))
    else:
        out.append(rect(cx - w / 2 + 10, cy - h / 2 + 10, w - 20, h - 20, "#82302A", rx=3))
        if figure:   # a written figure, implied as strokes (unreadable)
            fx, fy = cx - w * 0.2, cy
            out.append(f'<path d="M{fx},{fy} l14,-40 l4,44 m26,-40 c20,-10 30,30 0,40 m30,-44 c26,-6 26,42 0,42 '
                       f'm34,-42 c22,0 22,42 0,42 c-20,0 -20,-42 0,-42 m40,0 c22,0 22,42 0,42 c-20,0 -20,-42 0,-42" '
                       f'stroke="{BLUE_INK}" stroke-width="5" fill="none" stroke-linecap="round"/>')
        if tick:
            out.append(O.tick_mark(cx - w * 0.26, cy + 64, 30, "#3B56A0"))
    return rot("".join(out), cx, cy, ang)


def envelope_top(cx, cy, w=560, h=300, ang=0.0):
    out = [rect(cx - w / 2, cy - h / 2, w, h, CREAM, rx=3),
           f'<path d="M{cx - w / 2},{cy - h / 2} L{cx},{cy + h * 0.05} L{cx + w / 2},{cy - h / 2}" stroke="#AFA48C" stroke-width="3" fill="none"/>']
    for i in range(2):   # neat handwriting implied as gentle loops
        y = cy + h * (0.12 + 0.14 * i)
        x = cx - w * 0.3
        d = f"M{x},{y} " + " ".join(f"q10,-16 20,0 t20,0" for _ in range(10 - i * 3))
        out.append(f'<path d="{d}" stroke="{BLUE_INK}" stroke-width="3" fill="none"/>')
    return rot("".join(out), cx, cy, ang)


def seal_top(cx, cy, r=70, ang=0.0):
    return rot(fillp(ellipse((cx, cy), r * 1.3, r * 0.9), "#3A2A1E") + fillp(ellipse((cx, cy), r * 0.55, r * 0.5), "#5A4330")
               + rect(cx - r * 1.3, cy + r * 0.7, r * 2.6, r * 0.35, "#1E1E1E", rx=6), cx, cy, ang)


def money_top(cx, cy, w=300, h=140, ang=0.0, n=1):
    out = []
    for k in range(n):
        dx, dy = k * 24, -k * 18
        out.append(rect(cx - w / 2 + dx, cy - h / 2 + dy, w, h, "#6A6A55", rx=3))
        out.append(rect(cx - w / 2 + dx, cy - h / 2 + dy + 6, w, 4, "#55553F"))
        out.append(rect(cx - w * 0.06 + dx, cy - h / 2 + dy, w * 0.12, h, "#8F8A6A"))
    return rot("".join(out), cx, cy, ang)


def keys_top(cx, cy, s=1.0, ang=0.0, fill="#7C848C"):
    ring = f'<circle cx="0" cy="0" r="38" stroke="{fill}" stroke-width="7" fill="none"/>'
    ks = "".join(rot(rect(30, -9, 120, 18, fill, rx=6) + f'<circle cx="160" cy="0" r="26" fill="{fill}"/>', 0, 0, a) for a in (10, 40, 75))
    return f'<g transform="translate({cx},{cy}) rotate({ang}) scale({s})">{ring}{ks}</g>'


def matchbox_top(cx, cy, ang=0.0):
    return rot(rect(cx - 70, cy - 46, 140, 92, "#4A3D2A", rx=4) + rect(cx - 70, cy - 46, 140, 14, "#2A2218"), cx, cy, ang)


def pen_top(cx, cy, L=340, ang=0.0, capped=True):
    out = rect(cx - L / 2, cy - 7, L, 14, "#2C3E70", rx=7) + rect(cx + L / 2 - 8, cy - 4, 18, 8, "#9AA0A6", rx=3)
    if capped:
        out += rect(cx - L / 2 - 4, cy - 9, 110, 18, "#1E2C55", rx=8)
    return rot(out, cx, cy, ang)


def plate_top(cx, cy, r=260):
    return (fillp(circle((cx, cy), r), "#4E5359") + fillp(circle((cx, cy), r * 0.8), "#5A5F65")
            + fillp(ellipse((cx - r * 0.2, cy + r * 0.05), r * 0.45, r * 0.38), RICE)
            + fillp(ellipse((cx + r * 0.38, cy - r * 0.18), r * 0.26, r * 0.13), "#7A5E34")
            + fillp(ellipse((cx + r * 0.3, cy + r * 0.3), r * 0.2, r * 0.12), "#6C4E28"))


def cup_top(cx, cy, r=90, tea=True, cold=False):
    out = fillp(circle((cx, cy), r * 1.5), "#4A4E53") + fillp(circle((cx, cy), r), "#5E6369") + fillp(circle((cx, cy), r * 0.82), "#3A2A1E" if tea else "#20252B")
    if cold:   # a skin on the cold tea: a faint pale ring
        out += f'<circle cx="{cx}" cy="{cy}" r="{r * 0.6:.0f}" fill="none" stroke="#5A4634" stroke-width="5"/>'
    return out


def phone_top(cx, cy, ang=0.0):
    return rot(rect(cx - 70, cy - 140, 140, 280, "#0B0D10", rx=16), cx, cy, ang)


def pads_stack(cx, cy, w=420, h=560, n=4, ang=0.0):
    out = []
    for k in range(n):
        out.append(rect(cx - w / 2 + k * 6, cy - h / 2 - k * 8, w, h, PAD if k < n - 1 else "#D2C7A6", rx=2))
    out.append(rect(cx - w / 2 + (n - 1) * 6 + w * 0.1, cy - h / 2 - (n - 1) * 8 + h * 0.06, w * 0.5, 6, "#9A8E70"))
    return rot("".join(out), cx, cy, ang)


def deeds_top(cx, cy, w=640, h=420, ang=0.0, n=3):
    out = []
    for k in range(n):
        out.append(rect(cx - w / 2 + k * 14, cy - h / 2 + k * 10, w, h, ["#8E866F", "#9A927A", "#A59D84"][k % 3], rx=2))
    return rot("".join(out), cx, cy, ang)


def inhaler_strips(x, ground):
    inh = path(f"M{x},{ground} L{x},{ground - 120} L{x + 46},{ground - 120} L{x + 46},{ground - 40} L{x + 110},{ground - 40} L{x + 110},{ground} Z", "#3E464E")
    strips = "".join(rect(x + 160 + k * 26, ground - 12 - k * 6, 170, 12, "#5E646B", rx=3) for k in range(3))
    return inh + strips


def sack(x, ground, w=360, h=300, fill="#3A3428"):
    return smooth([(x, ground), (x - 20, ground - h * 0.5), (x + w * 0.2, ground - h), (x + w * 0.5, ground - h * 0.9),
                   (x + w * 0.8, ground - h * 1.02), (x + w + 20, ground - h * 0.5), (x + w, ground)], True, 0.3).replace("<path", f'<path fill="{fill}"')
