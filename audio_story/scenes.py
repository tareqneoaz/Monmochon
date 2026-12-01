"""Scene recipes: build the lit layer stack for a shot. Each recipe returns a Scene with layers
(back to front, each tagged with a depth class for parallax speed) plus animated elements
(flicker, motes). Lighting, rim, shadows and depth cues are baked here; the compositor only
moves, stacks and finishes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import cv2
import numpy as np

from noir import (BONE, BULB, DEEP_CHARCOAL, LANTERN_AMBER, LH, LW, MONSOON_BLUE, NIGHT_INK,
                  SLATE_HAZE, Light, Motes, blank, cast_shadow, cone_light, fbm, fill_poly,
                  fog_layer, haze, light_field, load_asset, near_blur, over, place, radial, rim,
                  shade)


@dataclass
class Scene:
    layers: list = field(default_factory=list)       # [(name, depth, rgba)]
    flicker: float = 0.0                              # global light flicker amount
    flicker_layers: tuple = ()                        # names of layers whose light flickers
    motes: Motes | None = None
    motes_field: np.ndarray | None = None
    vignette: float = 0.35
    tight: bool = False


def wall(color, rough=0.10, seed=5):
    """Flat wall albedo with very low-frequency plaster variation (keeps light falloff alive)."""
    L = blank()
    n = fbm((LH, LW), scale=500, octaves=3, seed=seed)[..., None]
    L[..., :3] = color * (1 - rough + 2 * rough * n)
    L[..., 3] = 1
    return L


# ------------------------------------------------------------------ Karim's shop, storm night
def shop_lights(bulb_xy, gap_rect, bulb_i=2.2):
    bulb = Light("point", bulb_xy, BULB, intensity=bulb_i, radius=330)
    gap = Light("area", gap_rect, MONSOON_BLUE, intensity=1.1, radius=90)
    amb = np.array([0.010, 0.012, 0.017], np.float32)
    return bulb, gap, amb


def figures_canvas(specs):
    """Silhouette canvas from [(asset, x, ground_y, height, flip)]."""
    c = blank()
    for name, x, gy, h, flip in specs:
        place(c, name, x, gy, h, flip=flip, tint=NIGHT_INK)
    return c


def shop_wide() -> Scene:
    """Establishing: inside the shop. Low bare bulb between Tanvir (near, from behind) and the
    three men at the tin door; their enlarged shadows climb the door. The empty chair under
    the bulb. Tension. Ground line kept high: the lower band is bare floor (caption zone)."""
    G = 880                                                     # ground line (frame y ~ 783)
    bulb_xy, gap = (1030, 400), (640, G - 50, 1620, G - 28)
    bulb, gapL, amb = shop_lights(bulb_xy, gap)
    F = light_field([bulb, gapL], amb)
    L0 = wall(DEEP_CHARCOAL * 1.6)
    place(L0, "tin_door", 1130, G - 10, 1040)
    men = [("henchman_profile_rod", 800, G - 4, 540, False), ("matin_back_stand", 1150, G, 570, False),
           ("henchman_back_stand", 1460, G - 4, 540, False)]
    men_c = figures_canvas(men)
    sh = cast_shadow(men_c[..., 3], bulb_xy, plane_scale=1.32, offset=(0, -30), soft=5)
    L0 = shade(L0, light_field([bulb, gapL], amb, shadow=np.clip(sh * 0.92, 0, 1)))
    fill_poly(L0, [(640, G - 50), (1620, G - 50), (1620, G - 28), (640, G - 28)], MONSOON_BLUE * 1.5)
    L0 = haze(L0, 0.06, contrast=0.85)
    L1 = blank()
    place(L1, "shelf_jars", 210, G + 40, 1100)
    place(L1, "shelf_jars", 2120, G + 30, 1080, flip=True)
    L1 = rim(shade(L1, F), bulb_xy, LANTERN_AMBER, width=2.0, strength=1.2, falloff_r=700)
    L1 = haze(L1, 0.04, contrast=0.9)
    L2 = blank()
    fl = load_asset("floor_planks", LH - G + 30)
    fl = cv2.resize(fl, (LW, LH - G + 30), interpolation=cv2.INTER_AREA)
    over(L2, fl, 0, G - 30)
    place(L2, "chair_wood", 1330, G + 50, 330)
    lit2 = shade(L2, F)
    b = blank()
    place(b, "bulb_wire", bulb_xy[0], bulb_xy[1] + 40, 440)
    bulb_glow = (b[..., 3] > 0.5) & (b[..., 1] > 0.6)
    b = shade(b, F)
    b[bulb_glow, :3] = BULB * 1.6
    over(lit2, b, 0, 0)
    L2 = rim(lit2, bulb_xy, LANTERN_AMBER, width=2.0, strength=1.0, falloff_r=500)
    L3 = shade(men_c, F)
    L3 = rim(L3, bulb_xy, LANTERN_AMBER, width=3.0, strength=1.6, falloff_r=650)
    L3 = rim(L3, (1130, G - 35), MONSOON_BLUE, width=2.0, strength=1.2, falloff_r=380)
    L4 = blank()
    place(L4, "tanvir_back_clutch", 1990, LH + 520, 1500, tint=NIGHT_INK)
    L4 = shade(L4, F * 0.5)                      # near layer stays the darkest element
    L4 = rim(L4, bulb_xy, LANTERN_AMBER, width=5.0, strength=0.55, falloff_r=900)
    L4 = near_blur(L4, 1.6, 0.85)
    scatter = radial((LH, LW), bulb_xy, 400, power=2.6)[..., None] * BULB * 0.24
    scatter += radial((LH, LW), (1130, G - 40), 420, power=2.0, scale=(1.6, 0.5))[..., None] * MONSOON_BLUE * 0.35
    L5 = fog_layer(0.16, F * 0.6, seed=11, cone=scatter)
    sc = Scene(layers=[("backdrop", "far", L0), ("shelves", "far", L1), ("set", "mid", L2),
                       ("men", "subject", L3), ("fog", "atmo", L5), ("tanvir", "near", L4)],
               flicker=0.04, flicker_layers=("backdrop", "set", "fog"), vignette=0.48, tight=True)
    sc.motes = Motes(n=90, seed=4, region=(700, 150, 1500, G - 40), drift=(4, -2))
    sc.motes_field = F
    return sc


def hook() -> Scene:
    """Opening hook: hands clutch the red ledger; behind, three long shadows on the tin door,
    one with a rod. Rain-light glints in the gap under the door."""
    bulb_xy = (-120, 140)
    bulb = Light("point", bulb_xy, BULB, intensity=3.0, radius=820)
    gapL = Light("area", (0, 1150, 900, 1180), MONSOON_BLUE, intensity=1.3, radius=80)
    amb = np.array([0.008, 0.010, 0.014], np.float32)
    F = light_field([bulb, gapL], amb)
    L0 = wall(DEEP_CHARCOAL)
    place(L0, "tin_door", 620, 1265, 2120)
    men = figures_canvas([("henchman_profile_rod", 140, 1120, 560, False), ("matin_back_stand", 400, 1130, 600, False),
                          ("henchman_back_stand", 660, 1120, 560, False)])
    sh = cast_shadow(men[..., 3], bulb_xy, plane_scale=1.16, shear=-0.10, offset=(140, -230), soft=4)
    L0 = shade(L0, light_field([bulb, gapL], amb, shadow=np.clip(sh * 0.95, 0, 1)))
    L0 = haze(L0, 0.05, contrast=0.85)
    L3 = blank()
    place(L3, "hands_clutch_ledger", 1480, 960 + 425, 1275)
    hand_light = Light("point", bulb_xy, BULB, intensity=2.4, radius=640)
    L3 = shade(L3, light_field([hand_light], amb * 0.6))
    L3 = rim(L3, bulb_xy, LANTERN_AMBER, width=5.0, strength=0.5, falloff_r=1100)
    scatter = radial((LH, LW), (40, 240), 900, power=2.2)[..., None] * BULB * 0.22
    L5 = fog_layer(0.10, F * 0.5, seed=21, cone=scatter)
    sc = Scene(layers=[("door", "far", L0), ("hands", "subject", L3), ("fog", "atmo", L5)],
               flicker=0.04, flicker_layers=("door", "hands", "fog"), vignette=0.5, tight=True)
    sc.motes = Motes(n=60, seed=8, region=(0, 100, 1300, 1100), drift=(5, -2))
    sc.motes_field = F
    return sc


def empty_chair() -> Scene:
    """The empty wooden chair in the bulb's pool; the loose floorboard beneath. Calm, still."""
    bulb_xy = (1110, 140)
    bulb = Light("point", bulb_xy, BULB, intensity=2.6, radius=380)
    amb = np.array([0.008, 0.009, 0.012], np.float32)
    F = light_field([bulb], amb)
    L0 = wall(DEEP_CHARCOAL * 1.4)
    place(L0, "shelf_jars", 380, 700, 640)
    place(L0, "shelf_jars", 1900, 700, 640, flip=True)
    L0 = haze(shade(L0, F), 0.10, contrast=0.75)
    L2 = blank()
    fl = load_asset("floor_planks", LH - 690)
    fl = cv2.resize(fl, (LW, LH - 690), interpolation=cv2.INTER_AREA)
    over(L2, fl, 0, 690)
    chair = blank()
    place(chair, "chair_wood", 1060, 930, 600)
    # chair's shadow falls on the floor away from the bulb: squash + shear toward camera
    a = chair[..., 3]
    M = np.float32([[1, -0.18, 0.18 * 930 + 20], [0, -0.14, 930 * 1.14]])
    shd = cv2.GaussianBlur(cv2.warpAffine(a, M, (LW, LH)), (0, 0), 5)
    pool = Light("point", (bulb_xy[0], 900), BULB, intensity=1.4, radius=430)    # bulb's pool on the floor
    L2 = shade(L2, light_field([bulb, pool], amb, shadow=np.clip(shd * 0.85, 0, 1)))
    over(L2, rim(shade(chair, F), bulb_xy, LANTERN_AMBER, width=2.5, strength=1.6, falloff_r=700), 0, 0)
    b = blank()
    place(b, "bulb_wire", bulb_xy[0], bulb_xy[1] + 40, 600)
    glow = (b[..., 3] > 0.5) & (b[..., 1] > 0.6)
    b = shade(b, F)
    b[glow, :3] = BULB * 1.6
    over(L2, b, 0, 0)
    scatter = radial((LH, LW), bulb_xy, 420, power=2.6)[..., None] * BULB * 0.22
    scatter += cone_light(None, bulb_xy, 0, 32, 1000, BULB, 0.10)
    L5 = fog_layer(0.10, F * 0.6, seed=31, cone=scatter)
    sc = Scene(layers=[("wall", "far", L0), ("set", "mid", L2), ("fog", "atmo", L5)],
               flicker=0.02, flicker_layers=("wall", "set", "fog"), vignette=0.38)
    sc.motes = Motes(n=120, seed=9, region=(700, 150, 1500, 920), drift=(3, -1.5), size=(0.8, 2.0))
    sc.motes_field = F
    return sc


