# Video Rendering (bundled code-drawn renderer)

This is the hands-on companion to `visual-style-and-animation-system.md` (the visual bible) and `production-and-render-check.md` (scene records and the CHECK passes). Read all three before RENDER.

The bundled renderer (`scripts/render.py` with the drawing kit `scripts/kit.py`) draws every frame in code with Skia and encodes with ffmpeg. Its look: flat 2D vector shapes with clean dark outlines, adult near-natural proportions, one motivated warm light against cool shadows, a muted navy/charcoal/slate/beige/amber palette, and **red only on the Hero Prop**. The pictures serve the narration: the listener should see who, where and what changed.

## 0. Where it stands against the visual bible

| Visual bible item | Bundled renderer |
|---|---|
| Adult proportions, restrained palette, motivated light, atmosphere | Yes |
| Reusable characters with fixed look per video, expression library, inserts, camera moves | Yes (cast block, 10 faces, 9 arm poses, 5 frames, 5 camera moves) |
| Blinking, breathing, head turns, eye-lines, gestures, walking | Yes |
| Clean moderately weighted outlines | Yes: a dark outline around every character and prop (`style` block, section 4a) |
| Lip movement for dialogue | Simple open-close mouth on spoken lines (`talk`, or a speech bubble); not phoneme-accurate lip-sync |
| Side views, turning around, sitting down/standing up inside a shot, two people touching | **No**: cut to a new shot instead |
| Sets | 11 (dining, room, bedroom, kitchen, courtyard, street, rooftop, hospital, office, tea_stall, plain) |

Tell the user about the remaining gaps that matter for a given story. A story that needs something missing can extend the kit (section 7). The Remotion + React + SVG path in the visual bible remains the route to a fuller system; the bundled renderer is the working default.

## 1. Preconditions

- Python 3.10+, ffmpeg/ffprobe with libass, `numpy`, `skia-python` (`setup_check.py` reports them) and the channel workspace from `voice-and-sound-production.md`.
- `timings.json` from VOICE (the narration is the master timeline) and, for the final render, `final_audio.wav` from MIX. Without the mix the renderer uses `voice.wav` and says so.
- G3 and the packaging lock are passed, or the user explicitly asked for a provisional render.
- Run scripts as `python "<this skill's folder>/scripts/render.py" <video folder> ...`.

## 2. What you write: `shots.json`

```json
{
 "cast": {
  "mitu": {"type": "woman", "age": "young", "hair": "bun", "outfit": "kameez", "color": "#3d5a63"},
  "abba": {"type": "man", "age": "elder", "hair": "short", "beard": "full", "outfit": "panjabi", "color": "#a9b4c2"}
 },
 "hero_prop": "envelope",
 "shots": [
  {"from": 1, "to": 1, "set": "dining", "light": "lamp", "frame": "wide", "camera": "push_in",
   "actors": [{"id": "mitu", "x": 0.47, "pose": "sit", "face": "sad", "holds": "envelope", "tilt": 4},
              {"id": "abba", "x": 0.80, "face": "worried"}]},
  {"from": 2, "to": 3, "frame": "insert", "light": "lamp", "prop": "envelope"}
 ],
 "thumbnails": [
  {"set": "dining", "light": "lamp", "frame": "close",
   "actors": [{"id": "mitu", "x": 0.47, "pose": "sit", "face": "shocked", "holds": "envelope", "arms": "show"}],
   "text": {"headline": "খুলো না", "side": "left"}}
 ]
}
```

`from`/`to` are sentence numbers from `sentences.txt`. Shots follow each other without gaps and together cover every sentence in `timings.json`. The `cast` block is the project's model sheet: record it in the visual bible and keep it fixed for the video. A 25–35-minute episode needs roughly 200–350 shots: write them scene by scene from the approved scene records (a small script that builds the JSON is fine) and run `--check` as you go.

## 3. Vocabulary

