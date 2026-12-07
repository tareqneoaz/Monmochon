"""Scene -> lit layers (the look engine).

A scene is a stack of SVG layers (albedo) + motivated lights. Lighting is computed in
linear light with numpy/OpenCV:
  * one key light per shot (window = area light, lamp/bulb = point light), smooth falloff
  * window light patch: the window aperture (with its grille) projected onto floor/wall
  * rim light on the subject layer from its alpha mask, on the side facing the light
  * depth cues: far layers hazed toward Slate Fog, near layer softened and kept darkest
  * an optional volumetric cone (gradient + distance-transform falloff, no blur glow)
Output per layer: float32 linear premultiplied RGBA at canvas size (2266x1274),
saved as 16-bit PNG (straight alpha, sRGB-encoded) by save_layers().
"""
import hashlib, json, math, os
import numpy as np
import cv2
from raster import rasterize

CW, CH = 2266, 1274            # 118 % canvas
FW, FH = 1920, 1080
OX, OY = (CW - FW) // 2, (CH - FH) // 2

PAL = {
    "ink": "#070A10", "charcoal": "#15181D", "slate": "#2B3440", "moon": "#7E93A6",
    "amber": "#C8913F", "sindoor": "#7A2420", "bone": "#F1EBDD",
}


def hex2lin(h):
    h = h.lstrip("#")
    c = np.array([int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)], np.float32)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4).astype(np.float32)


def srgb2lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).astype(np.float32)


def lin2srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055).astype(np.float32)


# ------------------------------------------------------------------ geometry fields
_YY, _XX = None, None


def grid():
    global _YY, _XX
    if _YY is None:
        _YY, _XX = np.mgrid[0:CH, 0:CW].astype(np.float32)
    return _YY, _XX


def dist_to_rect(x0, y0, x1, y1):
    yy, xx = grid()
    dx = np.maximum(np.maximum(x0 - xx, 0), xx - x1)
    dy = np.maximum(np.maximum(y0 - yy, 0), yy - y1)
    return np.sqrt(dx * dx + dy * dy)


def dist_to_point(x, y):
    yy, xx = grid()
    return np.sqrt((xx - x) ** 2 + (yy - y) ** 2)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def light_field(light):
    """scalar falloff field (0..1-ish) for one light"""
    if light["kind"] == "window":
        x0, y0, x1, y1 = light["rect"]
        d = dist_to_rect(x0, y0, x1, y1)
        f = 1.0 / (1.0 + (d / light["radius"]) ** 2)
        # light travels into the room along its direction: brighten the side it falls toward
        if "toward" in light:
            yy, xx = grid()
            tx, ty = light["toward"]
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            vx, vy = tx - cx, ty - cy
            l = math.hypot(vx, vy)
            proj = ((xx - cx) * vx + (yy - cy) * vy) / (l * l)
            f = f * (0.55 + 0.45 * smoothstep(-0.3, 0.6, proj))
        return f
    if light["kind"] == "point":
        d = dist_to_point(*light["pos"])
        return 1.0 / (1.0 + (d / light["radius"]) ** 2)
    raise ValueError(light["kind"])


def soft_poly_mask(pts, feather):
    """polygon mask with a smooth edge from a distance transform (no blur)"""
    m = np.zeros((CH, CW), np.uint8)
    cv2.fillPoly(m, [np.round(np.array(pts)).astype(np.int32)], 255)
    inside = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    return smoothstep(0, feather, inside)


# ------------------------------------------------------------------ noise
def tile_noise(n, scale, seed):
    """periodic (tileable) smooth noise via FFT filtering, values ~N(0,1)"""
    rng = np.random.default_rng(seed)
    w = rng.standard_normal((n, n)).astype(np.float32)
    fy = np.fft.fftfreq(n)[:, None]
    fx = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    amp = np.exp(-(f * scale) ** 2)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * amp)).astype(np.float32)
    return out / (out.std() + 1e-6)


# ------------------------------------------------------------------ rasterising svg layers
def svg_doc(items, w=CW, h=CH):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            + "".join(items) + "</svg>")


