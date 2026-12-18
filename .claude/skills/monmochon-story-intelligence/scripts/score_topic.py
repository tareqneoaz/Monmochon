#!/usr/bin/env python3
"""Weighted topic scoring for Monmochon (rules: references/topic-scoring.md).

Usage:
    python score_topic.py candidates.json          # ranked markdown table
    python score_topic.py candidates.json --json   # machine-readable output
    python score_topic.py --demo                   # print a sample input file

Input JSON: a list, or {"candidates": [...]}. Each candidate:
    {
      "name": "short premise",
      "pillar": "moral_dilemma",
      "scores": {"demand": 7, "drama": 8, "emotion": 7, "curiosity": 8,
                 "retention": 7, "identity": 9, "originality": 6},
      "evidence": "supported" | "tentative" | "none",   # default "supported"
      "archive_checked": true | false,                   # default false
      "gate_failures": ["no credible dramatic conflict"]  # default []
    }

Evidence caps (topic-scoring.md section 4):
    demand capped at 6 when evidence is "tentative", at 4 when "none"
    originality capped at 6 when the archive comparison was not performed
"""
import argparse
import json
import sys

WEIGHTS = {
    "demand": 0.20,       # Audience demand
    "drama": 0.20,        # Dramatic story potential
    "emotion": 0.15,      # Emotional depth
    "curiosity": 0.15,    # Curiosity and hook potential
    "retention": 0.15,    # Retention potential
    "identity": 0.10,     # Monmochon identity fit
    "originality": 0.05,  # Originality
}
TIE_MARGIN = 0.3

DEMO = {
    "candidates": [
        {"name": "Candidate A (demo)", "pillar": "moral_dilemma",
         "scores": {"demand": 7, "drama": 8, "emotion": 7, "curiosity": 8,
                    "retention": 7, "identity": 9, "originality": 6},
         "evidence": "supported", "archive_checked": True},
        {"name": "Candidate B (demo)", "pillar": "relationships",
         "scores": {"demand": 9, "drama": 6, "emotion": 8, "curiosity": 7,
                    "retention": 6, "identity": 7, "originality": 5},
         "evidence": "tentative", "archive_checked": False},
    ]
}


def load(path):
    raw = sys.stdin.read() if path in (None, "-") else open(path, encoding="utf-8").read()
    data = json.loads(raw)
    return data["candidates"] if isinstance(data, dict) else data


def score(c):
    errs = []
    s = dict(c.get("scores", {}))
    for k in WEIGHTS:
        if k not in s:
            errs.append(f"missing score '{k}'")
        elif isinstance(s[k], bool) or not isinstance(s[k], (int, float)) or not 1 <= s[k] <= 10:
            errs.append(f"score '{k}' must be a number from 1-10, got {s[k]!r}")
    extra = set(s) - set(WEIGHTS)
    if extra:
        errs.append(f"unknown score keys: {sorted(extra)}")
    if errs:
        raise ValueError(f"{c.get('name', '?')}: " + "; ".join(errs))

    caps = []
    evidence = c.get("evidence", "supported")
    if evidence not in {"supported", "tentative", "none"}:
        raise ValueError(f"{c.get('name', '?')}: evidence must be supported, tentative, or none")
    if not isinstance(c.get("archive_checked", False), bool):
        raise ValueError(f"{c.get('name', '?')}: archive_checked must be true or false")
    if not isinstance(c.get("gate_failures", []), list) or not all(isinstance(x, str) for x in c.get("gate_failures", [])):
        raise ValueError(f"{c.get('name', '?')}: gate_failures must be a list of strings")
    if evidence == "tentative" and s["demand"] > 6:
        caps.append(f"demand {s['demand']} -> 6 (tentative evidence)")
        s["demand"] = 6
    elif evidence == "none" and s["demand"] > 4:
        caps.append(f"demand {s['demand']} -> 4 (no live evidence)")
        s["demand"] = 4
    if not c.get("archive_checked", False) and s["originality"] > 6:
        caps.append(f"originality {s['originality']} -> 6 (archive not compared)")
        s["originality"] = 6

    total = round(sum(s[k] * w for k, w in WEIGHTS.items()), 1)
    gates = list(c.get("gate_failures", []))
    return {
        "name": c.get("name", "?"), "pillar": c.get("pillar", ""),
        "total": total, "adjusted_scores": s, "caps_applied": caps,
        "gate_failures": gates, "rejected": bool(gates),
        "drama": s["drama"],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", help="candidates JSON ('-' or omitted = stdin)")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument("--demo", action="store_true", help="print a sample input and exit")
    a = ap.parse_args()
    if a.demo:
        print(json.dumps(DEMO, indent=2, ensure_ascii=False))
        return 0

    try:
        results = [score(c) for c in load(a.file)]
    except (ValueError, KeyError, json.JSONDecodeError) as e:
        print(f"Input error: {e}", file=sys.stderr)
        return 2

    ranked = sorted(results, key=lambda r: (r["rejected"], -r["total"], -r["drama"]))
    eligible = [r for r in ranked if not r["rejected"]]
    winner = eligible[0] if eligible else None
    notes = []
    if not eligible:
        notes.append("No candidate passes every gate: generate new candidates.")
    elif len(eligible) > 1 and eligible[0]["total"] - eligible[1]["total"] <= TIE_MARGIN:
        notes.append(f"Scores are within {TIE_MARGIN}: break the tie by dramatic potential, "
                     "then pillar balance and archive variety, then lower creative risk.")

    if a.json:
        print(json.dumps({"winner": winner and winner["name"], "ranked": ranked, "notes": notes},
                         indent=2, ensure_ascii=False))
        return 0

    print("| Rank | Candidate | Pillar | Weighted /10 | Status | Caps / gate failures |")
    print("|---|---|---|---:|---|---|")
    for i, r in enumerate(ranked, 1):
        status = "REJECTED (gate)" if r["rejected"] else ("WINNER" if r is winner else "eligible")
        detail = "; ".join(r["caps_applied"] + [f"gate: {g}" for g in r["gate_failures"]]) or "-"
        print(f"| {i} | {r['name']} | {r['pillar']} | {r['total']:.1f} | {status} | {detail} |")
    for n in notes:
        print(f"\nNote: {n}")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    sys.exit(main())
