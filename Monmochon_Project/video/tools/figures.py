"""Parametric silhouette characters -> SVG.

Every character has ONE fixed outline (proportions, garment, hair, posture traits);
poses only move the skeleton. Coordinates are in head units, y up, origin at the
ground between the feet. Silhouettes are solid fills, so overlapping parts union.

    svg = figure_svg("shafiqul", "standing_profile")
"""
import math

INK = "#070A10"

# ---------------------------------------------------------------- characters
CHARS = {
    # height in head units; widths are half-widths in head units
    "shafiqul": dict(height=7.0, shoulder=0.98, hip=0.80, chest=0.38, belly=0.16, limb=1.0, head=1.0,
                     garment="panjabi", hem=0.30, hair="receding", hunch=0.10, neck_fwd=0.10, female=False),
    "jahangir": dict(height=7.8, shoulder=1.08, hip=0.74, chest=0.42, belly=0.02, limb=1.0, head=0.98,
                     garment="panjabi_sharp", hem=0.25, hair="swept", hunch=-0.04, neck_fwd=0.0, glasses=True,
                     female=False),
    "sajjad": dict(height=7.4, shoulder=0.96, hip=0.66, chest=0.36, belly=-0.02, limb=0.92, head=0.96,
                   garment="shirt", hair="neat", hunch=0.0, neck_fwd=0.02, bag=True, female=False),
    "nusrat": dict(height=6.8, shoulder=0.80, hip=0.80, chest=0.40, belly=0.0, limb=0.82, head=0.98,
                   garment="kameez", hair="braid", hunch=0.03, neck_fwd=0.02, female=True),
    "nusrat_bride": dict(height=6.8, shoulder=0.80, hip=0.84, chest=0.40, belly=0.0, limb=0.82, head=0.98,
                         garment="benarasi", hair="veil", hunch=0.06, neck_fwd=0.04, female=True),
    "habib": dict(height=6.4, shoulder=0.86, hip=0.66, chest=0.30, belly=-0.06, limb=0.72, head=1.0,
                  garment="lungi_vest", hair="bald", hunch=0.32, neck_fwd=0.26, ears=True, female=False),
    "mother": dict(height=6.5, shoulder=0.90, hip=1.00, chest=0.44, belly=0.22, limb=0.95, head=1.0,
                   garment="sari", hair="anchal", hunch=0.24, neck_fwd=0.16, female=True),
    "groom": dict(height=7.5, shoulder=0.98, hip=0.70, chest=0.38, belly=0.0, limb=0.95, head=0.98,
                  garment="sherwani", hair="pagri", hunch=0.0, neck_fwd=0.0, female=False),
    "man_a": dict(height=7.2, shoulder=0.96, hip=0.78, chest=0.38, belly=0.10, limb=1.0, head=1.0,
                  garment="panjabi", hem=0.45, hair="cap", hunch=0.05, neck_fwd=0.05, female=False),
    "man_b": dict(height=7.3, shoulder=1.00, hip=0.74, chest=0.38, belly=0.04, limb=0.98, head=1.0,
                  garment="shirt", hair="neat", hunch=0.02, neck_fwd=0.03, female=False),
    "woman_a": dict(height=6.7, shoulder=0.84, hip=0.90, chest=0.40, belly=0.06, limb=0.88, head=1.0,
                    garment="sari", hair="bun", hunch=0.04, neck_fwd=0.04, female=True),
}


# ---------------------------------------------------------------- geometry helpers
def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def norm(a):
    l = math.hypot(*a) or 1.0
    return (a[0] / l, a[1] / l)


def perp(a):
    return (-a[1], a[0])


def rot(p, ang, c=(0, 0)):
    s, co = math.sin(ang), math.cos(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * co - y * s, c[1] + x * s + y * co)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def fmt(p):
    return f"{p[0]:.4f},{p[1]:.4f}"


def poly(pts):
    return '<path d="M' + " L".join(fmt(p) for p in pts) + ' Z"/>'


def smooth(pts, closed=True, t=0.5):
    """Catmull-Rom spline through points -> cubic bezier path"""
    n = len(pts)
    if n < 3:
        return poly(pts)
    d = "M" + fmt(pts[0])
    rng = range(n) if closed else range(n - 1)
    for i in rng:
        p0 = pts[(i - 1) % n] if closed or i > 0 else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if closed or i + 2 < n else pts[(i + 1) % n]
        c1 = add(p1, mul(sub(p2, p0), t / 3))
        c2 = sub(p2, mul(sub(p3, p1), t / 3))
        d += f" C{fmt(c1)} {fmt(c2)} {fmt(p2)}"
    return f'<path d="{d}{" Z" if closed else ""}"/>'


