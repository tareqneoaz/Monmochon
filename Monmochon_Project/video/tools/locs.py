"""Location builders shared by the setups (each returns a scene via kits)."""
import kits as K
import objects as O
import props as P
from kits import fig, CW, CH

FL = 860          # standard floor line for wides (feet stay above the caption strip)


# ------------------------------------------------------------------ framing helpers
def medium(name, pose, x, h=1400, top=190, flip=False):
    """knees-up figure: head top near `top`"""
    return fig(name, pose, x, top + h, h, flip)


def closeup(name, pose, x, h=2900, top=210, flip=False):
    """head-and-shoulders: head top near `top`"""
    return fig(name, pose, x, top + h, h, flip)


# ------------------------------------------------------------------ Shafiqul's sitting room (window on the right side wall)
def living(L, subject=(), mid=(), near=(), clock=(4, 0), photo=(600, 300, 250, 160), fan=True, shadow=None,
           patch_quad=((540, 190), (1280, 140), (1170, 790), (450, 840)), floor_y=FL, extra_back=(), sofa=False, table=False, **kw):
    back = []
    if photo:
        back.append(O.framed_photo(*photo))
    if clock:
        back.append(O.wall_clock(1440, 300, 64, hour=clock[0], minute=clock[1]))
    back += list(extra_back)
    m = list(mid)
    if sofa:
        m.append(O.sofa(200, floor_y + 4, 520, 260))
    if table:
        m.append(O.glass_table(860, floor_y - 170, 420, leg_h=150))
    if fan:
        m.insert(0, O.ceiling_fan(1180, 150, 360))
    return K.side_window_room(L, floor_y=floor_y, back=back, mid=m, subject=subject, near=near, shadow=shadow,
                              patch_quad=patch_quad, **kw)


# ------------------------------------------------------------------ veranda: the grille opening in the back, mango tree beyond
def veranda(L, subject=(), mid=(), near=(), win=(240, 150, 1790, 640), floor_y=FL, branches=True, **kw):
    far = []
    if branches:
        far = [P.mango_branch(win[0] - 60, win[1] + 70, 0.5, 1), P.mango_branch(win[0] + win[2] * 0.62, win[1] + 40, 0.42, 2)]
    far = [f.replace(O.INK, "#6A7782") for f in far]
    lo = kw.pop("layer_opts", {})
    lo.setdefault("far", {"blur": 3.0, "light_gain": 0.0})
    return K.back_window_room(L, floor_y=floor_y, win=win, far=far, subject=subject, mid=mid, near=near, bars="panels",
                              sky=kw.pop("sky", ("#D5DCE0", "#A9B6BF")), layer_opts=lo, **kw)


# ------------------------------------------------------------------ bedroom: almirah, bed, cold side window
def bedroom(L, subject=(), mid=(), near=(), almirah_open=0.0, almirah_x=420, bed=True, floor_y=FL, **kw):
    back = [P.almirah(almirah_x, floor_y, 300, 560, open_=almirah_open)]
    m = list(mid)
    if bed:
        m.append(P.bed(980, floor_y + 4, 700, 130, 240))
    return K.side_window_room(L, floor_y=floor_y, back=back, mid=m, subject=subject, near=near,
                              patch_quad=kw.pop("patch_quad", ((900, 180), (1500, 140), (1480, 820), (820, 850))),
                              sky=kw.pop("sky", ("#AEB9C3", "#7D8C99")), **kw)


# ------------------------------------------------------------------ stairwell + collapsible gate (light beyond the lattice)
def gate(L, subject=(), behind=(), near=(), gate_rect=(520, 150, 1240, 730), floor_y=FL, sky=("#D6DCE0", "#9AA8B3"), **kw):
    x, y, w, h = gate_rect
    lattice = P.collapsible_gate(x, y, w, h)
    far = list(behind)
    return K.back_window_room(L, floor_y=floor_y, win=(x, y, w, h), bars="frame", back=[lattice], far=far, subject=subject,
                              near=near, sky=sky, wall=O.WALL_D, **kw)


# ------------------------------------------------------------------ bank cash section 2008 (flat tube light)
def bank(L, subject=(), mid=(), near=(), chair_empty=True, seal=True, tube_w=520, floor_y=FL, fade=1.0, **kw):
    fix, glow = P.tube_light(820, 120, tube_w)
    back = [P.shelves(1500, floor_y, 560, 600, seed=4), P.counter(100, floor_y, 640, 300)]
    m = [P.desk(800, floor_y + 4, 560, 300)] + list(mid)
    if chair_empty:
        m.append(P.chair(1240, floor_y + 6, 3.2, flip=True))
    if seal:
        m.append(O.rubber_seal(980, floor_y - 296, 70, fill="#5A4A2A") + O.rect(1060, floor_y - 300, 140, 6, "#2C3E70"))
    m.append(O.ceiling_fan(1100, 70, 300))
    return K.point_room(L, light_xy=(1080, 130), fixture=fix, glow=glow, floor_y=floor_y, back=back, mid=m, subject=subject,
                        near=near, radius=900, key_k=L["k"] * fade, emit_k=4.0 * fade, cone_down=(260, 640, floor_y), **kw)


