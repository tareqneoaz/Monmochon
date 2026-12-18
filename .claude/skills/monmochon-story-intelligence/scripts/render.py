"""shots.json -> pictures and video.

  python render.py <video folder> --check              validate shots.json
  python render.py <video folder> --preview            contact sheet, one picture per shot
  python render.py <video folder> --thumbnails         thumbnail_A/B/C.png (1280x720)
  python render.py <video folder> --draft              quick low-resolution video
  python render.py <video folder> --test 1 9           full-quality landscape test clip of sentences 1-9
  python render.py <video folder>                      final 1920x1080 video.mp4
  python render.py <video folder> --short 1 9          vertical Short from sentences 1-9, captions burned in
                                  [--hook "words"]     headline at the top of the Short
Shot extras: outlines ("style" block), "texts" (pop-in speech bubbles and text cards), "talk"
(mouth movement for spoken dialogue) and "split" (two places on screen at once).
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
TEXT_STYLES = ("bubble", "card")
TEXT_KEYS = ("on", "at", "delay", "until", "for", "text", "style", "by", "where", "talk", "_t", "_end")
WHERES = ("top", "center", "bottom", "left", "right")
BUBBLE_SCALE = 0.78              # speech bubble text, relative to the base text size
CARD_SCALE = 0.62                # text cards are smaller labels than speech bubbles
OUTLINE = 3.5                    # default outline width, in picture units (1920 wide)
OUTLINE_COLOUR = "#141018"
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
    if any(x <= t < y for x, y in a.get("_talk", [])):
        st["face"] = list(st["face"])
        st["face"][4] = max(st["face"][4], mouth_flap(t))
    return st


def mouth_flap(t):
    """Simple open-close mouth for a line of dialogue: syllable-like, with short pauses."""
    if math.sin(t * 2.9) + 0.5 * math.sin(t * 5.3) > 1.15:      # a brief pause between words
        return 0.0
    return 4.0 + 6.0 * abs(math.sin(t * 10.5) * (0.65 + 0.35 * math.sin(t * 3.7)))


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


def panels(sh):
    """The shot itself and, in a split shot, its second picture."""
    return [sh] + ([sh["split"]["with"]] if isinstance(sh.get("split"), dict) and "with" in sh["split"] else [])


def changes_of(sh):
    return [c for p in panels(sh) for c in p.get("changes", [])] + \
        [c for p in panels(sh) for a in p.get("actors", []) for c in a.get("changes", [])]


def resolve_times(data, spans, timings):
    """Turn "on": sentence number (or "at": seconds into the shot) into absolute seconds."""
    start = {s["i"]: s["start"] for s in timings["sentences"]} if timings else {}
    end = {s["i"]: s["end"] for s in timings["sentences"]} if timings else {}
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
        for tx in sh.get("texts", []):
            on = tx.get("on", first)
            begin = (start.get(on, a) if "at" not in tx else a + tx["at"]) + tx.get("delay", 0.0)
            if "for" in tx:
                stop = begin + tx["for"]
            else:
                stop = end.get(tx.get("until", on), b)
            tx["_t"], tx["_end"] = round(max(a, begin), 3), round(min(b, max(begin + 0.8, stop)), 3)
        actors = {x["id"]: x for p in panels(sh) for x in p.get("actors", [])}
        for x in actors.values():
            x["_talk"] = [[round(start.get(n, a), 3), round(end.get(n, b), 3)] for n in x.get("talk", [])]
        for tx in sh.get("texts", []):
            if tx.get("style", "bubble") == "bubble" and tx.get("by") in actors and tx.get("talk", True):
                actors[tx["by"]]["_talk"].append([tx["_t"], tx["_end"]])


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
    style = data.get("style", {})
    width = float(style.get("outline", OUTLINE))
    colour = style.get("outline_color", OUTLINE_COLOUR)
    for sh in data.get("shots", []) + data.get("thumbnails", []):
        for panel in panels(sh):
            panel["_outline"], panel["_outline_color"] = width, colour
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


def check_extras(sh, name, cast, errors):
    """texts, talk and split."""
    first, last = sh.get("from"), sh.get("to", sh.get("from"))
    split = sh.get("split")
    if split is not None:
        if not isinstance(split, dict) or not isinstance(split.get("with"), dict):
            errors.append(f"{name}: split needs {{\"with\": {{...a second picture: set, light, frame, actors...}}}}")
        else:
            if split["with"].get("split") or split["with"].get("texts"):
                errors.append(f"{name}: the split picture cannot have its own split or texts")
            if split.get("dir", "auto") not in ("auto", "side", "stack"):
                errors.append(f"{name}: split dir is auto, side or stack")
            check_shot(split["with"], f"{name} split", cast, errors)
            check_changes(dict(split["with"], **{"from": first, "to": last}), f"{name} split", errors)
    ids = {a.get("id") for p in panels(sh) for a in p.get("actors", [])}
    for p in panels(sh):
        for a in p.get("actors", []):
            for n in a.get("talk", []):
                if first is not None and not (isinstance(n, int) and first <= n <= last):
                    errors.append(f"{name} actor {a.get('id')}: talk lists sentence {n}, outside {first}-{last}")
    for k, tx in enumerate(sh.get("texts", []), 1):
        who = f"{name} text {k}"
        for key in tx:
            if key not in TEXT_KEYS:
                errors.append(f"{who}: unknown key '{key}' (use: {', '.join(TEXT_KEYS[:-2])})")
        if not str(tx.get("text", "")).strip():
            errors.append(f"{who}: needs 'text'")
        elif len(str(tx["text"])) > 70:
            errors.append(f"{who}: keep on-screen text under about 70 characters (a short line, not a paragraph)")
        style = tx.get("style", "bubble")
        if style not in TEXT_STYLES:
            errors.append(f"{who}: style must be bubble or card")
        if style == "bubble" and tx.get("by") not in ids:
            errors.append(f"{who}: a bubble needs 'by': an actor in this shot")
        if tx.get("where", "top") not in WHERES:
            errors.append(f"{who}: where must be one of {', '.join(WHERES)}")
        for key in ("on", "until"):
            if key in tx and first is not None and not first <= tx[key] <= last:
                errors.append(f"{who}: {key} sentence {tx[key]} is outside the shot ({first}-{last})")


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
        check_extras(sh, f"shot {n}", cast, errors)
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


def camera(sh, people, prog, vertical, side=None, thumb=False, t=0.0, aspect=None):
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
    vw = vh * (aspect or (9 / 16 if vertical else 16 / 9))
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


def outlined(cv, sh, draw):
    """Draw something with a clean dark outline around its silhouette. `draw` takes a canvas.

    The drawing is recorded once in screen space, stamped in the outline colour in a small ring
    around itself, then drawn normally on top: far faster than a pixel dilation filter."""
    width = sh.get("_outline", OUTLINE)
    if width <= 0:
        draw(cv)
        return
    m = cv.getTotalMatrix()
    rec = skia.PictureRecorder()
    rc = rec.beginRecording(skia.Rect.MakeLTRB(-8000, -8000, 12000, 12000))
    rc.setMatrix(m)
    draw(rc)
    pic = rec.finishRecordingAsPicture()
    d = width * max(0.05, abs(m.getScaleX()))         # outline width in screen pixels
    ink = skia.Paint(ColorFilter=skia.ColorFilters.Blend(kit.col(sh.get("_outline_color", OUTLINE_COLOUR)),
                                                          skia.BlendMode.kSrcIn))
    cv.save()
    cv.resetMatrix()
    cv.saveLayer(pic.cullRect().makeOutset(d + 2, d + 2), ink)
    for k in range(12):
        a = k * math.pi / 6
        cv.save()
        cv.translate(d * math.cos(a), d * math.sin(a))
        cv.drawPicture(pic)
        cv.restore()
    cv.restore()
    cv.drawPicture(pic)
    cv.restore()


def split_boxes(sh, ow, oh):
    """Where the two pictures of a split shot go: side by side, or one above the other."""
    d = sh["split"].get("dir", "auto")
    if d == "side" or (d == "auto" and ow >= oh):
        return [(0, 0, ow / 2, oh), (ow / 2, 0, ow / 2, oh)]
    return [(0, 0, ow, oh / 2), (0, oh / 2, ow, oh / 2)]


def compose(cv, sh, people, prog, t, ow, oh, hero, vertical=False, thumb=False, side=None):
    if isinstance(sh.get("split"), dict) and not thumb:
        cv.clear(kit.col("#0b0e15"))
        for panel, (x, y, w, h) in zip(panels(sh), split_boxes(sh, ow, oh)):
            cv.save()
            cv.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
            cv.translate(x, y)
            compose(cv, {k: v for k, v in panel.items() if k != "split"}, people, prog, t, w, h, hero,
                    vertical=w < h * 1.2)
            cv.restore()
        gap = max(4, ow // 240)
        line = skia.Paint(Color=kit.col("#0b0e15"))
        x, y, w, h = split_boxes(sh, ow, oh)[1]
        cv.drawRect(skia.Rect.MakeXYWH(x - gap / 2, y, gap, h) if x else
                    skia.Rect.MakeXYWH(0, y - gap / 2, w, gap), line)
        return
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
        outlined(cv, sh, lambda c: kit.draw_prop(c, kind, 0, 0, 4.6, sh.get("hero", kind == hero), t))
        if sh.get("hands", True):
            for sx in (-1, 1):
                kit.line(cv, f"M {sx*520} 640 Q {sx*420} 360 {sx*250} 215", kit.shade(skin, 0.12), 120)
                kit.oval(cv, sx * 235, 200, 92, 72, skin)
        cv.restore()
    else:
        cx, cy, vw, vh = camera(sh, people, prog, vertical, side, thumb, t, ow / oh)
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
            outlined(cv, sh, lambda c: people[a["id"]].draw(
                c, ax, kit.GROUND["stand"], SCALE, a.get("pose", "stand"), st["face"],
                (st["pts"], st["at"]), st["look"], st["tilt"], st["facing"], t,
                -1 if lx < ax else 1, held, st["turn"], st["walk"], st["dir"]))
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
            outlined(cv, sh, lambda c, pr=pr: kit.draw_prop(
                c, pr["type"], pr.get("x", 0.5) * kit.W, pr.get("y", 0.72) * kit.H,
                pr.get("size", 1.0), pr.get("hero", pr["type"] == hero), t))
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


# ------------------------------------------------------------ pop-in texts (speech bubbles, cards)
def screen_head(sh, people, who, t, prog, ow, oh):
    """Where the top of a speaker's head is on screen, or None if they are not visible."""
    for panel, (bx, by, bw, bh) in zip(panels(sh), split_boxes(sh, ow, oh) if isinstance(sh.get("split"), dict)
                                       else [(0, 0, ow, oh)]):
        actor = next((a for a in panel.get("actors", []) if a.get("id") == who), None)
        if actor is None or panel.get("frame") == "insert":
            continue
        cx, cy, vw, vh = camera(panel, people, prog, bw < bh * 1.2, t=t, aspect=bw / bh)
        hx, hy = head_at(actor, people, t)
        k = SCALE * people[who].scale
        z = bh / vh
        sy = lambda wy: by + bh / 2 + (wy - cy) * z
        # head top, the line above the brows a bubble may reach, and the chin (beard included)
        return (bx + bw / 2 + (hx - cx) * z, sy(hy - 80 * k), sy(hy - 35 * k), sy(hy + 95 * k),
                (bx, by, bw, bh))
    return None


