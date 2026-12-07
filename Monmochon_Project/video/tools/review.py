"""Step 7 self-review: render first / middle / last frame of every shot from layers/, measure them,
and build the sheets used for the visual pass.

  build/review/metrics.json         per-shot numbers (+ automatic flags)
  build/review/tri_<k>.jpg          first|middle|last for 8 shots per sheet
  build/review/boost_<k>.jpg        middle frames with a gamma 2.2 boost (banding check), 24 per sheet
  build/review/frames/<id>_{f,m,l}.jpg
  contact_sheet.jpg                 every shot's middle frame, in order, with its id
Automatic checks: contrast range, clipped highlights, near-black share (dark shot), saturation outside
the palette, caption-box brightness (does the gradient rule engage / does a bright object sit
under the text), parallax gaps (frames re-rendered with a magenta void at the camera extremes),
NaN/Inf, a sudden jump between two consecutive frames. Lighting count, faces/text, depth and
motifs are judged on the sheets.
Usage: review.py [--jobs 4] [SHOT_ID ...]
"""
import sys, os, json, math, argparse, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "review")
FW, FH = 1920, 1080
CAP_BOX = (230, 830, 1690, 990)          # bottom 9 %, width 76 %, two lines of 52 px x 1.5
LUMW = np.float32([0.2126, 0.7152, 0.0722])


def captions_in(c, t0, t1):
    return [x for x in c if x["end"] > t0 and x["start"] < t1]


def measure(img):
    f = img.astype(np.float32) / 255.0
    y = f @ LUMW
    hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
    lit = hsv[..., 2] > 40
    x0, y0, x1, y1 = CAP_BOX
    cb = y[y0:y1, x0:x1]
    return dict(
        p2=float(np.percentile(y, 2)), p50=float(np.percentile(y, 50)), p98=float(np.percentile(y, 98)),
        p995=float(np.percentile(y, 99.5)),
        clip=float((img.max(-1) >= 254).mean()),
        black=float((y < 0.035).mean()),
        sat=float(hsv[..., 1][lit].mean() / 255.0) if lit.any() else 0.0,
        cap_p80=float(np.percentile(cb, 80)), cap_p99=float(np.percentile(cb, 99)),
    )