def circle(c, r):
    return f'<circle cx="{c[0]:.4f}" cy="{c[1]:.4f}" r="{r:.4f}"/>'


def ellipse(c, rx, ry, ang=0.0):
    return (f'<ellipse cx="{c[0]:.4f}" cy="{c[1]:.4f}" rx="{rx:.4f}" ry="{ry:.4f}" '
            f'transform="rotate({math.degrees(ang):.3f} {c[0]:.4f} {c[1]:.4f})"/>')


def capsule(p, q, r1, r2):
    d = norm(sub(q, p))
    n = perp(d)
    pts = [add(p, mul(n, r1)), add(q, mul(n, r2)), sub(q, mul(n, r2)), sub(p, mul(n, r1))]
    return poly(pts) + circle(p, r1) + circle(q, r2)


# ---------------------------------------------------------------- heads
def head_profile(c, ch, tilt=0.0, facing=1):
    """profile head centred at c, 1 unit tall * head scale. tilt>0 bows forward."""
    s = ch["head"]
    P = [(0.02, 0.50), (0.22, 0.45), (0.34, 0.30), (0.38, 0.16), (0.41, 0.10),   # crown -> brow
         (0.40, 0.04), (0.50, -0.09), (0.48, -0.13), (0.41, -0.15),                 # nose
         (0.42, -0.21), (0.40, -0.25), (0.41, -0.29), (0.38, -0.33),                # lips
         (0.41, -0.40), (0.33, -0.48), (0.16, -0.50), (0.12, -0.62),                # chin, jaw, throat
         (-0.18, -0.58), (-0.26, -0.40), (-0.40, -0.22), (-0.46, 0.02),             # nape, occiput
         (-0.40, 0.28), (-0.22, 0.45)]
    hair = ch.get("hair")
    if hair == "swept":       # fuller back, swept-back volume
        P[-2] = (-0.47, 0.30)
        P[-1] = (-0.28, 0.49)
        P[0] = (0.04, 0.54)
    elif hair == "neat":
        P[0] = (0.08, 0.53)
        P[1] = (0.28, 0.48)
    elif hair == "receding":
        P[1] = (0.24, 0.44)
    elif hair == "bald":
        P[-1] = (-0.20, 0.44)
    out = []
    pts = [rot((x * s * facing, y * s), -tilt * facing) for x, y in P]
    pts = [add(c, p) for p in pts]
    out.append(smooth(pts, True, 0.45))
    if ch.get("glasses"):
        lens = [(0.33, 0.12), (0.47, 0.12), (0.47, 0.00), (0.33, 0.00)]
        lp = [add(c, rot((x * s * facing, y * s), -tilt * facing)) for x, y in lens]
        out.append(poly(lp))
        arm = [(0.34, 0.08), (-0.10, 0.10), (-0.10, 0.07), (0.34, 0.05)]
        out.append(poly([add(c, rot((x * s * facing, y * s), -tilt * facing)) for x, y in arm]))
    if hair == "braid":
        a0 = add(c, rot((-0.38 * facing * s, -0.20 * s), -tilt * facing))
        out.append(capsule(a0, add(a0, (-0.10 * facing * s, -1.0 * s)), 0.13 * s, 0.10 * s))
        out.append(capsule(add(a0, (-0.10 * facing * s, -1.0 * s)), add(a0, (-0.02 * facing * s, -1.95 * s)), 0.10 * s, 0.06 * s))
    if hair == "bun":
        out.append(circle(add(c, rot((-0.46 * facing * s, -0.05 * s), -tilt * facing)), 0.2 * s))
    if hair == "pagri":
        tp = [(-0.42, 0.30), (-0.30, 0.78), (0.0, 0.92), (0.32, 0.74), (0.40, 0.32), (0.10, 0.36)]
        out.append(smooth([add(c, rot((x * s * facing, y * s), -tilt * facing)) for x, y in tp], True, 0.5))
    if hair == "cap":
        tp = [(-0.40, 0.28), (-0.36, 0.52), (0.30, 0.52), (0.36, 0.28)]
        out.append(poly([add(c, rot((x * s * facing, y * s), -tilt * facing)) for x, y in tp]))
    if hair in ("anchal", "veil"):
        # cloth over the head, falling behind to the shoulder blades
        if hair == "anchal":     # mother: short cover, ends on the shoulders
            tp = [(0.30, 0.22), (0.24, 0.48), (0.0, 0.58), (-0.36, 0.48), (-0.52, 0.10), (-0.58, -0.45),
                  (-0.50, -0.80), (-0.20, -0.62), (0.10, 0.20)]
        else:                    # bride: long wide veil, a soft triangle down to the hips
            tp = [(0.34, 0.24), (0.30, 0.56), (0.0, 0.74), (-0.40, 0.62), (-0.75, 0.10), (-1.10, -1.4),
                  (-1.30, -3.0), (-0.20, -3.1), (0.55, -2.9), (0.62, -1.0), (0.42, -0.2)]
        out.append(smooth([add(c, rot((x * s * facing, y * s), -tilt * facing)) for x, y in tp], True, 0.5))
    return out


