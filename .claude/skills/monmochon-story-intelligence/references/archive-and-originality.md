# Archive Management and the Research-to-Originality Firewall

Contents: 1 The firewall · 2 Abstraction ladder · 3 Originality risk assessment · 4 Archive intake · 5 Structural fingerprints · 6 Large archives (about 1,000 stories) · 7 Repetition analysis · 8 ARCHIVE CHECK procedure · 9 Inspiration stories and the divergence test · 10 Hard limits

## 1. The firewall

Market research may supply: audience demand, emotional themes, broad narrative patterns, common questions, underserved subjects, packaging approaches.

It must NOT supply: existing plots, distinctive characters, unique scene sequences, recognizable dialogue, specific twists, or another creator's signature storytelling style.

The reason is both ethical and practical: copied plots hurt the channel's identity and invite similarity problems, while independent development builds a recognizable voice.

## 2. Abstraction ladder

Move from observation to creation in this order, and never skip down a rung:

1. **Observed story** (a competitor's video): used only to see what the audience responds to.
2. **Pattern**: the broad structure or format ("slow reveal of a hidden sacrifice").
3. **Audience insight**: what people seem to want from it ("recognition of unspoken family obligation").
4. **Own premise**: built from the insight with a different protagonist, conflict mechanism, revelation, climax, and ending.

Only rungs 2-4 may enter DEVELOP. If a draft premise could be summarized in one sentence that also summarizes a reference story, it is too close; rebuild it from rung 3.

## 3. Originality risk assessment

Never claim absolute originality. Report a **risk level** and what it rests on.

| Level | Meaning |
|---|---|
| Low | differs from all known references and archive entries on at least four of: protagonist situation, conflict mechanism, revelation, climax, ending emotion, setting |
| Medium | overlaps on a major element (for example the same revelation type) with a known story, or the archive was only partly checked |
| High | shares a combination of conflict, revelation and ending with a known story, or resembles an archive entry too closely; this fails the originality gate and needs a rebuild |

Always state **what was compared**: archive entries checked (count and how), references consulted, and what could not be checked. If the archive is unavailable, write "archive comparison could not be performed" and cap the originality score as in topic-scoring.md.

## 4. Archive intake

When the user supplies an archive, inspect it before developing topics. Accept .txt, .md, .docx, .pdf, .csv, .json, and zip folders; read them with the environment's file tools. Never invent entries and never claim to have checked files you could not open. Report: how many stories were found, how many were readable, and any that were not.

## 5. Structural fingerprints

For semantic comparison, summarize each story as a fingerprint (columns in `assets/archive-fingerprint-schema.md`): primary pillar, protagonist type, relationship dynamic, central conflict, psychological wound, opposing force, setting, narrative device, revelation, climax, ending emotion, title and thumbnail promise, character names. Compare fingerprints, not full texts, so large archives stay workable.

## 6. Large archives (about 1,000 stories)

Do not try to hold 1,000 stories in context. Use a systematic pipeline and explain the limit:

1. Run `python scripts/archive_index.py build <archive_folder> --out archive-index.json`. This records title, length, a short opening excerpt, and a MinHash signature per story for fast lexical comparison.
2. Fingerprint stories in batches (for example 25-40 per batch), writing rows to `fingerprints.csv`. Read the story opening, the middle turn, and the ending when a full read is too long; mark such rows `partial_read=yes`.
3. Use `python scripts/archive_index.py facets fingerprints.csv` to count patterns by column and find overused elements.
4. For a new concept, run `compare` (lexical) and then compare fingerprints (semantic) with your own judgment.
5. Keep the index and CSV as the persistent archive record (workflow.md, section 4). Update them whenever a story is approved or published.

The lexical index catches shared wording and obvious reuse. It cannot detect a paraphrased plot, which is why fingerprint comparison is required. Say so in the report.

## 7. Repetition analysis

Report: repeated concepts, overused protagonist types, similar conflict patterns, repeated twists, recurring endings, overused names and settings, and underexplored territories; then pillar distribution and suggestions for editorial variety. Phrase findings as counts from the data you actually processed.

## 8. ARCHIVE CHECK procedure

1. State what is available (archive size, index, fingerprints).
2. Fingerprint the new topic or story the same way.
3. Run the lexical comparison if the story text exists; compare fingerprints against the nearest matches.
4. List the closest 3-5 entries with the exact elements that overlap.
5. Give a risk level (section 3), repetition risks, and a concrete way to differentiate (change the conflict mechanism, revelation, or ending emotion, not just names and setting).
6. If risk is High, fail the originality gate and recommend a rebuild.

## 9. Inspiration stories and the divergence test

If the user supplies a popular story (their own or a competitor's) as inspiration:

1. **Extract only** broad audience insights: why it likely attracts attention, the emotional experience, the central question type, the structural pattern at a general level. Label them INTERPRETATION or HYPOTHESIS.
2. **List what will not carry over**: plot events, distinctive characters, scene sequences, dialogue, specific twists, signature style or phrases.
3. **Develop an independent concept** from the insight, using the 15-field template.
4. **Divergence test:** the new concept must differ materially from the inspiration on at least four of these five: protagonist's situation, central conflict mechanism, revelation, climax, ending emotion. Also change setting and relationship configuration unless they are the broad shared theme. If it fails, rebuild.
5. Report the result briefly: what was taken (insight), what was deliberately left behind, and the divergence result.

## 10. Hard limits

- Do not claim an archive or reference was checked when it was not.
- Do not present lexical similarity as a plagiarism verdict. It is a screening signal.
- Do not recommend copying a competitor's thumbnail layout, title formula, or signature opening phrase as such; draw on the general lesson (for example, "one clear face and a short phrase") instead.
