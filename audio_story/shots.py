"""Shot recipes for all 52 shots in shot_list.json, built on a small Stage toolkit.

Canvas = 2266 x 1274 (118% of the frame). At camera scale 1.0 the frame shows canvas
x 173..2093, y 97..1177. Caption band rule: key content stays above canvas y ~ 877
(frame y ~ 780); ground lines G <= 880.
"""
from __future__ import annotations

import math

import cv2
import numpy as np

import scenes
from noir import (BONE, BULB, DEEP_CHARCOAL, LANTERN_AMBER, LH, LW, MONSOON_BLUE, NIGHT_INK, OXBLOOD,
                  SLATE_HAZE, CX, CY, Light, Motes, Rain, blank, cast_shadow, cone_light, fbm, fill_poly,
                  fog_layer, haze, light_field, load_asset, near_blur, over, place, radial, rim, shade)

LAMP = np.array([1.0, 0.74, 0.40], np.float32)          # hurricane lantern flame
DAY = np.array([0.78, 0.82, 0.86], np.float32)          # overcast daylight
COOLW = np.array([0.80, 0.90, 1.00], np.float32)        # headlights / street light
SUN = np.array([1.0, 0.72, 0.38], np.float32)


# ------------------------------------------------------------------ stage toolkit
class Stage:
    def __init__(self, ambient=(0.010, 0.012, 0.017)):
        self.amb = np.array(ambient, np.float32)
        self.lights: list[Light] = []
        self.layers = []                    # dicts: name, depth, rgba, opts
        self.shadows = {}                   # layer name -> accumulated shadow mask
        self.glows = []                     # (layer name, mask, colour)
        self.fog = None
        self.motes = None
        self.rain = None
        self.anims = []                     # dicts: name, depth, rgba, opts, spec
        self.focus = (CX, CY)
        self.pan = ((-40.0, 0.0), (40.0, 0.0))
        self.vignette, self.tight, self.flicker = 0.40, False, 0.0
        self.key = None

    # lights ---------------------------------------------------------------
    def light(self, kind, pos, color, intensity=1.0, radius=400.0, key=False):
        L = Light(kind, pos, np.array(color, np.float32), intensity, radius)
        self.lights.append(L)
        if key or self.key is None:
            self.key = L
        return L

    # layers ---------------------------------------------------------------
    def layer(self, name, depth, shade_=True, rims=None, haze_=0.0, contrast=1.0, near=False, light_scale=1.0,
              anim=None):
        d = dict(name=name, depth=depth, rgba=blank(), opts=dict(shade=shade_, rims=rims, haze=haze_,
                 contrast=contrast, near=near, light_scale=light_scale), spec=anim,
                 order=len(self.layers) + len(self.anims))
        (self.anims if anim else self.layers).append(d)
        return d["rgba"]

    def get(self, name):
        return next(d["rgba"] for d in self.layers + self.anims if d["name"] == name)

    def wall(self, name, color=DEEP_CHARCOAL, mult=1.4, rough=0.10, seed=5):
        c = self.get(name)
        n = fbm((LH, LW), scale=500, octaves=3, seed=seed)[..., None]
        c[..., :3] = color * mult * (1 - rough + 2 * rough * n)
        c[..., 3] = 1

    def sky(self, name, top, mid, hor, horizon=880, sun=None, sun_r=60):
        c = self.get(name)
        y = np.linspace(0, 1, LH, dtype=np.float32)[:, None] * LH / max(horizon, 1)
        y = np.clip(y, 0, 1)[..., None]
        top, mid, hor = (np.array(v, np.float32) for v in (top, mid, hor))
        col = np.where(y < 0.6, top + (mid - top) * (y / 0.6), mid + (hor - mid) * ((y - 0.6) / 0.4))
        c[..., :3] = np.broadcast_to(col, (LH, LW, 3))
        if sun is not None:
            c[..., :3] += radial((LH, LW), sun, 420, 2.0)[..., None] * np.array([1.0, 0.78, 0.45]) * 0.45
            c[..., :3] += radial((LH, LW), sun, sun_r, 0.6)[..., None] * np.array([1.0, 0.92, 0.75]) * 0.6
        c[..., 3] = 1

    def floor(self, name, y, mult=1.0):
        c = self.get(name)
        h = LH - y + 40
        fl = cv2.resize(load_asset("floor_planks", h), (LW, h), interpolation=cv2.INTER_AREA)
        fl[..., :3] *= mult
        fl[:40, :, 3] *= np.linspace(0, 1, 40, dtype=np.float32)[:, None]   # soft top edge, no hairline
        over(c, fl, 0, y - 40)

    def put(self, name, asset, x, ground, height, flip=False, tint=None, anchor="bottom-center"):
        """Characters: x = hip line, ground = feet line, height = standing height in px.
        Objects: x = centre, ground = bottom, height = asset height in px."""
        c = self.get(name)
        if "_profile_" in asset or "_back_" in asset:
            s = height / 1000.0
            off = 0.0 if "_back_" in asset else (90 * s if not flip else -90 * s)
            place(c, asset, x + off, ground + 60 * s, 1300 * s, flip=flip, tint=tint if tint is not None else NIGHT_INK)
        else:
            place(c, asset, x, ground, height, anchor=anchor, flip=flip, tint=tint)

    def glow(self, name, asset, x, ground, height, color, flip=False, min_lum=0.45, gain=1.6):
        """Place an asset whose bright parts are emitters (bulb glass, lantern, lit doorway)."""
        tmp = blank()
        place(tmp, asset, x, ground, height, flip=flip)
        lum = tmp[..., :3].mean(axis=2)
        mask = ((tmp[..., 3] > 0.5) & (lum > min_lum)).astype(np.float32)
        over(self.get(name), tmp, 0, 0)
        self.glows.append((name, mask, np.array(color, np.float32) * gain))

    def hole(self, name, pts):
        """Cut a transparent opening (a window, a doorway) so the layer behind shows through."""
        m = np.zeros((LH, LW), np.float32)
        cv2.fillPoly(m, [np.round(np.array(pts) * 4).astype(np.int32)], 1.0, lineType=cv2.LINE_AA, shift=2)
        c = self.get(name)
        c[..., 3] *= (1 - m)

    def planks(self, name, step=150, color=(0.035, 0.028, 0.022)):
        for x in range(0, LW, step):
            self.poly(name, [(x, 0), (x + 5, 0), (x + 5, LH), (x, LH)], color)

    def poly(self, name, pts, color, alpha=1.0):
        fill_poly(self.get(name), pts, np.array(color, np.float32), alpha)

    def emit_poly(self, name, pts, color, gain=1.0):
        m = np.zeros((LH, LW), np.float32)
        cv2.fillPoly(m, [np.round(np.array(pts) * 4).astype(np.int32)], 1.0, lineType=cv2.LINE_AA, shift=2)
        self.glows.append((name, m, np.array(color, np.float32) * gain))
        fill_poly(self.get(name), pts, np.array(color, np.float32))

    def cast(self, target, specs, light_xy, scale=1.3, shear=0.0, offset=(0, 0), soft=5, strength=0.9):
        """Shadow of silhouettes (specs as for put) onto a target layer."""
        tmp = blank()
        for (asset, x, g, h, flip) in specs:
            s = h / 1000.0
            if "_profile_" in asset or "_back_" in asset:
                off = 0.0 if "_back_" in asset else (90 * s if not flip else -90 * s)
                place(tmp, asset, x + off, g + 60 * s, 1300 * s, flip=flip, tint=NIGHT_INK)
            else:
                place(tmp, asset, x, g, h, flip=flip, tint=NIGHT_INK)
        sh = cast_shadow(tmp[..., 3], light_xy, plane_scale=scale, shear=shear, offset=offset, soft=soft) * strength
        self.shadows[target] = np.maximum(self.shadows.get(target, 0), sh)

    def set_fog(self, density, scatter=(), seed=11, scale=320.0):
        self.fog = dict(density=density, scatter=list(scatter), seed=seed, scale=scale)

    # build ------------------------------------------------------------------
    def build(self) -> scenes.Scene:
        F = light_field(self.lights, self.amb)
        key = self.key

        def finish(d):
            rgba, o = d["rgba"], d["opts"]
            if o["shade"]:
                fld = light_field(self.lights, self.amb, shadow=np.clip(self.shadows[d["name"]], 0, 1)) \
                    if d["name"] in self.shadows else F
                rgba = shade(rgba, fld * o["light_scale"])
            for (ln, mask, col) in self.glows:
                if ln == d["name"]:
                    rgba[..., :3] = rgba[..., :3] * (1 - mask[..., None]) + col * mask[..., None]
            for r in (o["rims"] or ([] if not key else [])):
                rgba = rim(rgba, r[0], r[1], width=r[2], strength=r[3], falloff_r=r[4])
            if o["haze"]:
                rgba = haze(rgba, o["haze"], contrast=o["contrast"])
            if o["near"]:
                rgba = near_blur(rgba, 1.6, 0.85)
            return rgba

        items, fog_done = [], False
        for d in sorted(self.layers + self.anims, key=lambda d: d["order"]):
            if d["opts"]["near"] and self.fog and not fog_done:
                items.append(("fog", "atmo", self._fog(F), None))
                fog_done = True
            items.append((d["name"], d["depth"], finish(d), d["spec"]))
        if self.fog and not fog_done:
            items.append(("fog", "atmo", self._fog(F), None))
        sc = scenes.Scene(layers=[(n, dp, r) for n, dp, r, sp in items if sp is None], flicker=self.flicker,
                          flicker_layers=tuple(n for n, _, _, _ in items), vignette=self.vignette, tight=self.tight)
        sc.items = items
        sc.motes, sc.motes_field = self.motes, F
        sc.rain = self.rain
        sc.focus, sc.pan = self.focus, self.pan
        return sc

    def _fog(self, F):
        sc = np.zeros((LH, LW, 3), np.float32)
        for s in self.fog["scatter"]:
            kind = s[0]
            if kind == "radial":
                _, c, r, p, col, amt = s[:6]
                scl = s[6] if len(s) > 6 else (1.0, 1.0)
                sc += radial((LH, LW), c, r, p, scl)[..., None] * np.array(col, np.float32) * amt
            elif kind == "cone":
                _, apex, direction, spread, length, col, amt = s
                sc += cone_light(None, apex, direction, spread, length, np.array(col, np.float32), amt)
        return fog_layer(self.fog["density"], F * 0.6, seed=self.fog["seed"], cone=sc, scale=self.fog["scale"])


