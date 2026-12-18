"""The "Lamp and Shadow" drawing kit: flat shapes, no outlines, one warm light, red only for the key object."""
import math
import random
import skia

W, H = 1920, 1080

# ---------------------------------------------------------------- colour
def col(hexcode, a=1.0):
    h = hexcode.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), max(0, min(255, int(a * 255))))


def mix(a, b, k):
    a, b = a.lstrip("#"), b.lstrip("#")
    return "#" + "".join(f"{int(int(a[i:i+2],16)*(1-k)+int(b[i:i+2],16)*k):02x}" for i in (0, 2, 4))


def shade(c, k=0.25):
    return mix(c, "#0c1019", k)


LIGHTS = {
    #        wall       trim       floor      sky        frame      glow      glow_a vig_a
    "lamp": ("#1c2433", "#283247", "#141a26", "#14223d", "#10141d", "#ffbe62", 0.80, 0.74),
    "bulb": ("#18203a", "#252f4d", "#111728", "#0e1a33", "#0b0f1a", "#ffd089", 0.88, 0.80),
    "blue": ("#143039", "#1f424c", "#0f232b", "#17364a", "#0a181e", "#8fc6cf", 0.55, 0.70),
    "warm": ("#6a4a3b", "#7d5a47", "#4a3229", "#d99a63", "#3a251e", "#ffd08a", 0.62, 0.45),
    "dawn": ("#74758f", "#8586a0", "#535470", "#f0b48e", "#3a3b55", "#ffd9ae", 0.55, 0.38),
    "day":  ("#aebbc2", "#c2ced3", "#868d90", "#a9d2ea", "#59646b", "#fff0cc", 0.30, 0.22),
}


class Pal:
    def __init__(self, name):
        (self.wall, self.trim, self.floor, self.sky, self.frame,
         self.glow, self.glow_a, self.vig_a) = LIGHTS[name]
        self.name = name
        self.door = 1.0


# ---------------------------------------------------------------- primitives
def paint(c, a=1.0):
    return skia.Paint(AntiAlias=True, Color=col(c, a))


def stroke(c, w, a=1.0):
    return skia.Paint(AntiAlias=True, Color=col(c, a), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                      StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)


def rect(cv, x, y, w, h, c, r=0, a=1.0):
    q = skia.Rect.MakeXYWH(x, y, w, h)
    cv.drawRoundRect(q, r, r, paint(c, a)) if r else cv.drawRect(q, paint(c, a))


def oval(cv, cx, cy, rx, ry, c, a=1.0):
    cv.drawOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), paint(c, a))


def path(d):
    """A tiny path language: 'M x y', 'L x y', 'Q cx cy x y', 'C ...', 'Z'."""
    p, t, i = skia.Path(), d.split(), 0
    while i < len(t):
        k = t[i]; i += 1
        n = {"M": 2, "L": 2, "Q": 4, "C": 6, "Z": 0}[k]
        v = [float(x) for x in t[i:i + n]]; i += n
        if k == "M": p.moveTo(*v)
        elif k == "L": p.lineTo(*v)
        elif k == "Q": p.quadTo(*v)
        elif k == "C": p.cubicTo(*v)
        else: p.close()
    return p


def fill(cv, d, c, a=1.0):
    cv.drawPath(path(d), paint(c, a))


def line(cv, d, c, w, a=1.0):
    cv.drawPath(path(d), stroke(c, w, a))


# ---------------------------------------------------------------- characters
# Local space: feet at (0, 0), up is negative. A standing adult is about 620 units tall.
FACES = {
    #             brow_in brow_out eyes  smile  open
    "neutral":     (0,    0,       1.00,  0,    0),
    "sad":         (-8,   3,       0.80, -7,    0),
    "worried":     (-6,   0,       1.00, -4,    2),
    "angry":       (9,   -4,       0.85, -6,    0),
    "shocked":     (-11, -9,       1.35,  0,   11),
    "crying":      (-9,   4,       0.35, -9,    4),
    "smile":       (-1,   0,       0.85,  9,    0),
    "eyes_closed": (-4,   2,       0.00, -3,    0),
    "suspicious":  (5,   -1,       0.50, -2,    0),
    "tired":       (-3,   2,       0.55, -3,    0),
}

def face_values(name):
    """(brow_in, brow_out, eyes, smile, mouth, tear): numbers, so expressions can change gradually."""
    return [*FACES.get(name, FACES["neutral"]), 1.0 if name == "crying" else 0.0]


OUTFIT_DEFAULT = {"man": "shirt", "woman": "kameez", "boy": "tshirt", "girl": "kameez"}


