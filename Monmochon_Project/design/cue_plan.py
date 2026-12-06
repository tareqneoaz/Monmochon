"""Cue plan for নিখুঁত পাপ: cues anchored to script paragraphs (line numbers in input/script.txt).

Run:  python cue_plan.py <transcript.json> <out cue_sheet.json>
Anchors resolve to *measured* sentence times from transcript.json. A cue whose anchor sentence is not
aligned is emitted with start/end = null and status "timing_unresolved" (never guessed).

Anchor = (paragraph_line, "start"|"end", phrase_or_None, offset_seconds)
  phrase: substring of a sentence in that paragraph; None = first sentence for "start", last for "end".

gain_db is the initial level RELATIVE TO THE NARRATION's short-term loudness during speech
(e.g. -24 = 24 dB below voice). Final values are set at mix time by measurement.
"""
import json
import sys

# category defaults: layer, gain rel. voice, fade in/out (s), ducking
DEF = {
    "ambience": ("ambience", -24, 1.5, 2.0, "light (-3 dB) only under dense speech"),
    "foley": ("foley", -14, 0.01, 0.15, "none; placed in speech gaps where possible"),
    "sfx": ("sfx", -10, 0.005, 0.3, "none; placed in speech gaps"),
    "music": ("music", -16, 3.0, 4.0, "speech-aware sidechain, ~6 dB start point"),
    "psych": ("psychological_texture", -26, 2.0, 3.0, "speech-aware sidechain, ~4 dB"),
    "silence": ("silence", None, 0.5, 0.5, "n/a"),
}

C = []


def cue(cid, cat, start, end, desc, material, env, dist, persp, move, inten, reason,
        loop=False, stereo="centre-wide (mono-safe)", proc="", keys="", gain=None):
    layer, g, fi, fo, duck = DEF[cat]
    C.append(dict(id=cid, start_anchor=start, end_anchor=end, layer=layer, category=cat,
                  source_description=desc, material=material, acoustic_environment=env,
                  distance=dist, perspective=persp, movement=move, intensity=inten,
                  gain_db=gain if gain is not None else g, fade_in=fi, fade_out=fo, loop=loop,
                  stereo_position=stereo, processing_notes=proc, ducking_behavior=duck,
                  library_keywords=keys, reason=reason, status="proposed"))


S, E = "start", "end"
LR = "small living room, plaster walls, tiled floor, ~3.5 x 4 m, short RT60 ~0.35 s"
VER = "semi-open first-floor veranda facing a mango tree, suburb"
BED = "small bedroom, door bolted, soft furnishings, RT60 ~0.3 s"
BANK = "large hard-surfaced bank cash hall (memory)"
LANE = "narrow old-town lane at dusk, drain at side, walls close on both sides"
HAB = "tiny damp one-room tenement, tin trunks, low ceiling, deadened"
DIN = "dining area, night, tiled floor, window to street"
BATH = "small tiled bathroom, hard reflections, RT60 ~0.6 s, bright"
HALL = "large community-centre hall, hard floor, high ceiling, RT60 ~1.2 s, ~80 people"
ROAD = "open dusty town road at dusk, sodium lamps"

# ---------------- AMBIENCE ----------------
cue("A01", "ambience", (1, S, None, -1.5), (15, E, None, 0.5),
    "Living-room bed: steady mechanical wall-clock tick (close-mid), very low ceiling-fan swish, faint suburb outside",
    "wooden wall clock, metal fan", LR, "clock 2-3 m, fan overhead", "inside room", "static", "low",
    "Clock motif = 18 years of time and reputation; establishes the cold-open room.",
    loop=True, stereo="clock slightly left, fan centre", keys="wall clock tick, ceiling fan room tone")
cue("A02", "ambience", (17, S, None, -1.0), (73, E, None, 1.0),
    "Late-autumn morning veranda: sparse dew drips on leaves, a few distant birds, light distant street",
    "leaves, water drops", VER, "drips 3-6 m, street far", "on veranda", "static", "low",
    "Calm, airy contrast to the cold open; dew drip is explicit in ¶19.",
    loop=True, proc="Automate -4 dB and HF roll-off at ¶71 ('air turned heavy').",
    keys="morning birds suburb, dew drip leaves")
cue("A03", "ambience", (75, S, None, 0.0), (81, E, None, 0.5),
    "Closed bedroom room tone, almost nothing — outside world shut out", "air", BED, "n/a", "inside closed room",
    "static", "very low", "Claustrophobic privacy for the secret file.", loop=True, keys="bedroom room tone quiet")
