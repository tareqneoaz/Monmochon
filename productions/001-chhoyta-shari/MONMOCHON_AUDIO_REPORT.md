# Audio report: ছয়টা দামি শাড়ি (v2, free remix, 23 December 2026)

**Length** 8:03.2. **ElevenLabs credits used: 0** (no generation, no transcription). All sounds are the ones made for this episode on 22 December 2026 on the paid plan. Everything here is measured, not heard.

## Version 2: the owner asked for louder music
Only the music changed: +2.5 dB while someone speaks, +3.1 dB in the pauses (median, phone-speaker range). Voice, effects, ambience and timing are the same, so `ANIMATION_TIMING/` is unchanged. The voice now follows the `CLAUDE.md` floor of 15 instead of the v3.1 floor of 16 with a median of 19. Files end in `_v2`; version 1 is kept.

## Decisions
- **Timing** is identical to the finished video: 29 lengthened pauses, sentence 29 left out, 23.7 s added. This keeps the picture valid but is not the v3.1 limit of 5 pauses. The added pauses now hold the recording's own room tone, not digital silence. The tail after the last word is 10 s (v3.1: 2 to 5), also because of the video.
- **Voice**: high-pass 75 Hz, small mud cut, sentences evened by up to 3 dB, soft final verbs raised by up to 3 dB, light de-essing, 3.8 dB compression on loud words, +2 dB near 3 kHz. No noise reduction: the recording is clean.
- **Music** enters at 0:11, after the price tags. It is gone for three lines: "নিঃশব্দ জরিমানা" (2:36), "মাত্র এগারোটা দিন" (4:38), "কাকে দেখাব?" (6:08). The theme resolves once, at 8:00.
- **Removed**: the heartbeat, a second footstep, a third page turn, a symbolic box knock at 2:40, and remembered rain at 6:26 (the script does not say it rained that evening).
- **Effects**: 11 Foley sounds and 1 remembered box knock. All at least 12 dB over the bed.

## Checks on the exported files
| # | Check | Result | Status |
|---|---|---|---|
| 1 | Voice above music + ambience | lowest 15.5 LU (5:31), median 16.5; v1 was 16.9 and 19.4 | PASS for the owner's floor of 15; **below v3.1** (16 / 19) |
| 2 | Phone test, 3 hardest minutes | 0 of 337 words lost (one free recogniser) | PASS |
| 3 | Last word of each sentence | at least 11.2 LU clear, none cut | PASS |
| 4 | Voice starts | 0.05 s | PASS |
| 5 | Longest unchanged bed | 38 s | PASS |
| 6 | Music-free time | 29.2% | PASS |
| 7 | Music gone at key lines | all three; back after 1.8, 2.2 and 3.9 s | PASS |
| 8 | One resolved ending | one by design; whether other fades sound finished cannot be measured | NEEDS EARS |
| 9 | Loudness, WAV and MP3 | -14.0 LUFS, -1.6 dBTP, limiter 3.1 dB; **range 4.2 LU, target about 5 to 10** | FAIL (range only) |
| 10 | Clipping, dropouts | none; longest near-silence 0.45 s | PASS |
| 11 | Length and timing | 483.209 s; worst sentence 15 ms off (limit 20) | PASS |
| 12 | Mono | mix loses 0.0 LU; music alone 2.4, ambience alone 2.6 | PASS |
| 13 | Stems add up | -138 dBFS difference | PASS |

## Open points
- **Range 4.2 LU.** The sentence evening and verb lifting that v3.1 asks for flatten this already steady voice (6.2 LU raw). Clarity ranks above polish, so it stays.
- **Music level.** About 16 LU under speech (first mix of this episode 12, v1 19). Needs ears.
- The guitar theme has six notes (v3.1 asks for 3 to 5) and each ambience has one take, not two. Both would need new generation.
- The score and effects are MP3 sources (192 kbps), so the WAV master is not lossless throughout.
- Stems are 32-bit float: at master gain before limiting, voice peaks go slightly above 0 dBFS.
- Word times come from a free local aligner (median confidence 0.94; low-confidence words are marked in `words.json`). Its model is licensed for non-commercial use. It made timings only and is not in the audio; use Scribe if that matters to you.
- The three Shorts and the rendered video still carry their old sound.
