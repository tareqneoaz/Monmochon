"""STEP 4 style test: captioned test frames, bright/dark caption samples, 48 vs 52 px, title card
sample, a 6 s parallax + caption clip, and a contact sheet -> build/style_test/"""
import copy
import hashlib
import json
import os
import subprocess
import sys
import urllib.parse
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "captions"))
import caplib  # noqa: E402
import noir  # noqa: E402
import scenes  # noqa: E402
from preview import frame  # noqa: E402

OUT = ROOT / "build" / "style_test"
CAPDIR = OUT / "captions"
ENV = dict(os.environ, NODE_PATH="/opt/node-tools/node_modules")
TITLE = "লাল খাতা"   # suggested title (the script has none)


def rehash(c):
    c.pop("hash", None)
    c["hash"] = hashlib.sha1(json.dumps(c, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
    return c


def retime(c, new_id, start, end):
    """Fit a caption (and its word timings / emphasis) into [start, end] for the test clip."""
    c = copy.deepcopy(c)
    k = (end - start) / (c["end"] - c["start"])
    f = lambda t: start + (t - c["start"]) * k  # noqa: E731
    for w in c["words"]:
        w["start"], w["end"] = f(w["start"]), f(w["end"])
    if c["emphasis"]:
        c["emphasis"]["start"] = f(c["emphasis"]["start"])
    c["speech_start"], c["speech_end"] = f(c["speech_start"]), f(c["speech_end"])
    c["id"], c["start"], c["end"] = new_id, start, end
    return rehash(c)


def render_caps(doc, sizes=(48,)):
    p = OUT / "captions_test.json"
    p.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    for s in sizes:
        subprocess.run(["node", str(ROOT / "captions" / "render_captions.cjs"), "--json", str(p), "--out", str(CAPDIR),
                        "--size", str(s)], check=True, env=ENV)


SIZE = 52


def strip_png(cid, size=SIZE):
    im = cv2.imread(str(CAPDIR / "png" / f"{cid:03d}_{size}.png"), cv2.IMREAD_UNCHANGED)
    return cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)


def with_caption(f8, cid, size=SIZE):
    return noir.overlay_rgba(f8.copy(), strip_png(cid, size), caplib.STRIP_Y)


def save(img, name):
    OUT.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUT / name), img[..., ::-1])
    return OUT / name


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    caps = {c["id"]: c for c in caplib.load_captions()["captions"]}
    # --- frames (captionless) -----------------------------------------------------------
    built = {n: scenes.RECIPES[n]() for n in ("hook", "shop_wide", "empty_chair", "veranda_bright")}
    cam = noir.Camera(1.0, 1.04)
    fr = {n: frame(sc, cam, 0.5, 1.0, 1) for n, sc in built.items()}
    # --- captions used: real ones + retimed demo ones -------------------------------------
    test = []
    for cid in (2, 4, 8, 89):
        test.append(copy.deepcopy(caps[cid]))
    bright = copy.deepcopy(caps[89])
    grad, m, p90 = caplib.needs_gradient([fr["veranda_bright"]])
    bright.update(id=989, bottom_gradient=grad)
    test.append(rehash(bright))
    dark_grad, dm, dp90 = caplib.needs_gradient([fr["hook"]])
    demo = [retime(caps[8], 901, 0.35, 2.15), retime(caps[2], 902, 2.35, 4.05), retime(caps[64], 903, 4.25, 5.75)]
    test += demo
    doc = caplib.load_captions()
    doc["captions"] = test
    render_caps(doc, sizes=(48,))
    doc52 = copy.deepcopy(doc)
    doc52["captions"] = [caps[4]]
    render_caps(doc52, sizes=(52,))
    doc["captions"] = test
    render_caps(doc, sizes=(52,))
    report = {"bright_sample": {"gradient": grad, "mean_lum": round(m, 3), "p90_lum": round(p90, 3)},
              "dark_sample": {"gradient": dark_grad, "mean_lum": round(dm, 3), "p90_lum": round(dp90, 3)}}
    # --- 1. three captioned test frames ---------------------------------------------------
    outs = [save(with_caption(fr["hook"], 2), "01_hook_detail_tension.png"),
            save(with_caption(fr["shop_wide"], 4), "02_establishing_wide_tension.png"),
            save(with_caption(fr["empty_chair"], 8), "03_emotional_empty_chair_calm.png")]
    # --- 2. same caption on a bright and on a dark frame -------------------------------------
    outs.append(save(with_caption(fr["veranda_bright"], 989), "04_caption_bright_frame.png"))
    outs.append(save(with_caption(fr["hook"], 89), "05_caption_dark_frame.png"))
    # --- 3. 48 vs 52 px on a dark frame -------------------------------------------------------
    a = with_caption(fr["empty_chair"], 4, 48)[740:1080]
    b = with_caption(fr["empty_chair"], 4, 52)[740:1080]
    lab = np.zeros((40, 1920, 3), np.uint8)
    la, lb = lab.copy(), lab.copy()
    cv2.putText(la, "48 px", (20, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 180, 180), 1, cv2.LINE_AA)
    cv2.putText(lb, "52 px", (20, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (180, 180, 180), 1, cv2.LINE_AA)
    outs.append(save(np.vstack([la, a, lb, b]), "06_font_size_48_vs_52.png"))
    # --- 4. title card sample ----------------------------------------------------------------
    tpng = OUT / "title_card.png"
    subprocess.run(["node", str(ROOT / "tools" / "shot_t.cjs"),
                    str(ROOT / "captions" / "title.html") + "#" + urllib.parse.quote(TITLE), str(tpng)], check=True, env=ENV)
    t = cv2.cvtColor(cv2.imread(str(tpng), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
    outs.append(save(noir.overlay_rgba(fr["hook"].copy(), t, 0), "07_title_card_sample.png"))
    # --- 5. 6 s clip: hook push-in -> crossfade -> wide; calm / tension (+emphasis) / reveal ----
    fps, T = 30, 6.0
    clipcaps = [(c, caplib.decode_clip(caplib.clip_path(c, SIZE, CAPDIR))) for c in demo]
    camA, camB = noir.Camera(1.00, 1.045, focus=(1400, 520)), noir.Camera(1.06, 1.02, pan0=(0, 0), pan1=(-30, 0))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15",
                           "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-colorspace", "bt709", "-movflags", "+faststart", str(OUT / "08_test_clip_6s.mp4")],
                          stdin=subprocess.PIPE)
    xf0, xf1 = 3.0, 3.5
    for i in range(int(T * fps)):
        tt = i / fps
        if tt < xf1:
            fa = frame(built["hook"], camA, tt / 3.5, tt, i).astype(np.float32)
        if tt >= xf0:
            fb = frame(built["shop_wide"], camB, (tt - xf0) / (T - xf0), tt, i).astype(np.float32)
        if tt < xf0:
            f = fa
        elif tt >= xf1:
            f = fb
        else:
            k = noir.smootherstep((tt - xf0) / (xf1 - xf0))
            f = fa * (1 - k) + fb * k
        fade = min(1.0, tt / 0.5, (T - tt) / 0.6)
        f8 = np.clip(f * fade, 0, 255).astype(np.uint8)
        for c, frames in clipcaps:
            n = int(round((tt - c["start"]) * fps))
            if 0 <= n < len(frames):
                f8 = noir.overlay_rgba(f8, frames[n], caplib.STRIP_Y, opacity=fade)
        ff.stdin.write(f8.tobytes())
    ff.stdin.close()
    ff.wait()
    # stills from the clip for the contact sheet
    for tt, nm in [(1.2, "08a_clip_calm.png"), (3.25, "08b_clip_crossfade_tension.png"), (3.9, "08c_clip_emphasis_lit.png"), (5.0, "08d_clip_reveal.png")]:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(tt), "-i", str(OUT / "08_test_clip_6s.mp4"), "-frames:v", "1",
                        str(OUT / nm)], check=True)
        outs.append(OUT / nm)
    # --- contact sheet --------------------------------------------------------------------
    thumbs = []
    for p in outs:
        im = cv2.imread(str(p))
        im = cv2.resize(im, (640, int(im.shape[0] * 640 / im.shape[1])), interpolation=cv2.INTER_AREA)
        canvas = np.full((360 + 26, 640, 3), 14, np.uint8)
        canvas[:min(360, im.shape[0])] = im[:360]
        cv2.putText(canvas, p.stem, (6, 378), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1, cv2.LINE_AA)
        thumbs.append(canvas)
    while len(thumbs) % 3:
        thumbs.append(np.full_like(thumbs[0], 14))
    rows = [np.hstack(thumbs[i:i + 3]) for i in range(0, len(thumbs), 3)]
    cv2.imwrite(str(OUT / "style_test_contact_sheet.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
    (OUT / "report.json").write_text(json.dumps(report, indent=1))
    print(json.dumps(report))


if __name__ == "__main__":
    main()
