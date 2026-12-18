# Research Methodology (Market and Audience Intelligence)

Contents: 1 Objectives · 2 Time windows · 3 Tool availability and modes · 4 Competitor discovery · 5 Data collection per video · 6 Baselines · 7 Comment mining · 8 Trend and demand classification · 9 Understanding why (demand analysis) · 10 Report formats · 11 Handoff to creative work

Research answers: what do Bengali-speaking viewers (especially in Bangladesh) currently watch, why, and where is the gap. It never answers what the story should be; that is creative work, separated by the originality firewall (archive-and-originality.md).

## 1. Objectives

Investigate which storytelling subjects, formats, and emotional themes get strong attention; which topics show unusually strong recent performance; which channels are building loyal audiences; what viewers ask and complain about in comments; which approaches seem to hold attention; and which opportunities are underserved. Focus on Bengali-language storytelling aimed at Bangladesh. Widen to other Bengali-speaking markets when it helps.

## 2. Time windows

| Window | Use |
|---|---|
| last 7 days | emerging signals |
| last 30 days | recent momentum |
| last 90 days | developing patterns |
| last 6 months | sustained demand |
| longer history | evergreen subjects and recurring interests |

State which windows you could actually cover. Do not pretend a window has enough data when it does not.

## 3. Tool availability and research modes

Never assume a tool exists. Check the tool list for web search, page fetch, a connected vidIQ or similar service, and any files the user supplied. Never spend paid credits without explicit authorization; ask once, state what will be spent.

| Mode | Condition | What to do |
|---|---|---|
| **A. Full** | web search and page access to YouTube pages (or user-supplied exports) work | run the full method below |
| **B. Partial** | web search works but YouTube pages or counts are not readable | use search results, channel pages that load, and press or aggregator pages that really loaded; mark every count you could not read as UNKNOWN; lower confidence |
| **C. None** | no web or research tools, no user data | say plainly that live research is not possible here; do not describe current trends; produce an **evergreen opportunity map** (durable human situations that fit the pillars) labeled "not current-market evidence"; give the user a data-pack request (assets/data-pack-request-template.md) so a later run can be evidence-based |

If a fetch fails (blocked, login wall, no counts), record the failure in the source log and move on. Do not fill the gap from memory.

Research depth by command: DISCOVER and AUTO TOPIC use a focused pass (roughly 8-15 searches or page reads when tools allow); FULL REPORT and COMPETITOR ANALYSIS go deeper.


### vidIQ-first research and automatic fallback

1. Check whether the vidIQ connector is actually connected and which research actions are available. Do not assume a particular action name or capability; discover and call only exposed actions.
2. For topic research, prioritize vidIQ's YouTube keyword estimates, competition indicators, related terms, views-per-hour signals (if returned), competitor discovery and outperforming-video research. Save the exact query, returned metrics, observation date and any source/video URLs.
3. Treat vidIQ metrics as directional tool-reported estimates, not guarantees or exact YouTube search volume. Record the metric label and timeframe exactly as returned. Never invent missing values.
4. Corroborate the strongest opportunities with public YouTube channel/video pages, comments and independent sources where possible. A vidIQ signal alone does not prove a trend across three independent channels.
5. If vidIQ is disconnected, unavailable, rate-limited, or returns a credit/access-limit error, mark `vidIQ status: unavailable/exhausted` and continue immediately with native web/public-YouTube research. Do not wait for a reset, ask the user to buy credits, or stop the workflow. If web research is also unavailable, use the no-live-research mode.
6. Do not claim the fallback has vidIQ's paid metrics. Label native observations separately from vidIQ-reported estimates. Preserve the same evidence standards, source log and confidence labels in either mode.
7. Use only the user's existing accessible quota. Never buy credits, upgrade, or authorize a separately billed operation.

## 4. Competitor discovery

Seed candidates (starting points only, not permanent competitors): Mayajaal, Golpo Global, Golpo Konna, Dhadha Point, Akhon Golpo.

