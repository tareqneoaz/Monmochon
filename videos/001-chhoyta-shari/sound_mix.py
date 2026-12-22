"""The sound of episode 001: gifts nobody opened. Run: python sound_mix.py"""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent.parent / "tools"))
from soundstage import *
import json

# seconds of air added after these sentences, so a sound or a feeling has room
AIR = {1: 1.0, 4: .5, 9: 1.1, 13: .5, 14: .9, 15: .5, 24: .7, 26: 1.1, 31: .8, 33: 1.2, 36: .3, 38: 1.0, 40: .7, 43: .4, 49: .9, 53: .9,
       56: .5, 60: .6, 61: 1.3, 71: .4, 79: 1.6, 81: .4, 85: 1.2, 88: 1.6, 90: 1.0, 92: 1.0, 98: .8, 100: .5}
voice, T = repace(here, AIR, tail=5.0)
st = Stage(voice, T)
A = lambda n: T[n]["start"]
Z = lambda n: T[n]["end"]
E = {p.stem: load(p) for p in (here / "sounds/effects").glob("*.mp3") if "previous" not in p.stem}
B = {p.stem: load(p) for p in (here / "sounds/ambience").glob("*.mp3") if "previous" not in p.stem}
score, sec = load(here / "sounds/music/score.mp3"), json.loads((here / "sounds/music/score.json").read_text())["sections"]


def M(name, skip=0.0):
    a = sec[name]["start"] + skip
    return score[:, int(a * SR):int((sec[name]["start"] + sec[name]["seconds"]) * SR)]


# --- places. Each arrives just before the picture does.
fan, shop, rain, dawn = B["night_flat_fan"], B["cloth_shop"], B["rain_on_tin"], B["morning_flat"]
st.bed(fan, A(5) - 1.0, Z(13) + .6, -19, (1.5, 1.2))
st.bed(fan, A(14), Z(15) + .4, -25, (.6, 1.0), tone=[(70, -10), (200, 0), (700, -4), (2500, -24)])       # the room closes in on him
st.bed(shop, A(16) - .6, Z(19) + 1.2, -17, (1.6, 2.0))
st.bed(fan, A(26) - .8, Z(35) + .8, -20, (1.5, 2.0))
st.bed(rain, Z(36) - .6, Z(38) + 1.6, -15, (1.2, 1.6), width=1.5)
st.bed(rain, A(37) - .3, Z(38) + .8, -18, (.5, 1.2), tone=[(60, -6), (150, 3), (500, 0), (1500, -20)])   # weight of the downpour
st.bed(fan, A(39) - .5, Z(43) + .3, -21, (1.5, .8))
st.bed(rain, A(51) - .5, Z(52) + .8, -19, (.8, 1.5), tone=[(90, -12), (250, 0), (1200, -4), (3500, -22)])  # rain outside the window
st.bed(fan, A(61) - .6, Z(73) + 1.0, -20, (1.0, 2.5))
st.bed(rain, A(83) - .4, Z(83) + .6, -20, (1.0, 1.8), tone=[(200, -10), (500, 0), (2500, -6), (6000, -24)])  # remembered rain
st.bed(dawn, Z(88) + .5, Z(98) + .8, -18, (1.4, 2.5), width=1.5)
st.bed(dawn, A(99), T[101]["end"] + 5.2, -21, (1.5, 3.0))

