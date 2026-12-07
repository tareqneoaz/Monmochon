"""Parametric scene kits for the shot list (Step 6).

Every kit returns a scene dict for scene.light_scene() + compose.ShotRenderer:
  layers  : back -> front; each {name, parallax, items(svg) | _albedo/_alpha | kind=sky, emit=hex}
  lights  : key light first
  patch   : projected window-grille light (optional), cone, fog, vignette, grain, seed
The look (light colour, fog, grain) comes from the shot's location preset (LOOKS), so the
setup table only describes content and geometry.

Canvas 2266x1274; frame = x 173..2093, y 97..1177. Caption strip = canvas y > 875:
nothing important is placed below that line.
"""
import os, functools
import numpy as np
import cv2
from scene import CW, CH, OX, OY, hex2lin, svg_doc, PAL
from raster import rasterize
import objects as O
import props as P

FX0, FY0, FX1, FY1 = OX, OY, OX + 1920, OY + 1080
CAP_Y = 875

# ------------------------------------------------------------------ looks per location preset
LOOKS = {
    #            key light colour, intensity, ambient colour, ambient k, fog density, fog scatter, grain, desat
    "liv_tue":  dict(key="#B4C0CB", k=0.9, amb="#2B3440", ak=0.05, fog=0.10, scat=0.20, grain=0.017),
    "liv_fri":  dict(key="#C7CFD4", k=0.8, amb="#3A352F", ak=0.08, fog=0.08, scat=0.16, grain=0.016),
    "ver_am":   dict(key="#C9D1D6", k=0.85, amb="#3A352F", ak=0.09, fog=0.10, scat=0.18, grain=0.016),
    "stair_am": dict(key="#C3CBD1", k=0.8, amb="#332F2B", ak=0.07, fog=0.09, scat=0.18, grain=0.016),
    "bed_day":  dict(key="#A9B6C2", k=0.8, amb="#2B3440", ak=0.05, fog=0.09, scat=0.18, grain=0.017),
    "bank08":   dict(key="#BFC8CC", k=0.75, amb="#2F363D", ak=0.09, fog=0.16, scat=0.16, grain=0.022, desat=0.35),
    "ext08":    dict(key="#8C9BAA", k=0.7, amb="#2B3440", ak=0.06, fog=0.16, scat=0.20, grain=0.022, desat=0.35),
    "mem_now":  dict(key="#A9B6C2", k=0.8, amb="#2B3440", ak=0.05, fog=0.12, scat=0.18, grain=0.018),
    "lane_dusk": dict(key="#6F7F8E", k=0.7, amb="#2B3440", ak=0.06, fog=0.20, scat=0.24, grain=0.018, warm="#B88A4A"),
    "hab":      dict(key="#C29A5E", k=1.0, amb="#2A2622", ak=0.05, fog=0.14, scat=0.22, grain=0.018),
    "din_amber": dict(key="#D4A25A", k=1.0, amb="#2E2620", ak=0.06, fog=0.06, scat=0.16, grain=0.016),
    "bed_night": dict(key="#8FA2B5", k=0.6, amb="#1C222A", ak=0.04, fog=0.08, scat=0.16, grain=0.018),
    "gate_tue": dict(key="#C2CBD3", k=0.95, amb="#2B3440", ak=0.05, fog=0.07, scat=0.18, grain=0.017),
    "storm":    dict(key="#7A8794", k=0.7, amb="#252C34", ak=0.06, fog=0.22, scat=0.24, grain=0.018),
    "cng":      dict(key="#C9CFD4", k=0.8, amb="#1C222A", ak=0.04, fog=0.22, scat=0.26, grain=0.019),
    "hab_night": dict(key="#BF955C", k=1.0, amb="#221F1C", ak=0.04, fog=0.18, scat=0.24, grain=0.019, flicker=0.025),
    "lane_rain": dict(key="#B08950", k=0.9, amb="#1C222A", ak=0.05, fog=0.24, scat=0.26, grain=0.019, rain=0.5),
    "home_8pm": dict(key="#A9B6C2", k=0.6, amb="#161A20", ak=0.04, fog=0.08, scat=0.18, grain=0.019),
    "ver_rain": dict(key="#8696A6", k=0.7, amb="#1A2028", ak=0.05, fog=0.22, scat=0.24, grain=0.019, rain=0.8),
    "din_cold": dict(key="#C7D0D8", k=1.0, amb="#1E242B", ak=0.04, fog=0.05, scat=0.14, grain=0.017),
    "din_night": dict(key="#9AA8B6", k=0.85, amb="#161A20", ak=0.04, fog=0.06, scat=0.14, grain=0.018),
    "dawn":     dict(key="#7F93AD", k=0.75, amb="#1A2029", ak=0.05, fog=0.10, scat=0.18, grain=0.018),
    "hall":     dict(key="#D0D6DA", k=0.75, amb="#2A2622", ak=0.07, fog=0.08, scat=0.16, grain=0.017),
    "hall_gate": dict(key="#D3D8DC", k=0.95, amb="#2B3440", ak=0.05, fog=0.07, scat=0.18, grain=0.017),
    "street":   dict(key="#D79A45", k=1.0, amb="#202631", ak=0.06, fog=0.10, scat=0.22, grain=0.018),
}


