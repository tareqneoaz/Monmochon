"""Step 8/9: build the video from layers/ + shot_list.json + captions + the story audio.

Picture : every frame composited in float32 linear light (cv2.warpAffine, smootherstep camera),
          transitions in linear light, grain + TPDF dither last, raw RGB piped to ffmpeg.
          Rendered as segments (a segment = shots joined by non-cut transitions) in parallel;
          each segment is cached by the hash of its shot entries + layer keys + compositor code,
          so a revision re-renders only the segments it touches.
          Captionless intermediate: build/picture/seg_*.mov (ProRes 422 LT, 10-bit 4:2:2, bt709).
Captions: the gradient rule (80th-percentile sRGB luminance inside the text box > 0.22) is measured
          on the rendered picture; clips are rendered by captions_render.py (cached) and laid into
          one transparent strip track (build/captions_strip*.mov).
Output  : final/story_1080p.mp4 (captions), final/story_1080p_nocaptions.mp4, final/captions.srt
          (H.264 High, CRF 15, preset slow, yuv420p, bt709, +faststart, AAC 256k).
Usage   : build_video.py [--jobs 4] [--range A B] [--out NAME] [--no-final]
"""
import sys, os, json, math, hashlib, argparse, subprocess, time, shutil
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
BUILD = os.path.join(ROOT, "build")
PIC = os.path.join(BUILD, "picture")
FINAL = os.path.join(ROOT, "final")
FPS = 30
FW, FH = 1920, 1080
FONT_PX = 52                                   # approved in step 4
TRANS = {"crossfade": 0.8, "match": 0.5, "dip": 1.2}
FADE_IN, FADE_OUT = 0.8, 3.0
STRIP_Y, STRIP_H = 776, 304
GRAD_P80 = 0.22
PRORES = ["-c:v", "prores_ks", "-profile:v", "1", "-vendor", "apl0", "-pix_fmt", "yuv422p10le",
          "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv"]
X264 = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709", "-movflags", "+faststart"]
AAC = ["-c:a", "aac", "-b:a", "256k", "-ar", "48000"]
LUMW = np.float32([0.2126, 0.7152, 0.0722])