# ------------------------------------------------------------------ Habib's room (one bare bulb)
def habib_room(L, subject=(), mid=(), near=(), bulb_xy=(1100, 300), floor_y=FL, cot=True, trunks=True, **kw):
    fix, glow = P.bulb(*bulb_xy, cord=280)
    back = [O.rect(-40, 520, CW + 80, 8, "#1D1A17")]       # damp line on the wall
    if trunks:
        back += [P.tin_trunk(1500, floor_y, 280, 140), P.tin_trunk(1540, floor_y - 140, 230, 110)]
    m = list(mid)
    if cot:
        m.insert(0, P.taktaposh(450, floor_y + 4, 700, 160))
    return K.point_room(L, light_xy=bulb_xy, fixture=fix, glow=glow, floor_y=floor_y, back=back, mid=m, subject=subject,
                        near=near, wall="#3A352E", radius=520, cone_down=(60, 700, floor_y), **kw)


# ------------------------------------------------------------------ dining table under the pendant lamp
def dining(L, subject=(), mid=(), near=(), lamp_xy=(1133, 260), floor_y=FL, table_x=640, chairs=True, window=True, k=1.0, **kw):
    fix, glow = P.pendant(lamp_xy[0], lamp_xy[1] - 60, cord=260, w=200)
    back = []
    if window:
        back.append(O.window_grille(1660, 220, 300, 420, bar=8, fill="#0E1115"))
    m = list(mid)
    m.insert(0, P.dining_table(table_x, floor_y + 4, 1000, 290))
    if chairs:
        m.insert(0, P.chair(table_x + 40, floor_y + 6, 3.4) + P.chair(table_x + 960, floor_y + 6, 3.4, flip=True))
    return K.point_room(L, light_xy=(lamp_xy[0], lamp_xy[1] + 10), fixture=fix, glow=glow, floor_y=floor_y, back=back, mid=m,
                        subject=subject, near=near, radius=560, key_k=L["k"] * k, emit_k=4.0 * k,
                        cone_down=(95, 520, floor_y - 290), **kw)


# ------------------------------------------------------------------ Saheb Bazar lane (exterior, perspective walls, wires)
def lane(L, subject=(), near=(), shop=True, sky=("#4A5664", "#7A8896"), ground_y=900, **kw):
    left = O.path(f"M-40,-40 L820,180 L820,{ground_y} L-40,{CH + 40} Z", "#24272B")
    right = O.path(f"M{CW + 40},-40 L1440,200 L1440,{ground_y} L{CW + 40},{CH + 40} Z", "#202326")
    roofs = P.tin_roof_edge(-40, 840, 190, 60) + P.tin_roof_edge(1420, CW + 40, 210, 60)
    wires = P.wires(-40, CW + 40, 120, n=7, sag=70, seed=3)
    drain = O.path(f"M1000,{ground_y} L1120,{ground_y} L760,{CH + 40} L380,{CH + 40} Z", "#101215")
    far = [P.skyline(820, 1440, 520, seed=8, hmin=80, hmax=260)]
    glows = []
    back = [left, right, drain, roofs]
    lights = [dict(kind="point", pos=(1133, -100), color=L["key"], intensity=L["k"], radius=900)]
    if shop:
        back.append(O.rect(1440, 560, 220, 240, "#0B0C0E") + "".join(O.rect(1440, 560 + i * 14, 220, 6, "#15171A") for i in range(8)))
        glows.append((O.rect(1452, 690, 196, 100, "#fff"), L.get("warm", "#B88A4A"), 1.3))
        lights.append(dict(kind="point", pos=(1520, 700), color=L.get("warm", "#B88A4A"), intensity=0.9, radius=380))
    return K.exterior(L, sky=sky, sky_rect=(780, 0, 1480, ground_y), far=far, back=back + [wires], subject=subject, near=near,
                      ground_y=ground_y, glows=glows, lights=lights, key_xy=(1133, 300), **kw)


