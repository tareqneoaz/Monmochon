"""Load a rendered shot (layers/<id>) and composite any frame: parallax camera, layer animation,
flicker, motes, rain, vignette, grain, dither. t is seconds from the shot start (may run
outside the shot for transition handles; the camera clamps)."""
import json
import math
from pathlib import Path

import cv2
import numpy as np

import noir

ROOT = Path(__file__).resolve().parent


class ShotRender:
    def __init__(self, shot: dict, ss: int = 1):
        self.shot, self.ss = shot, ss
        d = ROOT / "layers" / f"{shot['id']:02d}"
        m = json.loads((d / "meta.json").read_text())
        self.meta = m
        self.items = []
        for it in m["items"]:
            rgba = noir.load16(d / it["file"])
            self.items.append({"name": it["name"], "speed": noir.SPEED[it["depth"]], "anim": it["anim"],
                               "flick": it["name"] in m["flicker_layers"] and m["flicker"] > 0,
                               "pm": None if it["anim"] else noir.premult(rgba), "rgba": rgba if it["anim"] else None})
        self.motes = self.field = self.rain = None
        if "motes" in m:
            self.motes = noir.Motes(**{k: tuple(v) if isinstance(v, list) else v for k, v in m["motes"].items()})
            f = noir.load16(d / "field.png")[..., :3] * 4
            self.field = cv2.resize(f, (noir.LW, noir.LH), interpolation=cv2.INTER_LINEAR)
        if "rain" in m:
            self.rain = noir.Rain(**{k: tuple(v) if isinstance(v, list) else v for k, v in m["rain"].items()})
        cm = shot["camera_motion"]
        p0, p1 = m["pan"] if cm["type"] == "pan" else ((0, 0), (0, 0))
        self.cam = noir.Camera(cm["scale_start"] / 100, cm["scale_end"] / 100, tuple(p0), tuple(p1), tuple(m["focus"]))
        self.dur = shot["end"] - shot["start"]

    def flicker(self, t):
        f = self.meta["flicker"]
        return 1 + f * (0.6 * math.sin(t * 13.1) + 0.4 * math.sin(t * 29.7 + 1.3) + 0.3 * math.sin(t * 5.3))

    def rgb(self, t: float) -> np.ndarray:
        u = min(max(t / self.dur, 0.0), 1.0)
        k = self.flicker(t)
        stack = []
        for it in self.items:
            if it["anim"]:
                pm = noir.premult(noir.animate_layer(it["rgba"], it["anim"], t))
            else:
                pm = it["pm"]
            if it["flick"]:
                pm = pm.copy()
                pm[..., :3] *= k
            stack.append((pm, it["speed"]))
        if self.motes is not None:
            stack.append((noir.premult(self.motes.draw(t, self.field, gain=1.2)), noir.SPEED["atmo"]))
        if self.rain is not None:
            stack.append((noir.premult(self.rain.draw(t, self.field)), 1.8))
        return noir.composite(stack, self.cam, u, self.ss)

    def frame8(self, t: float, idx: int) -> np.ndarray:
        return noir.finish(self.rgb(t), idx, vignette=self.meta["vignette"], tight=self.meta["tight"])
