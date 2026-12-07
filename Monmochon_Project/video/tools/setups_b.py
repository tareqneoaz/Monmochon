"""Setup builders, second half of the story (S053 onward). Same contract as setups.py:
builder(s, L) -> scene dict, or {"states": [scene, ...], "schedule": [(t0, t1, i, j), ...]}.

Screen direction (kept from the first half): Shafiqul faces right (window/light on the right in his
close-ups); the person opposite him (Jahangir, Nusrat, Sajjad, Habib) faces left.
"""
import math
import kits as K
import objects as O
import props as P
from kits import fig, CW, CH
from locs import (living, veranda, bedroom, gate, bank, habib_room, dining, lane, hall, crowd_row, hall_gate, street,
                  rooftops, FL)

SETUPS = {}
SIT = 0.73        # a seated figure is ~0.73 of its standing height: keeps the head top at `top`


def _sitting(pose):
    return "sitting" in pose or "seated" in pose


def medium(name, pose, x, h=1400, top=190, flip=False):
    return fig(name, pose, x, top + h * (SIT if _sitting(pose) else 1.0), h, flip)


def closeup(name, pose, x, h=2900, top=210, flip=False):
    return fig(name, pose, x, top + h * (SIT if _sitting(pose) else 1.0), h, flip)


def S(*names):
    def deco(f):
        for n in names:
            SETUPS[n] = f
        return f
    return deco


def states(scenes, schedule):
    return {"states": scenes, "schedule": schedule}


# ================================================================== shared helpers
SKY = {"ver_am": ("#DCE2E5", "#B9C4CB"), "bed_day": ("#AEB9C3", "#7D8C99"), "bed_night": ("#3A4658", "#262E3A"),
       "liv_tue": ("#E2DDD0", "#C3B99F"), "ver_rain": ("#2E3846", "#1C232D"), "dawn": ("#6F86A8", "#3E5272"),
       "gate_tue": ("#E6E2D6", "#C8C2B0"), "ext08": ("#8B8F93", "#5E6368"), "mem_now": ("#3A4250", "#262C36"),
       "hall_gate": ("#EEEDE6", "#D6D2C4"), "storm": ("#3A4048", "#5A5E62")}
WINDOW_KEYS = {"ver_am", "bed_day", "bed_night", "liv_tue", "ver_rain", "dawn", "gate_tue", "ext08", "mem_now"}
DOOR_KEYS = {"hall_gate"}
PATCH_TD = {"ver_am", "bed_day", "liv_tue", "gate_tue", "hall_gate", "ext08"}


def sky_of(L, s):
    return SKY.get(s["location_key"], ("#C9D3DC", "#8FA0AE"))


def faces_left(name):
    return name not in ("shafiqul",)


def prof(s, L, name, pose="standing_profile", flip=None, h=2900, top=210, x=None, **kw):
    """head-and-shoulders profile; the light source sits in front of the face."""
    key = s["location_key"]
    flip = faces_left(name) if flip is None else flip
    if x is None:
        x = 1480 if flip else 780
    if key in WINDOW_KEYS or key in DOOR_KEYS:
        rect_ = (126, 120, 966, 1000) if flip else (1300, 120, 2140, 1000)
        kw.setdefault("bg", "door" if key in DOOR_KEYS else "window")
        kw.setdefault("bg_rect", rect_)
        kw.setdefault("sky", sky_of(L, s))
        kw.setdefault("light_xy", (500, 400) if flip else (1700, 400))
    else:
        kw.setdefault("bg", "dark")
        kw.setdefault("light_xy", (700, 120) if flip else (1560, 120))
        kw.setdefault("radius", 900)
    kw.setdefault("subject_xy", (x, 600))
    subj = [closeup(name, pose, x, h=h, top=top, flip=flip)] + list(kw.pop("extra_subject", []))
    return K.close_up(L, subject=subj, **kw)


def mid_shot(s, L, figs, bg_items=(), **kw):
    """knees-up framing against the location's light shape (window/door/dark)."""
    key = s["location_key"]
    if key in WINDOW_KEYS or key in DOOR_KEYS:
        kw.setdefault("bg", "door" if key in DOOR_KEYS else "window")
        kw.setdefault("bg_rect", (700, 110, 1560, 900))
        kw.setdefault("sky", sky_of(L, s))
        kw.setdefault("light_xy", (1133, 400))
    else:
        kw.setdefault("bg", "dark")
        kw.setdefault("light_xy", (1133, 60))
        kw.setdefault("radius", 1000)
    kw.setdefault("subject_xy", (1133, 600))
    return K.close_up(L, subject=list(figs), bg_items=list(bg_items), **kw)


def td(s, L, items, hands=(), surface="#1E1B18", light_xy=None, **kw):
    """top-down detail: window locations get the projected grille patch, others a pool from the practical."""
    if s["location_key"] in PATCH_TD and "light" not in kw:
        kw.setdefault("patch_quad", [(380, -80), (1400, -140), (1860, 1220), (600, 1300)])
        return K.top_down(L, surface=surface, items=list(items), hands=list(hands), **kw)
    kw.setdefault("light", "pool")
    kw.setdefault("radius", 900)
    return K.top_down(L, surface=surface, items=list(items), hands=list(hands), light_xy=light_xy or (1133, 140), **kw)


def dark_detail(L, items, light_xy=(1133, 100), radius=800, bg_items=(), **kw):
    return K.close_up(L, bg="dark", subject=list(items), bg_items=list(bg_items), light_xy=light_xy, radius=radius, **kw)


HS = 0.8          # hands a little smaller than the first-half shots
FRAME = (173, 97, 2093, 1177)


def _to_edge(x, y, dx, dy, margin=60):
    """distance from (x, y) along (dx, dy) until just past the frame edge."""
    ts = []
    for v, d, lo, hi in ((x, dx, FRAME[0], FRAME[2]), (y, dy, FRAME[1], FRAME[3])):
        if d > 1e-6:
            ts.append((hi - v) / d)
        elif d < -1e-6:
            ts.append((lo - v) / d)
    return max(80.0, min(ts) + margin) if ts else 400.0


def _sleeve(x, y, s, ang, sx=1.0):
    a = math.radians(ang)
    return _to_edge(x, y, sx * math.cos(a), math.sin(a)) / s


def _out_angle(x, y):
    """arm direction: toward the nearest frame edge, bent a little away from the frame centre."""
    d = {(-1, 0): x - FRAME[0], (1, 0): FRAME[2] - x, (0, -1): y - FRAME[1], (0, 1): FRAME[3] - y}
    nx, ny = min(d, key=d.get)
    rx, ry = x - 1133, y - 637
    n = math.hypot(rx, ry) or 1.0
    vx, vy = nx + 0.45 * rx / n, ny + 0.45 * ry / n
    return math.degrees(math.atan2(vy, vx))


def _hand(fn, x, y, s, ang, auto, taper):
    s = s * HS
    if auto:
        ang = _out_angle(x, y)
        if fn is not O.fist and 50 < ang < 130:      # never a lone finger pointing straight up: hold it as a fist
            fn, taper = O.fist, 1.5
    return fn(x, y, s=s, ang=ang, sleeve=_sleeve(x, y, s, ang), taper=taper)


def ht(x, y, s=1.0, ang=0.0, sleeve=None, auto=True):
    return _hand(O.hand_top, x, y, s, ang, auto, 1.35)


def hp(x, y, s=1.0, ang=0.0, sleeve=None, auto=True):
    return _hand(O.hand_point, x, y, s, ang, auto, 1.5)


def fi(x, y, s=1.0, ang=0.0, sleeve=None, auto=True):
    return _hand(O.fist, x, y, s, ang, auto, 1.5)


def hand_l(x, y, s=2.0, ang=0.0, sleeve=520):
    """a pointing hand reaching in from the right (fingers toward -x)."""
    return _hand_from_right(x, y, s, ang, sleeve)


def _hand_from_right(x, y, s, ang, sleeve=None):
    return hp(x, y, s)


def fist_from_right(x, y, s=2.0, ang=0.0, sleeve=None):
    return fi(x, y, s)


# ================================================================== 2008 MEMORY (ext08) — S053–S056, S088–S091
@S("rafiq_lane_2008")
def _(s, L):
    walkers = [fig("man_a", "walking_profile", 700, 900, 300), fig("man_b", "walking_profile", 560, 905, 310),
               fig("woman_a", "walking_profile", 430, 898, 290)]
    return _lane_house(L, walkers)


def _lane_house(L, walkers):
    sc = lane(L, subject=walkers, shop=False, sky=("#5E646B", "#9A9C9C"))
    for Ly in sc["layers"]:
        if Ly["name"] == "back":
            Ly["items"].append(O.rect(900, 700, 460, 200, "#191B1E") + O.rect(1080, 760, 100, 140, "#0B0C0D"))
    return sc


@S("shafiqul_alone_2008")
def _(s, L):
    subj = [medium("shafiqul", "head_bowed_profile", 1000, h=1450, top=240)]
    wall = [O.rect(-40, 760, CW + 80, 30, "#2A2C2F")]
    return K.exterior(L, sky=("#7E8489", "#A9ABAA"), sky_rect=(0, 0, CW, 900), far=[P.skyline(-40, CW + 40, 780, seed=31, hmin=80, hmax=260)],
                      back=wall, subject=subj, ground_y=900, key_xy=(1700, 100), back_gain=0.4)


@S("money_into_hand")
def _(s, L):
    notes = P.money_top(1133, 560, 320, 140, ang=-12, n=1)
    his = ht(1560, 520, s=2.0, ang=-170, sleeve=520)
    hers = f'<g transform="translate(760,640) scale(1,-1)">{O.hand_top(0, 0, s=1.44, ang=-160, sleeve=_to_edge(760, 640, -0.94, 0.34) / 1.44, taper=1.35)}</g>'
    sari = O.path("M-40,820 C400,760 700,900 900,1300 L-40,1300 Z", "#4A3A36")
    return K.top_down(L, surface="#2A2622", items=[sari, notes], hands=[hers, his], light="pool", light_xy=(1133, 300), radius=900)


@S("half_lit_profile")
def _(s, L): return prof(s, L, "shafiqul", "standing_profile", bg="dark", light_xy=(1900, 500), radius=1200, rim_k=3.0)


@S("auditors_miss")
def _(s, L):
    seated = [fig("man_b", "sitting_forward_profile", 700, FL + 6, 560), fig("man_a", "sitting_forward_profile", 980, FL + 6, 560)]
    stand = [fig("shafiqul", "hands_folded_profile", 1640, FL, 700, flip=True)]
    files = [O.rect(640, FL - 330, 480, 30, "#7E7462")]
    return bank(L, subject=stand, mid=seated + files, chair_empty=False, seal=False)


@S("dead_account")
def _(s, L):
    ledger = P.ledger_top(1133, 560, 1500, 900, ang=-3, ticks=0)
    hand = [ht(1500, 700, s=1.6, ang=55, auto=False)]
    return K.top_down(L, surface="#16181B", items=[ledger], hands=hand, light="pool", light_xy=(1000, -100), radius=1200)


@S("creditors_gate")
def _(s, L):
    men = [fig("man_a", "pointing_profile", 900, FL + 10, 560), fig("man_b", "standing_profile", 1150, FL + 12, 580),
           fig("man_a", "pointing_profile", 1400, FL + 8, 550, flip=True), fig("man_b", "standing_back", 650, FL + 14, 570)]
    gate_ = P.collapsible_gate(1600, 300, 420, FL - 300)
    wall = O.rect(-40, 80, CW + 80, FL - 80, "#2A2826")
    lights = [dict(kind="point", pos=(1133, 1100), color="#D0B080", intensity=1.4, radius=900)]
    sc = K.exterior(L, sky=("#15181C", "#1C2026"), sky_rect=(0, 0, CW, 90), back=[wall, gate_], subject=men, ground_y=FL,
                    lights=lights, key_xy=(1133, 1100), back_gain=1.0, back_haze=0.05)
    return _wall_shadows(sc, men, dx=0, dy=-60, scale=2.2)


def _wall_shadows(sc, figs, dx, dy, scale):
    """huge soft shadows of the figures on the back wall (light low in front): a dark, blurred, enlarged copy."""
    sh = f'<g transform="translate({1133 + dx},{FL + dy}) scale({scale}) translate({-1133},{-FL})">{"".join(figs)}</g>'
    sc["layers"].insert(2, dict(name="wallshadow", parallax=0.5, items=[sh], light_gain=0.0, blur=6.0, opacity=0.85))
    return sc


# ================================================================== VERANDA, the card (ver_am) — S057–S078
@S("tray_untouched")
def _(s, L):
    tray = P.tray_glass_biscuits(950, 820)
    return K.close_up(L, bg="window", bg_rect=(160, 60, 2100, 640), sky=sky_of(L, s), subject=[f'<g transform="translate(1133,780) scale(3) translate(-1130,-820)">{tray}</g>'],
                      mid=[O.rect(-40, 780, CW + 80, 600, "#24211D")], light_xy=(1133, 300))


@S("card_open")
def _(s, L):
    card = P.card_top(1133, 560, 1100, 700, ang=-2)
    hands = [ht(520, 900, s=2.0, ang=-30, sleeve=500), ht(1750, 900, s=2.0, ang=-150, sleeve=500)]
    return td(s, L, [card], hands, surface="#2A2622")


@S("ver_father_speaking")
def _(s, L):
    card = O.rect(1150, 800, 120, 80, O.SINDOOR)
    return mid_shot(s, L, [medium("shafiqul", "sitting_forward_profile", 900, h=1500, top=250)], props=[card], bg_rect=(1250, 100, 2150, 900))


@S("nusrat_down")
def _(s, L): return prof(s, L, "nusrat", "head_bowed_profile", h=3000)


