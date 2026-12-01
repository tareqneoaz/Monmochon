"""Parametric silhouette characters -> assets/characters/<name>_<pose>.svg

Every character keeps one fixed set of proportions and clothing shapes; poses only change
joint angles, so a character is recognizable by outline in every shot.
Profile poses face RIGHT (mirror in the compositor for left). Ground line: y = G.
Angles in degrees. Shoulder/hip: 0 = hanging straight down, + = forward (toward +x).
Elbow: + = forearm folds forward/up. Knee: + = shin folds backward.
"""
import math
from pathlib import Path

from svgkit import capsule, ellipse, poly, rotate, smooth, write_svg, path_el

OUT = Path(__file__).resolve().parent / "characters"
W, H, G = 900, 1300, 1240   # canvas, ground line (room for reaches and a raised rod)

CHARS = {
    #            height  build  neck  hair            top            bottom      stoop
    "tanvir":   dict(h=1000, build=1.00, neck=29, hair="short", top="shirt", bottom="trousers", stoop=0),
    "raisa":    dict(h=930, build=0.86, neck=24, hair="bun", top="sari", bottom="sari", stoop=0),
    "karim":    dict(h=960, build=0.95, neck=27, hair="bald_beard", top="shawl", bottom="lungi", stoop=16),
    "matin":    dict(h=1010, build=1.38, neck=44, hair="cropped_beard", top="panjabi", bottom="pajama", stoop=0),
    "henchman": dict(h=985, build=0.95, neck=31, hair="cropped", top="vest", bottom="lungi", stoop=5),
    "manager":  dict(h=975, build=1.22, neck=34, hair="balding", top="shirt", bottom="trousers", stoop=3),
    "police":   dict(h=1005, build=1.05, neck=31, hair="cap", top="shirt", bottom="trousers", stoop=0),
    "shopkeeper": dict(h=965, build=1.0, neck=29, hair="cropped", top="shirt", bottom="lungi", stoop=2),
}

# ---------------------------------------------------------------- poses
BASE = dict(lean=0, head=0, arm_n=(4, 8), arm_f=(-4, 8), leg_n=(3, 0), leg_f=(-3, 0),
            sit=False, prop=None)
POSES = {
    "stand":        {},
    "walk":         dict(arm_n=(-14, 12), arm_f=(16, 12), leg_n=(17, 4), leg_f=(-13, 16), lean=3),
    "head_bowed":   dict(lean=7, head=28, arm_n=(2, 14), arm_f=(-2, 14)),
    "sit":          dict(sit=True, leg_n=(88, 92), leg_f=(84, 88), arm_n=(18, 60), arm_f=(14, 60), lean=4),
    "clutch":       dict(arm_n=(14, 96), arm_f=(10, 92), head=10, lean=3, prop="ledger_chest"),
    "offer_ledger": dict(arm_n=(58, 22), arm_f=(8, 30), lean=5, head=6, prop="ledger_hand"),
    "reach":        dict(arm_n=(72, 8), arm_f=(10, 20), lean=6, head=6),
    "rod":          dict(arm_n=(10, 18), prop="rod_down"),
    "rod_raised":   dict(arm_n=(150, 20), arm_f=(30, 30), lean=-4, prop="rod_up", leg_n=(14, 4), leg_f=(-12, 6)),
    "sofa_sprawl":  dict(sit=True, leg_n=(118, 150), leg_f=(84, 88), arm_n=(-38, 30), arm_f=(30, 60), lean=-12, head=-4),
    "write":        dict(sit=True, leg_n=(88, 92), leg_f=(84, 88), arm_n=(36, 44), arm_f=(32, 48), lean=18, head=24),
    "cup":          dict(sit=True, leg_n=(88, 92), leg_f=(84, 88), arm_n=(16, 80), arm_f=(12, 76), lean=2, head=6, prop="cup"),
    "glass_offer":  dict(arm_n=(48, 40), arm_f=(40, 46), lean=4, head=14, prop="glass"),
}


