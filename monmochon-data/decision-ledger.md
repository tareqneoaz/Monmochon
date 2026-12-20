# Decision Ledger

Record only decisions the user approved (or an auto-run committed). Never change an approved row silently.

| Date | Item | Decision | Status (approved / auto-committed / superseded) | Note |
|---|---|---|---|---|
| 2026-12-18 | Workflow | Use Story Intelligence v2.1.3, stage-gated (G1/G2/G3, packaging lock, production lock) | approved | user instruction |
| 2026-12-18 | Research spend | Up to 40 vidIQ credits for first research pass | approved | 25 spent |
| 2026-12-18 | Runtime target | 10–15 min (~1,300–1,900 words) | approved | user choice via question |
| 2026-12-18 | Stage 1 research spend | Lean plan, ~45 vidIQ credits | approved | 45 spent; balance 1,747 |
| 2026-12-18 | Topic (G1) | C2: widow receives money monthly from an unknown number | approved | user chose C2 over the C3 recommendation (all three tied at 8.1) |
| 2026-12-18 | Story 002 development | Opponent → mother-in-law (grief), pillar → Unspoken Truths | approved | stories/002/develop.md |
| 2026-12-18 | G2 story design | 11-beat architecture, ~1,740 words / ~14 min | approved | stories/002/architecture.md; "Approve and write" |
| 2026-12-18 | G3 script (v1) | Script 002, 1,579 words; audit PASS 8.0 | superseded | user chose REVISE with 11 editor notes |
| 2026-12-18 | G3 script (v2) | Revision round 2 + Jobeda confession split: 1,760 words ≈ 14.1 min; audit PASS 8.33; flash-forward hook without names | approved | user: "স্ক্রিপ্ট অনুমোদন"; stories/002/script.txt is the locked text |
| 2026-12-18 | Packaging spend | No vidIQ credits for packaging | approved | user: "ক্রেডিট ছাড়া শুরু" |
| 2026-12-18 | Packaging lock | Title A "বিধবার ফোনে প্রতি মাসে অচেনা টাকা, কে পাঠায়?" + thumbnail T1 (the gate, text "১৪ মাস পর"); B/C and T2 allowed only as same-promise tests | approved | user: "A আর T1 লক" |
| 2026-12-18 | Production lock | D1 ElevenLabs (monmochon-engine), D2 male narrator, D3 visual prototype first, D4 −15 LUFS / −1 dBTP | approved | user changed D1 (from Gemini) and D2 (from test both); each paid step still needs a quoted cost and a yes |
| 2026-12-18 | ElevenLabs connection | Key saved as a network secret on the personal "Monmochon" cloud environment; Creator plan, 105,214 credits left, no overage | approved | user: "ক্লাউডে যোগ করো" |
| 2026-12-18 | Voice audition | Sabbir only (Bengali-verified male, eleven_v4) | approved | 350 credits spent; balance ≈ 104,864 |
| 2026-12-18 | Narrator voice | Sabbir (ElevenLabs 7PQ3ZU3VrV7ztRHM5ME7) set in studio/config.json | approved | user: "Sabbir রাখো" |
| 2026-12-18 | Full narration | Sabbir + 7 delivery tags (tags.json); 4,378 credits actual (dry-run upper estimate 10,441); 12:19, 143 wpm | approved | user: "Add tags then generate"; listened and approved: "Narration approved" |
| 2026-12-18 | Sound plan | Signature: phone buzz (4×) → ring at the end; 3 beds, 16 effects, esraj + tanpura score (6 sections, 170 s), silences at 4:21 and 11:25; 5,553 credits spent | approved (generated) | studio/videos/002-ochena-taka/sound_plan.json |
| 2026-12-18 | Test mix / final audio | Test section 5:20–7:00 approved; full mix final_audio_-15LUFS.wav (−15.0 LUFS, −1.4 dBTP, 12:19) | approved | user: "Yes" |