def head_back(c, ch, tilt=0.0):
    """head seen from behind (also front: no features)."""
    s = ch["head"]
    out = [ellipse(add(c, (0, -0.02 * s)), 0.40 * s, 0.52 * s)]
    ear = 0.42 if ch.get("ears") else 0.38
    er = 0.08 if ch.get("ears") else 0.06
    out.append(ellipse(add(c, (-ear * s, -0.04 * s)), er * s, 0.14 * s))
    out.append(ellipse(add(c, (ear * s, -0.04 * s)), er * s, 0.14 * s))
    hair = ch.get("hair")
    if hair == "swept":
        out.append(ellipse(add(c, (0, 0.06 * s)), 0.44 * s, 0.50 * s))
    if hair == "neat":
        out.append(ellipse(add(c, (0, 0.10 * s)), 0.42 * s, 0.46 * s))
    if hair == "receding":
        out.append(ellipse(add(c, (0, -0.06 * s)), 0.42 * s, 0.42 * s))
    if ch.get("glasses"):
        out.append(capsule(add(c, (-0.46 * s, 0.06 * s)), add(c, (-0.38 * s, 0.07 * s)), 0.025 * s, 0.025 * s))
        out.append(capsule(add(c, (0.46 * s, 0.06 * s)), add(c, (0.38 * s, 0.07 * s)), 0.025 * s, 0.025 * s))
    if hair == "braid":
        out.append(capsule(add(c, (0, -0.30 * s)), add(c, (0.02 * s, -2.2 * s)), 0.12 * s, 0.06 * s))
        out.append(circle(add(c, (0.02 * s, -2.25 * s)), 0.07 * s))
    if hair == "bun":
        out.append(ellipse(add(c, (0, -0.30 * s)), 0.22 * s, 0.18 * s))
    if hair == "pagri":
        tp = [(-0.44, 0.10), (-0.48, 0.55), (-0.30, 0.85), (0, 0.95), (0.30, 0.85), (0.48, 0.55), (0.44, 0.10)]
        out.append(smooth([add(c, (x * s, y * s)) for x, y in tp], True, 0.5))
    if hair == "cap":
        out.append(poly([add(c, (x * s, y * s)) for x, y in [(-0.42, 0.24), (-0.40, 0.50), (0.40, 0.50), (0.42, 0.24)]]))
    if hair in ("anchal", "veil"):
        if hair == "anchal":
            tp = [(-0.46, 0.10), (-0.40, 0.46), (0, 0.58), (0.40, 0.46), (0.46, 0.10), (0.56, -0.55), (0.45, -0.85),
                  (0.0, -0.70), (-0.45, -0.85), (-0.56, -0.55)]
        else:
            tp = [(-0.48, 0.12), (-0.44, 0.56), (0, 0.76), (0.44, 0.56), (0.48, 0.12), (1.05, -1.4), (1.35, -3.1),
                  (0.0, -2.9), (-1.35, -3.1), (-1.05, -1.4)]
        out.append(smooth([add(c, (x * s, y * s)) for x, y in tp], True, 0.45))
    return out


