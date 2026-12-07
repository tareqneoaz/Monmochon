"""Frame compositor: camera + parallax (sub-pixel, Lanczos), fog drift, light cone, vignette, grain.

All maths in float32 linear light; one conversion to 8-bit at the very end with grain + TPDF dither.
"""
import math
import numpy as np
import cv2
from scene import CW, CH, FW, FH, hex2lin, lin2srgb, tile_noise, soft_poly_mask, smoothstep

INTERP = cv2.INTER_LANCZOS4


def smootherstep(t):
    t = min(max(t, 0.0), 1.0)
    return t * t * t * (t * (6 * t - 15) + 10)


def camera_at(cam, t, dur):
    """cam: {scale0, scale1, pan0:(x,y), pan1:(x,y)} in frame px; eased with smootherstep."""
    e = smootherstep(t / dur) if dur > 0 else 0.0
    s = cam["scale0"] + (cam["scale1"] - cam["scale0"]) * e
    px = cam["pan0"][0] + (cam["pan1"][0] - cam["pan0"][0]) * e
    py = cam["pan0"][1] + (cam["pan1"][1] - cam["pan0"][1]) * e
    return s, px, py


def layer_matrix(s, px, py, parallax, ss=1):
    sl = 1.0 + (s - 1.0) * parallax
    tx, ty = px * parallax, py * parallax
    W, H = FW * ss, FH * ss
    k = sl * ss
    return np.float32([[k, 0, W / 2 - k * CW / 2 + tx * ss], [0, k, H / 2 - k * CH / 2 + ty * ss]])


