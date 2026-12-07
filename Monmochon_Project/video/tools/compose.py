"""Frame compositor: camera + parallax (sub-pixel, Lanczos), fog drift, light cone, rain, steam,
lightning, light-state changes, vignette, grain.

All maths in float32 linear light; one conversion to 8-bit at the very end with grain + TPDF dither.
Speed: consecutive layers with the same parallax are merged once; a static camera composites the
layers once per shot; fog is simulated at half resolution (it is smooth) and warped straight to
the frame.
"""
import math
import numpy as np
import cv2
from scene import CW, CH, FW, FH, hex2lin, lin2srgb, soft_poly_mask, smoothstep

INTERP = cv2.INTER_LANCZOS4
LUM = np.float32([0.2126, 0.7152, 0.0722])
HS = 2      # fog / steam simulation runs at 1/HS of the canvas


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


def cam_from_shot(shot):
    cm = shot["camera_motion"]
    s0, s1 = cm["scale_start"] / 100.0, cm["scale_end"] / 100.0
    pf = cm.get("pan_fraction_of_width", 0.0) * FW
    return dict(scale0=s0, scale1=s1, pan0=(pf / 2, 0.0), pan1=(-pf / 2, 0.0))


def is_static(cam):
    return cam["scale0"] == cam["scale1"] and tuple(cam["pan0"]) == tuple(cam["pan1"])


def layer_matrix(s, px, py, parallax, ss=1, src_scale=1.0, extra=(0.0, 0.0)):
    sl = 1.0 + (s - 1.0) * parallax
    tx, ty = px * parallax + extra[0], py * parallax + extra[1]
    W, H = FW * ss, FH * ss
    k = sl * ss
    return np.float32([[k * src_scale, 0, W / 2 - k * CW / 2 + tx * ss], [0, k * src_scale, H / 2 - k * CH / 2 + ty * ss]])


def tile_noise_rect(h, w, scale, seed):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((h, w)).astype(np.float32)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    out = np.real(np.fft.ifft2(np.fft.fft2(x) * np.exp(-(f * scale) ** 2))).astype(np.float32)
    return out / (out.std() + 1e-6)