@S("ver_three")
def _(s, L):
    subj = [fig("shafiqul", "sitting_profile", 640, FL + 4, 600), P.cane_chair(600, FL + 4, 300),
            fig("nusrat", "sitting_bowed_profile", 1350, FL + 4, 560, flip=True), P.chair(1390, FL + 6, 3.1, flip=True),
            fig("sajjad", "standing_profile", 1820, FL + 4, 660, flip=True)]
    return veranda(L, subject=subj, key_k=L["k"] * 0.8)


@S("shafiqul_startle")
def _(s, L): return prof(s, L, "shafiqul", "standing_profile", top=170)


@S("orna_fingers")
def _(s, L):
    orna = O.path("M300,1300 C500,820 900,700 1300,760 C1600,800 1900,700 2300,620 L2300,1300 Z", "#3E4652")
    corner = O.path("M1080,700 C1160,640 1260,660 1300,720 C1260,780 1150,790 1080,700 Z", "#56606C")
    hands = [fi(1000, 720, s=1.9, ang=-10, sleeve=380), fist_from_right(1360, 740, s=1.8, ang=-8, sleeve=380)]
    return K.close_up(L, bg="window", bg_rect=(160, 40, 2100, 560), sky=sky_of(L, s), mid=[orna, corner], subject=hands,
                      light_xy=(1133, 200))


@S("jahangir_doorway")
def _(s, L):
    subj = [fig("jahangir", "hands_folded_back", 1133, FL + 40, 760)]
    return K.back_window_room(L, win=(900, 120, 470, 800), back=[O.door_frame(900, 120, 470, 800, open_frac=1.0)], subject=subj,
                              sky=("#ECEEEE", "#C7CED2"), floor_y=FL + 40, key_k=L["k"] * 1.2)


@S("nusrat_profile2")
def _(s, L): return prof(s, L, "nusrat", "standing_profile", h=3000, top=180)


@S("chest_pocket")
def _(s, L):
    return mid_shot(s, L, [medium("shafiqul", "hands_folded_profile", 1000, h=1700, top=150)], bg_rect=(1150, 60, 2160, 1000),
                    light_xy=(1700, 400))


@S("ver_sajjad_lean")
def _(s, L):
    return mid_shot(s, L, [medium("sajjad", "sitting_forward_profile", 1300, h=1500, top=260, flip=True)], bg_rect=(120, 100, 1000, 900),
                    light_xy=(500, 400))


@S("sajjad_question")
def _(s, L): return prof(s, L, "sajjad", "standing_profile")


@S("ots_nusrat_eyes")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 620, h=2800, top=330)]
    subj = [medium("nusrat", "standing_profile", 1500, h=1250, top=300, flip=True)]
    return K.close_up(L, bg="window", bg_rect=(1000, 80, 2150, 900), sky=sky_of(L, s), subject=subj, near=near, light_xy=(1600, 400))


@S("dismissal_letter")
def _(s, L):
    lid = O.rect(240, 160, 1800, 1000, "#3D4248", rx=10) + O.rect(270, 190, 1740, 940, "#454A50", rx=6)
    letter = P.paper_top(1133, 600, 820, 560, ang=-6, lines=5, seal=True, header=True, seed=8)
    return td(s, L, [lid, letter], surface="#1A1C1F")


@S("nusrat_question")
def _(s, L): return prof(s, L, "nusrat", "standing_profile", h=3000, top=200)


@S("ver_air_heavy")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 760, FL + 4, 600), P.cane_chair(720, FL + 4, 300),
            fig("nusrat", "standing_profile", 1450, FL + 4, 600, flip=True)]
    a = veranda(L, subject=subj)
    b = veranda(L, subject=subj, key_k=L["k"] * 0.55, patch_k=0.7, sky_k=0.7)
    d = s["duration"]
    return states([a, b], [(d * 0.25, d * 0.85, 0, 1)])


@S("blessing_hand")
def _(s, L):
    subj = [medium("nusrat", "head_bowed_profile", 1350, h=1300, top=330, flip=True),
            medium("shafiqul", "pointing_profile", 700, h=1500, top=190)]
    return mid_shot(s, L, subj, bg_rect=(500, 90, 1800, 900))


@S("ver_lie_wide")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 860, FL + 4, 640), fig("nusrat", "head_bowed_profile", 1400, FL + 4, 590, flip=True),
            P.cane_chair(400, FL + 4, 300)]
    return veranda(L, subject=subj, key_k=L["k"] * 0.6, patch_k=0.6, sky=("#C3C8CB", "#A3ABB0"))


@S("gate_nusrat_leaving")
def _(s, L):
    walker = [fig("nusrat", "walking_profile", 1180, 980, 300, flip=True)]
    g_ = P.collapsible_gate(900, 640, 600, 340)
    wall = O.rect(-40, 560, CW + 80, 80, "#2A2C2F") + O.rect(-40, 900, CW + 80, 380, "#23211F")
    rail = O.rect(-40, 1080, CW + 80, 26, O.INK) + "".join(O.rect(x, 900, 18, 190, O.INK) for x in range(0, CW, 160))
    return K.exterior(L, sky=("#CFD5D8", "#E0E2E0"), sky_rect=(0, 0, CW, 560), far=[P.skyline(-40, CW + 40, 560, seed=17, hmin=60, hmax=240)],
                      back=[wall, g_], subject=walker, near=[rail], ground_y=980, key_xy=(1600, 100))


# ================================================================== the memory of the mother's house (mem_now) — S067–S069
@S("mother_house_night")
def _(s, L):
    fix, glow = P.bulb(700, 360, cord=200, r=12)
    seated = [fig("mother", "sitting_bowed_profile", 760, FL - 80, 420), P.bed(480, FL - 76, 560, 90, 160)]
    door = [O.door_frame(1500, 120, 420, FL - 120, open_frac=1.0)]
    tall = [fig("jahangir", "standing_back", 1710, FL + 6, 760)]
    return _mother_room(L, fix, glow, seated, door, tall)


def _mother_room(L, fix, glow, seated, door, tall):
    import numpy as np
    wa = np.ones((CH, CW), np.float32)
    wa[120:FL, 1500:1920] = 0
    layers = [dict(name="sky", kind="sky", parallax=0.3, rect=(1500, 120, 1920, FL), top="#BFB8A6", bottom="#8E8674", k_top=1.3, k_bottom=1.1),
              K.raster_layer("wall", 0.5, O.WALL_D, wa, light_gain=0.9, haze=0.1),
              dict(name="back", parallax=0.5, items=door + [O.rect(-40, FL, CW + 80, CH, O.FLOOR)], light_gain=0.8),
              dict(name="fixture", parallax=0.6, items=[fix], light_gain=0.0),
              dict(name="glow", parallax=0.6, items=[glow], emit=L["key"], emit_k=3.0),
              dict(name="mid", parallax=0.8, items=seated, light_gain=0.3, rim=dict(dir=(-0.3, -1), strength=1.2, color=L["key"])),
              dict(name="subject", parallax=1.0, items=tall, light_gain=0.0, rim=dict(dir=(0, -1), strength=1.4, color="#BFB8A6", use_field=True))]
    return K.finish_scene(L, layers, [dict(kind="point", pos=(700, 380), color=L["key"], intensity=L["k"] * 0.8, radius=420),
                                      dict(kind="window", rect=(1500, 120, 1920, FL), color="#BFB8A6", intensity=0.9, radius=500,
                                           toward=(1700, FL + 300))])


@S("mother_bowed")
def _(s, L):
    fix, glow = P.bulb(1500, 120, cord=120, r=12)
    subj = [medium("mother", "sitting_bowed_profile", 1000, h=1300, top=300), P.bed(500, FL + 300, 1200, 140, 0)]
    return K.point_room(L, light_xy=(1500, 140), fixture=fix, glow=glow, subject=subj, radius=700)


@S("jahangir_finger")
def _(s, L):
    hand = hp(1180, 420, s=3.2, ang=80, sleeve=900, auto=False)
    head = closeup("jahangir", "standing_profile", 1700, h=3000, top=300, flip=True)
    return K.close_up(L, bg="dark", subject=[hand], near=[head], light_xy=(600, 300), radius=900, rim_k=3.0, subject_xy=(1180, 500))


# ================================================================== THE BEDROOM, the file (bed_day) — S079–S108
@S("door_bolt")
def _(s, L):
    door = O.rect(-40, -40, 1500, CH + 80, O.WOOD) + O.rect(1460, -40, 30, CH + 80, "#1A140F")
    plate = O.rect(900, 520, 520, 90, "#4E545B", rx=8) + O.rect(1000, 545, 520, 40, "#6E757C", rx=6) + O.rect(1300, 500, 50, 130, "#5A6067")
    hand = fi(820, 600, s=2.0, ang=0, sleeve=600)
    return K.close_up(L, bg="patch", bg_items=[door, plate], subject=[hand], light_xy=(1900, 300),
                      patch_quad=[(600, 120), (1700, 60), (1650, 1100), (550, 1160)])


@S("almirah_open")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 1150, FL + 6, 700, flip=True)]
    return bedroom(L, subject=subj, bed=False, almirah_x=560, almirah_open=0.9,
                   patch_quad=((420, 200), (1000, 160), (980, 820), (400, 850)))


@S("locker_key")
def _(s, L):
    face = O.rect(300, 100, 1700, 1100, P.STEEL, rx=10) + O.rect(700, 300, 900, 700, "#5E666E", rx=6)
    hole = O.rect(1240, 600, 40, 70, "#0A0B0D", rx=8)
    key = O.rect(1250, 560, 22, 150, "#8E969E", rx=6) + O.rect(1222, 520, 78, 60, "#8E969E", rx=20)
    fingers = fi(1340, 560, s=1.8, ang=200, sleeve=500)
    return K.close_up(L, bg="dark", bg_items=[face, hole], mid=[key], subject=[fingers], light_xy=(1900, 200), radius=1300)


@S("file_reveal")
def _(s, L):
    dark = O.rect(-40, -40, CW + 80, CH + 80, "#0E1013")
    deeds = P.deeds_top(1180, 360, 1200, 520, ang=3, n=3)
    f = O.khaki_file(1100, 760, 1100, 640, ang=-2)
    return K.top_down(L, surface="#0B0C0E", items=[dark, f, deeds], patch_quad=[(600, 500), (1700, 470), (1720, 900), (580, 940)],
                      patch_k=1.0, key_k=0.25, items_patch_gain=1.0)


@S("bed_sit_untie")
def _(s, L):
    subj = [fig("shafiqul", "sitting_forward_profile", 1000, FL - 100, 600), O.khaki_file(1120, FL - 290, 160, 60)]
    return bedroom(L, subject=subj, almirah_x=300)


@S("voucher_top")
def _(s, L):
    v = P.paper_top(1133, 600, 1100, 700, ang=-4, lines=7, seal=True, tick=True, header=True, fill="#B8B4C2", line="#7D7896", seed=5)
    return td(s, L, [v], surface="#2A241F")


@S("bed_profile")
def _(s, L): return prof(s, L, "shafiqul", "head_bowed_profile")


@S("match_flame")
def _(s, L):
    paper = P.paper_top(900, 900, 1200, 700, ang=-8, lines=6, fill="#9C98A4", line="#6B6880", seed=5)
    hand = ht(1700, 520, s=1.8, ang=-160, sleeve=500)
    stick = O.rect(1280, 470, 220, 9, "#6B5A40", extra='transform="rotate(-20 1390 474)"')
    flame = O.path("M1270,520 C1250,480 1262,430 1282,400 C1300,440 1310,480 1290,520 Z", "#fff")
    lit = K.top_down(L, surface="#050608", items=[paper, stick], hands=[hand], light="pool", light_xy=(1275, 470), radius=520,
                     glow=flame, glow_col="#F2B060", emit_k=6.0, key_k=1.4, surface_gain=0.4)
    dark = K.top_down(L, surface="#050608", items=[paper, stick], hands=[hand], light="pool", light_xy=(1275, 470), radius=520,
                      key_k=0.03, surface_gain=0.4)
    d = s["duration"]
    lit["flicker"] = dict(amp=0.12, hz=2.3)
    return states([dark, lit, dark], [(0.2, 0.35, 0, 1), (d * 0.72, d * 0.82, 1, 2)])


@S("khalil_note")
def _(s, L):
    slip = P.paper_top(1133, 600, 560, 300, ang=8, lines=2, header=False, sign=True, seed=11)
    return td(s, L, [slip], surface="#24201C", light="pool", light_xy=(1400, 200), radius=700)


@S("voucher_tick_shadow")
def _(s, L):
    v = P.paper_top(1500, 200, 2400, 1500, ang=-4, lines=4, tick=True, header=False, fill="#B8B4C2", line="#7D7896", seed=5)
    return td(s, L, [v], patch_quad=[(-200, -200), (1100, -300), (1500, 1400), (-100, 1500)])


@S("audit_arrive")
def _(s, L):
    men = [fig("man_b", "walking_profile", 900 + i * 230, FL + 10, 640 - i * 10) for i in range(3)]
    bags = [O.rect(980 + i * 230, FL - 230, 90, 70, O.INK) for i in range(3)]
    return K.back_window_room(L, win=(820, 140, 900, FL - 140), bars="frame", subject=men + bags, sky=("#E4E6E6", "#C8CCCD"),
                              key_k=L["k"] * 1.1)


@S("bank_empty_zuhr")
def _(s, L): return bank(L)


@S("seal_stamp")
def _(s, L):
    v = P.paper_top(1000, 700, 1100, 700, ang=-4, lines=6, header=True, fill="#B8B4C2", line="#7D7896", seed=5)
    seal = O.rubber_seal(1300, 620, 360)
    hand = fi(1300, 300, s=2.0, ang=-90, sleeve=400)
    return K.top_down(L, surface="#2B2520", items=[v], hands=[seal, hand], light="pool", light_xy=(1133, -100), radius=1300)


