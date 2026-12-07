"""One builder per shot setup (Step 6). build(shot) -> scene dict, or {"states": [...], "schedule": [...]}.

Builders get (s, L): s = the shot entry from shot_list.json, L = the look of its location preset.
Coordinates are canvas pixels (2266x1274); the frame is x 173..2093, y 97..1177 and the caption
strip is y > 875. Characters: fig/medium/closeup(name, pose, x, ...); flip=True faces left.
"""
import kits as K
import objects as O
import props as P
from kits import fig, CW, CH
from locs import (living, veranda, bedroom, gate, bank, habib_room, dining, lane, hall, crowd_row, hall_gate, street,
                  rooftops, medium, closeup, FL)
import setups_b

SETUPS = {}


def S(name):
    def deco(f):
        SETUPS[name] = f
        return f
    return deco


def build(shot):
    L = K.look_for(shot)
    f = SETUPS.get(shot["setup"]) or setups_b.SETUPS.get(shot["setup"])
    if f is None:
        raise KeyError(f"no builder for setup {shot['setup']} ({shot['id']})")
    return f(shot, L)


def states(scenes, schedule):
    return {"states": scenes, "schedule": schedule}


# ================================================================== shared mini-builders
def letter_low(L, hand=True, tick_y=0):
    """low, flat angle across the glass table: the folded letter lies on the glass, the finger lands on it;
    the photo (with its empty chair) and the clock soft behind."""
    table = O.rect(-40, 760, CW + 80, 30, "#1D2630") + O.rect(-40, 790, CW + 80, 5, "#7A8792") + O.rect(-40, 795, CW + 80, 500, "#07090C")
    letter = O.path("M860,752 L1420,742 L1500,768 L900,782 Z", O.PAPER) + O.path("M900,782 L1500,768 L1505,772 L905,786 Z", "#A99F8A")
    refl = O.path("M900,792 L1500,778 L1480,812 L930,820 Z", "#3A3F44")
    subj = [O.hand_point(1290, 690, s=2.0, ang=-28, sleeve=520)] if hand else []
    return living(L, subject=subj, mid=[table, refl, letter], photo=(560, 260, 300, 190), clock=(4, 0), fan=False,
                  patch_quad=((420, 160), (1100, 120), (1060, 700), (360, 740)), shadow=(-60, 40) if hand else None,
                  layer_opts={"back": {"blur": 3.0}}, cone=False)


def letter_top(L, dy=0, hand=True, tap=False):
    cx, cy = 1180, 520 + dy
    letter = P.paper_top(cx, cy, 600, 380, ang=-11, lines=4, fold=True, seal=True, sign=True, seed=4)
    hands = [O.hand_top(1600 if not tap else 1580, 420 + dy, s=1.45, ang=-23, sleeve=520)] if hand else []
    return K.top_down(L, surface="#121820", items=[letter], hands=hands,
                      patch_quad=[(560, 60 + dy), (1240, -40 + dy), (1720, 900 + dy), (980, 1010 + dy)])


def profile_close(L, name, pose="standing_profile", x=760, flip=False, bg="window", h=2900, top=210, **kw):
    return K.close_up(L, bg=bg, subject=[closeup(name, pose, x, h=h, top=top, flip=flip)], **kw)


def clock_close(L, hour, minute, bg_k=1.0):
    items = [O.wall_clock(1133, 520, 300, hour=hour, minute=minute)]
    return K.close_up(L, bg="patch", subject=[], bg_items=items, light_xy=(1700, 300),
                      patch_quad=[(700, 120), (1700, 60), (1620, 1000), (620, 1060)], fog_density=0.05, key_k=L["k"] * bg_k)


def hands_close(L, items, light_xy=(1600, 200), bg="dark", **kw):
    return K.close_up(L, bg=bg, subject=items, light_xy=light_xy, **kw)


# ================================================================== OPENING (Tuesday, 4 pm) — S001–S007
@S("hook_letter")
def _(s, L): return letter_top(L)          # the approved style-test hook framing (top-down on the glass table)


@S("liv_clock")
def _(s, L): return clock_close(L, 4, 0)


@S("liv_ots_jahangir")
def _(s, L):
    near = [medium("shafiqul", "seated_back", 520, h=1500, top=330)]
    subj = [fig("jahangir", "sitting_profile", 1420, FL + 6, 640, flip=True), P.chair(1430, FL + 6, 3.4, flip=True)]
    return living(L, subject=subj, near=near, table=True, photo=(560, 280, 250, 160), shadow=(-150, -10))


