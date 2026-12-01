"""Silhouette-noir rendering engine: layers, motivated light, rim, shadows, fog, particles,
grain/vignette, and the sub-pixel parallax compositor. Everything in float32 [0,1], linear-ish
display space (we stay in display space for predictable palette colours).
"""
from __future__ import annotations

import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
import raster  # noqa: E402

FW, FH = 1920, 1080
OVER = 1.18
LW, LH = int(round(FW * OVER)), int(round(FH * OVER))      # 2266 x 1274 layer canvas
CX, CY = LW / 2, LH / 2

def hexc(h: str) -> np.ndarray:
    return np.array([int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)], np.float32)


NIGHT_INK, DEEP_CHARCOAL, SLATE_HAZE = hexc("#07090D"), hexc("#16191F"), hexc("#2C3642")
MONSOON_BLUE, LANTERN_AMBER, OXBLOOD, BONE = hexc("#5B7896"), hexc("#D9A04A"), hexc("#6B1E1C"), hexc("#F1EBDD")
BULB = hexc("#FFC77A")      # emitted colour of a bare tungsten bulb (light, not paint)
SPEED = {"far": 0.2, "mid": 0.5, "subject": 1.0, "near": 1.6, "atmo": 1.0}

ASSETS = ROOT / "assets"


# ------------------------------------------------------------------ canvases & placement
def blank() -> np.ndarray:
    return np.zeros((LH, LW, 4), np.float32)


def asset(name: str) -> Path:
    for sub in ("characters", "objects"):
        p = ASSETS / sub / f"{name}.svg"
        if p.exists():
            return p
    raise FileNotFoundError(name)


def load_asset(name: str, height: int, flip=False) -> np.ndarray:
    """RGBA float asset at an exact pixel height (rasterized at 2x then area-downscaled)."""
    src = raster.load(asset(name), max(64, int(height * 2)))
    w = max(1, int(round(src.shape[1] * height / src.shape[0])))
    img = cv2.resize(src, (w, int(height)), interpolation=cv2.INTER_AREA)
    if flip:
        img = img[:, ::-1].copy()
    return img


def over(dst: np.ndarray, src: np.ndarray, x: float, y: float, opacity=1.0, tint=None) -> None:
    """Alpha-over src (straight RGBA) onto dst at top-left (x, y), clipped. Sub-pixel x/y."""
    fx, fy = x - math.floor(x), y - math.floor(y)
    if fx or fy:
        M = np.float32([[1, 0, fx], [0, 1, fy]])
        src = cv2.warpAffine(src, M, (src.shape[1] + 1, src.shape[0] + 1), flags=cv2.INTER_LINEAR,
                             borderMode=cv2.BORDER_CONSTANT)
    x, y = int(math.floor(x)), int(math.floor(y))
    h, w = src.shape[:2]
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, dst.shape[1]), min(y + h, dst.shape[0])
    if x0 >= x1 or y0 >= y1:
        return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    a = s[..., 3:4] * opacity
    rgb = s[..., :3] if tint is None else np.broadcast_to(tint, s[..., :3].shape)
    d = dst[y0:y1, x0:x1]
    out_a = a + d[..., 3:4] * (1 - a)
    d[..., :3] = np.where(out_a > 1e-6, (rgb * a + d[..., :3] * d[..., 3:4] * (1 - a)) / np.maximum(out_a, 1e-6), 0)
    d[..., 3:4] = out_a


def place(dst, name, x, y, height, anchor="bottom-center", flip=False, opacity=1.0, tint=None):
    """Place an asset; returns its bbox (x0, y0, x1, y1) on the canvas."""
    img = load_asset(name, height, flip)
    h, w = img.shape[:2]
    if anchor == "bottom-center":
        x0, y0 = x - w / 2, y - h
    elif anchor == "center":
        x0, y0 = x - w / 2, y - h / 2
    else:
        x0, y0 = x, y
    over(dst, img, x0, y0, opacity, tint)
    return (x0, y0, x0 + w, y0 + h)


def fill_poly(dst, pts, color, alpha=1.0):
    m = np.zeros(dst.shape[:2], np.float32)
    cv2.fillPoly(m, [np.round(np.array(pts) * 4).astype(np.int32)], 1.0, lineType=cv2.LINE_AA, shift=2)
    src = np.dstack([np.broadcast_to(color, dst.shape[:2] + (3,)), m * alpha]).astype(np.float32)
    over(dst, src, 0, 0)