def smootherstep(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * x * (x * (6 * x - 15) + 10)


def sha(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()


# ------------------------------------------------------------------ timeline
def load():
    sl = json.load(open(os.path.join(ROOT, "shot_list.json")))
    shots = sl["shots"]
    for a, b in zip(shots, shots[1:]):
        assert abs(a["end"] - b["start"]) < 1e-6, (a["id"], b["id"])
    prog = json.load(open(os.path.join(ROOT, "progress.json")))
    audio = os.path.normpath(os.path.join(ROOT, prog["inputs"]["audio"]["path"]))
    total = sl["meta"]["audio_duration"]
    return shots, audio, total


def boundaries(shots):
    """transition out of shot i: (kind, D) with D clamped to 80 % of the shorter neighbour"""
    out = []
    for i, s in enumerate(shots):
        k = s.get("transition_out", "cut")
        if i + 1 < len(shots) and k in TRANS:
            D = min(TRANS[k], 0.8 * min(s["duration"], shots[i + 1]["duration"]))
            out.append((k, D))
        else:
            out.append(("cut", 0.0))
    return out


def first_frame(t):
    return int(math.ceil(t * FPS - 1e-6))


def segments(shots, bd, total):
    segs, cur = [], []
    for i, s in enumerate(shots):
        cur.append(i)
        if bd[i][0] == "cut":
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    N = int(round(total * FPS))
    out = []
    for k, idx in enumerate(segs):
        f0 = first_frame(shots[idx[0]]["start"])
        f1 = first_frame(shots[segs[k + 1][0]]["start"]) if k + 1 < len(segs) else N
        out.append(dict(k=k, shots=idx, f0=f0, f1=f1))
    return out, N


def code_hash():
    return sha(*[open(os.path.join(TOOLS, f), "rb").read() for f in ("compose.py", "layers_io.py", "scene.py", "build_video.py")])


def seg_key(seg, shots, bd, total, chash):
    parts = []
    for i in seg["shots"]:
        lk = json.load(open(os.path.join(ROOT, "layers", shots[i]["id"], "shot.json")))["key"]
        parts.append([shots[i], lk, bd[i]])
    return sha(parts, seg["f0"], seg["f1"], total, TRANS, FADE_IN, FADE_OUT, chash)


# ------------------------------------------------------------------ picture worker
class Timeline:
    def __init__(self, shots, bd, total):
        self.shots, self.bd, self.total = shots, bd, total
        self.R = {}
        from compose import cam_from_shot
        self.cams = [cam_from_shot(s) for s in shots]

    def r(self, i):
        if i not in self.R:
            from layers_io import load_renderer
            self.R[i] = load_renderer(self.shots[i]["id"], self.shots[i])
        return self.R[i]

    def drop_except(self, keep):
        for i in list(self.R):
            if i not in keep:
                del self.R[i]

    def lin(self, i, t):
        s = self.shots[i]
        return self.r(i).frame_linear(t - s["start"], self.cams[i], s["duration"])

    def shot_at(self, t, hint=0):
        i = hint
        while i + 1 < len(self.shots) and t >= self.shots[i]["end"]:
            i += 1
        while i > 0 and t < self.shots[i]["start"]:
            i -= 1
        return i

    def frame(self, n, i):
        t = n / FPS
        sh = self.shots[i]
        pair = None
        if i > 0 and self.bd[i - 1][1] > 0 and t - sh["start"] < self.bd[i - 1][1] / 2:
            pair = (i - 1, i)
        elif i + 1 < len(self.shots) and self.bd[i][1] > 0 and sh["end"] - t <= self.bd[i][1] / 2:
            pair = (i, i + 1)
        if pair is None:
            lin = self.lin(i, t)
        else:
            a, b = pair
            kind, D = self.bd[a]
            T = self.shots[a]["end"]
            if kind == "dip":
                lin = self.lin(a, t) * smootherstep((T - t) / (D / 2)) if t < T else self.lin(b, t) * smootherstep((t - T) / (D / 2))
            else:
                w = smootherstep((t - (T - D / 2)) / D)
                lin = self.lin(a, t) * (1 - w) + self.lin(b, t) * w
        g = 1.0
        if t < FADE_IN:
            g *= smootherstep(t / FADE_IN)
        if t > self.total - FADE_OUT:
            g *= smootherstep((self.total - t) / FADE_OUT)
        if g != 1.0:
            lin = lin * g
        from compose import finish
        return finish(lin, n, getattr(self.r(i), "grain", 0.016))


def render_segment(args):
    seg, key, shots, bd, total, cap_boxes = args
    cv2.setNumThreads(1)
    t0 = time.time()
    out = os.path.join(PIC, f"seg_{seg['k']:04d}.mov")
    tmp = out + ".part.mov"
    tl = Timeline(shots, bd, total)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{FW}x{FH}", "-r", str(FPS),
           "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int",
           *PRORES, "-threads", "2", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    # caption sample frames inside this segment: {frame: [cap ids]}
    want = {}
    for cid, (fr, box) in cap_boxes.items():
        for f in fr:
            if seg["f0"] <= f < seg["f1"]:
                want.setdefault(f, []).append(cid)
    stats = {}
    i = seg["shots"][0]
    try:
        for n in range(seg["f0"], seg["f1"]):
            i = tl.shot_at(n / FPS, i)
            tl.drop_except({i - 1, i, i + 1})
            img = tl.frame(n, i)
            p.stdin.write(img.tobytes())
            for cid in want.get(n, []):
                x0, y0, x1, y1 = cap_boxes[cid][1]
                y = (img[y0:y1, x0:x1].astype(np.float32) / 255.0) @ LUMW
                stats.setdefault(cid, []).append(float(np.percentile(y, 80)))
        p.stdin.close()
        if p.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    except Exception:
        p.kill()
        raise
    os.replace(tmp, out)
    json.dump(dict(key=key, f0=seg["f0"], f1=seg["f1"], shots=[shots[j]["id"] for j in seg["shots"]],
                   cap_p80=stats, seconds=time.time() - t0), open(out[:-4] + ".json", "w"))
    return seg["k"], (seg["f1"] - seg["f0"]), time.time() - t0


# ------------------------------------------------------------------ captions
def caption_boxes(caps):
    """text box of each caption (frame coords) from its rendered PNG; alpha > 0.6 excludes the gradient"""
    out = {}
    for c in caps:
        p = os.path.join(ROOT, "captions", "png", f"cap_{c['id']:04d}.png")
        box = (230, 830, 1690, 990)
        if os.path.exists(p):
            a = cv2.imread(p, cv2.IMREAD_UNCHANGED)[..., 3]
            ys, xs = np.nonzero(a > 153)
            if ys.size:
                box = (max(0, int(xs.min()) - 12), STRIP_Y + max(0, int(ys.min()) - 12),
                       min(FW, int(xs.max()) + 13), STRIP_Y + min(STRIP_H, int(ys.max()) + 13))
        d = c["end"] - c["start"]
        fr = sorted({first_frame(c["start"] + min(0.3, d / 4)), first_frame(c["start"] + d / 2),
                     first_frame(c["end"] - min(0.3, d / 4))})
        out[c["id"]] = (fr, box)
    return out


def render_captions(caps, gradient, ids=None):
    data = json.load(open(os.path.join(ROOT, "captions", "captions.json")))
    for c in data["captions"]:
        c["gradient"] = bool(gradient.get(str(c["id"]), gradient.get(c["id"], False)))
    data["meta"]["style"] = dict(data["meta"].get("style", {}), font_px=FONT_PX)
    p = os.path.join(BUILD, "captions_build.json")
    json.dump(data, open(p, "w"), ensure_ascii=False)
    os.makedirs(os.path.join(BUILD, "tmp"), exist_ok=True)
    os.environ.setdefault("CAP_TMP", os.path.join(BUILD, "tmp"))
    cmd = [sys.executable, os.path.join(TOOLS, "captions_render.py"), p, "--font-px", str(FONT_PX)]
    if ids:
        cmd += ["--ids", ",".join(str(i) for i in ids)]
    subprocess.run(cmd, check=True)


def caption_strip(caps, f0, f1, out):
    """one transparent strip track for frames [f0, f1): each caption clip at its first frame"""
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "argb", "-s", f"{FW}x{STRIP_H}", "-r", str(FPS),
           "-i", "-", "-c:v", "qtrle", "-g", "300", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    blank = bytes(FW * STRIP_H * 4)
    fsz = FW * STRIP_H * 4
    clips = []
    for c in caps:
        m = json.load(open(os.path.join(ROOT, "captions", "clips", f"cap_{c['id']:04d}.json")))
        a, b = m["first_frame"], m["first_frame"] + m["nframes"]
        if b > f0 and a < f1:
            clips.append((a, b, os.path.join(ROOT, "captions", "clips", f"cap_{c['id']:04d}.mov")))
    clips.sort()
    n = f0
    for a, b, mov in clips:
        start, stop = max(a, n), min(b, f1)     # a clip starting before f0 (or before the previous one ends) is trimmed
        if start >= stop:
            continue
        while n < start:
            p.stdin.write(blank)
            n += 1
        dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mov, "-f", "rawvideo", "-pix_fmt", "argb", "-"],
                               stdout=subprocess.PIPE)
        skip = start - a
        while n < stop:
            buf = dec.stdout.read(fsz)
            if len(buf) < fsz:
                break
            if skip > 0:
                skip -= 1
                continue
            p.stdin.write(buf)
            n += 1
        dec.stdout.close()
        dec.kill()
        dec.wait()
    while n < f1:
        p.stdin.write(blank)
        n += 1
    p.stdin.close()
    assert p.wait() == 0