cue("A04", "ambience", (83, S, None, 0.0), (85, E, None, 1.0),
    "Memory: empty bank cash hall, distant ceiling fans, faint counter-room hum, band-limited 'remembered' sound",
    "fans, hall air", BANK, "far", "filtered memory", "static", "low",
    "Signals flashback-within-flashback without music.", proc="Band-pass 200 Hz-4 kHz, extra reverb, low level.",
    keys="empty office hall fans")
cue("A05", "ambience", (87, S, None, 0.0), (93, E, None, 0.5),
    "Bedroom room tone returns", "air", BED, "n/a", "inside", "static", "very low", "Back to the present.", loop=True)
cue("A06", "ambience", (97, S, None, -1.0), (97, E, None, 0.0),
    "Dusk lane: trickling drain water, distant old-market hum, occasional far rickshaw bell avoided (keep generic)",
    "water, distant city", LANE, "drain near, market far", "walking through lane", "slow pass", "low",
    "Places the listener in Saheb Bazar.", keys="narrow alley dusk, drain trickle, distant market")
cue("A07", "ambience", (99, S, None, 0.0), (121, E, None, 1.0),
    "Damp tiny room tone; faint muffled lane outside the wooden door", "air", HAB, "lane behind door", "inside",
    "static", "very low", "Poverty and dampness; contrasts Shafiqul's house.", loop=True)
cue("A08", "ambience", (123, S, None, -0.5), (131, E, None, 1.0),
    "Warm night dining room tone, light domestic air", "air", DIN, "n/a", "inside", "static", "very low",
    "Relief scene — warmth through quiet, not music.", loop=True)
cue("A09", "ambience", (135, S, None, -1.0), (171, E, None, 1.0),
    "Tuesday living room: same wall clock (A01 asset) + ceiling fan more present", "wooden clock, metal fan", LR,
    "clock 2-3 m, fan overhead", "inside", "static", "low",
    "Returns to the cold-open room; continuity with A01.", loop=True,
    proc="Automation: everything except fan -10 dB at ¶153; fan becomes prominent at ¶157 (see P04).")
cue("A10", "ambience", (175, S, None, 0.0), (175, E, None, 0.5),
    "Short CNG auto-rickshaw ride: two-stroke/CNG engine idle-pass, evening traffic", "engine, traffic",
    "inside a CNG, open sides", "engine near", "passenger", "moving", "medium",
    "Urgency transition from home to lane.", keys="cng auto rickshaw interior, evening traffic Bangladesh")
cue("A11", "ambience", (177, S, None, 0.0), (191, E, None, 0.5),
    "Habib's room tone (A07 asset), tighter, more tense", "air", HAB, "n/a", "inside", "static", "very low",
    "Continuity with first visit.", loop=True)
cue("A12", "ambience", (193, S, None, 0.0), (193, E, None, 1.5),
    "First light drizzle on lane and tin awnings", "rain on tin, wet ground", LANE, "near-mid", "outside", "static",
    "low", "Rain arc begins: truth closing in.", keys="light drizzle tin roof alley")
cue("A13", "ambience", (195, S, None, 0.0), (197, E, "নুসরাত", 0.0),
    "Bathroom/bedroom interior with drizzle faintly outside", "rain behind wall", BATH, "rain behind wall",
    "inside", "static", "very low", "Keeps rain continuity indoors.", loop=True)
cue("A14", "ambience", (199, S, None, 0.0), (209, E, None, 2.0),
    "Veranda in steady rain, drops on iron window grill, gutter run-off", "rain, iron grill", VER,
    "grill near, rain mid", "on veranda", "static", "low-medium",
    "Rain on face (¶205) — moral weighing.", loop=True, keys="rain on balcony grill night")
cue("A15", "ambience", (211, S, None, -0.5), (253, E, None, 1.0),
    "Dining room night: rain tapping on window glass, very low room tone", "rain on glass", DIN,
    "window 3 m", "inside", "static", "low", "Rain is the only witness (¶227).", loop=True,
    proc="At ¶227 remove room tone, keep only rain tap; at ¶253 slowly thin rain to stop by ¶255.")
cue("A16", "ambience", (255, S, None, 0.0), (255, E, None, 1.5),
    "Pre-dawn: rain stopped, sparse first birds, dripping eaves", "birds, drips", DIN, "outside window",
    "inside looking out", "static", "very low", "Dawn without azan (see open question).", keys="pre dawn birds drip")