@S("tick_carbon")
def _(s, L):
    v = P.paper_top(1300, 300, 2000, 1300, ang=-4, lines=5, header=False, fill="#B8B4C2", line="#7D7896", seed=5)
    tick = O.tick_mark(820, 760, 40, P.BLUE_INK)
    hand = [P.pen_top(980, 850, 300, ang=-146, capped=False), ht(1240, 990, s=1.2, ang=34, sleeve=420, auto=False)]
    return K.top_down(L, surface="#2B2520", items=[v, tick], hands=hand, light="pool", light_xy=(1133, -100), radius=1300)


@S("carbon_pocket")
def _(s, L):
    torso = closeup("shafiqul", "standing_profile", 800, h=4200, top=-900)
    paper = O.path("M1010,470 L1190,450 L1200,600 L1020,620 Z", "#B8B4C2")
    hand = ht(1240, 560, s=2.0, ang=-110, sleeve=300)
    return K.close_up(L, bg="window", bg_rect=(1450, 60, 2160, 1100), sky=("#D6DADC", "#B8BEC2"), subject=[torso], props=[paper],
                      front=[hand], light_xy=(1800, 400), subject_xy=(1000, 600))


@S("drawer_opened")
def _(s, L):
    desk_front = O.rect(-40, 560, CW + 80, 800, "#2B211B") + O.rect(-40, 540, CW + 80, 26, "#3A3027")
    drawer = O.rect(600, 500, 1100, 340, "#241B16") + O.rect(620, 520, 1060, 60, "#0C0A09")
    paper = O.path("M760,540 L1500,530 L1520,560 L780,572 Z", "#B8B4C2")
    hand = fi(1700, 700, s=2.2, ang=180, sleeve=600)
    return K.close_up(L, bg="dark", bg_items=[desk_front, drawer], props=[paper], front=[hand], light_xy=(1133, 0), radius=900)


@S("hug_file")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 1000, FL - 100, 600), O.khaki_file(1110, FL - 420, 90, 150)]
    return bedroom(L, subject=subj, almirah_x=300, key_k=L["k"] * 0.85)


@S("sajjad_memory")
def _(s, L):
    subj = [fig("sajjad", "standing_profile", 1133, FL + 40, 720), P.bag(1200, FL - 180, 160, 110)]
    return K.back_window_room(L, win=(880, 120, 500, FL - 80), back=[O.door_frame(880, 120, 500, FL - 80, open_frac=1.0)], subject=subj,
                              sky=("#F0EEE6", "#D2CEC2"), floor_y=FL + 40, key_k=L["k"] * 1.3)


@S("neighbours_turn")
def _(s, L):
    crowd = crowd_row([520, 760, 1500, 1760, 1980], FL + 20, 600, poses=["standing_back"], flip=[False])
    subj = [fig("shafiqul", "head_bowed_profile", 1133, FL - 40, 420)]
    return lane(L, subject=subj, near=crowd, shop=False, sky=("#8A9096", "#B4B6B4"))


@S("resolve_profile")
def _(s, L): return prof(s, L, "shafiqul", "standing_profile", rim_k=3.2)


@S("ribbon_retie")
def _(s, L):
    f = O.khaki_file(1133, 640, 1300, 820, ang=-3)
    hands = [ht(620, 520, s=2.0, ang=20, sleeve=500), ht(1650, 520, s=2.0, ang=160, sleeve=500)]
    return td(s, L, [f], hands, surface="#2A2622")


@S("records_clerk")
def _(s, L):
    back = [P.shelves(100, FL, 700, 680, seed=21), P.shelves(1500, FL, 700, 680, seed=22)]
    subj = [fig("habib", "walking_profile", 1100, FL + 6, 560), P.sack(1170, FL - 260, 200, 180)]
    fix, glow = P.tube_light(1133, 100, 420)
    return K.point_room(L, light_xy=(1133, 120), fixture=fix, glow=glow, back=back, subject=subj, radius=800,
                        cone_down=(200, 520, FL))


# ================================================================== THE LANE (lane_dusk) — S104–S114, S137
@S("lane_establish")
def _(s, L): return lane(L)


@S("sack_pads")
def _(s, L):
    items = [P.sack(800, 980, 700, 560), P.pads_stack(1450, 820, 380, 300, n=3, ang=14), P.pads_stack(1250, 900, 360, 280, n=2, ang=-8),
             O.rubber_seal(1700, 1000, 260)]
    return dark_detail(L, items, light_xy=(1400, 300), radius=1100, key_k=1.6)


@S("typing_imagined")
def _(s, L):
    subj = [fig("habib", "sitting_forward_profile", 1000, FL + 6, 560), P.desk(1100, FL + 6, 520, 300, drawer=False),
            O.rect(1160, FL - 304, 220, 14, P.PAD)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1250, 260))


@S("courier_envelope")
def _(s, L):
    counter = O.rect(-40, 500, CW + 80, 800, "#2B241E") + O.rect(-40, 480, CW + 80, 30, "#3B3128")
    env = O.path("M900,560 L1400,540 L1420,700 L920,720 Z", P.KHAKI)
    hand = ht(1640, 620, s=1.9, ang=-176, sleeve=500)
    sc = K.close_up(L, bg="dark", bg_items=[counter], mid=[env], subject=[hand], light_xy=(700, 100), radius=900)
    return sc


@S("locker_lock")
def _(s, L):
    face = O.rect(300, 100, 1700, 1100, P.STEEL, rx=10) + O.rect(700, 300, 900, 700, "#5E666E", rx=6) + O.rect(720, 320, 860, 660, "#3E454C")
    f = O.khaki_file(1100, 700, 600, 300)
    key = O.rect(1580, 600, 22, 150, "#8E969E", rx=6) + O.rect(1552, 560, 78, 60, "#8E969E", rx=20)
    return K.close_up(L, bg="dark", bg_items=[face, f], mid=[key], light_xy=(1900, 200), radius=1300)


@S("leaving_gate")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 900, FL + 20, 600)]
    return gate(L, near=[], mid=[], subject=subj, gate_rect=(1200, 150, 760, 740), floor_y=FL + 20,
                sky=("#E8D8B8", "#C8AE88"))


@S("house_dusk")
def _(s, L):
    house = O.rect(500, 200, 1260, 900, "#16181B")
    wins = [O.rect(620 + (i % 4) * 280, 300 + (i // 4) * 260, 160, 160, "#0B0C0E") for i in range(12)]
    lit = O.rect(1180, 560, 160, 160, "#fff")
    return K.exterior(L, sky=("#2E3644", "#8C7C6E"), sky_rect=(0, 0, CW, 1100), back=[house] + wins, ground_y=1100,
                      glows=[(lit, "#E0A860", 3.0)], key_xy=(1260, 640), back_gain=0.3,
                      lights=[dict(kind="point", pos=(1260, 640), color="#E0A860", intensity=0.6, radius=400)])


@S("rooftops_dusk")
def _(s, L): return rooftops(L, sky=("#323C4A", "#A08470"))


@S("lane_walk")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 1133, 930, 520, flip=False).replace(O.INK, "#C9C6BC")]
    return lane(L, subject=subj, shop=True)


@S("pyjama_mud")
def _(s, L):
    ground = O.rect(-40, 760, CW + 80, 600, "#1E1D1B")
    drain = O.path("M-40,960 L2300,880 L2300,1040 L-40,1120 Z", "#0A0B0C")
    leg = O.path("M900,-40 L1260,-40 L1240,800 L1300,860 L860,860 L880,800 Z", "#C9C6BC")
    mud = "".join(O.path(f"M{1000 + i * 60},{820 - (i % 3) * 30} c10,-10 24,-6 26,8 c-4,14 -22,14 -26,-8 Z", "#4A3E30") for i in range(5))
    return K.close_up(L, bg="dark", bg_items=[ground, drain], props=[leg], subject=[mud], light_xy=(1500, 200), radius=1200)


@S("door_knock")
def _(s, L):
    door = O.rect(300, -40, 1600, 1080, O.WOOD) + "".join(O.rect(300 + i * 200, -40, 6, 1080, "#2A2018") for i in range(8))
    seam = O.rect(300, 1040, 1600, 14, "#fff")
    fist_ = fi(1300, 520, s=2.4, ang=-90, sleeve=600)
    return K.close_up(L, bg="dark", bg_items=[door], subject=[fist_], glow=seam, glow_col="#D7A35A", emit_k=4.0,
                      light_xy=(1133, 1150), radius=1300, key_k=1.1)


@S("lane_shop")
def _(s, L): return lane(L, shop=True)


# ================================================================== HABIB'S ROOM (hab, hab_night) — S115–S142, S192–S203
def _hab_door(L, subj, near=()):
    """the doorway seen from the lane: bulb light behind the figure."""
    import numpy as np
    x, y, w, h = 900, 160, 480, FL - 140
    wa = np.ones((CH, CW), np.float32)
    wa[y:y + h, x:x + w] = 0
    layers = [dict(name="sky", kind="sky", parallax=0.3, rect=(x, y, x + w, y + h), top="#C9A86E", bottom="#7E6A48", k_top=1.4, k_bottom=1.0),
              K.raster_layer("wall", 0.5, "#24211E", wa, light_gain=0.3, haze=0.1),
              dict(name="back", parallax=0.5, items=[O.door_frame(x, y, w, h, open_frac=0.85)], light_gain=0.2),
              dict(name="subject", parallax=1.0, items=list(subj), light_gain=0.0, rim=dict(dir=(0, -1), strength=1.6, color="#C9A86E", use_field=True))]
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=1.8))
    return K.finish_scene(L, layers, [dict(kind="window", rect=(x, y, x + w, y + h), color=L["key"], intensity=L["k"], radius=500,
                                           toward=(x + w / 2, FL + 300))])


@S("habib_door_open")
def _(s, L): return _hab_door(L, [fig("habib", "standing_profile", 1133, FL + 20, 620, flip=True)])


@S("ots_habib")
def _(s, L): return _hab_door(L, [fig("habib", "standing_profile", 1250, FL + 20, 600, flip=True)],
                              near=[closeup("shafiqul", "standing_back", 520, h=2700, top=380)])


@S("hab_room_wide")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 820, FL + 6, 640), fig("habib", "standing_profile", 1340, FL + 6, 560, flip=True)]
    return habib_room(L, subject=subj)


@S("hab_two_standing")
def _(s, L):
    subj = [medium("shafiqul", "standing_profile", 760, h=1500, top=230), medium("habib", "standing_profile", 1500, h=1300, top=360, flip=True)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 120))


@S("habib_sits")
def _(s, L):
    subj = [fig("habib", "sitting_bowed_profile", 1000, FL + 6, 560)]
    return habib_room(L, subject=subj, bulb_xy=(1200, 280))


@S("throat")
def _(s, L): return prof(s, L, "shafiqul", "head_bowed_profile", top=120)


@S("bulb_two_small")
def _(s, L):
    fix, glow = P.bulb(1133, 300, cord=360, r=60)
    subj = [fig("shafiqul", "standing_profile", 900, FL + 6, 400), fig("habib", "head_bowed_profile", 1330, FL + 6, 350, flip=True)]
    return K.point_room(L, light_xy=(1133, 320), fixture=fix, glow=glow, subject=subj, radius=700, wall="#3A352E",
                        cone_down=(80, 600, FL))


@S("habib_profile")
def _(s, L): return prof(s, L, "habib", "standing_profile", h=2600, top=260)


@S("heads_close")
def _(s, L):
    subj = [medium("shafiqul", "sitting_forward_profile", 900, h=1500, top=260), medium("habib", "sitting_bowed_profile", 1300, h=1350, top=360)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 100))


@S("storeroom_sacks")
def _(s, L):
    items = [P.sack(200 + i * 380, FL + 40 - (i % 2) * 30, 420, 360 + (i % 3) * 40) for i in range(5)]
    back = [P.shelves(-40, FL - 200, CW + 80, 600, seed=41, files=True)]
    return K.point_room(L, light_xy=(1700, 100), back=back, mid=items, radius=900, key_k=L["k"] * 0.7)


@S("pad_three_lines")
def _(s, L):
    pad = P.pads_stack(1133, 620, 900, 1000, n=2, ang=-3)
    lines = "".join(O.rect(780, 320 + i * 60, 560 - i * 80, 8, "#5C5240") for i in range(3))
    return td(s, L, [pad, lines], surface="#2B2520", light_xy=(1133, 0), radius=1100)


@S("seal_mime")
def _(s, L):
    subj = [medium("habib", "sitting_profile", 1450, h=1300, top=360, flip=True), medium("shafiqul", "pointing_profile", 760, h=1500, top=250)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 100))


@S("habib_recoil")
def _(s, L):
    subj = [fig("habib", "standing_profile", 1400, FL + 6, 560, flip=True), fig("shafiqul", "sitting_profile", 760, FL + 6, 600)]
    sc = habib_room(L, subject=subj, bulb_xy=(1000, 360))
    return _wall_shadows(sc, [subj[0]], dx=280, dy=-60, scale=1.5)


@S("money_bundle")
def _(s, L):
    cot = O.rect(-40, -40, CW + 80, CH + 80, "#3A2E22") + "".join(O.rect(-40, 200 + i * 220, CW + 80, 8, "#2A2018") for i in range(5))
    notes = P.money_top(1000, 600, 420, 200, ang=10, n=3)
    hand = ht(1800, 820, s=1.6, ang=-170, sleeve=500)
    return K.top_down(L, surface="#2A2018", items=[cot, notes], hands=[hand], light="pool", light_xy=(1100, 100), radius=900)


@S("ots_persuade")
def _(s, L):
    near = [closeup("habib", "standing_back", 1650, h=2500, top=430)]
    subj = [medium("shafiqul", "sitting_forward_profile", 800, h=1450, top=260)]
    return habib_room(L, subject=subj, near=near, cot=False, trunks=False, bulb_xy=(1133, 120))