# ------------------------------------------------------------------ final encodes
def encode(concat, strip, audio, t0, dur, out, captions=True):
    cmd = ["ffmpeg", "-v", "error", "-stats", "-y", "-f", "concat", "-safe", "0", "-i", concat]
    if captions:
        cmd += ["-i", strip]
    cmd += ["-ss", f"{t0:.6f}", "-t", f"{dur:.6f}", "-i", audio]
    if captions:
        cmd += ["-filter_complex", f"[1:v]format=yuva444p[c];[0:v]format=yuv444p[p];[p][c]overlay=0:{STRIP_Y}:format=yuv444,"
                                   "format=yuv420p[v]", "-map", "[v]", "-map", "2:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a", "-vf", "format=yuv420p"]
    cmd += [*X264, *AAC, "-t", f"{dur:.6f}", out]
    subprocess.run(cmd, check=True)


def probe(p):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height,duration,pix_fmt,profile:format=duration,size",
                                   "-of", "json", p], capture_output=True, text=True).stdout)
    return j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--range", nargs=2, type=float, default=None, help="seconds; snapped outward to segment edges")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-final", action="store_true")
    a = ap.parse_args()
    T0 = time.time()
    shots, audio, total = load()
    bd = boundaries(shots)
    segs, N = segments(shots, bd, total)
    if a.range:
        f_a, f_b = a.range[0] * FPS, a.range[1] * FPS
        segs = [s for s in segs if s["f1"] > f_a and s["f0"] < f_b]
    F0, F1 = segs[0]["f0"], segs[-1]["f1"]
    os.makedirs(PIC, exist_ok=True)
    caps_all = json.load(open(os.path.join(ROOT, "captions", "captions.json")))["captions"]
    caps = [c for c in caps_all if c["end"] > F0 / FPS and c["start"] < F1 / FPS]
    print(f"range {F0 / FPS:.2f}-{F1 / FPS:.2f} s, {len(segs)} segments, {F1 - F0} frames, {len(caps)} captions", flush=True)

    # 1. captions without the gradient decision yet (cached) -> text boxes
    gpath = os.path.join(BUILD, "caption_gradient.json")
    gradient = json.load(open(gpath)) if os.path.exists(gpath) else {}
    render_captions(caps, gradient, [c["id"] for c in caps])
    boxes = caption_boxes(caps)

    # 2. picture segments (cached)
    chash = code_hash()
    todo = []
    for s in segs:
        key = seg_key(s, shots, bd, total, chash)
        mp = os.path.join(PIC, f"seg_{s['k']:04d}.json")
        if os.path.exists(mp) and json.load(open(mp)).get("key") == key and os.path.exists(mp[:-5] + ".mov"):
            continue
        todo.append((s, key, shots, bd, total, {cid: boxes[cid] for cid in boxes}))
    print(f"{len(todo)} segments to render, {len(segs) - len(todo)} cached", flush=True)
    todo.sort(key=lambda x: -(x[0]["f1"] - x[0]["f0"]))          # longest first: better packing
    from concurrent.futures import ProcessPoolExecutor
    done_frames, t1 = 0, time.time()
    with ProcessPoolExecutor(a.jobs) as ex:
        for k, nf, dt in ex.map(render_segment, todo):
            done_frames += nf
            el = time.time() - t1
            print(f"seg {k}: {nf} frames {dt:.0f}s ({nf / max(dt, 1e-3):.2f} fps)  total {done_frames} frames {el:.0f}s "
                  f"= {done_frames / max(el, 1e-3):.2f} fps", flush=True)
    pic_time = time.time() - t1

    # 3. gradient rule from the rendered picture -> re-render captions that need it
    for s in segs:
        m = json.load(open(os.path.join(PIC, f"seg_{s['k']:04d}.json")))
        for cid, v in m.get("cap_p80", {}).items():
            gradient[str(cid)] = max(v) > GRAD_P80
    json.dump(gradient, open(gpath, "w"), indent=0)
    render_captions(caps, gradient, [c["id"] for c in caps])
    if a.no_final:
        return
    # 4. strip + encodes
    name = a.out or "story_1080p"
    outdir = FINAL if not a.range else os.path.join(ROOT, "test_render")
    os.makedirs(outdir, exist_ok=True)
    concat = os.path.join(BUILD, f"{name}_picture.txt")
    with open(concat, "w") as f:
        for s in segs:
            f.write(f"file '{os.path.join(PIC, 'seg_%04d.mov' % s['k'])}'\n")
    strip = os.path.join(BUILD, f"{name}_captions_strip.mov")
    caption_strip(caps, F0, F1, strip)
    t_a, dur = F0 / FPS, (F1 - F0) / FPS
    t2 = time.time()
    out_c = os.path.join(outdir, f"{name}.mp4")
    out_n = os.path.join(outdir, f"{name}_nocaptions.mp4")
    encode(concat, strip, audio, t_a, dur, out_c, captions=True)
    if not a.range:
        encode(concat, strip, audio, t_a, dur, out_n, captions=False)
        shutil.copy(os.path.join(ROOT, "captions", "captions.srt"), os.path.join(FINAL, "captions.srt"))
    enc_time = time.time() - t2
    pr = probe(out_c)
    vd = [s for s in pr["streams"] if s["codec_type"] == "video"][0]
    ad = [s for s in pr["streams"] if s["codec_type"] == "audio"][0]
    rep = dict(file=os.path.relpath(out_c, ROOT), range=[t_a, t_a + dur], resolution=f"{vd['width']}x{vd['height']}",
               profile=vd.get("profile"), pix_fmt=vd.get("pix_fmt"), duration=float(pr["format"]["duration"]),
               video_s=float(vd["duration"]), audio_s=float(ad["duration"]),
               av_diff_ms=round(1000 * (float(vd["duration"]) - float(ad["duration"])), 1),
               size_mb=round(int(pr["format"]["size"]) / 1e6, 1), picture_render_s=round(pic_time), encode_s=round(enc_time),
               total_s=round(time.time() - T0), gradient_captions=sum(1 for c in caps if gradient.get(str(c["id"]))))
    json.dump(rep, open(os.path.join(outdir, f"{name}_report.json"), "w"), indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
