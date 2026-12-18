# Story 002 «অচেনা টাকা» — Shorts plan (draft for approval)

Prepared 2026-12-18. No cost: all cuts come from the approved film and the approved −15 LUFS mix.

## Rules (engine stage 5)
- 20–60 s each.
- Start on a line that makes sense alone; stop before the answer.
- No new narration and no change to the story.
- Each is cut from the long film and works without it.
- It must not reveal the sender's name or the reason he sends the money. Those belong to the full video.

## The three Shorts
| # | Type | Sentences | Film time | Length | Opens with | Ends on (open question) | Headline (top, 3–5 words) |
|---|---|---|---|---|---|---|---|
| S1 | Opening incident | 6–21 | 0:24.3–1:09.0 | 44.8 s | «পাঁচ তারিখ সকালে সেলাই মেশিনের পাশে রাখা ফোনটা কেঁপে উঠল।» | «লাইন কেটে গেল।» (the bKash shop won't say who sent it) | ১৪ মাস, একই তারিখ |
| S2 | Confrontation | 43–65 | 2:23.1–3:11.4 | 48.3 s | «মঙ্গলবার দুপুরে জোবেদার বড় ভাই এলেন।» | «কিছু বললেন না।» (Friday ultimatum; the mother-in-law stays silent) | শুক্রবারের মধ্যে নাম বলো |
| S3 | Unanswered clue | 107–116 | 4:55.7–5:22.9 | 27.2 s | «সেই রাতে এগারোটার পর একটা নতুন নম্বর থেকে ফোন এল।» | «পর্দা জ্বলল।» (the dead husband's phone lights up, before the name appears) | রাত এগারোটার ফোন |

Alternative S3 (if you'd rather not use the night call): sentences 29–37, 1:35.4–2:01.0, 25.6 s. Jobeda says «আল্লাহ পাঠায়, প্রশ্ন কইরো না», yet every month on the 5th she asks whether the money has come. The clue is that she knows the date. Headline: «উনি তারিখটা জানতেন».

Spoiler check:
- S3 ends before «নাসির রুম» appears.
- S1 and S2 name no sender.
- None shows Nasir's face. The gate climax and the Friday reveal are not used.

## Format
- **Frame:** 1080×1920, 24 fps, drawn natively by the same SVG kit. It is not a crop of the video file, so lines stay sharp.
  - Each shot is reframed to 9:16 around its subject: the speaking character or the Hero Prop.
  - Phone and hand inserts are centred.
- **Captions:**
  - Same Hind Siliguri style as the film, 2–4 words at a time, set in the lower third above the Shorts UI (y about 1350).
  - Bubbles keep the film's rule: they pause the caption.
- **Headline:**
  - White Hind Siliguri with a dark edge, at the top (y about 260), for the first 3 s, then it fades.
  - It's a Short, so the headline is the one on-screen text the narration doesn't say. It never gives an answer.
- **Audio:**
  - Cut from `final_audio_-15LUFS.wav` with a 0.3 s fade in and out.
  - Measured after cutting, and re-levelled to −15 LUFS / −1.5 dBTP if needed.
- **End:** a 1 s hold on the last picture. No "watch the full video" card: link the full video with YouTube's "Related video" field instead.
- **Files:** `short_S1.mp4`, `short_S2.mp4`, `short_S3.mp4`, plus a title and description for each in upload.md.

## Release
- S1 on upload day.
- S2 two days later.
- S3 four days later.
- Link each to the full video in Studio.

## Short titles (Bangla, draft)
- S1: «চৌদ্দ মাস ধরে অচেনা নম্বর থেকে টাকা আসে… কে পাঠায়?»
- S2: «শুক্রবারের মধ্যে নাম না বললে মেয়েকে রেখে চলে যেতে হবে»
- S3: «রাত এগারোটায় অচেনা নম্বর: "ভাবি… আমারে মাফ কইরেন"»

All three promise only what the clip itself shows.

## Build steps (after approval)
1. Add a vertical mode to the film kit (per-shot 9:16 framing, Shorts caption and headline layout).
2. Make one still per shot for each Short, as a contact sheet. **Show the owner and stop for approval.**
3. Render, cut the audio, measure the loudness, and send all three clips.