@S("liv_letter_top")
def _(s, L): return letter_top(L)


@S("liv_two_seated")
def _(s, L):
    subj = [fig("jahangir", "sitting_forward_profile", 1360, FL + 6, 640, flip=True), P.chair(1380, FL + 6, 3.4, flip=True),
            fig("shafiqul", "sitting_bowed_profile", 520, FL + 6, 600), P.chair(470, FL + 6, 3.3)]
    return living(L, subject=subj, table=True, photo=(300, 280, 220, 140), shadow=(-150, -10))


@S("jahangir_profile")
def _(s, L): return profile_close(L, "jahangir", x=640, bg="window", bg_rect=(1250, 100, 2150, 1080))


@S("liv_fists")
def _(s, L): return fists_scene(L)


def fists_scene(L):
    table_under = K.poly_mask([(-40, -40), (CW + 40, -40), (CW + 40, 330), (-40, 360)])
    glass_edge = K.poly_mask([(-40, 355), (CW + 40, 325), (CW + 40, 338), (-40, 369)])
    knees = [O.path("M300,1300 C420,860 760,700 1000,690 C1180,690 1300,720 1360,760 L1440,1300 Z", O.CLOTH),
             O.path("M1180,1300 C1240,860 1520,740 1760,730 C1950,730 2060,760 2120,800 L2200,1300 Z", O.CLOTH)]
    fists = [O.fist(1020, 690, s=2.6, ang=-8), O.fist(1790, 735, s=2.5, ang=-4)]
    layers = [dict(name="back", parallax=0.2, items=[O.rect(-40, -40, CW + 80, CH + 80, "#101318")], light_gain=0.3, haze=0.3),
              dict(name="knees", parallax=0.8, items=knees, light_gain=0.55),
              dict(name="subject", parallax=1.0, items=fists, light_gain=0.05, rim=dict(dir=(-0.2, -1), strength=1.4, color=L["key"])),
              K.raster_layer("table", 1.4, "#0A0D12", table_under, light_gain=0.05),
              K.raster_layer("edge", 1.4, "#8D9AA6", glass_edge, light_gain=1.0)]
    sc = K.finish_scene(L, layers, [dict(kind="point", pos=(700, 340), color=L["key"], intensity=1.25, radius=700)])
    sc["fog"] = K.fog_cfg(L, density=0.08, scale=240, low=0.0)
    return sc


# ================================================================== WHO HE IS (Friday light) — S008–S010
@S("shafiqul_portrait")
def _(s, L):
    return K.back_window_room(L, win=(1180, 170, 520, 640), subject=[medium("shafiqul", "standing_back", 1240, h=1500, top=260)],
                              sky=("#D8DEE2", "#AEBAC3"), floor_y=FL)


@S("salish_circle")
def _(s, L):
    seated = []
    for i, x in enumerate([360, 620, 1600, 1860]):
        nm = ["man_a", "man_b", "man_a", "man_b"][i]
        seated.append(fig(nm, "sitting_profile", x, FL - 40 + (i % 2) * 20, 470, flip=i >= 2))
        seated.append(P.chair(x - (50 if i < 2 else -50), FL - 40 + (i % 2) * 20, 2.6, flip=i >= 2))
    centre = [fig("shafiqul", "sitting_profile", 1080, FL - 60, 520), P.chair(1030, FL - 60, 2.8)]
    sc = K.exterior(L, sky=("#5A6876", "#B5BEC4"), sky_rect=(0, 0, CW, FL), far=[P.skyline(-40, CW + 40, 600, seed=5, hmin=60, hmax=220)],
                    back=[P.mango_branch(-60, 90, 1.6, 4), P.mango_branch(1500, 60, 1.5, 6)], mid=seated, subject=centre,
                    ground_y=FL - 30, ground="#2A2622", key_xy=(1133, -100))
    return sc


@S("sajjad_landing")
def _(s, L):
    subj = [medium("sajjad", "standing_profile", 1000, h=1450, top=230)]
    return K.back_window_room(L, win=(1300, 160, 420, 700), subject=subj, back=[P.stairs(200, FL, 8, 70, 100, fill="#1A1C20")],
                              sky=("#D8DEE2", "#AEBAC3"))


