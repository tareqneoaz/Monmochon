# Production and Render Check

This reference governs the transition from an approved Monmochon script to a finished video. It complements, but does not replace, the story, language, packaging and sensitivity references.

## 1. Production entry conditions

Production is normally provisional until:
- the G3 script gate is passed;
- title and thumbnail direction are approved;
- the final narration copy matches the master script;
- unresolved factual, rights, safety and originality issues are identified.

Do not let a production convenience silently rewrite an approved story.

## 2. Voice and audio

Read `audio-engineering-and-sound-design.md` for the complete recording, editing, processing, sound design, mixing, mastering and QA method. This section is the production entry checklist.

Before generating or recording the full narration:
- test a representative opening paragraph and one emotionally demanding passage;
- verify pronunciation of names and regional terms;
- choose a consistent narrator register and pace;
- listen for unnatural emphasis, robotic pauses, clipped words and inconsistent character voices;
- assess the source and recording environment before selecting processing;
- preserve a raw source copy and use non-destructive edits;
- plan dialogue cleanup, EQ, de-essing, compression and automation conservatively;
- create a narration-first music/SFX mix with scene-by-scene cue sheet;
- select and document a configurable loudness/true-peak target;
- perform headphone, phone-speaker, ordinary-speaker and full-playback checks where possible.

Record actual voiceover duration. Retiming must follow the real audio, not a generic words-per-minute assumption. Do not claim processing or inspection unless a suitable tool actually performed it.

## 3. Scene plan

Create one row per scene:

| Field | Required detail |
|---|---|
| Scene ID | Stable unique ID |
| Start / end | Based on final audio |
| Narration | Exact synchronized line or range |
| Dramatic function | What changes in this scene |
| Emotional intention | What the audience should feel or reconsider |
| Visual | Specific action, subject and setting |
| Framing | Wide / medium / close / insert / POV / other |
| Movement | Camera or subject movement; static when intentional |
| On-screen text | Exact wording, or none |
| Sound | Dialogue, ambience, SFX, music cue |
| Assets | Source, local name, licence and credit |
| Continuity | Character, costume, prop, location and time-of-day constraints |

Each scene must serve story, clarity, atmosphere or transition. Avoid generic visual filler. If an image is AI-generated, preserve character, age, clothing, location and prop continuity unless the story calls for a change.

## 4. Asset and rights register

Track every image, video clip, music track, sound effect, font and other third-party asset:
- asset ID and scene IDs;
- source/provider and URL;
- creator/rightsholder where known;
- licence and permitted use;
- attribution/credit wording;
- local filename;
- proof or note supporting the rights status.

Unknown rights status is unresolved, not cleared. Do not use a “free” label without checking the actual licence and its commercial/YouTube terms.

## 5. Editing and subtitle rules

- Keep the visual on the same dramatic beat as the narration.
- Avoid excessive scene changes that make emotional moments feel rushed.
- Do not use text overlays to repeat every spoken sentence.
- Keep on-screen text readable on a phone and inside platform-safe areas.
- Check Bengali spelling, punctuation, line breaks and subtitle timing.
- Export a separate subtitle file when the workflow supports it; do not rely only on burned-in captions.
- Use consistent names, dates, props, clothing and locations across scenes.
- End deliberately; do not cut the final emotional beat or leave accidental dead air.

## 6. Three-pass render inspection

### Pass A — Visual inspection
Inspect the opening, every scene transition, representative frames throughout, and the ending.
- title/thumbnail promise is represented accurately;
- characters and locations remain consistent;
- visual actions match narration;
- no malformed hands/faces/text, accidental logos, watermarks or unexplained objects;
- no text is clipped or too small for mobile;
- no continuity error changes the meaning of a scene;
- no visual implies a factual claim the story does not support.

### Pass B — Full playback and audio
Watch/listen to the full render.
- narration is intelligible, complete and correctly pronounced;
- pacing and pauses support the emotional arc;
- music/SFX do not mask speech or manipulate every beat;
- no clipping, distortion, pumping, harsh sibilance, clicks, hum or denoise artifacts;
- loudness and true peak are measured when a meter is available and reported with values;
- channel balance, mono compatibility and audio/video sync are checked;
- audio transitions are clean;
- no black frames, flicker, freeze, abrupt cuts or unintended silence;
- subtitles match the actual narration and are timed correctly;
- the climax and ending receive the time they need.

If playback is unavailable, mark these items `not checked`. Do not infer success from still frames.

### Pass C — File and delivery
Inspect metadata with an available media tool where possible:
- resolution, aspect ratio, frame rate and duration;
- audio stream exists and is in the intended format, sample rate and channel layout;
- subtitle file exists, opens and fits the video duration;
- export has no corruption or truncated ending;
- file size and format suit the intended upload workflow.

## 7. Verdict

Every item receives one universal status:
- `passed (checked)` — directly inspected or measured with an available tool;
- `passed (reported by user)` — reported by the user/operator but not independently verified;
- `failed`;
- `not checked`.

For each item, record `checked_by`, `method/tool`, `measured_value` where relevant, and timestamp/evidence for failures. Match the audio report's taxonomy exactly. A video is **READY** only when critical visual, audio, technical, rights and story-promise checks pass. Otherwise return a short prioritized fix list. Never call a partially inspected render fully checked.
