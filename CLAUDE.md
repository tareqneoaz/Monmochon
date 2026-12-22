# Monmochon (মনমোচন): standing instructions

These apply in every chat, to every episode.

- **Sound engineering is the key of this channel.** Never deliver a flat or barely audible mix. Build rooms, stereo, layered effects, pauses and music that breathes with the voice, using `tools/soundstage.py` and a `sound_mix.py` in the episode folder (example: `videos/001-chhoyta-shari/sound_mix.py`).
- **The voiceover must stay clean and clear** under all effects and music. Read the mixer's report: voice at least 15 dB over the background while speaking, every effect audible, none landing on speech.
- Never cut an effect to fit a pause: line up its real start and add air after the sentence.
- Use the `monmochon-engine` skill for the whole pipeline. Mix before rendering, because pauses change the timings.
- Audio can only be measured here, not heard. Say so, and ask how it sounds on earphones and on a phone speaker.
- ElevenLabs credits: show the cost and get a yes before every generation.
- This GitHub repository is public: tell the owner before unpublished material goes into it.

Tools: `tools/align.py` (times an uploaded voice against the script, free), `tools/soundstage.py` (mix), `tools/render_ep.py` (engine renderer plus extra drawings).
- **Check every generated score before mixing it**: `note_starts` and `on_phone` in `tools/soundstage.py`. The first score of episode 001 (December 2026) was 90% bass below 150 Hz with no real notes, so the owner heard no music. In prompts ask for middle-register melody instruments and "no bass, no drone"; never use a low drone as the main layer.
- **Approved sound (owner, December 2026):** the Shorts of episode 001, `videos/001-chhoyta-shari/shorts.py`. Start from those levels: guitar, piano and light strings, about 12 dB below speech while speaking, voice at least 17 dB clear in every sentence.
- **Shorts get their own mix**, never a cut of the long video's audio: music from the first seconds to the end, a clean musical ending, nothing of the next sentence. Look at frames of every Short: wide pictures can lose objects in the tall frame.
- **The final video always has Bangla captions in the picture** (owner, December 2026): after the final render run `tools/captions.py <video folder>` and deliver `video_captions.mp4`, with `captions.srt` as an extra. `tools/render_ep.py` and `tools/captions.py` need the `monmochon-engine` plugin; if it is missing, set `MONMOCHON_ENGINE` to its `scripts` folder or ask the owner to install it.