class Person:
    def __init__(self, spec, seed=1):
        self.type = spec.get("type", "man")
        self.age = spec.get("age", "adult")
        self.female = self.type in ("woman", "girl")
        self.child = self.type in ("boy", "girl")
        self.elder = self.age == "elder"
        self.skin = spec.get("skin", "#c98a63")
        self.hair = spec.get("hair", "bun" if self.female else "short")
        self.hair_col = spec.get("hair_color", "#c9ccd2" if self.elder else "#17131b")
        self.outfit = spec.get("outfit", OUTFIT_DEFAULT[self.type])
        self.color = spec.get("color", "#3d5a63" if self.female else "#8793a6")
        self.color2 = spec.get("color2", mix(self.color, "#e8dcc4", 0.55))
        self.legs = spec.get("legs", "#3b4660")
        self.beard = spec.get("beard", "none")
        self.glasses = spec.get("glasses", False)
        self.cover = spec.get("cover", shade(self.color, 0.12))   # hijab / head end of a saree
        self.blinks = True
        self.scale = spec.get("scale", 0.70 if self.child else 1.0)
        self.seed = seed

    def head_xy(self, x, ground, pose, s):
        k = s * self.scale
        return x, ground + (-560 + (130 if pose == "sit" else 0)) * k

    # -- head ------------------------------------------------------
    def _back_hair(self, cv):
        h = self.hair_col
        if self.hair == "long":
            fill(cv, "M -56 -10 Q -62 -80 0 -78 Q 62 -80 56 -10 Q 74 90 58 132 L -58 132 Q -74 90 -56 -10 Z", h)
        elif self.hair == "bun":
            oval(cv, 48, -26, 34, 32, h)
            fill(cv, "M -53 0 Q -62 -78 0 -78 Q 62 -78 53 0 Q 50 22 36 30 L -36 30 Q -50 22 -53 0 Z", h)
        elif self.hair in ("hijab", "ghomta"):
            c = self.cover
            fill(cv, "M -66 0 Q -70 -92 0 -92 Q 70 -92 66 0 Q 80 74 112 118 L -112 118 Q -80 74 -66 0 Z", c)

    def _front_hair(self, cv):
        h, c = self.hair_col, self.cover
        if self.hair == "short":
            fill(cv, "M -52 -8 Q -58 -76 4 -76 Q 58 -76 52 -8 Q 44 -44 14 -46 Q -26 -40 -52 -8 Z", h)
        elif self.hair == "side":
            fill(cv, "M -52 -4 Q -62 -82 8 -78 Q 62 -72 52 -4 Q 46 -40 22 -50 Q 4 -24 -52 -4 Z", h)
        elif self.hair == "bald":
            fill(cv, "M -52 -6 Q -56 -34 -40 -44 Q -38 -20 -48 10 Z", h)
            fill(cv, "M 52 -6 Q 56 -34 40 -44 Q 38 -20 48 10 Z", h)
        elif self.hair in ("long", "bun"):
            fill(cv, "M -52 0 Q -58 -74 2 -75 Q 58 -74 52 2 Q 40 -36 8 -50 Q -12 -20 -52 0 Z", h)
        elif self.hair == "hijab":
            p = path("M -62 10 Q -68 -86 0 -86 Q 68 -86 62 10 Q 62 66 30 88 L -30 88 Q -62 66 -62 10 Z")
            hole = path("M 0 -56 C 30 -56 45 -30 45 4 C 45 38 22 62 0 62 C -22 62 -45 38 -45 4 C -45 -30 -30 -56 0 -56 Z")
            p.addPath(hole)
            p.setFillType(skia.PathFillType.kEvenOdd)
            cv.drawPath(p, paint(c))
        elif self.hair == "ghomta":
            fill(cv, "M -50 -14 Q -46 -62 2 -62 Q 46 -62 50 -14 Q 26 -46 4 -50 Q -20 -44 -50 -14 Z", h)
            fill(cv, "M -60 22 Q -72 -90 0 -90 Q 72 -90 60 22 L 50 20 Q 54 -66 0 -68 Q -54 -66 -50 20 Z", c)
            line(cv, "M -50 20 Q -54 -66 0 -68 Q 54 -66 50 20", self.color2, 5)

    def head(self, cv, face, t, look=0.0, tilt=0.0, light=-1, turn=0.0):
        bi, bo, eye, smile, mouth, tear = face_values(face) if isinstance(face, str) else face
        side_turn = 1 if turn > 0 else -1
        amount = min(1.0, abs(turn))
        cv.save()
        cv.translate(0, 62); cv.rotate(tilt); cv.translate(0, -62)
        cv.save(); cv.translate(-turn * 9, 0); self._back_hair(cv); cv.restore()
        covered = self.hair in ("hijab", "ghomta")
        if not covered:
            for side in (-1, 1):
                if amount < 0.3 or side != side_turn:
                    oval(cv, side * 50 + turn * 5, 6, 9, 14, self.skin)
        face_path = "M 0 -62 C 33 -62 49 -36 49 -2 C 49 36 24 64 0 64 C -24 64 -49 36 -49 -2 C -49 -36 -33 -62 0 -62 Z"
        fill(cv, face_path, self.skin)
        cv.save()                                              # one flat shadow on the side away from the lamp
        cv.clipPath(path(face_path), True)
        oval(cv, -light * 64, 8, 46, 90, "#3a2a3c", 0.22)
        cv.restore()
        if not covered and amount >= 0.3:                     # the near ear comes round as the head turns
            oval(cv, -side_turn * (50 - amount * 17), 8, 9, 15, shade(self.skin, 0.10))

        dx = look * 9 + turn * 15
        blink = self.blinks and ((t + self.seed * 1.7) % 4.3) < 0.13
        op = 0.0 if blink else eye
        dark = "#241a1c"
        for side in (-1, 1):
            x = side * 19 * (1 - 0.12 * amount) + dx
            narrow = 1 - (0.32 * amount if side == side_turn else 0)
            line(cv, f"M {x - side*10} {-24 + bi} Q {x} {-28 + (bi+bo)/2} {x + side*11} {-24 + bo}",
                 self.hair_col if self.elder else dark, 5.0 if not self.female else 3.8)
            if op < 0.2:
                line(cv, f"M {x-10} -6 Q {x} 1 {x+10} -6", dark, 3.4)
            else:
                ry = 6.2 * op
                oval(cv, x, -5, 10 * narrow, ry, "#f3ebe2")
                cv.save(); cv.clipRect(skia.Rect.MakeLTRB(x - 10 * narrow, -5 - ry, x + 10 * narrow, -5 + ry), True)
                oval(cv, x + look * 2.5, -4.5, 4.8, 5.2, dark)
                cv.restore()
                line(cv, f"M {x-11*narrow} -5 Q {x} {-5-ry*2.1} {x+11*narrow} -5", dark, 3.0)
        line(cv, f"M {dx} 0 Q {dx-4+turn*16} 17 {dx+4} 18", shade(self.skin, 0.28), 3.2)
        my = 36
        if mouth > 3:
            oval(cv, dx, my, 9 + mouth * 0.3, mouth * 0.85, "#5a252a")
        else:
            line(cv, f"M {dx-14} {my} Q {dx} {my + smile} {dx+14} {my}", "#7c3b38", 3.8)
        if self.female and not self.child:
            line(cv, f"M {dx-8} {my+2} Q {dx} {my + smile + 4 + mouth} {dx+8} {my+2}", "#8e4644", 2.6, 0.7)
        if self.elder:
            for side in (-1, 1):
                line(cv, f"M {side*30+dx} 8 Q {side*34+dx} 20 {side*26+dx} 30", shade(self.skin, 0.25), 2.2, 0.8)
            line(cv, "M -16 -40 Q 0 -44 16 -40", shade(self.skin, 0.2), 2.0, 0.7)
        if self.beard == "full":
            fill(cv, f"M -46 16 Q -42 80 0 84 Q 42 80 46 16 Q 28 48 {dx+16} 36 Q {dx} 24 {dx-16} 36 Q -28 48 -46 16 Z",
                 self.hair_col)
            line(cv, f"M {dx-12} {my+4} Q {dx} {my+4+smile*0.6} {dx+12} {my+4}", "#6a2f31", 3.0)
        elif self.beard == "mustache":
            fill(cv, f"M {dx-22} 34 Q {dx} 20 {dx+22} 34 Q {dx} 30 {dx-22} 34 Z", self.hair_col)
        elif self.beard == "stubble":
            fill(cv, "M -42 24 Q -34 64 0 66 Q 34 64 42 24 Q 22 52 0 50 Q -22 52 -42 24 Z", self.hair_col, 0.30)
        if tear > 0.05:
            fall = (t * 0.45 + self.seed * 0.3) % 1.0
            x, y = 22 + dx, 6 + fall * 48
            fill(cv, f"M {x} {y-9} Q {x+7} {y+4} {x} {y+6} Q {x-7} {y+4} {x} {y-9} Z", "#bfe3f5", 0.95 * (1 - fall * 0.5) * tear)
        if self.glasses:
            for side in (-1, 1):
                cv.drawRoundRect(skia.Rect.MakeXYWH(side * 19 + dx - 15, -17, 30, 23), 7, 7, stroke("#10141d", 3))
            line(cv, f"M {dx-4} -8 L {dx+4} -8", "#10141d", 3)
        cv.save(); cv.translate(turn * 6, 0); self._front_hair(cv); cv.restore()
        cv.restore()

    # -- body ------------------------------------------------------
    def _legs(self, cv, pose):
        if pose == "sit":
            fill(cv, "M -92 -150 L 92 -150 L 104 -96 L -104 -96 Z", self._lower())
            for sx in (-62, 62):
                rect(cv, sx - 24, -100, 48, 94, self._lower(), 12)
                oval(cv, sx + 4, -4, 32, 12, "#10141d")
            return
        if self.outfit in ("saree",):
            fill(cv, "M -70 -280 L 70 -280 Q 96 -130 86 -6 L -86 -6 Q -96 -130 -70 -280 Z", self.color)
            fill(cv, "M -86 -34 L 86 -34 L 86 -6 L -86 -6 Z", self.color2)
            oval(cv, -30, -3, 26, 9, shade(self.skin, 0.2)); oval(cv, 34, -3, 26, 9, shade(self.skin, 0.2))
        elif self.outfit == "lungi":
            fill(cv, "M -68 -280 L 68 -280 L 74 -30 L -74 -30 Z", self.legs)
            line(cv, "M 8 -270 L 18 -34", shade(self.legs, 0.3), 5)
            for sx in (-32, 32):
                rect(cv, sx - 15, -32, 30, 28, self.skin); oval(cv, sx + 4, -3, 28, 9, "#10141d")
        else:
            fill(cv, "M -66 -285 L 66 -285 L 58 -8 L 14 -8 L 0 -190 L -14 -8 L -58 -8 Z", self.legs)
            oval(cv, -38, -6, 34, 12, "#10141d"); oval(cv, 40, -6, 34, 12, "#10141d")

    def _walk_legs(self, cv, phase, direction):
        """One walking step cycle. Returns how far to lower the body so a foot stays on the floor."""
        hip, thigh, shin = -270.0, 138.0, 132.0
        legs = []
        for i in (0, 1):
            ph = phase + math.pi * i
            a = math.radians(23) * math.sin(ph)
            bend = math.radians(38) * max(0.0, math.cos(ph))
            kx, ky = direction * thigh * math.sin(a), hip + thigh * math.cos(a)
            ax, ay = kx + direction * shin * math.sin(a - bend), ky + shin * math.cos(a - bend)
            legs.append((kx, ky, ax, ay))
        drop = -8.0 - max(l[3] for l in legs)
        cv.save(); cv.translate(0, drop)
        if self.outfit in ("saree", "lungi"):
            for kx, ky, ax, ay in legs:
                oval(cv, ax + direction * 10, ay + 4, 27, 10, "#10141d" if self.outfit == "lungi" else shade(self.skin, 0.2))
            c = self.color if self.outfit == "saree" else self.legs
            front, back = max(l[2] for l in legs), min(l[2] for l in legs)
            fill(cv, f"M -68 -282 L 68 -282 L {max(70, front + 26)} -34 L {min(-70, back - 26)} -34 Z", c)
        else:
            for i, (kx, ky, ax, ay) in enumerate(legs):
                c = shade(self.legs, 0.25) if i else self.legs
                cv.drawPath(path(f"M 0 {hip} L {kx} {ky} L {ax} {ay}"), stroke(c, 46))
                oval(cv, ax + direction * 14, ay + 4, 33, 12, "#10141d")
        cv.restore()
        return drop

    def _lower(self):
        return self.color if self.outfit == "saree" else self.legs

    def _torso(self, cv, pose):
        c, d = self.color, shade(self.color, 0.28)
        long = self.outfit in ("panjabi", "kameez") and pose != "sit"
        bottom = -150 if long else -262
        w = 62 if self.female else 74
        flare = 22 if long else 4
        fill(cv, f"M {-w} -470 Q 0 -500 {w} -470 Q {w+20} -450 {w+10} -380 L {w-6} -330 L {w+flare} {bottom} "
                 f"L {-w-flare} {bottom} L {-w+6} -330 L {-w-10} -380 Q {-w-20} -450 {-w} -470 Z", c)
        fill(cv, f"M {w*0.45} -480 Q {w+18} -455 {w+10} -380 L {w-6} -330 L {w+flare} {bottom} L {w*0.35} {bottom} Z", d)
        if self.outfit == "shirt":
            fill(cv, "M -26 -488 L 0 -452 L 26 -488 L 14 -494 L 0 -476 L -14 -494 Z", self.color2)
            line(cv, f"M 0 -452 L 0 {bottom-4}", d, 4)
        elif self.outfit == "panjabi":
            line(cv, "M 0 -484 L 0 -360", self.color2, 7)
            for y in (-460, -430, -400, -370):
                oval(cv, 0, y, 4, 4, d)
        elif self.outfit == "kameez":
            fill(cv, f"M {-w+4} -476 Q -20 -400 -6 {bottom-10} L -46 {bottom-10} Q -50 -400 {-w-8} -452 Z", self.color2)
        elif self.outfit == "saree":
            fill(cv, f"M {-w-4} -462 L {-w+34} -478 Q 20 -380 {w+4} -300 L {w-4} -262 Q -10 -330 {-w-4} -462 Z", self.color2)

    def _arm(self, cv, side, pts, c):
        (sx, sy), (ex, ey), (hx, hy) = pts
        cv.drawPath(path(f"M {sx} {sy} Q {ex} {ey} {hx} {hy}"), stroke(c, 38 if self.female else 44))

    def arm_points(self, arms, facing):
        base = lambda s: (s * (58 if self.female else 70), -448)
        down = lambda s: [base(s), (s * 112, -360), (s * 88, -262)]
        out = {-1: down(-1), 1: down(1)}
        if arms == "hold":
            out = {s: [base(s), (s * 128, -305), (s * 34, -322)] for s in (-1, 1)}
        elif arms == "show":
            out = {s: [base(s), (s * 150, -330), (s * 48, -392)] for s in (-1, 1)}
        elif arms == "face":
            out = {s: [base(s), (s * 140, -350), (s * 30, -520)] for s in (-1, 1)}
        elif arms == "folded":
            out = {s: [base(s), (s * 126, -330), (-s * 34, -362 - s * 8)] for s in (-1, 1)}
        elif arms == "point":
            out[facing] = [base(facing), (facing * 120, -405), (facing * 208, -440)]
        elif arms == "reach":
            out[facing] = [base(facing), (facing * 112, -340), (facing * 190, -372)]
        elif arms == "chest":
            out[facing] = [base(facing), (facing * 138, -320), (facing * 8, -392)]
        elif arms == "phone":
            out[facing] = [base(facing), (facing * 150, -380), (facing * 60, -535)]
        return out

    def hand_pose(self, arms, facing):
        """(arm points, where a held object sits) for a named pose."""
        f = 1 if facing >= 0 else -1
        pts = self.arm_points(arms, f)
        if arms in ("hold", "folded", "show"):
            hx, hy = (pts[-1][2][0] + pts[1][2][0]) / 2, (pts[-1][2][1] + pts[1][2][1]) / 2
        else:
            hx, hy = pts[f][2]
        return pts, (hx, hy - (22 if arms in ("hold", "show") else 6))

    def draw(self, cv, x, ground, s=1.0, pose="stand", face="neutral", arms="down", look=0.0, tilt=0.0,
             facing=1, t=0.0, light=-1, held=None, turn=0.0, walk=None, walk_dir=1):
        k = s * self.scale
        sit = 130 if pose == "sit" else 0
        breathe = 1.0 + 0.006 * math.sin(t * 1.9 + self.seed)
        cv.save()
        cv.translate(x, ground); cv.scale(k, k)
        if pose != "sit":
            oval(cv, 0, 0, 130, 22, "#05070d", 0.35)
        if walk is None:
            self._legs(cv, pose)
        else:
            cv.translate(0, self._walk_legs(cv, walk, walk_dir))
        cv.translate(0, sit)
        cv.save()
        cv.translate(0, -262); cv.scale(1, breathe); cv.translate(0, 262)
        self._torso(cv, pose)
        rect(cv, -17, -520, 34, 48, shade(self.skin, 0.2), 8)
        cv.save(); cv.translate(0, -560 + (6 if self.elder else 0))
        if self.child:
            cv.scale(1.16, 1.16)
        self.head(cv, face, t, look, tilt, light, turn)
        cv.restore()
        if isinstance(arms, str):                      # a named pose
            pts, at = self.hand_pose(arms, facing)
        else:                                          # points part-way between two poses
            pts, at = arms
        if walk is not None and not held:              # swing the free arms against the legs
            pts = {k_: [p[0], (p[1][0] + walk_dir * 24 * math.sin(walk) * k_, p[1][1]),
                        (p[2][0] + walk_dir * 52 * math.sin(walk) * k_, p[2][1])] for k_, p in pts.items()}
        for side in (-1, 1):
            self._arm(cv, side, pts[side], shade(self.color, 0.14 if side < 0 else 0.34))
        if held:
            draw_prop(cv, held[0], at[0], at[1], 1.0, held[1], t)
        for side in (-1, 1):
            hx, hy = pts[side][2]
            oval(cv, hx, hy, 19, 17, self.skin)
        cv.restore()
        cv.restore()


