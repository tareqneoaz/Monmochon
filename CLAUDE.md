# Monmochon (মনমোচন) — standing instructions for every story

Bangla psychological story channel. These rules come from the owner's feedback on story 002. Apply them by default; the owner shouldn't have to repeat them.

## Workflow
- Use the Monmochon Story Intelligence skill (the `.skill` file in the repo root). It is stage-gated: G1 topic → G2 architecture → G3 script → packaging lock → production lock. Never skip a gate. Approval of one step isn't approval of the next.
- Keep `monmochon-data/decision-ledger.md`, `project-record.md` and `project-context.md` current at every milestone. Commit and push after each one.
- Reply in the language the owner writes in. Scripts, titles and metadata are in Bangla.
- Stories are fiction. Never package one as a true event.

## Research and topics
- **Use vidIQ for topic research and ideas** (keyword research, competitor channels, comments, outliers). Before any vidIQ call that costs credits, quote the cost and get a yes.
- The vidIQ account is linked to a different channel (Era Overlay), not Monmochon, so channel-specific idea tools give the wrong context. Bengali isn't supported in the outliers filter.

## Script standards (the owner's editor notes)
- **Causal logic first.** The central event must be unambiguous: who did what, and who is or isn't at fault. Guilt, blame and forgiveness need a stated basis in the story's facts.
- **Plant before payoff.** Any person, object or fact that matters later (a child's schooling, a habit, a phone) appears early in a concrete image.
- **Ground every decision.** Before a character's big choice or change of heart, give a short scene that makes it believable (a small exchange, an action). No sudden turns.
- **No info-dumps in dialogue.** Reveal in short pieces with reactions between them. Cut what the viewer already knows, and let silence or an unanswered question carry the rest.
- **Restraint.** Don't add emotion; make the existing emotion's causes believable. No moral summary, no over-explaining, no new twist just for effect.
- **Hook:** the first 30 s raise a strong question without spoiling the story's reveals. A nameless flash-forward is allowed.
- Every script gets a self-audit plus a recommended native-speaker read of the dialect lines.
- Target length is 10–15 min unless the owner says otherwise.

## Voice (ElevenLabs, via the monmochon-engine plugin)
- Workspace: `studio/` (engine `config.json`, `pronunciation.json`, `videos/NNN-name/`).
- Narrator: **Sabbir** (Bengali male, voice ID in `studio/config.json`). The model is the engine default (eleven_v4).
- **Always plan emotional delivery before generating; don't wait to be asked.** Write `tags.json` with 6–8 restrained tags at true turning points (e.g. `[quietly]`, `[sad]`, `[firmly]`, `[gently]`, `[warmly]`), using sentence numbers from `voice.py --list`. Show the tag table with the dry-run cost. Tags added afterwards cost a regeneration.
- Pauses come from punctuation and paragraphs in the TTS. **Meaningful long silences are added in the edit and mix,** not in the TTS. List them in the sound plan.
- No energetic or "excited" delivery unless the story calls for it; the house tone is calm and restrained.
- After generating:
  - report the real duration and pace;
  - send the audio to the owner **loudness-normalised to about −15 LUFS** (two-pass ffmpeg loudnorm, true peak −1.5), because raw ElevenLabs output is around −27 LUFS and sounds too quiet; keep the raw file untouched;
  - ask them to listen to the tagged lines and names;
  - fix words with `pronunciation.json`, glitches with `--retake N`.
- **Sound effects never play under spoken words** (owner's feedback on story 003). The paced narration leaves only 0.3–0.8 s between sentences, so give each effect its own pause: add a 1–2 s hold in `pace.json` at the effect's moment and place the effect inside it (`where`/`offset`/`seconds` in `sound_plan.json`). Where the sound comes before its line, start the matching shot early with `lead` in `shots.js`. Only a deliberate distant bed may sit under the voice, at least 18 dB down. After the mix, check that no effect overlaps a sentence (compare `mix_report.json` with `timings.json`) before sending the test.
- Mix target: −15 LUFS integrated, true peak ≤ −1 dBTP. The engine's `mix.py` aims at −14 but stops early when voice peaks limit it (story 002 came out at −21 LUFS). Keep its `final_audio.wav`, then make `final_audio_-15LUFS.wav` with a gentle compressor (about 2.5:1, threshold −26 dB, attack 15 ms, release 120 ms) and a two-pass linear loudnorm (I −15, TP −1.5). Measure it and send the test section from that file.

## Money and keys
- Every paid step runs as a dry run first. Show the figure, wait for a clear yes, then `--yes`. Never raise `per_video_credit_cap`, enable overage or top-up, or buy anything.
- The ElevenLabs key is a network secret on the personal "Monmochon" cloud environment (header `xi-api-key`). Run the engine with `ELEVENLABS_API_KEY=proxy-injected`; the proxy replaces it. Never ask for a key in chat, and never open `.env`.
- Audio and video files are git-ignored (`studio/.gitignore`). The cloud container is temporary, so send finished audio to the owner.

## Visuals
- **Follow `monmochon-data/visual-style-brief.md`** (the owner's style brief) for every film: flat 2D vector, `#141018` outlines about 3.5 px on characters and props only, muted navy/charcoal/slate/beige/brown with one motivated amber light, red only on the Hero Prop, slow camera, 24 fps, Hind Siliguri for all Bangla text (captions, a few speech bubbles, text cards), 1920×1080 long-form and 1080×1920 Shorts.
- Check every scene against the script's stage directions (who stands or sits where, what each object is).
- Hind Siliguri (OFL) is in `prototype/fonts/`; install it into `~/.local/share/fonts` and run `fc-cache` before rendering.
- Build a short visual prototype before any long render.
