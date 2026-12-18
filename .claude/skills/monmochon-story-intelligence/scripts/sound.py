"""Make this episode's own sounds and score from sound_plan.json.

  python sound.py <video folder> --history    what earlier episodes used (free, read before planning)
  python sound.py <video folder>              check the plan, list and cost (dry run)
  python sound.py <video folder> --yes        generate
  python sound.py <video folder> --redo NAME  remake one sound, or "score" (dry run until --yes)

Every episode gets its own sounds (<video>/sounds/) and one score composed in sections, so the music
is new each time but holds together. Only a cue with "reuse": true uses or adds to the shared library/.
"""
import argparse, datetime, json
from pathlib import Path
import api
from common import check_current, config, die, read_json, sha, workspace, write_json

KINDS = ("ambience", "effects", "music")
EXT = (".wav", ".mp3", ".flac", ".m4a", ".ogg")
VAGUE = ("suspense", "suspenseful", "horror", "scary", "dramatic", "cinematic", "emotional", "sad music", "epic")
NEVER_IN_SCORE = ["vocals", "lyrics", "singing", "drums", "epic trailer", "stock background music"]


def find(folder, ws, kind, cue):
    """The file for a cue: this episode's own, or the shared library only if the cue says reuse."""
    roots = [Path(folder) / "sounds" / kind]
    if cue.get("reuse"):
        roots.append(Path(ws) / "library" / kind)
    for root in roots:
        for e in EXT:
            p = root / (cue["name"] + e)
            if p.exists():
                return p
    return None


def cue_times(kind, cue, sent, total):
    def s(n):
        if n not in sent:
            die(f"sound plan refers to sentence {n}, which does not exist")
        return sent[n]
    if kind == "effects":
        t = s(cue["at"])
        where = cue.get("where", "start")
        base = {"start": t["start"], "end": t["end"], "before": t["start"] - cue.get("seconds", 2)}[where]
        start = max(0.0, base + cue.get("offset", 0.0))
        return start, min(total, start + cue.get("seconds", 3))
    return max(0.0, s(cue["from"])["start"] + cue.get("offset", 0.0)), min(total, s(cue["to"])["end"])


def score_cues(plan):
    return [c for c in plan.get("music", []) if not c.get("reuse")]


def score_styles(plan):
    ident = plan.get("identity", {})
    base = ["instrumental underscore for a spoken story", *ident.get("palette", [])]
    base += [x for x in (ident.get("tempo"), ident.get("key")) if x]
    return base + ["sparse", "intimate", "leaves room for a speaking voice"], \
        NEVER_IN_SCORE + ident.get("avoid", [])


def signature(plan):
    base, avoid = score_styles(plan)
    return sha(json.dumps([base, avoid, [(c["name"], c.get("style", "")) for c in score_cues(plan)]],
                          ensure_ascii=False))


def score_info(folder):
    return read_json(Path(folder) / "sounds" / "music" / "score.json", {})


def composition(plan, sent, total):
    """One chunk per music cue, each as long as the moment it plays under."""
    base, avoid = score_styles(plan)
    chunks, layout, at = [], {}, 0.0
    for c in score_cues(plan):
        a, b = cue_times("music", c, sent, total)
        seconds = round(max(3.0, min(120.0, b - a + 1.5)), 1)
        chunks.append({"text": "[" + c["name"].replace("_", " ") + "]", "duration_ms": int(seconds * 1000),
                       "positive_styles": base + [c["style"]], "negative_styles": avoid,
                       "context_adherence": "high"})
        layout[c["name"]] = {"start": round(at, 3), "seconds": seconds}
        at += seconds
    return chunks, layout, at


def earlier(ws, folder):
    """Sound plans of the other episodes, oldest first."""
    out = []
    for p in sorted((Path(ws) / "videos").glob("*/sound_plan.json")):
        if p.parent.resolve() != Path(folder).resolve() and p.parent.name < Path(folder).name:
            out.append((p.parent.name, read_json(p, {})))
    return out


def history(ws, folder):
    past = earlier(ws, folder)
    if not past:
        print("No earlier episodes. Free choice.")
    for name, p in past[-6:]:
        ident = p.get("identity", {})
        print(f"{name}: {ident.get('idea', '?')} | music: {', '.join(ident.get('palette', []))} | "
              f"signature sound: {p.get('motif', '?')}")


