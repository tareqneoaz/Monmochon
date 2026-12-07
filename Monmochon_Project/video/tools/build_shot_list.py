"""Step 5: turn tools/shot_plan.py into shot_list.json (+ shot_list.md table).

Cuts: at the sentence (or caption, for split sentences) boundary named in the
plan. A cut sits in the middle of the natural pause before the next phrase, or
150 ms before the next phrase when the pause is shorter than 0.25 s.
"""
import json, sys, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from shot_plan import PLAN, LOCATIONS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDIO_DUR = 2624.86
TYPES = {"W": "wide", "M": "medium", "C": "close-up", "D": "detail", "O": "over-the-shoulder"}
CHARS = {"S": "Shafiqul", "J": "Jahangir", "Sj": "Sajjad", "N": "Nusrat", "Nb": "Nusrat (bride)",
         "H": "Habib", "Mo": "Nusrat's mother", "G": "groom", "Se": "mosque-committee secretary",
         "Cr": "crowd", "A": "audit team", "X": "creditors", "B": "Sajjad as a boy (2008)",
         "K": "Nusrat as a child", "P": "pharmacist"}
CAM_NAMES = {"push": "slow push-in", "pull": "slow pull-out", "pan_l": "slow pan left",
             "pan_r": "slow pan right", "static": "static"}

sent = {s["sentence_id"]: s for s in json.load(open(f"{ROOT}/transcript.json"))["sentences"]}
caps = json.load(open(f"{ROOT}/captions/captions.json"))["captions"]


def cut_between(prev_end, next_start):
    gap = next_start - prev_end
    if gap >= 0.25:
        return round(prev_end + gap / 2, 3)
    return round(max(prev_end, next_start - 0.15), 3)


def cut_at_sentence(sid):
    s = sent[sid]
    p = sent.get(sid - 1)
    return cut_between(p["end"], s["start"]) if p else 0.0


def cut_inside(sid, frac):
    """Caption boundary inside sentence `sid` nearest to `frac` of its length."""
    cs = [c for c in caps if c["sentence_id"] == sid]
    s = sent[sid]
    target = s["start"] + frac * (s["end"] - s["start"])
    best = None
    for a, b in zip(cs, cs[1:]):
        t = b["words"][0]["start"]
        if best is None or abs(t - target) < abs(best[0] - target):
            best = (t, a["words"][-1]["end"])
    if best is None:
        raise SystemExit(f"sentence {sid} has a single caption; cannot split")
    return cut_between(best[1], best[0])


def parse():
    rows, loc = [], None
    for line in PLAN.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("##"):
            loc = line[2:].strip()
            assert loc in LOCATIONS, loc
            continue
        f = [x.strip() for x in line.split("|")]
        assert len(f) == 8, line
        sid, typ, setup, chars, assets, desc, reason, opts = f
        o = dict(kv.split("=") for kv in opts.split(";") if kv)
        rows.append(dict(sid=sid, type=typ, setup=setup,
                         chars=[] if chars == "-" else chars.split(","),
                         assets=[] if assets == "-" else assets.split(","),
                         desc=desc, reason=reason, opts=o, loc=loc))
    return rows


def camera(o, mood):
    kind = o.get("cam", "static")
    if kind == "static":
        s0 = s1 = 100.0
    elif kind.startswith("pan"):
        s0 = s1 = float(o.get("s0", 104))
    else:
        s0, s1 = float(o.get("s0", 100)), float(o.get("s1", 104))
    cam = {"type": CAM_NAMES[kind], "scale_start": s0, "scale_end": s1, "ease": "smootherstep"}
    if kind.startswith("pan"):
        cam["pan_fraction_of_width"] = 0.03 * (1 if kind == "pan_r" else -1)
    return cam


