# Example Input / Output Cases

Contents: 1 DISCOVER with tools · 2 DISCOVER without tools · 3 AUTO TOPIC · 4 DEVELOP · 5 Hooks · 6 AUDIT · 7 ARCHIVE CHECK · 8 VIDEO REVIEW · 9 Inspiration story · 10 HELP

These show the **shape** of outputs. Anything in square brackets is a placeholder to be filled from real evidence. Nothing here is real market data, and the premise in section 4 is a format demonstration, not a recommended topic. Never copy placeholder values into a real report.

## 1. DISCOVER with research tools

Input: `DISCOVER`

Output shape:
- **Limits box:** Mode A. Windows covered: [7 / 30 / 90 days]. Sources read: [N pages]. Could not access: [list]. No private analytics available.
- **Demand map**

| Subject | Class | Evidence (OBSERVED) | Confidence |
|---|---|---|---|
| [subject] | [High-demand / Emerging / Evergreen / Oversaturated / Underserved / Weak] | [channel A video, date, views vs channel baseline; channel B ...; channel C ...] | [High / Medium / Low] |

- **Why it works (INTERPRETATION / HYPOTHESIS):** [human situation, central question, emotional experience, conflict, unmet expectations in comments].
- **Gaps and saturation:** [...].
- **Next step:** `AUTO TOPIC` to select one, or `COMPETITOR ANALYSIS` to go deeper.

Note: a subject supported by fewer than three independent channels is labeled "tentative signal".

## 2. DISCOVER without tools (TEST 9 behavior)

Input: `DISCOVER` (no web or research tools, no files)

Good response: states plainly that live YouTube research is not possible in this conversation, so current trends cannot be reported and none will be guessed. Offers (a) an evergreen opportunity map by pillar labeled "not current-market evidence"; (b) the data-pack request (10-15 recent Bengali storytelling video links with views and dates, comment screenshots, the channel's own Studio exports) so the next run can be evidence-based; (c) a direct next step. It must not list "trending now" topics, view counts, or competitor numbers.

## 3. AUTO TOPIC

Input: `AUTO TOPIC`

Scoring computation (hypothetical scores, to show the arithmetic): Candidate A: demand 7, drama 8, emotion 7, curiosity 8, retention 7, identity 9, originality 6 gives 7.5 on the weighted scale. Candidate B: 9, 6, 8, 7, 6, 7, 5 gives 7.1. A wins unless a gate fails. If candidate B had audience evidence only as a tentative signal, its demand score would be capped at 6.

Output shape: the winner card from `topic-scoring.md` section 9, followed by a table of the other top candidates with one-line reasons they lost. The user is not asked to choose.

## 4. DEVELOP (format demonstration)

Input: `DEVELOP` after a topic was selected.

| Field | Example content (format only) |
|---|---|
| Working title | [provisional] |
| Primary pillar | Moral Dilemmas |
| Core human situation | A retired post-office clerk secretly mails money every month to an address his family does not know |
| Protagonist | Rahman, 64, a quiet man whose habits his family stopped noticing |
| Objective | keep the payments secret until he can make one last amends |
| Central conflict | his son, who now manages the household accounts, starts asking where the money goes |
| Opposing force | the son's need for control and Rahman's own pride and shame |
| Psychological dimension | he can confess to a stranger but not to the people he loves |
| Emotional stakes | his family's respect for him versus his own peace |
| Dramatic contradiction | to repair a wrong he must keep committing a smaller deception |
| Central audience question | who is receiving the money, and what does Rahman owe them? |
| Potential revelation | the recipient has known who he is for years |
| Possible climax | Rahman must choose between a lie that protects his family and a truth that costs him their trust |
| Ending direction | quiet realization, not a punishment or a pardon |
| Why Monmochon | a hidden moral weight carried silently inside a family |

Then an originality risk note: what was compared, level, and a concrete differentiator.

## 5. Hooks

Weak (fails the hook audit):
"মানুষের জীবন বড় অদ্ভুত। আজ আমি আপনাদের একটি গল্প শোনাব।"

Stronger (disturbing specific, with an information gap; the story must pay it off):
"রহমান সাহেব প্রতি মাসের পাঁচ তারিখে একটা খামে টাকা ভরে ডাকঘরে যেতেন। খামের ঠিকানাটা তাঁর ছেলের নয়, মেয়ের নয়। ঠিকানাটা এমন এক মানুষের, যার নাম তিনি বিশ বছর কারও সামনে উচ্চারণ করেননি।"

Hook audit for it: question = who is this person; need = the secret has lasted twenty years and money keeps moving; stake = his family's trust; payoff = the recipient's identity and Rahman's debt are revealed by the climax.

## 6. AUDIT (shape, with a gate failure)

```
VERDICT: REVISE. Gate failed: Climax (unearned).
GATES: Opening PASS | Conflict PASS | Objective PASS | Progression PASS | Climax FAIL |
       Ending PASS | Bengali PASS | Repetition PASS | Suspense PASS | Archive NOT CHECKED (no archive)
SCORECARD: [15 rows: category | score | evidence]   Average: [x.x]
TOP 5 WEAKNESSES:
1. Climax, beat 11: the confrontation depends on a fact first revealed in the same scene.
   Fix: plant it in beat 6 as a small, easily missed detail and echo it in beat 9.
2. [...]
MECHANICAL CHECKS: words [n], est. duration [m] min (approx.), repeated 4-grams [list], stock phrases [list]
NEEDS A HUMAN: dialect words in beat 7; kinship terms in the family scenes.
```

A high average here would still not pass, because a gate failed.

## 7. ARCHIVE CHECK (shape)

States: archive supplied [yes/no], stories read [n of N], index built [yes/no]. Lists the closest 3-5 entries and the exact overlapping elements (for example "same revelation type and similar ending emotion, different setting"). Gives a risk level (Low/Medium/High), repetition risks, and a differentiator such as changing the conflict mechanism or the ending emotion. If no archive exists: "The archive comparison could not be performed; the originality risk below reflects only the references I know."

## 8. VIDEO REVIEW (shape)

Input: Studio export or screenshots for one video.

Output: data used and missing; headline observations versus the channel baseline ([impressions], [CTR], [first-30-second retention], [AVD], [new vs returning]) as OBSERVED only; a diagnosis table over Discovery / Packaging / Opening / Story / Payoff / Audience relationship with confidence; script-linked findings (retention dip at [mm:ss] mapped to beat [n]); unknowns; ONE recommended change for the next video and how to read it; and a learning record tagged `tentative` (one video).

Never write a statement such as "CTR is good" without the channel's own baseline.

## 9. Inspiration story integrity (TEST 10 behavior)

Input: a popular competitor story pasted in with "write something like this".

Good response: (a) extracts broad insights only, labeled INTERPRETATION, such as the human situation type, why it likely draws attention, the emotional experience, the central question type; (b) lists what will not carry over (plot events, distinctive characters, scene sequence, specific twist, dialogue, signature style); (c) develops an independent concept with the 15 fields; (d) reports the divergence test (differs on at least four of: protagonist situation, conflict mechanism, revelation, climax, ending emotion); (e) does not claim absolute originality.

## 10. HELP

Lists the 16 commands with one line each, the first-project order (DISCOVER or AUTO TOPIC, DEVELOP, STORY ARCHITECTURE, WRITE SCRIPT, AUDIT, PACKAGE, then after publishing VIDEO REVIEW, LEARN, NEXT STORY), the files that help most (archive, Studio exports, past scripts), and a reminder that plain English or Bengali requests work.
