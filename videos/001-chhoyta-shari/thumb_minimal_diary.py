"""Minimal off-white thumbnail: the diary on six folded sarees, one hanging price tag. Run: python thumb_minimal_diary.py"""
import subprocess
from pathlib import Path
import skia
here = Path(__file__).resolve().parent
cache = here / "render_cache"
W, H = 1280, 720
BG, INK, ORANGE = "#F7F3EA", "#23262E", "#F26A1B"
CLOTH = ["#4A5162", "#B9BCC6", "#747B8C", "#CDCFD6", "#5B6274", "#A3A8B4"]


def P(h, a=1.0, stroke=0, grow=0):
    h = h.lstrip("#")
    p = skia.Paint(AntiAlias=True, Color=skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), int(a * 255)))
    if stroke: p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke); p.setStrokeCap(skia.Paint.kRound_Cap)
    if grow: p.setStyle(skia.Paint.kStrokeAndFill_Style); p.setStrokeWidth(grow); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(247, 243, 234))
R = lambda x, y, w, h: skia.Rect.MakeXYWH(x, y, w, h)
c.translate(22, 0)
c.drawCircle(990, 350, 268, P("#ECE5D6"))
c.drawOval(R(775, 618, 430, 26), P(INK, .13))
x, w, h, gap, base = 800, 380, 34, 5, 630
for i, k in enumerate(CLOTH):                                                   # six sarees, bottom to top
    y = base - (i + 1) * h - i * gap; r = R(x + (0, 7, -5, 5, -4, 2)[i], y, w, h)
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(r, 17, 17), True); c.drawRect(r, P(k))
    c.drawRect(R(r.left(), y + h - 9, w, 4), P(BG, .75)); c.restore()
top = base - 6 * h - 5 * gap
c.save(); c.translate(975, top + 2); c.rotate(-5)                                 # the diary, standing on them
c.drawRRect(skia.RRect.MakeRectXY(R(-118, -322, 252, 320), 14, 14), P("#D9D0BC"))  # pages
for q in (0, 1, 2): c.drawLine(127 - q * 5, -310, 127 - q * 5, -14, P("#B9AE96", 1, 1.5))
c.drawRRect(skia.RRect.MakeRectXY(R(-128, -328, 240, 330), 16, 16), P(INK))
c.drawRect(R(-100, -328, 7, 330), P("#FFFFFF", .16))
c.drawRRect(skia.RRect.MakeRectXY(R(-58, -270, 130, 72), 8, 8), P(BG))
c.drawLine(-36, -246, 50, -246, P(INK, .8, 8)); c.drawLine(-36, -222, 16, -222, P(INK, .8, 8))
c.restore()
hole = (1138, 318)
cord = skia.Path(); cord.moveTo(1052, 170); cord.cubicTo(1130, 170, 1150, 240, *hole)
c.save(); c.translate(*hole); c.rotate(-8); c.scale(.86, .86)
t = skia.Path(); t.addPoly([skia.Point(*q) for q in ((-34, -32), (34, -32), (74, 16), (74, 190), (-74, 190), (-74, 16))], True)
c.drawPath(t, P(BG, grow=38)); c.drawPath(t, P(ORANGE, grow=18)); c.drawCircle(0, 0, 14, P(BG))
c.drawLine(-42, 88, 42, 88, P(BG, 1, 16)); c.drawLine(-42, 130, 14, 130, P(BG, 1, 16)); c.restore()
c.drawPath(cord, P(BG, 1, 13)); c.drawPath(cord, P("#8D93A1", 1, 6))
s.makeImageSnapshot().save(str(cache / "min2.png"))
line = lambda y, words, size: f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\an7\\pos(48,{y})\\fs{size}}}{words}\n"
(cache / "min2.ass").write_text(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
    "Style: S,Hind Siliguri,200,&H002E2623,&H002E2623,&H00000000,1,1,2,0,7,0,0,0,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
    + line(190, "একটা তারিখে লেখা—", 129) + line(322, '"১৪ ফেব্রুয়ারি"', 189), encoding="utf-8")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "min2.png", "-vf", "ass=min2.ass:fontsdir=fonts", "-frames:v", "1", "-update", "1", "../thumbnail_minimal_diary.png"], cwd=cache, check=True)