def rims(xy, col=LANTERN_AMBER, w=3.0, s=1.4, r=800.0):
    return [(xy, col, w, s, r)]


# ------------------------------------------------------------------ shared sets
def shop_back(st, G, bulb_xy, door=True, shelves=True, wall_mult=1.6, door_h=1040, door_x=1130):
    st.layer("wall", "far", haze_=0.06, contrast=0.85)
    st.wall("wall", mult=wall_mult)
    if door:
        st.put("wall", "tin_door", door_x, G - 10, door_h)
    if shelves:
        st.layer("shelves", "far", rims=rims(bulb_xy, w=2.0, s=1.1, r=700), haze_=0.04, contrast=0.9)
        st.put("shelves", "shelf_jars", 210, G + 40, 1100)
        st.put("shelves", "shelf_jars", 2120, G + 30, 1080, flip=True)


def bulb(st, name, xy, wire=420):
    st.glow(name, "bulb_wire", xy[0], xy[1] + 40, wire, BULB)


def night_amb():
    return (0.010, 0.012, 0.017)


# ------------------------------------------------------------------ recipes
R = {}


def recipe(i):
    def deco(fn):
        R[i] = fn
        return fn
    return deco


@recipe(1)
def s01():
    return scenes.hook()


@recipe(2)
def s02():
    return scenes.shop_wide()


@recipe(3)
def s03():
    st = Stage(night_amb())
    b = (640, 260)
    st.light("point", b, BULB, 2.4, 420, key=True)
    shop_back(st, 1000, b, shelves=False, wall_mult=1.2, door_h=1200, door_x=1500)
    st.layer("matin", "subject", rims=rims(b, w=4, s=1.6, r=1100))
    st.put("matin", "matin_profile_stand", 1300, 2950, 2600, flip=True)
    st.layer("rod", "near", rims=rims(b, w=5, s=0.5, r=900), near=True, light_scale=0.5)
    st.poly("rod", [(420, -60), (452, -60), (520, 1400), (486, 1400)], NIGHT_INK)
    st.set_fog(0.10, [("radial", b, 380, 2.6, BULB, 0.22)])
    st.motes = Motes(n=50, seed=12, region=(300, 100, 1400, 900))
    st.focus, st.vignette, st.tight, st.flicker = (1150, 520), 0.5, True, 0.03
    return st.build()


@recipe(4)
def s04():
    return scenes.empty_chair()


@recipe(5)
def s05():
    st = Stage((0.008, 0.009, 0.013))
    lamp = (1520, 560)
    st.light("point", lamp, LAMP, 2.4, 330, key=True)
    st.light("area", (1000, 180, 1600, 860), MONSOON_BLUE, 0.25, 120)
    st.layer("outside", "far", shade_=False)
    st.poly("outside", [(980, 160), (1620, 160), (1620, 900), (980, 900)], MONSOON_BLUE * 0.22)
    st.layer("wall", "mid")
    st.wall("wall", mult=1.3)
    st.hole("wall", [(1000, 180), (1600, 180), (1600, 880), (1000, 880)])
    st.layer("window", "mid", rims=rims(lamp, w=2, s=0.8, r=400))
    st.put("window", "window_grille", 1300, 900, 760)
    st.glow("window", "hurricane_lantern", 1520, 650, 190, LAMP)
    st.poly("window", [(950, 650), (1680, 650), (1680, 690), (950, 690)], (0.12, 0.09, 0.07))
    st.layer("raisa", "subject", rims=rims(lamp, w=3, s=1.8, r=900))
    st.put("raisa", "raisa_profile_stand", 860, 880, 730)
    st.set_fog(0.06, [("radial", lamp, 320, 2.4, LAMP, 0.18)])
    st.focus, st.vignette = (1050, 520), 0.42
    return st.build()


@recipe(6)
def s06():
    st = Stage((0.008, 0.009, 0.012))
    lamp = (640, 380)
    st.light("point", lamp, LAMP, 2.6, 520, key=True)
    st.layer("wall", "far", haze_=0.05)
    st.wall("wall", mult=1.2)
    st.layer("floor", "mid")
    st.floor("floor", 760, 0.8)
    st.layer("bowl", "subject", rims=rims(lamp, w=2.5, s=1.4, r=900))
    st.put("bowl", "bowl", 1180, 860, 220)
    st.layer("drop", "subject", shade_=False, anim={"kind": "loop_translate", "d0": [0, 0], "d1": [0, 560], "period": 1.3})
    cv2.ellipse(st.get("drop"), (1180, 100), (10, 16), 0, 0, 360, (0.95, 0.82, 0.60, 1.0), -1, cv2.LINE_AA)
    st.set_fog(0.05, [("radial", lamp, 400, 2.2, LAMP, 0.15)])
    st.focus = (1180, 640)
    return st.build()


@recipe(7)
def s07():
    st = Stage((0.008, 0.009, 0.013))
    lamp = (1133, 610)
    st.light("point", lamp, LAMP, 2.3, 300, key=True)
    st.layer("wall", "far")
    st.wall("wall", mult=1.5)
    st.put("wall", "window_grille", 1133, 520, 380)
    figs = [("raisa_profile_stand", 640, 880, 620, False), ("tanvir_profile_stand", 1640, 880, 660, True)]
    st.layer("table", "mid", rims=rims(lamp, w=2, s=1.0, r=500))
    st.put("table", "desk_table", 1133, 880, 240)
    st.glow("table", "hurricane_lantern", 1133, 650, 160, LAMP)
    st.layer("people", "subject", rims=rims(lamp, w=3, s=1.6, r=800))
    for a, x, g, h, f in figs:
        st.put("people", a, x, g, h, flip=f)
    st.set_fog(0.05, [("radial", lamp, 300, 2.4, LAMP, 0.16)])
    st.focus = (1133, 560)
    return st.build()


