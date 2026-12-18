# Monmochon Story Intelligence v2.3.5

An editorial, audience-intelligence, Bengali storytelling and production system for the Monmochon | মনমোচন YouTube channel. This release preserves the v2.0.0 editorial foundation and adds a dedicated Audio Engineering & Sound Design Engine.

## What's included

- Research integrity, Bengali audience methodology, competitor analysis and evidence confidence labels.
- **vidIQ-first YouTube intelligence:** use connected vidIQ for topic/keyword discovery and metadata optimization, with automatic native-research and metadata fallback when vidIQ access or credits are unavailable.
- Five editorial pillars, topic scoring and originality firewall.
- Dramatic story architecture, retention/payoff mapping and Bengali-language quality controls.
- Editorial approval gates G1/G2/G3, packaging lock and production lock, plus auto-run decision logging.
- Script audit, title/thumbnail packaging, Shorts and publishing preparation.
- **Locked visual identity:** Mature Cinematic 2D Vector Story Animation, with reusable adult character designs, expressive faces, atmospheric backgrounds, muted cinematic palette and restrained purposeful motion. Includes a visual bible and a Claude Code-friendly Remotion/React/TypeScript/SVG/FFmpeg implementation path.
- Scene planning, visual continuity, asset/licence tracking and render inspection.
- **Audio engineering:** recording/source assessment, voice direction, dialogue editing, noise control, EQ, de-essing, compression, music ducking/automation, foley/ambience, loudness and true-peak management, mastering, export and listening QA.
- **Production toolchain:** Bangla voiceover, sound effects and a per-episode score with the ElevenLabs API (cost dry run before every paid step), a narration-first mix to about -14 LUFS, and a code-drawn animated video renderer with thumbnails and vertical Shorts with burned-in Bangla captions.
- Analytics learning, archive continuity, portable project handoff and helper scripts.

## Directory structure

```
monmochon-story-intelligence/
├── SKILL.md
├── README.md
├── references/
│   ├── visual-style-and-animation-system.md
│   ├── audio-engineering-and-sound-design.md
│   ├── voice-and-sound-production.md
│   ├── video-rendering.md
│   ├── production-and-render-check.md
│   ├── workflow.md
│   ├── research-methodology.md
│   ├── topic-scoring.md
│   ├── story-architecture.md
│   ├── archive-and-originality.md
│   ├── retention-and-pacing.md
│   ├── emotional-design-and-sensitivity.md
│   ├── bengali-language-quality.md
│   ├── packaging.md
│   ├── analytics-and-learning.md
│   ├── qa-checklist.md
│   └── examples.md
├── assets/            templates, config.default.json, fonts/ (Hind Siliguri, OFL)
└── scripts/           editorial helpers + production toolchain:
                       setup_check.py, voice.py, sound.py, mix.py, render.py, kit.py, api.py, common.py
```

## Production toolchain

Runs on the user's own computer through Claude Code: Python 3.10+, ffmpeg/ffprobe with libass, `numpy`, `skia-python`, and the user's own paid ElevenLabs plan with the key in the workspace `.env` (never in chat). Order: `setup_check.py --init` → `voice.py` → `sound.py` → `mix.py` → `render.py --preview` → `render.py` → `--thumbnails` / `--short`. Every paid script dry-runs first and needs `--yes` after the user approves the figure. See `references/voice-and-sound-production.md` and `references/video-rendering.md`.

## Core workflow

Context → Research → Topic discovery → Winner (G1) → Develop → Story architecture (G2) → Script → Audit (G3) → Packaging lock → Production lock → Production → Render/audio QA → Publish → Review → Learn → Next story.

The skill can run a requested single stage or an end-to-end auto-run. In auto-run, decisions are logged as automatic decisions, not falsely represented as user approvals.

## Audio engineering workflow

The new audio reference separates:
1. source assessment and recording;
2. voice performance and pronunciation;
3. dialogue editing and noise cleanup;
4. EQ, de-essing, compression and automation;
5. scene-by-scene music, ambience, foley and SFX design;
6. narration-first mix and loudness management;
7. mastering, export and actual-file QA.