def check(ws, folder, plan, sent, total):
    """(problems that stop the run, notes to think about)."""
    stop, notes = [], []
    ident = plan.get("identity", {})
    palette = [x.strip().lower() for x in ident.get("palette", [])]
    if not ident.get("idea") or not palette:
        stop.append("identity needs an 'idea' and a 'palette' (1-3 instruments, the lead one first)")
    cues = [(k, c) for k in KINDS for c in plan.get(k, [])]
    for kind, c in cues:
        name = c.get("name", "")
        if not name or not all(ch.isalnum() or ch in "_-" for ch in name):
            die(f"sound name '{name}': use letters, digits, _ and - only")
        if name == "score":
            stop.append("'score' is reserved: give that cue another name")
        if not c.get("why"):
            stop.append(f"{kind} '{name}' has no 'why' (what in the story it comes from)")
        words = (c.get("prompt", "") + " " + c.get("style", "")).lower()
        hit = [v for v in VAGUE if v in words]
        if hit:
            notes.append(f"{name}: '{hit[0]}' gives stock results. Describe the material, place and distance.")
    for c in score_cues(plan):
        if not c.get("style"):
            stop.append(f"music '{c['name']}' needs a 'style' (how the theme behaves at this moment)")
    if len({c["name"] for c in score_cues(plan)}) != len(score_cues(plan)):
        stop.append("each music cue needs its own name")
    if len(score_cues(plan)) > 30:
        stop.append("at most 30 music cues")

    past = earlier(ws, folder)
    for name, p in past[-2:]:
        old = [x.strip().lower() for x in p.get("identity", {}).get("palette", [])]
        if palette and old and palette[0] == old[0]:
            stop.append(f"lead instrument '{palette[0]}' was just used in {name}. Choose another for this story.")
    used = {c["prompt"].strip().lower(): name for name, p in past for k in KINDS for c in p.get(k, [])
            if c.get("prompt")}
    for kind, c in cues:
        key = c.get("prompt", "").strip().lower()
        if key and key in used and not c.get("reuse"):
            stop.append(f"{kind} '{c['name']}' copies the wording from {used[key]}. Write it for this story.")
    shared = sum(1 for k, c in cues if k != "music" and c.get("reuse"))
    local = sum(1 for k, c in cues if k != "music")
    if local and shared > local / 3:
        notes.append(f"{shared} of {local} ambience/effect cues are reused. Keep reuse for plain actions.")

    timed = [(k, c, *cue_times(k, c, sent, total)) for k, c in cues]
    motif = plan.get("motif")
    hits = sorted(a for k, c, a, b in timed if c["name"] == motif and k == "effects")
    if not motif or len(hits) < 3:
        stop.append("'motif' must name one effect from the story that returns at least 3 times")
    elif hits[0] > 30:
        notes.append(f"the signature sound first plays at {hits[0]:.0f}s. Plant it within the first 30s.")
    for k, c, a, b in timed:
        if k == "music" and b - a > 120:
            stop.append(f"music '{c['name']}' is {b - a:.0f}s. Keep each entry under 120s.")
    music = sum(b - a for k, c, a, b in timed if k == "music")
    if music > total * 0.5:
        notes.append(f"music plays {music / total:.0%} of the episode. Under half keeps it meaningful.")
    edges = sorted({0.0, total, *[x for k, c, a, b in timed for x in (a, b)]})
    for a, b in zip(edges, edges[1:]):
        if b - a > 75:
            notes.append(f"nothing changes in the sound from {a:.0f}s to {b:.0f}s. Add a turn or a silence.")
    reveal = plan.get("reveal")
    if reveal not in sent:
        stop.append("'reveal' must be the sentence number where the truth comes out")
    else:
        t = sent[reveal]["start"]
        for k, c, a, b in timed:
            if k != "ambience" and a - 0.2 <= t < b:
                notes.append(f"{k} '{c['name']}' is playing as the reveal starts. Let it drop out just before.")
    points = sorted([(a, 1) for k, c, a, b in timed if k == "effects"] +
                    [(b, -1) for k, c, a, b in timed if k == "effects"])
    live = 0
    for t, d in points:
        live += d
        if live > 2:
            notes.append(f"more than two effects at once near {t:.0f}s")
            break
    return stop, list(dict.fromkeys(notes))