# ================================================================== THE CRIME, 2008 (memory) — S011–S014
@S("bank_wide")
def _(s, L): return bank(L)


@S("cash_bundles")
def _(s, L):
    items = [O.rect(500, 300, 1300, 700, "#3B4046")] + [P.money_top(800 + (i % 3) * 330, 450 + (i // 3) * 210, 300, 150, ang=(i * 7) % 9 - 4, n=2) for i in range(6)]
    return K.top_down(L, surface="#15191E", items=items, light="pool", light_xy=(1133, 300), radius=900)


@S("bank_drawer_slide")
def _(s, L):
    desk_front = O.rect(-40, 560, CW + 80, 800, "#2B211B") + O.rect(-40, 540, CW + 80, 26, "#3A3027")
    drawer = O.rect(600, 640, 1100, 300, "#241B16") + O.rect(620, 650, 1060, 40, "#0C0A09")
    paper = O.path("M760,640 L1500,630 L1520,660 L780,672 Z", O.PAPER)
    hand = [O.hand_point(1600, 600, s=2.2, ang=8, sleeve=600)]
    return K.close_up(L, bg="dark", bg_items=[desk_front, drawer], mid=[paper], subject=hand, light_xy=(1133, 0), radius=900)


@S("bank_chair_dark")
def _(s, L):
    on = bank(L, mid=[], seal=False)
    off = bank(L, mid=[], seal=False, fade=0.08)
    d = s["duration"]
    return states([on, off], [(d * 0.45, d * 0.8, 0, 1)])


# ================================================================== THE CARD, THE FORGED FIX — S015–S016
@S("card_red")
def _(s, L):
    return K.top_down(L, surface="#1E1712", items=[P.card_top(1133, 560, 640, 440, ang=-8)], light="pool", light_xy=(1500, 100), radius=800)


@S("letter_fold")
def _(s, L):
    paper = P.paper_top(1133, 560, 520, 700, ang=4, lines=0, header=False, fold=False)
    folds = O.rect(873, 560 - 117, 520, 3, "#A99F8A") + O.rect(873, 560 + 117, 520, 3, "#A99F8A")
    hands = [O.hand_top(1500, 420, s=1.8, ang=-170, sleeve=400), O.hand_top(760, 700, s=1.8, ang=8, sleeve=400)]
    fix, glow = P.pendant(1600, 40, cord=100, w=180)
    return K.top_down(L, surface="#16130F", items=[paper, folds], hands=hands, light="pool", light_xy=(1600, 140), radius=900)


# ================================================================== JAHANGIR IN THE ROOM — S017–S020
@S("liv_wide_seated")
def _(s, L):
    subj = [fig("jahangir", "sitting_profile", 1360, FL + 6, 640, flip=True), fig("shafiqul", "sitting_bowed_profile", 520, FL + 6, 560),
            P.chair(470, FL + 6, 3.0)]
    return living(L, subject=subj, sofa=False, table=True, mid=[O.sofa(1180, FL + 4, 480, 250)], photo=(300, 280, 220, 140),
                  shadow=(-150, -10))


@S("letter_in_hand")
def _(s, L):
    knee = O.path("M300,1300 C500,900 900,760 1300,740 C1600,740 1900,800 2300,900 L2300,1300 Z", "#2A2D31")
    letter = O.path("M980,690 L1380,668 L1400,780 L1000,800 Z", O.PAPER) + O.rect(990, 735, 400, 4, "#A99F8A")
    hand = [O.hand_point(1460, 700, s=1.9, ang=-4, sleeve=700)]
    return K.close_up(L, bg="patch", bg_items=[knee], mid=[letter], subject=hand, light_xy=(1800, 200),
                      patch_quad=[(600, 300), (1700, 200), (1700, 1100), (500, 1200)])


@S("ots_to_photo")
def _(s, L):
    near = [closeup("jahangir", "standing_back", 1650, h=2600, top=260)]
    return living(L, near=near, photo=(520, 300, 300, 190), clock=(4, 6), fan=False,
                  patch_quad=((380, 170), (1080, 130), (1000, 760), (320, 800)))


@S("photo_empty_chair")
def _(s, L): return photo_close(L, focus="chair")


def photo_close(L, focus="full", finger=False, date=True):
    """the framed 2008 photo filling the frame (with the gold date strip under it)."""
    if focus == "full":
        x, y, w, h = 560, 230, 1140, 720
    elif focus == "pair":
        x, y, w, h = 120, 60, 2100, 1330
    elif focus == "chair":
        x, y, w, h = -1300, -300, 3200, 2000
    elif focus == "date":
        x, y, w, h = -60, -900, 2400, 1520
    items = [O.framed_photo(x, y, w, h, gold=date)]
    subj = [O.hand_point(x + w * 0.70 + 330, y + h * 1.085 + 10, s=1.6, ang=-6, sleeve=500)] if finger else []
    sc = K.close_up(L, bg="patch", bg_items=items, subject=subj, light_xy=(1900, 200),
                    patch_quad=[(200, 40), (2000, -20), (1960, 1100), (160, 1180)], fog_density=0.05)
    for Ly in sc["layers"]:
        if Ly["name"] == "bgitems":
            Ly.update(light_gain=2.4, haze=0.0)
    return sc


# ================================================================== FRIDAY MORNING, THE VERANDA — S021–S033
@S("ver_dawn")
def _(s, L): return veranda(L, mid=[P.cane_chair(1000, FL + 4, 300)], floor_y=FL)


@S("mango_dew")
def _(s, L):
    leaves = [P.mango_branch(-60, 360, 1.7, 9, fill="#1E2A25"), P.mango_branch(420, 180, 1.3, 8, fill="#16201C")]
    drop = O.path("M1500,640 C1490,660 1492,680 1500,684 C1508,680 1510,660 1500,640 Z", "#B9C6CC")
    return K.exterior(L, sky=("#5E6B76", "#9AA6AE"), sky_rect=(0, 0, CW, CH), back=leaves, mid=[drop], ground_y=CH + 10,
                      key_xy=(1800, 100), back_gain=0.25, back_haze=0.05, layer_opts={"back": {"blur": 2.0}}, fog_density=0.08)


@S("ver_wide")
def _(s, L):
    subj = [fig("shafiqul", "sitting_profile", 980, FL + 4, 600), P.cane_chair(940, FL + 4, 300)]
    return veranda(L, subject=subj)


@S("ver_hand_pen")
def _(s, L):
    ledger = O.path("M300,900 L1900,820 L2100,1300 L200,1300 Z", "#BDB49D") + O.path("M1100,860 L1130,858 L1160,1300 L1120,1300 Z", "#8C8270")
    hand = [O.hand_point(1380, 760, s=2.1, ang=-14, sleeve=700), O.rect(980, 820, 380, 14, "#2C3E70", extra='transform="rotate(-14 1170 826)"')]
    return K.close_up(L, bg="window", bg_rect=(160, 60, 2100, 640), sky=("#D8DEE2", "#B4C0C8"), mid=[ledger], subject=hand,
                      light_xy=(1133, 300))


@S("ledger_tick")
def _(s, L):
    hand = [P.pen_top(1545, 800, 280, ang=-146, capped=False), O.hand_top(1800, 925, s=1.2, ang=34, sleeve=420)]
    items = [P.ledger_top(1133, 520, 1300, 820, ang=-4, ticks=3), O.tick_mark(1418, 712, 34, P.BLUE_INK)]
    return K.top_down(L, surface="#2A241E", items=items, hands=hand,
                      patch_quad=[(300, -100), (1300, -160), (1900, 1200), (700, 1300)], patch_k=1.0, key_k=0.9)


def hands_ok(h): return h


@S("ver_sajjad_door")
def _(s, L):
    subj = [medium("sajjad", "standing_profile", 900, h=1450, top=220, flip=False)]
    return K.back_window_room(L, win=(1140, 140, 520, 760), subject=subj, sky=("#E0E5E8", "#B8C3CA"),
                              back=[O.door_frame(1140, 140, 520, 760, open_frac=1.0)], floor_y=FL + 60)


@S("tea_steam")
def _(s, L):
    cup = P.cup_saucer(1133, 760, 2.6)
    sc = K.close_up(L, bg="window", bg_rect=(200, 80, 2050, 620), sky=("#DCE2E5", "#B9C4CB"), subject=[cup], light_xy=(1133, 300))
    sc["steam"] = dict(poly=[(1000, 520), (1260, 520), (1320, 60), (940, 60)], density=0.35, k=0.9, rise=60, color="#C9D0D4")
    return sc


@S("ots_ledger")
def _(s, L):
    near = [closeup("sajjad", "standing_back", 1700, h=2700, top=-60)]
    return _ots_ledger(L, near, P.ledger_top(1000, 760, 900, 520, ang=-6, ticks=4))


def _ots_ledger(L, near, ledger):
    sc = K.top_down(L, surface="#24201B", items=[ledger], hands=[], patch_quad=[(300, 200), (1300, 150), (1500, 1300), (300, 1300)])
    sc["layers"].append(dict(name="near", parallax=1.6, items=near, light_gain=0.0, blur=2.0))
    return sc


@S("pen_cap")
def _(s, L):
    hands = [O.hand_top(1500, 560, s=2.2, ang=-178, sleeve=500), O.hand_top(760, 600, s=2.2, ang=4, sleeve=500)]
    return K.top_down(L, surface="#2A241E", items=[P.pen_top(1133, 580, 520, ang=2, capped=True)], hands=hands,
                      patch_quad=[(300, 0), (1300, -60), (1800, 1200), (700, 1300)])


@S("ver_two_seated")
def _(s, L):
    subj = [fig("shafiqul", "sitting_profile", 700, FL + 4, 600), P.cane_chair(660, FL + 4, 300),
            fig("sajjad", "sitting_profile", 1500, FL + 4, 620, flip=True), P.chair(1540, FL + 6, 3.3, flip=True)]
    return veranda(L, subject=subj, mid=[P.cup_saucer(1100, FL - 200, 0.9) + O.rect(980, FL - 200, 260, 200, "#1A1C1F")])


@S("almirah_day")
def _(s, L): return bedroom(L, almirah_x=880, bed=False, patch_quad=((700, 160), (1300, 120), (1300, 860), (640, 880)))


@S("ver_father_profile")
def _(s, L): return profile_close(L, "shafiqul", "head_bowed_profile", x=820, bg="window", bg_rect=(1200, 80, 2150, 1000),
                                  sky=("#DCE2E5", "#B9C4CB"))


@S("ver_sajjad_profile")
def _(s, L): return profile_close(L, "sajjad", "standing_profile", x=1250, flip=True, bg="window", bg_rect=(160, 80, 1050, 1000),
                                  sky=("#DCE2E5", "#B9C4CB"), light_xy=(500, 400), subject_xy=(1300, 560))


# ================================================================== THE PHOTO ON THE WALL — S034–S038
@S("clock_nine")
def _(s, L): return clock_close(L, 9, 0)


@S("sajjad_at_photo")
def _(s, L):
    near = [medium("sajjad", "standing_back", 1350, h=1500, top=300)]
    return living(L, near=near, photo=(700, 260, 320, 200), clock=(9, 0), fan=False,
                  patch_quad=((500, 150), (1250, 110), (1180, 760), (440, 800)))


@S("photo_full")
def _(s, L): return photo_close(L, "full")


@S("photo_pair")
def _(s, L): return photo_close(L, "pair", date=False)


@S("photo_chair")
def _(s, L): return photo_close(L, "chair", date=False)


# ================================================================== THE BELL, NUSRAT ARRIVES — S039–S052
@S("stair_gate_bell")
def _(s, L):
    shadow_fig = [fig("nusrat", "standing_back", 900, FL - 60, 480)]
    return gate(L, behind=[], subject=[], near=[P.stairs(-200, CH + 40, 6, 90, 140, fill="#0E1013")],
                gate_rect=(560, 200, 1100, 620), mid=shadow_fig)


@S("stairs_up")
def _(s, L):
    st = P.stairs(300, FL + 300, 10, 80, 150, fill="#16181C")
    subj = [fig("sajjad", "walking_profile", 1300, FL - 460, 560), fig("nusrat", "walking_profile", 980, FL - 300, 520)]
    return K.back_window_room(L, win=(1500, 100, 360, 520), subject=subj, back=[st], sky=("#D8DEE2", "#AEBAC3"), floor_y=FL + 200,
                              floor_patch=False)


@S("ver_nusrat_stand")
def _(s, L):
    subj = [fig("nusrat", "standing_profile", 1133, FL + 10, 640, flip=True)]
    return K.back_window_room(L, win=(900, 140, 520, 720), back=[O.door_frame(900, 140, 520, 720, open_frac=1.0)], subject=subj,
                              sky=("#E0E5E8", "#B8C3CA"))


@S("card_in_hands")
def _(s, L):
    card = P.card_top(1133, 600, 620, 420, ang=-3)
    hands = [O.hand_top(780, 760, s=1.8, ang=-60, sleeve=380), O.hand_top(1490, 760, s=1.8, ang=-120, sleeve=380)]
    return K.top_down(L, surface="#2B2C2E", items=[card], hands=hands, light="pool", light_xy=(1133, -200), radius=1200,
                      layer_opts={"surface": {"blur": 4.0}})


@S("ver_salam")
def _(s, L):
    subj = [fig("nusrat", "head_bowed_profile", 1000, FL + 4, 600), fig("shafiqul", "hands_folded_profile", 1480, FL + 4, 640, flip=True)]
    return veranda(L, subject=subj)


@S("nusrat_profile")
def _(s, L): return profile_close(L, "nusrat", "standing_profile", x=780, bg="window", bg_rect=(1250, 100, 2150, 1000),
                                  sky=("#DCE2E5", "#B9C4CB"), h=3000)


@S("ledger_slip")
def _(s, L):
    ledger = P.ledger_top(1100, 640, 1200, 760, ang=-17, ticks=3)
    hand = [O.hand_top(1760, 520, s=2.3, ang=-160, sleeve=520)]
    return K.top_down(L, surface="#221E19", items=[ledger], hands=hand, patch_quad=[(300, -100), (1300, -160), (1900, 1200), (700, 1300)],
                      patch_k=0.9)


@S("child_doorway")
def _(s, L):
    child = [fig("nusrat", "standing_back", 1133, FL, 330)]
    return K.back_window_room(L, win=(900, 240, 460, 620), back=[O.door_frame(900, 240, 460, 620, open_frac=1.0)], subject=child,
                              sky=("#7F8D99", "#5C6976"), key_k=0.6)


@S("ots_nusrat_adult")
def _(s, L):
    near = [medium("shafiqul", "standing_back", 600, h=1700, top=280)]
    subj = [fig("nusrat", "standing_back", 1400, FL, 560)]
    return K.back_window_room(L, win=(1160, 220, 480, 640), back=[O.door_frame(1160, 220, 480, 640, open_frac=1.0)], subject=subj,
                              near=near, sky=("#E0E5E8", "#B8C3CA"))


@S("ver_two_standing")
def _(s, L):
    subj = [fig("shafiqul", "pointing_profile", 760, FL + 4, 640), fig("nusrat", "standing_profile", 1500, FL + 4, 600, flip=True)]
    return veranda(L, subject=subj, mid=[P.chair(1150, FL + 6, 3.0)])


@S("ver_nusrat_seated")
def _(s, L):
    subj = [fig("nusrat", "sitting_forward_profile", 1200, FL + 4, 600, flip=True), P.chair(1240, FL + 6, 3.2, flip=True)]
    return veranda(L, subject=subj)


@S("card_handover")
def _(s, L):
    card = O.path("M960,560 L1300,548 L1310,720 L970,730 Z", O.SINDOOR)
    hands = [O.hand_point(1600, 640, s=2.2, ang=4, sleeve=600), O.hand_point(700, 650, s=2.2, ang=180, sleeve=600).replace("rotate(180)", "rotate(180) scale(1,-1)")]
    return K.close_up(L, bg="window", bg_rect=(120, 40, 2140, 600), sky=("#DCE2E5", "#B9C4CB"), mid=[card], subject=hands,
                      light_xy=(1133, 200))


@S("card_envelope")
def _(s, L):
    return K.top_down(L, surface="#24201B", items=[P.envelope_top(1133, 560, 760, 420, ang=-5)], hands=[],
                      patch_quad=[(300, -60), (1500, -120), (1900, 1200), (500, 1300)], patch_k=0.9)


@S("cold_fingers")
def _(s, L):
    env = P.envelope_top(1133, 560, 1200, 660, ang=-5)
    hand = [O.hand_top(1900, 760, s=2.6, ang=-170, sleeve=500)]
    return K.top_down(L, surface="#1C1A18", items=[env], hands=hand, light="pool", light_xy=(400, -300), radius=1000, key_k=0.7)