The sample stereo YouTube delivery starting point is approximately -16 to -14 LUFS integrated and no higher than -1 dBTP true peak. These are configurable working targets, not official YouTube requirements. The skill requires measurement and listening where tools are available and marks unavailable checks as NOT CHECKED.

## Important limitations

- Live research requires web access or user-supplied data. vidIQ features require the vidIQ connector to be connected and the relevant action to be available; when it is unavailable or credits are exhausted, the skill automatically falls back to native research and metadata generation. Native fallback does not reproduce paid vidIQ metrics.
- Private YouTube Studio analytics require user exports or a genuinely connected service.
- Archive checks are limited to the supplied archive and the capabilities of the index/fingerprint method.
- The model's Bengali self-audit cannot replace a native Bengali speaker's review of idiom, dialect and cultural nuance.
- Audio processing, listening, loudness measurement, video rendering and publishing depend on the tools and files actually available. The skill must not claim these actions were completed without evidence.
- Numerical scoring and loudness values are configurable starting points, not guarantees of performance or platform acceptance.
- Run the helper-script regression checks from the package root with `python scripts/test_skill.py`; these tests cover core calculations and selected input-validation cases, not every possible runtime environment.

## Version history

### 2.3.5
Speech bubble words are back to plain dark text with no outline.

### 2.3.4
Speech bubble words are white with a thin dark outline (thinner than the captions, so letters stay open).

### 2.3.3
Speech bubbles are smaller (text, padding, corners and tail) and their lines are balanced.

### 2.3.2
Text cards are smaller (about two-thirds of a bubble) and move on their own to a clear spot when they would cover a face or a held prop.

### 2.3.1
One screen layout for long-form and Shorts: burned-in captions in both (same style), hook band, caption band and bubbles/cards placed so they never overlap; captions pause under a speech bubble. New `render.py --test FIRST LAST` for a quick full-quality landscape test clip.

### 2.3.0
Renderer: clean dark outlines on characters and props (fast record-and-stamp method), pop-in Bangla speech bubbles and text cards burned in per shot, simple mouth movement for spoken dialogue, and split screen. All are optional per video and validated by `render.py --check`.

### 2.2.0
Added the production toolchain: ElevenLabs narration with sentence timings and captions, per-episode sound design and score, narration-first mix, and the bundled code-drawn renderer with preview sheets, thumbnails and Shorts (ported from the retired monmochon-engine). New commands SETUP, VOICE, SOUND, MIX, RENDER and STATUS; runtime target in the toolchain aligned to 25-35 minutes; visual bible now names the bundled renderer and its gaps.

### 2.1.3
Locked Monmochon to Mature Cinematic 2D Vector Story Animation, replacing earlier exploratory semi-realistic 2D/motion-comic guidance. Added a visual bible, reusable character/asset consistency rules, scene-data contract, motion language, exclusions, Claude Code + Remotion production architecture and staged prototype/approval workflow.

### 2.1.2
Added vidIQ-first topic/keyword research and metadata optimization, explicit metric/source labeling, and automatic native fallback when vidIQ is disconnected, unavailable or out of credits. No credit purchases or plan upgrades are authorized by default.


### 2.1.1
Aligned the detailed workflow stage map with the main end-to-end pipeline; unified audio/video QA status labels and evidence fields; expanded the versioned audio handoff manifest and conservative compressor starting guidance; removed false-positive archaic-register flags for ordinary Bengali words; added input validation to the topic scorer and archive indexer.

### 2.1.0
Added a dedicated Audio Engineering & Sound Design Engine; expanded production intake, dialogue processing, scene cue sheets, narration-first mixing, loudness/true-peak management, mastering/export, multi-device listening QA and audio-specific status reporting. Updated production and quality-control instructions while retaining the existing editorial and research system.

### 2.0.0
Expanded the original story-intelligence workflow into an end-to-end editorial and production system with approval gates, packaging and production locks, scene planning, asset/licence tracking, render inspection, Shorts, publishing preparation and portable continuation.