def estimate_one(cue):
    return 200  # upper figure: one generation


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--redo", metavar="NAME")
    args = ap.parse_args()
    folder = Path(args.folder).resolve()
    ws = workspace(folder)
    cfg = config(ws)
    if args.history:
        history(ws, folder)
        return
    plan = read_json(folder / "sound_plan.json")
    if not (folder / "timings.json").exists():
        die("no timings.json. Make the voice first: the score is timed to it.")
    tm = read_json(folder / "timings.json")
    check_current(folder, tm)
    sent = {x["i"]: x for x in tm["sentences"]}
    total = tm["sentences"][-1]["end"]

    stop, notes = check(ws, folder, plan, sent, total)
    for n in notes:
        print("  note:", n)
    if stop:
        die("fix the sound plan first:\n  " + "\n  ".join(stop))

    todo, seen, redo_found = [], set(), False
    for kind in KINDS:
        for cue in plan.get(kind, []):
            name = cue["name"]
            if kind == "music" and not cue.get("reuse"):
                continue
            if (kind, name) in seen:
                continue
            again = args.redo == name
            redo_found |= again
            if find(folder, ws, kind, cue) and not again:
                seen.add((kind, name))
                continue
            full = next((c for c in plan[kind] if c["name"] == name and c.get("prompt")), None)
            if not full:
                if kind == "music":
                    die(f"music/{name} says reuse but is not in library/music")
                die(f"{kind} '{name}' does not exist yet and has no prompt")
            seen.add((kind, name))
            todo.append((kind, full))

    chunks, layout, length = composition(plan, sent, total)
    info = score_info(folder)
    track = folder / "sounds" / "music" / "score.mp3"
    redo_found |= args.redo == "score"
    new_score = bool(chunks) and (args.redo == "score" or not track.exists()
                                  or info.get("signature") != signature(plan))
    if args.redo and not redo_found:
        die(f"nothing called '{args.redo}' can be remade (music is remade together, as 'score')")
    if length > 600:
        die(f"the score would be {length:.0f}s; the limit is 600s")
    if not todo and not new_score:
        print("Everything for this episode is already made. Nothing to spend.")
        return

    est = sum(estimate_one(c) for _, c in todo) + (int(900 * length / 60) if new_score else 0)
    for kind, cue in todo:
        print(f"  {kind:9} {cue['name']:24} {cue.get('seconds', '?')}s  {cue['prompt']}")
    if new_score:
        print(f"  score     {len(chunks)} sections, {length:.0f}s: {', '.join(plan['identity']['palette'])}")
        for c in score_cues(plan):
            print(f"              {c['name']:22} {layout[c['name']]['seconds']:>5}s  {c['style']}")
    before = api.guard(ws, cfg, folder.name, est,
                       f"{len(todo)} sound(s)" + (" and this episode's score" if new_score else ""), args.yes)
    done = 0
    try:
        for kind, cue in todo:
            make(folder, ws, cfg, kind, cue)
            done += estimate_one(cue)
        if new_score:
            compose(folder, ws, cfg, plan, chunks, layout)
            done += int(900 * length / 60)
    finally:
        if done:
            api.log(ws, folder.name, "sounds", before, done)


def keep_previous(path):
    if path.exists():
        path.replace(path.with_name(path.stem + ".previous" + path.suffix))


def licence(ws, entry, prompt):
    (Path(ws) / "library").mkdir(exist_ok=True)
    with (Path(ws) / "library" / "licenses.txt").open("a", encoding="utf-8") as f:
        f.write(f"{entry} | ElevenLabs, generated on a paid plan | {datetime.date.today()} | {prompt}\n")


def make(folder, ws, cfg, kind, cue):
    root = (ws / "library") if cue.get("reuse") else (folder / "sounds")
    out = root / kind / (cue["name"] + ".mp3")
    out.parent.mkdir(parents=True, exist_ok=True)
    query = {"output_format": cfg["output_format"]}
    body = {"text": cue["prompt"], "duration_seconds": max(0.5, min(30, cue.get("seconds", 5))),
            "model_id": cfg["sfx_model"]}
    audio = None
    if kind == "ambience":       # ask for a seamless loop; fall back if the model does not offer it
        audio = api.request(ws, "POST", "/v1/sound-generation", {**body, "loop": True}, query,
                            soft=(400, 422))
    if audio is None:
        audio = api.request(ws, "POST", "/v1/sound-generation", body, query)
    keep_previous(out)
    out.write_bytes(audio)
    licence(ws, f"{folder.name}/{kind}/{out.name}", cue["prompt"])
    print("wrote", out, flush=True)


def compose(folder, ws, cfg, plan, chunks, layout):
    out = folder / "sounds" / "music" / "score.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    audio = api.request(ws, "POST", "/v1/music",
                        {"composition_plan": {"chunks": chunks}, "model_id": cfg["music_model"]},
                        {"output_format": cfg["output_format"]})
    keep_previous(out)
    out.write_bytes(audio)
    write_json(out.with_name("score.json"), {"signature": signature(plan), "sections": layout})
    licence(ws, f"{folder.name}/music/score.mp3", plan["identity"]["idea"])
    print("wrote", out, flush=True)


if __name__ == "__main__":
    main()