# ---------------------------------------------------------------- props
RED, RED_D = "#d9483b", "#a8332b"
PROPS = ("envelope", "letter", "deed", "phone", "photo", "cup", "bag", "suitcase", "key", "money",
         "medicine", "bangles", "box", "lamp", "notebook", "food_plate")


def draw_prop(cv, kind, x, y, s=1.0, hero=False, t=0.0):
    """Centre at (x, y); about 130 units wide at s=1."""
    main, dark = (RED, RED_D) if hero else ("#9aa7b8", "#6f7c8e")
    paper_c = "#e9e1cc"
    cv.save(); cv.translate(x, y); cv.scale(s, s)
    if kind == "envelope":
        cv.rotate(-4)
        rect(cv, -62, -38, 124, 78, main if hero else paper_c, 4)
        fill(cv, "M -62 -36 L 0 8 L 62 -36 Z", dark if hero else "#cfc5ab")
    elif kind in ("letter", "deed"):
        cv.rotate(-3)
        rect(cv, -48, -66, 96, 130, paper_c, 3)
        for i in range(6):
            rect(cv, -36, -48 + i * 15, 72 if i % 3 else 54, 4, "#8c8574", 2)
        if kind == "deed":
            rect(cv, -36, -60, 72, 8, "#6d6a5c", 3)
        if hero or kind == "deed":
            oval(cv, 22, 44, 14, 14, RED if hero else "#7d8a6a")
    elif kind == "phone":
        rect(cv, -30, -56, 60, 112, "#10141d", 11)
        rect(cv, -25, -48, 50, 94, "#bfe0f2", 5)
        if hero:
            rect(cv, -25, -48, 50, 20, RED, 4)
        for i in range(3):
            rect(cv, -18, -18 + i * 17, 36 - i * 7, 8, "#6f93aa", 4)
    elif kind == "photo":
        rect(cv, -58, -48, 116, 96, main, 4)
        rect(cv, -47, -37, 94, 74, "#c7b9a0")
        oval(cv, -17, -6, 14, 16, "#8a6a55"); oval(cv, 18, 2, 11, 13, "#8a6a55")
        fill(cv, "M -40 37 Q -17 2 6 37 Z", "#5d6b78"); fill(cv, "M -2 37 Q 18 12 40 37 Z", "#7a5c66")
    elif kind == "cup":
        fill(cv, "M -26 -26 L 26 -26 L 20 28 L -20 28 Z", main if hero else "#c9b79c")
        line(cv, "M 25 -16 Q 48 -12 22 12", main if hero else "#c9b79c", 7)
        for i in (-1, 1):
            w = math.sin(t * 2 + i) * 6
            line(cv, f"M {i*9} -34 Q {i*9+w} -52 {i*9} -68", "#ffffff", 4, 0.25)
    elif kind in ("bag", "suitcase"):
        line(cv, "M -26 -36 Q 0 -74 26 -36", dark, 9)
        rect(cv, -66, -38, 132, 88, main, 14 if kind == "bag" else 8)
        rect(cv, -66, -4, 132, 10, dark)
    elif kind == "key":
        cv.drawCircle(-30, 0, 22, stroke(main if hero else "#d8b45a", 11))
        line(cv, "M -8 0 L 52 0 M 34 0 L 34 18 M 50 0 L 50 14", main if hero else "#d8b45a", 11)
    elif kind == "money":
        for i in range(3):
            rect(cv, -60 + i * 7, -28 - i * 9, 112, 50, "#7fae86" if i < 2 else "#9cc7a0", 4)
        oval(cv, 12, -22, 14, 14, "#5f8a67")
        if hero:
            rect(cv, -18, -46, 16, 52, RED)
    elif kind == "medicine":
        rect(cv, -54, -30, 108, 60, "#c9d1d8", 8)
        for i in range(4):
            for j in range(2):
                oval(cv, -36 + i * 24, -12 + j * 24, 8, 8, RED if hero else "#8fa0ad")
    elif kind == "bangles":
        for i, dx in enumerate((-22, 0, 22)):
            cv.drawCircle(dx, i % 2 * 8, 28, stroke(RED if hero else "#d8b45a", 8))
    elif kind == "box":
        rect(cv, -56, -30, 112, 72, main, 6)
        rect(cv, -62, -46, 124, 22, dark, 6)
        rect(cv, -9, -12, 18, 20, "#d8b45a", 3)
    elif kind == "notebook":
        rect(cv, -48, -62, 96, 124, main, 6)
        rect(cv, -48, -62, 16, 124, dark, 4)
        rect(cv, -16, -40, 48, 24, paper_c, 3)
    elif kind == "lamp":
        oval(cv, 0, 78, 50, 12, "#10141d")
        line(cv, "M 0 76 L 0 -6", "#10141d", 10)
        fill(cv, "M -44 -58 L 44 -58 L 72 4 L -72 4 Z", "#e0a33c")
    elif kind == "food_plate":
        oval(cv, 0, 6, 66, 22, "#d6dbe0"); oval(cv, 0, 0, 40, 16, "#efe9d8")
        oval(cv, 22, 2, 14, 7, RED if hero else "#c2873f")
    cv.restore()


