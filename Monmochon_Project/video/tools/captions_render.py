"""Render caption clips (transparent qtrle .mov, caption strip only) + static review PNGs.

Cached: a caption is re-rendered only if its entry in captions.json (or the renderer/page) changed.

usage: python captions_render.py captions/captions.json [--ids 1,2,3] [--font-px 48] [--out captions]
"""
import argparse, hashlib, json, math, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FPS = 30
STRIP_Y, STRIP_H = 776, 304          # lowest 28 % of 1080 (rounded to even)
RENDERER_FILES = [os.path.join(HERE, "render_captions.js"), os.path.join(ROOT, "captions", "caption_page.html")]


MOOD_OUT = {"calm": 200, "tension": 140, "whisper": 300, "reveal": 300, "release": 300}


def renderer_hash():
    h = hashlib.sha1()
    for p in RENDERER_FILES:
        h.update(open(p, "rb").read())
    return h.hexdigest()[:12]


def emphasis_pos(c):
    e = c.get("emphasis")
    if not e:
        return None
    wi = e["word_index"]
    k = 0
    for li, ln in enumerate(c["lines"]):
        n = len(ln.split(" "))
        if wi < k + n:
            return {"line": li, "word": wi - k, "at_ms": round((e["at"] - c["start"]) * 1000, 1),
                    "accent": bool(c.get("emphasis_accent"))}
        k += n
    return None


def make_job(c, font_px, outdir):
    f0 = math.ceil(c["start"] * FPS - 1e-6)
    f1 = math.floor(c["end"] * FPS + 1e-6)
    frames = [round((f / FPS - c["start"]) * 1000, 3) for f in range(f0, f1 + 1)]
    dur_ms = round((c["end"] - c["start"]) * 1000, 3)
    job = {"id": c["id"], "mood": c["mood"], "font_px": font_px,
           "lines": [ln.split(" ") for ln in c["lines"]], "emphasis": emphasis_pos(c),
           "gradient": bool(c.get("gradient", False)), "dur_ms": dur_ms, "frames": frames,
           "png_t": min(dur_ms - 400, max(800.0, dur_ms * 0.5)) if dur_ms > 1200 else dur_ms * 0.6,
           "title": None}
    e = job["emphasis"]
    if e and dur_ms > 1200:
        # review PNG shows the fully visible state: after the emphasis has eased in, before the exit
        job["png_t"] = min(dur_ms - MOOD_OUT[c["mood"]] - 30, max(job["png_t"], e["at_ms"] + 300))
    return job, f0


def encode(frame_dir, mov):
    lst = json.load(open(os.path.join(frame_dir, "frames.json")))
    seq = tempfile.mkdtemp(dir=frame_dir)
    for i, f in enumerate(lst):
        os.symlink(os.path.join(frame_dir, f), os.path.join(seq, f"s{i:05d}.png"))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(seq, "s%05d.png"),
                    "-c:v", "qtrle", "-g", "600", "-pix_fmt", "argb", mov], check=True)
    return len(lst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("captions")
    ap.add_argument("--ids", default="")
    ap.add_argument("--font-px", type=int, default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "captions"))
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    data = json.load(open(a.captions))
    style = data["meta"].get("style", {})
    font_px = a.font_px or style.get("font_px", 48)
    caps = data["captions"]
    if a.ids:
        want = {int(x) for x in a.ids.split(",")}
        caps = [c for c in caps if c["id"] in want]
    clips = os.path.join(a.out, "clips")
    pngs = os.path.join(a.out, "png")
    os.makedirs(clips, exist_ok=True)
    os.makedirs(pngs, exist_ok=True)
    rh = renderer_hash()
    work = tempfile.mkdtemp(prefix="capr_", dir=os.environ.get("CAP_TMP"))
    jobs, meta = [], {}
    for c in caps:
        job, f0 = make_job(c, font_px, clips)
        key = hashlib.sha1(json.dumps([job, rh], sort_keys=True, ensure_ascii=False).encode()).hexdigest()
        stem = f"cap_{c['id']:04d}"
        mfile = os.path.join(clips, stem + ".json")
        if not a.force and os.path.exists(mfile) and os.path.exists(os.path.join(clips, stem + ".mov")):
            if json.load(open(mfile)).get("key") == key:
                continue
        job["out_dir"] = os.path.join(work, stem)
        job["png"] = os.path.join(pngs, stem + ".png")
        jobs.append(job)
        meta[c["id"]] = {"key": key, "first_frame": f0, "nframes": len(job["frames"]), "start": c["start"],
                         "end": c["end"], "strip_y": STRIP_Y, "font_px": font_px, "renderer": rh}
    print(f"{len(jobs)} caption(s) to render, {len(caps) - len(jobs)} cached")
    if jobs:
        spec = {"page": os.path.join(ROOT, "captions", "caption_page.html"),
                "strip": {"y": STRIP_Y, "h": STRIP_H}, "jobs": jobs}
        sp = os.path.join(work, "jobs.json")
        json.dump(spec, open(sp, "w"), ensure_ascii=False)
        subprocess.run(["node", os.path.join(HERE, "render_captions.js"), sp], check=True,
                       env=dict(os.environ, NODE_PATH=os.environ.get("NODE_PATH", "")))
        for job in jobs:
            stem = f"cap_{job['id']:04d}"
            n = encode(job["out_dir"], os.path.join(clips, stem + ".mov"))
            assert n == meta[job["id"]]["nframes"]
            json.dump(meta[job["id"]], open(os.path.join(clips, stem + ".json"), "w"))
            shutil.rmtree(job["out_dir"])
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
