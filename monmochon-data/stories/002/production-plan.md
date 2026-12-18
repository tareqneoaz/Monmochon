# Story 002 — Stage 9 PRODUCTION PLAN (for the production lock)

Date: 2026-12-18 · Inputs: script.txt (G3, locked), packaging.md (locked: title A, thumbnail T1)
Status: **plan only.** Nothing has been generated, recorded or rendered, and no paid tool has been used.

**Timings are provisional.** They are estimated from word count at 125 wpm (≈ 14:05). Every start and end time is redone from the real narration file. The skill forbids timing pictures to an assumed pace.

## 0. Entry conditions
| Condition | Status |
|---|---|
| G3 script approved | yes |
| Title and thumbnail locked | yes (A + T1) |
| Narration copy matches the master | yes (checked by script, 11 blocks) |
| Open factual, rights and safety issues | none blocking. bKash appears as a neutral brand mention (see script-master.md facts). |
| Native-speaker read of the dialect lines | **recommended, not done** |

## 1. Decisions needed for the production lock
| # | Decision | Options | Recommendation |
|---|---|---|---|
| D1 | Voice source | (a) the repo's own `tts.py` (Gemini TTS, voice Charon by default) · (b) ElevenLabs via the monmochon-engine plugin · (c) a human narrator | **(a) for the test**. It already exists, uses your own key, and costs at most a few test requests. Decide after listening; ElevenLabs only if Gemini's Bengali sounds wrong. |
| D2 | Narrator voice | male (Charon) · female | **Test both.** The story stays close to Rehana, so a restrained female narrator may suit it better. This is a listening decision, not a rule. |
| D3 | Video pipeline | (a) Remotion + React + SVG (the skill's default for the channel look) · (b) the monmochon-engine plugin's code-drawn renderer · (c) an outside editor with your own artwork | **Decide after a visual prototype.** The skill requires a 10–15 s prototype (three characters, one home interior) to be approved before any long-form render. |
| D4 | Mix target | −16 to −14 LUFS integrated, true peak ≤ −1 dBTP | **−15 LUFS, −1 dBTP**, as a documented project target. This is a starting point, not a YouTube rule. |

**Where it runs:** voice, sound and render need your computer, with your API key in `.env`. This cloud container has no key, and I won't ask for one in chat. Once you approve, I can prepare everything in the repo; the paid or keyed steps run on your machine, or here if you connect it.

## 2. Voice plan
**Files**
- `voice-tts.txt`: the approved text with 7 delivery tags in `tts.py`'s `[tag]` format. With the tags removed it is identical to `script.txt` (checked). The tags are on the cold open, Jobeda's grief speech, Rehana's two gate lines, Jobeda's Friday blame and refusal, and the last line. Everything else uses the default calm narrator.
- `voice-test.txt`: 6 paragraphs (cold open, Jobeda's speech, Nasir's dialect line, the ending) for a cheap test before the full run.

**Test procedure**
1. Copy `voice-test.txt` into `scripts/`.
2. Run `python tts.py --voice Charon`, then the same with a female voice, e.g. `--voice Kore`.
3. Listen for:
   - names (রেহানা, জোবেদা, নাসির, মিজান) and dialect forms (কমু, দেখুম, পরথম, খুইলা);
   - whether the ellipses and line breaks come out as natural pauses;
   - any skipped or repeated sentences, a known TTS risk;
   - whether the dialogue sounds like a different person without caricature.

**Full run**
- Only after you choose a voice. Expect about 4 requests (the script stitches up to 4,000 characters per request when the style is the same; the 7 tags split it into roughly 15 pieces).
- The cost depends on your Google AI plan or free tier. Check it before running. I can't see your quota.

**Known limits**
- `tts.py` writes 24 kHz, 16-bit mono WAV. Convert once to 48 kHz for the video timeline and never upsample it twice.
- One narrator voices every character.
- A transcript-vs-audio check is needed: TTS sometimes drops or repeats a line.

**After the voice exists**
- Measure the real duration.
- Retime every scene.
- Make subtitles from the final take, not from the script.

## 3. Visual bible (draft for the prototype)
Style: Mature Cinematic 2D Vector Story Animation. Muted navy, charcoal, slate, beige and warm brown, with a restrained amber accent. Adult proportions and clean outlines. No anime, 3D, photoreal AI video or slideshow-only zooms.

**Characters**
| ID | Character | Design tokens | Key expressions |
|---|---|---|---|
| C01 | রেহানা, 34 | slim; cotton salwar-kameez in faded maroon; orna over the head indoors; hair in a low bun; sewing-callus hands | contained worry, set jaw, a steady look at the gate |
| C02 | জোবেদা খাতুন, 62 | small, upright; white sari with a thin green border; reading glasses on a string; prayer beads | unreadable, a turned face, held grief, the public admission |
| C03 | নাসির, about 30 | thin; loose checked shirt a size too big; cheap sandals; hollow eyes | bowed head, flinch, relief |
| C04 | মিতু, 15 | school uniform (white kameez, blue belt); two plaits with ribbons | hurt, eyes down; the direct question |
| C05 | বড় মামা, about 70 | panjabi and tupi; walking stick; white beard | judging, throat clearing, a lowered voice |
| C06 | মিজান, mid-20s | checked shirt; phone at his ear; thick ledger | polite refusal, slight softening |
| C07 | রশিদের মা | background neighbour at the fence with washing | sideways look |
| C08 | সেলিম | memory only: a lock-screen photo of Mitu, and his phone. **Never show his body or face in death.** The shroud memory is shown as a cloth edge and Rehana's eyes. | — |

**Locations**
| ID | Location | Lighting variants |
|---|---|---|
| L01 | Rehana's room: sewing machine, tin trunk, window | morning neutral; night with phone glow |
| L02 | Courtyard, veranda with cot, bamboo fence, tube well | noon flat; Friday after jumma; yard-bulb night |
| L03 | Tin gate | night, with torch |
| L04 | Jobeda's room | dark, with yard-bulb light on the bed corner |
| L05 | Upazila bus stand: small agent shop, tea stall bench | dawn; afternoon shift |
| L06 | Memory: Saudi site skyline, scaffold silhouette | cold blue, no people falling |

**Props (continuity)**
- Selim's black phone and charger.
- The tin trunk, holding a lungi and a cap.
- The paan box (বাটা) with its lid.
- The tasbih.
- The walking stick.
- Mitu's class-ten maths book and copybook.
- The torch.
- Three blouses in a bag.
- The jãti (nut cutter).
- The SMS screen: a generic layout. **Don't copy a real app's screen design.**

## 4. Scene plan (provisional timings; redone from the real audio)
| Scene | Est. time | Shots (approx.) | Framing and motion notes | Text on screen |
|---|---|---|---|---|
| 1 Cold open + the 5th | 0:00–1:18 | 9 | Open on T1's frame (gate, torch, silhouette), as the thumbnail promised. Cut to morning: phone insert, the maths book, a wide shot at the fence. | none (no SMS digits read aloud; the screen shows "৳৬,০০০" only as an insert) |
| 2 Cracks | 1:18–2:43 | 9 | Memory in cold blue (scaffold, coffin, no bodies); prayer mat; paan box close-up (motif); trunk; Mitu at the tube well, then at dinner. | none |
| 3 Ultimatum | 2:43–3:59 | 8 | Veranda two-shot; the stick laid down; the jãti insert keeps cutting; Mitu behind the door; a close-up of the ribbon tangling. | none |
| 4 Town | 3:59–5:23 | 9 | Dawn bus; shop; Mizan; the wait shown by shifting light; missed-call insert; flash of the shroud edge and the mole. | none |
| 5 Nasir room | 5:23–6:52 | 9 | Night: phone on the floor, trunk hinge, charger missing twice, the contact name appearing (**the only on-screen name**), the call. | "নাসির রুম" on the phone screen |
| 6 Midpoint | 6:52–7:54 | 6 | Rehana on the floor; memory of the janaza day (women inside); Jobeda back from the pond with a wet anchal; tasbih sound from the next room. | none |
| 7 Confrontation | 7:54–9:04 | 7 | Mostly still: the door frame and the bed corner. The tasbih stops and restarts. Jobeda turns to the wall. | none |
| 8 Decision | 9:04–10:22 | 8 | Idle machine; three quick option images; Mitu's question in close-up; young-bride memory; Rehana dialling. | none |
| 9 Gate | 10:22–11:51 | 10 | Matches the cold open, then continues; the torch falls (**hold it, no music change**); door bolt; Nasir leaves. | none |
| 10 Friday | 11:51–13:27 | 10 | Night sewing exchange; dawn by the trunk; courtyard wide; Mitu grips the anchal; Jobeda comes down the steps; Bara Mama's unanswered question (hold the silence 1–2 s). | none |
| 11 Next 5th | 13:27–14:05 | 5 | Silent phone through the day; the paan box closed and reopened; night copybook; the phone rings; she answers; end on her face, then black. | the name "নাসির" on the phone |
About 90 shots, or about one every 9 s on average. Hold the still moments longer (scenes 7, 9 and 10); don't cut on every sentence.

Every row of the final scene file (JSON) will also record: actual start and end, exact narration range, character IDs and expression, eyeline, props, transition, palette, audio cue and asset ID. Character, location and prop IDs are checked before rendering.

## 5. Sound plan (cue sheet, draft)
| Scene | Purpose | Ambience / SFX | Music | Silence |
|---|---|---|---|---|
| 1 | night mystery → morning ordinary | crickets, distant dog; then the machine treadle, phone vibration, washing flap; a bus horn down the line | low single-note pad under the cold open only | after "লাইন কেটে গেল।" |
| 2 | memory, unease | wind on the site (memory, distant); prayer mat; paan lid; tube-well pump | sparse, soft | — |
| 3 | pressure | jãti clicks continuing; stick on the floor | **out** on "এখানেই থাকবে" | yes |
| 4 | effort, waiting | bus stand bed; asr azan (distant, respectful level); ringtone | low pulse while waiting; **stop** for the Selim thought | yes |
| 5 | discovery | breathing on the line; trunk hinge; charger click; phone boot sound (generic, not a brand jingle) | single tender instrument after "নাসির রুম" | — |
| 6 | betrayal | tasbih beads (the motif) | cold; cut to silence on "হিসাবের মতো" | yes |
| 7 | grief logic | room tone; beads stop and restart | **none** under Jobeda's speech | the whole scene is nearly dry |
| 8 | resolve | clock tick | builds slowly from Mitu's question | — |
| 9 | climax | crickets; torch hitting the ground; door bolt | restrained swell under Rehana; **cut** at the bolt | after the bolt |
| 10 | fear → relief at a cost | machine at night; dawn birds; courtyard murmur; throat clearing | tension bed, released on "দোষ আমার…", hollow on the refusal | 1–2 s after "ক্যান?" |
| 11 | quiet new normal | daytime room tone; paan lid twice; a **ring** (not a vibration) | warm, light; ends on her line | a short tail, then out |

**Rules**
- Narration comes first; the music is ducked under speech by manual automation.
- No stinger or riser on a reveal.
- Ambience stays continuous within a location.
- The azan stays distant and is never used as a dramatic stinger.

## 6. Asset and rights register (empty; filled as assets are chosen)
| Asset ID | Scenes | Type | Source / URL | Creator | Licence and permitted use | Credit wording | Local file | Proof | Status |
|---|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — | unresolved until filled |

Any asset of unknown licence is **unresolved**, not cleared. Your own generated or commissioned artwork and audio must also be recorded, along with the tool's terms.

## 7. Mix, export and subtitles
- **Stems:** narration, music, SFX, ambience, master.
- **Mix target:** −15 LUFS integrated, ≤ −1 dBTP (to be confirmed at D4). Measure it; a target is not a pass.
- **Narration chain (starting points only):**
  - gentle high-pass;
  - small low-mid cut if muddy;
  - de-ess the স/শ only if harsh;
  - 2:1–3:1 compression with a few dB on the louder phrases;
  - a limiter only as a safety net.
  - TTS output is usually clean, so expect little or no denoising.
- **Video:** 1920×1080, 25 or 30 fps (choose one and keep it), H.264.
- **Audio:**
  - archive master: WAV 48 kHz, 24-bit;
  - upload: AAC 256–320 kb/s stereo, with narration centred.
- **Subtitles:** a separate Bengali `.srt` made from the final take, checked against the audio. Burned-in captions are optional, not a substitute.

## 8. QA (render check, Stage 10)
Three passes. Each item gets **passed (checked) / passed (reported by user) / failed / not checked**, plus who checked it, the method or tool, the measured value and a timestamp.
- **Pass A, visual stills:**
  - the opening matches T1 and title A;
  - character continuity;
  - no malformed hands, faces or Bengali text;
  - no logos or watermarks;
  - text readable on a phone.
- **Pass B, full playback and audio:**
  - every line present, with no skips or repeats;
  - pronunciation correct;
  - music doesn't mask speech;
  - LUFS and true peak measured;
  - sync, and the subtitles match.
- **Pass C, file:** resolution, frame rate, duration, the audio stream, and whether the subtitle file opens.
- **Limit:** I can inspect still frames and measure files with ffmpeg. **I can't listen.** Every listening check is yours, or is marked "not checked".

## 9. Build order after the production lock
1. Voice test (D1, D2): `voice-test.txt` in two voices. You listen and choose.
2. Full narration. Measure the duration; run a transcript check for skips and repeats.
3. Visual prototype (D3): three characters (Rehana, Jobeda, Nasir) and the gate scene, about 15 s. Review it, then lock the model sheets.
4. Scene JSON from the real audio timings; asset register filled.
5. Build the components, then a polished 60–90 s sample (the cold open plus scene 1).
6. Full render, mix, subtitles.
7. Stage 10 render check, then Stage 11 publish (disclosure setting checked against the current YouTube policy).

## Decision needed (production lock)
Approve this plan, together with D1–D4 or your alternatives. After that, the first action is the voice test. It is paid or keyed, so it runs only on your yes.
