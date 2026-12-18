# Archive Fingerprint Schema

One row per story in `archive/fingerprints.csv`. UTF-8, comma-separated, quote fields that contain commas.

| Column | Meaning |
|---|---|
| id | unique id; match the id in archive-index.json when it exists |
| title | story title |
| published | date or "unpublished" |
| pillar | primary pillar (inner_world / relationships / dark_side / moral_dilemma / unspoken_truths) |
| protagonist_type | for example "retired clerk", "young wife", "eldest son" |
| relationship_dynamic | main relationship in conflict |
| central_conflict | one short phrase |
| psychological_wound | the inner pattern |
| opposing_force | person, circumstance, or inner |
| setting | place and period |
| narrative_device | linear, flashback, letter, multi-perspective, etc. |
| revelation | what the audience learns that reframes things |
| climax | the decisive event |
| ending_emotion | for example "quiet realization", "bittersweet" |
| title_promise | what the title and thumbnail promised |
| names | main character names, separated by semicolons |
| partial_read | yes if the story was not read in full |

Example header line:
id,title,published,pillar,protagonist_type,relationship_dynamic,central_conflict,psychological_wound,opposing_force,setting,narrative_device,revelation,climax,ending_emotion,title_promise,names,partial_read

Use `python scripts/archive_index.py facets fingerprints.csv` to count values per column and spot overused patterns.
