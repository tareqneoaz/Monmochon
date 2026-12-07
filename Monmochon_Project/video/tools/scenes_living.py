"""Location: Shafiqul's sitting room (first floor). Shot setups used by the style test.

Canvas 2266x1274; the 1920x1080 frame is the centre (x 173..2093, y 97..1177).
Caption strip = frame bottom 28 % -> canvas y > 875: kept free of important elements.
"""
import os
import numpy as np
import cv2
from scene import CW, CH, hex2lin, rasterize_layers, svg_doc, PAL
from raster import rasterize
import objects as O

COLD_KEY = "#B4C0CB"      # hard afternoon window light, cold (style bible §10 confrontation)


def flat_raster(svg_items, w, h, work, name):
    p = os.path.join(work, f"flat_{name}.png")
    rasterize([dict(svg_text=svg_doc(svg_items, w, h), out=p, width=w, height=h)])
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    return im[..., 3] if im.ndim == 3 and im.shape[2] == 4 else np.ones(im.shape[:2], np.float32)


def warp_to_quad(mask, quad):
    h, w = mask.shape
    src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    H = cv2.getPerspectiveTransform(src, np.float32(quad))
    return cv2.warpPerspective(mask, H, (CW, CH), flags=cv2.INTER_LINEAR)


def poly_mask(pts):
    m = np.zeros((CH, CW), np.uint8)
    cv2.fillPoly(m, [np.round(np.float32(pts) * 4).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=2)
    return m.astype(np.float32) / 255.0


def raster_layer(name, parallax, albedo_hex, alpha, **kw):
    alb = np.broadcast_to(hex2lin(albedo_hex), (CH, CW, 3)).copy()
    return dict(name=name, parallax=parallax, _albedo=alb, _alpha=alpha.astype(np.float32), **kw)


# ------------------------------------------------------------------ WIDE: Jahangir at the photo
def wide_photo(work):
    """para 155: 'জাহাঙ্গীর চৌধুরী ছবির নিচের সোনালি তারিখটার ওপর আঙুল রেখে...' """
    floor_y = 872
    # side wall (right) in perspective with the window
    side = [(1790, -40), (CW + 40, -260), (CW + 40, CH + 200), (1790, floor_y)]
    win = [(1880, 300), (2060, 250), (2060, 830), (1880, 790)]
    side_a = poly_mask(side)
    win_a = poly_mask(win)
    grille_flat = flat_raster([O.window_grille(30, 30, 300, 700, bar=9, fill="#000")], 360, 760, work, "grille")
    grille = warp_to_quad(grille_flat, [(1880 - 18, 300 - 18), (2060 + 20, 250 - 22), (2060 + 20, 830 + 22), (1880 - 18, 790 + 18)])
    side_alpha = np.clip(side_a - win_a, 0, 1)
    side_alpha = np.maximum(side_alpha, grille * side_a)
    # aperture with bars for the projected patch (in flat space -> target quad on the back wall)
    ap_flat = np.zeros((760, 360), np.float32)
    ap_flat[30:730, 30:330] = 1.0
    ap_flat *= 1 - grille_flat
    patch_quad = [(1180, 250), (1650, 170), (1560, 880), (1010, 900)]     # grille light on the back wall
    patch_quad = [(540, 190), (1280, 140), (1170, 790), (450, 840)]
    patch = warp_to_quad(ap_flat, patch_quad)

    back_items = [O.rect(-40, -40, 1860, floor_y + 40, O.WALL)]
    back_items.append(O.framed_photo(600, 300, 250, 160))
    back_items.append(O.wall_clock(1440, 300, 64, hour=4, minute=1))
    back_items.append(O.rect(-40, floor_y - 14, 1860, 14, "#20242A"))           # skirting
    floor_items = [O.rect(-40, floor_y, CW + 80, CH - floor_y + 40, O.FLOOR)]
    fan = [O.ceiling_fan(1180, 150, 360)]
    subject = [O.person("jahangir", "pointing_profile", 1000, floor_y + 4, 600, flip=True)]
    near = [O.person("shafiqul", "seated_back", 250, 1300, 880)]

    layers = [
        dict(name="sky", kind="sky", parallax=0.2, rect=(1850, 220, 2100, 860), top="#C9D3DC", bottom="#8FA0AE",
             k_top=1.0, k_bottom=0.8),
        dict(name="back", parallax=0.5, items=back_items + floor_items, light_gain=0.55, receives_patch=True,
             patch_gain=1.0, haze=0.10),
        raster_layer("side", 0.5, "#252A31", side_alpha, light_gain=0.25, haze=0.0),
        dict(name="fan", parallax=0.6, items=fan, light_gain=0.15),
        dict(name="subject", parallax=1.0, items=subject, light_gain=0.08,
             rim=dict(dir=(1, -0.15), strength=2.2, color="#C9D3DC")),
        dict(name="near", parallax=1.6, items=near, light_gain=0.0, blur=1.6),
    ]
    scene = dict(
        layers=layers,
        lights=[dict(kind="window", rect=(1880, 250, 2060, 830), color=COLD_KEY, intensity=0.9, radius=520,
                     toward=(600, 500))],
        ambient="#2B3440", ambient_k=0.05,
        patch=dict(raw=patch, color=COLD_KEY, intensity=1.6, penumbra=4,
                   shadow=dict(layer="subject", offset=(-150, -6), scale=1.0, penumbra=9)),
        cone=dict(poly=[(1880, 300), (2060, 250), (2060, 830), (1170, 790), (450, 840), (540, 190)],
                  src=(1970, 540), end=(800, 560), color=COLD_KEY, strength=0.035, feather=120),
        fog=dict(density=0.13, var=0.07, scale=420, scatter=0.22, ambient=0.02, color="#2B3440", light_color=COLD_KEY,
                 v1=(-12, -1.5), v2=(7, 1.0), low=0.2, parallax=1.2),
        vignette=0.30, grain=0.017, void="#05070B", seed=1155,
    )
    return scene


# ------------------------------------------------------------------ DETAIL: the letter, the finger (top-down)
def detail_letter(work, dy=0):
    """opening hook / para 3: seen from above the glass table: the folded forged letter, grille sunlight
    across it, a finger landing on it and its shadow on the paper."""
    grille_flat = flat_raster([O.window_grille(30, 30, 300, 700, bar=9, fill="#000")], 360, 760, work, "grille")
    ap_flat = np.zeros((760, 360), np.float32)
    ap_flat[30:730, 30:330] = 1.0
    ap_flat *= 1 - grille_flat
    # the window's light lands on the table as a long slanted grille patch crossing the letter
    patch = warp_to_quad(ap_flat, [(560, 60 + dy), (1240, -40 + dy), (1720, 900 + dy), (980, 1010 + dy)])
    cx, cy = 1180, 520 + dy
    letter = (f'<g transform="rotate(-11 {cx} {cy})">'
              f'<rect x="{cx - 300}" y="{cy - 190}" width="600" height="380" fill="#D9D0BC" rx="3"/>'
              f'<rect x="{cx - 300}" y="{cy - 190}" width="600" height="190" fill="#C9C0AC"/>'     # upper half, angled
              f'<rect x="{cx - 300}" y="{cy - 2}" width="600" height="4" fill="#9E957F"/>'          # fold
              + "".join(f'<rect x="{cx - 250}" y="{cy + 40 + i * 34}" width="{420 - (i % 2) * 90}" height="5" fill="#B3AA95"/>'
                        for i in range(4)) +
              f'<rect x="{cx - 250}" y="{cy - 150}" width="300" height="5" fill="#ADA48F"/>'
              f'<rect x="{cx + 80}" y="{cy + 112}" width="130" height="40" fill="none" stroke="#9A8F78" stroke-width="3" rx="20"/>'
              '</g>')
    hand = [O.hand_top(1640, 390 + dy, s=2.1, ang=-23, sleeve=460)]
    table_a = np.ones((CH, CW), np.float32)
    layers = [
        raster_layer("floor", 0.3, "#0E1013", np.ones((CH, CW), np.float32), light_gain=0.05),
        raster_layer("table", 0.6, "#121820", table_a * 0.92, light_gain=0.10, receives_patch=True, patch_gain=0.18),
        dict(name="letter", parallax=0.9, items=[letter], light_gain=0.18, receives_patch=True, patch_gain=1.0),
        dict(name="subject", parallax=1.0, items=hand, light_gain=0.04,
             rim=dict(dir=(-0.6, -1), strength=1.6, color=COLD_KEY)),
    ]
    scene = dict(
        layers=layers,
        lights=[dict(kind="point", pos=(300, -300), color=COLD_KEY, intensity=0.9, radius=1100)],
        ambient="#2B3440", ambient_k=0.03,
        patch=dict(raw=patch, color=COLD_KEY, intensity=1.15, penumbra=4,
                   shadow=dict(layer="subject", offset=(46, 34), scale=1.0, penumbra=7)),
        fog=dict(density=0.07, var=0.05, scale=380, scatter=0.12, ambient=0.02, light_color=COLD_KEY, parallax=1.1),
        vignette=0.32, grain=0.017, seed=303,
    )
    return scene


# ------------------------------------------------------------------ EMOTION: alone after he leaves
def emotion_alone(work):
    """para 171: 'তিনি বেরিয়ে গেলেন। আমি স্থবির হয়ে বসে রইলাম।' — the room emptied, one chair empty."""
    floor_y = 860
    side = [(1790, -40), (CW + 40, -260), (CW + 40, CH + 200), (1790, floor_y)]
    win = [(1880, 300), (2060, 250), (2060, 830), (1880, 790)]
    side_a = poly_mask(side)
    win_a = poly_mask(win)
    grille_flat = flat_raster([O.window_grille(30, 30, 300, 700, bar=9, fill="#000")], 360, 760, work, "grille")
    grille = warp_to_quad(grille_flat, [(1862, 282), (2080, 228), (2080, 852), (1862, 808)])
    side_alpha = np.maximum(np.clip(side_a - win_a, 0, 1), grille * side_a)
    ap_flat = np.zeros((760, 360), np.float32)
    ap_flat[30:730, 30:330] = 1.0
    ap_flat *= 1 - grille_flat
    # later light: lower, longer, falling across the floor and the empty chair
    patch_quad = [(780, 300), (1530, 250), (1470, 860), (600, 880)]
    patch = warp_to_quad(ap_flat, patch_quad)
    back_items = [O.rect(-40, -40, 1860, floor_y + 40, O.WALL), O.framed_photo(380, 300, 250, 160),
                  O.wall_clock(1440, 300, 64, hour=4, minute=40), O.rect(-40, floor_y - 14, 1860, 14, "#20242A")]
    floor_items = [O.rect(-40, floor_y, CW + 80, CH - floor_y + 40, O.FLOOR)]
    furniture = [f'<g transform="translate(1230,{floor_y + 6}) scale(-3.3,3.3)">{O.chair_svg(O.INK)}</g>']   # his chair, empty, facing Shafiqul
    subject = [O.person("shafiqul", "sitting_bowed_profile", 520, floor_y + 6, 600),
               O.g(O.chair_svg(O.INK), 470, floor_y + 6, 3.3)]
    layers = [
        dict(name="sky", kind="sky", parallax=0.2, rect=(1850, 220, 2100, 860), top="#B8C3CC", bottom="#7F8E9B",
             k_top=0.75, k_bottom=0.6),
        dict(name="back", parallax=0.5, items=back_items + floor_items, light_gain=0.45, receives_patch=True, haze=0.12),
        raster_layer("side", 0.5, "#252A31", side_alpha, light_gain=0.22),
        dict(name="furniture", parallax=0.8, items=furniture, light_gain=0.06,
             rim=dict(dir=(1, -0.2), strength=1.2, color=COLD_KEY)),
        dict(name="subject", parallax=1.0, items=subject, light_gain=0.05,
             rim=dict(dir=(1, -0.2), strength=1.5, color=COLD_KEY)),
    ]
    scene = dict(
        layers=layers,
        lights=[dict(kind="window", rect=(1880, 250, 2060, 830), color=COLD_KEY, intensity=0.75, radius=520,
                     toward=(800, 700))],
        ambient="#2B3440", ambient_k=0.04,
        patch=dict(raw=patch, color=COLD_KEY, intensity=1.1, penumbra=5,
                   shadow=dict(layer="furniture", offset=(-150, -30), scale=1.0, penumbra=10)),
        cone=dict(poly=[(1880, 300), (2060, 250), (2060, 830), (1470, 860), (600, 880), (780, 300)],
                  src=(1970, 540), end=(1000, 800), color=COLD_KEY, strength=0.03, feather=120),
        fog=dict(density=0.13, var=0.07, scale=420, scatter=0.20, ambient=0.02, light_color=COLD_KEY, low=0.2,
                 parallax=1.2),
        vignette=0.34, grain=0.018, seed=171,
    )
    return scene


# ------------------------------------------------------------------ EMOTION: fists under the table
def emotion_fists(work):
    """para 145: 'আমি টেবিলের নিচে নিজের হাত মুঠো করে ফেললাম।' """
    table_under = poly_mask([(-40, -40), (CW + 40, -40), (CW + 40, 330), (-40, 360)])
    glass_edge = poly_mask([(-40, 355), (CW + 40, 325), (CW + 40, 338), (-40, 369)])
    # knees in a white panjabi, seen from the front-side, two fists resting on them
    knees = [O.path("M300,1300 C420,860 760,700 1000,690 C1180,690 1300,720 1360,760 L1440,1300 Z", O.CLOTH),
             O.path("M1180,1300 C1240,860 1520,740 1760,730 C1950,730 2060,760 2120,800 L2200,1300 Z", O.CLOTH)]
    fists = [O.fist(1020, 690, s=2.6, ang=-8), O.fist(1790, 735, s=2.5, ang=-4)]
    layers = [
        dict(name="back", parallax=0.2, items=[O.rect(-40, -40, CW + 80, CH + 80, "#101318")], light_gain=0.3, haze=0.3),
        dict(name="knees", parallax=0.8, items=knees, light_gain=0.55),
        dict(name="subject", parallax=1.0, items=fists, light_gain=0.05,
             rim=dict(dir=(-0.2, -1), strength=1.4, color=COLD_KEY)),
        raster_layer("table", 1.4, "#0A0D12", table_under, light_gain=0.05),
        raster_layer("edge", 1.4, "#8D9AA6", glass_edge, light_gain=1.0),
    ]
    scene = dict(
        layers=layers,
        lights=[dict(kind="point", pos=(700, 340), color=COLD_KEY, intensity=1.25, radius=700)],
        ambient="#2B3440", ambient_k=0.03,
        fog=dict(density=0.08, scale=240, scatter=0.12, ambient=0.02, light_color=COLD_KEY, parallax=1.0),
        vignette=0.34, grain=0.018, seed=145,
    )
    return scene


SETUPS = {"wide_photo": wide_photo, "detail_letter": detail_letter, "emotion_fists": emotion_fists,
          "emotion_alone": emotion_alone}
