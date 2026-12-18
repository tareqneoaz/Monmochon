# Story 002 «অচেনা টাকা» — Stage 10 render check

File: `studio/videos/002-ochena-taka/video.mp4` (master, local only), checked 2026-12-18 by Claude.
Review copy sent to the owner: `video_share.mp4` (same picture and sound, CRF 23, 78 MB), because the master is over the 400 MB upload limit.
The owner watched the review copy and approved the film on 2026-12-18.

Statuses: **passed (checked)**, **passed (reported by user)**, **failed**, **not checked**.

## Pass A — Visual (stills)
Method: ffmpeg stills every 15 s across the whole film (50 frames), every 2 s through the first 32 s, stills at a render-segment join (3:05.3 / 3:05.5), at the gate scene (9:36.8) and at the end. All 103 shots were also checked one by one in the approved preview.

| Item | Status | Evidence |
|---|---|---|
| Opening pays off title A and thumbnail T1 | passed (checked) | Gate and the silhouette from 0:00; «এই বাড়িতে টাকা পাঠিয়েছে» at 0:08; the SMS «৳৬,০০০ ক্যাশ ইন» at 0:30. |
| No cut-off or overlapping text | passed (checked) | Captions sit in the bottom band; they pause while a bubble shows the same line. |
| Bangla text renders correctly (Hind Siliguri, joined letters) | passed (checked) | All sampled captions, bubbles, cards and phone screens. |
| Characters consistent (rigs, costumes) | passed (checked) | Same rigs for the whole film; red only on Rehana's phone. |
| Continuity matches the script's stage directions | passed (checked) | Checked shot by shot at preview; Jobeda stands on the step at the gate, as the script says. |
| Black edges or empty set areas | passed (checked) | Fixed before preview (camera clamped, veranda gap filled); none in the sampled frames. |
| Watermarks or unexplained symbols | passed (checked) | None; every asset is drawn in code. |
| Segment joins | passed (checked) | 3:05.3 and 3:05.5 are seamless. |
| Mobile readability of time cards | passed (checked), minor note | The cards («পাঁচ তারিখ», «শুক্রবার» …) are 40 px at 1080p: small but legible. The narration says each one too. |
| Minor look note | passed (checked), minor note | In the night phone-call shots (about 5:00–6:45) a soft phone glow sits over Rehana. It reduces contrast on her face but doesn't hide it. |

## Pass B — Playback and audio
I can't hear audio or watch video. The listening items rest on the owner's approval of the film; the rest are measurements.

| Item | Status | Evidence |
|---|---|---|
| Integrated loudness | passed (checked) | −15.0 LUFS (target −15) |
| True peak | passed (checked) | −1.2 dBTP (limit −1.0) |
| Loudness range | passed (checked) | 2.9 LU, steady for narration |
| Clipping | passed (checked) | Sample peak −1.17 dBFS; no Inf/NaN samples |
| Unintended silence | passed (checked) | Only silence over 2.5 s at −50 dB is 12:17.9–12:21.7, the planned end hold (3.8 s) |
| Captions match the spoken words and timing | passed (checked) | All 300 captions come from `captions.srt`, made from the voice's own timings (300 sentences), and are split into on-screen chunks of up to 4 words |
| Mouths move only on a character's own lines | passed (checked) | Driven by sentence numbers in `shots.js` |
| Narration intelligible and paced | passed (reported by user) | Narration approved earlier; film approved 2026-12-18 |
| Music and effects don't mask speech; clean transitions; no clicks, pumping or sibilance | passed (reported by user) | Test mix and film approved by the owner; not heard by Claude |
| Picture supports narration | passed (reported by user) | Film approved |

## Pass C — File and delivery
| Item | Status | Value |
|---|---|---|
| Resolution and aspect | passed (checked) | 1920×1080, 16:9 |
| Frame rate and frame count | passed (checked) | 24 fps, 17,800 frames |
| Duration | passed (checked) | 741.67 s (12:21.7) = audio 738.66 s + 3 s hold |
| Video codec | passed (checked) | H.264 High, yuv420p, about 4.5 Mb/s, faststart |
| Audio stream | passed (checked) | AAC-LC, 48 kHz, stereo, 192 kb/s |
| Full decode without errors | passed (checked) | `ffmpeg -v error -f null` reported none |
| Caption file for upload | passed (checked) | `captions.srt`, 300 cues, last cue ends at 12:17.9 |
| Rights | passed (checked) | Visuals drawn in code; Hind Siliguri is OFL; narration and sounds made on the owner's ElevenLabs plan (see the sound plan) |

## Verdict
**Gate CHECK passed.** There are no failed items and no open rights or safety issues. Two minor look notes, both judged acceptable, are recorded above.
Before publishing: the master and `final_audio_-15LUFS.wav` exist only in this temporary container; the owner should keep a copy.