# ---------------------------------------------------------------- poses (profile, facing +x)
def profile_skeleton(ch, pose):
    H = ch["height"]
    u = H / 7.5                       # length unit relative to the 7.5-head canon
    k = {}
    hunch = ch.get("hunch", 0.0)
    if pose in ("standing", "head_bowed", "pointing", "walking", "walking_away", "standing_hands_folded"):
        k["pelvis"] = (0.0, 3.95 * u)
        top = (0.05 + hunch * 0.8 + ch["neck_fwd"] * 0.3, 6.30 * u - abs(hunch) * 0.25)
        k["neck"] = top
        k["spine_ctrl"] = (-0.10 - hunch * 0.3, 5.2 * u)
        k["head"] = add(top, (0.10 + ch["neck_fwd"], 0.62 * ch["head"] + 0.05))
        k["tilt"] = 0.10 * hunch + (0.42 if pose == "head_bowed" else 0.0)
        if pose == "head_bowed":
            k["head"] = add(top, (0.30 + ch["neck_fwd"], 0.48 * ch["head"]))
        sh = add(top, (-0.02, -0.22))
        k["shoulder"] = sh
        if pose == "walking":
            k["elbow"], k["wrist"] = add(sh, (0.30, -1.30 * u)), add(sh, (0.55, -2.25 * u))
            k["elbow2"], k["wrist2"] = add(sh, (-0.30, -1.28 * u)), add(sh, (-0.48, -2.22 * u))
            k["knee"], k["ankle"] = (0.55 * u, 2.05 * u), (0.75 * u, 0.12)
            k["knee2"], k["ankle2"] = (-0.25 * u, 2.0 * u), (-0.95 * u, 0.30)
        elif pose == "pointing":
            k["elbow"], k["wrist"] = add(sh, (0.85 * u, -0.55 * u)), add(sh, (1.75 * u, -0.40 * u))
            k["point"] = True
            k["elbow2"], k["wrist2"] = add(sh, (-0.05, -1.35 * u)), add(sh, (0.02, -2.35 * u))
            k["knee"], k["ankle"] = (0.10 * u, 2.05 * u), (0.12 * u, 0.12)
            k["knee2"], k["ankle2"] = (-0.10 * u, 2.05 * u), (-0.20 * u, 0.12)
        elif pose == "standing_hands_folded":
            k["elbow"], k["wrist"] = add(sh, (0.12, -1.15 * u)), add(sh, (0.55, -1.25 * u))
            k["elbow2"], k["wrist2"] = add(sh, (0.05, -1.12 * u)), add(sh, (0.50, -1.20 * u))
            k["knee"], k["ankle"] = (0.06 * u, 2.05 * u), (0.05 * u, 0.12)
            k["knee2"], k["ankle2"] = (-0.06 * u, 2.05 * u), (-0.12 * u, 0.12)
        else:
            k["elbow"], k["wrist"] = add(sh, (-0.06 + hunch * 0.3, -1.33 * u)), add(sh, (0.16 + hunch * 0.5, -2.28 * u))
            k["elbow2"], k["wrist2"] = add(sh, (-0.14, -1.31 * u)), add(sh, (-0.04, -2.27 * u))
            k["knee"], k["ankle"] = (0.06 * u, 2.05 * u), (0.05 * u, 0.12)
            k["knee2"], k["ankle2"] = (-0.10 * u, 2.05 * u), (-0.18 * u, 0.12)
    elif pose in ("sitting", "sitting_bowed", "sitting_forward"):
        seat = 1.95 * u
        k["pelvis"] = (0.0, seat + 0.15)
        lean = {"sitting": 0.10, "sitting_bowed": 0.55, "sitting_forward": 0.38}[pose] + hunch * 0.6
        top = (lean + ch["neck_fwd"] * 0.3, k["pelvis"][1] + 2.35 * u - lean * 0.25)
        k["neck"] = top
        k["spine_ctrl"] = (-0.18 - hunch * 0.2, k["pelvis"][1] + 1.2 * u)
        k["tilt"] = {"sitting": 0.05, "sitting_bowed": 0.55, "sitting_forward": 0.25}[pose] + 0.1 * hunch
        k["head"] = add(top, (0.12 + ch["neck_fwd"] + k["tilt"] * 0.35, 0.60 * ch["head"] - k["tilt"] * 0.12))
        sh = add(top, (-0.02, -0.22))
        k["shoulder"] = sh
        if pose == "sitting":
            k["elbow"], k["wrist"] = add(sh, (0.25, -1.30 * u)), add(sh, (1.05 * u, -1.55 * u))
        else:   # forearms resting on the thighs, hands near the knees
            k["elbow"], k["wrist"] = add(sh, (0.30, -1.20 * u)), add(sh, (1.15 * u, -1.80 * u))
        k["elbow2"], k["wrist2"] = add(k["elbow"], (-0.08, 0.02)), add(k["wrist"], (-0.10, 0.04))
        k["knee"] = (1.90 * u, seat + 0.18)
        k["ankle"] = (1.95 * u, 0.12)
        k["knee2"], k["ankle2"] = (1.80 * u, seat + 0.15), (1.75 * u, 0.12)
        k["sitting"] = True
    return k


