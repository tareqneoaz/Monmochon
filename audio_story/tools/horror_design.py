"""Sound-design pass: cue_sheet v3 -> v4 (horror score + design layers). Keeps cue_sheet_v3.json."""
import json, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
cs = json.loads((ROOT / "cue_sheet.json").read_text(encoding="utf-8"))
shutil.copy(ROOT / "cue_sheet.json", ROOT / "cue_sheet_v3.json")
cues = [c for c in cs["cues"] if c["layer"] != "music"]          # old synth pads out

def C(id, s, e, layer, sound, gain, fi, fo, loop, desc, reason, duck=None):
    c = dict(id=id, start=s, end=e, layer=layer, sound=sound, description=desc, library_keywords=[],
             gain_db=gain, fade_in=fi, fade_out=fo, loop=loop, reason=reason, source_plan="synth (horror design pass, Dec 2)")
    if duck is not None:
        c["duck_db"] = duck
    return c

new = [
 # ambience
 C("AW1_storm_wind", 0.0, 39.4, "ambience", "A_storm_wind", -31, 0.3, 1.2, True, "Wind howling through the tin gaps, whistles, tin-roof creaks", "The storm presses on the shop"),
 C("AW2_storm_wind_9pm", 205.6, 253.0, "ambience", "A_storm_wind", -30, 1.0, 0.5, True, "Same wind, 9 PM", "Back in the storm"),
 C("AW3_storm_wind_after", 254.0, 305.2, "ambience", "A_storm_wind", -30, 2.5, 0.8, True, "Wind returns after the silence", "World returns after the reveal"),
 C("AS1_shutter_wind", 127.9, 139.2, "ambience", "A_shutter", -31, 0.8, 0.8, False, "Wind whistling under the half-open shutter; a slow metal creak", "Emptiness: Karim is gone"),
 C("AC1_bank_clock", 139.0, 172.4, "ambience", "A_clock", -34, 1.0, 0.8, True, "A wall clock ticking in the bank office", "Time and old records; tension under calm"),
 # score
 C("MS01_cold_open_strings", 11.4, 27.45, "music", "S_cold_open", -23, 0.0, 0.05, False, "Dissonant string cluster E-F-B, tremolo tightening, hard stop", "Matin's threat"),
 C("MH01_heartbeat", 20.0, 27.4, "music", "H_heart_slow", -26, 0.5, 0.05, False, "Slow heartbeat under the threat", "Fear in the body", duck=2),
 C("MG01_glass", 28.0, 39.4, "music", "S_glass", -30, 0.0, 0.0, False, "Bowed-glass tone, still and eerie", "The empty chair: the question"),
 C("MP01_curious_piano", 67.0, 94.6, "music", "S_curious", -27, 0.5, 1.5, False, "Sparse high piano notes, slightly off", "The odd shop", duck=5),
 C("MS02_trust", 94.6, 106.9, "music", "S_trust", -28, 2.0, 1.0, False, "Warm soft strings", "Trust grows"),
 C("MS03_unease", 106.9, 120.9, "music", "S_unease", -25, 1.5, 0.6, False, "Low tritone strings, slow tremolo", "Hidden papers; the watcher"),
 C("MS04_grave", 149.5, 172.4, "music", "S_grave", -25, 2.5, 1.0, False, "Grave minor strings", "The fraud revealed"),
 C("MS05_menace", 179.7, 196.0, "music", "S_menace", -25, 1.5, 1.0, False, "Low C-C# cluster, slow tremolo", "Matin in their home"),
 C("MS06_whisper", 196.2, 205.3, "music", "S_whisper", -33, 2.0, 1.0, False, "A single high harmonic, almost silence", "The secret handover", duck=3),
 C("MS07_standoff", 214.4, 253.0, "music", "S_standoff", -22, 2.0, 0.04, False, "Cluster rising a fourth, tremolo 5->16 Hz, crescendo, hard cut", "The standoff builds to the silence"),
 C("MH02_heartbeat_fast", 224.6, 253.0, "music", "H_heart_fast", -24, 1.5, 0.04, False, "Heartbeat accelerating 62->124 bpm, hard cut", "Panic rising", duck=2),
 C("MR01_riser", 246.6, 253.0, "music", "H_riser", -21, 0.0, 0.0, False, "Noise sweep + rising cluster + accelerating ticks, hard cut", "Into the silence before the reveal", duck=4),
 C("MS08_action", 283.9, 304.8, "music", "S_action", -26, 0.5, 1.5, False, "Agitato string tremolo", "Sirens, the fight"),
 C("MS09_resolve", 316.6, 350.9, "music", "S_resolve", -25, 3.0, 1.2, False, "Warm major strings, slow changes", "Justice"),
 C("MS10_tender", 351.0, 397.5, "music", "S_tender", -26, 1.5, 3.5, False, "Tender strings + soft piano", "Home"),
 # design hits (sfx layer; never more than 2 sfx at once)
 C("HS01_sting_matin", 10.8, 16.4, "sfx", "H_sting_matin", -15, 0.0, 1.0, False, "Reverse swell into a deep hit + string stab at 12.3 s", "Matin is revealed at the door"),
 C("HX01_rod_scrape", 17.4, 19.9, "sfx", "H_scrape", -25, 0.1, 0.4, False, "Iron rod dragged on the planks", "The rod, heard"),
 C("HR01_swell_flashback", 37.9, 39.4, "sfx", "H_rev_swell", -24, 0.0, 0.0, False, "Reverse swell into the dip to black", "Into the flashback"),
 C("HS02_sting_name", 118.4, 122.9, "sfx", "H_sting_name", -16, 0.0, 1.0, False, "Swell into a hit on 'Matin'", "The watcher named"),
 C("HS03_sting_home", 171.0, 176.4, "sfx", "H_sting_home", -14, 0.0, 1.0, False, "Swell through the dip, hit as the home scene opens", "Matin is in their home"),
 C("HB00_thunder_weight", 206.65, 211.0, "sfx", "H_boom", -20, 0.0, 1.0, False, "Sub weight under the 9 PM thunder", "The storm is close"),
 C("HT01_tinnitus", 242.2, 247.0, "sfx", "H_tinnitus", -30, 0.05, 1.0, False, "Ringing in the ears after the blow", "Shock"),
 C("HB01_reveal_boom", 260.25, 265.5, "sfx", "H_boom", -13, 0.0, 1.5, False, "Deep impact in the pause after the reveal line", "The reveal lands"),
 C("HR02_swell_dawn", 315.0, 316.65, "sfx", "H_rev_swell", -24, 0.0, 0.0, False, "Reverse swell into the dip before dawn", "Release"),
]
cs["cues"] = cues + new
cs["version"] = 4
cs["mix_notes"] = {"spectral_ducking": "music + ambience get an extra -4 dB at 1.5-4.5 kHz while the voice speaks",
                   "duck_db": "per-cue override of the layer ducking"}
(ROOT / "cue_sheet.json").write_text(json.dumps(cs, ensure_ascii=False, indent=1), encoding="utf-8")
sel = json.loads((ROOT / "selections.json").read_text())
shutil.copy(ROOT / "selections.json", ROOT / "selections_v2.json")
sel["version"] = 3
sel["selections"] = {k: v for k, v in sel["selections"].items() if not k.startswith("M0")}
for c in new:
    sel["selections"][c["id"]] = "a"
(ROOT / "selections.json").write_text(json.dumps(sel, indent=1))
sfx = [c for c in cs["cues"] if c["layer"] == "sfx"]
import numpy as np
mx = max(sum(1 for c in sfx if c["start"] <= t < c["end"]) for t in np.arange(0, 397.5, 0.05))
print(f"cue sheet v4: {len(cs['cues'])} cues; max simultaneous sfx {mx}")