# ------------------------------------------------------------------ light
@dataclass
class Light:
    kind: str                    # point | area | sun
    pos: tuple                   # canvas px (point/sun) ; area: (x0, y0, x1, y1)
    color: np.ndarray
    intensity: float = 1.0
    radius: float = 600.0        # falloff radius (px)
    flicker: float = 0.0         # +- fraction, animated in the compositor


def light_field(lights: list[Light], ambient: np.ndarray, shadow: np.ndarray | None = None,
                shape=(LH, LW)) -> np.ndarray:
    """Per-pixel incident light colour."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.broadcast_to(ambient, (H, W, 3)).astype(np.float32).copy()
    for L in lights:
        if L.kind in ("point", "sun"):
            d2 = (xx - L.pos[0]) ** 2 + (yy - L.pos[1]) ** 2
            fall = L.intensity / (1.0 + d2 / (L.radius ** 2))
        else:  # area: rectangle emitter, soft distance falloff from its nearest point
            x0, y0, x1, y1 = L.pos
            dx = np.maximum(np.maximum(x0 - xx, 0), xx - x1)
            dy = np.maximum(np.maximum(y0 - yy, 0), yy - y1)
            fall = L.intensity / (1.0 + (dx ** 2 + dy ** 2) / (L.radius ** 2))
        f += fall[..., None] * L.color
    if shadow is not None:
        f *= (1.0 - shadow[..., None])
    return f


def shade(layer: np.ndarray, field_: np.ndarray, emissive: np.ndarray | None = None) -> np.ndarray:
    out = layer.copy()
    out[..., :3] = layer[..., :3] * field_
    if emissive is not None:
        out[..., :3] += emissive
    return out


def rim(layer: np.ndarray, light_xy, color, width=3.0, strength=1.0, falloff_r=900.0) -> np.ndarray:
    """Thin rim on the silhouette edge facing the light: alpha(x) * (1 - alpha(x + d*w))."""
    a = layer[..., 3]
    ys, xs = np.where(a > 0.5)
    if len(xs) == 0:
        return layer
    cx, cy = xs.mean(), ys.mean()
    d = np.array([light_xy[0] - cx, light_xy[1] - cy], np.float32)
    d /= (np.linalg.norm(d) + 1e-6)
    M = np.float32([[1, 0, -d[0] * width], [0, 1, -d[1] * width]])
    shifted = cv2.warpAffine(a, M, (a.shape[1], a.shape[0]), flags=cv2.INTER_LINEAR)
    r = np.clip(a * (1 - shifted), 0, 1)
    r = cv2.GaussianBlur(r, (0, 0), 0.6)          # anti-alias only (sub-pixel), not a glow
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(np.float32)
    fall = 1.0 / (1.0 + ((xx - light_xy[0]) ** 2 + (yy - light_xy[1]) ** 2) / falloff_r ** 2)
    out = layer.copy()
    out[..., :3] += (r * fall * strength)[..., None] * color
    return out


def cast_shadow(alpha: np.ndarray, light_xy, plane_scale=1.4, shear=0.0, offset=(0, 0), soft=6.0) -> np.ndarray:
    """Project a silhouette's alpha away from a point light onto a plane behind it (affine
    approximation: scale about the light position, shear, offset). Soft edge = penumbra."""
    lx, ly = light_xy
    s = plane_scale
    M = np.float32([[s, shear, lx - s * lx - shear * ly + offset[0]], [0, s, ly - s * ly + offset[1]]])
    sh = cv2.warpAffine(alpha, M, (alpha.shape[1], alpha.shape[0]), flags=cv2.INTER_LINEAR)
    return cv2.GaussianBlur(sh, (0, 0), soft) if soft > 0 else sh


def cone_light(lights_xy, apex, direction_deg, spread_deg, length, color, intensity, shape=(LH, LW)):
    """Volumetric cone (light scattered in fog) as an analytic gradient: angular * distance."""
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = xx - apex[0], yy - apex[1]
    dist = np.sqrt(dx ** 2 + dy ** 2) + 1e-3
    ang = np.degrees(np.arctan2(dx, dy)) - direction_deg     # 0 deg = straight down
    ang = (ang + 180) % 360 - 180
    a = np.clip(1 - np.abs(ang) / spread_deg, 0, 1) ** 1.6
    d = np.clip(1 - dist / length, 0, 1) ** 1.3
    return (a * d * intensity)[..., None] * color


def radial(shape, center, radius, power=2.0, scale=(1.0, 1.0)) -> np.ndarray:
    H, W = shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - center[0]) / scale[0]) ** 2 + ((yy - center[1]) / scale[1]) ** 2) / radius
    return np.clip(1 - d, 0, 1) ** power


# ------------------------------------------------------------------ atmosphere
def fbm(shape, scale=220.0, octaves=4, seed=0, tile=True) -> np.ndarray:
    """Smooth value-noise fBm in [0,1]; tileable (wraps) when tile=True."""
    H, W = shape
    rng = np.random.default_rng(seed)
    out = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        s = scale / (2 ** o)
        gh, gw = max(2, int(round(H / s))), max(2, int(round(W / s)))
        g = rng.random((gh, gw)).astype(np.float32)
        if tile:
            g = np.pad(g, ((0, 3), (0, 3)), mode="wrap")
            up = cv2.resize(g, (int(W * (gw + 3) / gw), int(H * (gh + 3) / gh)), interpolation=cv2.INTER_CUBIC)[:H, :W]
        else:
            up = cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
        out += up * amp
        tot += amp
        amp *= 0.5
    out /= tot
    return np.clip((out - out.min()) / (np.ptp(out) + 1e-6), 0, 1)


def fog_layer(density: float, field_: np.ndarray, seed=1, base=SLATE_HAZE, cone=None, scale=320.0) -> np.ndarray:
    """Fog sheet: alpha from noise * density; colour = haze lit by the light field (+ cone)."""
    n = fbm((LH, LW), scale=scale, octaves=4, seed=seed)
    alpha = np.clip(density * (0.45 + 0.75 * n), 0, 1)
    col = base * 0.35 + field_ * 0.55
    if cone is not None:
        col = col + cone / np.maximum(alpha[..., None], 0.05)
        alpha = np.clip(alpha + cone.mean(axis=2) * 0.6, 0, 1)
    return np.dstack([np.clip(col, 0, 4), alpha]).astype(np.float32)


def haze(layer: np.ndarray, amount: float, color=SLATE_HAZE, contrast=0.6) -> np.ndarray:
    """Depth cue for far layers: lower contrast, lifted toward the cool haze colour."""
    out = layer.copy()
    rgb = out[..., :3]
    m = rgb.mean()
    rgb = m + (rgb - m) * contrast
    out[..., :3] = rgb * (1 - amount) + color * amount
    return out


def near_blur(layer: np.ndarray, sigma=1.5, darken=0.85) -> np.ndarray:
    """Depth cue for the near foreground: slight soft blur (premultiplied), darkest values."""
    a = layer[..., 3:4]
    pm = np.dstack([layer[..., :3] * a, a])
    pm = cv2.GaussianBlur(pm, (0, 0), sigma)
    a2 = pm[..., 3:4]
    out = np.dstack([np.where(a2 > 1e-5, pm[..., :3] / np.maximum(a2, 1e-5), 0) * darken, a2])
    return out.astype(np.float32)


# ------------------------------------------------------------------ particles
@dataclass
class Motes:
    n: int = 140
    seed: int = 3
    size: tuple = (0.8, 2.4)
    drift: tuple = (6.0, -3.0)     # px / s
    region: tuple = (0, 0, LW, LH)

    def __post_init__(self):
        r = np.random.default_rng(self.seed)
        x0, y0, x1, y1 = self.region
        self.p = np.c_[r.uniform(x0, x1, self.n), r.uniform(y0, y1, self.n)].astype(np.float32)
        self.s = r.uniform(*self.size, self.n).astype(np.float32)
        self.ph = r.uniform(0, 2 * np.pi, self.n).astype(np.float32)
        self.b = r.uniform(0.35, 1.0, self.n).astype(np.float32)

    def draw(self, t: float, field_: np.ndarray, gain=1.0) -> np.ndarray:
        """RGBA layer of soft motes, brightness from the light field at their position."""
        out = np.zeros((LH, LW, 4), np.float32)
        x0, y0, x1, y1 = self.region
        for (px, py), s, ph, b in zip(self.p, self.s, self.ph, self.b):
            x = x0 + (px - x0 + self.drift[0] * t + 9 * math.sin(t * 0.5 + ph)) % (x1 - x0)
            y = y0 + (py - y0 + self.drift[1] * t + 6 * math.cos(t * 0.4 + ph)) % (y1 - y0)
            xi, yi = int(x), int(y)
            if not (2 <= xi < LW - 3 and 2 <= yi < LH - 3):
                continue
            lum = field_[yi, xi] * b * gain
            r = int(math.ceil(s * 2))
            yy, xx = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
            k = np.exp(-(((xx - (x - xi)) ** 2 + (yy - (y - yi)) ** 2) / (2 * (s * 0.6) ** 2)))
            ys, xs = slice(yi - r, yi + r + 1), slice(xi - r, xi + r + 1)
            if out[ys, xs].shape[:2] != k.shape:
                continue
            out[ys, xs, :3] += k[..., None] * lum
            out[ys, xs, 3] = np.maximum(out[ys, xs, 3], k * min(1.0, float(lum.max()) * 1.5))
        a = np.maximum(out[..., 3:4], 1e-5)
        out[..., :3] = np.clip(out[..., :3] / a, 0, 3)
        return out


# ------------------------------------------------------------------ io
def save16(path: Path, rgba: np.ndarray) -> None:
    """16-bit RGBA PNG (gradients keep their precision)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    v = np.clip(rgba, 0, 1)
    cv2.imwrite(str(path), (cv2.cvtColor(v, cv2.COLOR_RGBA2BGRA) * 65535 + 0.5).astype(np.uint16))