def held_zones(sh, people, t, prog, ow, oh):
    """Screen boxes (x0, y0, x1, y1) of faces, of what people are holding and of insert props, so a card can avoid them."""
    zones = []
    boxes = split_boxes(sh, ow, oh) if isinstance(sh.get("split"), dict) else [(0, 0, ow, oh)]
    for panel, (bx, by, bw, bh) in zip(panels(sh), boxes):
        if panel.get("frame") == "insert":
            zones.append((bx + bw * 0.25, by + bh * 0.15, bx + bw * 0.75, by + bh * 0.95))
            continue
        cx, cy, vw, vh = camera(panel, people, prog, bw < bh * 1.2, t=t, aspect=bw / bh)
        z = bh / vh
        for a in panel.get("actors", []):
            st = actor_state(a, people[a["id"]], t)
            if not st["visible"]:
                continue
            hx, hy = head_at(a, people, t)
            k = SCALE * people[a["id"]].scale
            sx = lambda wx: bx + bw / 2 + (wx - cx) * z
            sy = lambda wy: by + bh / 2 + (wy - cy) * z
            zones.append((sx(hx - 100 * k), sy(hy - 85 * k), sx(hx + 100 * k), sy(hy + 95 * k)))       # face
            if st["holds"]:
                zones.append((sx(hx - 120 * k), sy(hy + 110 * k), sx(hx + 120 * k), sy(hy + 265 * k)))
    return zones