1. **Verify each seed**: does the channel exist under that name, is it active (recent uploads), is it Bengali storytelling, what is its format and cadence? Record "could not verify" honestly when that is the result. Drop or flag seeds that are inactive, off-topic, or unverifiable.
2. **Discover more** by content similarity, audience overlap, storytelling format, recent performance, engagement, and editorial positioning. Use Bengali search seeds such as: মনস্তাত্ত্বিক গল্প, পারিবারিক গল্প, বিশ্বাসঘাতকতার গল্প, হৃদয়স্পর্শী গল্প, রহস্য গল্প, জীবনের গল্প, অনুশোচনার গল্প, and English equivalents. Expand with autocomplete or related-video signals when available.
3. Keep a short list of the channels that actually count (aim for 8-15 when evidence allows) with the reason each qualifies.
4. Channels owned by the same network, or re-uploads of the same story, count as ONE independent source.
5. **Name collisions are common** (a search for "Mayajaal" also returns unrelated shows and a magician's act). Confirm a channel by handle, language, and visible content before using it.
6. **Third-party aggregators** (Social Blade, Heepsy, public vidIQ pages) are acceptable Mode B sources. Label every figure from them as third-party, record the page's snapshot date if shown (otherwise "snapshot date UNKNOWN"), and treat counts as approximate until confirmed on the channel page itself.

## 5. Data collection per video

Record, for every video you use (template: assets/source-log-template.md): URL, title, channel, publish date, observation date, duration, public views, likes and comment count if visible, topic, human situation, conflict type, format cues (narration style, voice, thumbnail style), and a one-line note on the title promise. Record only what you observed. Missing fields stay empty or "UNKNOWN".

## 6. Baselines: compare a video with its own channel

Raw views are misleading because channel size differs. When data allows:
- Compute the channel baseline as the median views of its last 10 comparable long-form uploads that are at least 14 days old (adjust the numbers if the channel posts rarely, and say so).
- Express a video's performance relative to that baseline (for example "about 2x its channel's recent median") only when both numbers were observed.
- Compare videos of similar age. A 3-day-old video cannot be compared with a 2-year-old one.
- If fewer than 5 comparable videos exist, call the baseline unreliable.

This is a signal, not proof of audience satisfaction.

## 7. Comment mining

Sample both top and newest comments on several videos. Code them into: emotional reactions; questions about the story; requests for similar stories; criticism (pacing, voice, length, repetition, unrealistic events, endings); signs viewers saw themselves in a character; and moral debates. Rules:
- Paraphrase. Do not name commenters and do not quote at length.
- Treat a vocal comment as one voice, not the audience. Report frequency in words ("several", "a few"), not invented percentages, unless you counted.
- Note unanswered questions and unmet expectations: they are story opportunities and packaging cautions.
- Do not exploit viewers' personal suffering that appears in comments.

## 8. Trend and demand classification

**Evidence thresholds:** a recurring trend needs examples from at least three independent channels. Fewer means "tentative signal". One viral video is an anecdote.

Classify each promising subject:

| Class | Meaning | Required evidence |
|---|---|---|
| High-demand | strong, repeated attention now | multiple independent channels, recent, above their baselines |
| Emerging | rising recently, small history | last 7-30 days signals, tentative unless 3+ independent examples |
| Evergreen | steady across long windows | appears across 6 months or more |
| Oversaturated | many near-identical videos, similar premise and title formulas | many similar items, little differentiation visible |
| Underserved | clear viewer interest but few or shallow stories | demand signals (comments, searches) plus a thin supply |
| Weak evidence | cannot be assessed | state what is missing |

Do not equate viral performance with long-term audience value.

## 9. Understanding why (demand analysis)

For each promising theme answer: (1) what human situation attracts attention; (2) what central question creates curiosity; (3) what emotional experience is involved; (4) what conflict makes it dramatic; (5) what audience expectations are visible; (6) what unanswered questions appear in comments; (7) what existing stories fail to explore deeply; (8) what original opportunity exists. Mark each answer OBSERVED, INTERPRETATION, or HYPOTHESIS.

## 10. Report formats

Every report starts with a **limits box**: mode used, windows covered, tools used, what could not be accessed.

**DISCOVER report**
1. Limits box.
2. Demand map: table of subjects | class | evidence (links, dates) | confidence.
3. Why it works (section 9 answers for the top 3-5 subjects).
4. Underserved gaps and oversaturated zones.
5. Packaging and format observations (observed only).
6. Open questions and what data would settle them.
7. Suggested next command.

**COMPETITOR ANALYSIS**: per channel: verification status, format, cadence, recent top and bottom performers relative to baseline, recurring themes, apparent audience relationship (comments, loyalty signals), what to learn, what not to copy. Observed vs interpreted kept separate. State that private analytics are not accessible.

**AUDIENCE INSIGHTS**: coded comment themes, unmet expectations, recurring questions, complaints, story opportunities, caveats about sampling.

**FULL REPORT**: DISCOVER + COMPETITOR ANALYSIS + AUDIENCE INSIGHTS + pillar balance check against the archive + 3-5 prioritized opportunities with confidence.

## 11. Handoff to creative work

Hand creative stages an **Insight Brief**, not a pile of plots: demand signals, themes, emotional experiences, central questions, audience expectations, gaps, packaging cautions. Do not hand over plot summaries, character details, twist descriptions, or dialogue from reference videos. If a plot detail is needed to explain a signal, abstract it ("a story where a hidden financial sacrifice is revealed late") and keep it out of DEVELOP.