def spine_pts(k, n=12):
    P, C, N = k["pelvis"], k["spine_ctrl"], k["neck"]
    out = []
    for i in range(n + 1):
        t = i / n
        a = lerp(P, C, t)
        b = lerp(C, N, t)
        out.append(lerp(a, b, t))
    return out


def torso_profile(ch, k):
    sp = spine_pts(k)
    n = len(sp) - 1
    fem = ch.get("female")
    front, back = [], []
    for i, p in enumerate(sp):
        t = i / n
        d = norm(sub(sp[min(i + 1, n)], sp[max(i - 1, 0)]))
        nrm = (d[1], -d[0])           # front direction (+x for an upright spine)
        f = 0.40 + 1.4 * ch["belly"] * math.exp(-((t - 0.30) / 0.17) ** 2) + \
            1.5 * (ch["chest"] - 0.30) * math.exp(-((t - 0.70) / 0.15) ** 2)
        f = f * (1 - 0.62 * max(0, t - 0.84) / 0.16)
        b = 0.50 + (0.10 if fem else 0.0) - 0.13 * math.exp(-((t - 0.40) / 0.14) ** 2) + \
            0.05 * math.exp(-((t - 0.76) / 0.14) ** 2)
        b = b * (1 - 0.66 * max(0, t - 0.84) / 0.16)
        front.append(add(p, mul(nrm, f)))
        back.append(sub(p, mul(nrm, b)))
    return front, back


def arm(ch, sh, el, wr, sleeve=0.0, point=False):
    L = ch["limb"]
    out = [circle(add(sh, (0.0, -0.08)), (0.23 + sleeve) * L),
           capsule(sh, el, (0.19 + sleeve) * L, (0.14 + sleeve) * L),
           capsule(el, wr, (0.13 + sleeve * 0.8) * L, (0.10 + sleeve * 0.5) * L)]
    d = norm(sub(wr, el))
    if point:
        fist = add(wr, mul(d, 0.16))
        out.append(ellipse(fist, 0.16 * L, 0.11 * L, math.atan2(d[1], d[0])))
        out.append(capsule(fist, add(fist, mul(d, 0.42)), 0.045, 0.035))
    else:
        out.append(ellipse(add(wr, mul(d, 0.20)), 0.095, 0.20, math.atan2(d[1], d[0]) - math.pi / 2))
    return out


def leg(ch, hip, kn, an, toe_dir=1, wide=0.0):
    L = ch["limb"]
    calf = lerp(kn, an, 0.30)
    out = [capsule(hip, kn, (0.30 + wide) * L, (0.20 + wide) * L),
           capsule(kn, calf, (0.20 + wide) * L, (0.22 + wide) * L),
           capsule(calf, an, (0.22 + wide) * L, (0.12 + wide * 0.6) * L)]
    out.append(smooth([add(an, (-0.14, 0.08)), add(an, (0.10 * toe_dir, 0.10)), add(an, (0.48 * toe_dir, 0.02)),
                       add(an, (0.50 * toe_dir, -0.12)), add(an, (-0.16, -0.12))], True, 0.4))
    return out