| Field | Values |
|---|---|
| cast `type` | man, woman, boy, girl (`age`: "elder" greys and ages) |
| cast `hair` | short, side, bald, bun, long, hijab, ghomta |
| cast `outfit` | shirt, tshirt, fotua, panjabi, lungi, kameez, saree |
| cast extras | `beard` (none, stubble, mustache, full), `glasses`, `color`, `color2`, `cover` (hijab/ghomta colour), `skin`, `hair_color`, `legs` |
| `set` | dining, room, bedroom, kitchen, courtyard, street, rooftop, hospital, office, tea_stall, plain |
| `light` | lamp (night, warm), bulb (hard night: confrontation), blue (entrapment, rain, hospital), warm (memory, tenderness), dawn (aftermath), day |
| `frame` | wide, medium, close, two, insert (a prop in two hands; set `prop`) |
| `camera` | push_in (default), pull_out, pan_left, pan_right, still |
| actor `face` | neutral, sad, worried, angry, shocked, crying, smile, eyes_closed, suspicious, tired |
| actor `arms` | down, hold, show, face, folded, point, reach, chest, phone |
| actor other | `x` (0–1 across the picture), `pose` (stand, sit), `holds` (a prop), `look` (-1 to 1), `turn` (head turned, -1 to 1), `tilt` (degrees), `facing` (1 right, -1 left), `hidden` (not there yet), `front` (draw in front of a table or counter) |
| props | envelope, letter, deed, phone, photo, cup, bag, suitcase, key, money, medicine, bangles, box, lamp, notebook, food_plate |
| loose props | `"props": [{"type": "cup", "x": 0.6, "y": 0.72, "size": 1}]` |
| `fx` | rain, dust, flicker, shake |
| `transition` | cut (default), dissolve (time passes), fade |

`dining`, `office` and `tea_stall` have a table or counter in front: seat people with `x` between 0.3 and 0.7. Elsewhere seat people on the bed (`bedroom`, x about 0.72) or the bench (`hospital`, x 0.35–0.65).

Map the visual bible's colour rules to `light`: warm memory → `warm`; neutral everyday → `day` or `lamp`; cool isolation → `blue`; restrained contrast for tension → `bulb`; aftermath → `dawn`. Do not make every scene dark.

## 4. Movement inside a shot

Add `changes` to an actor or a shot. Each has a time, `"on": 14` (when sentence 14 starts) or `"at": 1.5` (seconds into the shot), optionally `delay` and `over` (how long the movement takes).

| What moves | Write |
|---|---|
| expression | actor: `{"on": 14, "face": "shocked"}` |
| head turn | actor: `{"on": 14, "turn": 0.8, "look": 0.8}` (negative = left, 0 = front) |
| hands | actor: `{"at": 1.0, "arms": "show"}` |
| picking something up | shot `"props": [{"type": "envelope", "x": 0.57, "y": 0.735, "pickup": true}]`; actor: `{"at": 0.4, "arms": "reach"}`, then `{"at": 1.2, "holds": "envelope", "arms": "show"}` |
| object rising into view | insert shot: `"changes": [{"at": 0.3, "lift": true}]` |
| walking | actor (standing): `{"at": 0.5, "walk_to": 0.5}` |
| door | sets `room` and `courtyard`: shot `"door": "closed"`, then `"changes": [{"at": 0.5, "door": "open"}]` |
| someone entering | `"hidden": true` at `x` 0.83, door opens, `{"at": 1.4, "show": true}`, then `walk_to` |

```json
{"from": 14, "to": 15, "set": "room", "frame": "wide", "camera": "still", "door": "closed",
 "changes": [{"on": 14, "door": "open"}],
 "actors": [
  {"id": "abba", "x": 0.83, "hidden": true, "face": "worried",
   "changes": [{"on": 14, "delay": 0.9, "show": true}, {"on": 14, "delay": 1.4, "walk_to": 0.5}]},
  {"id": "mitu", "x": 0.2, "changes": [{"on": 15, "turn": 0.7, "face": "shocked"}]}
 ]}
```