cue("A17", "ambience", (257, S, None, -1.0), (263, E, None, 0.0),
    "Wedding hall: crowd walla, plates & spoons, light-chain hum, faint shehnai-free festivity (no music source)",
    "crowd, ceramic, cutlery", HALL, "crowd mid-far", "entering hall", "static", "medium",
    "Festive surface with thick tension; crowd density follows narration.", loop=True,
    keys="wedding hall crowd walla bangladesh, plates cutlery banquet")
cue("A18", "ambience", (265, S, None, 0.0), (323, E, None, 1.0),
    "Hall after the shout: crowd stopped; tense hall room tone, sparse shuffles; murmur swells at ¶273, ¶293, ¶319",
    "hall air, shuffles", HALL, "mid-far", "inside hall", "static", "low",
    "Public confession needs space but not noise.", loop=True,
    proc="¶297 and ¶313: murmur fully out (pin-drop). No ambience lift under ¶291-311 dialogue.")
cue("A19", "ambience", (325, S, None, 0.0), (343, E, None, 3.0),
    "Outside the gate: hall muffled behind (indistinct murmur only), dusty road, thinning evening street; NO clock",
    "street, distance", ROAD, "hall behind, street mid", "walking away", "slow pull-away", "low",
    "Loss and release; absence of the clock motif = time of pretence is over.",
    proc="Muffled hall low-passed ~600 Hz, fades out by ¶341.")

