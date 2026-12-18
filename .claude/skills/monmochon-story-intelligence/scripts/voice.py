"""script.txt -> voice.wav, timings.json, captions.srt with ElevenLabs.

  python voice.py --voices <workspace>                 list your voices (free)
  python voice.py <video folder>                       dry run: cost only
  python voice.py <video folder> --yes                 generate
  python voice.py <video folder> --audition ID1,ID2 --yes   first lines in each voice
  python voice.py <video folder> --list                numbered sentences (free)
  python voice.py <video folder> --retake 14 --yes     redo only the part holding sentence 14
Optional files in the video folder: tags.json {"12": "[whispers]"} (sentence number -> delivery tag).
Workspace pronunciation.json {"written": "spoken"} changes only what is sent to the voice.
"""
import argparse, base64, difflib, json, shutil, sys
from pathlib import Path
import api
from common import (config, die, duration, need, read_json, run, sha, split_script, srt_time,
                    workspace, write_json)


def respell(text, table):
    for old, new in sorted(table.items(), key=lambda kv: -len(kv[0])):
        text = text.replace(old, new)
    return text


def units_of(paras, limit):
    """Paragraphs, with any very long one cut at sentence ends. Each unit is a list of (number, sentence)."""
    units, n = [], 0
    for para in paras:
        cur, size = [], 0
        for s in para:
            n += 1
            if cur and size + len(s) > limit:
                units.append(cur)
                cur, size = [], 0
            cur.append((n, s))
            size += len(s) + 1
        units.append(cur)
    return units


def group(units, limit, previous):
    """Group units into requests. Groups from the last run are kept when their text is unchanged,
    so an edit or a pronunciation fix only costs the part it is in."""
    texts = [" ".join(s for _, s in u) for u in units]
    fixed, at = {}, 0
    for old in previous:
        for i in range(at, len(texts) - len(old) + 1):
            if texts[i:i + len(old)] == old:
                fixed[i] = len(old)
                at = i + len(old)
                break
    groups, i, cur, size = [], 0, [], 0
    while i < len(units):
        if i in fixed:
            if cur:
                groups.append(cur)
                cur, size = [], 0
            groups.append(units[i:i + fixed[i]])
            i += fixed[i]
            continue
        if cur and size + len(texts[i]) > limit:
            groups.append(cur)
            cur, size = [], 0
        cur.append(units[i])
        size += len(texts[i]) + 2
        i += 1
    if cur:
        groups.append(cur)
    return groups


def render_chunk(units, table, tags):
    """The text actually sent, with the character span of every sentence."""
    chunk = {"text": "", "spans": [], "plan": [" ".join(s for _, s in u) for u in units]}
    for u in units:
        if chunk["text"]:
            chunk["text"] += "\n\n"
        for k, (n, original) in enumerate(u):
            if k:
                chunk["text"] += " "
            tag = tags.get(str(n), "")
            a = len(chunk["text"])
            chunk["text"] += (tag + " " if tag else "") + respell(original, table)
            chunk["spans"].append({"i": n, "text": original, "a": a, "b": len(chunk["text"])})
    return chunk


def speak(ws, cfg, voice_id, text, prev_text="", next_text=""):
    query = {"output_format": cfg["output_format"]}
    if cfg.get("tts_endpoint", "dialogue") == "dialogue":       # Eleven v3 and v4
        body = {"inputs": [{"text": text, "voice_id": voice_id}], "model_id": cfg["tts_model"]}
        path, settings_key, after = "/v1/text-to-dialogue/with-timestamps", "settings", "future_text"
        context = (prev_text[-100:], next_text[:100])
    else:
        body = {"text": text, "model_id": cfg["tts_model"]}
        path, settings_key, after = f"/v1/text-to-speech/{voice_id}/with-timestamps", "voice_settings", "next_text"
        context = (prev_text, next_text)
    if cfg.get("language_code"):
        body["language_code"] = cfg["language_code"]
    if cfg.get("voice_settings"):
        body[settings_key] = cfg["voice_settings"]
    if cfg.get("send_context"):
        body.update({k: v for k, v in (("previous_text", context[0]), (after, context[1])) if v})
    d = json.loads(api.request(ws, "POST", path, body, query))
    return base64.b64decode(d["audio_base64"]), d.get("alignment") or {}


