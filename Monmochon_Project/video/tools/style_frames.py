"""Render a still frame of a scene setup (for look development & the style test)."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from scene import rasterize_layers, light_scene
from compose import ShotRenderer
import scenes_living

def build(setup, work):
    sc = scenes_living.SETUPS[setup](work)
    rasterize_layers(sc["layers"], work)
    lit, ex = light_scene(sc)
    return sc, lit, ex

if __name__ == "__main__":
    setup, out = sys.argv[1], sys.argv[2]
    work = os.path.join(os.path.dirname(out), "work_" + setup)
    t0 = time.time()
    sc, lit, ex = build(setup, work)
    r = ShotRenderer(lit, ex, sc)
    cam = dict(scale0=1.0, scale1=1.0, pan0=(0, 0), pan1=(0, 0))
    img = r.frame_8bit(1.0, cam, 6.0, 30)
    cv2.imwrite(out, img[..., ::-1])
    print("ok", round(time.time() - t0, 1), "s")