## Change log
- 2026-12-18: ledger created at Stage 0.
- 2026-12-18: runtime and Stage 1 budget approved; Stage 1 + Stage 2 done; G1 recommendation recorded as pending.
- 2026-12-18: G1 approved (C2). Stage 4 DEVELOP drafted.
- 2026-12-18: DEVELOP approved; Stage 5 architecture drafted; awaiting G2.
- 2026-12-18: G2 approved. Stage 6 script written; Stage 7 audit PASS (1 revision round); awaiting G3.
- 2026-12-18: G3 REVISE by user (script-editor notes). Round 2 applied; awaiting G3.
- 2026-12-18: G3 approved. Script locked (stories/002/script.txt). Next: Stage 8 packaging; production waits for the production lock.
- 2026-12-18: Stage 8 packaging drafted without vidIQ; awaiting packaging lock.
- 2026-12-18: Packaging lock approved (A + T1). Next: Stage 9 production plan → production lock.
- 2026-12-18: Stage 9 production plan drafted (plan only, nothing generated); awaiting production lock.
- 2026-12-18: Production lock approved with the user's D1–D4. Next: ElevenLabs setup and male-voice audition on the user's machine.
- 2026-12-18: ElevenLabs connected; Sabbir audition generated (350 credits). Awaiting the user's listening verdict.
- 2026-12-18: Sabbir chosen. Full narration dry run: up to 10,379 credits (account shows 105,060 left). Awaiting approval.
- 2026-12-18: Narration generated (12:19). CLAUDE.md added with standing rules.
- 2026-12-18: Narration approved by the user (12:19). Timings in timings.json are now the master timeline.
- 2026-12-18: Sounds and score generated (5,553 credits). Full mix made; engine mixer stopped at −21.1 LUFS, so a gentle compressor (2.5:1) + two-pass loudnorm brought it to −15.0 LUFS, −1.4 dBTP. Test section 5:20–7:00 sent; awaiting the user's listening notes.
- 2026-12-18: Test mix approved. Full mixed audio sent to the user. Next: the visual prototype.
- 2026-12-18: Visual prototype made, no credits: 15 s gate scene (576.8–591.8 s, sentences 226–231), hand-built SVG + Playwright frames + ffmpeg, with the approved mix. Code in prototype/ (scene.js, render.js); the MP4 and stills were sent to the user. The engine's render.py (skia, not installed here) was not tried. Awaiting the user's review of the look and the D3 pipeline choice.
- 2026-12-18: The owner supplied a standing visual style brief (saved as monmochon-data/visual-style-brief.md, linked from CLAUDE.md). Prototype v2 made to it: outlines, Hind Siliguri captions, one speech bubble ("আপনার দোষ আমি রাখি না।"), Rehana's maroon muted (red is for the Hero Prop only), and Jobeda now standing on the veranda step as the script says (v1 had her sitting). Sent to the owner; awaiting the look review and the D3 choice.
- 2026-12-18: Owner approved the v2 look. **D3 locked: hand-drawn SVG scenes** (prototype renderer), not the engine's render.py. Shot list drafted from the real timings (103 shots, avg 7.2 s; 6 bubbles, 7 time cards, 3 phone screens) in stories/002/shot-list.md. Proposed Hero Prop: Rehana's phone with a muted red back. Awaiting shot-list approval before building rigs and sets.
- 2026-12-18: Owner approved the shot list (103 shots) and the Hero Prop: Rehana's phone with a muted red back. Building rigs and sets next (no paid tools).
- 2026-12-18: Film kit built (studio/film: core, rig, sets, props, film, render) and all 103 shots coded in studio/videos/002-ochena-taka/shots.js. Preview checked shot by shot; fixed black edges past the set (camera now clamped), a gap under the veranda, a lighting bug that put Jobeda's window beam and a heavy phone glow over Rehana's room, and the ending (the last line was spoken inside the fade: the film now holds the final picture 3 s past the audio, then fades). Preview sheets (9 pages) sent to the owner; full render waits for approval.
- 2026-12-18: Owner approved the preview. Full render done, no credits: video.mp4, 12:21.7 (741.7 s), 1920×1080, 24 fps, 17,800 frames, audio −15.0 LUFS / −1.2 dBTP (final_audio_-15LUFS.wav padded with 3 s of silence for the end hold). Frames checked at a segment join, at the gate scene and at the end. The master (416 MB) is over the 400 MB upload limit, so the owner got video_share.mp4 (CRF 23, 78 MB). Both stay local only. Next: owner review, then the Stage 10 render check and Stage 11 publish.
- 2026-12-18: Owner approved the film. Stage 10 render check **passed** (stories/002/render-check.md): stills every 15 s plus the opening, segment join and end; −15.0 LUFS, −1.2 dBTP, LRA 2.9 LU, the only silence is the planned 3.8 s end hold; 1920×1080, 24 fps, 17,800 frames, H.264 + AAC 48 kHz stereo, full decode clean. Listening items are marked "reported by user". Two minor look notes accepted (small time cards, soft phone glow in the night calls). Next: Stage 11 publish pack, awaiting the owner's go-ahead.
- 2026-12-18: Stage 11 publish pack prepared (studio/videos/002-ochena-taka/upload.md), no credits. Title A (locked) with tests B and C; thumbnails T1 (main: night gate, Nasir as silhouette, dropped torch, Rehana's back, text «১৪ মাস পর») and T2 (test: Rehana lit by the red phone, «অচেনা নম্বর»), both drawn with the film kit (studio/film/thumb.js) and checked at phone size. Description with fiction line and content note; the spoiler-bearing question is moved to the pinned comment. Chapters taken from the real timings but recommended off for the first upload. Tags are not vidIQ-checked. Altered-content disclosure checked against YouTube Help today: recommend "No" (clearly animated, stock TTS voice, no real-person likeness), and re-read the Studio question at upload. Nothing uploaded. Awaiting the owner's approval of the pack.
- 2026-12-18: Owner approved the Stage 11 publish pack (upload.md, thumbnails T1 and T2). The owner uploads; Claude doesn't. After publishing, add the archive line to studio/archive.txt. Stage 12 waits for the 7-day and 28-day Studio figures.
- 2026-12-18: Shorts plan drafted (stories/002/shorts-plan.md): S1 opening incident (s6–21, 44.8 s), S2 Friday ultimatum (s43–65, 48.3 s), S3 night call ending before the name (s107–116, 27.2 s); alternative S3 is Jobeda's date clue (s29–37). Native 1080×1920 from the SVG kit, cut from the approved mix, no cost. Awaiting the owner's choice.
- 2026-12-18: Shorts S1–S3 made at no cost: native 1080×1920 vertical mode in the film kit (film.vframe, studio/film/shorts.js; config in videos/002-ochena-taka/shorts.js). Each clip is held to its own sentences (no flashes from neighbouring shots), with framing set per shot. Measured S1 46.4 s / −14.7 LUFS / −1.4 dBTP, S2 49.9 s / −14.6 / −1.3, S3 28.8 s / −15.6 / −1.5. S3 ends before the name appears. The clips are git-ignored (studio/videos/*/shorts/) and were sent to the owner. Titles and description added to upload.md.
- 2026-12-18: Owner approved Shorts S1–S3. Story 002 production is complete. Waiting on the owner's upload (then the archive line goes into studio/archive.txt) and the 7-day and 28-day Studio figures for Stage 12.
- 2026-12-18: Owner asked for a new thumbnail from their own brief: T4 «টাকা আসে, নাম নেই!» (Rehana in a dark doorway lit by the phone, three gossiping silhouettes, ৳ and unknown-caller badge). Drawn with the film kit (studio/film/thumb_t4.js) in Hind Siliguri Bold (OFL, added to prototype/fonts) slanted. Kept to the style brief: «নাম নেই!» in amber #FFD166, not red (red is only for the phone), and Rehana in her film costume, not a white sari, so the thumbnail matches the video. Packaging lock is still title A + T1; whether T4 replaces T1 or is tested against it is the owner's call.
- 2026-12-18: Full-quality upload copy sent: video_master_upload.mp4 (2-pass x264, 4.1 Mb/s video, 380 MiB, 1920×1080, 24 fps, 17,800 frames, −15.0 LUFS / −1.2 dBTP, SSIM 0.993 against the master over a 5 s sample). The 416 MiB master itself is over the 400 MiB upload limit and was not sent.

- 2026-12-18 — Thumbnail T5 made from the owner's revised brief (`studio/videos/002-ochena-taka/thumbnail_T5.jpg`, built by `studio/film/thumb_t5.js`). One continuous night scene: Rehana in a pale-grey sari (differs from her film costume, as the owner asked), cyan phone light on hands and face with no halo, warm rim on the outer edge, three blurred villager silhouettes (one pointing) against amber courtyard light, ৳ / avatar / «?» popup, headline «টাকা আসে, / নাম নেই!» in white and gold (red stays reserved for the Hero Prop). Whether T5 replaces T1 or is A/B tested against it is still the owner's call.
- 2026-12-18: Owner chose to A/B test T5 against T1 (YouTube "Test & compare", thumbnails only, title A fixed). Packaging lock is now title A + a T1/T5 thumbnail test; T2 is a spare. upload.md updated.

## Story 003
- 2026-12-20: Owner typed IDEA → Story 003 opened at Stage 0. Context read: 2-day-old research (discover-2026-12-18, Mode B), 13 scored candidates from 2026-12-18 (C3 scored highest but story 002 used C2), archive now 2 stories (fingerprint 002 added). vidIQ: +50 free daily credits claimed, balance 1,792. No paid research approved yet.
- 2026-12-20: Owner approved 25 vidIQ credits; spent 25 (balance 1,767). Research: research/source-log-2026-12-20.md. Migrant-family stories now observed on YouTube; sibling-inheritance breakout shows viewers test the logic of fairness.
- 2026-12-20: Stage 2 for Story 003: 17 candidates scored (topics/scores-2026-12-20.md). Recommended C3 (mother finds stolen factory cash under her son's mattress the night before his Romania flight; her friend's son is jailed for it), 8.2, tie with N2 broken on drama and pillar balance. Awaiting G1.
- 2026-12-20: Owner approved G1: C3. Stage 4 DEVELOP drafted (stories/003/develop.md): Anowara, Rasel, Kulsum, Bappi, Harun; rice mill; Rasel guilty, Bappi innocent; recommended climax: at 5 a.m. she makes hiding impossible and Rasel returns the money with her; bittersweet cost. Alternative harsher ending listed. Awaiting review before Stage 5 architecture (G2).