# ---------------- FOLEY ----------------
F = [
    ("F01", (1, S, None, 0.6), "Folded paper slapped onto a glass tabletop", "paper on glass", LR, "1 m", "Opening impact; hooks the listener."),
    ("F02", (3, S, None, 0.4), "Index finger tapping on paper over glass, 3 taps", "finger, paper, glass", LR, "1 m", "Jahangir's control."),
    ("F03", (19, E, None, -1.0), "Blue ballpoint ticking a small mark in a paper ledger", "ballpoint, paper", VER, "0.5 m", "Plants the triangle-tick motif."),
    ("F04", (21, S, None, 0.3), "Tea cup and saucer set down on cane table", "ceramic, cane", VER, "1 m", "Domestic calm."),
    ("F05", (23, S, None, 0.3), "Pen cap clicked on", "plastic", VER, "0.5 m", "Character habit."),
    ("F06", (35, S, None, 0.5), "Two people climbing tiled stairs, approaching", "sandals on tile", VER, "far to near", "Nusrat's arrival."),
    ("F07", (41, S, None, 0.3), "Ledger slipping, caught and pressed on table", "paper book, table", VER, "0.5 m", "Physical shock."),
    ("F08", (47, S, None, 0.0), "Wedding card envelope handled", "card paper", VER, "0.5 m", "The card that cuts him."),
    ("F09", (53, S, None, 0.3), "Glass of sharbat set on table", "glass", VER, "1 m", "Hospitality, tension."),
    ("F10", (75, E, "ছিটকিনি", 0.0), "Iron door bolt slid shut", "iron bolt", BED, "2 m", "Shutting the world out."),
    ("F11", (77, S, None, 0.2), "Steel almirah door opening + small locker key turning", "steel, key", BED, "1 m", "The hiding place (motif)."),
    ("F12", (79, S, None, 0.5), "Red ribbon untied, old file paper opened", "cloth ribbon, paper", BED, "0.5 m", "The evidence."),
    ("F13", (81, S, "দেশলাই", 0.0), "Match strike, short flare, blown out (memory)", "match", BED, "0.5 m", "He could not burn it.", ),
    ("F14", (85, S, "সিলটা মেরে", 0.0), "Brass seal stamped on paper (memory)", "brass seal, paper, desk", BANK, "1 m", "Seal motif — origin of the sin."),
    ("F15", (93, S, None, 0.3), "Almirah closed and locked", "steel, key", BED, "1 m", "Secret hidden again."),
    ("F16", (97, S, None, 0.5), "Footsteps on wet muddy lane, splash", "shoes, mud", LANE, "near", "Physical journey."),
    ("F17", (97, E, "টোকা", 0.0), "Knocks on old wooden door; muffled cough inside", "wood; human cough", LANE, "door 0.5 m, cough 3 m", "Arrival at Habib's."),
    ("F18", (101, S, None, 0.2), "Old wooden door pushed to", "wood, hinges", HAB, "1 m", "Secrecy."),
    ("F19", (113, S, None, 0.2), "Bundle of banknotes placed down", "paper money", HAB, "0.5 m", "The bribe."),
    ("F20", (117, S, None, 0.2), "Rusty tin trunk dragged from under a wooden bed, lid opened", "tin, wood floor", HAB, "1 m", "Old secrets surface."),
    ("F21", (121, S, "সিলটা", 0.0), "Rubber seal stamped on paper (same motif, softer)", "rubber seal, paper, wood", HAB, "1 m", "The new forgery."),
    ("F22", (123, S, None, 0.5), "Plates, rice being served", "steel/ceramic plates", DIN, "1 m", "Relief."),
    ("F23", (139, S, None, 0.0), "Collapsible gate latch and rattle", "steel gate", "ground-floor entrance", "1 m", "Letting danger in."),
    ("F24", (141, S, None, 0.0), "Two people climbing stairs", "shoes on tile", "stairwell", "near", "Approach to the confrontation."),
    ("F25", (143, S, None, 0.5), "Folded paper thrown onto glass table (F01 asset)", "paper on glass", LR, "1 m", "Cold-open moment replayed in sync."),
    ("F26", (151, S, None, 0.3), "Chair pushed back; slow footsteps on tiles to the wall", "wood chair, shoes on tile", LR, "1-3 m", "Jahangir moves to the photo."),
    ("F27", (161, S, None, 0.3), "Chair taken again", "wood chair", LR, "1 m", "He returns, closer."),
    ("F28", (169, S, None, 0.3), "Paper folded, slid into pocket; chair; footsteps away", "paper, fabric", LR, "1-3 m", "Exit with evidence."),
    ("F29", (177, S, None, 0.0), "Hurried hard knocks; door opening", "wood", LANE, "0.5 m", "Panic."),
    ("F30", (187, S, None, 0.3), "Trunk lid, seal and pads gathered; notes pushed into a hand", "tin, paper", HAB, "0.5 m", "Covering tracks."),
    ("F31", (195, S, "ম্যাচ", 0.0), "Match strikes, paper burning, toilet flush", "match, paper, ceramic", BATH, "0.5-1 m", "Destroying evidence."),
    ("F32", (197, S, None, 0.2), "Almirah and locker; seal placed beside file", "steel, wood", BED, "0.5 m", "Seal joins the file."),
    ("F33", (199, S, None, 0.3), "Almirah door pushed to; key left swinging in lock (faint jingle)", "steel, keys", BED, "1 m", "The fatal mistake — subtle."),
    ("F34", (223, S, None, 0.2), "Office bag zip opened", "nylon zipper", DIN, "1 m", "Reveal set-up."),
    ("F35", (225, S, None, 0.0), "Khaki file and wooden-handled seal set on table", "card file, wood", DIN, "1 m", "The reveal."),
    ("F36", (229, S, None, 0.2), "Ribbon untied, voucher drawn out", "ribbon, paper", DIN, "0.5 m", "Evidence."),
    ("F37", (233, S, None, 0.0), "Chair pulled, body dropping into it", "wood chair", DIN, "1 m", "Collapse."),
    ("F38", (245, S, None, 0.5), "File and seal pushed across the table", "card, wood", DIN, "1 m", "The choice handed back."),
    ("F39", (251, S, None, 0.0), "Footsteps away; door closed and bolted from inside", "wood, iron bolt", DIN, "3-5 m", "Son withdraws."),
    ("F40", (307, S, None, 0.5), "Ballpoint writing digits and the tick mark on card stock", "ballpoint, card", HALL, "0.5 m", "Motif returns as confession."),
    ("F41", (333, S, None, 0.3), "Key bunch handed over", "keys", ROAD, "0.5 m", "Son's rejection."),
    ("F42", (337, S, None, 0.5), "Footsteps walking away on dusty road, receding into crowd", "sandals, dusty asphalt", ROAD, "near to far", "Sajjad leaves."),
    ("F43", (343, S, None, 0.0), "Slow single footsteps on empty road, receding", "sandals, asphalt", ROAD, "near to mid", "Final image."),
]
for cid, a, desc, mat, env, dist, why in F:
    cue(cid, "foley", a, (a[0], a[1], a[2], a[3] + 2.5), desc, mat, env, dist, "matched to scene", "as described",
        "natural", why, keys=desc.lower())