def char_map(text, characters):
    """For each position in the sent text, the matching position in the returned timing list."""
    returned = "".join(characters)
    if returned == text:
        return list(range(len(text))), 1.0
    where, matched = [None] * len(text), 0
    for i, j, n in difflib.SequenceMatcher(None, text, returned, autojunk=False).get_matching_blocks():
        for k in range(n):
            where[i + k] = j + k
        matched += n
    return where, matched / max(1, len(text))


def times_for(span, mapping, align, text_len, audio_len):
    starts = align.get("character_start_times_seconds") or []
    ends = align.get("character_end_times_seconds") or []
    where, ratio = mapping
    found = [w for w in where[span["a"]:span["b"]] if w is not None and w < min(len(starts), len(ends))]
    if found:
        return starts[found[0]], ends[found[-1]], ratio > 0.85
    return audio_len * span["a"] / text_len, audio_len * span["b"] / text_len, False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--voices", action="store_true")
    ap.add_argument("--audition")
    ap.add_argument("--list", action="store_true", help="numbered sentences (free)")
    ap.add_argument("--retake", type=int, metavar="SENTENCE", help="make the part with this sentence again")
    args = ap.parse_args()
    folder = Path(args.folder).resolve()
    ws = workspace(folder)
    cfg = config(ws)

    if args.voices:
        data = api.get(ws, "/v2/voices", {"page_size": 100})
        for v in data.get("voices", []):
            labels = ", ".join(f"{k}={x}" for k, x in (v.get("labels") or {}).items())
            print(f"{v['voice_id']}  {v['name']}  [{labels}]")
        return

    script = folder / "script.txt"
    if not script.exists():
        die(f"missing {script}")
    paras = split_script(script.read_text(encoding="utf-8-sig"))
    if args.list:
        known = {s["i"]: s["start"] for s in read_json(folder / "timings.json", {}).get("sentences", [])}
        lines, n = [], 0
        for para in paras:
            for s in para:
                n += 1
                at = f"{int(known[n]//60)}:{known[n]%60:04.1f} ({known[n]:.0f}s)" if n in known else "-"
                lines.append(f"{n:4} | {at:>16} | {s}")
        (folder / "sentences.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print("\n".join(lines))
        return
    need("ffmpeg")
    table = read_json(ws / "pronunciation.json", {})
    tags = read_json(folder / "tags.json", {})
    out = folder / "voice"
    previous = read_json(out / "plan.json", [])
    units = units_of(paras, cfg["chunk_chars"])
    chunks = [render_chunk(g, table, tags) for g in group(units, cfg["chunk_chars"], previous)]
    too_long = [c for c in chunks if len(c["text"]) > 2000]
    if cfg.get("tts_endpoint", "dialogue") == "dialogue" and too_long:
        die("a part is over 2,000 characters after tags and respellings. Lower chunk_chars in config.json.")
    if not args.audition and (folder / "voice.wav").exists() and not (out / "parts.txt").exists():
        die("voice.wav here was not made by this script, so it will not be overwritten. Move it first.")
    out.mkdir(exist_ok=True)

    if args.audition:
        sample = chunks[0]["text"][:350]
        ids = [v.strip() for v in args.audition.split(",") if v.strip()]
        est = len(sample) * len(ids)
        before = api.guard(ws, cfg, folder.name, est, f"audition {len(ids)} voices", args.yes)
        for vid in ids:
            audio, _ = speak(ws, cfg, vid, sample)
            (out / f"audition_{vid}.mp3").write_bytes(audio)
            print("wrote", out / f"audition_{vid}.mp3")
        api.log(ws, folder.name, "audition", before, est)
        return

    voice_id = read_json(folder / "video.json", {}).get("voice_id") or cfg.get("voice_id")
    if not voice_id:
        die("no voice_id. Choose one with --voices / --audition and set it in config.json.")
    key = lambda c: sha(cfg["tts_model"], cfg.get("tts_endpoint"), cfg.get("language_code"), voice_id,
                        json.dumps(cfg.get("voice_settings"), sort_keys=True), cfg["output_format"], c["text"])
    todo = [c for c in chunks if not (out / f"{key(c)}.mp3").exists()]
    if args.retake:
        again = [c for c in chunks if any(sp["i"] == args.retake for sp in c["spans"])]
        if not again:
            die(f"there is no sentence {args.retake}")
        todo += [c for c in again if c not in todo]
    est = sum(len(c["text"]) for c in todo)
    words = sum(len(s.split()) for p in paras for s in p)
    print(f"Script: {words} words, {len(chunks)} parts; {len(todo)} parts need generating.")
    if todo:
        before = api.guard(ws, cfg, folder.name, est, f"voice, {len(todo)} part(s)", args.yes)
        write_json(out / "plan.json", [c["plan"] for c in chunks])
        done = 0
        try:
            for c in todo:
                i = chunks.index(c)
                audio, align = speak(ws, cfg, voice_id, c["text"],
                                     chunks[i - 1]["text"] if i else "",
                                     chunks[i + 1]["text"] if i + 1 < len(chunks) else "")
                take = out / f"{key(c)}.mp3"
                if take.exists():
                    shutil.copy(take, out / f"{key(c)}.previous.mp3")
                    shutil.copy(out / f"{key(c)}.json", out / f"{key(c)}.previous.json")
                take.write_bytes(audio)
                write_json(out / f"{key(c)}.json", align)
                done += len(c["text"])
                print(f"  part {i+1}/{len(chunks)} done", flush=True)
        finally:
            if done:
                api.log(ws, folder.name, "voice", before, done)
    write_json(out / "plan.json", [c["plan"] for c in chunks])

    # Join the parts and turn character times into sentence times.
    gap = float(cfg["paragraph_gap"])
    wavs, sentences, offset, rough = [], [], 0.0, 0
    for i, c in enumerate(chunks):
        wav = out / f"part_{i:02}.wav"
        run(["ffmpeg", "-y", "-i", out / f"{key(c)}.mp3", "-ar", "48000", "-ac", "1",
             "-af", f"apad=pad_dur={gap if i + 1 < len(chunks) else 0.8}", wav])
        length = duration(wav)
        align = read_json(out / f"{key(c)}.json", {})
        mapping = char_map(c["text"], align.get("characters") or [])
        for sp in c["spans"]:
            a, b, exact = times_for(sp, mapping, align, len(c["text"]), length)
            rough += not exact
            sentences.append({"i": sp["i"], "text": sp["text"],
                              "start": round(offset + a, 3), "end": round(offset + b, 3)})
        offset += length
        wavs.append(wav)
    listing = out / "parts.txt"
    listing.write_text("".join(f"file '{w.name}'\n" for w in wavs), encoding="utf-8")
    final = folder / "voice.wav"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", "parts.txt", "-c", "copy", final], cwd=out)
    total = duration(final)
    write_json(folder / "timings.json", {"duration": round(total, 3), "script_sha": sha(paras),
                                         "sentences": sentences})
    (folder / "captions.srt").write_text(
        "".join(f"{n}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['text']}\n\n"
                for n, s in enumerate(sentences, 1)), encoding="utf-8")
    print(f"\nvoice.wav {total/60:.1f} min | pace {words/(total/60):.0f} words/min | "
          f"{len(sentences)} sentences -> timings.json, captions.srt")
    if rough:
        print(f"NOTE: {rough} sentence times are estimates (alignment length did not match).")
    lo, hi = cfg.get("target_minutes", [25, 35])
    if not lo * 60 <= total <= hi * 60:
        print(f"NOTE: outside the {lo}-{hi} minute target in config. Adjust the script, never the audio speed.")
    print("Not checked: pronunciation and acting. The user has to listen.")


if __name__ == "__main__":
    main()