@recipe(8)
def s08():
    st = Stage((0.008, 0.009, 0.013))
    lamp = (1700, 560)
    st.light("point", lamp, LAMP, 2.2, 280, key=True)
    st.layer("outside", "far", shade_=False)
    st.poly("outside", [(1200, 180), (1900, 180), (1900, 860), (1200, 860)], MONSOON_BLUE * 0.2)
    st.layer("wall", "mid")
    st.wall("wall", mult=1.3)
    st.hole("wall", [(1220, 200), (1880, 200), (1880, 840), (1220, 840)])
    st.put("wall", "window_grille", 1550, 860, 680)
    st.glow("wall", "hurricane_lantern", 1700, 640, 170, LAMP)
    st.layer("raisa", "subject", rims=rims(lamp, w=3, s=1.7, r=800))
    st.put("raisa", "raisa_profile_stand", 1420, 880, 600, flip=True)
    st.layer("tanvir", "near", rims=rims(lamp, w=5, s=0.5, r=1200), near=True, light_scale=0.5)
    st.put("tanvir", "tanvir_back_stand", 560, 2300, 2000)
    st.focus = (1450, 560)
    return st.build()


@recipe(9)
def s09():
    st = Stage((0.05, 0.045, 0.045))
    sky_l = st.light("area", (900, 0, 1366, 420), np.array([0.95, 0.80, 0.60]), 1.2, 600, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.36, 0.33, 0.30), (0.62, 0.52, 0.40), (0.80, 0.66, 0.48), horizon=820)
    st.layer("end", "far", haze_=0.35, contrast=0.7)
    st.poly("end", [(980, 500), (1290, 500), (1290, 820), (980, 820)], (0.10, 0.09, 0.08))
    st.emit_poly("end", [(1100, 640), (1170, 640), (1170, 800), (1100, 800)], BULB * 0.7)
    st.layer("lane", "mid", rims=rims((1133, 300), (0.95, 0.80, 0.6), 2.0, 0.8, 900))
    over(st.get("lane"), cv2.resize(load_asset("lane_houses", 1100), (LW, 1100)), 0, -40, tint=np.array([0.06, 0.055, 0.05]))
    st.poly("lane", [(0, 820), (LW, 820), (LW, LH), (0, LH)], (0.06, 0.05, 0.045))
    st.layer("tanvir", "subject", rims=rims((1133, 400), (0.95, 0.80, 0.6), 2, 1.0, 600))
    st.put("tanvir", "tanvir_back_stand", 1133, 840, 300)
    st.set_fog(0.18, [("radial", (1133, 600), 600, 2.0, (0.9, 0.75, 0.55), 0.20)])
    st.motes = Motes(n=120, seed=21, region=(500, 200, 1800, 820), drift=(3, -1))
    st.focus = (1133, 640)
    return st.build()


@recipe(10)
def s10():
    st = Stage((0.014, 0.014, 0.016))
    b = (1180, 280)
    st.light("point", b, BULB, 2.0, 380, key=True)
    st.light("area", (2150, 200, 2266, 880), DAY, 0.7, 260)
    st.layer("wall", "far", haze_=0.05)
    st.wall("wall", mult=1.5)
    st.layer("set", "mid", rims=rims(b, w=2, s=1.1, r=700))
    st.put("set", "shelf_jars", 520, 880, 820)
    st.put("set", "counter", 1700, 880, 260)
    bulb(st, "set", b, 360)
    st.layer("people", "subject", rims=rims(b, w=3, s=1.6, r=800))
    st.put("people", "karim_profile_stand", 860, 880, 600, flip=True)
    st.put("people", "tanvir_profile_stand", 1820, 900, 640, flip=True)
    st.set_fog(0.12, [("radial", b, 380, 2.6, BULB, 0.20)])
    st.motes = Motes(n=110, seed=22, region=(500, 150, 1700, 860))
    st.pan = ((-30, 0), (30, 0))
    st.focus = (1100, 560)
    return st.build()


@recipe(11)
def s11():
    st = Stage((0.012, 0.012, 0.014))
    b = (1150, 250)
    st.light("point", b, BULB, 2.2, 380, key=True)
    shop_back(st, 880, b, door=False)
    st.layer("set", "mid", rims=rims(b, w=2, s=1.1, r=700))
    st.put("set", "chair_wood", 820, 760, 360, flip=True)
    bulb(st, "set", b, 360)
    st.layer("karim", "subject", rims=rims(b, w=3, s=1.6, r=800))
    st.put("karim", "karim_profile_sit", 820, 760, 600)
    st.layer("counter", "subject", rims=rims(b, w=2, s=1.0, r=700))
    st.put("counter", "counter", 1000, 880, 300)
    st.layer("tanvir", "subject", rims=rims(b, w=3, s=1.6, r=900))
    st.put("tanvir", "tanvir_profile_stand", 1720, 880, 650, flip=True)
    st.set_fog(0.10, [("radial", b, 380, 2.6, BULB, 0.20)])
    st.motes = Motes(n=90, seed=23, region=(600, 150, 1700, 860))
    st.focus = (1150, 560)
    return st.build()


@recipe(12)
def s12():
    st = Stage((0.010, 0.010, 0.012))
    b = (1100, -120)
    st.light("point", b, BULB, 1.5, 620, key=True)
    st.layer("table", "far")
    st.wall("table", color=np.array([0.14, 0.10, 0.08]), mult=1.0, rough=0.15)
    st.layer("ledger", "subject", rims=rims(b, w=3, s=0.8, r=1200))
    st.put("ledger", "hands_write_ledger", 1133, 860, 720)
    st.motes = Motes(n=40, seed=24, region=(400, 100, 1900, 800))
    st.focus = (1133, 500)
    return st.build()


@recipe(13)
def s13():
    st = Stage((0.02, 0.025, 0.035))
    shop = (900, 560)
    st.light("area", (700, 420, 1100, 860), BULB, 1.4, 260, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.05, 0.07, 0.11), (0.14, 0.18, 0.26), (0.30, 0.28, 0.30), horizon=760)
    st.layer("lane", "mid", rims=rims(shop, BULB, 2, 0.8, 600))
    over(st.get("lane"), cv2.resize(load_asset("lane_houses", 1200), (LW, 1200)), 0, -100, tint=NIGHT_INK)
    st.poly("lane", [(0, 860), (LW, 860), (LW, LH), (0, LH)], (0.03, 0.03, 0.035))
    st.emit_poly("lane", [(700, 420), (1100, 420), (1100, 860), (700, 860)], BULB * 0.55)
    st.layer("inside", "mid", shade_=False)
    st.put("inside", "counter", 900, 860, 200, tint=NIGHT_INK)
    st.put("inside", "tiffin", 1000, 680, 130, tint=NIGHT_INK)
    st.put("inside", "karim_profile_sit", 800, 690, 420, tint=NIGHT_INK)
    st.layer("tanvir", "subject", rims=rims(shop, BULB, 3, 1.3, 600))
    st.put("tanvir", "tanvir_profile_walk", 1500, 870, 520)
    st.set_fog(0.10, [("radial", (900, 640), 500, 2.0, BULB, 0.22)])
    st.focus = (1050, 600)
    return st.build()


@recipe(14)
def s14():
    st = Stage((0.008, 0.008, 0.010))
    b = (500, -80)
    st.light("point", b, BULB, 2.6, 700, key=True)
    st.layer("floor", "far")
    st.wall("floor", color=np.array([0.10, 0.08, 0.065]), mult=1.0)
    st.planks("floor", 170)
    st.layer("board", "subject", rims=rims(b, w=3, s=1.0, r=1200))
    st.put("board", "hand_lift_board", 1133, 900, 760)
    st.layer("chair", "near", near=True, light_scale=0.5, rims=rims(b, w=4, s=0.6, r=900))
    st.put("chair", "chair_wood", 1900, 1500, 1500)
    st.motes = Motes(n=50, seed=25, region=(300, 100, 1800, 860))
    st.focus, st.vignette, st.tight, st.flicker = (1000, 500), 0.5, True, 0.03
    return st.build()


