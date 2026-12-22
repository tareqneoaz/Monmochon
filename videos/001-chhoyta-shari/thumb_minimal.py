"""Minimal off-white thumbnail: six folded sarees, one hanging price tag. Run: python thumb_minimal.py"""
import subprocess
from pathlib import Path
import skia
here = Path(__file__).resolve().parent
cache = here / "render_cache"
font = "Hind Siliguri"
W, H = 1280, 720
BG, INK, ORANGE = "#F7F3EA", "#23262E", "#F26A1B"
CLOTH = ["#2E3440", "#8D93A1", "#4A5162", "#B9BCC6", "#363C4A", "#747B8C"]      # six neutral sarees, dark and light in turn


def col(h, a=1.0):
    h = h.lstrip("#"); return skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), int(a * 255))


def P(h, a=1.0, stroke=0):
    p = skia.Paint(AntiAlias=True, Color=col(h, a))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap)
    return p


s = skia.Surface(W, H); c = s.getCanvas(); c.clear(col(BG))
c.drawCircle(940, 360, 300, P("#ECE5D6"))                                       # quiet disc behind the subject
c.drawOval(skia.Rect.MakeXYWH(690, 603, 500, 30), P(INK, .13))
x, w, h, gap, base = 715, 450, 76, 6, 616
for i, k in enumerate(CLOTH):                                                   # bottom to top
    y = base - (i + 1) * h - i * gap; dx = (0, 9, -7, 6, -5, 3)[i]
    r = skia.Rect.MakeXYWH(x + dx, y, w, h)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, 34, 34), True)
    c.drawRect(r, P(k))
    c.drawRect(skia.Rect.MakeXYWH(x + dx, y + h - 17, w, 7), P("#F7F3EA", .75))   # woven border
    c.drawLine(x + dx + 44, y + h / 2 - 7, x + dx + w, y + h / 2 - 7, P("#000000", .16, 4))   # the fold
    c.restore()
top = base - 6 * h - 5 * gap
hole = (1130, top + 206)                                                        # the tag hangs from the top saree
path = skia.Path(); path.moveTo(1092, top + 26); path.cubicTo(1160, top + 50, 1150, top + 130, *hole); c.drawPath(path, P(INK, 1, 6))
c.save(); c.translate(*hole); c.rotate(-9)
t = skia.Path(); t.addPoly([skia.Point(*q) for q in ((-34, -32), (34, -32), (74, 16), (74, 190), (-74, 190), (-74, 16))], True)
edge = P(ORANGE); edge.setStyle(skia.Paint.kStrokeAndFill_Style); edge.setStrokeWidth(18); edge.setStrokeJoin(skia.Paint.kRound_Join)
halo = P(BG); halo.setStyle(skia.Paint.kStrokeAndFill_Style); halo.setStrokeWidth(36); halo.setStrokeJoin(skia.Paint.kRound_Join)
c.drawPath(t, halo); c.drawPath(t, edge); c.drawCircle(0, 0, 13, P(BG))
c.drawLine(-42, 88, 42, 88, P(BG, 1, 15)); c.drawLine(-42, 128, 14, 128, P(BG, 1, 15))
c.restore(); c.drawPath(path, P(INK, 1, 6))
s.makeImageSnapshot().save(str(cache / "min.png"))
line = lambda y, k, words, size: f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\an7\\pos(64,{y})\\fs{size}\\c&H{k}&}}{words}\n"
(cache / "min.ass").write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    f"Style: S,{font},200,&H002E2623,&H002E2623,&H00000000,1,1,2,0,7,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
    + line(110, "2E2623", "ছয়টা দামি", 212) + line(315, "2E2623", "শাড়ি", 330), encoding="utf-8")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "min.png", "-vf", "ass=min.ass:fontsdir=fonts", "-frames:v", "1", "-update", "1", "../thumbnail_minimal.png"], cwd=cache, check=True)