@S("hand_near_money")
def _(s, L):
    cot = O.rect(-40, -40, CW + 80, CH + 80, "#3A2E22") + "".join(O.rect(-40, 200 + i * 220, CW + 80, 8, "#2A2018") for i in range(5))
    notes = P.money_top(1300, 600, 420, 200, ang=-6, n=3)
    hand = ht(860, 560, s=1.6, ang=10, sleeve=600)
    return K.top_down(L, surface="#2A2018", items=[cot, notes], hands=[hand], light="pool", light_xy=(1200, 100), radius=900)


@S("inhaler_corner")
def _(s, L):
    big = f'<g transform="translate(800,900) scale(2.4) translate(-900,-900)">{P.inhaler_strips(900, 900)}</g>'
    floor = O.rect(-40, 900, CW + 80, 400, "#1E1C1A")
    return K.close_up(L, bg="dark", bg_items=[floor], subject=[big], light_xy=(1400, 0), radius=900)


@S("habib_nods")
def _(s, L):
    return habib_room(L, subject=[medium("habib", "sitting_bowed_profile", 1133, h=1350, top=360)], cot=False, trunks=False, bulb_xy=(1300, 100))


@S("trunk_pull")
def _(s, L):
    subj = [fig("habib", "sitting_bowed_profile", 1250, FL + 6, 420, flip=True), P.tin_trunk(800, FL + 6, 300, 140)]
    return habib_room(L, subject=subj, trunks=False)


@S("trunk_dust")
def _(s, L):
    subj = [medium("habib", "sitting_bowed_profile", 1500, h=1300, top=380, flip=True), P.tin_trunk(700, FL + 120, 600, 260, lid_open=0.8)]
    sc = habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1000, 140))
    sc["steam"] = dict(poly=[(700, FL - 160), (1300, FL - 160), (1360, 200), (640, 200)], density=0.25, k=0.8, rise=-30, color="#B7A27E")
    return sc


@S("trunk_open")
def _(s, L):
    inside = O.rect(240, 140, 1800, 1000, "#2A2C30", rx=12) + O.rect(280, 180, 1720, 920, "#1A1B1E")
    pads = [P.pads_stack(800, 640, 560, 700, n=4, ang=-5), P.pads_stack(1460, 600, 540, 680, n=3, ang=7)]
    return td(s, L, [inside] + pads, surface="#121315", light_xy=(1133, 0), radius=1000)


@S("wooden_seal")
def _(s, L):
    seal = O.rubber_seal(1133, 900, 760)
    return dark_detail(L, [seal], light_xy=(1600, 300), radius=900)


@S("drafting")
def _(s, L):
    subj = [medium("shafiqul", "sitting_forward_profile", 760, h=1500, top=260), medium("habib", "sitting_forward_profile", 1500, h=1350, top=360, flip=True),
            O.rect(950, 860, 420, 14, P.PAD)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 100))


@S("date_line")
def _(s, L):
    pad = P.paper_top(1133, 700, 1500, 1100, ang=-3, lines=0, header=False, fill=P.PAD)
    line = O.rect(700, 330, 300, 8, "#2B3F6B")
    hand = [P.pen_top(1080, 380, 280, ang=-146, capped=False), ht(1330, 520, s=1.2, ang=34, sleeve=420, auto=False)]
    return td(s, L, [pad, line], hand, surface="#2B2520", light_xy=(900, 0))


@S("habib_stamps")
def _(s, L):
    subj = [closeup("habib", "head_bowed_profile", 1350, h=2400, top=400, flip=True), O.rubber_seal(900, 980, 260),
            fi(900, 700, s=1.8, ang=-90, sleeve=300)]
    return dark_detail(L, subj, light_xy=(1000, 0), radius=900, bg_items=[O.rect(-40, 980, CW + 80, 300, "#2B2520")])


@S("into_envelope")
def _(s, L):
    env = P.envelope_top(1133, 680, 1100, 600, ang=-4)
    paper = P.paper_top(1133, 420, 900, 300, ang=-4, lines=2, header=False, fill=P.PAD)
    hands = [ht(1800, 380, s=1.8, ang=-170, sleeve=500)]
    return td(s, L, [paper, env], hands, surface="#1E1B18", light_xy=(1133, 0))


@S("courier_counter")
def _(s, L):
    subj = [fig("habib", "head_bowed_profile", 1000, FL + 6, 560)]
    back = [P.counter(1200, FL + 6, 900, 330, grille=True), P.cctv_dome(1800, 160, 50)]
    fix, glow = P.tube_light(1600, 120, 420)
    return K.point_room(L, light_xy=(1600, 140), fixture=fix, glow=glow, back=back, subject=subj, radius=900, wall="#2E302F",
                        cone_down=(200, 500, FL))


@S("door_bang")
def _(s, L): return _hab_door(L, [fig("habib", "standing_profile", 1050, FL + 20, 620)])


@S("room_tense")
def _(s, L):
    subj = [medium("shafiqul", "standing_profile", 820, h=1500, top=230), medium("habib", "head_bowed_profile", 1400, h=1300, top=360, flip=True)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 120))


@S("pharmacy_corner")
def _(s, L):
    shop = O.rect(900, 380, 900, 560, "#0E0F10")
    lit = O.rect(940, 420, 820, 420, "#fff")
    shelves = P.shelves(960, 840, 780, 420, seed=51)
    tall = [fig("jahangir", "pointing_profile", 760, 960, 640)]
    keeper = [fig("man_a", "standing_profile", 1300, 900, 470, flip=True)]
    phone = O.rect(985, 520, 30, 50, "#fff", rx=6)
    return K.exterior(L, sky=("#2C3440", "#5E5E64"), sky_rect=(0, 0, CW, 960), back=[shop], glows=[(lit, "#D8E4D8", 1.0), (phone, "#CFE0FF", 3.0)],
                      mid=[shelves] + keeper, subject=tall, ground_y=960, key_xy=(1350, 600), back_gain=0.3,
                      lights=[dict(kind="point", pos=(1350, 640), color="#D8E4D8", intensity=0.9, radius=700)])


@S("habib_tremble")
def _(s, L):
    return prof(s, L, "habib", "head_bowed_profile", h=2600, top=300)


@S("bulb_swing")
def _(s, L):
    fix, glow = P.bulb(1133, 200, cord=420, r=90)
    sc = K.point_room(L, light_xy=(1133, 640), fixture=fix, glow=glow, radius=900, wall="#3A352E", floor_y=1200)
    sc["flicker"] = dict(amp=0.05, hz=0.6)
    return sc


@S("grip_shoulders")
def _(s, L):
    subj = [medium("habib", "head_bowed_profile", 1450, h=1300, top=360, flip=True), medium("shafiqul", "pointing_profile", 760, h=1500, top=230)]
    return habib_room(L, subject=subj, cot=False, trunks=False, bulb_xy=(1133, 100))


@S("seal_handed")
def _(s, L):
    seal = f'<g transform="rotate(90 1133 600)">{O.rubber_seal(1133, 700, 300)}</g>'
    pads = P.pads_stack(1133, 820, 520, 260, n=3, ang=-4)
    hands = [ht(1700, 560, s=1.8, ang=-170, sleeve=500), ht(560, 640, s=1.8, ang=10, sleeve=500)]
    return td(s, L, [pads, seal], hands, surface="#1E1B18", light_xy=(1133, 0))


@S("money_pushed")
def _(s, L):
    notes = P.money_top(1133, 600, 420, 200, ang=-6, n=3)
    hands = [ht(1700, 600, s=1.8, ang=-178, sleeve=500), ht(560, 660, s=1.8, ang=4, sleeve=500)]
    return td(s, L, [notes], hands, surface="#2A2018", light_xy=(1133, 0))


@S("urging")
def _(s, L):
    subj = [fig("shafiqul", "pointing_profile", 760, FL + 6, 640), fig("habib", "sitting_bowed_profile", 1400, FL + 6, 420, flip=True),
            P.tin_trunk(1600, FL + 6, 300, 140, lid_open=0.7)]
    return habib_room(L, subject=subj, trunks=False)


@S("habib_suspicion")
def _(s, L): return prof(s, L, "habib", "standing_profile", h=2600, top=280)


@S("ots_habib_question")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 600, h=2800, top=330)]
    subj = [medium("habib", "standing_profile", 1500, h=1300, top=360, flip=True)]
    return habib_room(L, subject=subj, near=near, cot=False, trunks=False, bulb_xy=(1300, 120))


@S("shadow_looms")
def _(s, L):
    subj = [fig("habib", "sitting_bowed_profile", 1350, FL + 6, 420, flip=True), fig("shafiqul", "standing_profile", 760, FL + 6, 660)]
    sc = habib_room(L, subject=subj, bulb_xy=(500, 600), trunks=False, cot=False)
    return _wall_shadows(sc, [subj[1]], dx=360, dy=-40, scale=1.8)


# ================================================================== DINNER, amber (din_amber) — S143–S147
@S("din_amber_wide")
def _(s, L):
    subj = [fig("shafiqul", "sitting_forward_profile", 720, FL + 6, 600), fig("sajjad", "sitting_profile", 1560, FL + 6, 620, flip=True)]
    sc = dining(L, subject=subj, mid=[P.plate_side(1000, FL - 288, 0.8), P.plate_side(1280, FL - 288, 0.8)])
    sc["steam"] = dict(poly=[(940, FL - 300), (1340, FL - 300), (1380, 300), (900, 300)], density=0.18, k=0.7, rise=50, color="#C9B79A")
    return sc


@S("plate_steam")
def _(s, L):
    sc = td(s, L, [P.plate_top(1133, 640, 440)], surface="#2A2018", light_xy=(1133, 0))
    sc["steam"] = dict(poly=[(800, 900), (1460, 900), (1500, 200), (760, 200)], density=0.35, k=0.8, rise=60, color="#D4C2A2")
    return sc


@S("sajjad_laughs")
def _(s, L):
    return dining(L, subject=[medium("sajjad", "sitting_profile", 1400, h=1500, top=200, flip=True)], chairs=False, table_x=200,
                  lamp_xy=(1000, 120), window=False)


@S("father_smiles")
def _(s, L):
    return dining(L, subject=[medium("shafiqul", "sitting_profile", 860, h=1500, top=220)], chairs=False, table_x=1100,
                  lamp_xy=(1300, 120), window=False)


@S("ots_sajjad_dinner")
def _(s, L):
    near = [closeup("shafiqul", "seated_back", 560, h=2800, top=380)]
    subj = [medium("sajjad", "sitting_profile", 1500, h=1400, top=300, flip=True)]
    return dining(L, subject=subj, near=near, chairs=False, table_x=700, lamp_xy=(1133, 120), window=False)


# ================================================================== NIGHT BEDROOM (bed_night) — S148–S149, S208–S211
@S("bed_sleep")
def _(s, L):
    subj = [O.path(f"M1080,{FL - 130} C1200,{FL - 200} 1500,{FL - 190} 1640,{FL - 140} L1640,{FL - 120} L1080,{FL - 110} Z", O.INK)]
    return bedroom(L, subject=subj, almirah_x=300, sky=SKY["bed_night"])


@S("almirah_handle")
def _(s, L):
    face = O.rect(200, -40, 1900, CH + 80, P.STEEL) + O.rect(1120, -40, 12, CH + 80, "#22262A")
    handle = O.rect(1060, 420, 40, 300, "#A9B1B9", rx=14) + O.rect(1150, 420, 40, 300, "#A9B1B9", rx=14)
    return K.close_up(L, bg="dark", bg_items=[face], mid=[handle], light_xy=(1900, 300), radius=900, key_k=L["k"] * 0.8)


@S("seal_beside_file")
def _(s, L):
    inside = O.rect(240, 140, 1800, 1000, "#2E3338", rx=6)
    f = O.khaki_file(900, 640, 900, 600, ang=-3)
    seal = P.seal_top(1600, 640, 110, ang=20)
    return td(s, L, [inside, f, seal], surface="#121315", light_xy=(1600, 0), radius=1000)


@S("phone_glow")
def _(s, L):
    shelf = O.rect(-40, 700, CW + 80, 40, "#2E3338") + O.rect(-40, 740, CW + 80, 600, "#121417")
    phone = O.rect(860, 664, 520, 40, "#0C0E11", rx=10)
    screen = O.rect(876, 654, 488, 12, "#fff", rx=5)
    dark = K.close_up(L, bg="dark", bg_items=[shelf], mid=[phone], light_xy=(1600, 0), radius=800, key_k=0.25)
    lit = K.close_up(L, bg="dark", bg_items=[shelf], mid=[phone], light_xy=(1120, 600), radius=760, key_k=1.5,
                     glow=screen, glow_col="#BFD4F0", emit_k=5.0)
    return states([dark, lit], [(0.3, 0.45, 0, 1)])


@S("almirah_rush")
def _(s, L):
    subj = [medium("shafiqul", "walking_profile", 1500, h=1500, top=220)]
    alm = [P.almirah(300, FL + 500, 700, 1300, open_=0.3)]
    return bedroom(L, subject=subj, bed=False, almirah_x=4000, mid=alm, sky=SKY["bed_night"])


@S("key_hanging", "key_hanging_2")
def _(s, L):
    face = O.rect(300, 100, 1700, 1100, P.STEEL, rx=10) + O.rect(700, 300, 900, 700, "#5E666E", rx=6)
    hole = O.rect(1110, 380, 60, 100, "#0A0B0D", rx=10)
    key = O.rect(1124, 400, 34, 420, "#B5BDC4", rx=10) + O.rect(1076, 800, 130, 120, "#B5BDC4", rx=40) + O.rect(1158, 600, 50, 20, "#B5BDC4")
    sc = K.close_up(L, bg="dark", bg_items=[face, hole], mid=[key], light_xy=(1500, 300), radius=600, key_k=L["k"] * 0.9)
    return sc


