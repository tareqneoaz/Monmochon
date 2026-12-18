# Monmochon (মনমোচন)

## Skill routing

- `monmochon-story-intelligence` (v2.3.4, in `.claude/skills/`) is the only skill for this channel. Use it for every Monmochon request: strategy, research, topics, story development, Bangla scripts, audits, titles, thumbnails, production planning, render checks, Shorts, publishing, analytics and next-story decisions, and production: SETUP, VOICE (ElevenLabs narration), SOUND, MIX, RENDER (code-drawn video, thumbnails, Shorts) and STATUS, run with the scripts in its `scripts/` folder.
- `monmochon-engine` has been retired and fully replaced by it. Never load or use `monmochon-engine`, even if it still appears in the skill list or a request names one of its commands (NEW, TOPIC, SCRIPT, VOICE, SOUND, VIDEO, PUBLISH, SHORTS, RESULTS, STATUS). Route those requests to `monmochon-story-intelligence` instead.