def P(char: str, pose: str) -> dict:
    p = dict(BASE)
    p.update(POSES[pose])
    if pose == "walk" and CHARS[char]["bottom"] in ("sari", "lungi"):
        p.update(leg_n=(8, 2), leg_f=(-6, 5))   # short stride: feet stay under the hem
    return p


def limb(origin, length, ang_deg):
    """End point of a limb hanging from origin rotated forward by ang_deg."""
    a = math.radians(ang_deg)
    return (origin[0] + length * math.sin(a), origin[1] + length * math.cos(a))


# ---------------------------------------------------------------- profile builder
HEAD = [(-58, -6), (-55, -44), (-34, -70), (0, -78), (34, -70), (53, -48), (60, -22), (61, -4),
        (71, 16), (62, 24), (64, 33), (58, 44), (50, 58), (30, 64), (12, 62), (-14, 50), (-40, 38),
        (-54, 22)]
HAIR = {
    "short":  [(-62, 2), (-62, -48), (-40, -82), (-2, -94), (36, -86), (58, -62), (63, -44), (50, -46),
               (34, -62), (0, -70), (-32, -58), (-52, -30), (-56, 0)],
    "bun":    [(-63, 30), (-64, -46), (-40, -80), (-2, -88), (34, -80), (56, -56), (52, -50), (30, -66),
               (0, -72), (-32, -60), (-56, -30), (-58, 26)],
    "cropped": [(-60, 0), (-60, -46), (-38, -77), (0, -86), (34, -78), (54, -55), (40, -60), (0, -70),
                (-34, -60), (-55, -30)],
    "bald_beard": [], "cropped_beard": None,
}
HAIR["cropped_beard"] = HAIR["cropped"]
HAIR["balding"] = [(-60, 6), (-60, -36), (-48, -58), (-30, -62), (-40, -40), (-52, -10)]
HAIR["cap"] = [(-62, -30), (-60, -70), (-30, -98), (10, -104), (46, -92), (60, -70), (96, -60), (98, -50),
               (60, -46), (40, -50), (0, -56), (-40, -46)]
BEARD = {
    "bald_beard":    [(60, 34), (61, 50), (50, 74), (28, 86), (6, 78), (2, 60), (30, 60)],
    "cropped_beard": [(62, 30), (66, 52), (54, 86), (24, 100), (-4, 88), (-8, 62), (30, 60)],
}


def head_paths(hair: str, center, scale, tilt) -> list[str]:
    def tf(pts):
        return [rotate((center[0] + x * scale, center[1] + y * scale), (center[0] - 5 * scale,
                       center[1] + 55 * scale), tilt) for x, y in pts]
    out = [smooth(tf(HEAD))]
    if HAIR.get(hair):
        out.append(smooth(tf(HAIR[hair])))
    if hair in BEARD:
        out.append(smooth(tf(BEARD[hair])))
    if hair == "bun":
        bun = tf([(-66, 44)])[0]
        out.append(("E", bun[0], bun[1], 27 * scale, 23 * scale))
    if hair == "bald_beard":  # spectacles: a small lens edge in front of the brow
        out.append(poly(tf([(58, -10), (69, -10), (70, 4), (59, 5)])))
    return out


def torso_shape(top: str, build: float):
    """(front, back) offsets along the torso: t = 0 at neck base, 1 at hip joint."""
    b = build
    if top == "sari":   # blouse + draped sari body
        front = [(0, 28), (0.12, 50), (0.28, 62), (0.45, 50), (0.7, 44), (1.0, 52), (1.14, 56)]
        back = [(0, -30), (0.12, -50), (0.4, -44), (0.72, -40), (1.0, -60), (1.14, -64)]
    elif top == "panjabi":
        front = [(0, 34), (0.12, 64), (0.35, 76), (0.6, 86), (0.85, 84), (1.0, 80), (1.14, 78)]
        back = [(0, -36), (0.12, -66), (0.45, -62), (0.8, -60), (1.0, -66), (1.14, -68)]
        return front, back
    elif top == "vest":
        front = [(0, 30), (0.14, 58), (0.4, 58), (0.65, 50), (0.9, 50), (1.0, 54), (1.12, 52)]
        back = [(0, -30), (0.12, -58), (0.45, -52), (0.75, -44), (1.0, -56), (1.12, -60)]
    else:  # shirt / shawl body
        front = [(0, 34), (0.12, 62), (0.35, 66), (0.6, 58), (0.85, 56), (1.0, 58), (1.12, 54)]
        back = [(0, -34), (0.12, -64), (0.42, -58), (0.72, -50), (1.0, -62), (1.12, -64)]
    return [(t, x * b) for t, x in front], [(t, x * b) for t, x in back]


