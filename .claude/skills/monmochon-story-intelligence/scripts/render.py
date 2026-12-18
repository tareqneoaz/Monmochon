"""shots.json -> pictures and video.

  python render.py <video folder> --check              validate shots.json
  python render.py <video folder> --preview            contact sheet, one picture per shot
  python render.py <video folder> --thumbnails         thumbnail_A/B/C.png (1280x720)
  python render.py <video folder> --draft              quick low-resolution video
  python render.py <video folder>                      final 1920x1080 video.mp4
  python render.py <video folder> --short 1 9          vertical Short from sentences 1-9, captions burned in
                                  [--hook "words"]     headline at the top of the Short
"""
import argparse, json, math, multiprocessing, os, shutil, subprocess, tempfile, time, unicodedata
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import skia
import kit
from common import check_current, config, die, duration, need, read_json, run, sha, workspace, copy_fonts

FRAMES = ("wide", "medium", "close", "two", "insert")
CAMERAS = ("push_in", "pull_out", "pan_left", "pan_right", "still")
FX = ("rain", "dust", "flicker", "shake")
ARMS = ("down", "hold", "show", "face", "folded", "point", "reach", "chest", "phone")
HAIR = ("short", "side", "bald", "bun", "long", "hijab", "ghomta")
OUTFITS = ("shirt", "tshirt", "panjabi", "fotua", "kameez", "saree", "lungi")
SCALE = 1.1
DOOR_SETS = ("room", "courtyard")
ACTOR_CHANGE = ("on", "at", "delay", "over", "face", "arms", "holds", "turn", "look", "tilt", "walk_to", "show")
SHOT_CHANGE = ("on", "at", "delay", "over", "door", "lift")
SECONDS = {"face": 0.35, "arms": 0.7, "turn": 0.5, "look": 0.4, "tilt": 0.6, "door": 1.3, "lift": 1.2}


# ------------------------------------------------------------ movement over time
def ease(k):
    k = min(1.0, max(0.0, k))
    return k * k * (3 - 2 * k)


def between(a, b, k):
    if isinstance(a, dict):
        return {key: between(a[key], b[key], k) for key in a}
    if isinstance(a, (list, tuple)):
        return [between(x, y, k) for x, y in zip(a, b)]
    return a + (b - a) * k


def started(changes, t):
    return sorted((c for c in changes if "_t" in c and t >= c["_t"]), key=lambda c: c["_t"])


def actor_state(a, person, t):
    """Where an actor is and what they are doing at time t (seconds)."""
    x = a.get("x", 0.5)
    facing = a.get("facing", 1 if x < 0.5 else -1)
    holds = a.get("holds")
    hands = person.hand_pose(a.get("arms", "hold" if holds else "down"), facing)
    st = {"x": x, "facing": facing, "holds": holds, "face": kit.face_values(a.get("face", "neutral")),
          "pts": hands[0], "at": list(hands[1]), "look": a.get("look", 0.35 * facing), "tilt": a.get("tilt", 0.0),
          "turn": a.get("turn", 0.0), "visible": not a.get("hidden", False), "walk": None, "dir": 1}
    for c in started(a.get("changes", []), t):
        def k(kind):
            return ease((t - c["_t"]) / max(0.01, c.get("over", SECONDS[kind])))
        if "show" in c:
            st["visible"] = bool(c["show"])
        if "face" in c:
            st["face"] = between(st["face"], kit.face_values(c["face"]), k("face"))
        if "arms" in c or "holds" in c:
            pts, at = person.hand_pose(c.get("arms", "hold"), st["facing"])
            kk = k("arms")
            st["pts"], st["at"] = between(st["pts"], pts, kk), between(st["at"], list(at), kk)
            if "holds" in c and (kk >= 0.45 or st["holds"]):
                st["holds"] = c["holds"]
        for key in ("turn", "look", "tilt"):
            if key in c:
                st[key] = between(st[key], c[key], k(key))
        if "walk_to" in c:
            dist = (c["walk_to"] - st["x"]) * kit.W
            dur = max(0.01, c.get("over", max(0.9, abs(dist) / 270)))
            raw = (t - c["_t"]) / dur
            done = min(1.0, raw)
            if raw < 1.0 and dist:
                st["dir"] = 1 if dist > 0 else -1
                st["walk"] = math.pi * abs(dist) * done / (120 * SCALE * person.scale)
                st["turn"], st["look"] = 0.75 * st["dir"], 0.6 * st["dir"]
            st["x"] += (c["walk_to"] - st["x"]) * done
    return st