@recipe(15)
def s15():
    st = Stage((0.010, 0.013, 0.020))
    lamp = (1000, 360)
    st.light("point", lamp, BULB, 1.8, 300, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.02, 0.03, 0.05), (0.05, 0.07, 0.10), (0.10, 0.12, 0.16), horizon=820)
    st.layer("stall", "mid", rims=rims(lamp, w=2, s=1.0, r=600))
    st.put("stall", "tong_stall", 1100, 880, 640)
    bulb(st, "stall", (1000, 330), 160)
    st.layer("matin", "subject", rims=rims(lamp, w=3, s=1.4, r=700))
    st.put("matin", "matin_back_stand", 1380, 880, 560)
    st.set_fog(0.12, [("radial", lamp, 340, 2.4, BULB, 0.18)])
    st.motes = Motes(n=60, seed=26, region=(750, 300, 1050, 700), drift=(2, -18), size=(1.0, 3.0))
    st.focus, st.vignette, st.tight = (1200, 560), 0.5, True
    return st.build()


@recipe(16)
def s16():
    st = Stage((0.004, 0.004, 0.006))
    top = (1133, -260)
    st.light("point", top, BULB, 1.7, 700, key=True)
    st.layer("void", "far", shade_=False)
    st.poly("void", [(0, 0), (LW, 0), (LW, LH), (0, LH)], NIGHT_INK * 0.6)
    st.layer("ledger", "subject", rims=rims(top, w=3, s=0.8, r=1200))
    st.put("ledger", "ledger_front", 1133, 820, 620)
    st.motes = Motes(n=40, seed=27, region=(600, 100, 1700, 860))
    st.focus = (1133, 520)
    return st.build()


@recipe(17)
def s17():
    st = Stage((0.03, 0.035, 0.045))
    st.light("area", (0, 0, LW, 200), DAY, 1.1, 500, key=True)
    st.light("area", (700, 560, 1560, 600), DAY, 0.9, 160)               # daylight under the shutter
    st.layer("inside", "far")
    st.wall("inside", color=np.array([0.04, 0.04, 0.045]), mult=1.0)
    st.put("inside", "chair_wood", 1180, 860, 330)
    st.layer("shutter", "far")
    for k, y in enumerate(range(290, 590, 22)):
        st.poly("shutter", [(690, y), (1570, y), (1570, y + 22), (690, y + 22)], (0.16, 0.18, 0.20) if k % 2 else (0.11, 0.12, 0.14))
    st.poly("shutter", [(690, 580), (1570, 580), (1570, 596), (690, 596)], (0.22, 0.24, 0.26))
    st.layer("front", "mid", rims=rims((1133, 0), DAY, 2, 0.6, 900))
    st.wall("front", color=np.array([0.10, 0.11, 0.12]), mult=1.4)
    st.hole("front", [(700, 300), (1560, 300), (1560, 860), (700, 860)])
    st.poly("front", [(0, 860), (LW, 860), (LW, LH), (0, LH)], (0.05, 0.05, 0.055))
    st.set_fog(0.08)
    st.motes = Motes(n=60, seed=40, region=(700, 590, 1560, 860), drift=(1, -1))
    st.focus = (1133, 560)
    return st.build()


@recipe(18)
def s18():
    st = Stage((0.02, 0.022, 0.026))
    st.light("point", (200, -200), DAY, 2.2, 1100, key=True)
    st.layer("floor", "far")
    st.wall("floor", color=np.array([0.10, 0.08, 0.065]))
    st.planks("floor", 170)
    st.layer("board", "subject", rims=rims((200, -200), DAY, 3, 0.8, 1500))
    st.put("board", "hand_lift_board", 1133, 880, 760)
    st.motes = Motes(n=40, seed=28, region=(300, 100, 1800, 860))
    st.focus = (1133, 500)
    return st.build()


@recipe(19)
def s19():
    st = Stage((0.012, 0.013, 0.016))
    lamp = (1420, 470)
    st.light("point", lamp, BULB, 2.2, 300, key=True)
    st.layer("wall", "far", haze_=0.05)
    st.wall("wall", mult=1.4)
    st.layer("fan", "mid", rims=rims(lamp, w=2, s=0.6, r=900))
    st.put("fan", "ceiling_fan", 1133, 260, 230)
    st.layer("desk", "mid", rims=rims(lamp, w=2, s=1.0, r=600))
    st.put("desk", "desk_table", 1300, 880, 340)
    st.put("desk", "ledger_open_vouchers", 1250, 560, 70)
    st.glow("desk", "desk_lamp", 1480, 545, 240, BULB, min_lum=2.0)
    st.layer("tanvir", "subject", rims=rims(lamp, w=3, s=1.5, r=800))
    st.put("tanvir", "tanvir_profile_write", 880, 880, 640)
    st.set_fog(0.06, [("cone", (1420, 470), 0, 35, 500, BULB, 0.10)])
    st.focus = (1150, 540)
    return st.build()


@recipe(20)
def s20():
    st = Stage((0.018, 0.020, 0.024))
    win = (1133, 200)
    st.light("area", (980, 100, 1290, 330), DAY, 1.6, 420, key=True)
    st.layer("wall", "far", haze_=0.1, contrast=0.8)
    st.wall("wall", mult=1.3)
    st.emit_poly("wall", [(990, 110), (1280, 110), (1280, 320), (990, 320)], DAY * 0.9)
    st.layer("grille", "far", shade_=False)
    st.put("grille", "window_grille", 1133, 330, 230, tint=NIGHT_INK)
    st.layer("racks", "mid", rims=rims(win, DAY, 2, 0.8, 800))
    for x, h in ((330, 1100), (700, 980), (1560, 980), (1940, 1100)):
        st.put("racks", "file_rack", x, 900, h)
    st.layer("tanvir", "subject", rims=rims(win, DAY, 2, 1.2, 700))
    st.put("tanvir", "tanvir_back_stand", 1133, 870, 380)
    st.set_fog(0.12, [("cone", (1133, 240), 12, 16, 900, DAY, 0.20)])
    st.motes = Motes(n=120, seed=29, region=(900, 250, 1500, 870), drift=(2, 3))
    st.pan = ((-40, 0), (40, 0))
    st.focus = (1133, 560)
    return st.build()


@recipe(21)
def s21():
    st = Stage((0.008, 0.008, 0.010))
    lamp = (1133, 980)
    st.light("point", lamp, BULB, 2.4, 520, key=True)
    st.layer("wall", "far")
    st.wall("wall", color=np.array([0.17, 0.15, 0.13]), mult=1.3)
    figs = [("matin_profile_reach", 720, 900, 520, False), ("manager_profile_stamp", 1560, 900, 520, True)]
    st.cast("wall", figs, lamp, scale=1.25, offset=(0, -40), soft=4, strength=0.92)
    st.layer("desk", "subject", rims=rims(lamp, w=2, s=1.0, r=700))
    st.put("desk", "stamp_desk", 1133, 900, 300)
    st.focus, st.vignette = (1133, 500), 0.48
    return st.build()


@recipe(22)
def s22():
    st = Stage((0.007, 0.008, 0.011))
    b = (1150, 230)
    st.light("point", b, BULB, 2.0, 320, key=True)
    st.layer("wall", "far", haze_=0.05)
    st.wall("wall", mult=1.2)
    st.layer("set", "mid", rims=rims(b, w=2, s=1.0, r=600))
    st.put("set", "chair_wood", 960, 880, 330, flip=True)
    st.put("set", "desk_table", 1330, 880, 260)
    st.put("set", "ledger_open_vouchers", 1300, 625, 55)
    bulb(st, "set", b, 380)
    st.layer("karim", "subject", rims=rims(b, w=3, s=1.5, r=700))
    st.put("karim", "karim_profile_write", 960, 880, 600)
    st.set_fog(0.07, [("radial", b, 320, 2.6, BULB, 0.18)])
    st.motes = Motes(n=60, seed=30, region=(800, 150, 1500, 860))
    st.focus = (1150, 560)
    return st.build()


