"""Render still frames of scene recipes for review.
usage: python tools/preview.py <recipe> [u=0.5] [out.png]"""
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import noir  # noqa: E402
import scenes  # noqa: E402


def frame(sc, cam, u, t, idx, ss=1):
    stack = []
    for name, depth, rgba in sc.layers:
        L = rgba
        if sc.flicker and name in sc.flicker_layers:
            k = 1 + sc.flicker * (0.6 * np.sin(t * 13.1) + 0.4 * np.sin(t * 29.7 + 1.3))
            L = L.copy()
            L[..., :3] *= k
        stack.append((noir.premult(L), noir.SPEED[depth]))
    if sc.motes is not None:
        stack.append((noir.premult(sc.motes.draw(t, sc.motes_field, gain=1.2)), noir.SPEED["atmo"]))
    rgb = noir.composite(stack, cam, u, ss)
    return noir.finish(rgb, idx, vignette=sc.vignette, tight=sc.tight)


if __name__ == "__main__":
    name = sys.argv[1]
    u = float(sys.argv[2]) if len(sys.argv) > 2 else 0.5
    out = sys.argv[3] if len(sys.argv) > 3 else str(ROOT / "build" / f"prev_{name}.png")
    sc = scenes.RECIPES[name]()
    f = frame(sc, noir.Camera(1.0, 1.04), u, 1.0, 1)
    cv2.imwrite(out, f[..., ::-1])
    print(out)
