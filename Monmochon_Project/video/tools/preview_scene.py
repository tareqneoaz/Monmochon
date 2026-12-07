"""Render one still (middle frame) of a scene for inspection: preview_scene.py SHOT_ID [SHOT_ID...]"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2
from scene import rasterize_layers, light_scene
from compose import ShotRenderer, StateRenderer, cam_from_shot, is_static
import setups

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = "/tmp/claude-0/-home-user-Monmochon/614e17c0-2a1f-5a0f-955a-6c9575eb8bda/scratchpad/kt"


def build_renderer(shot, work):
    res = setups.build(shot)
    states = res["states"] if isinstance(res, dict) and "states" in res else [res]
    cam = cam_from_shot(shot)
    rs = []
    for k, sc in enumerate(states):
        rasterize_layers(sc["layers"], os.path.join(work, f"{shot['id']}_{k}"))
        lit, ex = light_scene(sc)
        rs.append(ShotRenderer(lit, ex, sc, static=is_static(cam)))
    r = rs[0] if len(rs) == 1 else StateRenderer(rs, res["schedule"])
    return r, cam


if __name__ == "__main__":
    S = {s["id"]: s for s in json.load(open(f"{ROOT}/shot_list.json"))["shots"]}
    for sid in sys.argv[1:]:
        shot = S[sid]
        t0 = time.time()
        r, cam = build_renderer(shot, WORK)
        t1 = time.time()
        dur = shot["duration"]
        im = r.frame_8bit(dur / 2, cam, dur, 5)
        t2 = time.time()
        cv2.imwrite(os.path.join(WORK, f"{sid}.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])
        print(sid, shot["setup"], f"build {t1 - t0:.1f}s frame {t2 - t1:.2f}s")
