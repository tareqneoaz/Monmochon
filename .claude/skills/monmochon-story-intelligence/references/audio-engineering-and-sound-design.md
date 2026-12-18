# Audio Engineering & Sound Design Engine

This reference is mandatory for every Monmochon PRODUCTION and CHECK task. It turns audio direction into a repeatable, measurable workflow. It is a production guide, not a claim that the assistant can hear, process, mix or master a file without suitable tools and supplied media.

## 1. Audio priorities

Use this hierarchy:
1. Narration/dialogue intelligibility and emotional truth.
2. Clean edits, consistent voice and controlled dynamics.
3. Sound design that clarifies place, action, tension or transition.
4. Music that supports rather than dictates emotion.
5. Technical delivery and reliable playback.

Do not fill every silence. Intentional silence, room tone and restrained ambience can carry more meaning than continuous scoring. Never use a sound cue to imply an event or fact the story does not establish.

## 2. Intake and source assessment

Before prescribing a chain, identify:
- source: recorded microphone, phone, remote interview, TTS or generated voice;
- file format, sample rate, bit depth, channel count and approximate peak/loudness if measurable;
- recording environment: room reflections, fan/traffic noise, hum, hiss, handling noise and mic distance;
- voice characteristics: register, sibilance, plosives, breath, dynamic range, accent and pronunciation risks;
- available tools/DAW and operator skill;
- delivery: YouTube long-form, Shorts, podcast, mono/stereo, and whether separate stems are needed.

If unknown, state assumptions and provide a conservative, reversible workflow. Preserve an untouched source copy. Do not repeatedly process already processed audio.

## 3. Recording and voice direction

### Before recording
- Record in the quietest available, soft-furnished room; reduce reflective surfaces and isolate fans/AC where practical.
- Keep mic position stable. A typical starting distance is 10–20 cm with a pop filter, adjusted for the microphone and voice.
- Aim for healthy headroom; avoid recording peaks near 0 dBFS. A practical starting peak range is roughly -12 to -6 dBFS for 24-bit recording, not a hard rule.
- Record 10–20 seconds of room tone and a short test passage.
- Use consistent mic, position, gain, room and narrator distance across sessions.
- Record opening, ordinary narration and emotionally demanding passages as separate test samples.

### Performance direction
Specify pace, energy, emotional restraint, articulation, breath and pause intent. Mark pronunciation for names, regional words, Arabic/Persian/Sanskrit-derived terms and uncommon Bengali vocabulary. Avoid directing every line to sound sad, dramatic or suspenseful. Character voices must remain intelligible and distinct without caricature.

For TTS/voice generation, test names, punctuation, dialogue, emotional range and transitions before generating the full script. Keep the approved text and generated audio version aligned. Do not assume punctuation will produce natural pauses.

## 4. Dialogue editing and cleanup

Work non-destructively and in this order:
1. Organize and label takes; select the best performance before processing.
2. Remove false starts, duplicated words and distracting mouth noises without damaging natural breaths or timing.
3. Use clip gain/automation to even out phrases before heavy compression.
4. Reduce steady noise gently; compare bypassed and processed audio at matched loudness.
5. Repair isolated clicks, hum or plosives only where audible and feasible.
6. Add short, clean fades at edits; preserve room tone where a hard gate would sound unnatural.
7. Check edits in context, not only while soloed.

### Noise reduction cautions
- Diagnose the noise first: broadband hiss, mains hum, fan rumble, room reflections and handling noise require different treatment.
- Use high-pass filtering only to remove unwanted low-frequency rumble; choose the cutoff by voice and source, not a fixed preset.
- For hum, identify the fundamental and harmonics before using narrow notches. Do not notch blindly.
- Use spectral repair/de-noise conservatively. Metallic, watery, chirping or phasey artifacts mean the reduction is too aggressive.
- A gate/expander can chop word endings and breaths. Prefer clip gain or gentle expansion when possible.
- If room echo is severe, do not promise that denoising can fully restore a dry voice. Re-recording may be the best fix.

## 5. Voice processing chain

There is no universal plugin order. A sensible starting chain is:

**Clip gain/edit → corrective filtering/EQ → de-essing → compression → optional tone EQ/saturation → automation → peak control/limiting.**

Adjust order when the source requires it; for example, a de-esser may work better before or after compression depending on how compression changes sibilance.

### EQ
- Use a gentle high-pass filter only as high as needed to remove rumble without thinning the voice.
- Check low-mid buildup/muddiness and boxiness; use small, narrow-to-moderate cuts rather than broad drastic changes.
- Add presence or air only if the voice needs it and the recording supports it.
- Avoid boosting hiss, harshness or sibilance. Compare in the full mix at matched loudness.

