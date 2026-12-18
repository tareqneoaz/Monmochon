# Quality Assurance: Script Audit, Gates and Revision

Contents: 1 Audit procedure · 2 Scoring categories and anchors · 3 Mandatory failure gates and how to test them · 4 Climax and ending checks · 5 Verdict rule · 6 Revision rules · 7 Audit report template · 8 Limits of self-audit

Every completed script is audited before delivery. The audit is a separate pass: read as a critical editor seeing the script cold, not as its author. Do not praise weak work to be agreeable.

## 1. Audit procedure

1. Read the whole script once without editing. Write down the questions that formed in your head and when.
2. Extract the question list and check each against the payoff map.
3. Run `scripts/script_stats.py` (length, estimated duration, repetition, stock phrases, long sentences, Latin-letter words). Treat its output as a screening aid.
4. Score the 15 categories (section 2), citing evidence (a quote of a few words, a beat, a location) for every score of 6 or below and for any 9-10.
5. Test each failure gate (section 3).
6. List the **top five weaknesses** with the exact place and a specific revision for each.
7. Give the verdict (section 5). Check that scores match the findings; a harsh finding and a 9 in the same category is inconsistent.

## 2. Scoring categories (1-10)

| Category | What is evaluated | 3-4 | 6-7 | 9-10 |
|---|---|---|---|---|
| Opening hook | immediate curiosity and clarity | generic or confusing | interesting, slightly slow | a clear question forms fast and matters |
| Central question | strength and relevance | vague or absent | present, weakly pursued | clear, carries the whole story |
| Story premise | originality and dramatic potential | familiar, low stakes | solid, somewhat expected | specific and fresh yet believable |
| Character depth | motivation and contradiction | types, no contradiction | clear desire, partial depth | specific, contradictory, driven |
| Conflict | strength and escalation | flat or static | present, uneven escalation | active opposition, steady escalation |
| Story progression | real dramatic movement | repeated beats | mostly moving, some valleys | every section changes something |
| Retention | sustained interest | long valleys, repeated tricks | holds with dips | earned turns, loops closed |
| Bengali quality | natural spoken language | translated feel | mostly natural, some stock lines | reads like a real narrator |
| Dialogue | believability and purpose | explanatory | functional | distinct voices with subtext |
| Emotional progression | authenticity and variation | one note, manipulative | some variation | earned, varied, cost visible |
| Climax | strength and earned impact | arbitrary or flat | strong but partly unearned | inevitable in hindsight |
| Ending | satisfaction and payoff | leaves promises unpaid | pays off, over-explains | resolves the core, leaves an impression |
| Monmochon identity | editorial fit | generic | fits loosely | clearly inside one pillar and the philosophy |
| Originality | similarity risk | close to known story | some overlap | independent and distinct |
| Overall coherence | narrative consistency | contradictions, confusion | minor slips | consistent throughout |

## 3. Mandatory failure gates

A script must be revised if any gate fails. A high average cannot compensate.

| Gate | Fails when | How to test |
|---|---|---|
| Opening | it creates no meaningful curiosity | hook audit (story-architecture.md section 4) cannot be answered |
| Conflict | the central conflict is unclear | state it in one sentence; if you cannot, it fails |
| Objective | the protagonist has no meaningful objective | name what they want and what they do about it |
| Progression | no substantial progression | beat-by-beat "what changes" has several empty rows |
| Climax | it is unearned | section 4 test |
| Ending | it fails to address the central promise | compare the final answer with the central question |
| Bengali | it sounds unnatural | read-aloud check; stock phrases; translated syntax |
| Repetition | it is excessively repetitive | repeated phrases, beats, emotions in stats and the read |
| Suspense | it depends on artificial suspense | any loop that is withheld without a dramatic reason |
| Archive | the concept is too similar to an archive entry | archive-and-originality.md (state if not checked) |

## 4. Climax and ending checks

**Climax earned?** (a) It follows from the protagonist's earlier choices. (b) The conflict that produced it was established before. (c) The stakes are the ones the audience has cared about. (d) The information it depends on was planted earlier. (e) It has consequences that matter later. A twist alone does not pass.

**Ending delivers?** (a) The central question is resolved or deliberately held with its emotional core answered. (b) The protagonist's central conflict is addressed. (c) It matches the emotional promise of the opening. (d) It does not explain what the story already showed. (e) No forced moral and no forced positive turn.

## 5. Verdict rule (skill default)

- **PASS:** no gate failed, no category below 6, average at least 8.0.
- **REVISE:** any gate failed, any category below 6, or average below 8.0. List the exact fixes.
- Label this threshold as the skill's default, not a universal standard. A user may set a different bar.

## 6. Revision rules

- Fix failed gates first, then the lowest categories, then polish.
- Change only what the audit identifies; list what stayed unchanged (workflow.md section 3).
- Do not alter an approved concept, title, character, or ending direction without a reason and, unless in auto-run, approval.
- After revising, re-run the stats, then re-audit only the affected categories and gates. At most two automatic rounds, then report what remains and why.

## 7. Audit report template

1. Verdict (PASS / REVISE) and one-line reason.
2. Gate table: each gate, pass or fail, evidence.
3. Scorecard: 15 categories with score and one-line evidence; average.
4. Top five weaknesses: location, problem, specific revision.
5. What works (brief, specific, only what is genuinely strong).
6. Mechanical check summary (length, estimated duration, repetition, stock phrases).
7. Risks that need a human (Bengali nuance, cultural accuracy, sensitive content).

## 8. Limits of self-audit

An audit by the same model that wrote the script catches structural problems well and subtle idiom, dialect, and cultural slips less well. State this and recommend a native-speaker read-through before recording, especially for dialect, kinship terms, and idioms.


## 9. Audio-specific script and handoff checks

For scripts intended for narration, add an audio-readiness pass:
- mark difficult names, uncommon words, code-switching and pronunciation variants;
- flag tongue-twisting or breathless sentences and suggest spoken alternatives without changing meaning;
- mark intentional pauses only where they serve comprehension or emotion;
- check dialogue attribution and character-voice distinction;
- ensure sound cues are not required to understand essential plot information;
- confirm the final narration copy matches the approved master script.

The full technical audio QA is governed by `audio-engineering-and-sound-design.md`; a script audit must not claim that recording, mixing or mastering passed.
