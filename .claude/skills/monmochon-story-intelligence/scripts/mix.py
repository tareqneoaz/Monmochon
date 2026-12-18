"""voice.wav + sound_plan.json -> final_audio.wav (about -14 LUFS, peak at or below -1 dB).

  python mix.py <video folder> [--from SECONDS --to SECONDS]   (a range makes test_mix.mp3)
Levels are set as "how many dB under the voice", measured from the files.
The voice is never cut, stretched or processed: only the whole mix gets gain and a peak limiter.
"""
import argparse, re, subprocess
from pathlib import Path
from common import check_current, die, duration, need, read_json, run, workspace, write_json
from sound import cue_times, find, score_info

UNDER = {"ambience": 24, "effects": 10, "music": 18}
# The same sound can come back changed, which ties the episode together.
TREATMENT = {"distant": "lowpass=f=2600,aecho=0.8:0.7:70|140:0.3|0.18,",
             "muffled": "lowpass=f=900,",
             "memory": "highpass=f=300,lowpass=f=3200,aecho=0.8:0.75:180|360:0.35|0.2,"}


def levels(path):
    """(average level, highest peak) in dB."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True, errors="replace")
    m = re.search(r"mean_volume:\s*(-?[\d.]+) dB", r.stderr)
    p = re.search(r"max_volume:\s*(-?[\d.]+) dB", r.stderr)
    return (float(m.group(1)) if m else -30.0), (float(p.group(1)) if p else -6.0)


def loudness(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True, errors="replace")
    tail = r.stderr[r.stderr.rfind("Summary:"):]
    i = re.search(r"I:\s*(-?[\d.]+) LUFS", tail)
    p = re.search(r"Peak:\s*(-?[\d.]+|-inf) dBFS", tail)
    if not i or not p:
        die("could not measure loudness")
    return float(i.group(1)), float(p.group(1).replace("-inf", "-99"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--from", dest="a", type=float)
    ap.add_argument("--to", dest="b", type=float)
    args = ap.parse_args()
    need("ffmpeg")
    folder = Path(args.folder).resolve()
    ws = workspace(folder)
    voice = folder / "voice.wav"
    if not voice.exists():
        die("no voice.wav. Run voice.py first.")
    tm = read_json(folder / "timings.json")
    check_current(folder, tm)
    plan = read_json(folder / "sound_plan.json", {})
    sent = {x["i"]: x for x in tm["sentences"]}
    total = duration(voice)
    voice_mean, voice_peak = levels(voice)

    inputs, chains, beds, music, cues, missing = ["-i", str(voice)], [], [], [], [], []
    score, sections = folder / "sounds" / "music" / "score.mp3", score_info(folder).get("sections", {})
    for kind in ("ambience", "effects", "music"):
        for n, cue in enumerate(plan.get(kind, [])):
            section = None
            if kind == "music" and not cue.get("reuse"):
                section = sections.get(cue["name"])
                f = score if section and score.exists() else None
            else:
                f = find(folder, ws, kind, cue)
            if not f:
                missing.append(f"{kind}/{cue['name']}")
                continue
            start, end = cue_times(kind, cue, sent, total)
            length = end - start
            if length <= 0.1:
                print(f"NOTE: {kind}/{cue['name']} has no room to play (check its sentence numbers).")
                continue
            if section and length > section["seconds"]:
                if length - section["seconds"] > 2:
                    print(f"NOTE: music '{cue['name']}' now stops {length - section['seconds']:.0f}s early. "
                          "Run sound.py --redo score to refit it.")
                length = section["seconds"]
            under = cue.get("under_voice_db", UNDER[kind])
            floor = {"ambience": 20, "effects": 4, "music": 15}[kind]
            under = max(under, floor)               # narration always stays clearly on top
            cue_mean, cue_peak = levels(f)
            gain = voice_mean - under - cue_mean
            # short spiky sounds: keep their peak under the voice's peak, whatever the average says
            gain = min(gain, voice_peak - {"ambience": 12, "effects": 6, "music": 9}[kind] - cue_peak)
            gain = max(-40.0, min(20.0, gain))
            if section:
                inputs += ["-ss", f"{section['start']:.3f}", "-t", f"{section['seconds']:.3f}"]
            elif kind != "effects":
                inputs += ["-stream_loop", "-1"]
            inputs += ["-i", str(f)]
            idx = sum(x == "-i" for x in inputs) - 1
            fade = min(cue.get("fade", {"ambience": 2.0, "effects": 0.08, "music": 3.0}[kind]), length / 2)
            fade_out = min(cue.get("fade_out", fade), length / 2)   # 0.05 = the sound stops dead
            treat = cue.get("treatment")
            if treat and treat not in TREATMENT:
                die(f"{kind} '{cue['name']}': treatment must be one of {', '.join(TREATMENT)}")
            label = f"c{idx}"
            chains.append(
                f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{length:.3f},"
                f"asetpts=PTS-STARTPTS,{TREATMENT.get(treat, '')}volume={gain:.2f}dB,afade=t=in:d={fade:.3f},"
                f"afade=t=out:st={max(0, length - fade_out):.3f}:d={fade_out:.3f},"
                f"adelay={int(start*1000)}:all=1[{label}]")
            (music if kind == "music" else beds).append(f"[{label}]")
            cues.append({"kind": kind, "name": cue["name"], "start": round(start, 2),
                         "end": round(end, 2), "under_voice_db": under})

    chains.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voice][key]")
    stems = ["[voice]"]
    if music:
        chains.append(f"{''.join(music)}amix=inputs={len(music)}:normalize=0:duration=longest[mus]")
        chains.append("[mus][key]sidechaincompress=threshold=0.03:ratio=2.5:attack=80:release=600[ducked]")
        stems.append("[ducked]")
    else:
        chains.append("[key]anullsink")
    stems += beds
    chains.append(f"{''.join(stems)}amix=inputs={len(stems)}:normalize=0:duration=first,"
                  f"atrim=0:{total:.3f}[out]")
    graph = folder / "mix_graph.txt"
    graph.write_text(";\n".join(chains), encoding="utf-8")
    premix = folder / "premix.wav"
    run(["ffmpeg", "-y", *inputs, "-filter_complex", graph.read_text(encoding="utf-8"),
         "-map", "[out]", "-c:a", "pcm_f32le", "-t", f"{total:.3f}", premix])

    lufs, peak = loudness(premix)
    gain = -14.0 - lufs
    gain = min(gain, 2.0 - peak)             # limiter never has to remove more than about 3 dB
    final = folder / "final_audio.wav"
    run(["ffmpeg", "-y", "-i", premix, "-af",
         f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.84:level=false:attack=3:release=80,"
         f"aresample=48000", "-c:a", "pcm_s16le", "-t", f"{total:.3f}", final])
    premix.unlink()
    out_lufs, out_peak = loudness(final)
    report = {"duration": round(duration(final), 3), "voice_duration": round(total, 3),
              "lufs": out_lufs, "true_peak_db": out_peak, "cues": cues, "missing": missing}
    write_json(folder / "mix_report.json", report)
    print(f"final_audio.wav: {report['duration']}s (voice {total:.3f}s) | {out_lufs} LUFS | "
          f"peak {out_peak} dB | {len(cues)} cues")
    if out_lufs < -15:
        print("NOTE: kept quieter than -14 LUFS so the voice peaks are not squashed.")
    if missing:
        print("MISSING (left silent): " + ", ".join(missing))
    if args.a is not None:
        test = folder / "test_mix.mp3"
        run(["ffmpeg", "-y", "-ss", args.a, "-to", args.b or args.a + 55, "-i", final, "-b:a", "192k", test])
        print("test section:", test)
    print("Measured only. Nobody has listened to this yet.")


if __name__ == "__main__":
    main()