def figure_profile(ch, pose, facing=1):
    k = profile_skeleton(ch, pose)
    g = ch["garment"]
    shapes = []
    sitting = k.get("sitting", False)
    sleeve = {"panjabi": 0.06, "panjabi_sharp": 0.05, "kameez": 0.04, "sherwani": 0.04, "sari": 0.02,
              "benarasi": 0.03, "shirt": 0.02, "lungi_vest": -0.02}.get(g, 0.0)
    legwide = {"panjabi": 0.04, "panjabi_sharp": 0.03, "kameez": 0.10, "shirt": 0.02, "sherwani": 0.02}.get(g, 0.0)
    # far limbs first (all the same ink, order is irrelevant for the silhouette)
    shapes += leg(ch, k["pelvis"], k["knee2"], k["ankle2"], wide=legwide)
    shapes += leg(ch, k["pelvis"], k["knee"], k["ankle"], wide=legwide)
    front, back = torso_profile(ch, k)
    shapes.append(smooth(front + back[::-1], True, 0.4))
    # neck
    shapes.append(capsule(k["neck"], add(k["head"], (-0.06, -0.33)), 0.20, 0.17))
    shapes += head_profile(k["head"], ch, k["tilt"])
    # garments
    hip_y = k["pelvis"][1]
    if g in ("panjabi", "panjabi_sharp", "kameez", "sherwani"):
        hem_y = (k["knee"][1] - ch.get("hem", 0.30) if g != "kameez" else k["knee"][1] - 0.05)
        if sitting:
            # drapes over the thigh, hangs a little past the knee
            kn = k["knee"]
            pts = [back[int(len(back) * 0.80)], add(back[1], (-0.10, 0.0)), (k["pelvis"][0] - 0.40, hip_y - 0.32),
                   (kn[0] - 0.4, kn[1] - 0.30), (kn[0] + 0.30, kn[1] - 0.45 - 0.25 * (g == "sherwani")),
                   (kn[0] + 0.30, kn[1] + 0.10), (front[3][0] + 0.25, front[3][1] - 0.10),
                   front[int(len(front) * 0.80)]]
            shapes.append(smooth(pts, True, 0.35))
        else:
            xs_front = max(k["knee"][0], k["knee2"][0], k["ankle"][0] * 0.4) + 0.36
            xs_back = min(k["knee"][0], k["knee2"][0]) - 0.42
            flare = {"panjabi": 0.30, "panjabi_sharp": 0.16, "kameez": 0.30, "sherwani": 0.10}[g]
            pts = [front[int(len(front) * 0.82)], front[int(len(front) * 0.45)], front[2],
                   (xs_front + flare, hem_y), (xs_back - flare, hem_y),
                   back[1], back[int(len(back) * 0.45)], back[int(len(back) * 0.82)]]
            shapes.append(poly(pts))
    if g == "lungi_vest":
        top = hip_y + 0.55
        if sitting:
            kn = k["knee"]
            pts = [(back[3][0] - 0.05, top), (k["pelvis"][0] - 0.45, hip_y - 0.32), (kn[0] + 0.20, kn[1] - 0.25),
                   (kn[0] + 0.10, kn[1] - 1.2), (kn[0] + 0.40, kn[1] - 1.25), (kn[0] + 0.32, kn[1] + 0.15),
                   (front[3][0] + 0.1, top)]
        else:
            ank = min(k["ankle"][1], k["ankle2"][1]) + 0.55
            pts = [(back[3][0] - 0.02, top), (min(k["knee"][0], k["knee2"][0]) - 0.36, k["knee"][1]),
                   (min(k["ankle"][0], k["ankle2"][0]) - 0.42, ank), (max(k["ankle"][0], k["ankle2"][0]) + 0.40, ank),
                   (max(k["knee"][0], k["knee2"][0]) + 0.32, k["knee"][1]), (front[3][0] + 0.06, top)]
        shapes.append(smooth(pts, True, 0.3))
    if g in ("sari", "benarasi"):
        top = hip_y + 0.6
        if sitting:
            kn = k["knee"]
            pts = [(back[3][0] - 0.06, top), (k["pelvis"][0] - 0.5, hip_y - 0.3), (kn[0] - 0.2, kn[1] - 0.3),
                   (kn[0] + 0.25, kn[1] - 1.6), (kn[0] + 0.55, 0.02), (kn[0] + 0.45, kn[1] + 0.15),
                   (front[3][0] + 0.15, top)]
        else:
            pts = [(back[3][0] - 0.04, top), (back[0][0] - 0.12, hip_y - 0.6),
                   (min(k["ankle"][0], k["ankle2"][0]) - 0.55, 0.0), (max(k["ankle"][0], k["ankle2"][0]) + 0.70, 0.0),
                   (max(k["knee"][0], k["knee2"][0]) + 0.45, k["knee"][1] + 0.3), (front[3][0] + 0.12, top)]
        shapes.append(smooth(pts, True, 0.3))
        # pallu over the shoulder, trailing behind
        sh = k["shoulder"]
        shapes.append(smooth([add(sh, (0.25, 0.10)), add(sh, (-0.30, 0.12)), add(back[5], (-0.40, 0.0)),
                              add(back[2], (-0.55, -0.3)), add(back[2], (-0.25, -0.2)), add(front[6], (0.05, 0))],
                             True, 0.4))
    if g == "kameez":
        # orna: over the shoulders, both tails falling behind
        sh = k["shoulder"]
        shapes.append(smooth([add(sh, (0.30, 0.12)), add(sh, (-0.20, 0.18)), add(back[6], (-0.45, 0.0)),
                              add(back[2], (-0.62, -0.55)), add(back[2], (-0.40, -0.65)), add(back[5], (-0.18, 0)),
                              add(front[8], (0.12, 0.0))], True, 0.4))
    if ch.get("bag") and not sitting:
        hipb = add(back[2], (-0.10, 0.10))
        shapes.append(capsule(add(k["shoulder"], (0.15, 0.05)), add(hipb, (0.05, 0.25)), 0.035, 0.035))
        shapes.append(smooth([add(hipb, (-0.38, 0.40)), add(hipb, (0.18, 0.40)), add(hipb, (0.20, -0.45)),
                              add(hipb, (-0.40, -0.45))], True, 0.15))
    # arms last
    shapes += arm(ch, k["shoulder"], k["elbow2"], k["wrist2"], sleeve)
    shapes += arm(ch, k["shoulder"], k["elbow"], k["wrist"], sleeve, point=k.get("point", False))
    return shapes


