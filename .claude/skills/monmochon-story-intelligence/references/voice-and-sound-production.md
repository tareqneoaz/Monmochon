# Voice and Sound Production (ElevenLabs toolchain)

This is the hands-on companion to `audio-engineering-and-sound-design.md`. That reference sets the standards (narration first, loudness, QA statuses); this one says how to make the files with the bundled scripts. Read both before VOICE, SOUND or MIX.

Priorities, in this order: every word is easy to understand, including on a phone speaker; the sound belongs to this story and no other; it keeps the listener leaning in without telling them what to feel; it is comfortable from start to end. Complexity is not quality. Silence is a design choice.

## 0. Where this runs and when

- The scripts need a machine with Python 3.10+, ffmpeg/ffprobe (with libass for Bangla captions), `numpy`, `skia-python`, local files and network access to `api.elevenlabs.io`. That is normally Claude Code on the user's own computer. If commands or ElevenLabs cannot be reached where you are, deliver the plans (voice direction, `tags.json`, `sound_plan.json`) and say plainly that generation needs that machine. Never claim a file was generated without checking that it exists.
- Paid generation starts only after **G3 (script approved)** and the **packaging lock**, unless the user explicitly asks to go earlier. An audition of voices is the exception: it is cheap and may run once a draft script exists.
- Run every script as `python "<this skill's folder>/scripts/NAME.py" ...`.

## 1. First run (once per computer)

1. `setup_check.py` lists what is missing (Python, ffmpeg with libass, numpy, skia-python). Show the fixes and install only after the user agrees.
2. Ask where the channel workspace should live, then `setup_check.py --init <folder>`. It creates `config.json`, `.env`, `pronunciation.json`, `archive.txt`, `performance.csv`, `notes.md`, `library/` and `videos/`, and never overwrites existing files. It sits beside `monmochon-data/` (editorial state); keep both in the same project folder.
3. The **user** creates an ElevenLabs API key and types it into the workspace `.env` file (`ELEVENLABS_API_KEY=...`). If they restrict the key, it needs Text to Speech, Text to Dialogue, Sound Effects, Music, and read access to Voices and User. Never ask for the key in chat, never open, print, log, copy or commit `.env`.
4. `setup_check.py --font-test <folder>`; the user confirms `font_test.png` shows joined Bangla letters correctly (Hind Siliguri is bundled; on Windows `"font": "Nirmala UI"` is the fallback).
5. In ElevenLabs billing, usage beyond the plan and automatic top-up should be off.
6. Choose the narrator voice (section 3).

## 2. Money rules

- Every script that spends credits first runs **without** `--yes`: it shows the plan, balance and upper estimate, then stops. Show the user that figure and wait for a clear yes before adding `--yes`.
- The free plan has no commercial licence; the scripts refuse it.
- Never switch on usage-based billing or automatic top-up, never change `per_video_credit_cap` without the user's yes, never buy anything. No other paid API, model or credit-using tool without a clear yes.
- Credits are roughly one per character of narration sent. A 25–35-minute Bangla script (about 3,000–4,500 words, about 18,000–27,000 characters) costs roughly that much for voice, plus about 4,000–7,000 for its own sounds and score. These are planning estimates; the dry run shows the real figure. The default per-video cap is 30,000, which a long episode with retakes can reach: ask before raising it.
- Already generated parts and sounds are cached and cost nothing again. Do not delete `voice/`, `sounds/` or `library/`. Spending is recorded in the workspace `usage.csv`.

## 3. Choosing the channel voice (once)

1. In the ElevenLabs website the user adds a few Bengali voices from the Voice Library to their own voices. `voice.py --voices <workspace>` lists them (free). Bangla needs the `eleven_v4` or `eleven_v3` model; v4 is the default.
2. Match the narrator of the script (gender, age, register). Monmochon's narration is restrained and intimate, not theatrical.
3. Audition 2–3 voices on the real opening lines: `voice.py <video folder> --audition ID1,ID2` (dry run), then `--yes`.
4. The user listens and chooses. Put the ID in the workspace `config.json` as `voice_id`. A one-off voice for a different narrator goes in the video folder's `video.json`: `{"voice_id": "..."}`.

Keep one or two narrator voices for the channel so viewers recognise it. A library voice or the user's own voice is fine; never imitate a real person.

## 4. VOICE — narration