def veranda_dusk(horizon=880, sun_y=700) -> Scene:
    """Veranda at golden dusk, Raisa with tea, low sun behind the town."""
    sun_xy = (1650, sun_y)
    sun = Light("sun", sun_xy, LANTERN_AMBER, intensity=1.6, radius=700)
    amb = np.array([0.05, 0.045, 0.05], np.float32)
    yy = np.linspace(0, 1, LH, dtype=np.float32)[:, None]
    sky = blank()
    top, mid, hor = np.array([0.16, 0.20, 0.27]), np.array([0.62, 0.45, 0.26]), np.array([0.95, 0.72, 0.40])
    g = np.clip((yy - 0.05) / 0.55, 0, 1)
    col = np.where(g[..., None] < 0.6, top + (mid - top) * (g[..., None] / 0.6), mid + (hor - mid) * ((g[..., None] - 0.6) / 0.4))
    sky[..., :3] = np.broadcast_to(col, (LH, LW, 3))
    sky[..., :3] += radial((LH, LW), sun_xy, 420, power=2.0)[..., None] * np.array([1.0, 0.78, 0.45]) * 0.5
    sky[..., :3] += radial((LH, LW), sun_xy, 60, power=0.6)[..., None] * np.array([1.0, 0.92, 0.75]) * 0.6
    sky[..., 3] = 1
    town = blank()
    rng = np.random.default_rng(2)
    x = 0
    while x < LW:
        w, h = rng.integers(90, 240), rng.integers(60, 200)
        fill_poly(town, [(x, horizon), (x, horizon - h), (x + w * 0.5, horizon - h - rng.integers(0, 40)), (x + w, horizon - h), (x + w, horizon)], NIGHT_INK)
        x += w
    fill_poly(town, [(0, horizon - 2), (LW, horizon - 2), (LW, LH), (0, LH)], NIGHT_INK)
    town = haze(town, 0.32, color=np.array([0.55, 0.40, 0.28]), contrast=0.8)
    L2 = blank()
    rail = load_asset("veranda_railing", 380)
    rail = cv2.resize(rail, (LW, 380), interpolation=cv2.INTER_AREA)
    over(L2, rail, 0, horizon - 180, tint=NIGHT_INK)
    fill_poly(L2, [(0, horizon + 200), (LW, horizon + 200), (LW, LH), (0, LH)], NIGHT_INK)
    place(L2, "teacups_plate", 1300, horizon - 168, 120, tint=NIGHT_INK)
    L2 = rim(L2, sun_xy, LANTERN_AMBER, width=2.0, strength=1.0, falloff_r=900)
    L3 = blank()
    gy = horizon + 330 if horizon < 1000 else horizon + 120
    place(L3, "chair_wood", 430, gy + 15, 470, flip=True, tint=NIGHT_INK)
    place(L3, "raisa_profile_cup", 470, gy, 700, tint=NIGHT_INK)
    L3 = rim(L3, sun_xy, LANTERN_AMBER, width=3.0, strength=1.8, falloff_r=1400)
    sc = Scene(layers=[("sky", "far", sky), ("town", "far", town), ("railing", "mid", L2), ("raisa", "subject", L3)],
               vignette=0.30)
    return sc


RECIPES = {"shop_wide": shop_wide, "hook": hook, "empty_chair": empty_chair, "veranda_dusk": veranda_dusk,
           "veranda_bright": lambda: veranda_dusk(horizon=1130, sun_y=1010)}
