"""Step 4 style test: frames with captions, bright/dark caption samples, 6-s parallax clip with three
caption moods + emphasis + fades, 48 vs 52 px comparison, optional title card, contact sheet.

Everything lands in video/style_test/.
"""
import copy, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scene import rasterize_layers, light_scene, FW, FH
from compose import ShotRenderer
import scenes_living

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "style_test")
WORK = os.path.join(ROOT, "build", "style_test")
PY = sys.executable
STRIP_Y = 776
os.makedirs(OUT, exist_ok=True)
os.makedirs(WORK, exist_ok=True)
STILL_CAM = dict(scale0=1.0, scale1=1.0, pan0=(0, 0), pan1=(0, 0))


def build(setup, **kw):
    sc = scenes_living.SETUPS[setup](os.path.join(WORK, setup), **kw)
    rasterize_layers(sc["layers"], os.path.join(WORK, setup))
    lit, ex = light_scene(sc)
    return ShotRenderer(lit, ex, sc)


_MFONT = {}


def caption_band_luma(frame8, lines, font_px):
    """80th-percentile sRGB luminance inside the caption's own text box (measured with the font),
    so a bright object behind the words triggers the gradient even when the rest of the band is dark."""
    if font_px not in _MFONT:
        _MFONT[font_px] = ImageFont.truetype(os.path.join(ROOT, "fonts", "HindSiliguri-SemiBold.ttf"), font_px)
    f = _MFONT[font_px]
    lh = font_px * 1.5
    y1 = FH - int(FH * 0.09)
    y0 = int(y1 - len(lines) * lh)
    w = max(f.getlength(l) for l in lines) + 40
    x0, x1 = int(FW / 2 - w / 2), int(FW / 2 + w / 2)
    band = frame8[y0:y1, x0:x1].astype(np.float32) / 255.0
    return float(np.percentile(band @ np.float32([0.2126, 0.7152, 0.0722]), 80))


def rel_lum(rgb):
    c = np.asarray(rgb, np.float64) / 255.0
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = rel_lum(a), rel_lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


GRAD_THRESHOLD = 0.22   # p80 luminance under the text above this => soft bottom gradient for that caption


def render_captions(entries, outdir, font_px):
    """render caption entries (captions.json format) to outdir/clips + outdir/png"""
    data = {"meta": {"style": {"font_px": font_px}}, "captions": entries}
    p = os.path.join(outdir, "captions.json")
    os.makedirs(outdir, exist_ok=True)
    json.dump(data, open(p, "w"), ensure_ascii=False, indent=1)
    subprocess.run([PY, os.path.join(ROOT, "tools", "captions_render.py"), p, "--out", outdir, "--font-px", str(font_px)],
                   check=True, env=dict(os.environ, CAP_TMP=WORK))


def overlay_png(frame8, png_path):
    cap = cv2.imread(png_path, cv2.IMREAD_UNCHANGED)
    if cap.shape[2] == 3:
        return frame8
    rgb = cap[..., [2, 1, 0]].astype(np.float32)
    a = cap[..., 3:4].astype(np.float32) / 255.0
    out = frame8.astype(np.float32)
    seg = out[STRIP_Y:STRIP_Y + cap.shape[0]]
    out[STRIP_Y:STRIP_Y + cap.shape[0]] = rgb * a + seg * (1 - a)     # chromium png: straight alpha
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def save(img8, name):
    p = os.path.join(OUT, name)
    cv2.imwrite(p, img8[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 94] if name.endswith(".jpg") else [])
    return p


