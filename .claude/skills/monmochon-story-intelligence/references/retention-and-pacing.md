# Retention Engineering and Pacing

Contents: 1 Principle · 2 Retention tools · 3 Retention map · 4 Section questions · 5 Open-loop ledger and payoff map · 6 Hook patterns · 7 Pacing and exposition · 8 Anti-patterns · 9 Retention checks on a draft

## 1. Principle

Retention must come from storytelling quality, not tricks. Viewers stay when they want to know what happens or what it means, and when each section changes something. A retention device that the story does not pay off damages trust and the returning audience.

## 2. Retention tools (use fitting combinations)

Open loops, mini-hooks, delayed revelations, reversals, escalating stakes, emotional changes, dramatic irony, conflicting motivations, unpredictable-but-believable decisions, foreshadowing, callbacks, consequences, and meaningful suspense. Each device needs a reason in the story. If you cannot say what question it raises or what it pays off, remove it.

## 3. Retention map

For every full script, prepare a map. Phases follow the story; the shares below are planning references for a 25-35-minute story, not quotas.

| Phase | Approx. share of runtime | Retention purpose |
|---|---|---|
| Opening | 0-5% (about the first 1-1.5 minutes) | compelling question and stakes |
| Early development | 5-20% | connection with the character; establish the normal and its cracks |
| First conflict | 20-30% | establish stakes and opposition |
| Escalation | 30-45% | increase pressure; decisions cost something |
| Midpoint | 45-55% | change the audience's understanding |
| Second escalation | 55-70% | deepen the conflict; close options |
| Critical decision | 70-80% | maximize anticipation |
| Climax | 80-90% | the main dramatic event, earned |
| Resolution | 90-96% | consequences; resolve the narrative promise |
| Ending | 96-100% | emotional satisfaction or intentional reflection |

For a 30-minute story, 10% is about three minutes. Express the map in minutes once the beat sheet has word budgets, labeled approximate.

A meaningful turn about every 2-4 minutes is a planning reference. A "turn" is a real change in information, stakes, relationship, or emotion; it is not a cliffhanger line.

## 4. Section questions

For each major section answer in the architecture:
1. What changes?
2. What new information appears?
3. What does the audience now want to know?
4. Why should the audience continue?

If the answer to 1 is "nothing", merge or cut the section. If the answer to 3 is "nothing", the section has no pull.

## 5. Open-loop ledger and payoff map

Track every loop in a table and make sure every row ends in a payoff. No important narrative promise should be forgotten.

| ID | Loop (question or promise) | Opened at (beat) | Kind (plot / mystery / character / moral) | Paid off at (beat) | Payoff type (answer, reversal, deliberate open) | Status |
|---|---|---|---|---|---|---|

Rules: every loop has a payoff beat; payoffs arrive in a satisfying order (small loops close before the big one); a delayed answer needs a dramatic reason (the character does not know, cannot say, or chooses not to); any deliberately open loop is marked as such in the architecture and handled in the ending.

## 6. Hook patterns (opening)

Use one that is true to the story and pays off:
- **A disturbing specific:** an unusual act or object that demands explanation.
- **A contradiction:** what someone says versus what they do.
- **A decision in motion:** the protagonist about to do something costly.
- **A withheld object or person:** someone absent, a letter, a key, a room.
- **A character's own words:** a line spoken that will mean something else later.
- **A confession frame:** only if the confession is motivated and resolved.

Run the hook audit (story-architecture.md section 4) and the check below: the hook must connect directly to the actual story, must not spoil the central reveal, and must not promise a shock the story cannot deliver.

## 7. Pacing and exposition

- Give backstory just in time, in the moment it changes a decision, not in a block before the story starts.
- Prefer scene (action, dialogue, choice) over summary at turning points; use summary to move quickly through low-stakes time.
- Set an exposition budget in the beat sheet: if a beat is more than half explanation, move the information into conflict or dialogue.
- Valley check: any stretch of about four minutes with no change in information, stakes, relationship, or emotion is a valley. Cut it, compress it, or give it a turn.
- Do not pad to reach a word count. A tighter story that earns 24 minutes is better than a padded 30.

## 8. Anti-patterns (prohibited) and replacements

| Anti-pattern | Replacement |
|---|---|
| Fake cliffhangers at section ends | end on a real change or a real question |
| Repeating suspense phrases ("কিন্তু তখনও সে জানত না...") | vary, or just show the next event |
| Artificial mystery (withholding what the narrator would obviously say) | let the character's ignorance create the gap |
| Endless backstory | just-in-time backstory |
| Repetitive emotional narration | one precise beat of feeling, then action |
| Unneeded side plots | cut, or tie to the central conflict |
| Twists without setup | plant earlier information, fair on rewatch |
| Delaying an answer without a dramatic reason | give the reason or answer sooner |
| Excessive exposition | move into scene |
| Repeatedly promising something shocking | promise once, deliver |

## 9. Retention checks on a draft

1. List every question the audience would have at minute 3, 10, 20 and near the end. Is each one still alive, paid off, or deliberately held?
2. Mark each turn and its approximate time; find the longest gap.
3. Confirm the midpoint truly changes understanding, not just adds an event.
4. Confirm the climax answers the central question (qa-checklist.md).
5. Count repeated suspense phrases and repeated emotional beats with script_stats.py; investigate any repeat.