# ---------------------------------------------------------------- sets
# Each set draws a back layer; some also draw a front layer over seated people.
GROUND = {"stand": 985, "sit": 985}
LIGHT_AT = {"dining": (560, 700), "room": (420, 640), "bedroom": (1500, 640), "kitchen": (560, 260),
            "courtyard": (420, 520), "street": (420, 300), "rooftop": (1500, 260), "hospital": (960, 220),
            "office": (620, 640), "tea_stall": (960, 420), "plain": (760, 460)}


def window(cv, p, x, y, w=330, h=300, moon=True):
    rect(cv, x, y, w, h, p.frame)
    rect(cv, x + 18, y + 18, w - 36, h - 36, p.sky)
    if p.name in ("lamp", "bulb", "blue") and moon:
        oval(cv, x + w - 86, y + 78, 28, 28, "#e8e6d8")
    fill(cv, f"M {x+18} {y+h-18} L {x+18} {y+h-84} Q {x+70} {y+h-120} {x+105} {y+h-78} Q {x+130} {y+h-132} {x+176} {y+h-84} "
             f"L {x+176} {y+h-18} Z", shade(p.sky, 0.45))
    for i in range(1, 5):
        line(cv, f"M {x+18+i*(w-36)/5} {y+18} L {x+18+i*(w-36)/5} {y+h-18}", p.frame, 8)
    for j in (1, 2):
        line(cv, f"M {x+18} {y+18+j*(h-36)/3} L {x+w-18} {y+18+j*(h-36)/3}", p.frame, 8)


