"""Render the Step 3 approval-checkpoint review (Markdown) from cue_sheet_vN.json + transcript.json.

Usage: python make_review.py <cue_sheet.json> <transcript.json> <verify.json> <out.md>
"""
import json
import sys
from collections import Counter

cs, tr, vf = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:4])
out = sys.argv[4]
cues = cs["cues"]
LAYER = {"ambience": "Ambience", "foley": "Foley", "sfx": "SFX", "music": "Music",
         "psychological_texture": "Psych texture", "silence": "Silence"}


def t(x):
    return f"{int(x // 60):02d}:{x % 60:04.1f}"


def level(c):
    if c["layer"] == "silence":
        return "other layers ducked" if "Near-silence" in c["source_description"] else "music & psych out"
    return f"{c['gain_db']:+d} dB re voice"


s = tr["summary"]
v = vf["summary"]
L = [f"# নিখুঁত পাপ — cue sheet v1 (Step 3 approval checkpoint)", "",
     f"Timeline: s1–s5 joined back-to-back, {tr['timeline']['total_duration']:.2f} s ({t(tr['timeline']['total_duration'])}).",
     f"Alignment: {s['aligned']} aligned, {s['partial']} partial, {s['estimated']} estimated of "
     f"{sum(s[k] for k in ('aligned', 'partial', 'estimated', 'suspect_order'))} sentences; "
     f"{s['start_on_pause']} sentence starts sit on a measured pause.",
     f"Independent spot-check (each window re-transcribed on its own): {v['score_ge_0.5']}/{v['n']} confirmed, "
     f"median score {v['median']:.2f}.",
     "Levels are relative to the narration's loudness during speech; all are starting points for the test mix.",
     "Foley/SFX end times are 2.5 s placeholders; each sound's real length is set when it is made.",
     "**E** = cue anchored to a sentence that ASR recognised weakly (time approximate).", "",
     "| ID | Time | Layer | Sound description | Purpose | Initial level |",
     "|---|---|---|---|---|---|"]
for c in cues:
    e = " **E**" if "estimated" in c["status"] else ""
    L.append(f"| {c['id']} | {t(c['start'])}–{t(c['end'])}{e} | {LAYER[c['layer']]} | "
             f"{c['source_description'].replace('|', '/')} | {c['reason'].replace('|', '/')} | {level(c)} |")
cnt = Counter(LAYER[c["layer"]] for c in cues)
L += ["", f"**Total cues: {len(cues)}** — " + ", ".join(f"{k} {n}" for k, n in cnt.most_common()), ""]
open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
print(out, len(cues), dict(cnt))