@recipe(23)
def s23():
    st = Stage((0.008, 0.008, 0.010))
    lamp = (500, 60)
    st.light("point", lamp, BULB, 1.4, 640, key=True)
    st.layer("desk", "far")
    st.wall("desk", color=np.array([0.12, 0.09, 0.07]), mult=1.0, rough=0.12)
    st.layer("vouchers", "subject", rims=rims(lamp, w=2, s=0.8, r=1200))
    st.put("vouchers", "voucher_bundle", 1080, 760, 300)
    st.put("vouchers", "hand_rest", 1680, 760, 380)
    st.focus = (1133, 560)
    return st.build()


@recipe(24)
def s24():
    st = Stage((0.03, 0.032, 0.036))
    win = (1133, 380)
    st.light("area", (900, 180, 1366, 600), DAY, 1.5, 500, key=True)
    st.layer("wall", "far")
    st.wall("wall", color=np.array([0.13, 0.14, 0.15]), mult=1.3)
    st.emit_poly("wall", [(910, 190), (1356, 190), (1356, 590), (910, 590)], DAY * 0.7)
    st.layer("grille", "far", shade_=False)
    st.put("grille", "window_grille", 1133, 600, 420, tint=NIGHT_INK)
    st.layer("fan", "mid")
    st.put("fan", "ceiling_fan", 1133, 200, 200)
    st.layer("sofa", "mid", rims=rims(win, DAY, 2, 0.8, 700))
    st.put("sofa", "sofa", 760, 880, 300)
    st.layer("people", "subject", rims=rims(win, DAY, 3, 1.4, 800))
    st.put("people", "matin_profile_sofa_sprawl", 700, 820, 600)
    st.put("people", "raisa_profile_head_bowed", 1560, 880, 600, flip=True)
    st.layer("tanvir", "near", near=True, light_scale=0.4, rims=rims(win, DAY, 5, 0.4, 1200))
    st.put("tanvir", "tanvir_back_stand", 2120, 2300, 1900)
    st.motes = Motes(n=80, seed=31, region=(900, 200, 1400, 860), drift=(2, 2))
    st.focus = (1133, 560)
    return st.build()


@recipe(25)
def s25():
    st = Stage((0.02, 0.022, 0.026))
    win = (1900, 300)
    st.light("area", (1700, 0, 2266, 700), DAY, 1.4, 500, key=True)
    st.layer("wall", "far")
    st.wall("wall", color=np.array([0.13, 0.14, 0.15]), mult=1.3)
    st.layer("fanshadow", "far", shade_=False, anim={"kind": "spin", "center": [1350, 380], "deg_per_s": 120})
    for a in (0, 120, 240):
        cv2.ellipse(st.get("fanshadow"), (int(1350 + 260 * math.cos(math.radians(a))), int(380 + 120 * math.sin(math.radians(a)))),
                    (260, 34), a, 0, 360, (0, 0, 0, 0.45), -1, cv2.LINE_AA)
    st.layer("matin", "subject", rims=rims(win, DAY, 4, 1.4, 1400))
    st.put("matin", "matin_profile_stand", 820, 2750, 2350)
    st.focus, st.vignette, st.tight = (1000, 500), 0.48, True
    return st.build()


@recipe(26)
def s26():
    st = Stage((0.025, 0.027, 0.03))
    win = (1500, 360)
    st.light("area", (1280, 150, 1720, 600), DAY, 1.6, 420, key=True)
    st.layer("wall", "far")
    st.wall("wall", color=np.array([0.13, 0.14, 0.15]), mult=1.3)
    st.emit_poly("wall", [(1290, 160), (1710, 160), (1710, 590), (1290, 590)], DAY * 0.75)
    st.layer("grille", "far", shade_=False)
    st.put("grille", "window_grille", 1500, 600, 440, tint=NIGHT_INK)
    st.layer("raisa", "subject", rims=rims(win, DAY, 3, 1.6, 700))
    st.put("raisa", "raisa_profile_head_bowed", 1520, 880, 540, flip=True)
    st.layer("matin", "near", near=True, light_scale=0.35, rims=rims(win, DAY, 5, 0.4, 1200))
    st.put("matin", "matin_back_stand", 520, 2400, 2000)
    st.focus = (1400, 520)
    return st.build()


@recipe(27)
def s27():
    st = Stage((0.02, 0.02, 0.024))
    win = (1700, 100)
    st.light("point", win, DAY, 2.0, 900, key=True)
    st.layer("bg", "far", haze_=0.1)
    st.wall("bg", color=np.array([0.12, 0.13, 0.14]), mult=1.2)
    st.layer("hands", "subject", rims=rims(win, DAY, 3, 0.9, 1400))
    st.put("hands", "hand_envelope", 1133, 860, 640)
    st.put("hands", "glass", 1000, 505, 230)
    st.focus = (1133, 520)
    return st.build()


@recipe(28)
def s28():
    st = Stage((0.010, 0.013, 0.020))
    sl = (1880, 170)
    st.light("point", sl, COOLW, 3.0, 560, key=True)
    st.light("area", (1060, 560, 1210, 820), BULB, 1.4, 200)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.02, 0.025, 0.04), (0.04, 0.05, 0.07), (0.06, 0.07, 0.09), horizon=700)
    st.layer("end", "far", haze_=0.3, contrast=0.7)
    st.poly("end", [(980, 480), (1290, 480), (1290, 820), (980, 820)], (0.05, 0.05, 0.05))
    for k in range(7):
        x = 1070 + k * 20
        st.emit_poly("end", [(x, 570), (x + 6, 570), (x + 6, 810), (x, 810)], BULB * 0.8)
    st.layer("lane", "mid", rims=rims(sl, COOLW, 2, 0.8, 800))
    st.poly("lane", [(0, 0), (820, 0), (990, 470), (990, 840), (0, 840)], NIGHT_INK * 1.4)        # left wall
    st.poly("lane", [(LW, 0), (1440, 0), (1290, 470), (1290, 840), (LW, 840)], NIGHT_INK * 1.4)   # right wall
    for k in range(3):                                                                            # tin awnings
        y = 180 + k * 190
        st.poly("lane", [(0, y), (870 + k * 30, y + 120), (870 + k * 30, y + 136), (0, y + 30)], NIGHT_INK)
        st.poly("lane", [(LW, y + 20), (1400 - k * 30, y + 130), (1400 - k * 30, y + 146), (LW, y + 50)], NIGHT_INK)
    st.poly("lane", [(0, 840), (LW, 840), (LW, LH), (0, LH)], (0.035, 0.04, 0.05))
    st.glow("lane", "street_light", 1820, 880, 900, COOLW, min_lum=0.7)
    st.poly("lane", [(1700, 842), (1960, 842), (1900, 876), (1760, 876)], COOLW * 0.35, 0.6)   # wet reflection
    st.poly("lane", [(1080, 842), (1190, 842), (1170, 870), (1100, 870)], BULB * 0.3, 0.6)
    st.layer("tanvir", "subject", rims=rims(sl, COOLW, 2, 1.2, 900))
    st.put("tanvir", "tanvir_back_clutch", 1133, 860, 380)
    st.set_fog(0.22, [("radial", sl, 400, 2.0, COOLW, 0.25), ("radial", (1133, 690), 300, 2.0, BULB, 0.15)])
    st.rain = Rain(n=520, angle=10, region=(173, 97, 2093, 1177))
    st.focus, st.vignette, st.tight, st.flicker = (1133, 600), 0.5, True, 0.02
    return st.build()


@recipe(29)
def s29():
    st = Stage(night_amb())
    b = (1950, 250)
    st.light("point", b, BULB, 2.6, 600, key=True)
    st.layer("door", "far")
    st.wall("door", mult=1.0)
    st.put("door", "tin_door", 900, 1400, 1500)
    st.layer("matin", "subject", rims=rims(b, w=3, s=1.4, r=1200))
    st.put("matin", "matin_back_stand", 600, 1100, 820)
    st.layer("hench", "subject", rims=rims(b, w=4, s=1.6, r=1200))
    st.put("hench", "henchman_profile_reach", 1350, 1650, 1300, flip=True)
    st.set_fog(0.10, [("radial", b, 500, 2.4, BULB, 0.18)])
    st.focus, st.vignette, st.tight = (1000, 520), 0.5, True
    return st.build()