def door(cv, p, x, y=200, w=310, h=640, inside=None, edge=24):
    """p.door: 0 = shut, 1 = open."""
    o = p.door
    ix, iy, iw, ih = x + edge, y + edge, w - 2 * edge, h - edge
    rect(cv, x, y, w, h, p.frame)
    rect(cv, ix, iy, iw, ih, inside or mix(p.sky, "#9fb4d6", 0.45))
    lw, hinge, lift = iw * (1 - 0.78 * o), ix + iw, ih * 0.05 * o
    leaf = mix(p.trim, "#7a5a45", 0.30)
    fill(cv, f"M {hinge} {iy} L {hinge-lw} {iy+lift} L {hinge-lw} {iy+ih} L {hinge} {iy+ih} Z", leaf)
    for k in (0.12, 0.54):
        fill(cv, f"M {hinge-lw*0.16} {iy+ih*k} L {hinge-lw*0.84} {iy+ih*k+lift*0.6} L {hinge-lw*0.84} {iy+ih*(k+0.32)} "
                 f"L {hinge-lw*0.16} {iy+ih*(k+0.32)} Z", shade(leaf, 0.22))
    oval(cv, hinge - lw + max(7, lw * 0.12), iy + ih * 0.52, 7, 7, "#c9a45c")
    if o > 0.02:                                           # light falling through the gap onto the floor
        fill(cv, f"M {ix} {iy+ih} L {hinge-lw} {iy+ih} L {hinge-lw-iw*0.2*o} {iy+ih+170} L {ix-iw*0.7*o} {iy+ih+170} Z",
             p.glow, 0.20 * o)