def screen_layout(ow, oh, font, captions, hook):
    """One layout for long-form and Shorts: hook band at the top, caption band at the bottom,
    speech bubbles and text cards in between, so nothing ever overlaps."""
    vertical = ow < oh
    cap_z = type_size(font, round(oh * (0.0415 if vertical else 0.053)))
    cap_bottom = oh * (0.75 if vertical else 0.93)          # a Short keeps clear of the app's buttons
    band_top = cap_bottom - 2 * cap_z * 1.2 if captions else oh - 14
    hook_z = type_size(font, round(oh * 0.046))
    safe_top = (oh * 0.06 + hook_z * 1.3) if hook else 14
    return {"cap_z": cap_z, "cap_bottom": cap_bottom, "band_top": band_top, "safe_top": safe_top,
            "hook_z": hook_z, "gap": oh * 0.02}


def caption_events(lines, part_start, part_end, ow, oh, lay, hide):
    """Burned-in narration captions, a few words at a time, the same look in every format.
    `lines` are (start, end, text) sentences; `hide` are spans where a speech bubble shows the words."""
    events, z = [], lay["cap_z"]
    tags = (f"{{\\an2\\pos({ow / 2:.0f},{lay['cap_bottom']:.0f})\\fs{z}\\bord{max(2, round(z / 11))}"
            f"\\shad{max(1, round(z / 40))}\\1c&H00FFFFFF&\\3c&H00140E0A&\\q0}}")
    for start, end, text in lines:
        words, phrases = text.split(), []
        for word in words:
            if phrases and len(phrases[-1].split()) < 5 and len(phrases[-1]) + len(word) < 30:
                phrases[-1] += " " + word
            else:
                phrases.append(word)
        total, t = sum(len(x) for x in phrases) or 1, start
        for phrase in phrases:
            u = t + (end - start) * len(phrase) / total
            a, b = max(t, part_start), min(u, part_end)
            if b - a > 0.04 and not any(x < b and a < y for x, y in hide):
                events.append(f"Dialogue: 4,{ass_time(a - part_start)},{ass_time(b - part_start)},S,{tags}{phrase}\n")
            t = u
    return events