@recipe(30)
def s30():
    st = Stage(night_amb())
    b = (1133, 330)
    st.light("point", b, BULB, 2.4, 380, key=True)
    shop_back(st, 880, b, door=True, shelves=False, door_h=900)
    st.layer("set", "mid", rims=rims(b, w=2, s=1.0, r=600))
    bulb(st, "set", b, 380)
    st.floor("set", 860, 0.7)
    st.layer("people", "subject", rims=rims(b, w=3, s=1.7, r=800))
    st.put("people", "matin_profile_stand", 640, 880, 660)
    st.put("people", "tanvir_profile_clutch", 1640, 880, 650, flip=True)
    st.set_fog(0.12, [("radial", b, 360, 2.6, BULB, 0.22)])
    st.motes = Motes(n=70, seed=32, region=(700, 150, 1600, 860))
    st.pan = ((-30, 0), (30, 0))
    st.focus, st.vignette, st.tight, st.flicker = (1133, 560), 0.48, True, 0.04
    return st.build()


@recipe(31)
def s31():
    st = Stage(night_amb())
    b = (700, 300)
    st.light("point", b, BULB, 2.4, 420, key=True)
    shop_back(st, 1000, b, shelves=False, wall_mult=1.1, door_h=1200, door_x=1500)
    st.layer("matin", "subject", rims=rims(b, w=4, s=1.6, r=1100))
    st.put("matin", "matin_profile_laugh", 1350, 2900, 2500, flip=True)
    st.layer("rod", "near", near=True, light_scale=0.5, rims=rims(b, w=5, s=0.5, r=900))
    st.poly("rod", [(1880, -60), (1912, -60), (1840, 1400), (1806, 1400)], NIGHT_INK)
    st.set_fog(0.10, [("radial", b, 380, 2.6, BULB, 0.22)])
    st.focus, st.vignette, st.tight, st.flicker = (1200, 500), 0.52, True, 0.07
    return st.build()


@recipe(32)
def s32():
    st = Stage(night_amb())
    b = (1050, 300)
    st.light("point", b, BULB, 2.4, 420, key=True)
    st.layer("wall", "far", haze_=0.06)
    st.wall("wall", mult=1.3)
    st.layer("set", "mid")
    bulb(st, "set", b, 360)
    st.layer("tanvir", "subject", rims=rims(b, w=3, s=1.6, r=900))
    st.put("tanvir", "tanvir_profile_offer_ledger", 1560, 880, 700, flip=True)
    st.layer("matin", "near", near=True, light_scale=0.45, rims=rims(b, w=5, s=0.6, r=1000))
    st.put("matin", "matin_back_stand", 260, 2200, 1900)
    st.set_fog(0.10, [("radial", b, 360, 2.6, BULB, 0.22)])
    st.focus, st.vignette, st.tight = (1150, 540), 0.48, True
    return st.build()


@recipe(33)
def s33():
    st = Stage(night_amb())
    b = (1900, 900)
    st.light("point", b, BULB, 2.8, 900, key=True)
    st.layer("door", "far")
    st.wall("door", mult=1.0)
    st.put("door", "tin_door", 1133, 1450, 1560)
    st.cast("door", [("henchman_profile_rod_raised", 1500, 1300, 760, True)], b, scale=1.5, offset=(-260, -260), soft=3, strength=0.95)
    st.focus, st.vignette, st.tight = (1133, 500), 0.52, True
    return st.build()


@recipe(34)
def s34():
    st = Stage((0.008, 0.008, 0.010))
    b = (1000, -140)
    st.light("point", b, BULB, 1.5, 640, key=True)
    st.layer("table", "far")
    st.wall("table", color=np.array([0.11, 0.08, 0.065]), mult=1.0)
    st.layer("ledger", "subject", rims=rims(b, w=3, s=0.8, r=1200))
    st.put("ledger", "ledger_open_vouchers", 1000, 820, 620)
    st.put("ledger", "padlock_broken", 1760, 840, 230)
    st.poly("ledger", [(0, 380), (230, 360), (360, 400), (380, 470), (300, 520), (0, 560)], NIGHT_INK)
    st.focus, st.vignette, st.tight = (1133, 520), 0.5, True
    return st.build()


@recipe(35)
def s35():
    st = Stage(night_amb())
    b = (500, 200)
    st.light("point", b, BULB, 2.8, 500, key=True)
    shop_back(st, 1000, b, shelves=False, wall_mult=1.0, door_h=1100, door_x=1600)
    st.layer("matin", "subject", rims=rims(b, w=4, s=1.8, r=1200))
    st.put("matin", "matin_profile_stand", 1150, 1500, 1350, flip=True)
    st.set_fog(0.10, [("radial", b, 380, 2.6, BULB, 0.22)])
    st.focus, st.vignette, st.tight, st.flicker = (1150, 480), 0.55, True, 0.06
    return st.build()


@recipe(36)
def s36():
    st = Stage((0.003, 0.003, 0.004))
    b = (1950, 120)
    st.light("point", b, BULB, 2.2, 900, key=True)
    st.layer("void", "far", shade_=False)
    st.poly("void", [(0, 0), (LW, 0), (LW, LH), (0, LH)], NIGHT_INK * 0.5)
    st.layer("tanvir", "subject", rims=[(b, LANTERN_AMBER, 4.0, 3.4, 1800)])
    st.put("tanvir", "tanvir_profile_stand", 880, 2950, 2500)
    st.focus, st.vignette = (980, 480), 0.45
    return st.build()


@recipe(37)
def s37():
    st = Stage(night_amb())
    b = (1133, 330)
    st.light("point", b, BULB, 2.4, 420, key=True)
    shop_back(st, 880, b, shelves=True, door_h=900)
    st.layer("bulb", "mid", anim={"kind": "pendulum", "center": [1133, -60], "amp": 14, "period": 1.7})
    bulb(st, "bulb", b, 420)
    st.layer("matin", "subject", rims=rims(b, w=3, s=1.6, r=800))
    st.put("matin", "matin_profile_walk", 900, 880, 680)
    st.cast("wall", [("matin_profile_walk", 900, 880, 680, False)], b, scale=1.4, offset=(0, -40), soft=6, strength=0.8)
    st.set_fog(0.12, [("radial", b, 360, 2.6, BULB, 0.22)])
    st.focus, st.vignette, st.tight, st.flicker = (1050, 540), 0.5, True, 0.08
    return st.build()


@recipe(38)
def s38():
    st = Stage((0.03, 0.03, 0.04))
    sky = (1133, 500)
    st.light("area", (0, 300, LW, 700), np.array([0.85, 0.65, 0.45]), 0.9, 500, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.08, 0.10, 0.15), (0.30, 0.28, 0.32), (0.62, 0.45, 0.32), horizon=760)
    st.layer("road", "mid", shade_=False)
    st.poly("road", [(0, 760), (LW, 760), (LW, LH), (0, LH)], (0.05, 0.05, 0.06))
    st.poly("road", [(0, 790), (LW, 790), (LW, 860), (0, 860)], (0.18, 0.15, 0.14), 0.5)
    st.layer("cng", "subject", rims=rims((1133, 520), (0.85, 0.65, 0.45), 3, 1.2, 1200))
    st.put("cng", "raisa_profile_sit", 1040, 700, 300)
    st.put("cng", "cng", 1133, 860, 540)
    st.rain = Rain(n=380, angle=6, alpha=0.25, region=(173, 97, 2093, 1177))
    st.set_fog(0.10)
    st.pan = ((-60, 0), (40, 0))
    st.focus = (1133, 600)
    return st.build()


@recipe(39)
def s39():
    return s27()


