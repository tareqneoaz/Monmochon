"""STEP 7 self-review helpers: first/mid/last composited frames per shot (+ caption overlay),
automatic checks (edge coverage through the camera move, caption-band luminance), gamma-boosted
banding views, and contact sheets.
usage: python tools/review.py [ids...]   -> build/review/, contact_sheet.jpg, build/review/auto.json"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "captions"))
import caplib  # noqa: E402
import noir  # noqa: E402
from compositor import ShotRender  # noqa: E402

OUT = ROOT / "build" / "review"
SIZE = 52


def caption_at(caps, t):
    for c in caps:
        if c["start"] + 0.5 <= t <= c["end"] - 0.3:
            p = ROOT / "captions" / "png" / f"{c['id']:03d}_{SIZE}.png"
            if p.exists():
                return cv2.cvtColor(cv2.imread(str(p), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    return None


def coverage(sr: ShotRender, u: float) -> float:
    """Fraction of frame pixels covered (alpha ~1) by all static layers at camera position u."""
    acc = np.zeros((noir.FH, noir.FW), np.float32)
    for it in sr.items:
        if it["anim"]:
            continue
        M = noir.layer_matrix(sr.cam, u, it["speed"])
        a = cv2.warpAffine(it["pm"][..., 3], M, (noir.FW, noir.FH), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        acc = a + acc * (1 - a)
    return float((acc > 0.995).mean())


def review(args):
    shot, caps = args
    sr = ShotRender(shot)
    d = sr.dur
    res = {"id": shot["id"]}
    frames = []
    for tag, t in (("a", 0.04), ("b", d / 2), ("c", d - 0.04)):
        f = sr.frame8(t, int((shot["start"] + t) * 30))
        cv2.imwrite(str(OUT / f"{shot['id']:02d}{tag}_clean.png"), f[..., ::-1])
        cap = caption_at(caps, shot["start"] + t)
        g = f.copy()
        if cap is not None:
            g = noir.overlay_rgba(g, cap, caplib.STRIP_Y)
        cv2.imwrite(str(OUT / f"{shot['id']:02d}{tag}.png"), g[..., ::-1])
        frames.append(f)
    mid = frames[1].astype(np.float32) / 255
    boost = (np.clip(mid, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)          # banding view
    boost = np.clip(boost.astype(np.float32) * 1.8, 0, 255).astype(np.uint8)
    cv2.imwrite(str(OUT / f"{shot['id']:02d}_banding.png"), boost[..., ::-1])
    res["coverage_min"] = round(min(coverage(sr, 0.0), coverage(sr, 1.0)), 4)
    g, m, p90 = caplib.needs_gradient(frames)
    res.update(band_mean_lum=round(m, 3), band_p90_lum=round(p90, 3), band_needs_gradient=g)
    fr = frames[1]
    res["mid_mean_lum"] = round(float(caplib.rel_luminance(fr).mean()), 3)
    res["mid_clip_white"] = round(float((fr.max(axis=2) >= 254).mean()), 4)
    return res


def contact(ids, out, w=480):
    rows = []
    for i in ids:
        ims = [cv2.resize(cv2.imread(str(OUT / f"{i:02d}{t}.png")), (w, w * 9 // 16), interpolation=cv2.INTER_AREA)
               for t in "abc"]
        lab = np.full((w * 9 // 16, 70, 3), 14, np.uint8)
        cv2.putText(lab, f"{i:02d}", (10, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (220, 220, 220), 2, cv2.LINE_AA)
        rows.append(np.hstack([lab] + ims))
    cv2.imwrite(str(out), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    shots = json.loads((ROOT / "shot_list.json").read_text(encoding="utf-8"))["shots"]
    caps = caplib.load_captions()["captions"]
    ids = [int(a) for a in sys.argv[1:]] or [s["id"] for s in shots]
    with Pool(4) as p:
        res = p.map(review, [(s, caps) for s in shots if s["id"] in ids])
    auto_p = OUT / "auto.json"
    auto = {r["id"]: r for r in (json.loads(auto_p.read_text()) if auto_p.exists() else [])}
    auto.update({r["id"]: r for r in res})
    auto_p.write_text(json.dumps([auto[k] for k in sorted(auto)], indent=1))
    all_ids = sorted(auto)
    for k in range(0, len(all_ids), 13):
        contact(all_ids[k:k + 13], OUT / f"contact_{k // 13 + 1}.jpg")
    for r in res:
        flag = []
        if r["coverage_min"] < 0.999:
            flag.append(f"EDGE GAP {r['coverage_min']}")
        if r["band_needs_gradient"]:
            flag.append("bright caption band")
        print(f"shot {r['id']:02d}: cov {r['coverage_min']}  band {r['band_mean_lum']}/{r['band_p90_lum']}  "
              f"mid lum {r['mid_mean_lum']}  {' '.join(flag)}")


if __name__ == "__main__":
    main()