### Compression
- Start with moderate ratio and gain reduction; often 2:1–3:1 is a useful first experiment for narration.
- Set threshold, attack and release by listening for stable words without flattened emotion, pumping or audible breaths.
- Use clip gain/automation for large phrase differences instead of forcing a compressor to solve everything.
- As a conservative first experiment, try a soft-knee compressor around 2:1–3:1, attack roughly 10–30 ms and release roughly 40–150 ms; set threshold by listening, with only a few dB of gain reduction on louder phrases as a starting observation, not a target to force. These values are not presets and may be wrong for a particular voice, tempo or compressor.
- Check for pumping, flattened consonants, exaggerated breaths and loss of emotional contrast. If these appear, reduce compression or return to clip gain.
- Do not chase a fixed amount of gain reduction. A natural, consistent performance matters more than a meter target.

### De-essing
- Find the actual sibilant range for the speaker; it varies by voice and microphone.
- Reduce only the harsh “স/শ” energy. Over-de-essing causes a lisp or dull consonants.
- Check Bengali consonants and high-frequency articulation on headphones and speakers.

### Reverb and spatial treatment
- Narration is normally kept relatively dry and forward. Use reverb only when the scene has a clear spatial or stylistic reason.
- If used, keep early reflections/decay subtle and avoid washing out Bengali consonants.
- Use stereo widening sparingly; preserve mono compatibility and centered narration.

## 6. Music mixing and narration-first automation

Build the mix around the narration:
- Keep dialogue centered and stable.
- Choose music by dramatic function: emotional subtext, tension, release, passage of time or transition.
- Prefer a small number of purposeful cues over constant underscoring.
- Automate music down under speech and up only in genuine gaps or transitions.
- Sidechain ducking may help, but manual automation often sounds more intentional. If using ducking, use smooth attack/release and avoid audible pumping.
- Carve competing frequency areas gently when needed; do not hollow out music unnecessarily.
- Avoid music changes on every sentence or emotional word.
- Do not use a sudden impact, riser or sting to manufacture a revelation that the story has not earned.
- Check dialogue intelligibility at low playback volume and on a phone speaker.

For each cue document: scene/timecode, cue-in, cue-out, dramatic purpose, fade/transition, automation/ducking, source, licence and credit. Sound effects should have believable perspective, distance and timing. Foley must match the visible action. Ambience should not change abruptly between adjacent scenes unless the location changes.

## 7. Scene-by-scene sound design

For every scene, decide whether it needs:
- dialogue/narration;
- room tone or environmental ambience;
- synchronous foley;
- designed sound effect;
- music;
- deliberate silence.

Use this cue-sheet structure:

| Scene/timecode | Story/sound purpose | Cue and source | Entry/exit | Level/automation | Transition | Rights/status |
|---|---|---|---|---|---|---|

Continuity rules:
- Maintain consistent ambience across shots in the same location.
- Match reverb, distance and perspective to the scene.
- Avoid stacking multiple effects for the same beat.
- Use silence intentionally and leave enough space for the audience to process emotional turns.
- Do not add culturally specific or location-specific sounds unless they are plausible and supported by the scene.
- Track all music, SFX, ambience, samples and sound libraries in the asset register.

## 8. Mix structure and loudness management

Create separate buses/stems where possible:
- dialogue/narration;
- music;
- SFX/foley;
- ambience;
- master.

Use meters, not ears alone, and ears, not meters alone. Measure:
- integrated loudness (LUFS-I);
- short-term loudness (LUFS-S) around dialogue and dense passages;
- loudness range (LRA), interpreted in context;
- true peak (dBTP), preferably with oversampling true-peak metering;
- sample peak and clipping events;
- channel balance and mono compatibility.

### Practical delivery starting point
For a typical stereo YouTube storytelling mix, a reasonable starting target is around **-16 to -14 LUFS integrated**, with **true peak no higher than -1 dBTP**. This is a starting point, not an official YouTube requirement or a guarantee of normalization behavior. A quieter, more dynamic documentary mix may be appropriate. Choose one target for the project, document it, and prioritize clean dialogue over loudness chasing.

Do not normalize every scene independently. Preserve intentional dynamic contrast while preventing distracting jumps between scenes. Avoid clipping at track, bus and master stages. A limiter is a final safety device, not a substitute for a balanced mix. If the limiter audibly pumps or distorts transients, revisit the mix.