@recipe(40)
def s40():
    st = Stage((0.012, 0.014, 0.02))
    door = (1133, 640)
    st.light("area", (870, 470, 1400, 900), np.array([1.0, 0.82, 0.55]), 2.0, 300, key=True)
    st.layer("thana", "far")
    st.wall("thana", color=np.array([0.075, 0.08, 0.095]), mult=1.0)
    st.poly("thana", [(0, 0), (LW, 0), (LW, 300), (0, 300)], (0.02, 0.025, 0.035))
    st.put("thana", "thana_front", 1133, 900, 1080)
    st.emit_poly("thana", [(989, 391), (1277, 391), (1277, 721), (989, 721)], np.array([1.0, 0.82, 0.55]) * 0.9)
    st.layer("gate", "far", shade_=False)
    for k in range(1, 6):
        x = 989 + k * 48
        st.poly("gate", [(x - 4, 391), (x + 4, 391), (x + 4, 721), (x - 4, 721)], NIGHT_INK)
    st.layer("raisa", "subject", rims=rims(door, np.array([1.0, 0.82, 0.55]), 3, 1.6, 600))
    st.put("raisa", "raisa_back_stand", 1133, 800, 300)
    st.rain = Rain(n=420, angle=8, alpha=0.3, region=(173, 97, 2093, 1177))
    st.set_fog(0.14, [("radial", door, 460, 2.0, np.array([1.0, 0.82, 0.55]), 0.20)])
    st.focus = (1133, 600)
    return st.build()


@recipe(41)
def s41():
    st = Stage(night_amb())
    st.light("area", (500, 180, 1760, 1150), COOLW, 1.8, 140, key=True)
    st.layer("door", "far", light_scale=0.4)
    st.wall("door", mult=0.8)
    st.put("door", "tin_door", 1133, 1170, 1060)
    st.layer("men", "subject", rims=rims((1133, 600), COOLW, 5, 0.9, 900))
    st.put("men", "henchman_profile_stand", 700, 880, 600)
    st.put("men", "matin_profile_stand", 1150, 880, 640, flip=True)
    st.put("men", "henchman_profile_rod", 1600, 880, 600, flip=True)
    st.set_fog(0.18, [("cone", (1133, 1120), 180, 28, 900, COOLW, 0.22), ("cone", (500, 600), 90, 8, 900, COOLW, 0.12)])
    st.motes = Motes(n=120, seed=33, region=(400, 150, 1800, 860))
    st.focus, st.vignette, st.tight = (1133, 540), 0.5, True
    return st.build()


@recipe(42)
def s42():
    st = Stage(night_amb())
    hl = (2100, 600)
    st.light("point", hl, COOLW, 2.2, 700, key=True)
    st.light("point", (900, 250), BULB, 1.2, 300)
    st.layer("wall", "far")
    st.wall("wall", mult=1.4)
    st.cast("wall", [("matin_profile_rod_raised", 1200, 880, 640, True)], hl, scale=1.5, offset=(-500, -120), soft=4, strength=0.9)
    st.layer("shelf", "subject", rims=rims(hl, COOLW, 3, 1.4, 1200),
             anim={"kind": "rotate", "center": [1300, 880], "a0": 0, "a1": 24, "t0": 2.4, "t1": 3.6})
    st.put("shelf", "shelf_jars", 1000, 880, 700)
    st.layer("tanvir", "subject", rims=rims(hl, COOLW, 3, 1.6, 1200))
    st.put("tanvir", "tanvir_profile_reach", 1650, 880, 640, flip=True)
    st.set_fog(0.14, [("cone", hl, -90, 18, 1600, COOLW, 0.14)])
    st.focus, st.vignette, st.tight = (1150, 520), 0.5, True
    return st.build()


@recipe(43)
def s43():
    st = Stage(night_amb())
    door = (1133, 560)
    st.light("area", (800, 260, 1460, 860), COOLW, 2.4, 260, key=True)
    st.layer("wall", "far")
    st.wall("wall", mult=1.0)
    st.emit_poly("wall", [(820, 270), (1440, 270), (1440, 860), (820, 860)], COOLW * 1.2)
    st.layer("people", "mid", rims=rims(door, COOLW, 3, 1.8, 700))
    for a, x, h in (("police_back_stand", 940, 560), ("raisa_back_stand", 1110, 510), ("police_back_stand", 1290, 570),
                    ("shopkeeper_back_stand", 1400, 520)):
        st.put("people", a, x, 860, h)
    st.layer("debris", "subject", rims=rims(door, COOLW, 2, 1.2, 900))
    shelf = cv2.warpAffine(load_asset("shelf_jars", 520), cv2.getRotationMatrix2D((260, 260), 78, 1.0), (520, 520))
    over(st.get("debris"), shelf, 300, 470, tint=NIGHT_INK)
    for x, y in ((820, 862), (900, 870), (1600, 866), (1700, 872), (760, 858)):
        cv2.ellipse(st.get("debris"), (x, y), (24, 14), 0, 0, 360, tuple(float(v) for v in (*NIGHT_INK, 1.0)), -1, cv2.LINE_AA)
    st.floor("debris", 860, 0.6)
    st.set_fog(0.24, [("radial", door, 600, 1.8, COOLW, 0.26)])
    st.motes = Motes(n=220, seed=34, region=(500, 150, 1800, 860), drift=(1, -2), size=(1.0, 2.6))
    st.focus = (1133, 560)
    return st.build()


@recipe(44)
def s44():
    st = Stage((0.010, 0.013, 0.018))
    torch = (1620, 560)
    st.light("point", torch, COOLW, 1.8, 420, key=True)
    st.layer("wall", "far")
    st.wall("wall", color=np.array([0.10, 0.11, 0.12]), mult=1.0)
    st.put("wall", "godown_door", 1050, 880, 820)
    st.poly("wall", [(990, 290), (1110, 290), (1110, 880), (990, 880)], (0.02, 0.02, 0.025))
    st.layer("karim", "subject", rims=rims(torch, COOLW, 3, 1.8, 900))
    st.put("karim", "karim_profile_walk", 1100, 880, 560)
    st.layer("police", "subject", rims=rims((1133, 400), COOLW, 3, 1.0, 900))
    st.put("police", "police_profile_torch", 1760, 880, 640, flip=True)
    st.rain = Rain(n=260, angle=5, alpha=0.2, region=(173, 97, 2093, 1177))
    st.set_fog(0.14, [("cone", (1500, 560), -100, 10, 900, COOLW, 0.22)])
    st.focus = (1250, 560)
    return st.build()


@recipe(45)
def s45():
    st = Stage((0.03, 0.03, 0.04))
    sun = (1500, 860)
    st.light("sun", sun, SUN, 1.3, 800, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.06, 0.08, 0.14), (0.30, 0.30, 0.38), (0.86, 0.62, 0.40), horizon=880, sun=sun, sun_r=40)
    st.layer("roofs", "mid", shade_=False, rims=rims(sun, SUN, 2, 1.0, 1400))
    over(st.get("roofs"), cv2.resize(load_asset("rooftops", 640), (LW, 640)), 0, 640)
    st.set_fog(0.12, [("radial", sun, 700, 1.8, SUN, 0.16)])
    st.pan = ((-50, 0), (40, 0))
    st.focus = (1133, 600)
    return st.build()


@recipe(46)
def s46():
    st = Stage((0.03, 0.03, 0.035))
    back = (1133, 600)
    st.light("area", (640, 220, 1630, 880), np.array([1.0, 0.86, 0.66]), 1.6, 300, key=True)
    st.layer("inside", "far", shade_=False)
    st.poly("inside", [(0, 0), (LW, 0), (LW, LH), (0, LH)], np.array([0.85, 0.70, 0.52]))
    st.put("inside", "karim_profile_stand", 1133, 880, 480, tint=NIGHT_INK)
    st.layer("shutter", "mid", rims=rims(back, np.array([1.0, 0.86, 0.66]), 2, 1.0, 900),
             anim={"kind": "translate", "d0": [0, 0], "d1": [0, -560], "t0": 0.2, "t1": 4.6})
    st.put("shutter", "shutter_panel", 1133, 880, 877)
    st.layer("frame", "mid", rims=rims(back, np.array([1.0, 0.86, 0.66]), 2, 0.8, 900))
    st.wall("frame", color=np.array([0.11, 0.09, 0.08]), mult=1.0, rough=0.2)
    st.hole("frame", [(640, 220), (1630, 220), (1630, 880), (640, 880)])
    st.poly("frame", [(0, 880), (LW, 880), (LW, LH), (0, LH)], NIGHT_INK)
    st.set_fog(0.10)
    st.motes = Motes(n=140, seed=35, region=(700, 300, 1600, 880), drift=(2, -1))
    st.focus = (1133, 560)
    return st.build()