def look_for(shot):
    L = dict(LOOKS[shot["location_key"]])
    L["vignette"] = shot["vignette"]
    L["seed"] = int(shot["id"][1:]) * 7 + 11
    return L


# ------------------------------------------------------------------ helpers
@functools.lru_cache(maxsize=4)
def grille_aperture(bar=9):
    """flat 360x760 window aperture with the diamond grille removed (1 = light passes)."""
    work = "/tmp/claude-0/-home-user-Monmochon/614e17c0-2a1f-5a0f-955a-6c9575eb8bda/scratchpad/kit_cache"
    os.makedirs(work, exist_ok=True)
    p = os.path.join(work, f"grille_{bar}.png")
    if not os.path.exists(p):
        rasterize([dict(svg_text=svg_doc([O.window_grille(30, 30, 300, 700, bar=bar, fill="#000")], 360, 760),
                        out=p, width=360, height=760)])
    im = cv2.imread(p, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    gr = im[..., 3]
    ap = np.zeros((760, 360), np.float32)
    ap[30:730, 30:330] = 1.0
    return ap * (1 - gr), gr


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


def fog_cfg(L, density=None, low=0.2, **kw):
    d = dict(density=L["fog"] if density is None else density, var=0.07, scale=420, scatter=L["scat"], ambient=0.02,
             color="#2B3440", light_color=L["key"], v1=(-12, -1.5), v2=(7, 1.0), low=low, parallax=1.2)
    d.update(kw)
    return d


def finish_scene(L, layers, lights, **kw):
    sc = dict(layers=layers, lights=lights, ambient=L["amb"], ambient_k=L["ak"], fog=fog_cfg(L),
              vignette=L["vignette"], grain=L["grain"], seed=L["seed"], void="#05070B")
    if L.get("flicker"):
        sc["flicker"] = dict(amp=L["flicker"], hz=0.9)
    if L.get("rain"):
        sc["rain"] = dict(strength=L["rain"])
    if L.get("desat"):
        sc["desat"] = L["desat"]
    lo = kw.pop("layer_opts", None)
    sc.update(kw)
    if lo:
        for Ly in layers:
            Ly.update(lo.get(Ly["name"], {}))
    return sc


def rim_dir(light_xy, subject_xy):
    dx, dy = light_xy[0] - subject_xy[0], light_xy[1] - subject_xy[1]
    n = max(1e-6, (dx * dx + dy * dy) ** 0.5)
    return (dx / n, dy / n)


def fig(name, pose, x, ground, h, flip=False):
    return O.person(name, pose, x, ground, h, flip=flip)


# ------------------------------------------------------------------ KIT: room lit by a side-wall window
def side_window_room(L, *, floor_y=860, back=(), floor_items=(), mid=(), subject=(), near=(),
                     patch_quad=((540, 190), (1280, 140), (1170, 790), (450, 840)), shadow=None,
                     shadow_layer="subject", wall=O.WALL, floor=O.FLOOR, win=((1880, 300), (2060, 250), (2060, 830), (1880, 790)),
                     sky=("#C9D3DC", "#8FA0AE"), key_k=None, patch_k=1.6, cone=True, rim_k=2.0, mirror=False,
                     subject_center=(1000, 500), far=None, fog_density=None, **extra):
    """the sitting-room/bedroom geometry of the style test: a side wall on the right with a grilled
    window; its light lands on the back wall as a projected grille patch."""
    side = [(1790, -40), (CW + 40, -260), (CW + 40, CH + 200), (1790, floor_y)]
    side_a = poly_mask(side)
    win_a = poly_mask(win)
    ap, gr = grille_aperture()
    wq = [(win[0][0] - 18, win[0][1] - 18), (win[1][0] + 20, win[1][1] - 22), (win[2][0] + 20, win[2][1] + 22), (win[3][0] - 18, win[3][1] + 18)]
    grille = warp_to_quad(gr, wq)
    side_alpha = np.maximum(np.clip(side_a - win_a, 0, 1), grille * side_a)
    patch = warp_to_quad(ap, patch_quad) if patch_quad else None
    wx = (win[0][0] + win[1][0]) / 2
    wy = (win[0][1] + win[2][1]) / 2
    back_items = [O.rect(-40, -40, 1860, floor_y + 40, wall)] + list(back) + [O.rect(-40, floor_y - 14, 1860, 14, "#20242A")]
    floor_l = [O.rect(-40, floor_y, CW + 80, CH - floor_y + 40, floor)] + list(floor_items)
    layers = [dict(name="sky", kind="sky", parallax=0.2, rect=(1850, 200, 2100, 880), top=sky[0], bottom=sky[1],
                   k_top=1.0, k_bottom=0.8)]
    if far:
        layers.append(dict(name="far", parallax=0.25, items=far, light_gain=0.0, emit_through=True))
    layers += [dict(name="back", parallax=0.5, items=back_items + floor_l, light_gain=0.55, receives_patch=True, patch_gain=1.0, haze=0.10),
               raster_layer("side", 0.5, "#252A31", side_alpha, light_gain=0.25)]
    rd = rim_dir((wx, wy), subject_center)
    if mid:
        layers.append(dict(name="mid", parallax=0.8, items=list(mid), light_gain=0.08, rim=dict(dir=rd, strength=rim_k * 0.6, color=L["key"])))
    if subject:
        layers.append(dict(name="subject", parallax=1.0, items=list(subject), light_gain=0.06, rim=dict(dir=rd, strength=rim_k, color=L["key"])))
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=1.6))
    k = L["k"] if key_k is None else key_k
    sc = finish_scene(L, layers, [dict(kind="window", rect=(win[0][0], win[1][1], win[1][0], win[2][1]), color=L["key"], intensity=k,
                                       radius=520, toward=(patch_quad[0][0] if patch_quad else 600, 500))], **extra)
    if patch is not None:
        sc["patch"] = dict(raw=patch, color=L["key"], intensity=patch_k, penumbra=4)
        if shadow:
            sc["patch"]["shadow"] = dict(layer=shadow_layer, offset=shadow, scale=1.0, penumbra=9)
        if cone:
            sc["cone"] = dict(poly=[win[0], win[1], win[2], patch_quad[2], patch_quad[3], patch_quad[0]], src=(wx, wy),
                              end=((patch_quad[0][0] + patch_quad[2][0]) / 2, 560), color=L["key"], strength=0.032, feather=120)
    if fog_density is not None:
        sc["fog"]["density"] = fog_density
    sc["mirror"] = mirror
    return sc