def load16(path: Path) -> np.ndarray:
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / (65535.0 if im.dtype == np.uint16 else 255.0)


# ------------------------------------------------------------------ compositor
def smootherstep(u: float) -> float:
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (u * 6 - 15) + 10)


@dataclass
class Camera:
    s0: float = 1.0                 # start scale (1.0 = 100%)
    s1: float = 1.05
    pan0: tuple = (0.0, 0.0)        # px in frame space, at the subject layer (speed 1.0)
    pan1: tuple = (0.0, 0.0)
    focus: tuple = (CX, CY)         # canvas point the push centres on

    def at(self, u: float):
        e = smootherstep(u)
        s = self.s0 + (self.s1 - self.s0) * e
        px = self.pan0[0] + (self.pan1[0] - self.pan0[0]) * e
        py = self.pan0[1] + (self.pan1[1] - self.pan0[1]) * e
        return s, px, py


def layer_matrix(cam: Camera, u: float, speed: float) -> np.ndarray:
    """Canvas -> frame affine for one layer: parallax-scaled zoom about the focus + pan."""
    s, px, py = cam.at(u)
    z = (1.0 + (s - 1.0) * speed)
    fx, fy = cam.focus
    # zoom about the focus point: x' = (x - fx) * z + fx', where fx' is where the focus sits
    # at z = 1 (canvas centre -> frame centre)
    fxp, fyp = fx - CX + FW / 2, fy - CY + FH / 2
    ox = fxp - fx * z - px * speed
    oy = fyp - fy * z - py * speed
    return np.float32([[z, 0, ox], [0, z, oy]])


