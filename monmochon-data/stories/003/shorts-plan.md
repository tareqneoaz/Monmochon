# Story 003 «শেষ ডাক»: Shorts plan (draft for approval)

Prepared 2026-12-21. Nothing extra to pay: every cut comes from the approved film and the approved −15 LUFS mix.

## Rules (engine stage 5)
- Each Short runs 20–60 s and works on its own, without the long film.
- It starts on a line that makes sense alone and stops before the answer.
- No new narration, and no change to the story.
- No Short gives away any of these; they stay in the full video:
  - what Anowara decides at dawn;
  - Bappi having seen Rasel (the reveal at sentence 171);
  - Kulsum's question «তুমি কিছু জানো?» and Anowara's lie;
  - the bus leaving and Rasel's confession at the mill.

## The three Shorts
| # | Type | Sentences | Film time | Length | Opens with | Ends on (open question) | Headline (top, 3–5 words) |
|---|---|---|---|---|---|---|---|
| S1 | Opening incident | 45–59 | 2:26.8–3:14.9 | 48.1 s | «রাতের খাওয়া শেষে রাসেল বন্ধুদের কাছে বিদায় নিতে বেরোল।» | «…যেন দ্বিতীয়বার দেখলে থলিটা না-ও থাকতে পারে।» (whose money, and why is it here?) | বিদেশ যাওয়ার আগের রাত |
| S2 | Confrontation | 95–117 | 4:55.1–5:47.0 | 51.9 s | «রাসেল ফিরল সাড়ে এগারোটায়।» | «আনোয়ারা চুপ করে রইলেন।» (her son admits it; what will she do?) | চাবি ছিল ছেলের কাছে |
| S3 | Dramatic irony | 74–94 | 3:57.2–4:54.1 | 56.9 s | «সাড়ে দশটায় দরজায় টোকা।» | «…বিদেশে ভালো থাকুক।» (the pouch sits in the basket between the two mothers) | থলিটা ঝুড়িতেই ছিল |

Notes:
- **S2** says Rasel took the money. That is the story's premise, and the title already says so, so it isn't a spoiler. The clip stops on her silence, before any choice.
- **S3** stops before the veranda scene. Kulsum asks for help, while the viewer knows the stolen pouch is in the basket at her feet.

**Alternative S3** (stronger, but it spoils more): sentences 160–183, 7:38.3–8:36.2, 57.9 s, the veranda by the kupi. It opens «কুলসুমের বারান্দায় কুপি জ্বলছিল।» and ends on «তুমি কিছু জানো?», before her answer.
- It gives away the mid-story reveal: Bappi saw Rasel and kept quiet for him.
- I'd only use it about two weeks after launch, once most viewers of the long video have finished.
- Headline: «রাত আড়াইটার কুপি».

## Format (same as story 002, already built into the film kit)
- **Frame:** 1080×1920, 24 fps, drawn natively from the same SVG scenes, not cropped from the video file.
  - Each shot is reframed to 9:16 around its subject (`focus` per shot).
  - Inserts are centred.
- **Captions:** Hind Siliguri, 2–4 words at a time, in the lower third (y about 1350).
- **Headline:**
  - White with a dark edge, at the top, for the first 3 s, then it fades.
  - It is the one on-screen text the narration doesn't say, and it never gives an answer.
- **Audio:**
  - Cut from `final_audio_-15LUFS.wav` with a 0.3 s fade in and out.
  - Measured after cutting, and re-levelled to −15 LUFS / −1.5 dBTP if needed.
- **End:** a 1 s hold on the last picture. Link the full video in YouTube's "Related video" field rather than with a card.
- **Files:** `shorts/short_S1.mp4`, `short_S2.mp4` and `short_S3.mp4`, plus a title and description for each in `shorts_upload.md`.

## Short titles (Bangla, draft)
- S1: «বিদেশ যাওয়ার আগের রাতে ছেলের তোশকের নিচে লাল থলি»
- S2: «"অফিসের চাবি তো আমার কাছেই থাকে": মায়ের সামনে ছেলে»
- S3: «যার ছেলে থানায়, সেই মা সাহায্য চাইতে এল»

Each promises only what its clip shows.

## Release
- S1 on upload day.
- S3 two days later.
- S2 four days later.
- Link each to the full video in Studio.

## Build steps (after approval)
1. Write `shorts.js` with the three ranges and the focus points.
2. Make one still per shot for each Short as a contact sheet. **Show the owner and stop for approval.**
3. Render, cut the audio, measure the loudness, and send all three clips with `shorts_upload.md`.