# ================================================================== TUESDAY: Jahangir comes back (gate_tue, liv_tue) — S150–S189
def _A():
    import setups
    return setups


def _like(name):
    def f(s, L):
        return _A().SETUPS[name](s, L)
    return f


for _n, _src in [("two_seated_2", "liv_two_seated"), ("jahangir_profile_2", "jahangir_profile"), ("fists_2", "liv_fists"),
                 ("ots_jahangir_2", "liv_ots_jahangir")]:
    SETUPS[_n] = _like(_src)


@S("clock_four")
def _(s, L): return _A().clock_close(L, 4, 0, bg_k=1.15)


@S("hook_letter_2")
def _(s, L): return _A().letter_top(L)


@S("letter_tap_2")
def _(s, L): return _A().letter_top(L, tap=True)


@S("photo_date_strip")
def _(s, L): return _A().photo_close(L, "date", finger=True)


@S("photo_chair_2")
def _(s, L): return _A().photo_close(L, "chair", date=False)


@S("chest_2")
def _(s, L): return SETUPS["chest_pocket"](s, L)


@S("stairs_down")
def _(s, L):
    st = P.stairs(300, FL + 40, 6, 70, 150, fill="#2A2D33", up_right=False)
    subj = [fig("shafiqul", "walking_profile", 820, FL + 20, 560)]
    return gate(L, near=[], mid=[st], subject=subj, gate_rect=(1450, 200, 560, 660), floor_y=FL + 40)


@S("gate_jahangir")
def _(s, L):
    return gate(L, behind=[], mid=[fig("jahangir", "standing_profile", 1133, FL - 10, 720, flip=True)], gate_rect=(560, 120, 1140, 740))


@S("ots_gate")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 560, h=2800, top=330)]
    return gate(L, mid=[fig("jahangir", "standing_profile", 1450, FL - 10, 700, flip=True)], near=near, gate_rect=(800, 120, 1200, 740))


@S("gate_latch")
def _(s, L):
    lattice = P.collapsible_gate(-200, -200, 2700, 1700, bar=22, n=8)
    latch = O.rect(1000, 560, 260, 60, "#5A6067", rx=6) + O.rect(1180, 520, 40, 140, "#6E757C")
    hand = fi(1150, 600, s=2.4, ang=-180, sleeve=600)
    return K.close_up(L, bg="window", bg_rect=(-40, -40, CW + 40, CH + 40), sky=sky_of(L, s), bg_items=[lattice, latch], subject=[hand],
                      light_xy=(1133, 300))


@S("water_refused")
def _(s, L):
    glass = O.path("M1000,560 L1012,700 L1078,700 L1090,560 Z", "#5E6E7A")
    giver = hp(900, 640, s=1.8, ang=0, sleeve=600)
    palm = O.path("M1380,420 L1440,420 L1450,700 L1370,700 Z", O.INK) + "".join(O.rect(1372 + i * 20, 330 + (i % 2) * 20, 16, 110, O.INK, rx=8) for i in range(4))
    sleeve = O.path("M1380,690 L1460,690 L1700,1300 L1500,1300 Z", O.INK)
    return K.close_up(L, bg="window", bg_rect=(160, 60, 2100, 820), sky=sky_of(L, s), mid=[glass], subject=[giver, palm, sleeve],
                      light_xy=(1133, 300))


@S("room_sweep")
def _(s, L):
    return living(L, subject=[fig("jahangir", "standing_profile", 1500, FL + 6, 680, flip=True)], photo=(600, 300, 250, 160), shadow=(-150, -10))


@S("shafiqul_talking")
def _(s, L):
    return mid_shot(s, L, [medium("shafiqul", "pointing_profile", 820, h=1500, top=200)], bg="patch",
                    patch_quad=[(1100, 80), (1900, 40), (1850, 900), (1000, 950)], light_xy=(1900, 300))


@S("jahangir_walks")
def _(s, L):
    return living(L, subject=[fig("jahangir", "walking_profile", 1100, FL + 6, 680, flip=True)], photo=(560, 300, 250, 160), shadow=(-150, -10))


@S("spine_back")
def _(s, L):
    back = closeup("shafiqul", "seated_back", 1000, h=3400, top=180)
    return K.close_up(L, bg="patch", subject=[back], light_xy=(1900, 200), patch_quad=[(1200, 60), (2000, 20), (1950, 1000), (1100, 1060)],
                      rim_k=3.0, subject_xy=(1000, 600))


@S("wide_photo")
def _(s, L):
    subj = [fig("jahangir", "pointing_profile", 1000, FL + 6, 700, flip=True)]
    near = [closeup("shafiqul", "seated_back", 1800, h=2600, top=520)]
    return living(L, subject=subj, near=near, photo=(520, 300, 250, 160), shadow=(-120, -10))


@S("jahangir_turns")
def _(s, L):
    return mid_shot(s, L, [medium("jahangir", "standing_profile", 1300, h=1550, top=200, flip=True)], bg="patch",
                    bg_items=[O.framed_photo(500, 300, 420, 270)], patch_quad=[(300, 120), (1200, 80), (1150, 900), (250, 950)],
                    light_xy=(1900, 300))


@S("letter_date")
def _(s, L):
    paper = P.paper_top(1500, 900, 2200, 1400, ang=-6, lines=3, header=True, seed=4)
    return td(s, L, [paper], surface="#121820")


@S("jahangir_at_photo_2")
def _(s, L):
    return living(L, subject=[fig("jahangir", "standing_profile", 980, FL + 6, 700, flip=True)], photo=(540, 300, 250, 160), shadow=(-150, -10))


@S("ceiling_fan")
def _(s, L):
    blades = "".join(P.rot(O.path("M1133,600 C1250,560 1700,560 1880,600 C1700,660 1250,660 1133,640 Z", O.INK), 1133, 620, a)
                     for a in (0, 120, 240))
    fan = blades + f'<circle cx="1133" cy="620" r="90" fill="{O.INK}"/>'
    return K.close_up(L, bg="patch", bg_items=[fan], light_xy=(1900, 400), patch_quad=[(200, 100), (1300, 40), (1250, 1100), (150, 1160)],
                      fog_density=0.05)


@S("shafiqul_still")
def _(s, L): return prof(s, L, "shafiqul", "sitting_profile", top=210)


@S("hands_open")
def _(s, L):
    return mid_shot(s, L, [medium("shafiqul", "sitting_forward_profile", 900, h=1500, top=250)], bg="patch",
                    patch_quad=[(1000, 80), (1900, 40), (1850, 900), (900, 950)], light_xy=(1900, 300))


@S("two_close")
def _(s, L):
    subj = [medium("jahangir", "sitting_forward_profile", 1350, h=1500, top=200, flip=True), medium("shafiqul", "sitting_bowed_profile", 760, h=1400, top=320)]
    return mid_shot(s, L, subj, bg="patch", patch_quad=[(600, 80), (1700, 40), (1650, 900), (550, 950)], light_xy=(1900, 300))


@S("jahangir_low_voice")
def _(s, L): return prof(s, L, "jahangir", "standing_profile", h=3300, top=120)


@S("paper_watermark")
def _(s, L):
    paper = O.rect(560, 140, 1140, 820, "#E8E0C8")
    texture = "".join(O.rect(560, 160 + i * 40, 1140, 8, "#D2C8AC") for i in range(20)) + \
        f'<circle cx="1130" cy="560" r="150" fill="none" stroke="#CFC4A6" stroke-width="16"/>'
    fingers = [hp(500, 500, s=1.6, ang=0, sleeve=400), _hand_from_right(1760, 520, 1.6, 0, 400)]
    sc = K.close_up(L, bg="dark", glow=paper, glow_col="#E8D8B0", emit_k=0.95, mid=[texture], subject=fingers,
                    light_xy=(1133, 500), key_k=0.4)
    for Ly in sc["layers"]:
        if Ly["name"] == "mid":
            Ly.update(light_gain=0.0, opacity=0.35, rim=None)
    return sc


@S("ots_jahangir_low")
def _(s, L):
    near = [medium("jahangir", "seated_back", 1650, h=1900, top=420)]
    subj = [fig("shafiqul", "sitting_bowed_profile", 760, FL + 6, 600), P.chair(710, FL + 6, 3.3)]
    return living(L, subject=subj, near=near, table=True, photo=(300, 280, 220, 140), shadow=(-150, -10))


@S("two_profiles")
def _(s, L):
    subj = [closeup("shafiqul", "sitting_profile", 560, h=2500, top=320), closeup("jahangir", "sitting_forward_profile", 1720, h=2600, top=250, flip=True)]
    return K.close_up(L, bg="patch", subject=subj, light_xy=(1133, 200), patch_quad=[(700, 60), (1600, 20), (1550, 1000), (650, 1060)],
                      subject_xy=(1133, 600))


@S("jahangir_seated")
def _(s, L):
    return mid_shot(s, L, [medium("jahangir", "sitting_profile", 1300, h=1500, top=220, flip=True)], bg="patch",
                    patch_quad=[(300, 120), (1200, 80), (1150, 900), (250, 950)], light_xy=(400, 300))


@S("letter_pocketed")
def _(s, L):
    torso = closeup("jahangir", "standing_profile", 1500, h=4300, top=-900, flip=True)
    letter = O.folded_letter(1020, 600, 300, 160, ang=-70)
    hand = ht(1000, 760, s=2.0, ang=-80, sleeve=300)
    return K.close_up(L, bg="window", bg_rect=(126, 60, 900, 1000), sky=sky_of(L, s), subject=[torso], props=[letter], front=[hand],
                      light_xy=(500, 400), subject_xy=(1300, 600))


@S("jahangir_tall")
def _(s, L):
    subj = [fig("jahangir", "standing_profile", 1133, 1260, 1100, flip=True)]
    return K.back_window_room(L, win=(700, 60, 860, 900), subject=subj, sky=sky_of(L, s), floor_y=1260, floor_patch=False)


@S("jahangir_door")
def _(s, L):
    subj = [fig("jahangir", "standing_profile", 1180, FL + 30, 740)]
    return K.back_window_room(L, win=(900, 130, 480, FL - 100), back=[O.door_frame(900, 130, 480, FL - 100, open_frac=1.0)], subject=subj,
                              sky=sky_of(L, s), floor_y=FL + 30)


@S("jahangir_vow")
def _(s, L): return prof(s, L, "jahangir", "standing_profile", bg="door", bg_rect=(126, 60, 1000, 1100), rim_k=3.0)


@S("alone_empty_chair")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 560, FL + 6, 600), P.chair(510, FL + 6, 3.3), P.chair(1120, FL + 6, 3.3, flip=True)]
    return living(L, subject=subj, photo=(300, 280, 200, 130), clock=(4, 40), shadow=(-150, -10), fan=False)


@S("cctv_dome")
def _(s, L):
    ceiling = O.rect(-40, -40, CW + 80, 200, "#1E2022")
    dome = P.cctv_dome(1133, 300, 220)
    shelf = P.counter(300, 1300, 1700, 500)
    return K.close_up(L, bg="dark", bg_items=[ceiling, shelf], subject=[dome], light_xy=(1133, 900), radius=900, key_k=0.7)


@S("habib_counter_cctv")
def _(s, L):
    floor = O.rect(-40, -40, CW + 80, CH + 80, "#2A2C2C") + "".join(O.rect(-40, i * 180, CW + 80, 4, "#202222") for i in range(8))
    counter = O.rect(1300, -40, 700, CH + 80, "#3A3028")
    habib = fig("habib", "head_bowed_back", 1050, 900, 520)
    return K.top_down(L, surface="#262828", items=[floor, counter], hands=[habib], light="pool", light_xy=(1500, 200), radius=1100,
                      layer_opts={"objects": {"blur": 1.0}})


@S("trunk_seal_dark")
def _(s, L):
    inside = O.rect(240, 140, 1800, 1000, "#24262A", rx=12)
    items = [inside, P.pads_stack(800, 640, 560, 700, n=3, ang=-5), P.seal_top(1500, 640, 120, ang=-15)]
    return td(s, L, items, surface="#0E0F11", light_xy=(1800, -200), radius=900, key_k=0.45)


# ================================================================== STORM, CNG (storm, cng) — S190–S191
@S("clouds_gather")
def _(s, L): return rooftops(L, sky=("#2A3038", "#5A5E64"), clouds=True)


@S("cng_ride")
def _(s, L):
    cage = "".join(O.rect(x, -40, 26, CH + 80, O.INK) for x in range(140, CW, 230)) + O.rect(-40, 760, CW + 80, 600, O.INK) + O.rect(-40, -40, CW + 80, 140, O.INK)
    man = [closeup("shafiqul", "head_bowed_profile", 1000, h=2400, top=320).replace(O.INK, "#0C0F13")]

    def at(x):
        return K.close_up(L, bg="dark", bg_items=[], mid=[cage], subject=man, light_xy=(x, 450), radius=700, key_k=1.2,
                          wall="#0E1116", subject_xy=(1000, 600))
    a, b, c = at(2400), at(1133), at(-200)
    d = s["duration"]
    return states([a, b, c], [(d * 0.15, d * 0.45, 0, 1), (d * 0.45, d * 0.75, 1, 2)])


# ================================================================== RAIN, the burning, the night call — S204–S221
@S("lane_drizzle")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 1133, 940, 480).replace(O.INK, "#2E2C28")]
    return lane(L, subject=subj, shop=True, sky=("#2A323C", "#46505C"))


@S("dark_entry")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 1050, FL + 20, 640)]
    return K.back_window_room(L, win=(840, 150, 460, FL - 130), back=[O.door_frame(840, 150, 460, FL - 130, open_frac=1.0)], subject=subj,
                              sky=("#46505C", "#2C333C"), floor_y=FL + 20, key_k=0.5)


