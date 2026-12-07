"""Estimate word-level timing for transcript sentences (no heavy aligner).

The sentence aligner gives sentence start/end only. Words are spread across
the sentence by grapheme-cluster count, but only over the *voiced* part of
the sentence (internal pauses measured from the original voice parts are
skipped), and word boundaries near a measured pause are snapped onto it.
Every word is marked "estimated".

Reads (never writes) the original voice parts and the audio project's
transcript; writes video/transcript.json.

usage: python word_timing.py ../transcript/transcript.json ../input/parts transcript.json
"""
import json, subprocess, sys
import numpy as np
import regex

SR = 16000
HOP = 0.010
GAP_MIN = 0.12          # a pause inside a sentence
SNAP = 0.25             # snap a word boundary onto a pause edge within this distance
PUNCT = "।,;:!?—–-“”\"'‘’()…."


def load_mono(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def envelope_db(x):
    n = int(SR * HOP)
    m = len(x) // n
    r = np.sqrt(np.mean(x[: m * n].reshape(m, n) ** 2, axis=1) + 1e-12)
    return 20 * np.log10(r)


def clusters(word):
    return [g for g in regex.findall(r"\X", word) if not all(c in PUNCT for c in g)]


def voiced_segments(env, thr, t0, t1):
    a, b = int(t0 / HOP), max(int(t0 / HOP) + 1, int(np.ceil(t1 / HOP)))
    v = env[a:b] > thr
    segs, i = [], 0
    while i < len(v):
        if v[i]:
            j = i
            while j < len(v) and v[j]:
                j += 1
            segs.append([(a + i) * HOP, (a + j) * HOP])
            i = j
        else:
            i += 1
    # merge segments separated by less than GAP_MIN
    out = []
    for s in segs:
        if out and s[0] - out[-1][1] < GAP_MIN:
            out[-1][1] = s[1]
        else:
            out.append(s)
    out = [x for x in out if x[1] - x[0] >= 0.12] if any(x[1] - x[0] >= 0.12 for x in out) else out
    if not out:
        return [[t0, t1]]
    out[0][0] = max(out[0][0], t0)
    out[-1][1] = min(out[-1][1], t1)
    return out


def time_at(segs, frac):
    tot = sum(b - a for a, b in segs)
    target = frac * tot
    for a, b in segs:
        if target <= (b - a) + 1e-9:
            return a + target
        target -= b - a
    return segs[-1][1]


def spans_ok(anchors, n, w, segs, t0, t1, per_cluster=0.05):
    cuts = [0] + sorted(anchors) + [n]
    for i in range(len(cuts) - 1):
        k0, k1 = cuts[i], cuts[i + 1]
        lo = t0 if k0 == 0 else anchors[k0][1]
        hi = t1 if k1 == n else anchors[k1][0]
        voiced = sum(max(0.0, min(b, hi) - max(a, lo)) for a, b in segs)
        if voiced < per_cluster * w[k0:k1].sum():
            return False
    return True


def main(src, parts_dir, dst):
    t = json.load(open(src))
    offs = {p["part"]: p["offset"] for p in t["timeline"]["parts"]}
    envs, thr = {}, {}
    for p in offs:
        e = envelope_db(load_mono(f"{parts_dir}/{p}.wav"))
        envs[p] = e
        thr[p] = np.percentile(e, 95) - 32.0     # speech floor relative to the loud speech level
    stats = {"sentences": 0, "words": 0, "snapped_boundaries": 0}
    for s in t["sentences"]:
        p = s["part"]
        o = offs[p]
        t0, t1 = s["start"] - o, s["end"] - o
        segs = voiced_segments(envs[p], thr[p], t0, t1)
        # sentence text starts with speech: begin words at sentence start, end at sentence end
        segs[0][0] = t0
        segs[-1][1] = t1
        words = s["text"].split()
        w = np.array([max(1, len(clusters(x))) for x in words], float)
        cum = np.concatenate([[0], np.cumsum(w)]) / w.sum()
        bounds = [time_at(segs, f) for f in cum]
        n = len(words)
        gaps = [(segs[i][1], segs[i + 1][0]) for i in range(len(segs) - 1)]
        anchors = {}                      # boundary k -> (end of word k-1, start of word k)
        for ga, gb in gaps:
            mid = 0.5 * (ga + gb)
            best = None
            for k in range(1, n):
                if k in anchors or abs(bounds[k] - mid) > 0.6:
                    continue
                sc = abs(bounds[k] - mid) - (0.35 if words[k - 1][-1] in PUNCT else 0.0)
                if best is None or sc < best[0]:
                    best = (sc, k)
            if best is None:
                continue
            k = best[1]
            if any((kk < k and anchors[kk][1] > ga) or (kk > k and anchors[kk][0] < gb) for kk in anchors):
                continue
            trial = dict(anchors); trial[k] = (ga, gb)
            if not spans_ok(trial, n, w, segs, t0, t1):
                continue
            anchors[k] = (ga, gb)
            stats["snapped_boundaries"] += 1
        # re-spread words between anchors over the voiced time inside each span
        cuts = [0] + sorted(anchors) + [n]
        starts, ends = [0.0] * n, [0.0] * n
        for i in range(len(cuts) - 1):
            k0, k1 = cuts[i], cuts[i + 1]
            lo = t0 if k0 == 0 else anchors[k0][1]
            hi = t1 if k1 == n else anchors[k1][0]
            sub = [[max(a, lo), min(b, hi)] for a, b in segs if min(b, hi) > max(a, lo)] or [[lo, hi]]
            sub[0][0], sub[-1][1] = lo, hi
            ww = w[k0:k1]
            cc = np.concatenate([[0], np.cumsum(ww)]) / ww.sum()
            bb = [time_at(sub, f) for f in cc]
            for j in range(k1 - k0):
                starts[k0 + j], ends[k0 + j] = bb[j], bb[j + 1]
        s["words"] = [{"w": x, "start": round(o + a, 3), "end": round(o + b, 3), "estimated": True}
                      for x, a, b in zip(words, starts, ends)]
        # monotonic guard
        for i in range(1, len(s["words"])):
            if s["words"][i]["start"] < s["words"][i - 1]["end"]:
                s["words"][i]["start"] = s["words"][i - 1]["end"]
            if s["words"][i]["end"] < s["words"][i]["start"]:
                s["words"][i]["end"] = s["words"][i]["start"]
        s["word_timing"] = "estimated: grapheme-proportional over voiced time, snapped to measured pauses"
        stats["sentences"] += 1
        stats["words"] += len(words)
    t["word_timing"] = {"method": "estimated (no word-level aligner run)", **stats}
    json.dump(t, open(dst, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(stats))


if __name__ == "__main__":
    main(*sys.argv[1:4])