## 9. Mastering and export

Before export:
- Confirm final edit and picture lock, or document any temporary timing.
- Check loudness, true peak, clipping, channel balance, phase/mono compatibility and beginning/end fades.
- Listen to the full master, including the first and last seconds.
- Export a high-quality archive master and the video-editor delivery format separately when feasible.

Typical handoff starting specifications (adapt to the actual workflow):
- Production/archival audio: WAV, 48 kHz, 24-bit, stereo where the project is stereo.
- Video timeline: 48 kHz audio; avoid unnecessary sample-rate conversions.
- Final video audio: AAC at a high bitrate (for example 256–320 kb/s stereo) when supported by the editor/platform workflow.
- Keep dialogue/music/SFX stems and a final full mix if the project may need revisions.
- Name files with project, version, date and mix status; never overwrite the raw source.

Do not upsample a low-quality source and describe it as restored. Conversion changes format, not original detail.

## 10. Audio QA: required listening and measurement

Run checks on the actual final export, not only on the DAW session. Keep the untouched source, edited dialogue, premix, stems (where available), final master and QA report as separately versioned deliverables; never overwrite the raw source. Record filenames, version/date, sample rate, bit depth, channel layout and mix target in a handoff manifest.

### Listening passes
1. **Headphones:** clicks, mouth noise, edits, hiss, hum, sibilance, distortion, reverb tails and detail.
2. **Phone speaker:** narration intelligibility, consonants, music masking and overall balance.
3. **Ordinary speakers/TV:** tonal balance, low-frequency excess, stereo image and listening fatigue.
4. **Low-volume check:** dialogue should remain understandable without turning the volume up excessively.
5. **Full uninterrupted playback:** pacing, transitions, silence, emotional dynamics and ending.

### Meter/file checks
- Integrated LUFS and true peak recorded in the report.
- No unintended clipping or codec overs.
- No missing, muted, reversed or duplicated channel.
- No unexpected mono/stereo change or phase cancellation.
- No accidental silence, abrupt cut, truncated word or clipped reverb tail.
- Correct sample rate, bit depth where applicable, codec, channel count and duration.
- Audio start/end synchronized with picture; no drift over the full runtime.
- Subtitles reflect the final spoken take, not an earlier script version.

### Universal status labels
Use the same four status labels in the audio report and the video render report:
- `passed (checked)` — the item was directly inspected or measured with an available tool; name the tool/meter and record the result.
- `passed (reported by user)` — the user/operator reports completing the check; do not present it as independently verified.
- `failed` — the check found a defect; record timestamp and evidence.
- `not checked` — no valid inspection or report is available.

Add separate `checked_by`, `method/tool`, `measured_value` and `timestamp` fields where applicable. A loudness target is not a pass by itself: record the actual integrated LUFS and true-peak readings. If the assistant cannot play or measure the audio, do not imply that it did; mark those items `not checked`.

## 11. Troubleshooting table

| Symptom | Likely cause | First corrective action |
|---|---|---|
| Voice sounds muddy | proximity effect, room resonance, low-mid buildup | compare mic distance; inspect room and make small EQ cuts |
| Voice sounds thin | excessive high-pass or low-frequency cuts | lower cutoff/reduce cuts; compare bypass |
| Harsh “স/শ” | mic/speaker sibilance, over-bright EQ | targeted gentle de-essing; remove unnecessary high boost |
| Pumping/breath surges | excessive compression or aggressive gate | reduce processing; use clip gain/automation |
| Music masks words | cue too loud or spectral overlap | automate music down; simplify arrangement |
| Noise sounds watery | over-aggressive denoise | back off reduction or re-record |
| Abrupt ambience change | missing room tone or mismatched scene beds | add continuous ambience and crossfade |
| Master distorts | clipping, limiter overload or codec overs | reduce upstream levels and re-measure true peak |
| Phone playback unclear | too much low end, competing music or weak articulation | rebalance and test at low volume on phone |

## 12. Required production deliverables

When the user requests a full production plan, include:
1. Voice direction and pronunciation sheet.
2. Recording/source checklist.
3. Dialogue edit and processing chain with conservative starting ranges.
4. Scene-by-scene cue sheet.
5. Music/SFX/ambience rights register.
6. Mix and loudness target with rationale.
7. Export specification.
8. Audio QA checklist and report template.

Scale the detail to the project. Do not invent a DAW, plugin, microphone, recording capability or asset licence. Ask only for the missing tool/source detail that materially changes the technical instructions.