def main():
    rows = parse()
    starts = []
    for r in rows:
        sid = r["sid"]
        if "." in sid:
            a, b = sid.split(".")
            starts.append((cut_inside(int(a), float("0." + b)), int(a)))
        else:
            starts.append((cut_at_sentence(int(sid)), int(sid)))
    shots, flags = [], []
    for i, r in enumerate(rows):
        t0, sid0 = starts[i]
        t1 = starts[i + 1][0] if i + 1 < len(rows) else AUDIO_DUR
        sid1 = (starts[i + 1][1] - (0 if "." in rows[i + 1]["sid"] else 1)) if i + 1 < len(rows) else max(sent)
        assert t1 > t0, (r["sid"], t0, t1)
        sids = list(range(sid0, sid1 + 1))
        text = " ".join(sent[k]["text"] for k in sids)
        # captions overlapping the shot, weighted by overlap
        w = collections.Counter(); ids = []
        for c in caps:
            ov = min(c["end"], t1) - max(c["start"], t0)
            if ov > 0.05:
                w[c["mood"]] += ov; ids.append(c["id"])
        mood = w.most_common(1)[0][0] if w else "calm"
        L = LOCATIONS[r["loc"]]
        vign = L[5]
        if mood == "tension": vign = max(vign, 0.30)
        if mood == "reveal": vign = max(vign, 0.26)
        o = r["opts"]
        shot = dict(
            id=f"S{i+1:03d}", start=round(t0, 3), end=round(t1, 3), duration=round(t1 - t0, 3),
            sentence_ids=sids, script_text=text, location=L[0], location_key=r["loc"],
            setup=r["setup"], shot_type=TYPES[r["type"]],
            characters_present=[CHARS[c] for c in r["chars"]], assets_used=r["assets"],
            light_source=L[1], light_mood=L[2], vignette=vign, fog=L[3], particles=L[4],
            camera_motion=camera(o, mood), transition_out=o.get("tr", "cut"),
            caption_mood=mood, caption_moods_present=sorted(w), caption_ids=ids,
            description=r["desc"], reason=r["reason"])
        shots.append(shot)
    # --- checks ---
    for i, s in enumerate(shots):
        if s["duration"] < 3.0: flags.append(f"{s['id']} short {s['duration']:.1f}s")
        if s["duration"] > 14.0: flags.append(f"{s['id']} long {s['duration']:.1f}s")
        if i >= 2 and shots[i-2]["shot_type"] == shots[i-1]["shot_type"] == s["shot_type"]:
            flags.append(f"{s['id']} third {s['shot_type']} in a row")
        if "reveal" in s["caption_moods_present"] and s["camera_motion"]["scale_end"] > 104:
            flags.append(f"{s['id']} reveal caption with a strong push")
    motifs = {"tick": [], "empty_chair": [], "red_ribbon_file": [], "clock": []}
    for x in shots:
        a, d = x["assets_used"], x["description"].lower()
        if "tick_mark" in a: motifs["tick"].append(x["id"])
        if "chair" in d and "empty" in d: motifs["empty_chair"].append(x["id"])
        if "khaki_file" in a or x["setup"] in ("voucher_handover", "empty_pocket"): motifs["red_ribbon_file"].append(x["id"])
        if "wall_clock" in a and ("clock" in x["setup"] or x["setup"].startswith("hook")): motifs["clock"].append(x["id"])
    out = dict(motifs=motifs, meta=dict(fps=30, frame=[1920, 1080], audio_duration=AUDIO_DUR, shots=len(shots),
                         cut_rule="mid-pause, or 150 ms before the next phrase when the pause < 0.25 s",
                         version="v1"),
               shots=shots)
    json.dump(out, open(f"{ROOT}/shot_list.json", "w"), ensure_ascii=False, indent=1)
    # markdown table
    md = ["# Shot list v1 — নিখুঁত পাপ", "",
          f"{len(shots)} shots, {AUDIO_DUR:.2f} s. Full data in `shot_list.json`.", "",
          "| id | time | len | type | caption mood | camera | out | description |",
          "|---|---|---|---|---|---|---|---|"]
    def mmss(t): return f"{int(t//60)}:{t%60:04.1f}"
    for s in shots:
        cm = s["camera_motion"]
        cam = cm["type"].replace("slow ", "")
        if cm["scale_start"] != cm["scale_end"]:
            cam += f" {cm['scale_start']:.0f}→{cm['scale_end']:.0f}%"
        md.append(f"| {s['id']} | {mmss(s['start'])} | {s['duration']:.1f} | {s['shot_type']} | "
                  f"{s['caption_mood']} | {cam} | {s['transition_out']} | {s['description']} |")
    md += ["", "## Motif tracking", ""]
    byid = {x["id"]: x for x in shots}
    for k, ids in motifs.items():
        md.append(f"**{k}** ({len(ids)} shots): " + "; ".join(f"{i} {byid[i]['setup']}" for i in ids))
        md.append("")
    open(f"{ROOT}/shot_list.md", "w").write("\n".join(md) + "\n")
    d = [s["duration"] for s in shots]
    print(f"{len(shots)} shots; mean {sum(d)/len(d):.2f}s; min {min(d):.2f}; max {max(d):.2f}")
    print(collections.Counter(s["shot_type"] for s in shots))
    print(collections.Counter(s["caption_mood"] for s in shots))
    for m in ("calm", "tension", "whisper", "reveal", "release"):
        x = [s["duration"] for s in shots if s["caption_mood"] == m]
        if x: print(f"  {m}: mean {sum(x)/len(x):.1f}s")
    print("FLAGS:", len(flags)); print("\n".join(flags))


if __name__ == "__main__":
    main()