class Fog:
    def __init__(self, cfg, field, seed=7):
        self.cfg = cfg
        n1 = tile_noise_rect(CH, CW, cfg.get("scale", 260), seed)
        n2 = tile_noise_rect(CH, CW, cfg.get("scale", 260) * 0.45, seed + 1)
        self.n1, self.n2 = n1, n2
        self.field = field
        self.col = hex2lin(cfg.get("color", "#2B3440"))
        self.lightcol = hex2lin(cfg.get("light_color", "#7E93A6"))

    def at(self, t):
        c = self.cfg
        v1, v2 = c.get("v1", (14.0, -2.0)), c.get("v2", (-9.0, 3.0))
        a = cv2.warpAffine(self.n1, np.float32([[1, 0, v1[0] * t], [0, 1, v1[1] * t]]), (CW, CH),
                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        b = cv2.warpAffine(self.n2, np.float32([[1, 0, v2[0] * t], [0, 1, v2[1] * t]]), (CW, CH),
                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        d = 0.5 + c.get("var", 0.12) * a + c.get("var", 0.12) * 0.5 * b
        d = np.clip(d, 0, 1) * c.get("density", 0.25)
        # vertical gradient: fog pools low
        if c.get("low", 0.0):
            yy = np.linspace(0, 1, CH, dtype=np.float32)[:, None]
            d = d * (1 - c["low"] + c["low"] * yy * 1.4)
        scat = self.col * c.get("ambient", 0.05) + self.lightcol * self.field[..., None] * c.get("scatter", 0.35)
        alpha = np.clip(d, 0, 0.9)[..., None]
        return np.concatenate([scat * alpha, alpha], -1).astype(np.float32), d


def tile_noise_rect(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((h, w)).astype(np.float32)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    out = np.real(np.fft.ifft2(np.fft.fft2(x) * np.exp(-(f * scale) ** 2))).astype(np.float32)
    return out / (out.std() + 1e-6)


def vignette_map(strength, ss=1):
    yy, xx = np.mgrid[0:FH * ss, 0:FW * ss].astype(np.float32)
    nx = (xx / (FW * ss) - 0.5) * 2
    ny = (yy / (FH * ss) - 0.5) * 2
    r = np.sqrt(nx * nx * 0.85 + ny * ny * 1.0)
    return (1 - strength * smoothstep(0.35, 1.45, r) ** 1.2).astype(np.float32)


def over(dst, src):
    a = src[..., 3:4]
    dst[..., :3] = src[..., :3] + dst[..., :3] * (1 - a)
    dst[..., 3:4] = a + dst[..., 3:4] * (1 - a)


class ShotRenderer:
    def __init__(self, lit_layers, extras, scene, ss=1):
        self.layers = lit_layers           # [(name, parallax, premult RGBA canvas)]
        self.scene = scene
        self.ss = ss
        self.field = extras["field"]
        fcfg = scene.get("fog")
        self.fog = Fog(fcfg, self.field, seed=scene.get("seed", 7)) if fcfg else None
        self.fog_par = (fcfg or {}).get("parallax", 1.2)
        self.cone = None
        if scene.get("cone"):
            c = scene["cone"]
            m = soft_poly_mask(c["poly"], c.get("feather", 60))
            # brightness fades along the beam from its source
            yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
            sx, sy = c["src"]
            ex, ey = c["end"]
            vx, vy = ex - sx, ey - sy
            proj = np.clip(((xx - sx) * vx + (yy - sy) * vy) / (vx * vx + vy * vy), 0, 1)
            self.cone = (m * (1 - 0.75 * proj))[..., None] * hex2lin(c["color"]) * c.get("strength", 0.08)
            self.cone = self.cone.astype(np.float32)
        self.vig = vignette_map(scene.get("vignette", 0.24), ss)
        self.grain = scene.get("grain", 0.016)
        self.flicker = scene.get("flicker")

    def frame_linear(self, t, cam, dur):
        s, px, py = camera_at(cam, t, dur)
        W, H = FW * self.ss, FH * self.ss
        acc = np.zeros((H, W, 4), np.float32)
        acc[..., 3] = 1.0
        base = hex2lin(self.scene.get("void", "#05070B"))
        acc[..., :3] = base
        fl = 1.0
        if self.flicker:
            f = self.flicker
            fl = 1.0 + f["amp"] * (math.sin(t * f["hz"] * 6.283) * 0.6 + math.sin(t * f["hz"] * 2.71 * 6.283 + 1.3) * 0.4)
        for name, par, pm in self.layers:
            M = layer_matrix(s, px, py, par, self.ss)
            w = cv2.warpAffine(pm, M, (W, H), flags=INTERP, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            w[..., 3] = np.clip(w[..., 3], 0, 1)
            w[..., :3] = np.clip(w[..., :3], 0, None)
            if fl != 1.0 and name not in ("near",):
                w[..., :3] *= fl
            over(acc, w)
        if self.cone is not None:
            M = layer_matrix(s, px, py, 1.0, self.ss)
            cone = cv2.warpAffine(self.cone, M, (W, H), flags=cv2.INTER_LINEAR)
            if self.fog is not None:
                _, d = self.fog.at(t)
                dm = cv2.warpAffine(d, M, (W, H), flags=cv2.INTER_LINEAR)
                cone = cone * (0.55 + 1.6 * dm[..., None])
            acc[..., :3] += cone * fl
        if self.fog is not None:
            fogl, _ = self.fog.at(t)
            M = layer_matrix(s, px, py, self.fog_par, self.ss)
            fw = cv2.warpAffine(fogl, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            over(acc, fw)
        rgb = acc[..., :3] * self.vig[..., None]
        if self.ss > 1:
            rgb = cv2.resize(rgb, (FW, FH), interpolation=cv2.INTER_AREA)
        return rgb

    def frame_8bit(self, t, cam, dur, fidx, fade=1.0):
        rgb = self.frame_linear(t, cam, dur) * fade
        return finish(rgb, fidx, self.grain)


def finish(rgb_lin, fidx, grain=0.016):
    """linear float -> sRGB 8-bit with luminance-weighted animated grain + TPDF dither"""
    srgb = lin2srgb(rgb_lin)
    rng = np.random.default_rng(1000003 + fidx)
    y = srgb @ np.float32([0.2126, 0.7152, 0.0722])
    wgt = np.clip(4 * y * (1 - y), 0.15, 1.0)
    n = rng.standard_normal((FH, FW), dtype=np.float32) * grain * wgt
    srgb = srgb + n[..., None]
    d = (rng.random((FH, FW, 3), dtype=np.float32) - rng.random((FH, FW, 3), dtype=np.float32)) / 255.0
    out = np.clip(np.round((srgb + d) * 255.0), 0, 255).astype(np.uint8)
    return out