@recipe(47)
def s47():
    st = Stage((0.05, 0.048, 0.045))
    day = (2266, 400)
    st.light("area", (1900, 100, 2266, 880), np.array([1.0, 0.92, 0.80]), 1.5, 600, key=True)
    st.layer("wall", "far", haze_=0.06)
    st.wall("wall", color=np.array([0.20, 0.17, 0.14]), mult=1.3)
    st.put("wall", "shelf_jars", 460, 880, 800)
    st.put("wall", "glass_frame", 1300, 420, 200)
    st.layer("set", "mid", rims=rims(day, np.array([1.0, 0.92, 0.8]), 2, 1.0, 1200))
    st.put("set", "chair_wood", 900, 760, 340, flip=True)
    st.layer("people", "subject", rims=rims(day, np.array([1.0, 0.92, 0.8]), 3, 1.4, 1400))
    st.put("people", "karim_profile_sit", 900, 760, 580)
    st.put("people", "tanvir_profile_walk", 1760, 880, 650, flip=True)
    st.layer("counter", "subject", rims=rims(day, np.array([1.0, 0.92, 0.8]), 2, 1.0, 1200))
    st.put("counter", "counter", 1100, 880, 280)
    st.set_fog(0.08, [("cone", (2266, 300), -80, 20, 1600, np.array([1.0, 0.92, 0.8]), 0.10)])
    st.motes = Motes(n=120, seed=36, region=(600, 150, 2000, 860), drift=(-3, -1))
    st.focus = (1150, 560)
    return st.build()


@recipe(48)
def s48():
    st = Stage((0.05, 0.045, 0.04))
    day = (2266, 100)
    st.light("point", day, np.array([1.0, 0.90, 0.75]), 2.6, 1400, key=True)
    st.layer("wall", "far", haze_=0.20, contrast=0.8)
    st.wall("wall", color=np.array([0.20, 0.17, 0.14]), mult=1.3)
    st.put("wall", "glass_frame", 1600, 360, 260)
    st.layer("counter", "mid")
    st.poly("counter", [(0, 520), (LW, 520), (LW, LH), (0, LH)], np.array([0.18, 0.13, 0.10]))
    st.layer("ledger", "subject", rims=rims(day, np.array([1.0, 0.9, 0.75]), 3, 0.8, 1600))
    st.put("ledger", "ledger_open_vouchers", 1000, 860, 430)
    st.put("ledger", "padlock", 1520, 840, 170)
    st.motes = Motes(n=60, seed=37, region=(400, 100, 2000, 860), drift=(-2, -1))
    st.focus = (1100, 600)
    return st.build()


def veranda(st, sun, horizon=880, rail=True):
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.16, 0.20, 0.27), (0.62, 0.45, 0.26), (0.95, 0.72, 0.40), horizon=horizon, sun=sun)
    st.layer("town", "far", shade_=False, haze_=0.3, contrast=0.8)
    over(st.get("town"), cv2.resize(load_asset("rooftops", 360), (LW, 360)), 0, horizon - 340, tint=NIGHT_INK)
    st.poly("town", [(0, horizon - 4), (LW, horizon - 4), (LW, LH), (0, LH)], NIGHT_INK)
    if rail:
        st.layer("rail", "mid", shade_=False, rims=rims(sun, LANTERN_AMBER, 2, 1.0, 900))
        r = cv2.resize(load_asset("veranda_railing", 300), (LW, 300), interpolation=cv2.INTER_AREA)
        over(st.get("rail"), r, 0, horizon - 120, tint=NIGHT_INK)
        st.poly("rail", [(0, horizon + 170), (LW, horizon + 170), (LW, LH), (0, LH)], NIGHT_INK)


@recipe(49)
def s49():
    st = Stage((0.05, 0.045, 0.05))
    sun = (1700, 700)
    st.light("sun", sun, SUN, 1.6, 700, key=True)
    veranda(st, sun, horizon=880)
    st.layer("people", "subject", shade_=False, rims=rims(sun, LANTERN_AMBER, 3, 1.8, 1400))
    st.put("people", "raisa_profile_glass_offer", 900, 860, 640)
    st.put("people", "chair_wood", 1550, 860, 330, tint=NIGHT_INK)
    st.put("people", "tanvir_profile_sit", 1550, 860, 600, flip=True)
    st.focus = (1200, 560)
    return st.build()


@recipe(50)
def s50():
    st = Stage((0.05, 0.045, 0.05))
    sun = (1800, 600)
    st.light("sun", sun, SUN, 1.6, 900, key=True)
    st.layer("sky", "far", shade_=False, haze_=0.15)
    st.sky("sky", (0.30, 0.25, 0.24), (0.70, 0.50, 0.30), (0.95, 0.72, 0.42), horizon=1100, sun=sun)
    st.layer("raisa", "mid", shade_=False, rims=rims(sun, LANTERN_AMBER, 3, 1.2, 1400), haze_=0.08)
    st.put("raisa", "raisa_profile_sit", 360, 1700, 1900)
    st.layer("hands", "subject", shade_=False, rims=rims(sun, LANTERN_AMBER, 3, 1.4, 1500))
    st.put("hands", "hands_cup", 1250, 1000, 760)
    st.motes = Motes(n=50, seed=38, region=(1100, 150, 1500, 600), drift=(1, -14), size=(1.0, 2.6))
    st.focus = (1200, 520)
    return st.build()


@recipe(51)
def s51():
    st = Stage((0.05, 0.045, 0.05))
    sun = (1650, 760)
    st.light("sun", sun, SUN, 1.6, 700, key=True)
    veranda(st, sun, horizon=880)
    st.layer("raisa", "subject", shade_=False, rims=rims(sun, LANTERN_AMBER, 3, 1.8, 1400))
    st.put("raisa", "chair_wood", 820, 870, 340, flip=True, tint=NIGHT_INK)
    st.put("raisa", "raisa_profile_sit", 820, 870, 620)
    st.focus = (1100, 600)
    return st.build()


@recipe(52)
def s52():
    st = Stage((0.03, 0.03, 0.04))
    glow = (1133, 600)
    st.light("sun", glow, np.array([0.9, 0.55, 0.35]), 0.9, 900, key=True)
    st.layer("sky", "far", shade_=False)
    st.sky("sky", (0.04, 0.05, 0.09), (0.18, 0.16, 0.22), (0.62, 0.38, 0.26), horizon=640, sun=None)
    st.layer("roofs", "mid", shade_=False, rims=rims(glow, np.array([0.9, 0.55, 0.35]), 2, 0.8, 1400))
    over(st.get("roofs"), cv2.resize(load_asset("rooftops", 560), (LW, 560)), 0, 440, tint=NIGHT_INK)
    st.poly("roofs", [(0, 990), (LW, 990), (LW, LH), (0, LH)], NIGHT_INK)        # town mass fills the band
    rng = np.random.default_rng(52)
    roofs_a = st.get("roofs")[..., 3]
    placed = 0
    for _ in range(400):                       # lit windows: inside solid roof, above the caption band
        x, y = rng.uniform(300, 1960), rng.uniform(640, 840)
        if all(roofs_a[int(yy), int(xx)] > 0.95 for xx, yy in ((x, y), (x + 16, y), (x, y + 20), (x + 16, y + 20))):
            st.emit_poly("roofs", [(x, y), (x + 16, y), (x + 16, y + 20), (x, y + 20)], BULB * 0.8)
            placed += 1
            if placed == 10:
                break
    st.set_fog(0.08)
    st.focus = (1133, 640)
    return st.build()


RECIPES = R
