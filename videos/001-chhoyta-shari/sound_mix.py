"""The sound of episode 001: gifts nobody opened. Run: python sound_mix.py"""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent.parent / "tools"))
from soundstage import *
import json

# seconds of air added after these sentences, so a sound or a feeling has room
AIR = {1: 1.0, 4: .5, 9: 1.1, 13: .5, 14: .9, 15: .5, 24: .7, 26: 1.1, 28: .3, 31: .8, 33: 1.2, 36: .3, 38: 1.0, 40: .7, 43: .4, 49: .9, 53: .9,
       56: .5, 60: .6, 61: 1.3, 71: .4, 79: 1.6, 81: .4, 85: 1.2, 88: 1.6, 90: 1.0, 92: 1.0, 98: .8, 100: .5}
voice, T = repace(here, AIR, tail=5.0, drop=[29])          # 29 ("বাকি চারটা বাক্সের তো...") contradicted the opening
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
st.fx("boxes dragged", E["boxes_dragged"], Z(26) + .10, -2, -.25, "bedroom", .4, None, .2, width=.6)
st.fx("box (heavy)", box, Z(31) + .32, 0, 0, "hall", .7, [(50, 4), (200, 3), (1200, -6), (4000, -18)], .15, speed=.8)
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

# --- music: one theme (guitar, piano, strings) that follows the story and is taken away where silence says more
L = -8                                                                             # music against speech, in the pauses
st.music(M("untouched"), Z(1) + 1.4, A(9) - .4, L, (.2, 2.0))                      # boxes nobody opened, coming home late
st.music(M("untouched"), A(13) - .2, Z(14) + .15, L, (.4, .5))                     # the same theme finds the blue saree
st.music(M("mother"), A(16) - .3, Z(24) + .2, L, (.6, 1.5))                        # his mother, the vow, fourteen-hour days
st.music(M("counting"), A(27) - .15, Z(33) + .1, L - 1, (.8, .5))              # what the gifts really were
st.music(M("rain_evening"), A(34) - .2, Z(38) + 1.3, L, (.4, 2.0))                 # one umbrella, two cups of tea
st.music(M("eleven_dates"), Z(43) + .3, Z(60) + .6, L, (.4, 3.0))                  # the days she kept
st.music(M("she_speaks"), A(70) - .3, A(78) - .18, L - 3.5, (.8, .05), swell=2)      # and then nothing: the reveal is bare
st.music(M("blue_evening"), A(82) - .2, Z(88) + 1.2, L, (.3, 2.5))                 # he looked at her, not at the phone
st.music(M("ribbon"), A(93) - .2, Z(100) + .9, L, (.8, 1.2))                       # Fridays are ours
st.music(M("ribbon", 27.5), Z(101) + 3.2, T[101]["end"] + 10.2, -5, (.3, 3.0), wet=.25)  # after the ribbon, the theme comes home
st.finish(here)