def one(args):
    shot, caps = args
    import cv2 as _cv
    _cv.setNumThreads(1)
    from layers_io import load_renderer
    from compose import cam_from_shot
    sid, d = shot["id"], shot["duration"]
    cam = cam_from_shot(shot)
    try:
        r = load_renderer(sid, shot)
        ts = dict(f=0.0, m=d / 2, l=max(0.0, d - 1 / 30))
        res = dict(id=sid, setup=shot["setup"], location=shot.get("location_key"), duration=d,
                   camera=shot["camera_motion"].get("type"), frames={})
        imgs = {}
        for k, t in ts.items():
            lin = r.frame_linear(t, cam, d)
            bad = int((~np.isfinite(lin)).sum())
            img = __import__("compose").finish(lin.copy(), int(t * 30), getattr(r, "grain", 0.016))
            imgs[k] = img
            m = measure(img)
            m["nonfinite"] = bad
            res["frames"][k] = m
        # consecutive-frame jump at the middle (lightning / light-state shots are allowed to jump)
        a = r.frame_8bit(d / 2, cam, d, 7).astype(np.float32)
        b = r.frame_8bit(d / 2 + 1 / 30, cam, d, 7).astype(np.float32)   # same grain seed: only the image moves
        res["jump"] = float(np.abs(a - b).mean())
        # parallax gaps: void -> magenta, camera extremes
        r2 = load_renderer(sid, shot)
        for rr in getattr(r2, "r", [r2]):
            rr.void = np.float32([1.0, 0.0, 1.0])
        gaps = 0.0
        for t in (0.0, d):
            lin = np.clip(r2.frame_linear(t, cam, d), 0, None)
            vig = getattr(r2, "r", [r2])[0].vig[..., None]
            v = lin / np.maximum(vig, 1e-3)
            g = (v[..., 0] > 0.5) & (v[..., 1] < 0.08) & (v[..., 2] > 0.5)
            gaps = max(gaps, float(g.mean()))
        res["gap"] = gaps
        cs = captions_in(caps, shot["start"], shot["end"])
        res["captions"] = [c["id"] for c in cs]
        fl = []
        F = res["frames"]
        if max(F[k]["p995"] - F[k]["p2"] for k in F) < 0.15:
            fl.append("low contrast")
        if F["m"]["black"] > 0.93:
            fl.append("very dark")
        if max(F[k]["clip"] for k in F) > 0.004:
            fl.append("clipping %.2f%%" % (100 * max(F[k]["clip"] for k in F)))
        if max(F[k]["sat"] for k in F) > 0.42:
            fl.append("saturation %.2f" % max(F[k]["sat"] for k in F))
        if gaps > 0.0005:
            fl.append("parallax gap %.2f%%" % (100 * gaps))
        if any(F[k]["nonfinite"] for k in F):
            fl.append("NaN/Inf")
        if res["jump"] > 6.0 and not shot["setup"] in ("rain_lightning",):
            fl.append("frame jump %.1f" % res["jump"])
        if cs and max(F[k]["cap_p99"] for k in F) > 0.62:
            fl.append("bright object under captions")
        res["auto_flags"] = fl
        res["gradient"] = bool(cs) and max(F[k]["cap_p80"] for k in F) > 0.22
        os.makedirs(os.path.join(OUT, "frames"), exist_ok=True)
        for k, img in imgs.items():
            cv2.imwrite(os.path.join(OUT, "frames", f"{sid}_{k}.jpg"),
                        cv2.cvtColor(cv2.resize(img, (640, 360), interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR),
                        [cv2.IMWRITE_JPEG_QUALITY, 88])
        return res
    except Exception:
        import traceback
        return dict(id=sid, error=traceback.format_exc()[-1500:])


def label(img, text, scale=0.7):
    cv2.putText(img, text, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(img, text, (8, 24), cv2.FONT_HERSHEY_SIMPLEX, scale, (235, 225, 200), 1, cv2.LINE_AA)
    return img


def sheets(shots, results):
    fr = os.path.join(OUT, "frames")
    ids = [s["id"] for s in shots]
    blank = np.zeros((360, 640, 3), np.uint8)
    rd = lambda sid, k: cv2.imread(os.path.join(fr, f"{sid}_{k}.jpg")) if os.path.exists(os.path.join(fr, f"{sid}_{k}.jpg")) else blank.copy()
    for k in range(0, len(ids), 8):
        rows = []
        for sid in ids[k:k + 8]:
            r = results.get(sid, {})
            row = [rd(sid, x) for x in "fml"]
            label(row[0], f"{sid} {r.get('setup', '')}")
            label(row[1], " ".join(r.get("auto_flags", [])))
            rows.append(np.hstack(row))
        while len(rows) < 8:
            rows.append(np.zeros_like(rows[0]))
        cv2.imwrite(os.path.join(OUT, f"tri_{k // 8:02d}.jpg"),
                    cv2.resize(np.vstack(rows), (1440, 1080), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 85])
    lut = np.clip(((np.arange(256) / 255.0) ** (1 / 2.2)) * 255, 0, 255).astype(np.uint8)
    for k in range(0, len(ids), 24):
        tiles = [label(cv2.LUT(rd(sid, "m"), lut), sid) for sid in ids[k:k + 24]]
        while len(tiles) < 24:
            tiles.append(blank.copy())
        g = np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, 24, 4)])
        cv2.imwrite(os.path.join(OUT, f"boost_{k // 24:02d}.jpg"),
                    cv2.resize(g, (1600, 1350), interpolation=cv2.INTER_AREA), [cv2.IMWRITE_JPEG_QUALITY, 85])
    # contact sheet: every middle frame, 18 per row
    cols, tw, th = 18, 240, 135
    tiles = []
    for sid in ids:
        t = cv2.resize(rd(sid, "m"), (tw, th), interpolation=cv2.INTER_AREA)
        bad = results.get(sid, {}).get("review_flag")
        cv2.putText(t, sid, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(t, sid, (5, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (90, 160, 230) if bad else (225, 220, 205), 1, cv2.LINE_AA)
        tiles.append(cv2.copyMakeBorder(t, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(40, 40, 40)))
    while len(tiles) % cols:
        tiles.append(np.full_like(tiles[0], 20))
    g = np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)])
    cv2.imwrite(os.path.join(ROOT, "contact_sheet.jpg"), g, [cv2.IMWRITE_JPEG_QUALITY, 86])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--sheets-only", action="store_true")
    a = ap.parse_args()
    shots = json.load(open(os.path.join(ROOT, "shot_list.json")))["shots"]
    caps = json.load(open(os.path.join(ROOT, "captions", "captions.json")))["captions"]
    mp = os.path.join(OUT, "metrics.json")
    os.makedirs(OUT, exist_ok=True)
    results = json.load(open(mp)) if os.path.exists(mp) else {}
    if not a.sheets_only:
        todo = [s for s in shots if not a.ids or s["id"] in a.ids]
        t0 = time.time()
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(a.jobs) as ex:
            for i, r in enumerate(ex.map(one, [(s, caps) for s in todo])):
                old = results.get(r["id"], {})
                if "review_flag" in old:
                    r["review_flag"] = old["review_flag"]
                results[r["id"]] = r
                if "error" in r:
                    print("ERROR", r["id"], r["error"], flush=True)
                elif r["auto_flags"]:
                    print(r["id"], r["setup"], r["auto_flags"], flush=True)
                if i % 25 == 0:
                    print(f"[{i + 1}/{len(todo)}] {time.time() - t0:.0f}s", flush=True)
        json.dump(results, open(mp, "w"), indent=1, ensure_ascii=False)
    sheets(shots, results)
    print("auto-flagged:", sum(1 for r in results.values() if r.get("auto_flags")), "of", len(results))


if __name__ == "__main__":
    main()