# ---------------------------------------------------------------- back view
def figure_back(ch, pose="standing"):
    H = ch["height"]
    u = H / 7.5
    sw, hw = ch["shoulder"], ch["hip"]
    g = ch["garment"]
    s = []
    hunch = ch.get("hunch", 0.0)
    neck_y = 6.30 * u - hunch * 0.35
    sh_y = neck_y - 0.32 - hunch * 0.15
    hip_y = 3.95 * u
    seated = pose in ("seated", "seated_bowed")
    if seated:
        hip_y = 2.10 * u
        neck_y = hip_y + 2.35 * u - hunch * 0.35
        sh_y = neck_y - 0.32 - hunch * 0.15
    bow = pose in ("head_bowed", "seated_bowed")
    head_c = (0.0, neck_y + 0.55 * ch["head"] - (0.30 if bow else 0.0) - hunch * 0.15)
    L = ch["limb"]
    # legs
    if not seated:
        lw = {"panjabi": 0.04, "panjabi_sharp": 0.03, "kameez": 0.10, "shirt": 0.02}.get(g, 0.0)
        for sx in (-1, 1):
            hp = (sx * hw * 0.55, hip_y)
            kn = (sx * hw * 0.48, 2.05 * u)
            an = (sx * hw * 0.42, 0.14)
            calf = lerp(kn, an, 0.3)
            s += [capsule(hp, kn, (0.32 + lw) * L, (0.21 + lw) * L), capsule(kn, calf, (0.21 + lw) * L, (0.22 + lw) * L),
                  capsule(calf, an, (0.22 + lw) * L, (0.12 + lw) * L)]
            s.append(ellipse((an[0], 0.06), 0.16, 0.08))
    # torso
    waist = hw - 0.06 if not ch.get("female") else hw - 0.16
    t = [(-0.24, neck_y - 0.02), (-sw + 0.30, sh_y - 0.02), (-sw + 0.04, sh_y - 0.22), (-sw + 0.02, sh_y - 0.50),
         (-sw + 0.14, sh_y - 1.05 * u),
         (-waist, hip_y + 0.75 * u), (-hw, hip_y + 0.05), (-hw * 0.8, hip_y - 0.35 if not seated else hip_y - 0.1),
         (hw * 0.8, hip_y - 0.35 if not seated else hip_y - 0.1), (hw, hip_y + 0.05), (waist, hip_y + 0.75 * u),
         (sw - 0.14, sh_y - 1.05 * u), (sw - 0.02, sh_y - 0.50), (sw - 0.04, sh_y - 0.22), (sw - 0.30, sh_y - 0.02),
         (0.24, neck_y - 0.02)]
    s.append(smooth(t, True, 0.35))
    s.append(capsule((0, neck_y - 0.1), (0, head_c[1] - 0.3), 0.20, 0.18))
    s += head_back(head_c, ch)
    # arms
    sleeve = {"panjabi": 0.06, "panjabi_sharp": 0.05, "kameez": 0.04, "sherwani": 0.04, "shirt": 0.02,
              "lungi_vest": -0.03}.get(g, 0.02)
    for sx in (-1, 1):
        shp = (sx * (sw - 0.16), sh_y - 0.28)
        if pose in ("hands_folded",):
            el, wr = (sx * (sw + 0.02), sh_y - 1.2 * u), (sx * 0.25, sh_y - 1.35 * u)
        elif seated:
            el, wr = (sx * (sw + 0.05), sh_y - 1.15 * u), (sx * (sw * 0.55), sh_y - 1.45 * u)
        else:
            el, wr = (sx * (sw + 0.08 + hunch * 0.1), sh_y - 1.35 * u), (sx * (sw + 0.10), sh_y - 2.35 * u)
        s += [capsule(shp, el, (0.18 + sleeve) * L, (0.14 + sleeve) * L),
              capsule(el, wr, (0.14 + sleeve * 0.8) * L, (0.10 + sleeve * 0.5) * L)]
        if not seated and pose != "hands_folded":
            s.append(ellipse((wr[0], wr[1] - 0.20), 0.095, 0.20))
    # garments
    if g in ("panjabi", "panjabi_sharp", "kameez", "sherwani") and not seated:
        hem = 2.05 * u - ch.get("hem", 0.30) if g != "kameez" else 2.05 * u - 0.05
        fl = {"panjabi": 0.32, "panjabi_sharp": 0.22, "kameez": 0.34, "sherwani": 0.18}[g]
        pts = [(-sw + 0.15, sh_y - 0.1), (-waist - 0.06, hip_y + 0.8 * u), (-hw - fl, hem), (hw + fl, hem),
               (waist + 0.06, hip_y + 0.8 * u), (sw - 0.15, sh_y - 0.1)]
        s.append(poly(pts) if g == "panjabi_sharp" else smooth(pts, True, 0.25))
    if g == "lungi_vest" and not seated:
        s.append(smooth([(-hw - 0.02, hip_y + 0.5), (-hw - 0.12, 1.2), (-hw - 0.2, 0.42), (hw + 0.2, 0.42),
                         (hw + 0.12, 1.2), (hw + 0.02, hip_y + 0.5)], True, 0.25))
    if g in ("sari", "benarasi") and not seated:
        s.append(smooth([(-hw - 0.02, hip_y + 0.6), (-hw - 0.28, 1.4), (-hw - 0.5, 0.0), (hw + 0.5, 0.0),
                         (hw + 0.28, 1.4), (hw + 0.02, hip_y + 0.6)], True, 0.25))
    if g == "kameez":
        # orna: a U drape across the back with tails
        s.append(smooth([(-sw + 0.1, sh_y + 0.02), (-sw - 0.08, sh_y - 1.6 * u), (-sw - 0.02, sh_y - 2.6 * u),
                         (-sw + 0.25, sh_y - 2.55 * u), (-0.2, sh_y - 1.25 * u), (0.2, sh_y - 1.25 * u),
                         (sw - 0.25, sh_y - 1.0 * u), (sw - 0.1, sh_y + 0.02)], True, 0.35))
    if ch.get("bag") and not seated:
        s.append(capsule((-sw + 0.25, sh_y), (hw - 0.1, hip_y + 0.35), 0.035, 0.035))
        s.append(smooth([(hw - 0.45, hip_y + 0.55), (hw + 0.32, hip_y + 0.55), (hw + 0.34, hip_y - 0.35),
                         (hw - 0.47, hip_y - 0.35)], True, 0.15))
    return s