def _flame_scene(L, extra_items, flame_xy=(1133, 600), k=1.3):
    x, y = flame_xy
    flame = O.path(f"M{x},{y + 40} C{x - 30},{y} {x - 10},{y - 70} {x + 8},{y - 110} C{x + 30},{y - 60} {x + 34},{y} {x},{y + 40} Z", "#fff")
    sc = K.close_up(L, bg="dark", subject=list(extra_items), glow=flame, glow_col="#F2B060", emit_k=6.0, light_xy=(x, y - 20), radius=520,
                    key_k=k, wall="#0B0C0E", subject_xy=(x, y + 200))
    sc["lights"][0]["color"] = "#E0A050"
    sc["flicker"] = dict(amp=0.10, hz=2.1)
    return sc


@S("bath_flame")
def _(s, L):
    paper = O.path("M900,760 L1400,700 L1380,900 L880,940 Z", P.PAD) + O.path("M880,940 L1380,900 L1360,930 L860,960 Z", "#1A1612")
    sc = _flame_scene(L, [paper], flame_xy=(1120, 700))
    sc["steam"] = dict(poly=[(900, 700), (1340, 700), (1360, 120), (880, 120)], density=0.2, k=0.4, rise=-20, color="#5A5048")
    return sc


@S("seal_unburnt")
def _(s, L):
    seal = f'<g transform="rotate(-20 1300 700)">{O.rubber_seal(1300, 820, 300)}</g>'
    hand = fi(1450, 760, s=2.0, ang=-160, sleeve=600)
    return _flame_scene(L, [seal, hand], flame_xy=(820, 640), k=0.9)


@S("rain_grille_phone")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 1050, FL + 4, 660), O.rect(1110, FL - 600, 26, 50, O.INK, rx=6)]
    return veranda(L, subject=subj, branches=False, sky=SKY["ver_rain"], key_k=0.6, patch_k=0.5)


@S("mother_phone")
def _(s, L):
    subj = [fig("mother", "sitting_bowed_profile", 1000, FL + 6, 560), P.bed(700, FL + 6, 700, 120, 0)]
    screen = O.rect(1130, FL - 430, 26, 44, "#fff", rx=6)
    sc = K.point_room(L, light_xy=(1150, FL - 400), glow=screen, glow_col="#BFD4F0", emit_k=5.0, subject=subj, radius=420, key_k=0.7)
    sc["lights"][0]["color"] = "#9FB4D0"
    return sc


@S("nusrat_stone")
def _(s, L):
    subj = [medium("nusrat", "seated_back", 1133, h=1400, top=300), P.bed(400, FL + 400, 1500, 200, 0)]
    return K.close_up(L, bg="window", bg_rect=(700, 140, 1600, 800), sky=("#3C4858", "#252D38"), subject=subj, light_xy=(1133, 400),
                      key_k=0.6)


@S("phone_ear")
def _(s, L):
    phone = P.phone_side(1120, 500, 120, 260, ang=-12)
    hand = fi(1100, 640, s=2.2, ang=-100, sleeve=500)
    head = closeup("shafiqul", "standing_profile", 700, h=3200, top=60)
    return K.close_up(L, bg="window", bg_rect=(1200, 40, 2160, 1100), sky=SKY["ver_rain"], subject=[head, phone, hand], light_xy=(1700, 400))


@S("phone_slip")
def _(s, L):
    phone = P.phone_side(1133, 560, 180, 380, ang=24)
    hand = ht(1350, 760, s=2.2, ang=-120, sleeve=500)
    return K.close_up(L, bg="window", bg_rect=(160, 40, 2100, 1100), sky=SKY["ver_rain"], subject=[phone, hand], light_xy=(1133, 300))


@S("grille_hand_rain")
def _(s, L):
    bars = "".join(O.rect(x, -40, 30, CH + 80, O.INK) for x in range(160, CW, 300)) + O.rect(-40, 560, CW + 80, 26, O.INK)
    hand = fi(1000, 640, s=2.6, ang=90, sleeve=700, auto=False)
    return K.close_up(L, bg="window", bg_rect=(-40, -40, CW + 40, CH + 40), sky=("#56606E", "#353E4A"), bg_items=[bars], subject=[hand],
                      light_xy=(1133, 300))


@S("rain_lightning")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 1000, FL + 4, 640)]
    sc = veranda(L, subject=subj, branches=False, sky=SKY["ver_rain"], key_k=0.6, patch_k=0.5)
    d = s["duration"]
    sc["lightning"] = [d * 0.35, d * 0.72]
    return sc


@S("night_bus")
def _(s, L):
    fix, glow = P.bus_rear(1000, 900, 300, 260)
    road = O.path("M1080,900 L1200,900 L2400,1300 L-100,1300 Z", "#16171A")
    return K.exterior(L, sky=("#0E1116", "#1A2028"), sky_rect=(0, 0, CW, 900), far=[P.skyline(-40, CW + 40, 900, seed=61, hmin=30, hmax=120)],
                      back=[road, fix], glows=[(glow, "#E03A2A", 5.0)], ground_y=900, key_xy=(1100, 800),
                      lights=[dict(kind="point", pos=(1100, 800), color="#C0402A", intensity=0.6, radius=400)])


@S("false_relief")
def _(s, L):
    return mid_shot(s, L, [medium("shafiqul", "standing_profile", 900, h=1500, top=220)], bg="window", bg_rect=(1100, 60, 2160, 1000),
                    sky=SKY["ver_rain"], light_xy=(1700, 400))


@S("card_in_rain")
def _(s, L):
    card = P.card_top(1133, 600, 900, 600, ang=-6)
    drops = "".join(f'<circle cx="{700 + (i * 197) % 900}" cy="{350 + (i * 131) % 520}" r="{10 + i % 3 * 4}" fill="#C0545A"/>' for i in range(14))
    return K.top_down(L, surface="#14171B", items=[card, drops], light="pool", light_xy=(1700, -200), radius=1200)


# ================================================================== THE COLD DINING TABLE (din_cold) — S222–S253
def _din(L, subj, near=(), mid=(), **kw):
    kw.setdefault("window", True)
    return dining(L, subject=list(subj), near=list(near), mid=list(mid), **kw)


@S("din_cold_wide")
def _(s, L): return _din(L, [fig("sajjad", "sitting_profile", 1560, FL + 6, 620, flip=True)])


@S("tea_cold")
def _(s, L): return td(s, L, [P.cup_top(1133, 620, 200, cold=True)], surface="#22201C", light_xy=(1133, 0))


@S("father_standing")
def _(s, L):
    return _din(L, [medium("shafiqul", "standing_profile", 900, h=1550, top=170)], chairs=False, table_x=1300, lamp_xy=(1300, 120), window=False)


@S("sajjad_cold", "sajjad_empty")
def _(s, L): return prof(s, L, "sajjad", "sitting_profile", top=230)


@S("ground_gone")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 600, FL + 6, 660), fig("sajjad", "sitting_profile", 1560, FL + 6, 620, flip=True)]
    return _din(L, subj)


@S("sajjad_still")
def _(s, L):
    return _din(L, [medium("sajjad", "sitting_bowed_profile", 1350, h=1450, top=260, flip=True)], chairs=False, table_x=-100,
                lamp_xy=(1000, 120), window=False)


@S("approach_table")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 500, FL + 6, 660), fig("sajjad", "sitting_profile", 1560, FL + 6, 620, flip=True)]
    return _din(L, subj)


@S("bag_zip")
def _(s, L):
    bag = f'<g transform="translate(-900,-800) scale(1.8)">{P.bag(900, 1000, 900, 420, open_=True)}</g>'
    hand = ht(1500, 620, s=2.0, ang=-170, sleeve=500)
    return dark_detail(L, [bag, hand], light_xy=(1133, 0), radius=1000)


@S("file_and_seal")
def _(s, L):
    items = [O.khaki_file(900, 620, 900, 640, ang=-4), P.seal_top(1600, 640, 120, ang=12)]
    return td(s, L, items, surface="#3A2F25", light_xy=(1133, 300), radius=800)


@S("frozen_room")
def _(s, L):
    subj = [fig("shafiqul", "standing_profile", 700, FL + 6, 660), fig("sajjad", "standing_profile", 1500, FL + 6, 680, flip=True)]
    sc = _din(L, subj)
    sc["rain"] = dict(strength=0.4)
    return sc


@S("sajjad_unties")
def _(s, L):
    subj = [medium("sajjad", "sitting_forward_profile", 1400, h=1500, top=230, flip=True), O.khaki_file(1000, 760, 380, 60)]
    return _din(L, subj, chairs=False, table_x=200, lamp_xy=(1100, 120), window=False)


@S("voucher_lifted")
def _(s, L):
    subj = [medium("sajjad", "sitting_forward_profile", 1400, h=1500, top=230, flip=True),
            O.path("M880,520 L1140,500 L1150,640 L890,660 Z", "#B8B4C2"), O.rect(800, 760, 420, 12, P.PAD)]
    return _din(L, subj, chairs=False, table_x=200, lamp_xy=(1000, 120), window=False)


@S("finger_on_tick")
def _(s, L):
    v = P.paper_top(1300, 300, 2000, 1300, ang=-4, lines=5, header=False, fill="#B8B4C2", line="#7D7896", seed=5)
    tick = O.tick_mark(820, 760, 40, P.BLUE_INK)
    return td(s, L, [v, tick], [_hand_from_right(1100, 700, 1.8, 10, 600)], surface="#1E2024", light_xy=(820, 300), radius=700)


@S("ledger_echo")
def _(s, L):
    Lw = K.look_for(dict(s, location_key="ver_am"))
    return _A().SETUPS["ledger_tick"](s, Lw)


@S("sajjad_broken")
def _(s, L): return prof(s, L, "sajjad", "sitting_bowed_profile", top=320)


@S("drop_into_chair")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 640, FL + 6, 600), fig("sajjad", "sitting_profile", 1560, FL + 6, 620, flip=True)]
    return _din(L, subj)


@S("plead_profile", "night_profile")
def _(s, L): return prof(s, L, "shafiqul", "sitting_forward_profile", top=230)


@S("boy_window_2008")
def _(s, L):
    boy = [fig("sajjad", "standing_back", 1133, FL + 20, 380)]
    men = "".join(fig(n, "pointing_profile" if i % 2 else "standing_profile", 900 + i * 200, 700, 230, flip=i == 2)
                  for i, n in enumerate(["man_a", "man_b", "man_a"]))
    return K.back_window_room(L, win=(760, 180, 760, 600), far=[men], subject=boy, sky=("#4E5866", "#7C8590"), floor_y=FL + 20,
                              key_k=0.6, desat=0.35)


@S("ots_sajjad")
def _(s, L):
    near = [closeup("sajjad", "seated_back", 1650, h=2700, top=380)]
    subj = [medium("shafiqul", "sitting_bowed_profile", 760, h=1400, top=320)]
    return _din(L, subj, near=near, chairs=False, table_x=200, lamp_xy=(1000, 120), window=False)


@S("bank_chair_echo", "chair_last")
def _(s, L): return bank(L, seal=False, fade=0.55)


@S("father_bowed")
def _(s, L):
    return _din(L, [medium("shafiqul", "sitting_bowed_profile", 860, h=1450, top=300)], chairs=False, table_x=1000, lamp_xy=(1133, 120), window=False)


@S("sajjad_bitter")
def _(s, L): return prof(s, L, "sajjad", "standing_profile", top=200)


@S("file_pushed")
def _(s, L):
    items = [O.khaki_file(1000, 620, 800, 560, ang=-8), P.seal_top(1550, 680, 100, ang=10)]
    hands = [ht(1900, 520, s=1.7, ang=-170, sleeve=500), ht(1900, 800, s=1.7, ang=-178, sleeve=500)]
    return td(s, L, items, hands, surface="#3A2F25", light_xy=(1133, 300), radius=800)


@S("din_sajjad_standing")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 700, FL + 6, 600), fig("sajjad", "standing_profile", 1560, FL + 6, 700, flip=True)]
    return _din(L, subj)


@S("sajjad_window")
def _(s, L):
    return K.back_window_room(L, win=(760, 140, 760, 700), subject=[medium("sajjad", "standing_back", 1133, h=1550, top=240)],
                              sky=("#3C4858", "#252D38"), key_k=0.7, rain=dict(strength=0.4))


@S("father_listening")
def _(s, L): return prof(s, L, "shafiqul", "sitting_bowed_profile", top=280)


@S("ots_look_up")
def _(s, L):
    near = [closeup("shafiqul", "seated_bowed_back", 900, h=2600, top=700)]
    subj = [fig("sajjad", "standing_profile", 1400, FL + 200, 900, flip=True)]
    return _din(L, subj, near=near, chairs=False, table_x=-600, lamp_xy=(1300, 80), window=False)


def _door_strip(L, lit=True):
    import numpy as np
    door = O.rect(800, 100, 560, FL - 100, O.WOOD) + O.door_frame(800, 100, 560, FL - 100, open_frac=0.0)
    strip = O.rect(800, FL - 6, 560, 10, "#fff")
    layers = [dict(name="back", parallax=0.5, items=[O.rect(-40, -40, CW + 80, FL + 40, O.WALL_D), door,
                                                      O.rect(-40, FL, CW + 80, CH, O.FLOOR)], light_gain=0.4)]
    if lit:
        layers.append(dict(name="glow", parallax=0.5, items=[strip], emit="#D7C9A8", emit_k=4.0))
    lights = [dict(kind="point", pos=(1080, FL + 10), color="#D7C9A8", intensity=0.7 if lit else 0.02, radius=380),
              dict(kind="point", pos=(1700, -200), color=L["key"], intensity=0.25, radius=900)]
    return K.finish_scene(L, layers, lights)


