"""Three vertical Shorts from episode 001, each with its own sound mix. Run: python shorts.py [mix]
The long video's final_audio.wav, voice and timings are only read, never changed."""
import json, shutil, subprocess, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent.parent / "tools"))
import numpy as np
from soundstage import *
import render_ep                               # at the top, so every drawing process has the extra sets and props

TAIL = 2.2                                     # after the last word: the music rings out over the end card
SHORTS = [                                     # music: (section, seconds into it, from, to, level, fades); a number is a sentence start
    dict(name="short_1_boxes", first=1, last=12, lead=0.0, hook="ছয়টা উপহার, একটাও খোলেনি",
         music=[("untouched", 0, ("Z", 1, 1.4), ("A", 9, .3), -7, (.2, 1.5)), ("counting", 0, ("A", 9, -.4), None, -8, (1.2, 1.6))]),
    dict(name="short_2_mother", first=16, last=25, lead=.15, hook="মাত্র দুইশো টাকা কম ছিল",
         music=[("mother", 0, ("A", 16, -.15), ("A", 25, .1), -7, (.1, 1.0)), ("counting", 0, ("A", 25, -.5), None, -8, (.5, 1.6))]),
    dict(name="short_3_diary", first=34, last=41, lead=.15, hook="শাড়ির ভাঁজে লুকানো ডায়েরি",
         music=[("rain_evening", 0, ("A", 34, -.15), ("A", 39, .4), -9.5, (.1, 1.6)), ("she_speaks", 0, ("A", 39, -.3), None, -8, (1.0, 1.6))]),
]
END = "পুরো গল্পটা মনমোচন চ্যানেলে"


def tall_shelf(cv, p):
    """The shelf for a phone held upright: all six boxes, two by three."""
    k = render_ep.kit; wood = k.mix("#5b4132", p.wall, 0.45)
    k.rect(cv, 0, 0, k.W, k.H, k.shade(wood, 0.55))
    k.rect(cv, 0, 800, k.W, 280, wood); k.rect(cv, 0, 800, k.W, 12, k.mix(wood, "#ffffff", 0.12))
    for i, name in enumerate(render_ep.SHELF):
        render_ep.tiny(cv, name, 960 + (-1 if i % 2 == 0 else 1) * 132, 738 - (i // 2) * 186, 1.7)


render_ep.kit.SETS["shelf_tall"] = (tall_shelf, None)
render_ep.kit.LIGHT_AT["shelf_tall"] = (900, 420)


def mixes():
    T = {s["i"]: s for s in json.loads((here / "timings.json").read_text())["sentences"]}
    voice = load(here / "voice.wav", 1)
    voice = voice.reshape(-1)
    code = (here / "sound_mix.py").read_text(encoding="utf-8")
    env = dict(globals(), here=here, voice=voice, T=T)
    code = code[code.index("st = Stage("):code.index("# --- music:")]   # the episode's own places and effects
    exec(code, env)
    full, M = env["st"], env["M"]
    for s in SHORTS:
        a = T[s["first"]]["start"] - s["lead"]; b = T[s["last"]]["end"] + TAIL
        i, n = int(a * SR), int((b - a) * SR)
        v = voice[i:i + n].copy()
        gap = T[s["last"] + 1]["start"] - T[s["last"]]["end"]
        cut = int((T[s["last"]]["end"] - a + min(.35, gap - .06)) * SR)          # the next sentence is never heard
        v[cut - 480:cut] *= np.linspace(1, 0, 480); v[cut:] = 0
        sub = {k: {**T[k], "start": T[k]["start"] - a, "end": T[k]["end"] - a} for k in range(s["first"], s["last"] + 1)}
        st = Stage(v, sub)
        for k in ("bed", "fx"):
            st.bus[k] = fades(full.bus[k][:, i:i + n].copy(), .05, 1.4)
        st.log = [(nm, t - a, d) for nm, t, d in full.log if a <= t and t + .3 < b]
        for nm, t, d in st.log:
            st.hit[max(0, int((t - .1) * 100)):int((t + min(1.0, d)) * 100)] = 1
        at = lambda w: b - a if w is None else sub[w[1]]["start" if w[0] == "A" else "end"] + w[2]
        for sec, skip, f, t, level, fade in s["music"]:
            st.music(M(sec, skip), at(f), at(t), level, fade)
        print("\n==", s["name"], f"{b - a:.1f}s")
        out = here / "render_cache" / s["name"]; out.mkdir(parents=True, exist_ok=True)
        st.finish(out)


def pictures():
    from render_ep import render
    from common import config, workspace
    font = config(workspace(here))["font"]
    data, people = render.load(here)
    tm = json.loads((here / "timings.json").read_text()); sent = {s["i"]: s for s in tm["sentences"]}
    spans = render.timeline(data, tm); render.resolve_times(data, spans, tm)
    for sh in data["shots"]:
        if sh.get("set") == "shelf": sh.update(set="shelf_tall", camera="push_in")
    for s in SHORTS:
        if len(sys.argv) > 2 and s["name"] not in sys.argv[2:]: continue
        shutil.rmtree(here / "render_cache" / f"raw_{s['name']}", ignore_errors=True)      # never reuse drawings from a failed run
        a, z = sent[s["first"]]["start"] - s["lead"], sent[s["last"]]["end"] + .1
        raw, out = here / f"raw_{s['name']}.mp4", here / f"{s['name']}.mp4"
        render.video(here, data, people, spans, tm, raw, 1080, 1920, 24, True, a, z)
        total = z - .1 + TAIL - a
        t = render.ass_time
        ev = render.caption_events(sent, s["first"], s["last"], a)
        ev.append(f"Dialogue: 1,{t(0)},{t(total)},S,{{\\an8\\pos(540,230)\\fs{render.type_size(font, 78)}\\c&H0066D1FF}}{s['hook']}\n")
        ev.append(f"Dialogue: 1,{t(z - a + .15)},{t(total)},S,{{\\fad(250,0)\\fs{render.type_size(font, 72)}\\c&H0066D1FF}}{END}\n")
        ass = here / "render_cache" / f"{s['name']}.ass"
        render.ass_file(ass, 1080, 1920, font, ev, 80, 480); render.copy_fonts(here / "render_cache")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw.name, "-i", f"render_cache/{s['name']}/final_audio.wav", "-map", "0:v", "-map", "1:a",
                        "-vf", f"tpad=stop_mode=clone:stop_duration={TAIL},ass=render_cache/{ass.name}:fontsdir=render_cache/fonts", "-t", f"{total:.3f}",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", out.name], cwd=here, check=True)
        raw.unlink(); print("finished", out.name, flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] != ["video"]: mixes()
    if sys.argv[1:2] != ["mix"]: pictures()
