# Bengali audio story: sound and video pipeline

Everything runs from this folder. Originals never change: `voice.wav` and `script.txt` are read-only.

## One-time setup
```bash
python3 -m venv .venv
. .venv/bin/activate
pip install numpy scipy faster-whisper opencv-python-headless pillow
```
You also need ffmpeg and ffprobe, plus Node with Playwright and Chromium for text and SVG rendering.
Node scripts are run with `NODE_PATH` pointing at the global Playwright install (here `/opt/node-tools/node_modules`).

## Audio
| Step | Command | Output |
|---|---|---|
| 1 Timing | `python transcribe.py` then `python align.py` | `build/whisper_raw.json` (cached), `transcript.json` with sentence and word timings and flags. Hand fixes go in `alignment_overrides.json` |
| 3 Cues | edit `cue_sheet.json` (keep `cue_sheet_vN.json` copies) | |
| 4 Sounds | `python sounds/synth.py` | `sounds/generated/*.wav` (2 variants each, -23 LUFS, cached). `--force <key>` regenerates one sound |
| | add real recordings as `sounds/library/<cue_id>.wav` | they override the cue's selection automatically (see `needs_real_sound.md`) |
| | `selections.json` | `"a"`/`"b"` per cue, `{"file": "..."}`, or `null` for silent |
| 5 Test | `python mix.py --range 205 295` | `build/test_mix_205-295.wav/.mp3` |
| 6 Full | `python mix.py` | `final/story_final.wav` (48 kHz, 24-bit), `.mp3` (192k), `final/stems/{voice,ambience,sfx,music}.wav`, `final/mix_report.json` |

Master: -16 LUFS integrated, true peak below -1 dBTP. Music ducks 7 dB and ambience 3 dB under the voice. The timeline is identical to `voice.wav`.

## Video
| Step | Command | Output |
|---|---|---|
| Captions | `python captions/make_captions.py` (rebuilds from the transcript) then `node captions/render_captions.cjs --size 52` | `captions/captions.json`, `captions.srt`, `captions/clips/*.mov` (cached by hash), `captions/png/` |
| Assets | `cd assets && python figures.py && python objects.py` | `assets/characters/*.svg`, `assets/objects/*.svg` |
| Style test | `python tools/style_test.py` | `build/style_test/` |
| Preview a scene | `python tools/preview.py <recipe>` | `build/prev_<recipe>.png` |

Later steps (shot list, layers, full render) add their commands here as they are built. Progress and decisions are tracked in `progress.json`.