@S("door_pause")
def _(s, L):
    subj = [fig("sajjad", "standing_profile", 1300, FL + 6, 700, flip=True)]
    return K.back_window_room(L, win=(700, 120, 440, FL - 120), back=[O.door_frame(700, 120, 440, FL - 120, open_frac=0.9)], subject=subj,
                              sky=("#B8AF98", "#8E8670"), key_k=0.7)


@S("sajjad_turned")
def _(s, L): return prof(s, L, "sajjad", "standing_profile", top=220, bg="door", bg_rect=(126, 60, 900, 1100), sky=("#B8AF98", "#8E8670"),
                         light_xy=(500, 400))


@S("door_light_out")
def _(s, L):
    d = s["duration"]
    return states([_door_strip(L, True), _door_strip(L, False)], [(d * 0.45, d * 0.55, 0, 1)])


# ================================================================== ALL NIGHT, DAWN (din_night, dawn) — S254–S261
@S("alone_all_night")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 700, FL + 6, 600), O.khaki_file(1000, FL - 296, 240, 20)]
    return _din(L, subj, k=0.8)


@S("matchbox")
def _(s, L):
    items = [O.khaki_file(900, 640, 900, 640, ang=-4), P.matchbox_top(1600, 700, ang=16)]
    return td(s, L, items, surface="#2E271F", light_xy=(1133, 300), radius=800)


@S("padma_wind")
def _(s, L):
    water = O.rect(-40, 700, CW + 80, 700, "#0E1318")
    glints = "".join(O.rect(200 + (i * 331) % 1900, 740 + (i * 97) % 400, 60 + (i * 37) % 120, 3, "#46525E") for i in range(40))
    bank_ = O.path("M-40,700 C400,670 900,690 1400,676 C1800,664 2100,680 2306,690 L2306,712 L-40,712 Z", O.INK)
    sc = K.exterior(L, sky=("#121820", "#2A3440"), sky_rect=(0, 0, CW, 700), back=[water, glints, bank_], ground_y=1400,
                    key_xy=(1600, 300), lights=[dict(kind="point", pos=(1600, 300), color="#6E7E90", intensity=0.5, radius=1400)])
    sc["fog"].update(density=0.18, v1=(-30, 0.0), v2=(-18, 1.0))
    return sc


@S("clock_night")
def _(s, L): return _A().clock_close(L, 2, 40, bg_k=0.55)


@S("lamp_dimming")
def _(s, L):
    subj = [fig("shafiqul", "sitting_bowed_profile", 700, FL + 6, 600), O.khaki_file(1000, FL - 296, 240, 20)]
    a = _din(L, subj, k=0.8)
    b = _din(L, subj, k=0.3)
    d = s["duration"]
    return states([a, b], [(d * 0.15, d * 0.9, 0, 1)])


@S("prayer_mat")
def _(s, L):
    subj = [fig("shafiqul", "hands_folded_back", 1133, FL + 60, 700)]
    mat = [O.path(f"M860,{FL + 60} L1410,{FL + 60} L1520,{FL + 260} L760,{FL + 260} Z", "#3B3230")]
    dark = K.back_window_room(L, win=(760, 120, 760, 680), subject=subj, floor_items=mat, sky=("#141A24", "#0E1218"), key_k=0.15,
                              floor_y=FL + 60, sky_k=0.6)
    blue = K.back_window_room(L, win=(760, 120, 760, 680), subject=subj, floor_items=mat, sky=SKY["dawn"], floor_y=FL + 60)
    d = s["duration"]
    return states([dark, blue], [(0.0, d * 0.8, 0, 1)])


@S("head_bowed_dawn")
def _(s, L):
    return K.close_up(L, bg="window", bg_rect=(700, 60, 1600, 1100), sky=SKY["dawn"],
                      subject=[closeup("shafiqul", "head_bowed_back", 1133, h=2800, top=260)], light_xy=(1133, 400))


# ================================================================== THE WEDDING HALL (hall_gate, hall, bank08 echo) — S262–S329
def _crowd(n=7, x0=200, x1=2060, ground=FL + 10, h=560, poses=None, skip=()):
    """two loose rows: a smaller back row and a larger front row, mixed facings, jittered spacing."""
    import random
    rnd = random.Random(n * 31 + int(x0))
    names = ("man_a", "man_b", "woman_a", "man_a", "woman_a", "man_b")
    out = []
    for i in range(n):
        if i in skip:
            continue
        t = (i + rnd.uniform(-0.25, 0.25)) / max(1, n - 1)
        x = x0 + (x1 - x0) * t
        back = i % 2 == 1
        g = ground - (60 if back else 0) + rnd.uniform(-10, 10)
        hh = h * (0.82 if back else 1.0) * rnd.uniform(0.95, 1.05)
        ps = poses[i % len(poses)] if poses else rnd.choice(["standing_profile", "standing_back", "head_bowed_profile", "standing_profile"])
        out.append((back, fig(names[i % len(names)], ps, x, g, hh, rnd.random() < 0.5)))
    return [f for b, f in out if b] + [f for b, f in out if not b]


def _hall(L, subj=(), crowd=(), near=(), mid=(), **kw):
    return hall(L, subject=list(subj), crowd=list(crowd), near=list(near), mid=list(mid), **kw)


def _gate(L, subj=(), crowd=(), near=(), **kw):
    return hall_gate(L, subject=list(subj), crowd=list(crowd), near=list(near), **kw)


@S("hall_exterior")
def _(s, L):
    arch = O.rect(560, 160, 1140, 60, O.INK) + O.rect(560, 160, 60, 760, O.INK) + O.rect(1640, 160, 60, 760, O.INK)
    strings = P.marigold_strings(620, 1640, 220, 520, n=18)
    wall = O.rect(-40, 80, CW + 80, 840, "#D2CEC4")
    dark = O.rect(620, 220, 1020, 700, "#141210")
    return K.exterior(L, sky=("#F0F0EA", "#E4E2DA"), sky_rect=(0, 0, CW, 900), back=[wall, dark, arch], mid=[strings], ground_y=920,
                      ground="#B8B2A6", key_xy=(1133, -300), back_gain=1.0, back_haze=0.02, mid_gain=0.6,
                      layer_opts={"mid": {"drift": (2.0, 0.0)}})


@S("hall_wide")
def _(s, L): return _hall(L, crowd=_crowd(8, ground=FL + 20, h=520))


@S("shafiqul_enters")
def _(s, L):
    subj = [medium("shafiqul", "walking_profile", 1000, h=1500, top=230).replace(O.INK, "#BDB9AE")]
    return _gate(L, subj=subj, marigold=True)


@S("pocket_weight")
def _(s, L):
    torso = closeup("shafiqul", "standing_profile", 900, h=4300, top=-1100).replace(O.INK, "#2A2925")
    bulge = O.rect(980, 640, 220, 300, "#24231F", rx=30)
    hand = ht(1200, 860, s=2.0, ang=-120, sleeve=300)
    return K.close_up(L, bg="dark", subject=[torso, bulge, hand], light_xy=(1500, 100), radius=1100, subject_xy=(1000, 700))


@S("sajjad_pillar", "sajjad_far")
def _(s, L):
    subj = [fig("sajjad", "head_bowed_profile", 1880 + 70, FL + 10, 560, flip=True)]
    return _hall(L, subj=subj, crowd=_crowd(6, x0=300, x1=1600, ground=FL + 40, h=600))


@S("ots_father_sajjad")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 560, h=2800, top=330).replace(O.INK, "#2A2925")]
    subj = [fig("sajjad", "standing_profile", 1650, FL + 10, 560, flip=True)]
    return _hall(L, subj=subj, near=near, stage=False)


@S("sajjad_pillar_profile")
def _(s, L):
    pillar = O.rect(1650, -40, 300, CH + 80, "#2E2A27")
    return prof(s, L, "sajjad", "head_bowed_profile", bg_items=[pillar], x=1300)


@S("hall_hush", "hall_still")
def _(s, L):
    crowd = _crowd(9, ground=FL + 30, h=560, poses=["standing_back", "standing_back", "head_bowed_back"])
    return _hall(L, crowd=crowd)


@S("stage_jahangir")
def _(s, L):
    subj = [fig("jahangir", "pointing_profile", 1000, FL + 6, 700), fig("groom", "standing_profile", 1300, FL - 160, 560, flip=True),
            fig("nusrat_bride", "sitting_bowed_profile", 1500, FL - 160, 440, flip=True)]
    return _hall(L, subj=subj, crowd=_crowd(4, x0=200, x1=640, ground=FL + 40, h=600))


@S("groom_elbow", "groom_pulled", "groom_steps")
def _(s, L):
    subj = [medium("groom", "standing_profile", 1400, h=1450, top=240, flip=True), medium("jahangir", "pointing_profile", 760, h=1550, top=180)]
    return mid_shot(s, L, subj, light_xy=(1133, 0), bg_items=[O.rect(-40, 760, CW + 80, 600, "#3A2F2A")])


@S("letter_raised")
def _(s, L):
    letter = O.folded_letter(1133, 300, 360, 200, ang=-8)
    hand = fi(1133, 420, s=2.2, ang=95, auto=False)
    return mid_shot(s, L, [hand], props=[letter], light_xy=(1133, -100))


@S("jahangir_shout", "jahangir_sneer", "jahangir_challenge", "jahangir_final")
def _(s, L): return prof(s, L, "jahangir", "standing_profile", top=180 if s["setup"] != "jahangir_sneer" else 240)


@S("bride_still", "bride_far")
def _(s, L):
    if s["setup"] == "bride_far":
        subj = [fig("nusrat_bride", "standing_profile", 1133, 830, 420, flip=True)]
    else:
        subj = [medium("nusrat_bride", "standing_profile", 1133, h=1500, top=300, flip=True)]
    stage = O.rect(-40, 820, CW + 80, 500, "#3A2F2A") + O.path("M500,900 Q1133,-200 1760,900 Z", "#463631")
    return mid_shot(s, L, subj, bg_items=[stage], light_xy=(1133, 0))


@S("mother_reaches")
def _(s, L):
    subj = [fig("mother", "walking_profile", 900, FL + 10, 560), fig("jahangir", "standing_profile", 1300, FL + 6, 700, flip=True)]
    return _hall(L, subj=subj, crowd=_crowd(3, x0=1700, x1=2100, ground=FL + 40, h=600))


@S("mother_hands")
def _(s, L):
    return mid_shot(s, L, [medium("mother", "hands_folded_profile", 1133, h=1900, top=60)], light_xy=(1500, 0))


@S("groom_looks", "groom_firm")
def _(s, L): return prof(s, L, "groom", "standing_profile", flip=s["setup"] == "groom_firm")


@S("procession")
def _(s, L):
    subj = [fig("jahangir", "walking_profile", 1300, FL + 6, 700), fig("groom", "walking_profile", 1050, FL + 6, 640)]
    return _hall(L, subj=subj, crowd=crowd_row([300, 500, 700, 860], FL + 10, 600, poses=["walking_profile"], flip=[False]), door=True)


@S("secretary_whisper")
def _(s, L):
    subj = [medium("man_a", "standing_profile", 900, h=1500, top=220), medium("man_b", "head_bowed_profile", 1250, h=1500, top=260, flip=True)]
    return mid_shot(s, L, subj, light_xy=(1133, 0))


@S("shafiqul_hears", "breath")
def _(s, L): return prof(s, L, "shafiqul", "standing_profile")


@S("near_gate")
def _(s, L):
    subj = [fig("jahangir", "walking_profile", 1300, FL + 6, 600), fig("groom", "walking_profile", 1050, FL + 6, 560)]
    return _gate(L, subj=subj, crowd=crowd_row([300, 520, 1800, 2000], FL + 40, 640, poses=["standing_back"]))


@S("mother_floor")
def _(s, L):
    subj = [fig("mother", "sitting_bowed_profile", 1133, FL + 6, 420)]
    return _hall(L, subj=subj, crowd=_crowd(5, x0=300, x1=1900, ground=FL + 60, h=640, skip=(2,)))


@S("pillar_bow")
def _(s, L): return _hall(L, subj=[fig("sajjad", "head_bowed_profile", 1700, FL + 60, 720, flip=True)], stage=False)


@S("block_gate")
def _(s, L):
    subj = [fig("shafiqul", "standing_back", 1133, FL + 10, 640), fig("jahangir", "walking_profile", 1700, FL + 60, 820, flip=True)]
    return _gate(L, subj=subj)


@S("jahangir_halts", "jahangir_disbelief")
def _(s, L):
    return mid_shot(s, L, [medium("jahangir", "standing_profile", 1250, h=1550, top=200, flip=True)], bg="door", bg_rect=(126, 60, 900, 1000))


@S("ots_jahangir_gate", "ots_jahangir_listens", "ots_confess")
def _(s, L):
    near = [closeup("jahangir", "standing_back", 1700, h=2900, top=280)]
    subj = [fig("shafiqul", "standing_profile", 1000, FL + 10, 640)]
    if s["setup"] == "ots_jahangir_listens":
        near = [closeup("shafiqul", "standing_back", 560, h=2800, top=330)]
        subj = [fig("jahangir", "standing_profile", 1300, FL + 10, 700, flip=True)]
        return _hall(L, subj=subj, near=near, stage=False)
    return _gate(L, subj=subj, near=near)


@S("file_from_pocket")
def _(s, L):
    torso = closeup("shafiqul", "standing_profile", 900, h=4300, top=-1100).replace(O.INK, "#2A2925")
    f = O.khaki_file(1250, 700, 340, 220, ang=-20)
    hand = fi(1420, 780, s=2.0, ang=60, auto=False)
    return K.close_up(L, bg="door", bg_rect=(1500, 60, 2160, 1100), subject=[torso], props=[f], front=[hand], light_xy=(1800, 400),
                      subject_xy=(1000, 700))


