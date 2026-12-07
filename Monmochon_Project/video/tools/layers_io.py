"""Load a shot's saved layers (layers/<id>/) back into a compositor renderer."""
import os, json
import numpy as np
from scene import load_layers
from compose import ShotRenderer, StateRenderer, cam_from_shot, is_static

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAYERS = os.path.join(ROOT, "layers")


def load_renderer(sid, shot, ss=1):
    base = os.path.join(LAYERS, sid)
    meta = json.load(open(os.path.join(base, "shot.json")))
    static = is_static(cam_from_shot(shot))
    rs = []
    for st in meta["states"]:
        d = os.path.join(base, st["dir"])
        lit, _ = load_layers(d)
        field = np.load(os.path.join(d, "field.npz"))["field"].astype(np.float32)
        sc = dict(st["scene"])
        drift = sc.pop("layer_drift", {})
        sc["layers"] = [dict(name=n, drift=tuple(drift[n]) if n in drift else None) for n, _, _ in lit]
        for k in ("lightning",):
            if k in sc and sc[k] is not None:
                sc[k] = list(sc[k])
        rs.append(ShotRenderer(lit, {"field": field}, sc, ss=ss, static=static))
    if len(rs) == 1:
        return rs[0]
    return StateRenderer(rs, [tuple(x) for x in meta["schedule"]])