def premult(rgba: np.ndarray) -> np.ndarray:
    out = rgba.copy()
    out[..., :3] *= out[..., 3:4]
    return out


def composite(layers: list[tuple[np.ndarray, float]], cam: Camera, u: float, ss: int = 1) -> np.ndarray:
    """layers: [(premultiplied RGBA canvas, speed)] back to front -> RGB frame (float).
    ss = 2 composites at 2x and area-downsamples (anti-shimmer for slow pushes)."""
    W, H = FW * ss, FH * ss
    acc = np.zeros((H, W, 3), np.float32)
    for pm, speed in layers:
        M = layer_matrix(cam, u, speed) * np.float32([[ss], [ss]])
        warped = cv2.warpAffine(pm, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        a = np.clip(warped[..., 3:4], 0, 1)
        acc = warped[..., :3] + acc * (1 - a)
    if ss > 1:
        acc = cv2.resize(acc, (FW, FH), interpolation=cv2.INTER_AREA)
    return acc


def finish(rgb: np.ndarray, frame_idx: int, vignette=0.35, grain=2.2 / 255, tight=False) -> np.ndarray:
    """Vignette + animated grain + dither, then 8-bit."""
    H, W = rgb.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rx, ry = (0.62, 0.60) if not tight else (0.52, 0.50)
    d = np.sqrt(((xx - W / 2) / (W * rx)) ** 2 + ((yy - H / 2) / (H * ry)) ** 2)
    v = 1 - vignette * np.clip(d - 0.55, 0, 1) ** 1.5 / (0.9 ** 1.5)
    out = np.clip(rgb, 0, 1) * v[..., None]
    rng = np.random.default_rng(frame_idx * 7919 + 13)
    g = rng.normal(0, grain, (H, W)).astype(np.float32)
    dith = rng.uniform(-0.5, 0.5, (H, W, 3)).astype(np.float32) / 255
    out = out + g[..., None] + dith
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)