Use movement where it tells the story: in most shots of the first 30 seconds, and at the clue, the reveal and the climax; elsewhere about one shot in three. One main movement at a time, then let it rest. Use `"camera": "still"` or a slow push when a person or hand moves. This is the visual bible's "restrained, purposeful motion".

## 4a. Outlines, text, talking and split screen

These are borrowed as general techniques from clean 2D story Shorts the channel admires, kept inside the mature Monmochon look (muted palette, adult proportions, no emoji, comic signs or parody overlays).

**Outlines.** On by default. Set once per video at the top of `shots.json`:
```json
"style": {"outline": 3.5, "outline_color": "#141018"}
```
`outline` is in picture units (the picture is 1920 wide; the line grows with close framing): 2.5 is fine, 3.5 the default, 5 bold, 0 switches it off. Backgrounds and furniture stay unlined so people and props stand out.

**Texts: pop-in speech bubbles and text cards.** Add `texts` to a shot:
```json
"texts": [
 {"on": 14, "text": "আপনার হাতে ওটা কী?", "by": "judge"},
 {"on": 21, "text": "তিন মাস আগে", "style": "card", "where": "top", "for": 2.5}
]
```
- `style`: `bubble` (default; a compact light rounded bubble with a tail above the speaker `by`, who must be in the shot; its words are white with a dark outline, like the captions, and its lines are balanced so no word is left alone) or `card` (a small dark label with an amber edge, about two-thirds the size of a bubble, for a time jump, a place, or one key word). `where` for cards: top, center, bottom, left, right. A card never hides a face or what someone is holding (the Hero Prop above all): if its spot would, it moves to the clearest of the other spots on its own.
- Timing: `on` (sentence it appears with) or `at` (seconds into the shot), optional `delay`; it stays until the end of sentence `until` (default: the `on` sentence) or for `for` seconds, never past the end of the shot. Each pops in with a short scale bounce and fades out.
- Keep text short (the checker refuses more than about 70 characters): a quoted line the narrator speaks, or a label. Bubble words must match what is heard, and never add information the narration does not give. Use them for the key lines of dialogue and turning points, not on every shot: narration stays the main voice.
- Text is burned in during the video render. It is **not** drawn on the `--preview` sheet; check it with `--test` or `--draft`.

**Captions and screen layout (same in long-form and Shorts).** Narration captions are burned in a few words at a time, in the same font, white with a dark edge, in both formats (`"captions": false` in the workspace `config.json` turns them off for long-form; Shorts always have them). Every frame is laid out in fixed bands so nothing overlaps: the Short's hook at the top, captions in a band at the bottom (higher in a Short, clear of the app's buttons), and bubbles and cards in between: a `bottom` card sits just above the captions, and a bubble never drops into the caption band. While a speech bubble shows a line, captions pause, so the same words are not on screen twice. `captions.srt` is still written for YouTube's own subtitle track.

**Talking.** A speaker with a speech bubble moves their mouth for as long as the bubble shows (`"talk": false` in the text turns that off, for a remembered or unspoken line). For dialogue without a bubble, list the sentences on the actor: `"talk": [14, 15]`. Only use it where the character really speaks: narration over a person does not move their mouth.

**Split screen.** Show two places at once (a phone call, two people apart at the same moment):
```json
{"from": 30, "to": 32, "set": "room", "light": "lamp", "frame": "medium",
 "actors": [{"id": "mitu", "x": 0.5, "arms": "phone", "face": "worried"}],
 "split": {"with": {"set": "office", "light": "bulb", "frame": "medium",
                    "actors": [{"id": "abba", "x": 0.5, "arms": "phone", "talk": [31]}]}}}
```
Landscape video sits the two side by side, a vertical Short stacks them (`"dir": "side"` or `"stack"` to force it). The second picture takes the same fields as a shot (its own set, light, frame, actors, changes, props) but no texts or split of its own; bubbles can point to a speaker in either half.