# ---------------- SFX ----------------
cue("X01", "sfx", (31, S, None, 0.0), (31, S, None, 4.0), "Wall clock strikes nine (soft chime/bong x9, trimmed)",
    "clock chime", LR, "3 m", "from inside room", "static", "medium", "Clock motif; ends the calm.",
    proc="Shorten to 3-4 strikes under speech if needed.")
cue("X02", "sfx", (33, E, None, 0.0), (33, E, None, 2.0), "Electric calling bell from the ground-floor gate",
    "electric bell", "ground floor, heard from upstairs", "10 m below", "through stairwell", "static", "medium",
    "Intrusion of the past.")
cue("X03", "sfx", (135, S, "কলিং বেল", 0.0), (135, S, "কলিং বেল", 2.0), "Same gate bell (X02 asset)", "electric bell",
    "ground floor", "10 m below", "through stairwell", "static", "medium", "Echo of Friday: the past returns.")
cue("X04", "sfx", (197, E, None, 0.0), (199, S, None, 0.0), "Basic mobile ringtone (generic, non-branded)",
    "phone speaker", BED, "0.5 m", "near", "static", "medium", "Interrupts the hiding; causes the key mistake.")
cue("X05", "sfx", (265, S, None, 0.0), (265, S, None, 1.5), "Crowd chatter cuts out abruptly after an off-mic shout",
    "crowd", HALL, "mid-far", "hall", "static", "medium", "Explicit hush in the script.",
    proc="Shout itself is NOT added (the narration describes it).")

# ---------------- MUSIC ----------------
M = [
    ("M01", (13, S, None, 0.0), (17, S, None, 1.0), "Low bowed-string guilt motif (4 notes, minor, unresolved) over dark pad; swells into the flashback", "Hook, then transition to past."),
    ("M02", (87, S, None, 0.0), (95, E, None, 2.0), "Motif develops: pad + pizzicato pulse, restrained; carries rationalisation into the mid-roll CTA, out after CTA", "His 'perfect solution' — irony; frames CTA."),
    ("M03", (131, E, None, -2.0), (133, E, None, 2.0), "Warm two-chord resolution that is cut mid-phrase at ¶133", "False peace broken."),
    ("M04", (173, S, None, 0.0), (191, E, None, 2.0), "Low ostinato pulse (soft frame-drum-like thud + string tremolo, very quiet)", "Panic and urgency without horror."),
    ("M05", (205, S, None, 0.0), (209, E, None, 3.0), "Sparse pad with motif fragment under rain", "Moral temptation."),
    ("M06", (253, S, None, 0.0), (255, E, None, 3.0), "Long night: single sustained low note + slow pad breathing; dissolves into dawn", "Sleepless night."),
    ("M07", (323, S, None, 0.0), (345, E, None, 4.0), "Final statement of the motif, finally resolving to major-tinged open fifth; carries end CTA", "Loss and release; signature close."),
]
for cid, a, b, desc, why in M:
    cue(cid, "music", a, b, desc, "synth strings/pad (procedural)", "non-diegetic", "n/a", "score", "evolving",
        "low", why, stereo="wide pad, motif centre-left", keys="cinematic minimal cello motif")

# ---------------- PSYCHOLOGICAL TEXTURES ----------------
cue("P01", "psych", (49, S, None, 0.0), (51, E, None, 1.0), "Faint low tonal drone with slow beating (detuned ~1 Hz)",
    "synth", "non-diegetic", "n/a", "inner", "slow swell", "very low", "Guilt surfacing at 'আব্বুর প্রিয় সহকর্মী'.")
cue("P02", "psych", (121, S, "ভুল তারিখ", 0.0), (121, E, None, 1.0), "Single soft reverse swell into a held low tone",
    "synth", "non-diegetic", "n/a", "inner", "swell", "very low", "Narrator's foreshadowed mistake.")
cue("P03", "psych", (153, S, None, -0.3), (155, E, None, 1.0),
    "Sub-low air movement + high faint shimmer; all other layers drop", "synth", "non-diegetic", "n/a", "inner",
    "slow", "low", "Cold shiver down the spine (¶153) and the date reveal.")
cue("P04", "psych", (157, S, None, 0.0), (157, E, None, 1.5),
    "Ceiling-fan whoosh pulled close and slightly pitched/filtered — perception distortion", "fan (A09 asset)",
    LR, "overhead to 'inside the head'", "inner", "intensifying", "medium",
    "Script states the fan sounds deafening.", proc="Built from A09 fan layer: +8 dB, narrow BP sweep, slight detune.")