def door_state(sh, t):
    value = 0.0 if sh.get("door") == "closed" else 1.0
    for c in started(sh.get("changes", []), t):
        if "door" in c:
            value = between(value, 1.0 if c["door"] == "open" else 0.0,
                            ease((t - c["_t"]) / max(0.01, c.get("over", SECONDS["door"]))))
    return value


def lift_state(sh, t):
    """How far (in picture units) an insert object still has to rise."""
    for c in sh.get("changes", []):
        if c.get("lift"):
            k = ease((t - c.get("_t", 1e9)) / max(0.01, c.get("over", SECONDS["lift"])))
            return 470 * (1 - k)
    return 0.0


def changes_of(sh):
    return list(sh.get("changes", [])) + [c for a in sh.get("actors", []) for c in a.get("changes", [])]


def resolve_times(data, spans, timings):
    """Turn "on": sentence number (or "at": seconds into the shot) into absolute seconds."""
    start = {s["i"]: s["start"] for s in timings["sentences"]} if timings else {}
    for sh, (a, b) in zip(data["shots"], spans):
        for actor in sh.get("actors", []):
            if actor.get("move"):                       # older form: walk during the whole shot
                actor.setdefault("changes", []).append(
                    {"at": 0, "walk_to": actor.get("x", 0.5) + actor.pop("move"), "over": b - a})
        first, last = sh.get("from", 1), sh.get("to", sh.get("from", 1))
        for c in changes_of(sh):
            if "on" in c:
                base = start.get(c["on"], a + (c["on"] - first) / max(1, last - first + 1) * (b - a))
            else:
                base = a + c.get("at", 0.0)
            c["_t"] = base + c.get("delay", 0.0)


def check_changes(sh, name, errors):
    first, last = sh.get("from"), sh.get("to", sh.get("from"))

    def common(c, allowed, who):
        for key in c:
            if key not in allowed and key != "_t":
                errors.append(f"{who}: unknown change '{key}' (use: {', '.join(allowed)})")
        if "on" in c and first is not None and not first <= c["on"] <= last:
            errors.append(f"{who}: change on sentence {c['on']}, but the shot covers {first}-{last}")
    for c in sh.get("changes", []):
        common(c, SHOT_CHANGE, name)
        if "door" in c and (sh.get("set") not in DOOR_SETS or c["door"] not in ("open", "closed")):
            errors.append(f"{name}: door is 'open' or 'closed', only in sets {', '.join(DOOR_SETS)}")
        if "lift" in c and sh.get("frame") != "insert":
            errors.append(f"{name}: lift works only in an insert shot")
    for a in sh.get("actors", []):
        who = f"{name} actor {a.get('id')}"
        for c in a.get("changes", []):
            common(c, ACTOR_CHANGE, who)
            if "face" in c and c["face"] not in kit.FACES:
                errors.append(f"{who}: unknown face '{c['face']}'")
            if "arms" in c and c["arms"] not in ARMS:
                errors.append(f"{who}: unknown arms '{c['arms']}'")
            if c.get("holds") is not None and c["holds"] not in kit.PROPS:
                errors.append(f"{who}: unknown prop '{c['holds']}'")
            if "walk_to" in c and a.get("pose") == "sit":
                errors.append(f"{who}: a seated person cannot walk. Stand them in this shot.")


# ------------------------------------------------------------ loading and checking
def load(folder):
    data = read_json(folder / "shots.json")
    people = {k: kit.Person(v, seed=i + 1) for i, (k, v) in enumerate(data.get("cast", {}).items())}
    return data, people