def interior(cv, p, floor_y=840):
    rect(cv, 0, 0, W, H, p.wall)
    rect(cv, 0, floor_y, W, H - floor_y, p.floor)
    rect(cv, 0, 232, W, 10, p.trim)


def sky_bg(cv, p):
    shader = skia.GradientShader.MakeLinear([(0, 0), (0, H * 0.75)], [col(shade(p.sky, 0.35)), col(p.sky)])
    cv.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=shader))
    if p.name in ("lamp", "bulb", "blue"):
        rnd = random.Random(7)
        for _ in range(70):
            oval(cv, rnd.uniform(0, W), rnd.uniform(0, 420), 2.2, 2.2, "#dfe6f2", rnd.uniform(0.3, 0.9))
        oval(cv, 1560, 190, 54, 54, "#e8e6d8")


def back_dining(cv, p):
    interior(cv, p)
    window(cv, p, 170, 260)
    rect(cv, 1330, 300, 200, 150, p.frame, 6); rect(cv, 1346, 316, 168, 118, p.trim)
    rect(cv, 850, 560, 230, 330, p.frame, 8); rect(cv, 872, 582, 186, 290, p.wall)      # chair back


def front_dining(cv, p):
    top = mix("#8a5a3b", p.floor, 0.15)
    fill(cv, "M 420 800 L 1500 800 L 1560 848 L 360 848 Z", top)
    rect(cv, 360, 848, 1200, 34, shade(top, 0.35))
    for x in (400, 1484):
        rect(cv, x, 882, 36, 198, shade(top, 0.35))
    draw_prop(cv, "lamp", 560, 744, 1.0)