cue("P05", "psych", (183, S, None, 0.0), (183, E, None, 1.0), "Brief dizzy tonal wobble", "synth",
    "non-diegetic", "n/a", "inner", "wobble", "very low", "'মাথাটা চক্কর দিয়ে উঠল'.")
cue("P06", "psych", (217, S, None, 0.0), (217, E, None, 1.5), "Ground-drop: low swell then cut", "synth",
    "non-diegetic", "n/a", "inner", "swell-cut", "low", "'পায়ের তলার মাটিটা মুহূর্তে সরে গেল'.")
cue("P07", "psych", (275, S, None, -0.5), (275, E, None, 1.5), "Narrator's echoing thought: faint room-less hush",
    "synth air", "non-diegetic", "n/a", "inner", "static", "very low", "'পাপ কখনো চাপা থাকে না' turns inward.")

# ---------------- SILENCE (designed) ----------------
for cid, a, b, why in [
    ("Z01", (15, E, None, 0.0), (17, S, None, 0.0), "Breath between hook and flashback (music tail only)."),
    ("Z02", (133, S, None, 0.0), (135, S, None, 0.0), "Hard cut: 'শান্তি টিকল মাত্র আটচল্লিশ ঘণ্টা' — near-silence."),
    ("Z03", (227, S, None, 0.0), (227, E, None, 0.5), "Only rain — nothing else."),
    ("Z04", (237, S, None, 0.0), (239, E, None, 0.0), "Son's 'শূন্যতা': no music, room tone only."),
    ("Z05", (291, S, None, 0.0), (311, E, None, 0.0), "Confession: no music at all; hall tone only."),
    ("Z06", (297, S, None, 0.0), (297, E, None, 0.5), "'পিনপতন নীরবতা' — crowd fully out."),
    ("Z07", (313, S, None, 0.0), (313, S, None, 3.0), "Whispers stop."),
]:
    kind = ("Music-free zone: music and psychological layers out; scene ambience continues at its level"
            if cid in ("Z04", "Z05") else
            "Near-silence: all layers except the named one drop to almost nothing (narration untouched)")
    cue(cid, "silence", a, b, kind, "n/a", "scene", "n/a", "n/a", "none", "none", why)


# ---------------- resolve ----------------
def resolve(anchor, sents):
    para, edge, phrase, off = anchor
    cands = [s for s in sents if s["paragraph_line"] == para]
    if phrase:
        cands = [s for s in cands if phrase in s["text"]] or []
    if not cands:
        return None, "anchor_not_found"
    s = cands[0] if edge == S else cands[-1]
    if s[edge] is None or s["alignment_status"] == "suspect_order":
        return None, f"sentence_{s['alignment_status']}"
    basis = s.get("timing_basis", {}).get(edge, "unknown")
    flag = "ok" if s["alignment_status"] in ("aligned", "partial") else "estimated"
    return round(max(0.0, s[edge] + off), 3), (flag, s["sentence_id"], basis)


if __name__ == "__main__":
    tr = json.load(open(sys.argv[1], encoding="utf-8"))
    sents, total = tr["sentences"], tr["timeline"]["total_duration"]
    out = []
    for c in C:
        c = dict(c)
        st, r1 = resolve(c.pop("start_anchor"), sents)
        en, r2 = resolve(c.pop("end_anchor"), sents)
        if st is not None and en is not None:
            en = min(max(en, st + 0.3), total)
        c["start"], c["end"] = st, en
        if isinstance(r1, str) or isinstance(r2, str):
            c["status"] = f"timing_unresolved ({r1}/{r2})"
        else:
            c["timing"] = {"start_sentence": r1[1], "start_basis": r1[2],
                           "end_sentence": r2[1], "end_basis": r2[2]}
            if "estimated" in (r1[0], r2[0]):
                c["status"] = "proposed (timing_estimated: anchor sentence weakly recognised)"
        out.append(c)
    out.sort(key=lambda c: (c["start"] is None, c["start"] or 0))
    json.dump({"version": 1, "story": "নিখুঁত পাপ", "total_duration": total,
               "gain_reference": "dB relative to narration short-term loudness during speech",
               "cues": out}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(out), dict(Counter(c["category"] for c in out)),
          "unresolved:", sum(c["status"].startswith("timing") for c in out))