class Fog:
    def __init__(self, cfg, field, seed=7, mirror=False):
        self.cfg = cfg
        h, w = CH // HS, CW // HS
        sc = cfg.get("scale", 260) / HS
        self.n1 = tile_noise_rect(h, w, sc, seed)
        self.n2 = tile_noise_rect(h, w, sc * 0.45, seed + 1)
        fld = cv2.resize(field, (w, h), interpolation=cv2.INTER_AREA)
        col = hex2lin(cfg.get("color", "#2B3440"))
        lightcol = hex2lin(cfg.get("light_color", "#7E93A6"))
        self.low = None
        if cfg.get("low", 0.0):
            yy = np.linspace(0, 1, h, dtype=np.float32)[:, None]
            self.low = (1 - cfg["low"] + cfg["low"] * yy * 1.4)
        self.scat = ((col * cfg.get("ambient", 0.05))[None, None, :] +
                     lightcol[None, None, :] * fld[..., None] * cfg.get("scatter", 0.35)).astype(np.float32)

    def density(self, t):
        c = self.cfg
        v1, v2 = c.get("v1", (14.0, -2.0)), c.get("v2", (-9.0, 3.0))
        h, w = self.n1.shape
        a = cv2.warpAffine(self.n1, np.float32([[1, 0, v1[0] * t / HS], [0, 1, v1[1] * t / HS]]), (w, h),
                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        b = cv2.warpAffine(self.n2, np.float32([[1, 0, v2[0] * t / HS], [0, 1, v2[1] * t / HS]]), (w, h),
                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        var = c.get("var", 0.12)
        d = np.clip(0.5 + var * a + var * 0.5 * b, 0, 1) * c.get("density", 0.25)
        if self.low is not None:
            d = d * self.low
        return d

    def layer(self, d):
        alpha = np.clip(d, 0, 0.9)[..., None]
        return np.concatenate([self.scat * alpha, alpha], -1).astype(np.float32)


class Rain:
    """two sheets of thin falling streaks (tileable), shifted downward each frame."""
    def __init__(self, strength, seed=5, angle=0.12):
        rng = np.random.default_rng(seed)
        self.sheets = []
        for k, (n, L, sp) in enumerate([(900, 70, 1500.0), (500, 120, 2300.0)]):
            m = np.zeros((CH, CW), np.float32)
            for _ in range(n):
                x, y = rng.uniform(0, CW), rng.uniform(0, CH)
                l = L * rng.uniform(0.6, 1.3)
                cv2.line(m, (int(x), int(y)), (int(x + l * angle), int(y + l)), float(rng.uniform(0.3, 1.0)), 1, cv2.LINE_AA)
            self.sheets.append((cv2.GaussianBlur(m, (3, 3), 0) * strength * (0.05 if k == 0 else 0.08), sp, angle))
        self.col = hex2lin("#9FB0C0")

    def at(self, t):
        acc = np.zeros((CH, CW), np.float32)
        for m, sp, ang in self.sheets:
            dy = (sp * t) % CH
            acc += cv2.warpAffine(m, np.float32([[1, 0, (dy * ang) % CW], [0, 1, dy]]), (CW, CH),
                                  flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        return acc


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


def merge_layers(layers, drifts):
    """merge consecutive layers that share parallax and have no drift (premultiplied 'over')."""
    out = []
    for name, par, pm in layers:
        if out and out[-1][1] == par and not drifts.get(name) and not drifts.get(out[-1][0].split("+")[0]):
            acc = out[-1][2].copy()
            over(acc, pm)
            out[-1] = (out[-1][0] + "+" + name, par, acc)
        else:
            out.append((name, par, pm))
    return out


class ShotRenderer:
    def __init__(self, lit_layers, extras, scene, ss=1, static=False):
        self.scene = scene
        self.ss = ss
        self.drifts = {L["name"]: L["drift"] for L in scene["layers"] if L.get("drift")}
        self.layers = merge_layers(lit_layers, self.drifts)
        self.mirror = scene.get("mirror", False)
        fcfg = scene.get("fog")
        self.fog = Fog(fcfg, extras["field"], seed=scene.get("seed", 7)) if fcfg and fcfg.get("density", 0) > 0 else None
        self.fog_par = (fcfg or {}).get("parallax", 1.2)
        self.cone = None
        if scene.get("cone"):
            c = scene["cone"]
            m = soft_poly_mask(c["poly"], c.get("feather", 60))
            yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32)
            sx, sy = c["src"]
            ex, ey = c["end"]
            vx, vy = ex - sx, ey - sy
            proj = np.clip(((xx - sx) * vx + (yy - sy) * vy) / (vx * vx + vy * vy), 0, 1)
            cone = (m * (1 - 0.75 * proj))[..., None] * hex2lin(c["color"]) * c.get("strength", 0.08)
            if self.mirror:
                cone = cone[:, ::-1]
            self.cone = np.ascontiguousarray(cone, dtype=np.float32)
        self.steam = None
        if scene.get("steam"):
            st = scene["steam"]
            m = soft_poly_mask(st["poly"], st.get("feather", 40))
            ys = [p[1] for p in st["poly"]]           # plume: densest at its base, gone at its top
            y0, y1 = min(ys), max(ys)
            yy = np.arange(CH, dtype=np.float32)[:, None]
            if st.get("rise", 40) >= 0:
                fade = np.clip((yy - y0) / max(1.0, y1 - y0), 0, 1) ** 1.3
            else:
                fade = np.clip((y1 - yy) / max(1.0, y1 - y0), 0, 1) ** 1.3
            m = cv2.GaussianBlur(m * fade, (0, 0), 50)
            if self.mirror:
                m = m[:, ::-1]
            m = cv2.resize(np.ascontiguousarray(m), (CW // HS, CH // HS), interpolation=cv2.INTER_AREA)
            hh, ww = CH // HS, CW // HS          # wisps: smooth noise stretched vertically
            nz = tile_noise_rect(hh // 2, ww, 110, scene.get("seed", 7) + 9)
            self.steam = (m, st, cv2.resize(nz, (ww, hh), interpolation=cv2.INTER_CUBIC))
        self.rain = Rain(scene["rain"]["strength"], seed=scene.get("seed", 7)) if scene.get("rain") else None
        self.lightning = scene.get("lightning")
        self.vig = vignette_map(scene.get("vignette", 0.24), ss)
        self.grain = scene.get("grain", 0.016)
        self.flicker = scene.get("flicker")
        self.desat = scene.get("desat", 0.0)
        self.void = hex2lin(scene.get("void", "#05070B"))
        self.static = static
        self._static_cache = None

    def _layers_frame(self, s, px, py, t):
        W, H = FW * self.ss, FH * self.ss
        acc = np.empty((H, W, 4), np.float32)
        acc[..., 3] = 1.0
        acc[..., :3] = self.void
        for name, par, pm in self.layers:
            d = self.drifts.get(name.split("+")[0], (0, 0))
            M = layer_matrix(s, px, py, par, self.ss, extra=(d[0] * t, d[1] * t))
            w = cv2.warpAffine(pm, M, (W, H), flags=INTERP, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
            np.clip(w, 0, None, out=w)
            np.minimum(w[..., 3], 1.0, out=w[..., 3])
            over(acc, w)
        return acc

    def frame_linear(self, t, cam, dur):
        s, px, py = camera_at(cam, t, dur)
        W, H = FW * self.ss, FH * self.ss
        if self.static and not self.drifts:
            if self._static_cache is None:
                self._static_cache = self._layers_frame(s, px, py, 0.0)
            acc = self._static_cache.copy()
        else:
            acc = self._layers_frame(s, px, py, t)
        fl = 1.0
        if self.flicker:
            f = self.flicker
            fl = 1.0 + f["amp"] * (math.sin(t * f["hz"] * 6.283) * 0.6 + math.sin(t * f["hz"] * 2.71 * 6.283 + 1.3) * 0.4)
        if self.lightning:
            fl += sum(1.6 * math.exp(-((t - ti) / 0.05) ** 2) + 0.7 * math.exp(-((t - ti - 0.22) / 0.04) ** 2)
                      for ti in self.lightning)
        if fl != 1.0:
            acc[..., :3] *= fl
        d = None
        if self.fog is not None:
            d = self.fog.density(t)
        Mh = layer_matrix(s, px, py, 1.0, self.ss, src_scale=HS)
        if self.cone is not None:
            cone = cv2.warpAffine(self.cone, layer_matrix(s, px, py, 1.0, self.ss), (W, H), flags=cv2.INTER_LINEAR)
            if d is not None:
                dd = d[:, ::-1] if self.mirror else d
                dm = cv2.warpAffine(np.ascontiguousarray(dd), Mh, (W, H), flags=cv2.INTER_LINEAR)
                cone = cone * (0.55 + 1.6 * dm[..., None])
            acc[..., :3] += cone * fl
        if self.steam is not None:
            m, st, nzs = self.steam
            hh, ww = m.shape
            nz = cv2.warpAffine(nzs, np.float32([[1, 0, 3.0 * t / HS], [0, 1, st.get("rise", 40) * t / HS]]),
                                (ww, hh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
            a = (np.clip(0.42 + 0.30 * nz, 0, 1) ** 1.5 * m * st.get("density", 0.25))[..., None]
            sl = np.concatenate([a * hex2lin(st.get("color", "#8A8F94")) * st.get("k", 0.5), a], -1).astype(np.float32)
            over(acc, cv2.warpAffine(sl, Mh, (W, H), flags=cv2.INTER_LINEAR))
        if d is not None:
            fogl = self.fog.layer(d)
            if self.mirror:
                fogl = np.ascontiguousarray(fogl[:, ::-1])
            M = layer_matrix(s, px, py, self.fog_par, self.ss, src_scale=HS)
            over(acc, cv2.warpAffine(fogl, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT))
        if self.rain is not None:
            r = cv2.warpAffine(self.rain.at(t), layer_matrix(s, px, py, 1.3, self.ss), (W, H), flags=cv2.INTER_LINEAR)
            acc[..., :3] += r[..., None] * self.rain.col * max(fl, 1.0)
        rgb = acc[..., :3]
        if self.desat:
            y = (rgb @ LUM)[..., None]
            rgb = rgb * (1 - self.desat) + y * self.desat
        rgb = rgb * self.vig[..., None]
        if self.ss > 1:
            rgb = cv2.resize(rgb, (FW, FH), interpolation=cv2.INTER_AREA)
        return rgb

    def frame_8bit(self, t, cam, dur, fidx, fade=1.0):
        return finish(self.frame_linear(t, cam, dur) * fade, fidx, self.grain)


class StateRenderer:
    """a shot whose lighting changes (a lamp goes out, lamps switch on, a phone lights up):
    one ShotRenderer per state, cross-blended in linear light by the schedule
    [(t0, t1, i, j)] = blend from state i to state j between t0 and t1 (seconds)."""
    def __init__(self, renderers, schedule):
        self.r = renderers
        self.schedule = schedule
        self.grain = renderers[0].grain

    def frame_linear(self, t, cam, dur):
        cur = 0
        for t0, t1, i, j in self.schedule:
            if t < t0:
                break
            if t >= t1:
                cur = j
                continue
            w = smootherstep((t - t0) / max(1e-6, t1 - t0))
            return self.r[i].frame_linear(t, cam, dur) * (1 - w) + self.r[j].frame_linear(t, cam, dur) * w
        return self.r[cur].frame_linear(t, cam, dur)

    def frame_8bit(self, t, cam, dur, fidx, fade=1.0):
        return finish(self.frame_linear(t, cam, dur) * fade, fidx, self.grain)


def finish(rgb_lin, fidx, grain=0.016):
    """linear float -> sRGB 8-bit with luminance-weighted animated grain + TPDF dither"""
    srgb = lin2srgb(rgb_lin)
    rng = np.random.default_rng(1000003 + fidx)
    y = srgb @ LUM
    wgt = np.clip(4 * y * (1 - y), 0.15, 1.0)
    n = rng.standard_normal((FH, FW), dtype=np.float32) * grain * wgt
    srgb += n[..., None]
    d = (rng.random((FH, FW, 3), dtype=np.float32) - rng.random((FH, FW, 3), dtype=np.float32)) * (1 / 255.0)
    srgb += d
    return np.clip(np.round(srgb * 255.0), 0, 255).astype(np.uint8)