def rasterize_layers(layers, workdir):
    os.makedirs(workdir, exist_ok=True)
    jobs = []
    for L in layers:
        if L.get("items"):
            L["_png"] = os.path.join(workdir, f"raw_{L['name']}.png")
            jobs.append(dict(svg_text=svg_doc(L["items"]), out=L["_png"], width=CW, height=CH))
    rasterize(jobs)
    for L in layers:
        if L.get("items"):
            im = cv2.imread(L["_png"], cv2.IMREAD_UNCHANGED)
            if im.ndim == 2:
                im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGRA)
            elif im.shape[2] == 3:
                im = cv2.cvtColor(im, cv2.COLOR_BGR2BGRA)
            rgba = im[..., [2, 1, 0, 3]].astype(np.float32) / 255.0
            L["_albedo"] = srgb2lin(rgba[..., :3])
            L["_alpha"] = rgba[..., 3]


# ------------------------------------------------------------------ lighting
def rim_mask(alpha, direction, widths=(1.0, 2.0, 3.0)):
    """edge of the mask that faces the light: alpha * (1 - alpha shifted from the light side)"""
    dx, dy = direction
    acc = np.zeros_like(alpha)
    for w in widths:
        M = np.float32([[1, 0, -dx * w], [0, 1, -dy * w]])     # sample the pixel on the light side
        sh = cv2.warpAffine(alpha, M, (CW, CH), flags=cv2.INTER_LINEAR, borderValue=0)
        acc += alpha * (1 - sh)
    return np.clip(acc / len(widths), 0, 1)