## 5. Directing

- **First 30 seconds:** open inside the incident, a new shot every 3–6 seconds, show the Hero Prop early. This is where viewers leave.
- Afterwards 5–12 seconds a shot (`--check` notes shots that hold too long). Something visible changes with the story: framing, face, light or place.
- Rhythm: wide to establish, medium for dialogue, close for the moment a feeling lands, insert for a clue. Not the same set and frame three times in a row.
- Cast looks are fixed for the whole video. A flashback uses `light: "warm"`.
- Reveal: go close, `still`, let the face change. Climax: shorter shots, `bulb` light.
- CTA lines: a quiet shot, nothing new to follow.
- Bubbles and cards: a handful per episode at the lines that matter (the hook question, the accusation, the reveal line, a time jump). Too many turn a story into a comic strip and pull eyes off faces.
- Vary the opening shot, sets and thumbnail layout from video to video, so the channel does not look mass-produced from one template.

## 6. RENDER — run it

1. `render.py <video folder> --check` validates the shot list against `timings.json` and prints pacing notes.
2. `--preview` writes (pictures only, no texts) `preview_01.png`, `preview_02.png` and so on (a shot with movement shows a before and an after picture). **Look at every page** and fix what reads wrong: wrong face, people overlapping, a hidden prop, a floating person, a palette that contradicts the beat. Then show it to the user and stop for approval: this is the visual lock for the episode.
3. For testing, render only a few sentences: `--test FIRST LAST` makes a full-quality landscape clip (`test_FIRST_LAST.mp4`) and `--short FIRST LAST` the vertical version, each in under a minute for a short stretch. Never render a whole episode just to check a look. `--draft` (640×360, 12 fps) checks the movement of the whole episode quickly, then no flag for `video.mp4` (1920×1080, `fps` from config, default 24). A full episode can take an hour or more, longer than a normal command may run: **start it in the background** and check on it. If it stops, run it again; finished shots are kept in `render_cache/`, and after a correction only changed shots are rendered again. `--workers N` limits processor use.
4. Do not report it done until the file exists. Then run the CHECK passes from `production-and-render-check.md`; at minimum extract frames from the opening, the reveal and the end (`ffmpeg -ss 5 -i video.mp4 -frames:v 1 check.png`), look at them, and confirm with ffprobe that resolution, frame rate, duration and the audio stream match the plan. Playback with sound is **not checked** until the user watches it.

### Thumbnails
Write two or three entries in the `thumbnails` list (same vocabulary plus `"text": {"headline": "...", "side": "left"}`), each paired with a title direction from the packaging lock, then `render.py <video folder> --thumbnails` for `thumbnail_A.png`, `_B`, `_C` (1280×720). Look at each at phone size: face bright, conflict clear, Bengali words joined and readable. Text follows `packaging.md`: short, concrete, complementary to the title, never a promise the story does not keep.

### Shorts
`render.py <video folder> --short FIRST LAST --hook "৩–৫টি শব্দ"` (sentence numbers) makes a vertical 1080×1920 clip from that stretch of the episode, with the same captions, bubbles and cards as the long-form video and the hook at the top. The stretch must work on its own and preserve the story's truth (section 13 of SKILL.md). A standalone Short with its own script needs its own video folder and voice. Look at a frame before handing it over.

## 7. Extending the kit

If a story needs a place, prop or pose that is missing, add one small drawing function to `scripts/kit.py` in the same style and register its name (`SETS` or `PROPS` in `kit.py`, `ARMS` in `render.py`). Test it with `--preview`, tell the user what you added, and record it in the visual bible so later episodes reuse it rather than redraw it. Changing the drawing code invalidates cached shots, which are then rendered again.

## 8. Files in a video folder

```
shots.json  preview_NN.png  test_FIRST_LAST.mp4  draft.mp4  render_cache/  video.mp4
thumbnail_A.png  thumbnail_B.png  thumbnail_C.png  short_FIRST_LAST.mp4
```