def balanced_rows(text, per_line):
    """Break text into the fewest lines that fit, with the lines about equally long (no lone last word)."""
    words = text.split()
    count = max(1, math.ceil(letters(text) / per_line))
    while True:
        target, rows = letters(text) / count, []
        for word in words:
            if rows and letters(rows[-1] + " " + word) <= max(target * 1.15, letters(word)) \
                    and letters(rows[-1] + " " + word) <= per_line:
                rows[-1] += " " + word
            else:
                rows.append(word)
        if len(rows) <= count or count >= len(words):
            return rows
        count += 1


def text_events(sh, people, a, b, part_start, ow, oh, font, lay):
    """ASS events for the shot's texts, timed from the start of this rendered part."""
    events, size = [], max(10, round(ow * 0.058 if ow < oh else oh * 0.052))
    safe_top = lay["safe_top"]
    for tx in sh.get("texts", []):
        t0, t1 = tx["_t"] - part_start, tx["_end"] - part_start
        if t1 <= 0:
            continue
        text = str(tx["text"]).replace("\n", " ").replace("{", "(").replace("}", ")")
        card = tx.get("style", "bubble") == "card"
        z = type_size(font, round(size * (CARD_SCALE if card else BUBBLE_SCALE)))
        pad = 0.9 if card else 1.0
        per_line = max(8, int((ow * 0.80 - z * pad) / (z * 0.50)))
        rows = balanced_rows(text, per_line)
        text = "\\N".join(rows)
        width = max(letters(r) for r in rows) * z * 0.50 + z * pad
        height = len(rows) * z * 1.25 + z * (0.5 if card else 0.6)
        pop = f"\\fscx45\\fscy45\\t(0,160,\\fscx106\\fscy106)\\t(160,240,\\fscx100\\fscy100)"
        fade = "\\fad(0,180)"
        style = tx.get("style", "bubble")
        where = tx.get("where", "top")
        if style == "bubble":
            prog = (tx["_t"] - a) / max(0.01, b - a)
            head = screen_head(sh, people, tx["by"], tx["_t"], prog, ow, oh)
            tail_up = False
            if head:
                hx, hy, hair, chin, (bx, by, bw, bh) = head
                w = min(width, bw * 0.92)
                x = min(max(hx, bx + w / 2 + 12), bx + bw - w / 2 - 12)
                floor = min(by + bh - 14, lay["band_top"] - lay["gap"]) - height   # clear of the captions
                gap = oh * 0.04
                y = min(max(hy - gap - height, by + 14, safe_top), floor)
                if y + height + gap * 0.7 > hair and chin + gap <= floor:
                    y, tail_up = chin + gap, True         # it would cover the face: hang it below the chin
                tail_x = min(max(hx, x - w / 2 + 30), x + w / 2 - 30) - x
            else:                                  # speaker off screen: plain bubble at the top
                w, x, y, tail_x = min(width, ow * 0.9), ow / 2, max(oh * 0.06, safe_top), None
            r = min(oh * 0.02, height / 2)
            l, rt, bot = -w / 2, w / 2, height
            shape = f"m {l + r:.0f} 0 "
            if tail_x is not None and tail_up:
                tl = oh * 0.022
                shape += f"l {tail_x - tl / 2:.0f} 0 l {tail_x:.0f} {-tl:.0f} l {tail_x + tl / 2:.0f} 0 "
            shape += (f"l {rt - r:.0f} 0 b {rt:.0f} 0 {rt:.0f} 0 {rt:.0f} {r:.0f} "
                      f"l {rt:.0f} {bot - r:.0f} b {rt:.0f} {bot:.0f} {rt:.0f} {bot:.0f} {rt - r:.0f} {bot:.0f} ")
            if tail_x is not None and not tail_up:
                tl = oh * 0.022
                shape += f"l {tail_x + tl / 2:.0f} {bot:.0f} l {tail_x:.0f} {bot + tl:.0f} l {tail_x - tl / 2:.0f} {bot:.0f} "
            shape += (f"l {l + r:.0f} {bot:.0f} b {l:.0f} {bot:.0f} {l:.0f} {bot:.0f} {l:.0f} {bot - r:.0f} "
                      f"l {l:.0f} {r:.0f} b {l:.0f} 0 {l:.0f} 0 {l + r:.0f} 0")
            org = f"\\org({x:.0f},{y + height:.0f})"
            events.append(f"Dialogue: 2,{ass_time(max(0, t0))},{ass_time(t1)},S,{{\\an7\\pos({x:.0f},{y:.0f}){org}"
                          f"\\bord{max(1, round(oh * 0.0045))}\\shad0\\1c&H00F2F6F8&\\3c&H00181014&{pop}{fade}\\p1}}{shape}\n")
            events.append(f"Dialogue: 3,{ass_time(max(0, t0))},{ass_time(t1)},S,{{\\an5\\pos({x:.0f},{y + height / 2:.0f}){org}"
                          f"\\q2\\bord{max(2, round(z / 11))}\\shad0\\1c&H00FFFFFF&\\3c&H00140E0A&\\fs{z}{pop}{fade}}}{text}\n")
        else:                                      # card: a dark rounded label, for time, place or a key word
            top = max(oh * 0.08, safe_top)
            low = lay["band_top"] - lay["gap"] - height                       # just above the captions
            ys = {"top": top, "center": min(oh * 0.45, low), "bottom": low, "left": top, "right": top}
            xs = {"left": ow * 0.06 + width / 2, "right": ow * 0.94 - width / 2}
            x, y = xs.get(where, ow / 2), ys[where]
            zones = held_zones(sh, people, tx["_t"], (tx["_t"] - a) / max(0.01, b - a), ow, oh)
            def cover(xx, yy):
                return sum(max(0, min(xx + width / 2, z1) - max(xx - width / 2, z0)) *
                           max(0, min(yy + height, zb) - max(yy, za)) for z0, za, z1, zb in zones)
            if cover(x, y):                        # it would hide a face or what someone holds: find a clear spot
                spots = [(ow / 2, ys["top"]), (ow / 2, ys["bottom"]), (xs["left"], ys["left"]),
                         (xs["right"], ys["right"]), (ow / 2, ys["center"])]
                x, y = min(spots, key=lambda q: cover(*q))
            r = min(18, height / 2)
            l, rt, bot = -width / 2, width / 2, height
            shape = (f"m {l + r:.0f} 0 l {rt - r:.0f} 0 b {rt:.0f} 0 {rt:.0f} 0 {rt:.0f} {r:.0f} l {rt:.0f} {bot - r:.0f} "
                     f"b {rt:.0f} {bot:.0f} {rt:.0f} {bot:.0f} {rt - r:.0f} {bot:.0f} l {l + r:.0f} {bot:.0f} "
                     f"b {l:.0f} {bot:.0f} {l:.0f} {bot:.0f} {l:.0f} {bot - r:.0f} l {l:.0f} {r:.0f} b {l:.0f} 0 {l:.0f} 0 {l + r:.0f} 0")
            org = f"\\org({x:.0f},{y + height / 2:.0f})"
            events.append(f"Dialogue: 2,{ass_time(max(0, t0))},{ass_time(t1)},S,{{\\an7\\pos({x:.0f},{y:.0f}){org}"
                          f"\\bord{max(1, round(oh * 0.0037))}\\shad0\\1c&H00281C14&\\1a&H20&\\3c&H0066D1FF&{pop}{fade}\\p1}}{shape}\n")
            events.append(f"Dialogue: 3,{ass_time(max(0, t0))},{ass_time(t1)},S,{{\\an5\\pos({x:.0f},{y + height / 2:.0f}){org}"
                          f"\\q2\\bord0\\shad0\\1c&H00FFFFFF&\\fs{z}{pop}{fade}}}{text}\n")
    return events