def build_profile(char: str, pose: str) -> str:
    c, p = CHARS[char], P(char, pose)
    s = c["h"] / 1000.0
    b = c["build"]
    L = dict(torso=290 * s, neck=36 * s, uarm=178 * s, farm=150 * s, hand=78 * s,
             thigh=252 * s, shin=242 * s, ankle=42 * s)
    hip_y = G - (L["thigh"] + L["shin"] + L["ankle"])
    if p["sit"]:
        hip_y = G - (L["shin"] + L["ankle"] + 22 * s)   # seat height ~ knee height
    hip = (W * 0.40, hip_y)
    lean = p["lean"] + c["stoop"]
    neck_base = rotate((hip[0], hip[1] - L["torso"]), hip, lean)
    shapes = []

    def tpt(t, x):  # torso-frame point
        q = (hip[0] + x, hip[1] - L["torso"] * (1 - t))
        return rotate(q, hip, lean)

    # legs and feet --------------------------------------------------------
    def leg(ang, knee_bend, near, draw=True):
        knee = limb(hip, L["thigh"], ang)
        ankle = limb(knee, L["shin"], ang - knee_bend)
        r = 1.0 if c["bottom"] in ("trousers", "pajama") else 0.86
        if draw:
            shapes.append(capsule(hip, 57 * s * b * r, knee, 42 * s * b ** 0.5 * r))
            shapes.append(capsule(knee, 41 * s * b ** 0.5 * r, ankle, 29 * s * r))
        fa = math.radians(ang - knee_bend)
        # foot: along the ground, pointing forward
        heel = (ankle[0] - 24 * s, ankle[1] + 10 * s)
        toe = (ankle[0] + 96 * s, ankle[1] + L["ankle"] - 2 * s)
        foot = [(ankle[0] - 18 * s, ankle[1] - 12 * s), (ankle[0] + 22 * s, ankle[1] - 4 * s),
                (toe[0] - 10 * s, toe[1] - 22 * s), (toe[0], toe[1] - 6 * s), (toe[0] - 4 * s, toe[1]),
                (heel[0], ankle[1] + L["ankle"]), (heel[0] - 6 * s, heel[1])]
        if abs(fa) < 1.2 or p["sit"]:
            shapes.append(smooth(foot))
        return knee, ankle

    for ang, kb, near in [(p["leg_f"][0], p["leg_f"][1], False), (p["leg_n"][0], p["leg_n"][1], True)]:
        # lungi / sari hide the legs (only the feet show below the hem), unless seated
        leg(ang, kb, near, draw=c["bottom"] in ("trousers", "pajama") or p["sit"])

    # lower garments -------------------------------------------------------
    if c["bottom"] == "sari" and not p["sit"]:
        fx = 1.0 if pose != "walk" else 1.16
        hem = G - 12 * s
        pts = [tpt(0.8, 40 * b), tpt(1.0, 50 * b), (hip[0] + 52 * b * fx, hip[1] + 160 * s),
               (hip[0] + 56 * b * fx, hip[1] + 330 * s), (hip[0] + 70 * b * fx, hem - 40 * s),
               (hip[0] + 64 * b * fx, hem - 22 * s), (hip[0] + 76 * b * fx, hem),
               (hip[0] - 66 * b, hem), (hip[0] - 60 * b, hem - 60 * s), (hip[0] - 62 * b, hip[1] + 200 * s),
               tpt(1.12, -60 * b), tpt(0.8, -40 * b)]
        shapes.append(smooth(pts, tension=0.35))
    elif c["bottom"] == "sari" and p["sit"]:
        knee = limb(hip, L["thigh"], p["leg_n"][0])
        ank = limb(knee, L["shin"], p["leg_n"][0] - p["leg_n"][1])
        shapes.append(smooth([tpt(0.85, 44 * b), (knee[0] + 30 * s, knee[1] - 40 * s), (knee[0] + 44 * s, knee[1] + 20 * s),
                              (ank[0] + 40 * s, G - 30 * s), (ank[0] + 50 * s, G - 6 * s), (ank[0] - 80 * s, G - 6 * s),
                              (knee[0] - 60 * s, knee[1] + 60 * s), (hip[0] - 60 * b, hip[1] + 40 * s), tpt(0.85, -44 * b)], tension=0.35))
    elif c["bottom"] == "lungi" and not p["sit"]:
        hem = G - 34 * s
        shapes.append(smooth([tpt(0.86, 50 * b), (hip[0] + 56 * b, hip[1] + 40 * s), (hip[0] + 58 * b, hip[1] + 300 * s),
                              (hip[0] + 54 * b, hem), (hip[0] - 54 * b, hem), (hip[0] - 58 * b, hip[1] + 280 * s),
                              (hip[0] - 62 * b, hip[1] + 30 * s), tpt(0.86, -50 * b)], tension=0.3))
    elif c["bottom"] == "lungi" and p["sit"]:
        knee = limb(hip, L["thigh"], p["leg_n"][0])
        shapes.append(capsule(hip, 64 * s * b, knee, 54 * s * b))
        ank = limb(knee, L["shin"], p["leg_n"][0] - p["leg_n"][1])
        shapes.append(smooth([(knee[0] + 50 * s, knee[1]), (ank[0] + 48 * s, ank[1] - 20 * s), (ank[0] - 40 * s, ank[1] - 10 * s),
                              (knee[0] - 48 * s, knee[1] + 20 * s)]))
    if c["top"] == "panjabi":   # knee-length tunic over the pajama
        knee_y = hip[1] + (230 * s if not p["sit"] else 40 * s)
        if not p["sit"]:
            shapes.append(smooth([tpt(0.7, 80 * b), (hip[0] + 82 * b, hip[1] + 40 * s), (hip[0] + 78 * b, knee_y),
                                  (hip[0] - 74 * b, knee_y + 6 * s), (hip[0] - 70 * b, hip[1] + 40 * s), tpt(0.7, -64 * b)], tension=0.3))
        else:
            knee = limb(hip, L["thigh"], p["leg_n"][0])
            shapes.append(smooth([tpt(0.7, 80 * b), (knee[0] - 10 * s, knee[1] - 50 * s), (knee[0] + 10 * s, knee[1] + 30 * s),
                                  (hip[0] - 40 * s, hip[1] + 70 * s), (hip[0] - 74 * b, hip[1] + 20 * s), tpt(0.7, -64 * b)], tension=0.3))

    # torso ----------------------------------------------------------------
    front, back = torso_shape(c["top"], b)
    pts = [tpt(t, x) for t, x in front] + [tpt(t, x) for t, x in reversed(back)]
    shapes.append(smooth(pts, tension=0.45))
    if c["top"] == "shirt":   # collar point
        shapes.append(poly([tpt(-0.02, 18 * b), tpt(0.0, 44 * b), tpt(0.09, 30 * b), tpt(0.06, 14 * b)]))
    if c["top"] == "panjabi":  # koti: band collar + waistcoat hem step
        shapes.append(poly([tpt(-0.05, -26 * b), tpt(-0.05, 30 * b), tpt(0.05, 40 * b), tpt(0.05, -34 * b)]))
        shapes.append(smooth([tpt(0.05, 74 * b), tpt(0.6, 94 * b), tpt(0.95, 92 * b), tpt(0.98, 70 * b), tpt(0.98, -72 * b),
                              tpt(0.6, -70 * b), tpt(0.05, -70 * b)], tension=0.3))

    # head -----------------------------------------------------------------
    nk_ang = lean * 0.8 + (12 if c["stoop"] else 0)
    neck_top = rotate((neck_base[0], neck_base[1] - L["neck"]), neck_base, nk_ang)
    shapes.append(capsule(neck_base, c["neck"] * s * 1.1, neck_top, c["neck"] * s))
    hs = s * (1.0 if char != "matin" else 1.06) * (0.96 if char == "raisa" else 1.0)
    head_c = (neck_top[0] + 6 * hs, neck_top[1] - 60 * hs)
    head_c = rotate(head_c, neck_top, nk_ang * 0.5)
    for h in head_paths(c["hair"], head_c, hs, p["head"] + (8 if c["stoop"] else 0)):
        shapes.append(h)

    # arms -----------------------------------------------------------------
    shoulder = tpt(0.09, -4 * b)

    def arm(sa, eb, near):
        sh_ang = sa + lean
        elbow = limb(shoulder, L["uarm"], sh_ang)
        wrist = limb(elbow, L["farm"], sh_ang + eb)
        hand = limb(wrist, L["hand"], sh_ang + eb + 6)
        if c["top"] == "vest":
            ru, rf = 26 * s, 20 * s
        elif c["top"] == "sari":
            ru, rf = 23 * s, 18 * s
        else:
            ru, rf = 35 * s * b ** 0.6, 27 * s * b ** 0.5
        shapes.append(capsule(shoulder, ru * 1.15, elbow, ru * 0.88))
        shapes.append(capsule(elbow, rf * 1.05, wrist, rf * 0.8))
        shapes.append(capsule(wrist, rf * 0.85, hand, rf * 0.62))
        if c["top"] == "shirt":   # rolled sleeve ends just below the elbow
            cuff = limb(elbow, L["farm"] * 0.22, sh_ang + eb)
            shapes.append(capsule(shoulder, ru * 1.22, elbow, ru * 1.02))
            shapes.append(capsule(elbow, ru * 1.02, cuff, ru * 1.0))
        if c["top"] == "panjabi":
            cuff = limb(elbow, L["farm"] * 0.8, sh_ang + eb)
            shapes.append(capsule(elbow, ru * 1.0, cuff, ru * 0.92))
        if c["top"] == "sari":    # short blouse sleeve
            sl = limb(shoulder, L["uarm"] * 0.45, sh_ang)
            shapes.append(capsule(shoulder, ru * 1.3, sl, ru * 1.18))
        return elbow, wrist, hand

    arm(*p["arm_f"], near=False)
    elbow, wrist, hand = arm(*p["arm_n"], near=True)

    # garments over the arms ---------------------------------------------------
    if c["top"] == "shawl":
        shapes.append(smooth([tpt(-0.04, 34 * b), tpt(0.2, 76 * b), tpt(0.55, 80 * b), tpt(1.05, 70 * b), tpt(1.25, 58 * b),
                              tpt(1.2, 30 * b), tpt(0.98, -66 * b), tpt(0.6, -74 * b), tpt(0.2, -70 * b), tpt(-0.04, -38 * b)],
                             tension=0.4))
    if c["top"] == "vest":    # gamchha (cotton towel) over the near shoulder: hangs off the chest and back
        shapes.append(smooth([tpt(-0.06, 6 * b), tpt(-0.02, 46 * b), tpt(0.2, 76 * b), tpt(0.46, 86 * b),
                              tpt(0.5, 70 * b), tpt(0.24, 56 * b), tpt(0.05, 30 * b)], tension=0.4))
        shapes.append(smooth([tpt(-0.06, 0), tpt(0.0, -50 * b), tpt(0.3, -74 * b), tpt(0.42, -80 * b),
                              tpt(0.44, -62 * b), tpt(0.2, -54 * b), tpt(0.02, -30 * b)], tension=0.4))
    if c["top"] == "sari":    # aanchal over the far shoulder, hanging down the back
        shapes.append(smooth([tpt(-0.02, 10 * b), tpt(0.04, -30 * b), tpt(0.3, -60 * b), tpt(0.75, -76 * b),
                              tpt(1.05, -86 * b), tpt(1.12, -74 * b), tpt(1.0, -60 * b), tpt(0.6, -50 * b),
                              tpt(0.2, -40 * b), tpt(0.05, 0)], tension=0.4))

    # props ------------------------------------------------------------------
    if p["prop"] == "ledger_chest":
        cx, cy = tpt(0.36, 80 * b)
        shapes.append(poly([rotate(q, (cx, cy), lean - 6) for q in
                            [(cx - 22 * s, cy - 100 * s), (cx + 22 * s, cy - 100 * s), (cx + 22 * s, cy + 100 * s), (cx - 22 * s, cy + 100 * s)]]))
    if p["prop"] == "ledger_hand":
        cx, cy = hand
        shapes.append(poly([(cx - 12 * s, cy - 100 * s), (cx + 26 * s, cy - 100 * s), (cx + 26 * s, cy + 100 * s), (cx - 12 * s, cy + 100 * s)]))
    if p["prop"] == "rod_down":
        tip = (hand[0] + 10 * s, G - 20 * s)
        shapes.append(capsule(hand, 7 * s, tip, 6 * s))
    if p["prop"] == "rod_up":
        a = math.atan2(hand[1] - wrist[1], hand[0] - wrist[0])
        tip = (hand[0] - 470 * s * math.cos(a + 2.6), hand[1] - 470 * s * math.sin(a + 2.6))
        shapes.append(capsule(hand, 7 * s, tip, 6 * s))
    if p["prop"] == "cup":
        shapes.append(poly([(hand[0] - 6 * s, hand[1] - 36 * s), (hand[0] + 40 * s, hand[1] - 36 * s),
                            (hand[0] + 34 * s, hand[1] + 6 * s), (hand[0], hand[1] + 6 * s)]))
    if p["prop"] == "glass":
        shapes.append(poly([(hand[0] - 10 * s, hand[1] - 70 * s), (hand[0] + 34 * s, hand[1] - 70 * s),
                            (hand[0] + 30 * s, hand[1] + 6 * s), (hand[0] - 6 * s, hand[1] + 6 * s)]))
    return render(shapes)