def check_shot(sh, name, cast, errors):
    def one(value, allowed, what):
        if value not in allowed:
            errors.append(f"{name}: unknown {what} '{value}' (use: {', '.join(allowed)})")
    one(sh.get("frame", "medium"), FRAMES, "frame")
    one(sh.get("camera", "push_in"), CAMERAS, "camera")
    one(sh.get("light", "lamp"), tuple(kit.LIGHTS), "light")
    for f in sh.get("fx", []):
        one(f, FX, "fx")
    if sh.get("frame") == "insert":
        one(sh.get("prop"), kit.PROPS, "prop")
        return
    one(sh.get("set"), tuple(kit.SETS), "set")
    ids = []
    for a in sh.get("actors", []):
        if a.get("id") not in cast:
            errors.append(f"{name}: actor '{a.get('id')}' is not in cast")
            continue
        ids.append(a["id"])
        one(a.get("pose", "stand"), ("stand", "sit"), "pose")
        one(a.get("face", "neutral"), tuple(kit.FACES), "face")
        one(a.get("arms", "down"), ARMS, "arms")
        if a.get("holds"):
            one(a["holds"], kit.PROPS, "prop")
    for pr in sh.get("props", []):
        one(pr.get("type"), kit.PROPS, "prop")
    if sh.get("focus") and sh["focus"] not in ids:
        errors.append(f"{name}: focus '{sh['focus']}' is not an actor in this shot")


def check(data, timings):
    errors, warnings = [], []
    cast = data.get("cast", {})
    for cid, c in cast.items():
        if c.get("type", "man") not in ("man", "woman", "boy", "girl"):
            errors.append(f"cast {cid}: type must be man, woman, boy or girl")
        if "hair" in c and c["hair"] not in HAIR:
            errors.append(f"cast {cid}: hair must be one of {', '.join(HAIR)}")
        if "outfit" in c and c["outfit"] not in OUTFITS:
            errors.append(f"cast {cid}: outfit must be one of {', '.join(OUTFITS)}")
    shots = data.get("shots", [])
    if not shots:
        errors.append("no shots")
    for n, sh in enumerate(shots, 1):
        check_shot(sh, f"shot {n}", cast, errors)
        check_changes(sh, f"shot {n}", errors)
    for n, th in enumerate(data.get("thumbnails", []), 1):
        check_shot(th, f"thumbnail {n}", cast, errors)
    if timings and shots:
        expect = 1
        for n, sh in enumerate(shots, 1):
            a, b = sh.get("from"), sh.get("to", sh.get("from"))
            if a != expect or b is None or b < a:
                errors.append(f"shot {n}: should start at sentence {expect} (has from={a}, to={b})")
                break
            expect = b + 1
        last = timings["sentences"][-1]["i"]
        if expect - 1 != last and not errors:
            errors.append(f"shots end at sentence {expect-1}, the script has {last}")
    return errors, warnings


def timeline(data, timings):
    shots = data["shots"]
    if timings:
        start = {s["i"]: s["start"] for s in timings["sentences"]}
        begins = [0.0] + [start[s["from"]] for s in shots[1:]]
        ends = begins[1:] + [timings["duration"]]
    else:
        begins, ends, t = [], [], 0.0
        for s in shots:
            begins.append(t); t += float(s.get("seconds", 4)); ends.append(t)
    return list(zip(begins, ends))


def pacing(data, spans):
    warns = []
    for n, (sh, (a, b)) in enumerate(zip(data["shots"], spans), 1):
        limit = 7 if a < 30 else 13
        if b - a > limit:
            warns.append(f"shot {n} holds {b-a:.1f}s (aim under {limit}s). Split it or change framing.")
        for c in changes_of(sh):
            if c.get("_t", a) > b - 0.4:
                warns.append(f"shot {n}: a movement starts too late to be seen. Move it earlier.")
    return warns


# ------------------------------------------------------------ one frame
def head_at(a, people, t):
    x = actor_state(a, people[a["id"]], t)["x"]
    return people[a["id"]].head_xy(x * kit.W, kit.GROUND["stand"], a.get("pose", "stand"), SCALE)


def focus_point(sh, people, t=0.0):
    actors = sh.get("actors", [])
    if not actors:
        return 960, 540
    a = next((x for x in actors if x["id"] == sh.get("focus")), actors[0])
    return head_at(a, people, t)