def render_part(job):
    """Render the frames of one shot to its own file. Runs in a separate process."""
    sh, prev, cast, hero, a, b, frames, p, out = job
    people = {k: kit.Person(v, seed=i + 1) for i, (k, v) in enumerate(cast.items())}
    w, h, fps = p["w"], p["h"], p["fps"]
    part_start, part_end = p["start"] + frames[0] / fps, p["start"] + frames[1] / fps
    lay = screen_layout(w, h, p["font"], p["captions"], p["hook"])
    overlay = text_events(sh, people, a, b, part_start, w, h, p["font"], lay) if sh.get("texts") else []
    if p["captions"]:
        hide = [(tx["_t"], tx["_end"]) for tx in sh.get("texts", []) if tx.get("style", "bubble") == "bubble"]
        overlay += caption_events(p["lines"], part_start, part_end, w, h, lay, hide)
    if p["hook"]:
        overlay.append(f"Dialogue: 5,{ass_time(0)},{ass_time(part_end - part_start + 1)},S,"
                       f"{{\\an8\\pos({w / 2:.0f},{h * 0.06:.0f})\\fs{lay['hook_z']}\\bord{max(2, lay['hook_z'] // 11)}"
                       f"\\1c&H0066D1FF&\\3c&H00140E0A&}}{p['hook']}\n")
    if overlay:
        ass = out.with_suffix(".ass")
        ass_file(ass, w, h, p["font"], overlay, 60)
    canvas, before = Canvas(w, h), None
    if sh.get("transition") == "dissolve" and prev is not None:
        before = Canvas(w, h)
        before.draw(prev, people, 1.0, a, w, h, hero, vertical=p["vertical"])
    tmp = out.with_name(out.stem + ".tmp.mp4")
    log = out.with_suffix(".log")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
           *(["-vf", f"ass={out.stem}.ass:fontsdir=../fonts"] if overlay else []),
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2", tmp.name]
    with log.open("wb") as err:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=err, stdout=subprocess.DEVNULL, cwd=out.parent)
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
    if overlay:
        out.with_suffix(".ass").unlink(missing_ok=True)
    return None