def back_room(cv, p):
    interior(cv, p)
    window(cv, p, 150, 270)
    door(cv, p, 1450)
    rect(cv, 760, 300, 150, 190, p.frame, 6); rect(cv, 776, 316, 118, 158, p.trim)
    rect(cv, 980, 340, 120, 100, p.frame, 6); rect(cv, 992, 352, 96, 76, p.trim)
    rect(cv, 330, 780, 170, 20, p.frame); rect(cv, 350, 800, 18, 90, p.frame); rect(cv, 462, 800, 18, 90, p.frame)
    draw_prop(cv, "lamp", 415, 698, 1.0)


def back_bedroom(cv, p):
    interior(cv, p)
    window(cv, p, 650, 260, 380, 320)
    rect(cv, 140, 300, 300, 560, p.frame, 10)                                           # almirah
    for x in (160, 295):
        rect(cv, x, 322, 125, 500, p.trim, 6)
        oval(cv, x + (108 if x == 160 else 18), 570, 8, 8, "#c9a45c")
    rect(cv, 1180, 620, 600, 260, p.frame, 24)                                          # bed
    rect(cv, 1180, 720, 600, 90, mix("#7c5a6b", p.floor, 0.35), 16)
    rect(cv, 1600, 668, 160, 70, "#cfc9bb", 26)
    draw_prop(cv, "lamp", 1490, 560, 0.8)


def back_kitchen(cv, p):
    interior(cv, p)
    window(cv, p, 780, 270, 360, 260, moon=False)
    for y in (330, 450):
        rect(cv, 160, y, 460, 16, p.frame)
        for i, x in enumerate(range(200, 590, 82)):
            h = 54 + (i % 3) * 14
            rect(cv, x, y - h, 56, h, mix(("#9aa7b8", "#b88a5a", "#6f8f7a")[i % 3], p.wall, 0.35), 12)
    rect(cv, 1280, 650, 520, 240, p.frame, 8); rect(cv, 1280, 640, 520, 24, p.trim)
    oval(cv, 1440, 622, 86, 30, "#59616e"); rect(cv, 1354, 560, 172, 62, "#59616e", 22)


def back_courtyard(cv, p):
    sky_bg(cv, p)
    rect(cv, 0, 780, W, 300, mix("#6d5a45", p.floor, 0.5))
    tin = mix("#6f8791", p.wall, 0.45)
    rect(cv, 180, 460, 760, 340, mix("#9a7a62", p.wall, 0.55))
    fill(cv, "M 130 470 L 560 270 L 990 470 Z", tin)
    for i in range(11):
        line(cv, f"M 560 280 L {190 + i*76} 466", shade(tin, 0.25), 5)
    door(cv, p, 300, 540, 150, 260, mix(p.glow, p.wall, 0.45), 16)
    rect(cv, 600, 560, 180, 140, p.frame); rect(cv, 614, 574, 152, 112, mix(p.glow, p.wall, 0.6))
    rect(cv, 1580, 380, 52, 430, shade("#5a4436", 0.3))
    leaf = mix("#3f6b4c", p.wall, 0.45)
    for x, y, r in ((1606, 330, 170), (1480, 400, 110), (1730, 390, 120), (1610, 210, 110)):
        oval(cv, x, y, r, r * 0.8, leaf)


def back_street(cv, p):
    sky_bg(cv, p)
    rnd = random.Random(11)
    x = 0
    while x < W:
        w, h = rnd.randint(220, 380), rnd.randint(420, 700)
        c = mix(rnd.choice(("#7a6a73", "#5f6f80", "#8a7560", "#586a66")), p.wall, 0.6)
        rect(cv, x, 860 - h, w - 12, h, c)
        for yy in range(860 - h + 40, 700, 100):
            for xx in range(x + 34, x + w - 90, 90):
                lit = rnd.random() < (0.28 if p.name in ("lamp", "bulb", "blue") else 0.0)
                rect(cv, xx, yy, 48, 58, p.glow if lit else shade(c, 0.35), 4)
        x += w
    rect(cv, 0, 860, W, 220, p.floor)
    rect(cv, 400, 220, 22, 660, p.frame)
    oval(cv, 430, 262, 30, 20, p.glow)
    for y in (200, 238, 280):
        line(cv, f"M 0 {y} Q 960 {y+70} 1920 {y-10}", "#0b0e16", 4)


def back_rooftop(cv, p):
    sky_bg(cv, p)
    rnd = random.Random(3)
    for x in range(0, W, 130):
        h = rnd.randint(90, 300)
        rect(cv, x, 720 - h, 118, h, shade(p.sky, 0.55))
    rect(cv, 0, 700, W, 380, p.floor)
    rect(cv, 0, 640, W, 24, p.trim)
    for x in range(30, W, 110):
        rect(cv, x, 660, 16, 130, p.trim)
    rect(cv, 150, 380, 260, 230, p.frame, 20)
    for x in (180, 360):
        rect(cv, x, 600, 20, 190, p.frame)
    line(cv, "M 410 470 Q 1100 540 1800 440", "#0b0e16", 4)


def back_hospital(cv, p):
    pale = mix(p.wall, "#9fc2c0", 0.22)
    rect(cv, 0, 0, W, H, pale)
    rect(cv, 0, 840, W, 240, p.floor)
    rect(cv, 0, 600, W, 24, p.trim)
    for x in (140, 1500):
        rect(cv, x, 260, 280, 580, p.frame); rect(cv, x + 20, 280, 240, 560, p.trim)
        rect(cv, x + 80, 340, 120, 120, p.sky, 8)
    rect(cv, 860, 280, 200, 120, "#d8e2e4", 8)
    rect(cv, 940, 300, 40, 80, "#59646b"); rect(cv, 920, 320, 80, 40, "#59646b")
    rect(cv, 560, 740, 800, 30, p.frame, 8)
    for x in range(600, 1330, 180):
        rect(cv, x, 650, 130, 96, p.frame, 16); rect(cv, x + 52, 770, 22, 110, p.frame)


