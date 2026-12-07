"""Step 6: render every shot's layers (lit, depth cues baked) to layers/<id>/ as 16-bit PNGs.

layers/<id>/[state_k/]<layer>.png  premultiplied-free sRGB16 + alpha, per-layer gain for emissive values
layers/<id>/[state_k/]field.npz    key-light field (drives fog scatter)
layers/<id>/layers.json            cache key, states, schedule, compositor settings
layers/<id>/preview.jpg            middle frame
Re-renders a shot only when its shot-list entry or the scene code changed.
Usage: render_layers.py [--jobs 4] [--force] [SHOT_ID ...]
"""
import sys, os, json, hashlib, time, argparse, shutil
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
LAYERS = os.path.join(ROOT, "layers")
CODE = ["scene.py", "objects.py", "figures.py", "props.py", "kits.py", "locs.py", "setups.py", "setups_b.py"]
META_KEYS = ["mirror", "fog", "seed", "cone", "steam", "rain", "lightning", "vignette", "grain", "flicker", "desat", "void"]
TMP = os.environ.get("LAYER_TMP", "/tmp/claude-0/-home-user-Monmochon/614e17c0-2a1f-5a0f-955a-6c9575eb8bda/scratchpad/raster")


def code_hash():
    h = hashlib.sha1()
    for f in CODE:
        h.update(open(os.path.join(TOOLS, f), "rb").read())
    return h.hexdigest()


def shot_key(shot, chash):
    return hashlib.sha1((json.dumps(shot, sort_keys=True) + chash).encode()).hexdigest()


def _jsonable(v):
    if isinstance(v, dict):
        return {k: _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    return v


def scene_meta(sc):
    d = {k: _jsonable(sc[k]) for k in META_KEYS if k in sc and sc[k] is not None}
    d["layer_drift"] = {L["name"]: list(L["drift"]) for L in sc["layers"] if L.get("drift")}
    return d


def render_one(shot, key):
    import setups
    from scene import rasterize_layers, light_scene, save_layers
    out = os.path.join(LAYERS, shot["id"])
    tmp = out + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    res = setups.build(shot)
    scenes = res["states"] if isinstance(res, dict) and "states" in res else [res]
    states = []
    for k, sc in enumerate(scenes):
        sub = os.path.join(tmp, f"state_{k}") if len(scenes) > 1 else tmp
        rasterize_layers(sc["layers"], os.path.join(TMP, f"{shot['id']}_{k}"))
        lit, ex = light_scene(sc)
        save_layers(lit, sub, {})
        np.savez_compressed(os.path.join(sub, "field.npz"), field=ex["field"].astype(np.float16))
        states.append(dict(dir=os.path.relpath(sub, tmp), scene=scene_meta(sc)))
    meta = dict(id=shot["id"], setup=shot["setup"], key=key, states=states,
                schedule=res.get("schedule") if len(scenes) > 1 else None)
    json.dump(_jsonable(meta), open(os.path.join(tmp, "shot.json"), "w"), indent=1)
    shutil.rmtree(out, ignore_errors=True)
    os.rename(tmp, out)
    for k in range(len(scenes)):
        shutil.rmtree(os.path.join(TMP, f"{shot['id']}_{k}"), ignore_errors=True)
    # middle-frame preview from what was saved (checks the round trip)
    from layers_io import load_renderer
    from compose import cam_from_shot
    r = load_renderer(shot["id"], shot)
    d = shot["duration"]
    im = r.frame_8bit(d / 2, cam_from_shot(shot), d, 3)
    cv2.imwrite(os.path.join(out, "preview.jpg"), cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


def _work(args):
    shot, key = args
    t = time.time()
    try:
        render_one(shot, key)
        return shot["id"], None, time.time() - t
    except Exception as e:
        import traceback
        return shot["id"], traceback.format_exc()[-1200:], time.time() - t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    shots = json.load(open(os.path.join(ROOT, "shot_list.json")))["shots"]
    if a.ids:
        shots = [s for s in shots if s["id"] in set(a.ids)]
    ch = code_hash()
    todo = []
    for s in shots:
        k = shot_key(s, ch)
        mp = os.path.join(LAYERS, s["id"], "shot.json")
        if not a.force and os.path.exists(mp) and json.load(open(mp)).get("key") == k:
            continue
        todo.append((s, k))
    print(f"{len(shots)} shots, {len(todo)} to render, {len(shots) - len(todo)} cached", flush=True)
    os.makedirs(LAYERS, exist_ok=True)
    t0 = time.time()
    fails = []
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(a.jobs) as ex:
        for i, (sid, err, dt) in enumerate(ex.map(_work, todo)):
            if err:
                fails.append(sid)
                print(f"FAIL {sid}\n{err}", flush=True)
            elif i % 10 == 0 or i == len(todo) - 1:
                print(f"[{i + 1}/{len(todo)}] {sid} {dt:.1f}s  elapsed {time.time() - t0:.0f}s", flush=True)
    print(f"done in {time.time() - t0:.0f}s, failures: {fails}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