# ------------------------------------------------------------------ community centre hall (string lights, pillars, stage)
def hall(L, subject=(), mid=(), near=(), stage=True, door=False, floor_y=FL, crowd=(), lights_on=True, **kw):
    back = [O.rect(-40, -40, CW + 80, floor_y + 40, "#2E2A27")]
    glows = []
    for i, (x0, x1, y) in enumerate([(-40, 1200, 110), (1000, CW + 40, 150), (-40, CW + 40, 60)]):
        wire, bulbs = P.string_lights(x0, x1, y, sag=70, n=34, seed=i)
        back.append(wire)
        if lights_on:
            for col, svg in bulbs.items():
                glows.append((svg, col, 3.0))
    if stage:
        back.append(O.rect(700, floor_y - 170, 860, 170, "#3A2F2A") + O.path("M760,690 Q1130,160 1500,690 Z", "#463631"))
    for x in (260, 1880):
        back.append(P.pillar(x, floor_y, 60, 110))
    if door:
        back.append(O.rect(1900, 220, 320, floor_y - 220, "#0C0D0F"))
    m = list(crowd) + list(mid)
    lights = [dict(kind="point", pos=(1133, 120), color="#C8A070", intensity=0.65, radius=1100)]
    return K.exterior(L, sky=("#1A1C1F", "#1A1C1F"), sky_rect=(0, 0, 1, 1), back=back, mid=m, subject=subject, near=near,
                      ground_y=floor_y, ground="#2A2725", glows=[(g, c, k) for g, c, k in glows], lights=lights,
                      key_xy=(1133, 120), back_gain=0.9, back_haze=0.08, mid_gain=0.15, **kw)


def crowd_row(xs, ground, h, poses=None, flip=None, names=("man_a", "man_b", "woman_a")):
    out = []
    for i, x in enumerate(xs):
        nm = names[i % len(names)]
        ps = poses[i % len(poses)] if poses else ("standing_back" if i % 3 else "standing_profile")
        fl = flip[i % len(flip)] if flip else (i % 2 == 0)
        out.append(fig(nm, ps, x, ground, h * (0.96 + 0.06 * ((i * 7) % 3)), fl))
    return out


# ------------------------------------------------------------------ community-centre gate (bright opening)
def hall_gate(L, subject=(), near=(), floor_y=FL, crowd=(), marigold=True, **kw):
    x, y, w, h = 760, 120, 760, floor_y - 120
    items = []
    if marigold:
        items.append(P.marigold_strings(x, x + w, y - 10, 260, n=16))
    return K.back_window_room(L, floor_y=floor_y, win=(x, y, w, h), bars="frame", back=items, mid=list(crowd), subject=subject,
                              near=near, sky=("#E3E6E8", "#C2C9CE"), wall="#2C2926", patch_k=1.2, **kw)


# ------------------------------------------------------------------ the street at dusk with sodium lamps
def street(L, subject=(), near=(), lamps_on=3, ground_y=880, crowd=(), **kw):
    road = O.path(f"M1000,{ground_y} L1260,{ground_y} L{CW + 200},{CH + 40} L-200,{CH + 40} Z", "#2A2824")
    verge = O.rect(-40, ground_y, CW + 80, CH - ground_y + 40, "#16171A")
    far = [P.skyline(-40, CW + 40, ground_y - 10, seed=12, hmin=60, hmax=240)]
    glows, lights, fixtures = [], [], []
    posts = [(560, ground_y + 120, 820, False), (1700, ground_y + 120, 820, True), (900, ground_y - 20, 420, False), (1380, ground_y - 20, 420, True)]
    for i, (x, gy, h, fl) in enumerate(posts):
        fix, glow, lp = P.lamp_post(x, gy, h, arm=150 * h / 820, flip=fl)
        fixtures.append(fix)
        if i < lamps_on:
            glows.append((glow, "#E2A24C", 5.0))
            lights.append(dict(kind="point", pos=lp, color=L["key"], intensity=0.9 * (h / 820), radius=420 * h / 820))
    if not lights:
        lights = [dict(kind="point", pos=(1133, -300), color="#5A6878", intensity=0.5, radius=1200)]
    return K.exterior(L, sky=("#2C3542", "#6C6A6A"), sky_rect=(0, 0, CW, ground_y), far=far, back=[verge, road] + fixtures,
                      subject=subject, mid=list(crowd), near=near, ground_y=ground_y, glows=glows, lights=lights,
                      key_xy=(1133, 300), back_gain=0.9, **kw)


# ------------------------------------------------------------------ rooftops / skyline
def rooftops(L, sky=("#3B4552", "#8A8F93"), subject=(), clouds=False, **kw):
    far = [P.skyline(-40, CW + 40, 980, seed=21, hmin=200, hmax=520, tanks=True)]
    back = [P.wires(-40, CW + 40, 520, n=4, sag=80, seed=7)]
    sc = K.exterior(L, sky=sky, sky_rect=(0, 0, CW, CH), far=[], back=far + back, subject=subject, ground_y=CH + 10,
                    lights=[dict(kind="point", pos=(1700, 200), color=L["key"], intensity=0.6, radius=1400)], back_haze=0.05,
                    back_gain=0.0, **kw)
    if clouds:
        sc["fog"].update(density=0.32, var=0.22, scale=520, scatter=0.12, low=0.0, v1=(-18, 0.0), v2=(-9, 0.5), parallax=0.3)
    return sc