# ------------------------------------------------------------------ KIT: room with a window in the back wall (silhouettes against it)
def back_window_room(L, *, floor_y=860, win=(820, 220, 620, 560), back=(), floor_items=(), mid=(), subject=(), near=(),
                     sky=("#B9C5CF", "#7F909F"), wall=O.WALL_D, floor=O.FLOOR, key_k=None, patch_k=1.3, floor_patch=True,
                     rim_k=1.8, mirror=False, bars="grille", far=None, sky_k=1.0, fog_density=None, **extra):
    x, y, w, h = win
    ap, gr = grille_aperture()
    if bars == "panels":
        n = max(2, round(w / (h * 0.55)))
        pw = w / n
        items_win = "".join(O.window_grille(x + i * pw + 10, y, pw - 20, h, bar=8, fill=O.INK) for i in range(n))
        ap = np.tile(ap, (1, n))
        bars = "grille"
    elif bars == "grille":
        items_win = O.window_grille(x, y, w, h, bar=10, fill=O.INK)
    if bars != "grille":
        items_win = (
        P.rect(x - 14, y - 14, w + 28, 14, O.INK) + P.rect(x - 14, y + h, w + 28, 16, O.INK) + P.rect(x - 14, y, 14, h, O.INK)
            + P.rect(x + w, y, 14, h, O.INK) + P.rect(x + w / 2 - 6, y, 12, h, O.INK))
    wall_a = np.ones((CH, CW), np.float32)
    wall_a[int(y):int(y + h), int(x):int(x + w)] = 0
    wall_a[int(floor_y):, :] = 0
    back_items = list(back) + [items_win, O.rect(-40, floor_y - 14, CW + 80, 14, "#20242A")]
    layers = [dict(name="sky", kind="sky", parallax=0.2, rect=(x - 4, y - 4, x + w + 4, y + h + 4), top=sky[0], bottom=sky[1],
                   k_top=sky_k, k_bottom=sky_k * 0.8)]
    if far:
        layers.append(dict(name="far", parallax=0.25, items=far, light_gain=0.0, emit_through=True))
    layers += [raster_layer("wall", 0.5, wall, wall_a, light_gain=0.5, haze=0.10),
               dict(name="back", parallax=0.5, items=back_items, light_gain=0.4, haze=0.08),
               dict(name="floor", parallax=0.5, items=[O.rect(-40, floor_y, CW + 80, CH - floor_y + 40, floor)] + list(floor_items),
                    light_gain=0.6, receives_patch=True, patch_gain=1.0)]
    rd = (0.0, -1.0)
    if mid:
        layers.append(dict(name="mid", parallax=0.8, items=list(mid), light_gain=0.06, rim=dict(dir=rd, strength=rim_k * 0.6, color=L["key"])))
    if subject:
        layers.append(dict(name="subject", parallax=1.0, items=list(subject), light_gain=0.05,
                           rim=dict(dir=rd, strength=rim_k, color=L["key"], use_field=True)))
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=1.6))
    k = L["k"] if key_k is None else key_k
    sc = finish_scene(L, layers, [dict(kind="window", rect=(x, y, x + w, y + h), color=L["key"], intensity=k, radius=560,
                                       toward=(x + w / 2, floor_y + 300))], **extra)
    if floor_patch:
        quad = [(x - 60, floor_y + 20), (x + w + 60, floor_y + 20), (x + w + 520, CH + 60), (x - 520, CH + 60)]
        sc["patch"] = dict(raw=warp_to_quad(ap, quad), color=L["key"], intensity=patch_k, penumbra=5)
        if subject:
            sc["patch"]["shadow"] = dict(layer="subject", offset=(0, 160), scale=1.0, penumbra=14)
    if fog_density is not None:
        sc["fog"]["density"] = fog_density
    sc["mirror"] = mirror
    return sc


