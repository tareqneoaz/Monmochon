"""Bold flat thumbnail picture without any text: six sarees and a hanging price tag. Run: python thumb_bold.py"""
from pathlib import Path
import skia
W, H = 1280, 720
INK = "#17151F"


def P(h, a=1.0, stroke=0):
    h = h.lstrip("#")
    p = skia.Paint(AntiAlias=True, Color=skia.Color(int(h[:2], 16), int(h[2:4], 16), int(h[4:], 16), int(a * 255)))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


s = skia.Surface(W, H); c = s.getCanvas(); c.clear(skia.Color(255, 196, 46))
R = lambda x, y, w, h: skia.Rect.MakeXYWH(x, y, w, h)
c.save(); c.clipRect(R(0, 0, W, H)); c.drawCircle(1000, 372, 372, P("#FFDB70")); c.restore()      # one big quiet shape behind
c.drawRRect(skia.RRect.MakeRectXY(R(690, 640, 560, 22), 11, 11), P(INK))                        # the shelf
SAREES = [("#1F5FBF", "#FFD98A"), ("#E9E4D8", "#C2324A"), ("#0E8C7F", "#FFD98A"), ("#7A2E8E", "#FFD98A"), ("#F4F0E6", "#1F5FBF"), ("#C2263F", "#FFD98A")]
x, w, h, base = 725, 440, 90, 640
for i, (body, border) in enumerate(SAREES):                                                    # bottom to top
    r = R(x + (0, 12, -8, 10, -6, 4)[i], base - (i + 1) * h, w, h)
    rr = skia.RRect.MakeRectXY(r, 40, 40)
    c.save(); c.clipRRect(rr, True); c.drawRect(r, P(body))
    c.drawRect(R(r.left(), r.bottom() - 34, w, 15), P(border)); c.restore()                    # woven border along the edge
    c.drawLine(r.left() + 74, r.top() + 34, r.right(), r.top() + 34, P(INK, 1, 8))             # the fold
    c.drawRRect(rr, P(INK, 1, 12))
# the loose end of the top saree falls over the others, with a gold border and tassels
dx, dy, dw, dh = 772, base - 6 * h, 150, 318
drape = skia.Path(); drape.moveTo(dx + 6, dy); drape.lineTo(dx + dw - 6, dy)
drape.cubicTo(dx + dw + 14, dy + 110, dx + dw - 12, dy + 210, dx + dw + 6, dy + dh)
drape.quadTo(dx + dw * .75, dy + dh + 20, dx + dw / 2, dy + dh); drape.quadTo(dx + dw * .25, dy + dh - 20, dx - 6, dy + dh)
drape.cubicTo(dx - 20, dy + 210, dx + 8, dy + 110, dx + 6, dy); drape.close()
for k in range(5):
    tx = dx + 12 + k * (dw - 24) / 4; ty = dy + dh + (-8, -8, 2, 12, 10)[k]
    c.drawLine(tx, ty, tx, ty + 36, P(INK, 1, 24)); c.drawLine(tx, ty, tx, ty + 36, P("#FFD98A", 1, 10))
c.save(); c.clipPath(drape, True); c.drawPath(drape, P("#C2263F"))
c.drawRect(R(dx - 30, dy + dh - 92, dw + 60, 130), P("#FFD98A")); c.drawRect(R(dx - 30, dy + dh - 62, dw + 60, 22), P("#C2263F"))
wave = skia.Path(); wave.moveTo(dx + dw * .60, dy); wave.cubicTo(dx + dw * .74, dy + 90, dx + dw * .52, dy + 150, dx + dw * .62, dy + dh - 92)
c.drawPath(wave, P("#8F1830", 1, 12)); c.restore()
c.drawPath(drape, P(INK, 1, 12))
hole = (1118, 262)
cord = skia.Path(); cord.moveTo(1030, 144); cord.cubicTo(1110, 130, 1140, 190, *hole)
tag = skia.Path(); tag.addPoly([skia.Point(*q) for q in ((-44, -46), (44, -46), (92, 14), (92, 236), (-92, 236), (-92, 14))], True)
c.save(); c.translate(*hole); c.rotate(-9)
c.save(); c.translate(12, 12); c.drawPath(tag, P(INK)); c.drawPath(tag, P(INK, 1, 14)); c.restore()   # solid drop shadow
c.drawPath(tag, P("#FFFFFF")); c.drawPath(tag, P(INK, 1, 14))
c.drawCircle(0, 0, 21, P(INK)); c.restore()
c.drawPath(cord, P(INK, 1, 24)); c.drawPath(cord, P("#FFFFFF", 1, 9))
s.makeImageSnapshot().save(str(Path(__file__).resolve().parent / "thumbnail_bold_no_text.png"))