@S("steady_hand")
def _(s, L):
    f = O.khaki_file(1133, 520, 420, 280, ang=-4)
    hand = fi(1133, 700, s=2.0, ang=90, auto=False)
    near = [closeup("jahangir", "standing_profile", 1900, h=3000, top=200, flip=True)]
    return K.close_up(L, bg="door", bg_rect=(300, 60, 1500, 1100), subject=[hand], props=[f], near=near, light_xy=(900, 400))


@S("hall_eyes")
def _(s, L):
    return _hall(L, crowd=_crowd(10, ground=FL + 30, h=580, poses=["standing_back", "standing_profile", "standing_back"]), stage=False)


@S("sajjad_straightens")
def _(s, L):
    subj = [fig("sajjad", "standing_profile", 1950, FL + 10, 600, flip=True), fig("man_a", "walking_profile", 1500, FL + 10, 560)]
    return _hall(L, subj=subj, stage=False)


@S("confess_1", "bowed_hall")
def _(s, L):
    pose = "head_bowed_profile" if s["setup"] == "bowed_hall" else "standing_profile"
    return mid_shot(s, L, [medium("shafiqul", pose, 900, h=1550, top=190).replace(O.INK, "#2A2925")], bg="door", bg_rect=(1100, 60, 2160, 1000),
                    light_xy=(1700, 400))


@S("reveal_confession")
def _(s, L):
    subj = [fig("shafiqul", "standing_back", 1133, FL + 10, 520)]
    near = crowd_row([260, 470, 1830, 2040], FL + 360, 1000, poses=["standing_back"])
    return _gate(L, subj=subj, near=near, marigold=True)


@S("secretary_aghast")
def _(s, L):
    return mid_shot(s, L, [medium("man_a", "hands_folded_profile", 1133, h=1550, top=260)], light_xy=(1500, 0))


@S("bank_zuhr_echo")
def _(s, L): return bank(L)


@S("drawer_echo")
def _(s, L): return SETUPS["drawer_opened"](s, L)


@S("voucher_handover")
def _(s, L):
    v = O.path("M960,560 L1300,548 L1310,720 L970,730 Z", "#B8B4C2")
    hands = [hp(1600, 640, s=2.2, ang=4, sleeve=600), _hand_from_right(660, 650, 2.2, 0, 600)]
    return K.close_up(L, bg="door", bg_rect=(120, 40, 2140, 600), mid=[v], subject=hands, light_xy=(1133, 200))


@S("seal_handover")
def _(s, L):
    seal = f'<g transform="rotate(90 1133 560)">{O.rubber_seal(1133, 680, 320)}</g>'
    palm = ht(760, 680, s=2.2, ang=10, sleeve=500)
    giver = fi(1600, 560, s=2.0, ang=180, sleeve=500)
    return K.close_up(L, bg="door", bg_rect=(120, 40, 2140, 500), subject=[palm, seal, giver], light_xy=(1133, 200))


@S("jahangir_examines", "jahangir_doubt")
def _(s, L):
    v = O.path("M820,420 L1060,400 L1080,640 L840,660 Z", "#B8B4C2")
    head = closeup("jahangir", "standing_profile", 1450, h=2800, top=240, flip=True)
    hand = ht(900, 700, s=1.8, ang=-80, sleeve=400)
    return K.close_up(L, bg="door", bg_rect=(126, 60, 960, 1100), subject=[head, v, hand], light_xy=(500, 400), subject_xy=(1300, 600))


@S("hand_to_pocket")
def _(s, L):
    torso = closeup("shafiqul", "standing_profile", 800, h=4200, top=-900).replace(O.INK, "#2A2925")
    pen = P.pen_top(1150, 560, 200, ang=-70, capped=True)
    hand = ht(1180, 660, s=2.0, ang=-100, sleeve=300)
    return K.close_up(L, bg="door", bg_rect=(1500, 60, 2160, 1100), subject=[torso, pen, hand], light_xy=(1800, 400), subject_xy=(1000, 700))


@S("red_card_back")
def _(s, L):
    card = P.card_top(1133, 600, 1000, 680, ang=-3, back=True, figure=True)
    hand = [P.pen_top(1300, 640, 280, ang=-146, capped=False), ht(1560, 800, s=1.3, ang=34, sleeve=420, auto=False)]
    return td(s, L, [card], hand, surface="#2A2622", light="pool", light_xy=(1133, -100), radius=1300)


@S("tick_on_card")
def _(s, L):
    card = P.card_top(1500, 300, 2200, 1500, ang=-3, back=True, figure=False, tick=False)
    tick = O.tick_mark(800, 740, 60, "#3B56A0")
    return td(s, L, [card, tick], surface="#2A2622", light="pool", light_xy=(800, 300), radius=900)


@S("card_handed")
def _(s, L):
    card = O.path("M960,560 L1300,548 L1310,720 L970,730 Z", O.SINDOOR)
    hands = [hp(1600, 640, s=2.2, ang=4, sleeve=600), _hand_from_right(660, 650, 2.2, 0, 600)]
    return K.close_up(L, bg="door", bg_rect=(120, 40, 2140, 600), mid=[card], subject=hands, light_xy=(1133, 200))


@S("compare")
def _(s, L):
    card = P.card_top(820, 600, 760, 520, ang=-4, back=True, tick=True)
    v = P.paper_top(1500, 600, 700, 520, ang=3, lines=5, tick=True, header=False, fill="#B8B4C2", line="#7D7896", seed=5)
    hands = [ht(240, 820, s=1.6, ang=-20, sleeve=400), ht(2050, 820, s=1.6, ang=-160, sleeve=400)]
    return td(s, L, [card, v], hands, surface="#24211E", light="pool", light_xy=(1133, -100), radius=1300)


@S("evidence_pocketed")
def _(s, L):
    torso = closeup("jahangir", "standing_profile", 1500, h=4300, top=-900, flip=True)
    v = O.path("M960,520 L1120,500 L1130,640 L970,660 Z", "#B8B4C2")
    hand = ht(1000, 760, s=2.0, ang=-80, sleeve=300)
    return K.close_up(L, bg="door", bg_rect=(126, 60, 900, 1100), subject=[torso, v, hand], light_xy=(500, 400), subject_xy=(1300, 600))


@S("close_whisper")
def _(s, L):
    subj = [closeup("shafiqul", "head_bowed_profile", 760, h=2600, top=320).replace(O.INK, "#2A2925"),
            closeup("jahangir", "standing_profile", 1550, h=2800, top=200, flip=True)]
    return K.close_up(L, bg="door", bg_rect=(900, 60, 1400, 1100), subject=subj, light_xy=(1133, 400), subject_xy=(1133, 600))


@S("stage_resume")
def _(s, L):
    subj = [fig("mother", "standing_profile", 1300, FL - 160, 480), fig("nusrat_bride", "sitting_profile", 1500, FL - 160, 440, flip=True)]
    return _hall(L, subj=subj, crowd=_crowd(6, x0=200, x1=2050, ground=FL + 60, h=620, skip=(2, 3)))


@S("ots_to_stage")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 560, h=2800, top=330).replace(O.INK, "#2A2925")]
    subj = [fig("nusrat_bride", "sitting_profile", 1400, FL - 160, 440, flip=True)]
    return _hall(L, subj=subj, near=near)


@S("bride_profile", "bride_turns")
def _(s, L):
    return prof(s, L, "nusrat_bride", "sitting_profile" if s["setup"] == "bride_profile" else "sitting_bowed_profile", h=2800, top=260,
                flip=s["setup"] == "bride_profile")


@S("shafiqul_turns")
def _(s, L):
    return _hall(L, subj=[medium("shafiqul", "standing_back", 1133, h=1500, top=260).replace(O.INK, "#2A2925")], stage=True)


@S("aisle_opens", "aisle_empty")
def _(s, L):
    left = crowd_row([200, 430, 640], FL + 80, 680, poses=["standing_profile"], flip=[False])
    right = crowd_row([1620, 1830, 2060], FL + 80, 680, poses=["standing_profile"], flip=[True])
    if s["setup"] == "aisle_opens":
        left = crowd_row([260, 500, 720], FL + 80, 680, poses=["standing_profile"], flip=[False])
        right = crowd_row([1560, 1780, 2000], FL + 80, 680, poses=["standing_profile"], flip=[True])
    subj = [fig("shafiqul", "walking_profile" if s["setup"] == "aisle_empty" else "standing_back", 1133, FL + 10, 520)]
    return _gate(L, subj=subj, crowd=left + right)


@S("secretary_turns")
def _(s, L):
    return mid_shot(s, L, [medium("man_a", "head_bowed_profile", 1133, h=1550, top=260, flip=True)], light_xy=(1133, 0))


# ================================================================== THE STREET (street) — S330–S342
def _street(L, subj=(), lamps_on=3, **kw):
    return street(L, subject=list(subj), lamps_on=lamps_on, **kw)


@S("gate_sajjad")
def _(s, L):
    subj = [fig("sajjad", "standing_profile", 1133, 1180, 860, flip=True)]
    return _street(L, subj, lamps_on=0)


@S("father_son")
def _(s, L):
    subj = [medium("shafiqul", "standing_profile", 760, h=1500, top=220).replace(O.INK, "#2A2925"),
            medium("sajjad", "standing_profile", 1500, h=1520, top=210, flip=True)]
    return K.exterior(L, sky=("#2C3542", "#6C6A6A"), sky_rect=(0, 0, CW, 900), far=[P.skyline(-40, CW + 40, 880, seed=12, hmin=60, hmax=240)],
                      subject=subj, ground_y=900, key_xy=(1133, 0),
                      lights=[dict(kind="point", pos=(1133, 100), color="#7A8492", intensity=0.7, radius=1200)])


@S("sajjad_no_abbu", "sajjad_last")
def _(s, L):
    return prof(s, L, "sajjad", "head_bowed_profile" if s["setup"] == "sajjad_last" else "standing_profile",
                bg="window", bg_rect=(126, 60, 1000, 900), sky=("#3A4250", "#7A7672"), light_xy=(500, 300))


@S("keys_handover")
def _(s, L):
    keys = P.keys_top(1133, 520, s=1.6, ang=20)
    palm = fi(1133, 760, s=2.2)
    giver = fi(1400, 320, s=1.9, ang=200, sleeve=600)
    return K.close_up(L, bg="window", bg_rect=(-40, -40, CW + 40, 700), sky=("#3A4250", "#7A7672"), mid=[keys], subject=[palm, giver],
                      light_xy=(1133, 200))


@S("fist_keys")
def _(s, L):
    hand = fi(1133, 600, s=3.0, ang=-90, sleeve=800)
    ring = O.rect(1080, 820, 18, 80, "#7C848C")
    return K.close_up(L, bg="window", bg_rect=(-40, -40, CW + 40, 600), sky=("#3A4250", "#7A7672"), subject=[hand, ring], light_xy=(1133, 200))


@S("sajjad_glance")
def _(s, L):
    near = [closeup("shafiqul", "standing_back", 640, h=2800, top=330).replace(O.INK, "#2A2925")]
    subj = [medium("sajjad", "head_bowed_profile", 1500, h=1450, top=260, flip=True)]
    return K.close_up(L, bg="window", bg_rect=(900, 60, 2160, 900), sky=("#3A4250", "#7A7672"), subject=subj, near=near, light_xy=(1600, 300))


@S("sajjad_leaves")
def _(s, L):
    crowd = crowd_row([700, 860, 1000, 1180, 1340, 1500], 1010, 360, poses=["walking_profile", "standing_back"])
    subj = [fig("sajjad", "walking_profile", 1100, 1030, 400)]
    return _street(L, subj, lamps_on=0, crowd=crowd)


@S("hall_dusk")
def _(s, L):
    arch = O.rect(660, 160, 940, 60, O.INK) + O.rect(660, 160, 60, 760, O.INK) + O.rect(1540, 160, 60, 760, O.INK)
    strings = P.marigold_strings(720, 1540, 220, 480, n=16, fill="#1A140E")
    wall = O.rect(-40, 80, CW + 80, 840, "#1E1F22")
    door = O.rect(720, 220, 820, 700, "#fff")
    wire, bulbs = P.string_lights(-40, CW + 40, 120, sag=60, n=40, seed=3)
    glows = [(door, "#D7A55A", 1.3)] + [(svg, col, 3.0) for col, svg in bulbs.items()]
    return K.exterior(L, sky=("#2C3542", "#5C5E66"), sky_rect=(0, 0, CW, 90), back=[wall, wire], mid=[arch, strings], glows=glows,
                      ground_y=920, key_xy=(1133, 600), lights=[dict(kind="point", pos=(1133, 600), color="#D7A55A", intensity=0.9, radius=800)])


@S("sodium_lamps")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 1133, 1000, 460).replace(O.INK, "#2A2925")]
    sts = [_street(L, subj, lamps_on=k) for k in range(5)]
    d = s["duration"]
    sch = [(d * (0.15 + 0.18 * k), d * (0.15 + 0.18 * k) + 0.25, k, k + 1) for k in range(4)]
    return states(sts, sch)


@S("empty_pocket")
def _(s, L):
    torso = closeup("shafiqul", "standing_profile", 900, h=4300, top=-1100).replace(O.INK, "#2A2925")
    hand = ht(1180, 820, s=2.0, ang=-110, sleeve=300)
    return K.close_up(L, bg="dark", subject=[torso, hand], light_xy=(1500, 0), radius=1000, subject_xy=(1000, 700))


@S("road_ahead")
def _(s, L):
    subj = [fig("shafiqul", "walking_profile", 1133, 990, 320).replace(O.INK, "#2A2925")]
    return _street(L, subj, lamps_on=4)


@S("road_empty_hold")
def _(s, L):
    sc = _street(L, [], lamps_on=4)
    sc["fog"].update(density=0.16, low=0.35)
    return sc