Put the approved narration-only copy in `videos/NNN-short-name/script.txt` (one paragraph per line or blank-line separated; no scene headings, no stage directions). Keep it synchronized with the master script.

1. `voice.py <video folder> --list` (free) numbers every sentence into `sentences.txt`, with times once the voice exists. These numbers drive `tags.json`, the sound plan, the shot list and Shorts. Run it again after any script edit, because numbers shift.
2. `pronunciation.json` (workspace): `{"written word": "how to spell it for the voice"}`. It changes only what the voice receives, never the script or captions. Add a word only after the user hears it wrong; difficult conjuncts and names from the pronunciation notes are the usual trouble.
3. `tags.json` (video folder): `{"12": "[whispers]"}` puts a delivery tag before sentence 12. At most 6–8 per episode, only where a human narrator would really change delivery. Tags are not reliable for every Bangla voice: listen, and remove any that is read aloud.
4. `voice.py <video folder>` (dry run), then `--yes` after approval. It writes `voice.wav`, `timings.json` (start and end of every sentence from the engine's character timings) and `captions.srt`, and reports duration and pace against `target_minutes` in config (default 25–35).
5. The user listens to the whole voice. A wrong word: fix `pronunciation.json` and run again; only the parts holding that word are regenerated. Right words but bad acting or a glitch: `--retake N` redoes just the part with sentence N; the previous take is kept as `.previous.mp3`.

If pace or length is off, say so and adjust the next script; never speed up or stretch the narration. On the first episode, have the user confirm that `captions.srt` stays in step with the voice: pictures and sound follow the same timings.

**If ElevenLabs refuses a request**, show the exact message and do not retry blindly. Model names and endpoints change: check the current ElevenLabs documentation, then propose the change to `config.json` (`tts_model`, `tts_endpoint` as `dialogue` or `speech`, `sfx_model`, `music_model`) and wait for a yes.

## 5. SOUND — this episode's own sound design

Each episode gets its own sound, built from its own story. Never start from the last episode's plan.

**Look back.** `sound.py <video folder> --history` shows what recent episodes used. Choose differently.

**Find this story's sound** in the approved script before listing any cue:
- **Signature sound:** one real sound tied to the hero object or the wound of the story (the paper of an unsent letter, one glass bangle on a table, a tin box lid). The listener should come to dread or ache for it.
- **Places:** two or three, each with one telling detail (a ceiling fan that ticks, rain on a tin roof next door, a tube-well outside).
- **Music:** one to three instruments chosen for this story's person and setting, the lead first, and different from the last two episodes. Directions, not a rotation: bansuri, esraj, dotara, sarod, felt piano, nylon-string guitar, harmonium drone, tanpura drone, cello, marimba, music box. One tempo and one key for the whole episode.

**Map the sound onto the story** so something in the ear changes when the story turns:

| Moment | What the sound does |
|---|---|
| Hook (first 30s) | First line clean. The signature sound lands in the gap after the first or second line, unexplained |
| Setup | One place bed. Little or no music |
| First doubt | The theme appears as a few notes |
| Rising | Theme grows slightly; the bed changes with the place; the signature sound returns |
| Just before the reveal | Everything stops dead (`"fade_out": 0.05`), or thins to one drone |
| Reveal | The voice alone. No hit, no sting |
| Aftermath | The signature sound returns changed (`"treatment": "distant"` or `"memory"`) |
| Last line | The theme's first notes again, unfinished, then room for silence |

For a 25–35-minute story, change something about every 45–75 seconds (the script notes any longer stretch with no change) and give every 2–4-minute turn in the retention map an audible change. A change with no story reason is noise: move it or drop it.

Budget per episode (scale with runtime): 2–4 ambience beds, 15–30 effects (the signature sound 3–6 times), 5–10 music entries covering less than half the episode, several stretches of deliberate silence, never more than two effects at once. CTA lines get no effects and no music. No generic horror effects (the stories are psychological), no religious or culturally specific sound without a reason in the story.

**Writing prompts.** Describe the thing, the material, the room and the distance: "one glass bangle set down on a wooden table, close, dry, single soft ring". Never "suspense sound" or "sad music": those give the stock sound this channel avoids (the script flags such words). Ambience prompts ask for a steady bed with no sudden events, because the clip loops.

**Write `sound_plan.json`** in the video folder:

```json
{
 "identity": {"idea": "a letter nobody sent: paper, a ticking fan, a lone esraj",
              "palette": ["solo esraj", "low tanpura drone"], "tempo": "very slow, 55 BPM", "key": "D minor"},
 "motif": "letter_paper",
 "reveal": 142,
 "ambience": [{"name": "flat_night_fan", "prompt": "small Dhaka flat late at night, ceiling fan with a faint regular tick, very distant traffic, steady",
               "from": 1, "to": 38, "seconds": 28, "why": "her room, where she cannot sleep"}],
 "effects":  [{"name": "letter_paper", "prompt": "old folded paper opened slowly, close to the ear, dry, quiet room",
               "at": 1, "where": "end", "seconds": 2.5, "why": "the unsent letter"},
              {"name": "letter_paper", "at": 88, "where": "end", "why": "she opens it again, to check the date"},
              {"name": "letter_paper", "at": 150, "where": "end", "treatment": "distant", "why": "she now knows who wrote it"}],
 "music":    [{"name": "first_doubt", "from": 24, "to": 31, "style": "a single questioning phrase of the theme, long gaps", "why": "the date does not match"},
              {"name": "closing_in", "from": 120, "to": 139, "style": "same theme, closer notes, drone slowly swelling, stops without resolving", "why": "she is about to find out", "fade_out": 0.05},
              {"name": "after", "from": 160, "to": 171, "style": "the first phrase again, slower, one note left hanging", "why": "what she cannot take back"}]
}
```

- `from`, `to`, `at`, `reveal` are sentence numbers. `where` is `start`, `end` or `before`; `offset` (seconds) nudges it.
- All music entries are composed together as **one score** with the same instruments, tempo and key, each section timed to its moment. `style` says only how the theme behaves there. Each entry stays under 120 seconds and the whole score under 600 seconds.
- A repeated sound uses the same `name`; only its first cue needs `prompt` and `seconds`.
- `treatment` (`distant`, `muffled`, `memory`) changes a returning sound. `under_voice_db` sets how far under the voice a cue sits (defaults: ambience 24, effects 10, music 18; the mix never lets a cue closer than 20 / 4 / 15).
- `"reuse": true` takes a sound from, or saves it to, the shared `library/`. Only for plain actions nobody would recognise twice (a door latch, footsteps) or a file the user owns with its licence in `library/licenses.txt`; never for the signature sound, never a file with unknown licence.

**Approve and generate.** Show the user a short sound map (time, what happens, what is heard, why) and the cost from `sound.py <video folder>`. The script stops on a plan that reuses the lead instrument of the last two episodes, copies an earlier prompt word for word, or has no signature sound returning at least three times, and prints notes about dead stretches or music covering the reveal: fix them or state why not. After the yes: `--yes`. A disliked sound: `--redo NAME`, or `--redo score` for the music (dry run until `--yes`). Every generated file is recorded in `library/licenses.txt`; copy those lines into the asset register.

## 6. MIX

1. Test the hardest section first, usually the reveal: `mix.py <video folder> --from 480 --to 535` (seconds from `timings.json`). Give the user `test_mix.mp3` and three things to listen for, on earphones and on a phone speaker: is every word clear, does the drop before the reveal land, do the music sections sound like one piece. Stop for their notes.
2. Then `mix.py <video folder>` for `final_audio.wav`: about −14 LUFS integrated, peak at or below −1 dB, the same length as the voice. The voice is never cut, stretched or processed apart from overall gain; music is ducked under it with a sidechain compressor; a limiter catches peaks. `mix_report.json` records every cue with its time and level, plus the measured loudness.

Report the mix with the universal statuses from `audio-engineering-and-sound-design.md`: loudness and peak are **passed (checked)** only from `mix_report.json`; intelligibility, balance and tone are **passed (reported by user)** after they listen, otherwise **not checked**. You cannot hear audio: never say it sounds good.

## 7. Files in a video folder

```
script.txt  sentences.txt  tags.json  video.json(optional)  voice.wav  voice/  timings.json  captions.srt
sound_plan.json  sounds/  test_mix.mp3  final_audio.wav  mix_report.json
```

Approval of one step is not approval of the next. If the script changes after the voice was made, the scripts stop and say so: make the voice again (only changed parts are paid for), then re-mix and re-render.