# ------------------------------------------------------------------ KIT: room lit by a practical point light (bulb, pendant, tube, flame)
def point_room(L, *, light_xy, fixture="", glow="", floor_y=880, back=(), floor_items=(), mid=(), subject=(), near=(),
               wall=O.WALL_D, floor=O.FLOOR, radius=520, key_k=None, emit_k=4.0, rim_k=1.8, mirror=False, cone_down=None,
               glow_col=None, backdrop=None, fog_density=None, second=None, **extra):
    back_items = [O.rect(-40, -40, CW + 80, floor_y + 40, wall)] + list(back) + [O.rect(-40, floor_y - 12, CW + 80, 12, "#1C1F24")]
    layers = []
    if backdrop:
        layers.append(backdrop)
    layers += [dict(name="back", parallax=0.5, items=back_items, light_gain=1.0, haze=0.10),
               dict(name="floor", parallax=0.5, items=[O.rect(-40, floor_y, CW + 80, CH - floor_y + 40, floor)] + list(floor_items), light_gain=1.0)]
    if fixture:
        layers.append(dict(name="fixture", parallax=0.6, items=[fixture], light_gain=0.0))
    if glow:
        layers.append(dict(name="glow", parallax=0.6, items=[glow], emit=glow_col or L["key"], emit_k=emit_k))
    sxy = light_xy
    if mid:
        layers.append(dict(name="mid", parallax=0.8, items=list(mid), light_gain=0.25,
                           rim=dict(dir=rim_dir(sxy, (1133, 560)), strength=rim_k * 0.6, color=L["key"])))
    if subject:
        layers.append(dict(name="subject", parallax=1.0, items=list(subject), light_gain=0.08,
                           rim=dict(dir=rim_dir(sxy, (1133, 600)), strength=rim_k, color=L["key"])))
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=1.6))
    lights = [dict(kind="point", pos=light_xy, color=L["key"], intensity=L["k"] if key_k is None else key_k, radius=radius)]
    if second:
        lights.append(second)
    sc = finish_scene(L, layers, lights, **extra)
    if cone_down:
        x, y = light_xy
        w0, w1, y1 = cone_down
        sc["cone"] = dict(poly=[(x - w0, y), (x + w0, y), (x + w1, y1), (x - w1, y1)], src=(x, y), end=(x, y1),
                          color=L["key"], strength=0.05, feather=90)
    if fog_density is not None:
        sc["fog"]["density"] = fog_density
    sc["mirror"] = mirror
    return sc


