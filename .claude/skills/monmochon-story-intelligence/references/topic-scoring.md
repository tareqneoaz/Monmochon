# Topic Generation, Scoring and Selection

Contents: 1 Internal generation · 2 Candidate card · 3 Scoring rubric with anchors · 4 Evidence caps · 5 Weighted total · 6 Critical gates · 7 Selection, tie-breaks, confidence · 8 Pillar balance · 9 Winner card template

## 1. Internal generation

Generate at least 12 distinct candidates when research conditions permit (fewer only when evidence is too thin, and say so). Distinct means different human situations, psychological conflicts, relationship dynamics, moral dilemmas, social circumstances, and narrative possibilities. Not twelve variations of one idea.

Diversity requirements for the set of 12:
- at least 3 different pillars, and no more than 5 candidates from one pillar;
- at least 4 different relationship configurations (for example parent-child, spouses, siblings, friends, colleagues, strangers, self);
- varied protagonist ages, genders, social classes, and settings (city, town, village, abroad);
- at least 3 different narrative devices or structures.

Generate from the Insight Brief (research-methodology.md section 11), the pillar balance, and the archive gaps. Do not generate by remixing a reference video's plot.

## 2. Candidate card

One line each: **situation + conflict + central question**. Example shape: "A [who] must [do what] while [what opposes]; will [central question]?" Add primary pillar and the demand signal it connects to.

## 3. Scoring rubric (1-10 per criterion)

Use whole numbers or halves. Anchors tell you what a score means so scores are comparable across candidates.

| Criterion | Weight | 2-3 | 5-6 | 8-9 |
|---|---:|---|---|---|
| Audience demand | 20% | no visible interest | tentative signal | repeated, recent, multi-channel evidence |
| Dramatic story potential | 20% | static situation, no opposition | conflict exists but resolves itself | active opposition, forced decisions, escalation possible |
| Emotional depth | 15% | surface emotion only | one clear emotion | layered, conflicting emotions with a real cost |
| Curiosity and hook potential | 15% | needs backstory to interest | decent premise | a question forms in the first line and matters |
| Retention potential | 15% | one revelation carries everything | several turns but predictable | multiple earned turns and loops |
| Monmochon identity fit | 10% | generic or off-brand | fits a pillar loosely | clearly inside one pillar and the channel's philosophy |
| Originality | 5% | close to well-known plots | familiar with a fresh angle | specific, surprising yet believable premise |

## 4. Evidence caps

Scores must respect the evidence, so a weak research base cannot produce a high-confidence win.
- **Audience demand** is capped at 6 if the only evidence is a tentative signal, and capped at 4 in research Mode C (no live evidence).
- **Originality** is capped at 6 if the archive comparison could not be performed.
- State every cap applied.

## 5. Weighted total

Weighted total = sum over criteria of (score x weight), on a 10-point scale, one decimal. Compute with `scripts/score_topic.py` when bash is available (JSON in, ranked table and gate warnings out). Always use the same weights. The weights are an **initial** framework; propose changes only after enough published results justify it (analytics-and-learning.md) and apply them only with user approval.

## 6. Critical gates (a failed gate rejects the topic whatever its score)

Reject a topic that:
1. has no credible dramatic conflict;
2. depends entirely on sadness;
3. is too similar to recent channel stories (archive or ledger);
4. would require misleading packaging;
5. lacks the development potential to support a complete story;
6. contradicts the channel's identity;
7. uses a sensitive subject as an engagement device (emotional-design-and-sensitivity.md);
8. carries a high originality risk against a known reference.

## 7. Selection, tie-breaks, confidence

Select exactly ONE winner among candidates that pass every gate. If scores are within 0.3 of each other, break ties in this order: higher dramatic potential; better fit with pillar balance and archive variety; lower creative risk.

**Confidence** reflects the evidence, not the score:
- **High**: 3+ independent channels, recent, baseline-relative evidence, archive check done, gates clear with margin.
- **Medium**: some independent evidence, or archive check missing, or a narrow score margin.
- **Low**: tentative or no live evidence, or only partial data.

## 8. Pillar balance

Count the last 10-15 stories (archive or ledger) by pillar. Mention under-used pillars as an opportunity, and mention if the winner continues an over-used pillar. A deviation is allowed when demand and opportunity justify it; write the reason in one line.

## 9. Winner card template

```
SELECTED TOPIC: [one-line premise]
Primary pillar: [pillar]   Weighted score: [x.x]/10   Confidence: [High/Medium/Low]
Audience opportunity: [what viewers want; evidence with links, tagged OBSERVED/INTERPRETATION/HYPOTHESIS]
Central human conflict: [...]
Dramatic potential: [what opposes, what is forced, how it escalates]
Curiosity potential: [the question that forms and why it matters]
Originality assessment: [risk level, what was and was not compared]
Why it beats the alternatives: [2-3 sentences referencing specific runners-up]
Main creative risk: [...]
Caps and limits applied: [...]
```

Follow it with a compact table of the top 3-5 other candidates (premise, pillar, score, reason it lost) and the one-line gate failures of any rejected candidates worth noting. Do not ask the user to choose when they requested automatic selection.