def main():
    caps = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "captions", "captions.json")))["captions"]}
    report = {}
    # ---------------------------------------------------------------- 3 test frames
    frames = {}
    for setup, cid in (("wide_photo", 375), ("detail_letter", 6), ("emotion_alone", 416)):
        r = build(setup)
        f = r.frame_8bit(1.0, STILL_CAM, 6.0, 30)
        frames[setup] = f
        c = copy.deepcopy(caps[cid])
        luma = caption_band_luma(f, c["lines"], 48)
        c["gradient"] = luma > GRAD_THRESHOLD
        render_captions([c], os.path.join(WORK, f"cap_{setup}"), 48)
        img = overlay_png(f, os.path.join(WORK, f"cap_{setup}", "png", f"cap_{cid:04d}.png"))
        save(f, f"frame_{setup}_clean.png")
        save(img, f"frame_{setup}_caption.png")
        report[setup] = {"caption_id": cid, "band_luma": round(luma, 3), "gradient": c["gradient"]}
    # ---------------------------------------------------------------- bright vs dark caption samples
    rb = build("detail_letter", dy=330)            # same setup, letter lowered into the caption band
    fb = rb.frame_8bit(1.0, STILL_CAM, 6.0, 31)
    cb = copy.deepcopy(caps[6])
    lb = caption_band_luma(fb, cb["lines"], 48)
    cb["gradient"] = lb > GRAD_THRESHOLD
    cb["id"] = 9006
    render_captions([cb], os.path.join(WORK, "cap_bright"), 48)
    save(overlay_png(fb, os.path.join(WORK, "cap_bright", "png", "cap_9006.png")), "caption_on_bright.png")
    cd = copy.deepcopy(caps[416])
    cd["gradient"] = False
    save(overlay_png(frames["emotion_alone"], os.path.join(WORK, "cap_emotion_alone", "png", "cap_0416.png")),
         "caption_on_dark.png")
    report["bright_sample"] = {"band_luma": round(lb, 3), "gradient": cb["gradient"]}
    report["dark_sample"] = {"band_luma": report["emotion_alone"]["band_luma"], "gradient": False}
    # ---------------------------------------------------------------- font size comparison (dark frame)
    cmp_imgs = []
    for px in (48, 52):
        c = copy.deepcopy(caps[375])
        c["id"] = 9100 + px
        render_captions([c], os.path.join(WORK, f"cap_{px}"), px)
        cmp_imgs.append(overlay_png(frames["emotion_alone"], os.path.join(WORK, f"cap_{px}", "png", f"cap_{9100 + px:04d}.png")))
    top = cmp_imgs[0][540:, :]
    bot = cmp_imgs[1][540:, :]
    cmp = np.concatenate([top, bot], 0)
    im = Image.fromarray(cmp)
    d = ImageDraw.Draw(im)
    lab = ImageFont.truetype("DejaVuSansMono.ttf", 26) if os.path.exists("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf") else None
    d.text((30, 20), "48 px", fill=(126, 147, 166), font=lab)
    d.text((30, 560), "52 px", fill=(126, 147, 166), font=lab)
    im.save(os.path.join(OUT, "font_size_48_vs_52.png"))
    # ---------------------------------------------------------------- 6-second clip
    clip_caps = []
    demo = [  # demo timing (not the story timeline) to show three moods in 6 s
        dict(id=9201, src=371, start=0.55, end=2.15, mood="calm"),       # with emphasis on জাহাঙ্গীর
        dict(id=9202, src=374, start=2.30, end=3.90, mood="tension"),
        dict(id=9203, src=379, start=4.05, end=5.80, mood="reveal"),
    ]
    for dm in demo:
        c = copy.deepcopy(caps[dm["src"]])
        shift = dm["start"] - c["start"]
        c["id"], c["mood"] = dm["id"], dm["mood"]
        c["start"], c["end"] = dm["start"], dm["end"]
        for w in c["words"]:
            w["start"] += shift
            w["end"] += shift
        if c.get("emphasis"):
            c["emphasis"]["at"] += shift
            c["emphasis"]["at"] = min(c["emphasis"]["at"], dm["start"] + 1.0)
        if dm["mood"] == "reveal":
            c["emphasis"] = None
        clip_caps.append(c)
    render_captions(clip_caps, os.path.join(WORK, "cap_clip"), 48)
    r = build("wide_photo")
    cam = dict(scale0=1.0, scale1=1.045, pan0=(28, 0), pan1=(-20, -6))
    dur, fps = 6.0, 30
    raw = os.path.join(WORK, "clip_nocap.mov")
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}",
                           "-r", str(fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", raw],
                          stdin=subprocess.PIPE)
    n = int(dur * fps)
    for i in range(n):
        t = i / fps
        fade = min(1.0, t / 0.6, (dur - t) / 0.6)
        fade = fade * fade * (3 - 2 * fade)
        ff.stdin.write(r.frame_8bit(t, cam, dur, 5000 + i, fade=fade).tobytes())
    ff.stdin.close()
    ff.wait()
    # overlay caption clips at their first frames (fade with the picture at the very start/end)
    inputs = ["-i", raw]
    filt = "[0:v]null[v0]"
    last = "v0"
    for k, c in enumerate(clip_caps):
        meta = json.load(open(os.path.join(WORK, "cap_clip", "clips", f"cap_{c['id']:04d}.json")))
        inputs += ["-itsoffset", f"{meta['first_frame'] / fps:.4f}", "-i",
                   os.path.join(WORK, "cap_clip", "clips", f"cap_{c['id']:04d}.mov")]
        filt += f";[{last}][{k + 1}:v]overlay=0:{STRIP_Y}:eof_action=pass[v{k + 1}]"
        last = f"v{k + 1}"
    mp4 = os.path.join(OUT, "test_clip_6s.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", filt, "-map", f"[{last}]",
                    "-c:v", "libx264", "-profile:v", "high", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart",
                    "-t", f"{dur}", mp4], check=True)
    # ---------------------------------------------------------------- title card sample (over shot 1)
    title_job_dir = os.path.join(WORK, "title")
    os.makedirs(title_job_dir, exist_ok=True)
    spec = {"page": os.path.join(ROOT, "captions", "caption_page.html"), "strip": {"y": 0, "h": FH},
            "jobs": [{"id": 1, "mood": "calm", "font_px": 48, "lines": [[""]], "emphasis": None, "gradient": False,
                      "dur_ms": 4000, "frames": [2400.0], "png_t": 2400.0, "full": True,
                      "title": {"text": "নিখুঁত পাপ", "font_px": 96, "tracking": "0.02em", "in_ms": 1400,
                                "left": "11%", "top": "38%",
                                "delay_ms": 600, "out_ms": 1200},
                      "out_dir": os.path.join(title_job_dir, "frames"), "png": os.path.join(title_job_dir, "title.png")}]}
    sp = os.path.join(title_job_dir, "job.json")
    json.dump(spec, open(sp, "w"), ensure_ascii=False)
    subprocess.run(["node", os.path.join(ROOT, "tools", "render_captions.js"), sp], check=True, capture_output=True)
    t = cv2.imread(os.path.join(title_job_dir, "title.png"), cv2.IMREAD_UNCHANGED)
    base = frames["detail_letter"].astype(np.float32) * 0.55          # first shot, dimmed under the title
    a = t[..., 3:4].astype(np.float32) / 255.0
    title_img = t[..., [2, 1, 0]].astype(np.float32) * a + base * (1 - a)
    save(np.clip(title_img, 0, 255).astype(np.uint8), "title_card_sample.png")
    # ---------------------------------------------------------------- contrast numbers
    bone = (0xF1, 0xEB, 0xDD)
    report["contrast"] = {
        "bone_on_darkest_band": round(contrast(bone, (8, 10, 14)), 1),
        "bone_on_bright_band_with_gradient": None,
        "accent_E0B46E_on_dark": round(contrast((0xE0, 0xB4, 0x6E), (8, 10, 14)), 1),
    }
    json.dump(report, open(os.path.join(OUT, "style_test_report.json"), "w"), indent=1)
    print(json.dumps(report, indent=1))


