# নিখুঁত পাপ: final mix v1, delivery report

## Deliverables

| File | Format | Duration |
|---|---|---|
| `final/nikhut_paap_final_v1.wav` | 48 kHz / 24-bit PCM, stereo | 2624.860 s (43:44.86) |
| `final/nikhut_paap_final_v1.mp3` | MP3 192 kbps, 48 kHz, stereo | 2624.904 s (encoder padding) |
| `final/nikhut_paap_final_v1_stem_*.wav` | 5 layer stems (ambience, foley, sfx, music, psych), pre-limiter | 2624.860 s |

SHA-256:
- WAV: `65324a35b44009556be00d67ea3c3d455b2d0928155b1965e0d95f39a962447d`
- MP3: `70d17d4394897f777a21b1c8721f1312c4f0b3d390e1501a27a1a49ae847b87c`

Audio files are not committed to git (by design); they are in the session's project folder.

## Measurements (FFmpeg ebur128 on the written files)

| Check | Target | WAV | MP3 |
|---|---|---|---|
| Integrated loudness | −16 LUFS | -16.0 LUFS | -16.3 LUFS |
| True peak | ≤ −1 dBTP | -1.3 dBTP | -1.2 dBTP |
| Loudness range | — | 8.0 LU | — |

## Narration integrity

- **Processing on the voice:**
  - per-part clip gain, to align the parts to their median loudness: s1 −1.7, s2 0.0, s3 −1.0, s4 0.0, s5 +0.2 dB;
  - master gain of +4.25 dB;
  - the approved true-peak limiter (ceiling −1.3 dBTP, 5 ms lookahead, 100 ms release).
  - Nothing else: no EQ, compression, noise reduction, de-essing, de-reverb or reverb.
- **Timeline:** parts s1–s5 joined back-to-back, sample-exact; total 2624.860 s. In a cross-correlation check at 15 points (3 per part), the voice sits at a lag of 0 samples in the final mix.
- **Source files:** unchanged and read-only (SHA-256 verified against `input/SHA256SUMS`).

## Limiter: more than the 2 dB I estimated from the test window

Gain reduction, measured in 10 ms blocks over the whole 43:45:

| Part | > 1 dB | > 3 dB | > 6 dB | Max |
|---|---|---|---|---|
| s1 | 4.5% | 0.03% | 0% | 4.0 dB |
| s2 | 5.8% | 0.77% | 0.012% | 8.1 dB |
| s3 | 3.7% | 0.25% | 0% | 5.8 dB |
| s4 | 7.8% | 1.14% | 0.003% | 6.4 dB |
| s5 | 7.5% | 1.40% | 0% | 5.1 dB |
| **All** | **5.9%** | **0.72% (19 s)** | **0.003% (0.09 s)** | **8.1 dB** |

- The limiter catches short narration transients; it is not compressing the body of the voice.
- Part 2's source already peaks at +2.4 dBTP, and that is where the 8.1 dB maximum is.
- **If you prefer gentler limiting**, I can master v2 with gain reduction capped at about 3 dB. That would land at roughly −16.5 to −17 LUFS.

## Voice over the other layers during speech (400 ms blocks)

| Layer | Requirement | Worst block | 5th percentile | Median |
|---|---|---|---|---|
| ambience | ≥ 20 dB | 21.0 dB | 21.3 dB | 26.2 dB |
| foley | — | 12.1 dB | 12.5 dB | 22.3 dB |
| sfx | — | 12.2 dB | 12.4 dB | 17.9 dB |
| music | ≥ 15 dB | 16.0 dB | 16.4 dB | 21.0 dB |
| psychological_texture | — | 21.0 dB | 21.9 dB | 29.9 dB |

Speech-aware level automation on the non-voice layers guarantees these margins. The largest cuts were: ambience 12.4 dB, foley 8.1 dB, sfx 7.2 dB, music 13.0 dB, psychological_texture 6.4 dB.

## Sound design summary

- **Cues:** 88 (cue sheet v3). That is 81 generated assets plus 7 silence or music-free zones.
- **Changes after approval:**
  - v2 moved three one-shots into pauses in the narration;
  - v3 aligned the crowd cut to the shout (34:10.3), defined Z01/Z03 exceptions and added the A09 dip at ¶153.
  - No approved sound was regenerated.
- **Sources:** every asset is original procedural synthesis (NumPy), seeded and reproducible, with no third-party material. `sounds/generated/manifest.json` lists the seed, loudness, peak and SHA-256 of each one.
- **Spend:** $0.00. No API calls were made.

## Decisions applied

- **Azan:** none. Dawn (¶255) is sparse birds, dripping eaves and the M06 low note.
- **Kabin reading (¶339):** only the muffled, unintelligible hall murmur. The crowd is synthetic formant babble with no words.
- **Shout (¶265):** not added. The crowd stops dead in the pause after the line, and the hall decays (X05).

## Synthesised stand-ins that real recordings would improve

- **Crowd walla:** A17, A18, A19, A06 market.
- **CNG engine:** A10.
- **Footsteps:** F06, F16, F24, F26, F28, F39, F42, F43.
- **Other one-shots:** ringtone X04, gate bell X02/X03, toilet flush F31.

If you upload recordings, I can swap any of these in as new versions without touching the rest.

## Not done / limits

- **I have not listened to the mix.** Everything above is measurement; the listening judgement is yours.
- **Sample rate:** the narration source is 24 kHz, so the voice has no content above 12 kHz. The delivery is 48 kHz.
