# Test mix v1: approval checkpoint (Step 5)

**Window:** 17:19.9–18:49.9 on the story timeline (1039.9–1129.9 s), 90.0 s. Files:
- `build/renders/test_mix_v1.wav` (48 kHz / 24-bit)
- `build/renders/test_mix_v1.mp3` (192 kbps)
- `build/renders/test_mix_v1_stems/` (voice, ambience, foley, sfx, music, psychological_texture)

I have not listened to this mix. Everything below is technical measurement; the listening judgement is yours.

## What to listen for (times relative to the start of the clip)

| Clip time | Cue | What happens |
|---|---|---|
| 0:00 | A07 | Habib's damp room: low room tone, muffled lane behind the door, occasional single drips |
| 0:00.5 | P02 | Soft reverse swell into a held low tone under "আমার খেয়ালই ছিল না… কত বড় একটা ভুল" |
| 0:12.1 | F21 | Seal stamp in the pause after "…সিলটা প্যাডের নিচে বসিয়ে…" |
| 0:26.7 | F22, A08 | Plate set down, rice served; cut to the warm night dining room (crickets outside, faint fridge hum) |
| 1:06.0 | M03 | Warm Bbmaj7 → F/A phrase under "আমি নিশ্চিন্তে ঘুমোতে গেলাম…" |
| 1:15.2 | M03 cut, Z02 | Music cut off mid-phrase; near-silence under "কিন্তু আমার সেই শান্তি টিকল মাত্র আটচল্লিশ ঘণ্টা" |
| 1:19.6 | A09 | Living room: wall clock (the motif) and the ceiling fan fade in for "মঙ্গলবার বিকেল চারটে" |
| 1:27.6 | X03 | Calling bell from the ground floor, right after "…তখনই কলিং বেল বাজল" |

## Measurements (FFmpeg ebur128 on the rendered WAV)

| Check | Target | Result |
|---|---|---|
| Integrated loudness | −16 LUFS | **−18.1 LUFS** (gain only; see the decision below) |
| True peak | ≤ −1 dBTP | −1.0 dBTP |
| Loudness range | — | 6.7 LU |
| Voice over music during speech (worst 400 ms block) | ≥ 15 dB | 15.2 dB |
| Voice over ambience during speech (worst block) | ≥ 20 dB | 20.1 dB |
| Voice over psych texture during speech (worst block) | — | 20.1 dB |
| Voice over foley / SFX where they overlap speech (worst block) | — | 11.5 / 11.3 dB |
| Mono fold-down loudness change | ~0 | 0.0 dB |
| Voice stem vs original part (null test) | untouched | −138.5 dBFS residual, sample-accurate |

The narration got only per-part clip gain (part 3: −1.0 dB, aligning the parts to their median loudness) and +0.9 dB overall master gain. It has no EQ, compression, limiting or noise reduction.

The non-voice stems are kept under the narration by speech-aware level automation. The beds and music were cut by up to 7.3 dB in the few blocks where they would otherwise have come within the required margin of the voice.

## Decision needed: loudness

With gain alone the mix reaches **−18.1 LUFS**, because the narration's own peaks hit −1 dBTP first. Reaching −16 LUFS needs about **2.1 dB of true-peak limiting on the master bus**. That processing touches the narration, so it needs your approval.
- **Option A (recommended):** a transparent true-peak limiter at −1 dBTP, about 2 dB of gain reduction on peaks only, with no compression of the body of the voice.
- **Option B:** keep gain only and deliver at about −18 LUFS.

## Spotting refinements in cue_sheet_v2.json (timing only, no sound changes)

- **F21:** 1045.83 → 1051.95, moved into the pause after the sentence about the seal.
- **F22:** 1068.17 → 1066.60, moved into the pause that opens the dinner scene.
- **X03:** 1123.13 → 1127.45, moved to just after "কলিং বেল বাজল" instead of under the line.

## Assets used (all procedural, original, $0.00)

A07, A08, A09, F21, F22, M03, P02 and X03, all `_v1`. Their seeds, loudness, peaks and SHA-256 are in `sounds/generated/manifest.json`.

Recurring props use fixed shared builders so they will sound identical when they return:
- **Clock:** A01 and A09.
- **Bell:** X02 and X03.
- **Seal:** F14 and F21 (F21 is 3 dB softer).