def bright_only():
    caps = {c["id"]: c for c in json.load(open(os.path.join(ROOT, "captions", "captions.json")))["captions"]}
    rb = build("detail_letter", dy=330)
    fb = rb.frame_8bit(1.0, STILL_CAM, 6.0, 31)
    out = {}
    for name, cid, frame in (("bright", 6, fb),):
        cb = copy.deepcopy(caps[cid])
        lb = caption_band_luma(fb, cb["lines"], 48)
        for grad in (False, True):
            cb["gradient"] = grad
            cb["id"] = 9006 + grad
            render_captions([cb], os.path.join(WORK, f"cap_bright_{int(grad)}"), 48)
            save(overlay_png(fb, os.path.join(WORK, f"cap_bright_{int(grad)}", "png", f"cap_{cb['id']:04d}.png")),
                 "caption_on_bright.png" if grad else "caption_on_bright_without_gradient.png")
        out = {"band_luma_p80": round(lb, 3), "gradient": lb > GRAD_THRESHOLD}
    for setup in ("wide_photo", "detail_letter", "emotion_alone"):
        f = cv2.imread(os.path.join(OUT, f"frame_{setup}_clean.png"))[..., ::-1]
        cid = {"wide_photo": 375, "detail_letter": 6, "emotion_alone": 416}[setup]
        out[setup] = round(caption_band_luma(f, caps[cid]["lines"], 48), 3)
    rep = json.load(open(os.path.join(OUT, "style_test_report.json")))
    rep["gradient_rule"] = "p80 luminance under the measured text box > %.2f" % GRAD_THRESHOLD
    rep["bright_sample"] = out
    json.dump(rep, open(os.path.join(OUT, "style_test_report.json"), "w"), indent=1)
    print(out)


def title_only():
    title_job_dir = os.path.join(WORK, "title")
    os.makedirs(title_job_dir, exist_ok=True)
    spec = {"page": os.path.join(ROOT, "captions", "caption_page.html"), "strip": {"y": 0, "h": FH},
            "jobs": [{"id": 1, "mood": "calm", "font_px": 48, "lines": [[""]], "emphasis": None, "gradient": False,
                      "dur_ms": 4000, "frames": [2400.0], "png_t": 2400.0, "full": True,
                      "title": {"text": "নিখুঁত পাপ", "font_px": 96, "tracking": "0.02em", "in_ms": 1400,
                                "left": "11%", "top": "38%", "delay_ms": 600, "out_ms": 1200},
                      "out_dir": os.path.join(title_job_dir, "frames"), "png": os.path.join(title_job_dir, "title.png")}]}
    sp = os.path.join(title_job_dir, "job.json")
    json.dump(spec, open(sp, "w"), ensure_ascii=False)
    subprocess.run(["node", os.path.join(ROOT, "tools", "render_captions.js"), sp], check=True, capture_output=True)
    t = cv2.imread(os.path.join(title_job_dir, "title.png"), cv2.IMREAD_UNCHANGED)
    base = cv2.imread(os.path.join(OUT, "frame_detail_letter_clean.png"))[..., ::-1].astype(np.float32)
    a = t[..., 3:4].astype(np.float32) / 255.0
    save(np.clip(t[..., [2, 1, 0]].astype(np.float32) * a + base * (1 - a), 0, 255).astype(np.uint8), "title_card_sample.png")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "title":
        title_only()
    elif len(sys.argv) > 1 and sys.argv[1] == "bright":
        bright_only()
    else:
        main()