def overlay_rgba(frame8: np.ndarray, rgba8: np.ndarray, y: int, opacity=1.0) -> np.ndarray:
    """Alpha-over an 8-bit RGBA strip (captions) onto an 8-bit RGB frame at row y."""
    h = rgba8.shape[0]
    a = rgba8[..., 3:4].astype(np.float32) / 255 * opacity
    reg = frame8[y:y + h].astype(np.float32)
    frame8[y:y + h] = np.clip(rgba8[..., :3].astype(np.float32) * a + reg * (1 - a) + 0.5, 0, 255).astype(np.uint8)
    return frame8


# ------------------------------------------------------------------ rain + layer animation
@dataclass
class Rain:
    n: int = 420
    angle: float = 12.0              # degrees from vertical (+ = falling to the right)
    length: tuple = (26.0, 60.0)
    speed: float = 1500.0            # px / s
    region: tuple = (0, 0, LW, LH)
    color: tuple = (0.62, 0.70, 0.80)
    alpha: float = 0.35
    seed: int = 7

    def __post_init__(self):
        r = np.random.default_rng(self.seed)
        x0, y0, x1, y1 = self.region
        self.p = np.c_[r.uniform(x0, x1, self.n), r.uniform(y0, y1, self.n)].astype(np.float32)
        self.L = r.uniform(*self.length, self.n).astype(np.float32)
        self.a = r.uniform(0.35, 1.0, self.n).astype(np.float32)
        self.v = r.uniform(0.85, 1.15, self.n).astype(np.float32)

    def draw(self, t: float, field_: np.ndarray | None = None) -> np.ndarray:
        """Straight RGBA layer of rain streaks (lit by the light field when given)."""
        x0, y0, x1, y1 = self.region
        ang = math.radians(self.angle)
        dx, dy = math.sin(ang), math.cos(ang)
        out = np.zeros((LH, LW), np.float32)
        h = y1 - y0
        for (px, py), L, a, v in zip(self.p, self.L, self.a, self.v):
            d = (py - y0 + self.speed * v * t) % h
            y = y0 + d
            x = x0 + (px - x0 + d * dx / max(dy, 1e-3)) % (x1 - x0)
            cv2.line(out, (int(x * 4), int(y * 4)), (int((x - dx * L) * 4), int((y - dy * L) * 4)),
                     float(a), 1, cv2.LINE_AA, 2)
        col = np.broadcast_to(np.array(self.color, np.float32), (LH, LW, 3)).copy()
        if field_ is not None:
            col = col * np.clip(0.35 + field_ * 1.2, 0, 2.5)
        return np.dstack([col, np.clip(out * self.alpha, 0, 1)]).astype(np.float32)


def animate_layer(rgba: np.ndarray, spec: dict, t: float) -> np.ndarray:
    """Apply a data-driven transform to a layer canvas at shot time t.
    kinds: rotate {center, a0, a1, t0, t1} | translate {d0, d1, t0, t1} |
           spin {center, deg_per_s} | pendulum {center, amp, period} | loop_translate {d0, d1, period}"""
    k = spec["kind"]
    if k in ("rotate", "translate"):
        u = smootherstep((t - spec["t0"]) / max(spec["t1"] - spec["t0"], 1e-6))
    if k == "rotate":
        ang = spec["a0"] + (spec["a1"] - spec["a0"]) * u
        M = cv2.getRotationMatrix2D(tuple(spec["center"]), ang, 1.0)
    elif k == "spin":
        M = cv2.getRotationMatrix2D(tuple(spec["center"]), spec["deg_per_s"] * t, 1.0)
    elif k == "pendulum":
        M = cv2.getRotationMatrix2D(tuple(spec["center"]), spec["amp"] * math.sin(2 * math.pi * t / spec["period"]), 1.0)
    elif k == "translate":
        d = [spec["d0"][i] + (spec["d1"][i] - spec["d0"][i]) * u for i in (0, 1)]
        M = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
    elif k == "loop_translate":
        u = (t % spec["period"]) / spec["period"]
        d = [spec["d0"][i] + (spec["d1"][i] - spec["d0"][i]) * u for i in (0, 1)]
        M = np.float32([[1, 0, d[0]], [0, 1, d[1]]])
    else:
        return rgba
    return cv2.warpAffine(rgba, np.float32(M), (rgba.shape[1], rgba.shape[0]), flags=cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_CONSTANT)
