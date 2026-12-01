"""STEP 6: render every shot's layers -> layers/<id>/ (16-bit PNG + meta.json). Cached per shot by a
hash of its recipe, the shot entry and the engine sources; re-renders only what changed.
usage: python render_layers.py [ids...] [--force] [-j 4]"""
import dataclasses
import hashlib
import inspect
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import noir  # noqa: E402
import scenes  # noqa: E402
import shots  # noqa: E402

OUT = ROOT / "layers"


def shot_hash(shot):
    src = inspect.getsource(shots.RECIPES[shot["id"]])
    if shot["id"] in (1, 2, 4, 39):
        src += inspect.getsource(scenes) + inspect.getsource(shots.s27)
    eng = (ROOT / "noir.py").read_bytes() + inspect.getsource(shots.Stage).encode()
    return hashlib.sha1(src.encode() + eng + json.dumps(shot, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def render(args):
    shot, force = args
    d = OUT / f"{shot['id']:02d}"
    h = shot_hash(shot)
    meta_p = d / "meta.json"
    if not force and meta_p.exists() and json.loads(meta_p.read_text()).get("hash") == h:
        return shot["id"], "cached"
    sc = shots.RECIPES[shot["id"]]()
    items = getattr(sc, "items", None) or [(n, dp, r, None) for n, dp, r in sc.layers]
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob("*.png"):
        f.unlink()
    meta = {"hash": h, "id": shot["id"], "items": [], "flicker": sc.flicker, "flicker_layers": list(sc.flicker_layers),
            "vignette": sc.vignette, "tight": sc.tight,
            "focus": list(getattr(sc, "focus", (noir.CX, noir.CY))),
            "pan": [list(p) for p in getattr(sc, "pan", ((-40, 0), (40, 0)))]}
    for k, (name, depth, rgba, spec) in enumerate(items):
        fn = f"{k:02d}_{name}.png"
        noir.save16(d / fn, rgba)
        meta["items"].append({"file": fn, "name": name, "depth": depth, "anim": spec})
    if sc.motes is not None:
        meta["motes"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in dataclasses.asdict(sc.motes).items()
                         if k in ("n", "seed", "size", "drift", "region")}
        F = cv2.resize(sc.motes_field, (noir.LW // 2, noir.LH // 2), interpolation=cv2.INTER_AREA)
        noir.save16(d / "field.png", np.dstack([np.clip(F / 4, 0, 1), np.ones(F.shape[:2], np.float32)]))
    rain = getattr(sc, "rain", None)
    if rain is not None:
        meta["rain"] = {k: (list(v) if isinstance(v, tuple) else v) for k, v in dataclasses.asdict(rain).items()
                        if k in ("n", "angle", "length", "speed", "region", "color", "alpha", "seed")}
    meta_p.write_text(json.dumps(meta, indent=1))
    return shot["id"], "rendered"


def main():
    args = sys.argv[1:]
    force = "--force" in args
    j = int(args[args.index("-j") + 1]) if "-j" in args else 4
    ids = [int(a) for a in args if a.isdigit() and (args.index(a) == 0 or args[args.index(a) - 1] != "-j")]
    shots_ = json.loads((ROOT / "shot_list.json").read_text(encoding="utf-8"))["shots"]
    todo = [(s, force) for s in shots_ if not ids or s["id"] in ids]
    import raster
    with Pool(j) as p:
        for sid, st in p.imap_unordered(render, todo):
            print(f"  shot {sid:02d}: {st}", flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools"))
    main()