# --- objects
WOOD = [(60, 0), (180, 4), (900, 0), (6000, 0), (12000, -8)]
FAR = [(120, -8), (350, 0), (1600, -4), (3500, -20)]
box, thump = E["box_on_shelf"], heartbeat()
st.fx("box (1st gift)", box, Z(1) + .28, 0, .10, "wood", .45, WOOD, .15)
st.fx("wardrobe door", E["almirah_door"], Z(9) + .12, -5, -.45, "bedroom", .5, None, .25)
st.fx("heartbeat", thump, Z(14) + .24, 0, 0, "wood", .12, None, .1, align=False)
st.fx("box (memory)", box, Z(24) + .22, -4, .25, "memory", .8, FAR, .15)
st.fx("boxes dragged", E["boxes_dragged"], Z(26) + .10, -4, -.25, "bedroom", .4, None, .2, width=.6)
st.fx("box (heavy)", box, Z(31) + .32, -2, 0, "hall", .7, [(50, 4), (200, 3), (1200, -6), (4000, -18)], .15, speed=.8)
st.fx("diary falls", E["diary_falls"], Z(33) + .30, -1, .18, "bedroom", .5, None, .3)
st.fx("page", E["page_turn"], Z(40) + .30, -5, .05, "wood", .25, None, .12)
st.fx("page", E["page_turn"], Z(49) + .20, -5, .12, "wood", .25, None, .12, speed=1.08)
st.fx("page", E["page_turn"], Z(53) + .24, -5, -.05, "wood", .25, None, .12, speed=.94)
st.fx("bare steps", E["bare_steps"], Z(61) + .20, -6, .55, "bedroom", .5, None, .2)
st.fx("bare steps 2", E["bare_steps"], Z(61) + 1.05, -4, .35, "bedroom", .4, None, .2, speed=1.06)
st.fx("phone buzz", E["phone_buzz"], Z(90) + .20, 0, .30, "dining", .3, [(60, 0), (170, 4), (2500, 2), (9000, 0)], .1)
st.fx("phone face down", E["phone_face_down"], Z(92) + .30, -3, .40, "dining", .4, WOOD, .2)
st.fx("box (on her table)", box, Z(98) + .35, -1, -.10, "dining", .4, WOOD, .15)
st.fx("ribbon", E["ribbon_pulled"], Z(101) + .35, -4, .08, "wood", .2, [(150, -12), (500, 0), (3000, 3), (12000, 2)], .4)

# --- music: one theme that is almost always near, and is taken away only where the story needs silence
drone = loop(M("too_late_to_hide"), 60 * SR, 3)                                    # the low harmonium, as a floor for tense scenes
LOW = [(60, -6), (110, 2), (700, 0), (2500, -8), (8000, -20)]
L = -8                                                                             # music level against speech, in the pauses
st.music(M("blue_cotton", 3), Z(1) + 1.5, Z(4) + .5, L, (.4, 2.0))                 # the theme enters with the untouched boxes
st.music(eq(drone, LOW), A(5) - .3, Z(12) + .4, L - 3, (2.0, 2.5), swell=4)        # coming home late
st.music(M("the_blue_evening"), A(13), Z(14) + .2, L, (1.0, .6))                   # the blue saree
st.music(M("eleven_dates", 26), A(16) - .4, Z(19) + .6, L - 1, (1.5, 2.0), "memory", .3)  # his mother
st.music(M("the_vow"), A(20) - .3, Z(24) + .3, L, (1.0, 2.0), swell=3)             # the promise
st.music(eq(drone, LOW), A(26) + 1.0, Z(31) + .3, L - 2, (2.5, .6), swell=5)       # counting the boxes
st.music(M("blue_cotton", 3), A(32), Z(33) + .1, L, (1.0, 1.0))                    # the old saree in his hands
st.music(M("the_vow", 14), A(34), Z(35) + .4, L - 1, (1.5, 1.5))
st.music(M("eleven_dates"), A(36), Z(38) + 1.4, L, (1.0, 2.5))                     # the evening in the rain
st.music(eq(drone, LOW), A(39) + .3, Z(41) + .2, L - 2, (2.0, .1), swell=5)        # what has she written? it stops: no complaint
st.music(M("eleven_dates"), Z(43) + .3, Z(56) + .6, L, (.8, 3.0))                  # the eleven days
st.music(M("the_blue_evening"), A(57), Z(58) + .4, L, (1.0, 1.0))
st.music(M("the_vow", 8), A(59), Z(60) + .4, L, (1.0, 2.0), swell=3)               # his eyes blur
st.music(eq(drone, LOW), A(62), Z(71) + .3, L - 4, (3.0, 2.0))                     # she is awake
st.music(M("too_late_to_hide"), A(74) - .3, A(78) - .18, L - 2, (1.5, .05), swell=6)     # and then nothing: the reveal is bare
st.music(M("the_blue_evening"), A(82) - .2, Z(84) + 1.0, L, (.6, 2.0))             # he looked at her
st.music(M("the_vow", 20), A(86) - .2, Z(88) + 1.0, L - 1, (1.2, 2.5))             # no unreal promises
st.music(M("eleven_dates", 20), A(93), Z(98) + .3, L - 1, (2.0, 1.5))              # Fridays are ours
st.music(M("no_tiredness"), A(99), Z(100) + .8, L, (.6, 1.5))
st.music(M("eleven_dates", 13), Z(101) + 3.7, T[101]["end"] + 10.2, -6, (.15, 3.0), wet=.3)              # the last picture
st.finish(here)