# ------------------------------------------------------------------ KIT: top-down detail on a surface
def top_down(L, *, surface="#15191E", items=(), hands=(), light="patch", patch_quad=None, light_xy=(300, -300),
             radius=1100, patch_k=1.15, hand_shadow=(46, 34), surface_gain=0.12, key_k=None, mirror=False, glow="",
             glow_col=None, emit_k=4.0, items_patch_gain=1.0, under=None, fog_density=None, rim_k=1.4, **extra):
    layers = [raster_layer("surface", 0.6, surface, np.ones((CH, CW), np.float32), light_gain=surface_gain,
                           receives_patch=light == "patch", patch_gain=0.2)]
    if under:
        layers.insert(0, under)
    layers.append(dict(name="objects", parallax=0.9, items=list(items), light_gain=0.22 if light == "patch" else 1.0,
                       receives_patch=light == "patch", patch_gain=items_patch_gain))
    if glow:
        layers.append(dict(name="glow", parallax=0.9, items=[glow], emit=glow_col or L["key"], emit_k=emit_k))
    if hands:
        layers.append(dict(name="subject", parallax=1.0, items=list(hands), light_gain=0.04,
                           rim=dict(dir=rim_dir(light_xy, (1133, 637)), strength=rim_k, color=L["key"])))
    lights = [dict(kind="point", pos=light_xy, color=L["key"], intensity=L["k"] if key_k is None else key_k, radius=radius)]
    sc = finish_scene(L, layers, lights, layer_opts=extra.pop("layer_opts", None))
    if light == "patch":
        ap, _ = grille_aperture()
        q = patch_quad or [(560, 60), (1240, -40), (1720, 900), (980, 1010)]
        sc["patch"] = dict(raw=warp_to_quad(ap, q), color=L["key"], intensity=patch_k, penumbra=4)
        if hands:
            sc["patch"]["shadow"] = dict(layer="subject", offset=hand_shadow, scale=1.0, penumbra=7)
    sc["fog"] = fog_cfg(L, density=(L["fog"] * 0.6 if fog_density is None else fog_density), scale=380, low=0.0)
    sc.update(extra)
    sc["mirror"] = mirror
    return sc


