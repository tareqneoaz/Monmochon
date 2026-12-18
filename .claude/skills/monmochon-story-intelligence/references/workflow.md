# Workflow, Stage Gates and State Handling

Contents: 1 Stage map · 2 Command prerequisites · 3 Decision ledger and change control · 4 State files · 5 Script-delivery protocol · 6 Resuming a project

## 1. Stage map

This stage map is authoritative and matches the sequence in `SKILL.md` and `README.md`.

| Stage | Name | Input | Output | Exit criteria |
|---|---|---|---|---|
| 0 | Context and project state | user goal, conversation, files, ledger, tools | context and capability summary | current stage and existing approvals identified |
| 1 | Research | public sources and/or user data | evidence base and source log | evidence labels, dates and access limits recorded |
| 2 | Topic discovery | research brief, audience needs, archive | 12+ distinct candidates | candidates differ in human situation and dramatic engine |
| 3 | Topic selection (G1) | scored candidates | one winner and runner-ups | winner passes critical gates; user approval or auto-run decision logged |
| 4 | Story development | selected topic | 15-field opportunity and originality risk | protagonist, objective and conflict are viable |
| 5 | Story architecture (G2) | approved opportunity | beat sheet, character arcs, retention and payoff maps | causal structure and ending direction approved |
| 6 | Scriptwriting | approved architecture | complete Bengali script and narration copy | script follows approved structure; count and duration are labeled accurately |
| 7 | Script audit (G3) | complete script | scorecard, failures and revisions | no unresolved critical story/language/sensitivity failure |
| 8 | Packaging lock | approved script | title and thumbnail direction plus publishing copy | promise integrity checked and direction approved |
| 9 | Production lock and planning | approved script and packaging | production approach, scene plan, audio plan, asset/rights register | approach approved; unresolved dependencies visible |
| 10 | Render and audio QC | finished render and available inspection tools | visual, playback/audio and technical report | critical checks pass or prioritized fixes remain; uninspectable items are NOT CHECKED |
| 11 | Publishing preparation | QC-approved render and metadata | final publishing package | chapters match final runtime; rights, credits and disclosures reviewed |
| 12 | Performance review and learning | supplied analytics and audience feedback | diagnosis, learning record and next experiment | evidence and uncertainty recorded; next action selected |

G1, G2, G3, packaging lock and production lock apply in stage-gated mode. In auto-run mode, record the same decisions as automatic decisions; never label them as user approvals. A user may request any single stage without being forced through the entire pipeline, but dependencies and provisional status must be stated.

## 2. Command prerequisites and what to do when they are missing

Derive missing prerequisites from available context instead of asking. Flag each assumption at the top of the output.

| Command | Needs | If missing |
|---|---|---|
| DISCOVER | research tools or user data | Mode B or C (see research-methodology.md) |
| AUTO TOPIC | same as DISCOVER, plus archive if available | run a lighter research pass; generate and score anyway, with evidence caps |
| DEVELOP | a selected topic | if a topic is in the conversation, use it; else run AUTO TOPIC first |
| STORY ARCHITECTURE | a developed opportunity | run DEVELOP inline, keep it short |
| WRITE SCRIPT | approved concept + architecture | stage-gated: build concept and architecture and stop at G2. Auto-run: build them and continue. If the user supplied their own concept, use it and build only the architecture |
| REVISE | the existing script/section and the complaint | ask only if the target text is not available |
| AUDIT | a script | none; audit what exists, even a partial draft |
| PACKAGE | a script or concept | package from the concept; note that promises must be verified against the finished script |
| ARCHIVE CHECK | archive or index | say so plainly; check only against supplied references |
| VIDEO REVIEW | metrics | request the exact exports (assets/data-pack-request-template.md) |
| LEARN | a review or feedback | run VIDEO REVIEW first if data exists |
| NEXT STORY | ledger and/or learning log | work from whatever exists; say how thin the base is |

## 3. Decision ledger and change control

Record in the ledger every item the user approves or the user-requested auto-run commits to: topic, pillar, working title, protagonist, central conflict, central question, ending direction, structure choice, approved title and thumbnail. Use `assets/decision-ledger-template.md`.

Change control:
- An approved item changes only on the user's request, or when an audit finds a critical failure that cannot be fixed without it.
- In the second case, explain the problem, give the smallest change that fixes it, and ask approval (auto-run: apply it and flag it clearly at the top of the output).
- REVISE changes only what the request or the failed gate touches. List what you left unchanged.

## 4. State files

Templates live in `assets/`. Keep them short; they exist so the next session does not re-ask or re-research.

| File | Purpose |
|---|---|
| project-context.md | channel facts, available tools, current stage, user preferences about workflow |
| production/audio-qa.md | voice source, processing chain, cue-sheet status, mix target, measured QA results and unresolved issues |
| decision-ledger.md | approved decisions with dates |
| learning-log.md | learning records from VIDEO REVIEW and LEARN |
| archive/archive-index.json | output of scripts/archive_index.py |
| archive/fingerprints.csv | structural fingerprint per story (columns in assets/archive-fingerprint-schema.md) |
| research/source-log-YYYY-MM-DD.md | every source consulted, with observation date |

## 5. Script-delivery protocol

A 3,000-4,500-word Bengali script is long. Plan for it so it does not degrade.

1. **Confirm inputs:** approved concept, beat sheet with word budgets per beat, character sheet, voice and register decisions (read bengali-language-quality.md).
2. **Write in beat order**, a few beats at a time, appending to one file. Before each batch reread the previous batch's last paragraph and the open-loop list so continuity and payoffs stay intact.
3. **Do not pad to hit a word count.** Length targets are 25-35 minutes and about 3,000-4,500 words; the story decides the real length. Estimate duration with scripts/script_stats.py (default 125 words per minute, adjustable; ask for the user's real narration pace once if known to matter) and label it approximate.
4. **Run the mechanical checks:** script_stats.py for length, repetition, stock phrases, English-letter tokens.
5. **Run the audit** (qa-checklist.md) as an editor reading cold, not as the author.
6. **Revise** failed gates and the weakest categories. At most two automatic revision rounds, then report what remains and why.
7. **Deliver** (when files are possible): `script-clean` (narrator-ready text only, no beat labels) and `script-annotated` (beat labels, open-loop markers, section word counts), plus the retention map and the audit scorecard. Offer a Word version only if the user wants one.
8. **Update the ledger** with the delivered version and any approved changes.

## 6. Resuming a project

At the start of a returning session, summarize in at most five lines: where the project stands, what is approved, what is pending, what the learning log says matters most, and the proposed next command. Then continue. Do not re-run completed stages unless the user asks.
