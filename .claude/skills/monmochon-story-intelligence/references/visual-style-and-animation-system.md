# Monmochon Visual Style and Animation System

This is the default visual identity for Monmochon unless the user explicitly approves a change. It supersedes earlier exploratory suggestions of semi-realistic 2D, motion-comic hybrid, 3D or other styles.

## 1. Locked visual direction

**Mature Cinematic 2D Vector Story Animation.**

The reference point is accessible, clean 2D vector/cartoon storytelling, deliberately matured for psychological drama. Preserve the clarity and production efficiency of vector characters, but avoid a children's-cartoon tone.

### Character language
- Adult, believable human proportions; stylized rather than photorealistic.
- Clean, moderately weighted outlines and readable silhouettes.
- Distinctive, repeatable facial structure, hairstyle, clothing and proportions for every recurring character.
- Expressive eyes, brows and mouth; nuanced sadness, guilt, anger, fear, hesitation and affection.
- Emotion should be legible without exaggerated comedy faces.
- Build reusable expression, pose and gesture variants; do not redesign a character from scene to scene.
- Bengali/Bangladeshi everyday clothing, homes, streets, objects and social details when the story calls for them. Avoid generic cultural shorthand and stereotypes.

### Environment and colour
- Backgrounds can be more detailed than characters, but remain stylistically coherent and reusable.
- Default palette: muted navy, charcoal, slate grey, beige, warm brown and restrained amber.
- Let colour follow the emotional beat: warm memory, neutral everyday life, cool isolation, restrained contrast for tension. Do not make every scene dark.
- Use cinematic composition, motivated light sources, shadows, negative space and depth.
- Rain, fog, dust, window light and other atmosphere are subtle accents, not constant decoration.

### Motion language
- Prioritize deliberate, restrained motion: blinking, breathing, eye-lines, head turns, hand gestures, posture shifts and purposeful walking.
- Use slow pans, push-ins, pull-backs, parallax and carefully timed cuts to support the emotional beat.
- Use close-ups for internal conflict, reaction shots for relationship tension, wide shots and negative space for isolation, and inserts for meaningful objects.
- Lip-sync only where spoken dialogue exists; narration does not require every character to move their mouth.
- Avoid random motion, constant camera movement, excessive effects and transitions that compete with the story.
- A still composition with subtle animated details is acceptable when it is an intentional cinematic choice, but a sequence of still images with only generic zooms is not a substitute for animation.

## 2. Explicit exclusions

Do not default to anime, Pixar/Disney-like 3D, photorealistic AI video, childish proportions, bright preschool palettes, slapstick expressions, generic motion-comic panels, or unrelated stock footage. Do not drift into semi-realistic painterly character art as the default. A special sequence may use a distinct treatment only when it serves the story and does not break the channel identity.

## 3. Reusable asset bible

Create and maintain a visual bible for each project:
- character IDs and approved model sheets;
- front/three-quarter/side views where useful;
- approved proportions, face geometry, hair, clothing and colour tokens;
- expression library and reusable poses/gestures;
- location/background library and lighting variants;
- prop designs and continuity notes;
- scene palette and camera-language rules.

Keep assets modular (for example SVG components or equivalent vector layers). Prefer parameterized expressions and poses over redrawing characters for every shot. Record any intentional changes such as costume, age, injury, time period or emotional state.

## 4. Claude Code production architecture

When the user is building the animation workflow with Claude Code, recommend a code-driven, inspectable pipeline rather than promising that Claude Code itself is an animation renderer.

Preferred implementation where appropriate:
- Claude Code: coding agent that builds, edits, runs and tests the project; it is not itself the rendering engine.
- Remotion + React + TypeScript: scene composition, timelines, reusable animation components and deterministic video rendering.
- SVG: vector characters, props, backgrounds and layered artwork.
- CSS/React animation or suitable timeline utilities: controlled character and camera motion.
- FFmpeg: final encoding, audio handling and media inspection.

**Bundled renderer (working default).** The skill ships a code-drawn renderer, `scripts/render.py` with the drawing kit `scripts/kit.py` (Python, Skia, FFmpeg), driven by a `shots.json` scene-data file timed to the real narration. It already covers most of this bible: adult proportions, fixed cast per video, expression library, inserts, motivated light, restrained motion and camera moves. It also draws clean dark outlines, pop-in speech bubbles and text cards, simple mouth movement for spoken dialogue and split screens. Its known gaps are no phoneme-accurate lip-sync and no in-shot sitting/standing or side views. Use it by default and follow `references/video-rendering.md`; move to the Remotion stack below when the user wants those gaps closed or a richer asset system.

Inspect the user's existing project and current official documentation before choosing versions or installing dependencies. Do not assume a paid service, API, voice provider, image generator or connector is available. Keep narration/audio inputs swappable and support manually supplied files first.

## 5. Script-to-scene contract

Convert an approved Bengali script into scene records with at least:
- scene ID and duration based on actual narration/audio;
- exact narration/dialogue range;
- dramatic function and emotional intention;
- character IDs, expression, pose, action and eyeline;
- location, time of day, props and continuity constraints;
- shot size, camera position/movement and transition;
- palette/lighting/atmosphere;
- audio cues, subtitles and asset references.

Use a structured data format (JSON or TypeScript types) so stories are data-driven and the animation engine is not hardcoded to one sample story. Validate timing, missing assets and unknown character IDs before rendering.

## 6. Build and approval sequence

Do not attempt a fully automated long-form video before the visual system is approved. Use this sequence:
1. Inspect the existing repository and explain the implementation plan before destructive changes or major dependency installation.
2. Produce a visual prototype: three distinct adult characters, one Bengali home interior and a 10–15-second scene.
3. Review character readability, cultural details, expressions, lighting and motion; revise before locking model sheets.
4. Build reusable character, background, prop, camera and transition components.
5. Add script-to-scene data, narration timing, subtitles and audio mixing.
6. Produce one polished 60–90-second psychological-story sample.
7. Render, inspect actual frames and full playback/audio where tools permit; fix defects and report checks honestly.
8. Only then generalize to repeatable long-form and Shorts workflows.

A useful first prototype premise: a middle-aged Bengali man sits alone beside a rainy-night window, studies an old photograph and struggles with guilt over a past mistake while his wife sleeps in another room. Convey regret through eyes, posture, composition, light and meaningful objects—not explanatory dialogue alone.

## 7. Quality gate

Reject or revise outputs that show character drift, childish design, inconsistent clothing/props, malformed vector shapes, emotionless faces, robotic movement, lip-sync without dialogue, random scene changes, overused camera motion, cultural inaccuracies, unreadable Bengali text or slideshow-only presentation. Review representative frames and actual playback; do not claim motion/audio quality from a single still. Keep a style sheet and approved reference frames in the project so every new story follows the same identity.
