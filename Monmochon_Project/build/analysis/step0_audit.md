# Step 0 — Input and capability audit

Date: 2026-12-06. Every number below was measured with FFmpeg 6.1.1 (`ebur128`, `astats`, `silencedetect`) and NumPy.
No listening was done, so this is technical analysis only.

## Inputs

| Part | Source upload | Duration (s) | Format | Integrated | Sample peak | True peak | LRA | Pauses ≥0.6 s at −45 dB |
|---|---|---|---|---|---|---|---|---|
| s1 | e3888a97-s1.wav | 434.99 | 24 kHz, 16-bit, mono | −20.7 LUFS | −0.70 dBFS | **+0.3 dBTP** | 9.4 LU | 100 |
| s2 | 738f0bed-s2.wav | 562.18 | 24 kHz, 16-bit, mono | −22.4 LUFS | −0.37 dBFS | **+2.4 dBTP** | 8.7 LU | 136 |
| s3 | 0ba89a9f-s3.wav | 570.95 | 24 kHz, 16-bit, mono | −21.4 LUFS | −0.58 dBFS | **+1.3 dBTP** | 9.0 LU | 115 |
| s4 | 2103cc22-s4.wav | 639.75 | 24 kHz, 16-bit, mono | −22.4 LUFS | −0.98 dBFS | **+0.9 dBTP** | 9.2 LU | 170 |
| s5 | c6638f9e-s5.wav | 416.99 | 24 kHz, 16-bit, mono | −22.6 LUFS | −0.60 dBFS | −0.6 dBTP | 9.8 LU | 112 |
| **Total** | | **2624.86 (43 min 45 s)** | | | | | | |

The other measurements:

- **Clipped samples:** none in any part.
- **DC offset:** negligible (≤0.0004).
- **Noise floor during pauses:** about −73 dBFS, which means very clean, synthetic-TTS-like silence.
- **Speech starts right away:** s1–s4 have 0.00–0.02 s of lead-in, and s5 has 0.22 s. Each part ends with 0.20–0.36 s of trailing silence.
- **No 0.35 s digital-silence gaps:** `tts.py` puts these between chunks, so these files were probably not made by `tts.py`.
- **Loudness varies between parts:** the spread is 1.9 LU (s1 −20.7 vs s5 −22.6). Clip gain per part will even it out, which needs no compression.
- **True peak is above 0 dBTP in four parts:** these are inter-sample overs. They are handled at the master stage (gain plus a true-peak limiter set no tighter than needed).
- **Low sample rate:** at 24 kHz there is no voice content above 12 kHz. The 48 kHz delivery will be an upsample, with no extra detail added.

Originals: never modified. Read-only copies are in `input/parts/`, checked by SHA-256 (`input/SHA256SUMS`).

Script: no `script.txt` was uploaded with these files. Candidates are `input/script_original_upload.txt` (the story as first uploaded) or `scripts/script_pitoler_kouta_kamal_bhai.txt` (the version with fixes and tags). The audio content has **not been checked** against either one.

## Capabilities in this session

| Capability | Status |
|---|---|
| Read uploaded audio and text | Available |
| Python 3 + NumPy | Available |
| SciPy, soundfile, pyloudnorm | Unavailable. The package index is reachable, so these are small installs |
| FFmpeg / FFprobe 6.1.1 (ebur128, loudnorm, sidechaincompress, afir, afftdn) | Available |
| Render audio and create deliverables | Available. Files go to this project folder, which you can download from the app |
| Listen to audio subjectively | **Unavailable.** Technical measurement only |
| Bengali transcription (Whisper) | Unavailable now. Requires approval: faster-whisper plus a model download from Hugging Face (reachable) |
| Google AI (Gemini / Lyria) | Not connected. There is no key in this environment and no SDK installed. Free-tier eligibility for audio generation has not been verified, so no requests will be made |
| vidIQ sound-effect/music tools | Connected, but each use costs credits. Kept out of the $0.00 plan unless you approve |
| Licensed sound libraries (Freesound, etc.) | Not connected. An API key is needed |
| Procedural synthesis (NumPy + FFmpeg) | Available |

API spending so far: **$0.00**.