def code_version():
    here = Path(__file__).parent
    return sha((here / "kit.py").read_text(encoding="utf-8"), (here / "render.py").read_text(encoding="utf-8"))


def video(folder, data, people, spans, timings, out, w, h, fps, vertical=False, start=0.0, end=None, workers=None,
          font="Hind Siliguri", captions=False, hook=None):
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
    copy_fonts(folder / "render_cache")
    version, jobs, parts = code_version(), [], []
    for n, f0, f1 in ranges:
        a, b = spans[n]
        prev = shots[n - 1] if n and shots[n].get("transition") == "dissolve" else None
        t0, t1 = start + f0 / fps, start + f1 / fps
        lines = [(x["start"], x["end"], x["text"]) for x in timings["sentences"]
                 if x["end"] > t0 and x["start"] < t1] if captions else []
        p = {"w": w, "h": h, "fps": fps, "vertical": vertical, "start": start, "total": total,
             "fade_out": end == total and n == len(shots) - 1, "font": font, "captions": captions,
             "hook": hook, "lines": lines}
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


def short(folder, data, people, spans, timings, font, first, last, hook=None, workers=None):
    sent = {s["i"]: s for s in timings["sentences"]}
    if first not in sent or last not in sent or last < first:
        die("sentence numbers out of range")
    start, end = sent[first]["start"], sent[last]["end"] + 0.4
    if end - start > 180:
        die("a Short must be 3 minutes or less")
    video(folder, data, people, spans, timings, folder / f"short_{first}_{last}.mp4", 1080, 1920, 24, True,
          start, end, workers, font, captions=True, hook=hook)