# ---------------------------------------------------------------- back view builder
def build_back(char: str, pose: str) -> str:
    """Seen from behind, symmetric about x = W/2. pose: stand | head_bowed | clutch"""
    c = CHARS[char]
    s, b = c["h"] / 1000.0, c["build"]
    cx = W / 2
    hip_y = G - 536 * s
    sh_y = hip_y - 268 * s + c["stoop"] * 2.2 * s
    shapes = []
    sw = {"tanvir": 112, "raisa": 92, "karim": 110, "matin": 158, "henchman": 106, "manager": 130,
          "police": 118, "shopkeeper": 108}[char] * s
    ww = {"tanvir": 78, "raisa": 62, "karim": 82, "matin": 128, "henchman": 72, "manager": 100,
          "police": 82, "shopkeeper": 78}[char] * s
    # legs / lower garment
    if c["bottom"] in ("trousers", "pajama"):
        for sg in (-1, 1):
            k = (cx + sg * 44 * s * b ** 0.5, hip_y + 252 * s)
            a = (cx + sg * 40 * s, G - 44 * s)
            shapes.append(capsule((cx + sg * 46 * s * b ** 0.5, hip_y), 52 * s * b ** 0.6, k, 38 * s * b ** 0.5))
            shapes.append(capsule(k, 37 * s * b ** 0.5, a, 27 * s))
            shapes.append(smooth([(a[0] - 26 * s, a[1]), (a[0] + 26 * s, a[1]), (a[0] + 24 * s, G), (a[0] - 24 * s, G)]))
    elif c["bottom"] == "sari":
        shapes.append(smooth([(cx - ww, hip_y - 60 * s), (cx + ww, hip_y - 60 * s), (cx + ww * 1.25, hip_y + 80 * s),
                              (cx + ww * 1.2, G - 140 * s), (cx + ww * 1.38, G - 6 * s), (cx - ww * 1.38, G - 6 * s),
                              (cx - ww * 1.2, G - 140 * s), (cx - ww * 1.25, hip_y + 80 * s)], tension=0.3))
    else:  # lungi
        shapes.append(smooth([(cx - ww * 1.12, hip_y - 50 * s), (cx + ww * 1.12, hip_y - 50 * s), (cx + ww * 1.18, hip_y + 120 * s),
                              (cx + ww * 1.08, G - 36 * s), (cx - ww * 1.08, G - 36 * s), (cx - ww * 1.18, hip_y + 120 * s)], tension=0.3))
        for sg in (-1, 1):
            a = (cx + sg * 36 * s, G - 36 * s)
            shapes.append(smooth([(a[0] - 22 * s, a[1] - 4 * s), (a[0] + 22 * s, a[1] - 4 * s), (a[0] + 22 * s, G), (a[0] - 22 * s, G)]))
    # torso
    hem = hip_y + (230 * s if c["top"] == "panjabi" else 40 * s)
    flare = 1.2 if c["top"] == "panjabi" else 1.08
    shapes.append(smooth([(cx - sw * 0.55, sh_y - 30 * s), (cx + sw * 0.55, sh_y - 30 * s), (cx + sw, sh_y + 4 * s),
                          (cx + sw * 0.98, sh_y + 60 * s), (cx + ww * 1.02, hip_y - 80 * s), (cx + ww * flare, hem),
                          (cx - ww * flare, hem), (cx - ww * 1.02, hip_y - 80 * s), (cx - sw * 0.98, sh_y + 60 * s),
                          (cx - sw, sh_y + 4 * s)], tension=0.4))
    # arms
    ru = (26 if c["top"] in ("vest", "sari") else 31) * s * b ** 0.6
    for sg in (-1, 1):
        shp = (cx + sg * (sw - ru * 0.7), sh_y + 26 * s)
        if pose == "clutch":
            el = (cx + sg * (sw + 4 * s), sh_y + 170 * s)
            wr = (cx + sg * 40 * s, sh_y + 120 * s)
        else:
            el = (cx + sg * (sw + 6 * s), sh_y + 178 * s)
            wr = (cx + sg * (sw - 2 * s), sh_y + 322 * s)
        hd = (wr[0] + (sg * -4 * s if pose != "clutch" else -sg * 30 * s), wr[1] + (70 * s if pose != "clutch" else 0))
        shapes.append(capsule(shp, ru * 1.15, el, ru * 0.9))
        shapes.append(capsule(el, ru * 0.82, wr, ru * 0.62))
        shapes.append(capsule(wr, ru * 0.6, hd, ru * 0.48))
        if c["top"] == "shirt":
            cuff = (el[0] + (wr[0] - el[0]) * 0.2, el[1] + (wr[1] - el[1]) * 0.2)
            shapes.append(capsule(shp, ru * 1.25, el, ru * 1.02))
            shapes.append(capsule(el, ru * 1.02, cuff, ru * 1.0))
    # neck + head
    bow = 30 * s if pose == "head_bowed" else 0
    stoop_drop = c["stoop"] * 3.0 * s
    neck_top = (cx, sh_y - 66 * s + stoop_drop + bow * 0.6)
    shapes.append(capsule((cx, sh_y - 10 * s), c["neck"] * s * 1.15, neck_top, c["neck"] * s))
    hc = (cx, neck_top[1] - 58 * s + bow * 0.5)
    hs = s * (1.06 if char == "matin" else 1.0) * (0.95 if char == "raisa" else 1.0)
    shapes.append(("E", hc[0], hc[1], 60 * hs, 76 * hs))
    for sg in (-1, 1):  # ears
        shapes.append(("E", hc[0] + sg * 58 * hs, hc[1] + 6 * hs, 12 * hs, 20 * hs))
    if c["hair"] == "bun":
        shapes.append(("E", hc[0], hc[1] + 50 * hs, 44 * hs, 34 * hs))
        shapes.append(("E", hc[0], hc[1] - 4 * hs, 64 * hs, 80 * hs))
    if c["hair"] == "short":
        shapes.append(("E", hc[0], hc[1] - 10 * hs, 63 * hs, 76 * hs))
    if c["hair"] == "cropped_beard":
        shapes.append(("E", hc[0], hc[1] + 40 * hs, 56 * hs, 46 * hs))   # beard shows past the jaw
    if c["hair"] == "cap":   # peaked police cap: crown wider than the head
        shapes.append(("E", hc[0], hc[1] - 46 * hs, 70 * hs, 34 * hs))
    # garments over everything
    if c["top"] == "shawl":
        shapes.append(smooth([(cx, sh_y - 54 * s + stoop_drop), (cx + sw * 0.8, sh_y - 20 * s), (cx + sw * 1.22, sh_y + 60 * s),
                              (cx + sw * 1.22, hip_y + 60 * s), (cx + sw * 0.4, hip_y + 110 * s), (cx - sw * 0.4, hip_y + 110 * s),
                              (cx - sw * 1.22, hip_y + 60 * s), (cx - sw * 1.22, sh_y + 60 * s), (cx - sw * 0.8, sh_y - 20 * s)],
                             tension=0.4))
    if c["top"] == "sari":   # aanchal: over the left shoulder (viewer's left), across the back
        shapes.append(smooth([(cx - sw * 0.95, sh_y - 24 * s), (cx - sw * 0.2, sh_y - 34 * s), (cx + ww * 1.3, hip_y - 30 * s),
                              (cx + ww * 1.28, hip_y + 50 * s), (cx - sw * 1.3, hip_y + 300 * s), (cx - sw * 1.5, hip_y + 262 * s),
                              (cx - sw * 1.32, sh_y + 40 * s)], tension=0.35))
    if c["top"] == "vest":   # gamchha over the right shoulder: a bump on the shoulder line + hanging end
        shapes.append(smooth([(cx + sw * 0.25, sh_y - 30 * s), (cx + sw * 0.95, sh_y - 22 * s), (cx + sw * 1.12, sh_y + 10 * s),
                              (cx + sw * 0.95, sh_y + 200 * s), (cx + sw * 0.62, sh_y + 210 * s), (cx + sw * 0.7, sh_y + 20 * s),
                              (cx + sw * 0.25, sh_y - 8 * s)], tension=0.35))
    if c["top"] == "panjabi":
        shapes.append(poly([(cx - 30 * s, sh_y - 44 * s), (cx + 30 * s, sh_y - 44 * s), (cx + 34 * s, sh_y - 20 * s), (cx - 34 * s, sh_y - 20 * s)]))
    return render(shapes)