# ---------------------------------------------------------------- svg
POSES = {
    "standing_profile": ("profile", "standing"),
    "walking_profile": ("profile", "walking"),
    "head_bowed_profile": ("profile", "head_bowed"),
    "pointing_profile": ("profile", "pointing"),
    "hands_folded_profile": ("profile", "standing_hands_folded"),
    "sitting_profile": ("profile", "sitting"),
    "sitting_bowed_profile": ("profile", "sitting_bowed"),
    "sitting_forward_profile": ("profile", "sitting_forward"),
    "standing_back": ("back", "standing"),
    "head_bowed_back": ("back", "head_bowed"),
    "hands_folded_back": ("back", "hands_folded"),
    "seated_back": ("back", "seated"),
    "seated_bowed_back": ("back", "seated_bowed"),
}


def figure_shapes(name, pose):
    ch = CHARS[name]
    view, p = POSES[pose]
    return figure_profile(ch, p) if view == "profile" else figure_back(ch, p)


def bbox_of(shapes_svg, pad=0.3):
    import re
    nums = re.findall(r"(-?\d+\.\d+),(-?\d+\.\d+)", shapes_svg)
    xs = [float(a) for a, b in nums]
    ys = [float(b) for a, b in nums]
    for m in re.finditer(r'c[xy]="(-?\d+\.\d+)"', shapes_svg):
        pass
    return min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad


def figure_svg(name, pose, px_per_unit=100, fill=INK):
    body = "".join(figure_shapes(name, pose))
    x0, y0, x1, y1 = bbox_of(body)
    y0 = min(y0, -0.05)
    W, H = (x1 - x0) * px_per_unit, (y1 - y0) * px_per_unit
    # y-up -> svg y-down
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" '
            f'viewBox="{x0:.4f} {-y1:.4f} {x1 - x0:.4f} {y1 - y0:.4f}" data-ground="{0:.4f}" '
            f'data-origin-x="{-x0 / (x1 - x0):.5f}" data-origin-y="{y1 / (y1 - y0):.5f}" '
            f'data-units-tall="{y1 - y0:.4f}">'
            f'<g fill="{fill}" transform="scale(1,-1)">{body}</g></svg>')