def back_office(cv, p):
    interior(cv, p)
    window(cv, p, 1380, 260, 360, 320, moon=False)
    rect(cv, 150, 280, 420, 560, p.frame, 8)
    rnd = random.Random(5)
    for y in (300, 440, 580, 720):
        x = 170
        while x < 520:
            w = rnd.randint(26, 46)
            rect(cv, x, y + rnd.randint(4, 24), w, 108 - rnd.randint(4, 20),
                 mix(rnd.choice(("#9a6a55", "#6a7f9a", "#8f8a5f")), p.wall, 0.45), 4)
            x += w + 6
    oval(cv, 960, 330, 56, 56, p.trim); line(cv, "M 960 330 L 960 296 M 960 330 L 984 344", p.frame, 7)


def front_office(cv, p):
    top = mix("#6e4b38", p.floor, 0.2)
    rect(cv, 460, 800, 1000, 40, top, 8)
    rect(cv, 500, 840, 920, 240, shade(top, 0.35))
    draw_prop(cv, "lamp", 620, 722, 1.0)
    rect(cv, 1240, 770, 130, 30, "#d9d2c0", 4); rect(cv, 1250, 748, 112, 22, "#c8bfa8", 4)


def back_tea_stall(cv, p):
    sky_bg(cv, p)
    rect(cv, 0, 860, W, 220, p.floor)
    rect(cv, 430, 300, 1060, 580, mix("#7a5a40", p.wall, 0.55))
    fill(cv, "M 360 330 L 470 220 L 1450 220 L 1560 330 Z", mix("#6f8791", p.wall, 0.4))
    rect(cv, 500, 400, 920, 14, p.frame)
    for i, x in enumerate(range(540, 1380, 110)):
        rect(cv, x, 330 + (i % 2) * 12, 72, 70 - (i % 2) * 12, mix("#d8b45a", p.wall, 0.35), 16)
    line(cv, "M 960 230 L 960 400", p.frame, 6); oval(cv, 960, 420, 26, 30, p.glow)


def front_tea_stall(cv, p):
    top = mix("#7a5236", p.floor, 0.2)
    rect(cv, 430, 790, 1060, 44, top, 8); rect(cv, 460, 834, 1000, 246, shade(top, 0.35))
    for x in (560, 640, 720):
        draw_prop(cv, "cup", x, 764, 0.8)
    oval(cv, 1330, 740, 66, 54, "#59616e"); line(cv, "M 1385 726 L 1440 690", "#59616e", 18)


def back_plain(cv, p):
    rect(cv, 0, 0, W, H, p.wall)
    rect(cv, 0, 860, W, 220, p.floor)


SETS = {
    "dining": (back_dining, front_dining), "room": (back_room, None), "bedroom": (back_bedroom, None),
    "kitchen": (back_kitchen, None), "courtyard": (back_courtyard, None), "street": (back_street, None),
    "rooftop": (back_rooftop, None), "hospital": (back_hospital, None), "office": (back_office, front_office),
    "tea_stall": (back_tea_stall, front_tea_stall), "plain": (back_plain, None),
}


# ---------------------------------------------------------------- light and weather
def glow(cv, p, x, y, rx=900, ry=640, strength=1.0):
    a = p.glow_a * strength
    shader = skia.GradientShader.MakeRadial(
        (0, 0), 1.0, [col(p.glow, a), col(p.glow, a * 0.32), col(p.glow, 0.0)], [0.0, 0.5, 1.0])
    cv.save(); cv.translate(x, y); cv.scale(rx, ry)
    cv.drawRect(skia.Rect.MakeLTRB(-1, -1, 1, 1),
                skia.Paint(Shader=shader, BlendMode=skia.BlendMode.kScreen))
    cv.restore()


def vignette(cv, w, h, a, cx=0.5, cy=0.5):
    shader = skia.GradientShader.MakeRadial(
        (0, 0), 1.0, [col("#05070d", 0.0), col("#05070d", 0.0), col("#05070d", a)], [0.0, 0.45, 1.0])
    cv.save(); cv.translate(w * cx, h * cy); cv.scale(w * 0.74, h * 0.80)
    cv.drawRect(skia.Rect.MakeLTRB(-2, -2, 2, 2), skia.Paint(Shader=shader))
    cv.restore()


def rain(cv, w, h, t):
    rnd = random.Random(23)
    pen = stroke("#cfe0f5", max(1.0, h / 600), 0.38)
    for _ in range(260):
        x, y0, sp = rnd.uniform(-0.1, 1.1) * w, rnd.uniform(0, 1), rnd.uniform(1.3, 2.1)
        y = ((y0 + t * sp) % 1.15 - 0.1) * h
        cv.drawLine(x, y, x - h * 0.012, y + h * 0.055, pen)


def dust(cv, w, h, t):
    rnd = random.Random(31)
    for _ in range(46):
        x = (rnd.uniform(0, 1) + t * rnd.uniform(-0.008, 0.012)) % 1 * w
        y = (rnd.uniform(0, 1) - t * rnd.uniform(0.004, 0.016)) % 1 * h
        oval(cv, x, y, h / 380, h / 380, "#ffe3ae", 0.2 + 0.2 * math.sin(t + rnd.uniform(0, 6)))