# ------------------------------------------------------------------ KIT: close-up silhouette against a light shape
def close_up(L, *, bg="window", subject=(), mid=(), near=(), light_xy=(1500, 400), bg_items=(), bg_rect=(1300, 120, 2140, 1000),
             wall=O.WALL_D, key_k=None, rim_k=2.4, patch_quad=None, sky=("#C9D3DC", "#8FA0AE"), mirror=False, glow="",
             glow_col=None, emit_k=4.0, radius=700, fog_density=None, subject_xy=(900, 560), props=(), front=(), **extra):
    """bg: 'window' (bright grilled window behind), 'patch' (grille light patch on a wall), 'door' (bright slab),
    'dark' (wall lit by a point light only)."""
    layers = []
    x0, y0, x1, y1 = bg_rect
    if bg in ("window", "door"):
        layers.append(dict(name="sky", kind="sky", parallax=0.2, rect=bg_rect, top=sky[0], bottom=sky[1], k_top=1.0, k_bottom=0.8))
        wa = np.ones((CH, CW), np.float32)
        wa[int(y0):int(y1), int(x0):int(x1)] = 0
        layers.append(raster_layer("wall", 0.4, wall, wa, light_gain=0.35, haze=0.15))
        if bg == "window":
            ap, gr = grille_aperture()
            grille = warp_to_quad(gr, [(x0 - 20, y0 - 20), (x1 + 20, y0 - 20), (x1 + 20, y1 + 20), (x0 - 20, y1 + 20)])
            layers.append(raster_layer("grille", 0.4, O.INK, grille, light_gain=0.0))
    else:
        layers.append(raster_layer("wall", 0.4, wall, np.ones((CH, CW), np.float32), light_gain=0.6, haze=0.12,
                                   receives_patch=bg == "patch", patch_gain=1.0))
    if bg_items:
        layers.append(dict(name="bgitems", parallax=0.45, items=list(bg_items), light_gain=0.4, haze=0.1))
    if glow:
        layers.append(dict(name="glow", parallax=0.5, items=[glow], emit=glow_col or L["key"], emit_k=emit_k))
    rd = rim_dir(light_xy, subject_xy)
    if mid:
        layers.append(dict(name="mid", parallax=0.8, items=list(mid), light_gain=0.06, rim=dict(dir=rd, strength=rim_k * 0.6, color=L["key"])))
    if subject:
        layers.append(dict(name="subject", parallax=1.0, items=list(subject), light_gain=0.04,
                           rim=dict(dir=rd, strength=rim_k, color=L["key"], widths=(2.0, 4.0, 6.0))))
    if props:      # pale held objects (paper, card, file): lit, in front of the body
        layers.append(dict(name="props", parallax=1.0, items=list(props), light_gain=0.9, rim=dict(dir=rd, strength=0.6, color=L["key"])))
    if front:      # the hands holding them
        layers.append(dict(name="front", parallax=1.0, items=list(front), light_gain=0.04,
                           rim=dict(dir=rd, strength=rim_k, color=L["key"], widths=(2.0, 4.0, 6.0))))
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=2.0))
    kind = "window" if bg in ("window", "door") else "point"
    lt = (dict(kind="window", rect=bg_rect, color=L["key"], intensity=L["k"] if key_k is None else key_k, radius=radius)
          if kind == "window" else dict(kind="point", pos=light_xy, color=L["key"], intensity=L["k"] if key_k is None else key_k, radius=radius))
    sc = finish_scene(L, layers, [lt], **extra)
    if bg == "patch":
        ap, _ = grille_aperture()
        q = patch_quad or [(1100, 60), (1900, 20), (1850, 1000), (1000, 1060)]
        sc["patch"] = dict(raw=warp_to_quad(ap, q), color=L["key"], intensity=1.4, penumbra=5)
        if subject:
            sc["patch"]["shadow"] = dict(layer="subject", offset=(140, 10), scale=1.0, penumbra=12)
    sc["fog"] = fog_cfg(L, density=(L["fog"] * 0.7 if fog_density is None else fog_density), low=0.0)
    sc["mirror"] = mirror
    return sc


# ------------------------------------------------------------------ KIT: exterior (sky + far + mid + subject + near)
def exterior(L, *, sky=("#3A4654", "#6F7F8E"), sky_rect=(0, 0, CW, 900), far=(), back=(), mid=(), subject=(), near=(),
             ground_y=900, ground="#1A1C1F", lights=None, glows=(), glow_col=None, emit_k=4.0, far_dark=0.65, rim_k=1.6,
             key_xy=(1133, -200), mirror=False, fog_density=None, back_gain=0.6, back_haze=0.18, mid_gain=0.3, **extra):
    layers = [dict(name="sky", kind="sky", parallax=0.15, rect=sky_rect, top=sky[0], bottom=sky[1], k_top=1.0, k_bottom=1.0)]
    if far:
        layers.append(dict(name="far", parallax=0.25, items=list(far), light_gain=0.15, haze=0.45))
    layers.append(dict(name="back", parallax=0.5, items=[O.rect(-40, ground_y, CW + 80, CH - ground_y + 40, ground)] + list(back),
                       light_gain=back_gain, haze=back_haze))
    for i, (gsvg, gcol, gk) in enumerate(glows):
        layers.append(dict(name=f"glow{i}", parallax=0.5, items=[gsvg], emit=gcol, emit_k=gk, blur=2.5))
    rd = rim_dir(key_xy, (1133, 560))
    if mid:
        layers.append(dict(name="mid", parallax=0.8, items=list(mid), light_gain=mid_gain, rim=dict(dir=rd, strength=rim_k * 0.6, color=L["key"])))
    if subject:
        layers.append(dict(name="subject", parallax=1.0, items=list(subject), light_gain=0.06, rim=dict(dir=rd, strength=rim_k, color=L["key"])))
    if near:
        layers.append(dict(name="near", parallax=1.6, items=list(near), light_gain=0.0, blur=1.8))
    lt = lights or [dict(kind="point", pos=key_xy, color=L["key"], intensity=L["k"], radius=1400)]
    sc = finish_scene(L, layers, lt, **extra)
    if fog_density is not None:
        sc["fog"]["density"] = fog_density
    sc["mirror"] = mirror
    return sc
