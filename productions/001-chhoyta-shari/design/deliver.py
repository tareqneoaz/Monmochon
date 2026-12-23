"""Writes ANIMATION_TIMING, the story map, the source report, the budget and the cue sheet copy from the finished mix."""
import csv, json
from pathlib import Path
import sys
P = Path(__file__).resolve().parents[1]; S = json.loads((P / "work/words_final.json").read_text()); T = {s["i"]: s for s in S}
c = lambda x: f"{int(x // 3600):02}:{int(x // 60 % 60):02}:{int(x % 60):02},{int(round(x % 1 * 1000)) % 1000:03}"; tc = lambda t: f"{int(t // 60):02}:{t % 60:04.1f}"
A = P / "ANIMATION_TIMING"; A.mkdir(exist_ok=True)
(A / "words.json").write_text(json.dumps(S, ensure_ascii=False, indent=1)); (A / "captions.srt").write_text("".join(f"{n}\n{c(s['start'])} --> {c(s['end'])}\n{s['text']}\n\n" for n, s in enumerate(S, 1)), encoding="utf-8")
cues = list(csv.DictReader(open(P / "design/cue_sheet.csv", encoding="utf-8"))); MV = [
 # first, last, place, time, change, listener's question, character feels / listener feels (what the sound follows), key sentence
 (1, 4, "unknown", "wedding anniversary night (stated)", "we learn of six gifts nobody opened", "Why has she never worn one?", "not yet / curious (listener)", 3),
 (5, 15, "their flat: dining table, bedroom, wardrobe", "11:35 at night (stated)", "the old blue saree is found, wrapped with care", "Why is the cheap one the cared-for one?", "shaken / uneasy (Rafiq)", 13),
 (16, 25, "cloth shop in memory; afterwards no single place", "his childhood, then the last three years", "his gifts turn out to be an old vow", "So why has she worn none?", "duty / sympathy (listener)", 20),
 (26, 33, "bedroom floor", "same night", "the gifts become fines for absent nights", "What will he do with that?", "shame / recognition (Rafiq)", 31),
 (34, 38, "roadside tea stall, in memory", "a rainy afternoon in the first year of marriage", "the cheap saree gets its story", "What happened to those two people?", "warmth / warmth and loss (both)", 38),
 (39, 60, "bedroom floor; the diary's days", "same night", "no complaint, only eleven days", "Does he understand what she counted?", "fear, then tears / tenderness (listener)", 58),
 (61, 73, "bedroom", "same night", "she is standing there and he finally asks", "What will she say?", "ashamed, tired / tense (listener)", 71),
 (74, 85, "bedroom, edge of the bed", "same night", "she says it without blame", "Can anything change?", "calm tiredness / ache (Nabila)", 79),
 (86, 98, "dining table", "next morning (stated)", "the phone is turned face down, Fridays are promised", "Will she believe it?", "resolve / hope (both)", 95),
 (99, 101, "dining table", "same morning", "the first ribbon is opened", "answered", "lightness / relief (Nabila)", 101)]
cfg = json.loads((P / "design/settings.json").read_text()) if (P / "design/settings.json").exists() else {}
for r in cues:                                  # the delivered sheet shows the levels really used
    if r["track"] == "music": r["level"] = round(float(r["level"]) - cfg.get("music_raise", 0), 1)
with open(P / "cue_sheet.csv", "w", newline="", encoding="utf-8") as f: w = csv.DictWriter(f, cues[0]); w.writeheader(); w.writerows(cues)
rows, md = [], ["# Story map: ছয়টা দামি শাড়ি\n", "Times are on the finished master. \"Unknown\" means the narration does not say.\n", "| # | Time | Change | Listener's question | Character / listener feels (sound follows) | Place, time | Key line |", "|---|---|---|---|---|---|---|"]
for n, (a, b, place, when, change, q, feel, key) in enumerate(MV, 1):
    x, y = T[a]["start"], T[MV[n][0]]["start"] if n < len(MV) else S[-1]["end"]
    snd = "; ".join(f"{r['name']} at {tc(float(r['start']))}" for r in cues if r["track"] in ("foley", "cinematic") and x <= float(r["start"]) < (y if n < len(MV) else 1e9))
    rows.append(dict(movement=n, start=round(x, 3), end=round(y, 3), start_tc=tc(x), end_tc=tc(y), sentences=f"{a}-{b}", place=place, time_of_day=when, emotion=feel, key_line=T[key]["text"], key_line_start=T[key]["start"], sounds_to_match=snd or "none"))
    md.append(f"| {n} | {tc(x)}-{tc(y)} | {change} | {q} | {feel} | {place}; {when} | {T[key]['text']} |")
with open(A / "scene_timing.csv", "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
(P / "analysis/story_map.md").write_text("\n".join(md) + "\n", encoding="utf-8")
src = json.loads((P / "analysis/words.json").read_text()); (P / "analysis/sentences.json").write_text(json.dumps([dict(i=s["i"], start=s["start"], end=s["end"], pause_after=round(t["start"] - s["end"], 3), words_per_second=round(len(s["words"]) / (s["end"] - s["start"]), 2), text=s["text"]) for s, t in zip(src, src[1:] + [dict(start=452.754)])], ensure_ascii=False, indent=1))
(P / "analysis/source_report.json").write_text(json.dumps(dict(file="videos/001-chhoyta-shari/voice_original.mp3", md5="7ff9fbad6879559698b5f2c6b3cfc39b", same_as_upload=True, duration=452.754, format="MP3 128 kbps, 44.1 kHz, mono", lufs=-26.1, true_peak=-4.3, lra=6.2, room_tone_dbfs=-85, clipped_samples=0, noise_reduction="none needed",
    timing="free local forced alignment of the script (993 words, median confidence 0.94); text checked against two local recognisers"), indent=1))
(P / "design/budget.json").write_text(json.dumps(dict(mode="free remix", elevenlabs_calls=0, credits=0, music_minutes_generated=0, sfx_generated=0), indent=1))
print(*md[2:], sep="\n")