def test_clip(folder, data, people, spans, timings, cfg, first, last, workers=None):
    """A full-quality landscape clip of a few sentences, to check the look without a full render."""
    sent = {s["i"]: s for s in timings["sentences"]}
    if first not in sent or last not in sent or last < first:
        die("sentence numbers out of range")
    video(folder, data, people, spans, timings, folder / f"test_{first}_{last}.mp4", 1920, 1080, cfg["fps"],
          False, sent[first]["start"], sent[last]["end"] + 0.4, workers, cfg["font"],
          captions=cfg.get("captions", True))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    for flag in ("--check", "--preview", "--thumbnails", "--draft"):
        ap.add_argument(flag, action="store_true")
    ap.add_argument("--short", nargs=2, type=int, metavar=("FIRST", "LAST"))
    ap.add_argument("--test", nargs=2, type=int, metavar=("FIRST", "LAST"),
                    help="full-quality landscape test clip of these sentences")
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
    elif args.test:
        test_clip(folder, data, people, spans, timings, cfg, *args.test, args.workers)
    elif args.draft:
        video(folder, data, people, spans, timings, folder / "draft.mp4", 640, 360, 12, workers=args.workers,
              font=cfg["font"], captions=cfg.get("captions", True))
    else:
        video(folder, data, people, spans, timings, folder / "video.mp4", 1920, 1080, cfg["fps"],
              workers=args.workers, font=cfg["font"], captions=cfg.get("captions", True))


if __name__ == "__main__":
    main()