def light_scene(scene):
    """returns list of (name, parallax, premult linear RGBA float32) + extra fields for fog/cone"""
    lights = scene["lights"]
    key = lights[0]
    fields = [light_field(l) for l in lights]
    E = np.zeros((CH, CW, 3), np.float32)
    for l, f in zip(lights, fields):
        E += f[..., None] * hex2lin(l["color"]) * l["intensity"]
    amb = hex2lin(scene.get("ambient", PAL["slate"])) * scene.get("ambient_k", 0.25)
    fog_col = hex2lin(scene.get("fog_color", PAL["slate"]))
    # window patch (aperture with grille projected onto the receiving surfaces)
    patch = None
    if scene.get("patch"):
        p = scene["patch"]
        if p.get("raw") is not None:
            patch = p["raw"].astype(np.float32).copy()
        else:
            ap = np.zeros((CH, CW), np.float32)
            x0, y0, x1, y1 = p["aperture"]
            ap[int(y0):int(y1), int(x0):int(x1)] = 1.0
            src = np.float32([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
            Hm = cv2.getPerspectiveTransform(src, np.float32(p["target"]))
            patch = cv2.warpPerspective(ap, Hm, (CW, CH), flags=cv2.INTER_LINEAR)
        k = int(p.get("penumbra", 6)) * 2 + 1
        patch = cv2.GaussianBlur(patch, (k, k), 0)       # penumbra of an area light, not a glow
        sh = p.get("shadow")
        if sh:
            src_l = next(L for L in scene["layers"] if L["name"] == sh["layer"])
            a = src_l["_alpha"]
            dx, dy = sh["offset"]
            sc = sh.get("scale", 1.0)
            M = np.float32([[sc, 0, dx], [0, sc, dy]])
            shadow = cv2.warpAffine(a, M, (CW, CH), flags=cv2.INTER_LINEAR)
            k2 = int(sh.get("penumbra", 8)) * 2 + 1
            shadow = cv2.GaussianBlur(shadow, (k2, k2), 0)
            patch = patch * (1 - 0.92 * shadow)
        patch = patch[..., None] * hex2lin(p["color"]) * p["intensity"]
    out = []
    for L in scene["layers"]:
        name = L["name"]
        if L.get("kind") == "sky":
            rgba = sky_layer(L)
            out.append((name, L["parallax"], rgba))
            continue
        if "_alpha" not in L:
            continue
        a = L["_alpha"]
        if L.get("emit"):                     # emissive (bulb glass, lamp, glow of a phone): not lit, it lights
            col = np.broadcast_to(hex2lin(L["emit"]) * L.get("emit_k", 4.0), (CH, CW, 3))
            pm = np.concatenate([col * a[..., None], a[..., None]], axis=-1)
            out.append((name, L["parallax"], pm.astype(np.float32)))
            continue
        alb = L["_albedo"]
        gain = L.get("light_gain", 1.0)
        irr = amb + E * gain
        if patch is not None and L.get("receives_patch"):
            irr = irr + patch * L.get("patch_gain", 1.0)
        col = alb * irr
        haze = L.get("haze", 0.0)
        if haze > 0:
            f0 = fields[0][..., None]
            col = col * (1 - haze) + fog_col * (0.04 + 0.5 * f0 * key["intensity"] * 0.12) * haze
        if L.get("rim"):
            r = L["rim"]
            d = r["dir"]
            n = math.hypot(*d)
            rm = rim_mask(a, (d[0] / n, d[1] / n), r.get("widths", (1.5, 3.0, 4.5)))
            rf = fields[0] if r.get("use_field", True) else 1.0
            col = col + rm[..., None] * hex2lin(r.get("color", key["color"])) * r.get("strength", 0.6) * \
                (rf[..., None] if isinstance(rf, np.ndarray) else rf)
        pm = np.concatenate([col * a[..., None], a[..., None]], axis=-1)
        if L.get("blur"):
            s = L["blur"]
            pm = cv2.GaussianBlur(pm, (0, 0), s)
        if L.get("opacity", 1.0) != 1.0:
            pm = pm * L["opacity"]
        out.append((name, L["parallax"], pm.astype(np.float32)))
    extras = {"field": fields[0], "E": E, "key": key}
    if scene.get("mirror"):                   # build once, flip the lit result (exact for this lighting model)
        out = [(n, p, np.ascontiguousarray(pm[:, ::-1])) for n, p, pm in out]
        extras = {k: (np.ascontiguousarray(v[:, ::-1]) if isinstance(v, np.ndarray) else v) for k, v in extras.items()}
    return out, extras


def sky_layer(L):
    """emissive backdrop (what is seen through a window/door): vertical gradient inside a rect mask."""
    x0, y0, x1, y1 = L["rect"]
    yy, xx = grid()
    t = np.clip((yy - y0) / max(1, (y1 - y0)), 0, 1)[..., None]
    top, bot = hex2lin(L["top"]) * L.get("k_top", 1.0), hex2lin(L["bottom"]) * L.get("k_bottom", 1.0)
    col = top * (1 - t) + bot * t
    # the backdrop fills the whole canvas (gradient clamped outside its rect): it sits behind every
    # opening, so a slower-moving sky can never slide off the edge of a window, door or lane under a camera move
    m = np.ones((CH, CW), np.float32)
    if L.get("shapes_png") is not None:      # far silhouettes in the sky (trees, roofs): hazed, darker
        s = L["shapes_png"]
        col = col * (1 - s[..., None] * L.get("shape_dark", 0.55))
    return np.concatenate([col * m[..., None], m[..., None]], axis=-1).astype(np.float32)


# ------------------------------------------------------------------ io
def save_layers(lit, outdir, meta):
    os.makedirs(outdir, exist_ok=True)
    index = []
    for name, par, pm in lit:
        a = pm[..., 3:4]
        rgb = np.where(a > 1e-5, pm[..., :3] / np.maximum(a, 1e-5), 0)
        gain = float(max(1.0, rgb.max()))      # emissive layers exceed 1.0: store rgb/gain, keep the gain
        srgb = lin2srgb(np.clip(rgb / gain, 0, 1))
        img = np.concatenate([srgb, a], -1)
        img16 = np.round(np.clip(img, 0, 1) * 65535).astype(np.uint16)
        p = os.path.join(outdir, f"{name}.png")
        cv2.imwrite(p, img16[..., [2, 1, 0, 3]], [cv2.IMWRITE_PNG_COMPRESSION, 3])
        index.append({"name": name, "parallax": par, "file": os.path.basename(p), "gain": gain})
    meta = dict(meta, layers=index)
    json.dump(meta, open(os.path.join(outdir, "layers.json"), "w"), indent=1)


def load_layers(outdir):
    meta = json.load(open(os.path.join(outdir, "layers.json")))
    out = []
    for L in meta["layers"]:
        im = cv2.imread(os.path.join(outdir, L["file"]), cv2.IMREAD_UNCHANGED).astype(np.float32) / 65535.0
        im = im[..., [2, 1, 0, 3]]
        a = im[..., 3:4]
        pm = np.concatenate([srgb2lin(im[..., :3]) * L.get("gain", 1.0) * a, a], -1).astype(np.float32)
        out.append((L["name"], L["parallax"], pm))
    return out, meta
