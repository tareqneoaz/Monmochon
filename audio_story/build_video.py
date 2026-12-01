"""STEP 8/9: build the video.

  python build_video.py --range 230 320     test render (captions + audio) -> build/test_render_230-320.mp4
  python build_video.py                     full render -> final/story_1080p.mp4, story_1080p_nocaptions.mp4,
                                            captions.srt, thumbnails, video_report.json
  python build_video.py --patch-from 379.5  revision: re-render only frames from that time, splice them into
                                            build/captionless.mkv (all-intra FFV1, frame-exact), then re-encode

Pipeline: shots (layers/NN) -> per-chunk FFV1 segments rendered in parallel (transitions, fades,
grain, vignette applied; no captions) -> one lossless intermediate (build/captionless.mkv)
-> bottom-gradient decision per caption from the real frames (captions.json updated, changed
clips re-rendered) -> captions overlaid in one pass -> H.264 (single lossy encode per output).
Audio: final/story_final.wav (else voice.wav), untouched; video length = audio length.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "captions"))
sys.path.insert(0, str(ROOT / "tools"))
import caplib  # noqa: E402
import noir  # noqa: E402
from compositor import ShotRender  # noqa: E402

FPS = 30
XFADE, DIP = 0.40, 0.45            # half-widths (s)
FADE_IN, FADE_OUT = 0.6, 1.2
SIZE = 52
ENV = dict(os.environ, NODE_PATH="/opt/node-tools/node_modules")
X264 = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p",
        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-movflags", "+faststart"]


def audio_path():
    p = ROOT / "final" / "story_final.wav"
    return p if p.exists() else ROOT / "voice.wav"


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def load_shots():
    return json.loads((ROOT / "shot_list.json").read_text(encoding="utf-8"))["shots"]


def plan(t, shots, total):
    """What to draw at time t: list of (shot index, weight) and the dip/fade multiplier."""
    k = next((i for i, s in enumerate(shots) if s["start"] <= t < s["end"]), len(shots) - 1)
    parts, mult = [(k, 1.0)], 1.0
    for j in (k - 1, k):                       # the cut before and after this shot
        if j < 0 or j + 1 >= len(shots):
            continue
        a, b, c = shots[j], shots[j + 1], shots[j]["end"]
        tr = a["transition_out"]
        if tr == "crossfade" and abs(t - c) < XFADE:
            w = noir.smootherstep((t - (c - XFADE)) / (2 * XFADE))
            parts = [(j, 1 - w), (j + 1, w)]
        elif tr == "dip to black" and abs(t - c) < DIP:
            mult *= noir.smootherstep(abs(t - c) / DIP)
    mult *= min(1.0, t / FADE_IN, max(0.0, (total - t) / FADE_OUT))
    return parts, mult


def render_chunk(args):
    """Render frames [f0, f1) to an FFV1 segment."""
    f0, f1, out, total, ss = args
    shots = load_shots()
    cache = {}
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080",
                           "-r", str(FPS), "-i", "-", "-c:v", "ffv1", "-level", "3", "-g", "1", "-slices", "16",
                           "-pix_fmt", "yuv444p", str(out)], stdin=subprocess.PIPE)
    for i in range(f0, f1):
        t = i / FPS
        parts, mult = plan(t, shots, total)
        acc = None
        for k, w in parts:
            if k not in cache:
                cache = {kk: v for kk, v in cache.items() if abs(kk - k) <= 1}
                cache[k] = ShotRender(shots[k], ss=ss)
            sr = cache[k]
            rgb = sr.rgb(t - shots[k]["start"])
            acc = rgb * w if acc is None else acc + rgb * w
        m = cache[parts[-1][0]].meta
        f8 = noir.finish(acc * mult, i, vignette=m["vignette"], tight=m["tight"])
        ff.stdin.write(f8.tobytes())
    ff.stdin.close()
    ff.wait()
    return out


def render_captionless(f0, f1, total, jobs, ss, out):
    seg_dir = ROOT / "build" / "segments"
    jobs = min(jobs, max(1, (f1 - f0) // 60))
    shutil.rmtree(seg_dir, ignore_errors=True)
    seg_dir.mkdir(parents=True)
    n = max(jobs * 3, (f1 - f0) // 300)
    edges = np.linspace(f0, f1, n + 1).astype(int)
    tasks = [(int(a), int(b), seg_dir / f"seg_{k:04d}.mkv", total, ss) for k, (a, b) in enumerate(zip(edges, edges[1:])) if b > a]
    with Pool(jobs) as p:
        done = 0
        for _ in p.imap_unordered(render_chunk, tasks):
            done += 1
            print(f"  segments {done}/{len(tasks)}", flush=True)
    lst = seg_dir / "list.txt"
    lst.write_text("".join(f"file '{t[2]}'\n" for t in tasks))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    shutil.rmtree(seg_dir)


def read_frames(path, start_frame=0, count=None):
    """Yield RGB frames from the intermediate (frame-accurate)."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    vf = [f"select=gte(n\\,{start_frame})"] if start_frame else []
    if vf:
        cmd += ["-vf", ",".join(vf), "-vsync", "0"]
    cmd += ["-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = 0
    sz = 1920 * 1080 * 3
    while count is None or n < count:
        b = p.stdout.read(sz)
        if len(b) < sz:
            break
        yield np.frombuffer(b, np.uint8).reshape(1080, 1920, 3)
        n += 1
    p.stdout.close()
    p.wait()


def decide_gradients(inter, f0, caps):
    """Sample the captionless frames under each caption; set bottom_gradient; return changed ids."""
    want = {}
    for c in caps:
        for t in (c["start"] + 0.3, (c["start"] + c["end"]) / 2, c["end"] - 0.3):
            want.setdefault(int(round(t * FPS)) - f0, []).append(c["id"])
    samples = {}
    for n, fr in enumerate(read_frames(inter)):
        if n in want:
            for cid in want[n]:
                samples.setdefault(cid, []).append(fr.copy())
    changed = []
    for c in caps:
        if c["id"] in samples:
            g, m, p90 = caplib.needs_gradient(samples[c["id"]])
            if g != c["bottom_gradient"]:
                c["bottom_gradient"] = g
                changed.append(c["id"])
    return changed


def rehash(c):
    import hashlib
    c.pop("hash", None)
    c["hash"] = hashlib.sha1(json.dumps(c, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def overlay_encode(inter, f0, nframes, caps, shots, total, audio, a_start, out):
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS),
                           "-i", "-", "-ss", f"{a_start:.6f}", "-t", f"{nframes / FPS:.6f}", "-i", str(audio),
                           "-map", "0:v", "-map", "1:a"] + X264 + ["-c:a", "aac", "-b:a", "256k", str(out)], stdin=subprocess.PIPE)
    active = {}
    for n, fr in enumerate(read_frames(inter, 0, nframes)):
        i = f0 + n
        t = i / FPS
        fr = fr.copy()
        _, mult = plan(t, shots, total)
        for c in caps:
            s0 = int(round(c["start"] * FPS))
            if c["id"] not in active and s0 <= i < s0 + 5 and c["end"] * FPS > i:
                active[c["id"]] = (s0, caplib.decode_clip(caplib.clip_path(c, SIZE)))
        for cid in list(active):
            s0, clip = active[cid]
            k = i - s0
            if k >= len(clip):
                del active[cid]
                continue
            if k >= 0:
                fr = noir.overlay_rgba(fr, clip[k], caplib.STRIP_Y, opacity=mult)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    ff.wait()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--range", nargs=2, type=float)
    ap.add_argument("-j", type=int, default=4)
    ap.add_argument("--ss", type=int, default=1)
    ap.add_argument("--patch-from", type=float)
    a = ap.parse_args()
    t0 = time.time()
    audio = audio_path()
    total = duration(audio)
    nf_total = int(round(total * FPS))
    f0, f1 = (int(round(a.range[0] * FPS)), int(round(a.range[1] * FPS))) if a.range else (0, nf_total)
    shots = load_shots()
    inter = ROOT / "build" / ("captionless.mkv" if not a.range else f"captionless_{f0}_{f1}.mkv")
    print(f"audio {audio.name} {total:.3f}s, frames {f0}-{f1}")
    if a.patch_from is not None and not a.range:
        n0 = int(round(a.patch_from * FPS))
        part1, part2 = ROOT / "build" / "patch_part1.mkv", ROOT / "build" / "patch_part2.mkv"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(inter), "-map", "0:v", "-frames:v", str(n0), "-c", "copy", str(part1)], check=True)
        render_captionless(n0, f1, total, a.j, a.ss, part2)
        lst = ROOT / "build" / "patch_list.txt"
        lst.write_text(f"file '{part1}'\nfile '{part2}'\n")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(inter)], check=True)
        for f in (part1, part2, lst):
            f.unlink()
        n = int(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries",
                                "stream=nb_read_packets", "-of", "csv=p=0", str(inter)], capture_output=True, text=True).stdout)
        assert n == f1, f"patched intermediate has {n} frames, expected {f1}"
        print(f"patched frames {n0}-{f1} into {inter.name} ({n} frames)")
    else:
        render_captionless(f0, f1, total, a.j, a.ss, inter)
    t_render = time.time() - t0
    capdoc = caplib.load_captions()
    caps = capdoc["captions"]
    in_range = [c for c in caps if c["end"] * FPS > f0 and c["start"] * FPS < f1]
    changed = decide_gradients(inter, f0, in_range)
    if changed:
        for c in caps:
            if c["id"] in changed:
                rehash(c)
        (ROOT / "captions" / "captions.json").write_text(json.dumps(capdoc, ensure_ascii=False, indent=1), encoding="utf-8")
        subprocess.run(["node", str(ROOT / "captions" / "render_captions.cjs"), "--size", str(SIZE)] + [str(x) for x in changed],
                       check=True, env=ENV)
    if a.range:
        out = ROOT / "build" / f"test_render_{int(a.range[0])}-{int(a.range[1])}.mp4"
        overlay_encode(inter, f0, f1 - f0, in_range, shots, total, audio, f0 / FPS, out)
        rep = {"file": str(out.relative_to(ROOT)), "range_s": a.range, "gradient_on": [c["id"] for c in in_range if c["bottom_gradient"]],
               "render_s": round(t_render), "total_s": round(time.time() - t0)}
    else:
        fin = ROOT / "final"
        overlay_encode(inter, 0, nf_total, caps, shots, total, audio, 0.0, fin / "story_1080p.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(inter), "-i", str(audio), "-map", "0:v", "-map", "1:a"] + X264 +
                       ["-c:a", "aac", "-b:a", "256k", "-t", f"{nf_total / FPS:.6f}", str(fin / "story_1080p_nocaptions.mp4")], check=True)
        shutil.copy(ROOT / "captions" / "captions.srt", fin / "captions.srt")
        thumbs(inter, shots, fin)
        rep = report(fin, total, t0)
        (fin / "video_report.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


def thumbs(inter, shots, fin):
    """Two candidates without captions, each with an empty dark area for a title."""
    for k, (sid, frac) in enumerate(((1, 0.5), (36, 0.5)), 1):
        s = shots[sid - 1]
        n = int(round((s["start"] + (s["end"] - s["start"]) * frac) * FPS))
        fr = next(read_frames(inter, n, 1))
        cv2.imwrite(str(fin / f"thumbnail_{k}.jpg"), cv2.resize(fr, (1280, 720), interpolation=cv2.INTER_AREA)[..., ::-1],
                    [cv2.IMWRITE_JPEG_QUALITY, 92])


def report(fin, total, t0):
    def probe(p):
        j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(p)],
                                      capture_output=True, text=True).stdout)
        v = next(s for s in j["streams"] if s["codec_type"] == "video")
        au = next(s for s in j["streams"] if s["codec_type"] == "audio")
        return {"resolution": f"{v['width']}x{v['height']}", "fps": v["r_frame_rate"], "video_s": float(v["duration"]),
                "audio_s": float(au["duration"]), "av_diff_ms": round(abs(float(v["duration"]) - float(au["duration"])) * 1000, 1),
                "size_mb": round(int(j["format"]["size"]) / 1e6, 1), "color": v.get("color_primaries")}
    return {"audio_source_s": round(total, 3), "story_1080p.mp4": probe(fin / "story_1080p.mp4"),
            "story_1080p_nocaptions.mp4": probe(fin / "story_1080p_nocaptions.mp4"), "render_time_s": round(time.time() - t0)}


if __name__ == "__main__":
    main()