def camera(sh, people, prog, vertical, side=None, thumb=False, t=0.0):
    frame = sh.get("frame", "medium")
    fx, fy = focus_point(sh, people, t)
    z, cx, cy = 1.0, 960.0, 540.0
    if frame == "medium":
        z, cx, cy = 1.6, fx, fy + 165
    elif frame == "close":
        z, cx, cy = (2.65, fx, fy + 62) if thumb else (2.8, fx, fy + 40)
    elif frame == "two" and len(sh.get("actors", [])) >= 2:
        pts = [head_at(a, people, t) for a in sh["actors"][:2]]
        z = min(1.75, kit.W / (abs(pts[0][0] - pts[1][0]) + 640))
        cx, cy = (pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2 + 170 / z
    if vertical:
        z = max(1.0, z * 0.72)
        cx = fx if sh.get("actors") else 960
    e = prog * prog * (3 - 2 * prog)
    move = sh.get("camera", "push_in")
    if move == "push_in":
        z *= 1.0 + 0.09 * e
    elif move == "pull_out":
        z *= 1.09 - 0.09 * e
    elif move.startswith("pan"):
        z *= 1.08
        cx += (1 if move == "pan_right" else -1) * 110 * (e - 0.5) / max(1.0, z * 0.7)
    vh = kit.H / z
    vw = vh * (9 / 16 if vertical else 16 / 9)
    if side:                                   # thumbnails: keep faces away from the text
        if frame == "two" and len(sh.get("actors", [])) >= 2:
            xs = [a.get("x", .5) * kit.W for a in sh["actors"][:2]]
            vw = min(kit.W, (abs(xs[0] - xs[1]) + 250) / 0.50)
            vh = vw * 9 / 16
            fx, cy = sum(xs) / 2, min(focus_point(sh, people, t)[1] + vh * 0.14, kit.H - vh / 2)
        cx = fx + (-0.23 if side == "left" else 0.23) * vw
    cx = min(max(cx, vw / 2), kit.W - vw / 2)
    cy = min(max(cy, vh / 2), kit.H - vh / 2)
    return cx, cy, vw, vh


def compose(cv, sh, people, prog, t, ow, oh, hero, vertical=False, thumb=False, side=None):
    pal = kit.Pal(sh.get("light", "lamp"))
    fx = sh.get("fx", [])
    cv.clear(kit.col(pal.wall))
    flick = 1.0 + (0.10 * math.sin(t * 23) * math.sin(t * 7.3) if "flicker" in fx else 0.012 * math.sin(t * 5))
    if sh.get("frame") == "insert":
        s = min(oh / kit.H, ow / 800) * (1.0 + 0.10 * prog)
        cv.save(); cv.translate(ow / 2, oh / 2); cv.scale(s, s)
        kit.glow(cv, pal, -120, -80, 900, 700, flick)
        cv.translate(0, lift_state(sh, t))
        kind = sh["prop"]
        skin = sh.get("skin", "#c98a63")
        kit.draw_prop(cv, kind, 0, 0, 4.6, sh.get("hero", kind == hero), t)
        if sh.get("hands", True):
            for sx in (-1, 1):
                kit.line(cv, f"M {sx*520} 640 Q {sx*420} 360 {sx*250} 215", kit.shade(skin, 0.12), 120)
                kit.oval(cv, sx * 235, 200, 92, 72, skin)
        cv.restore()
    else:
        cx, cy, vw, vh = camera(sh, people, prog, vertical, side, thumb, t)
        s = oh / vh
        cv.save()
        cv.translate(ow / 2, oh / 2); cv.scale(s, s)
        shake = math.sin(t * 41) * 5 * max(0, 1 - prog * 4) if "shake" in fx else 0
        cv.translate(-cx + shake, -cy)
        back, front = kit.SETS[sh["set"]]
        pal.door = door_state(sh, t)
        back(cv, pal)
        lx, ly = sh.get("light_at") or kit.LIGHT_AT[sh["set"]]
        if thumb:                                                 # push the background back
            cv.drawRect(skia.Rect.MakeWH(kit.W, kit.H), skia.Paint(Color=kit.col("#070a12", 0.34)))
        kit.glow(cv, pal, lx, ly, strength=flick * (0.45 if thumb else 0.80))
        actors = sh.get("actors", [])
        states = {id(a): actor_state(a, people[a["id"]], t) for a in actors}

        def person(a):
            st = states[id(a)]
            if not st["visible"]:
                return
            ax = st["x"] * kit.W
            held = (st["holds"], a.get("hero", st["holds"] == hero)) if st["holds"] else None
            people[a["id"]].draw(cv, ax, kit.GROUND["stand"], SCALE, a.get("pose", "stand"), st["face"],
                                 (st["pts"], st["at"]), st["look"], st["tilt"], st["facing"], t,
                                 -1 if lx < ax else 1, held, st["turn"], st["walk"], st["dir"])
        in_hand = {st["holds"] for st in states.values() if st["visible"]}
        for a in actors:
            if not a.get("front"):
                person(a)
        if front:
            front(cv, pal)
        for a in actors:
            if a.get("front"):
                person(a)
        for pr in sh.get("props", []):
            if pr.get("pickup") and pr["type"] in in_hand:
                continue
            kit.draw_prop(cv, pr["type"], pr.get("x", 0.5) * kit.W, pr.get("y", 0.72) * kit.H,
                          pr.get("size", 1.0), pr.get("hero", pr["type"] == hero), t)
        kit.glow(cv, pal, lx, ly, strength=flick * (0.12 if thumb else 0.28))   # light spill on people
        if sh.get("frame") == "close" or thumb:                   # faces must read on a phone
            hx, hy = focus_point(sh, people, t)
            kit.glow(cv, pal, hx - 60, hy - 20, 200, 230, 0.22)
        cv.restore()
    if "rain" in fx:
        kit.rain(cv, ow, oh, t)
    if "dust" in fx:
        kit.dust(cv, ow, oh, t)
    kit.vignette(cv, ow, oh, pal.vig_a * (0.50 if thumb else 1.0))


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = np.zeros((h, w, 4), np.uint8)
        self.surface = skia.Surface(self.px, colorType=skia.ColorType.kRGBA_8888_ColorType)

    def draw(self, *a, **k):
        with self.surface as cv:
            compose(cv, *a, **k)
        return self.px

    def save(self, path):
        skia.Image.fromarray(self.px, colorType=skia.ColorType.kRGBA_8888_ColorType).save(str(path))


# ------------------------------------------------------------ outputs
def preview(folder, data, people, spans):
    tw, th, cols = 480, 270, 4
    cells = []
    for n, (sh, (a, b)) in enumerate(zip(data["shots"], spans)):
        label = f"{n+1}  s{sh.get('from','?')}-{sh.get('to', sh.get('from','?'))}  {b-a:.1f}s"
        times = sorted(c["_t"] for c in changes_of(sh))
        if times:
            cells.append((sh, max(a, times[0] - 0.05), 0.2, label + "  before"))
            cells.append((sh, b - 0.05, 0.9, label + "  after"))
        else:
            cells.append((sh, a + 1.0, 0.5, label))
    for old in [folder / "preview.png", *folder.glob("preview_*.png")]:
        old.unlink(missing_ok=True)
    one = Canvas(tw, th)
    font = skia.Font(skia.Typeface("Arial"), 17)
    for person in people.values():
        person.blinks = False
    pages = [cells[i:i + 24] for i in range(0, len(cells), 24)]
    for number, page in enumerate(pages, 1):
        sheet = skia.Surface(tw * cols, (th + 26) * math.ceil(len(page) / cols))
        with sheet as cv:
            cv.clear(skia.ColorBLACK)
            for n, (sh, at, prog, label) in enumerate(page):
                one.draw(sh, people, prog, at, tw, th, data.get("hero_prop"))
                x, y = (n % cols) * tw, (n // cols) * (th + 26)
                cv.drawImage(skia.Image.fromarray(one.px.copy(), colorType=skia.ColorType.kRGBA_8888_ColorType), x, y)
                cv.drawString(label, x + 8, y + th + 19, font, skia.Paint(Color=skia.ColorWHITE))
        out = folder / f"preview_{number:02}.png"
        sheet.makeImageSnapshot().save(str(out))
        print("wrote", out)
    print(f"{len(data['shots'])} shots on {len(pages)} page(s). Look at every page.")


def ass_colour(hexcode):
    h = hexcode.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}"


def letters(text):
    return max(1, sum(1 for c in text if not unicodedata.category(c).startswith("M")))


def type_size(font, size):
    """Hind Siliguri draws about a quarter smaller than other Bangla fonts at the same number."""
    return round(size * 1.3) if font == "Hind Siliguri" else size


def ass_file(path, w, h, font, events, size, bottom=None):
    head = (f"[Script Info]\nScriptType: v4.00+\nPlayResX: {w}\nPlayResY: {h}\nWrapStyle: 0\n\n"
            "[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, "
            "BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            f"Style: S,{font},{type_size(font, size)},&H00FFFFFF,&H00140E0A,&H80000000,1,1,{max(3, size//12)},2,2,"
            f"{w//14},{w//14},{bottom or h//6},1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n")
    path.write_text(head + "".join(events), encoding="utf-8")


def ass_time(s):
    cs = int(round(s * 100))
    return f"{cs//360000}:{cs//6000%60:02}:{cs//100%60:02}.{cs%100:02}"


def thumbnails(folder, data, people, font):
    if not data.get("thumbnails"):
        die("shots.json has no 'thumbnails' list")
    w, h = 1280, 720
    canvas = Canvas(w, h)
    for person in people.values():
        person.blinks = False
    for n, th in enumerate(data["thumbnails"]):
        letter = "ABC"[n] if n < 3 else str(n + 1)
        text = th.get("text", {})
        side = text.get("side", "left")
        canvas.draw(th, people, 0.0, 1.0, w, h, data.get("hero_prop"), thumb=True,
                    side=side if text.get("headline") else None)
        out = folder / f"thumbnail_{letter}.png"
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            canvas.save(tmp / "base.png")
            lines = [text["headline"]] if text.get("headline") else []
            lines += text.get("lines", [])[:2]
            if not lines:
                shutil.copy(tmp / "base.png", out)
            else:
                sizes = [min(158 if i == 0 else 78, int(560 / (0.56 * letters(s)))) for i, s in enumerate(lines)]
                total = sum(int(z * 1.12) for z in sizes)
                x = 50 if side == "left" else w - 50
                align = 7 if side == "left" else 9
                y, events = (h - total) // 2, []
                for i, (s, z) in enumerate(zip(lines, sizes)):
                    colour = ass_colour(text.get("color", "#FFD166")) if i == 0 else "&H00FFFFFF"
                    events.append(f"Dialogue: 0,0:00:00.00,0:00:05.00,S,{{\\an{align}\\pos({x},{y})\\fs{type_size(font, z)}"
                                  f"\\c{colour}\\bord{max(5, z//11)}\\q2}}{s}\n")
                    y += int(z * 1.12)
                ass_file(tmp / "t.ass", w, h, font, events, 100)
                copy_fonts(tmp)
                run(["ffmpeg", "-y", "-i", "base.png", "-vf", "ass=t.ass:fontsdir=fonts", "-frames:v", "1", "out.png"], cwd=tmp)
                shutil.copy(tmp / "out.png", out)
        print("wrote", out)
    print("Check each at phone size: face bright, clash clear, words readable.")


def render_part(job):
    """Render the frames of one shot to its own file. Runs in a separate process."""
    sh, prev, cast, hero, a, b, frames, p, out = job
    people = {k: kit.Person(v, seed=i + 1) for i, (k, v) in enumerate(cast.items())}
    w, h, fps = p["w"], p["h"], p["fps"]
    canvas, before = Canvas(w, h), None
    if sh.get("transition") == "dissolve" and prev is not None:
        before = Canvas(w, h)
        before.draw(prev, people, 1.0, a, w, h, hero, vertical=p["vertical"])
    tmp = out.with_name(out.stem + ".tmp.mp4")
    log = out.with_suffix(".log")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2", str(tmp)]
    with log.open("wb") as err:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=err, stdout=subprocess.DEVNULL)
        for f in range(*frames):
            t = p["start"] + f / fps
            px = canvas.draw(sh, people, (t - a) / max(0.01, b - a), t, w, h, hero, vertical=p["vertical"])
            if before is not None and t - a < 0.5:
                k = (t - a) / 0.5
                px = (px * k + before.px * (1 - k)).astype(np.uint8)
            fade = 1.0
            if sh.get("transition") == "fade" and t - a < 0.6:
                fade = (t - a) / 0.6
            if p["fade_out"] and p["total"] - t < 0.8:
                fade = min(fade, max(0.0, (p["total"] - t) / 0.8))
            if fade < 1.0:
                px = (px * fade).astype(np.uint8)
                px[..., 3] = 255
            try:
                proc.stdin.write(px.tobytes())
            except (BrokenPipeError, OSError):
                break
        proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        return log.read_text(errors="replace")[-1200:]
    tmp.replace(out)
    log.unlink()
    return None


def code_version():
    here = Path(__file__).parent
    return sha((here / "kit.py").read_text(encoding="utf-8"), (here / "render.py").read_text(encoding="utf-8"))


def video(folder, data, people, spans, timings, out, w, h, fps, vertical=False, start=0.0, end=None, workers=None):
    audio = folder / "final_audio.wav"
    if not audio.exists():
        audio = folder / "voice.wav"
        print("NOTE: no final_audio.wav yet, using the voice alone." if audio.exists() else "NOTE: silent video.")
    if audio.exists() and abs(duration(audio) - timings["duration"]) > 0.3:
        die(f"{audio.name} does not match the current narration. Run mix.py again.")
    total = spans[-1][1]
    end = total if end is None else min(end, total)
    count = int(math.ceil((end - start) * fps))
    shots, cast, hero = data["shots"], data.get("cast", {}), data.get("hero_prop")

    ranges, n = [], 0
    for f in range(count):
        t = start + f / fps
        while n + 1 < len(spans) and t >= spans[n][1]:
            n += 1
        while n > 0 and t < spans[n][0]:
            n -= 1
        if ranges and ranges[-1][0] == n:
            ranges[-1][2] = f + 1
        else:
            ranges.append([n, f, f + 1])

    cache = folder / "render_cache" / out.stem
    cache.mkdir(parents=True, exist_ok=True)
    version, jobs, parts = code_version(), [], []
    for n, f0, f1 in ranges:
        a, b = spans[n]
        prev = shots[n - 1] if n and shots[n].get("transition") == "dissolve" else None
        p = {"w": w, "h": h, "fps": fps, "vertical": vertical, "start": start, "total": total,
             "fade_out": end == total and n == len(shots) - 1}
        name = sha(version, json.dumps([shots[n], prev, cast, hero, a, b, f0, f1, p], sort_keys=True)) + ".mp4"
        parts.append(cache / name)
        if not (cache / name).exists():
            jobs.append((shots[n], prev, cast, hero, a, b, (f0, f1), p, cache / name))

    began = time.time()
    workers = workers or max(1, min(6, (os.cpu_count() or 2) - 1))
    if jobs:
        print(f"Rendering {len(jobs)} of {len(parts)} shots on {workers} processor(s). "
              "If this is interrupted, run it again: finished shots are kept.", flush=True)
        with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
            for done, error in enumerate(pool.map(render_part, jobs), 1):
                if error:
                    die("ffmpeg failed:\n" + error)
                if done % 10 == 0 or done == len(jobs):
                    print(f"  {done}/{len(jobs)} shots ({time.time()-began:.0f}s)", flush=True)

    listing = cache / "parts.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listing)]
    if audio.exists():
        cmd += ["-ss", f"{start:.3f}", "-t", f"{end-start:.3f}", "-i", str(audio), "-c:a", "aac", "-b:a", "192k"]
        if end < total:
            cmd += ["-af", f"afade=t=out:st={max(0, end-start-0.35):.3f}:d=0.35"]
    cmd += ["-c:v", "copy", "-movflags", "+faststart", str(out)]
    run(cmd)
    for old in cache.glob("*.mp4"):
        if old not in parts:
            old.unlink()
    print(f"wrote {out}  ({end-start:.1f}s, {w}x{h}, {fps} fps, took {time.time()-began:.0f}s)")


def caption_events(sent, first, last, start):
    """Short on-screen phrases (at most about five words), timed by their length."""
    events = []
    for i in range(first, last + 1):
        words, phrases = sent[i]["text"].split(), []
        for word in words:
            if phrases and len(phrases[-1].split()) < 5 and len(phrases[-1]) + len(word) < 30:
                phrases[-1] += " " + word
            else:
                phrases.append(word)
        a, span = sent[i]["start"] - start, sent[i]["end"] - sent[i]["start"]
        total = sum(len(p) for p in phrases) or 1
        for phrase in phrases:
            b = a + span * len(phrase) / total
            events.append(f"Dialogue: 0,{ass_time(a)},{ass_time(b)},S,{phrase}\n")
            a = b
    return events


def short(folder, data, people, spans, timings, font, first, last, hook=None, workers=None):
    sent = {s["i"]: s for s in timings["sentences"]}
    if first not in sent or last not in sent or last < first:
        die("sentence numbers out of range")
    start, end = sent[first]["start"], sent[last]["end"] + 0.4
    if end - start > 180:
        die("a Short must be 3 minutes or less")
    out = folder / f"short_{first}_{last}.mp4"
    raw = folder / f"raw_{first}_{last}.mp4"
    video(folder, data, people, spans, timings, raw, 1080, 1920, 24, True, start, end, workers)
    events = caption_events(sent, first, last, start)
    if hook:
        events.append(f"Dialogue: 1,{ass_time(0)},{ass_time(end-start)},S,"
                      f"{{\\an8\\pos(540,190)\\fs{type_size(font, 88)}\\c&H0066D1FF}}{hook}\n")
    ass_file(folder / "short.ass", 1080, 1920, font, events, 80, 1920 // 4)
    copy_fonts(folder / "render_cache")
    run(["ffmpeg", "-y", "-i", raw.name, "-vf", "ass=short.ass:fontsdir=render_cache/fonts", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", "19", "-c:a", "copy", out.name], cwd=folder)
    raw.unlink()
    shutil.rmtree(folder / "render_cache" / raw.stem, ignore_errors=True)
    (folder / "short.ass").unlink()
    print("wrote", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    for flag in ("--check", "--preview", "--thumbnails", "--draft"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--short", nargs=2, type=int, metavar=("FIRST", "LAST"))
    ap.add_argument("--hook", help="a few Bangla words shown at the top of a Short")
    ap.add_argument("--workers", type=int, help="processors to use (default: all but one)")
    args = ap.parse_args()
    folder = Path(args.folder).resolve()
    cfg = config(workspace(folder))
    data, people_spec = load(folder)
    timings = read_json(folder / "timings.json") if (folder / "timings.json").exists() else None
    errors, _ = check(data, None if args.thumbnails else timings)
    if errors:
        die("shots.json has problems:\n  " + "\n  ".join(errors))
    people = people_spec
    if args.thumbnails:
        need("ffmpeg")
        thumbnails(folder, data, people, cfg["font"])
        return
    spans = timeline(data, timings)
    resolve_times(data, spans, timings)
    warns = pacing(data, spans)
    if args.check:
        print(f"OK: {len(data['shots'])} shots, {spans[-1][1]/60:.1f} min")
        for w in warns:
            print("  note:", w)
        return
    if args.preview:
        preview(folder, data, people, spans)
        for w in warns:
            print("  note:", w)
        return
    need("ffmpeg")
    if not timings:
        die("no timings.json. Run voice.py before rendering video.")
    check_current(folder, timings)
    if args.short:
        short(folder, data, people, spans, timings, cfg["font"], *args.short, args.hook, args.workers)
    elif args.draft:
        video(folder, data, people, spans, timings, folder / "draft.mp4", 640, 360, 12, workers=args.workers)
    else:
        video(folder, data, people, spans, timings, folder / "video.mp4", 1920, 1080, cfg["fps"],
              workers=args.workers)


if __name__ == "__main__":
    main()