def render(shapes) -> str:
    out = []
    for sh in shapes:
        if isinstance(sh, tuple) and sh[0] == "E":
            out.append(ellipse(sh[1], sh[2], sh[3], sh[4]))
        else:
            out.append(path_el(sh))
    return "".join(out)


POSES["torch"] = dict(arm_n=(66, 10), arm_f=(6, 20), lean=4, head=4)
POSES["laugh"] = dict(arm_n=(8, 20), arm_f=(-6, 16), lean=-6, head=-20)
POSES["stamp"] = dict(arm_n=(40, 70), arm_f=(30, 50), lean=16, head=18)

PROFILE_SET = {
    "tanvir": ["stand", "walk", "head_bowed", "sit", "clutch", "offer_ledger", "reach", "write"],
    "raisa": ["stand", "walk", "head_bowed", "sit", "glass_offer", "cup"],
    "karim": ["stand", "walk", "head_bowed", "sit", "write"],
    "matin": ["stand", "walk", "sofa_sprawl", "reach", "laugh", "rod_raised"],
    "henchman": ["stand", "rod", "rod_raised", "reach"],
    "manager": ["stand", "stamp"],
    "police": ["stand", "walk", "torch"],
    "shopkeeper": ["stand", "walk"],
}
BACK_SET = {"tanvir": ["stand", "clutch", "head_bowed"], "raisa": ["stand", "head_bowed"],
            "karim": ["stand"], "matin": ["stand"], "henchman": ["stand"], "police": ["stand"],
            "shopkeeper": ["stand"]}


def main() -> None:
    n = 0
    for ch, poses in PROFILE_SET.items():
        for po in poses:
            write_svg(OUT / f"{ch}_profile_{po}.svg", W, H, build_profile(ch, po))
            n += 1
    for ch, poses in BACK_SET.items():
        for po in poses:
            write_svg(OUT / f"{ch}_back_{po}.svg", W, H, build_back(ch, po))
            n += 1
    print(f"{n} character SVGs -> {OUT}")


if __name__ == "__main__":
    main()
