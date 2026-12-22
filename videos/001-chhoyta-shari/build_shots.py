"""Writes shots.json for this episode."""
import json
from pathlib import Path
here = Path(__file__).resolve().parent
T = {s["i"]: s for s in json.loads((here / "timings.json").read_text())["sentences"]}
R, N = "rafiq", "nabila"
cast = {
 R: {"type": "man", "hair": "side", "beard": "stubble", "outfit": "shirt", "color": "#7d8ca3", "color2": "#aab6c6"},
 "rafiq_floor": {"type": "man", "hair": "side", "beard": "stubble", "outfit": "shirt", "color": "#7d8ca3", "color2": "#aab6c6", "drop": 85},
 "rafiq_day": {"type": "man", "hair": "side", "beard": "stubble", "outfit": "panjabi", "color": "#d8d2c0", "color2": "#b7a988"},
 "rafiq_young": {"type": "man", "hair": "side", "outfit": "shirt", "color": "#8a9a78", "color2": "#c3cdb2"},
 "rafiq_boy": {"type": "boy", "hair": "short", "outfit": "tshirt", "color": "#a8894f"},
 N: {"type": "woman", "age": "young", "hair": "bun", "outfit": "kameez", "color": "#6b8a80", "skin": "#d29c76"},
 "nabila_day": {"type": "woman", "age": "young", "hair": "bun", "outfit": "kameez", "color": "#b98f5c", "color2": "#ecdcb8", "skin": "#d29c76"},
 "nabila_blue": {"type": "woman", "age": "young", "hair": "bun", "outfit": "saree", "color": "#86bcd6", "color2": "#c4dfeb", "skin": "#d29c76"},
 "nabila_rich": {"type": "woman", "age": "young", "hair": "bun", "outfit": "saree", "color": "#6d4560", "color2": "#c39a4a", "skin": "#d29c76"},
 "ma": {"type": "woman", "hair": "ghomta", "outfit": "saree", "color": "#8d9a86", "color2": "#c9cfb8", "cover": "#a3ae99"},
 "seller": {"type": "man", "age": "elder", "hair": "bald", "beard": "mustache", "outfit": "fotua", "color": "#9c8a78"},
}
shots = []


def S(a, b=None, set=None, frame="medium", light="lamp", cam="push_in", actors=(), **k):
    d = {"from": a, "to": b or a, "frame": frame, "light": light, "camera": cam}
    if set: d["set"] = set
    if actors: d["actors"] = list(actors)
    d.update(k); shots.append(d)


def part(n, frac, *a, **k):                   # a new picture part-way through sentence n
    S(n, n, *a, **k)
    shots[-1]["begin"] = round(T[n]["start"] + frac * (T[n]["end"] - T[n]["start"]), 2)


def A(i, x, face="neutral", *ch, **k):
    d = {"id": i, "x": x, "face": face, **k}
    if ch: d["changes"] = list(ch)
    return d


def P(t, x, y, s=1.0, **k): return {"type": t, "x": x, "y": y, "size": s, **k}


FLOOR = [P("gift_cream", .235, .945, 1.5), P("gift_grey", .755, .915, 1.5), P("gift_plum", .30, .90, 1.5), P("gift_gold", .385, .935, 1.5), P("gift_green", .60, .915, 1.5), P("gift_teal", .685, .94, 1.5)]
F = "rafiq_floor"
# --- hook
S(1, set="shelf", frame="wide", cam="push_in")
S(2, set="shelf", frame="wide", cam="pan_right")
S(3, frame="insert", prop="gift_gold", hands=False)
part(3, .52, frame="insert", prop="tag", hands=False)
S(4, set="bedroom_open", frame="medium", cam="still", actors=[A(R, .33, "neutral", {"at": .7, "face": "shocked"}, turn=-.4, holds="gift_jamdani")])
S(5, 5, set="street", frame="wide", cam="pan_right")
S(6, set="room", frame="wide", cam="still", door="closed", changes=[{"at": .2, "door": "open"}],
  actors=[A(R, .83, "tired", {"at": 1.0, "show": True}, {"at": 1.4, "walk_to": .55}, hidden=True, holds="gift_jamdani")])
S(7, set="dining", frame="wide", cam="push_in", actors=[A(R, .82, "tired", {"at": 1.6, "face": "sad"}, turn=-.6, look=-.8, holds="gift_jamdani")],
  props=[P("covered_food", .46, .725, 1.1), P("covered_food", .55, .73, .9), P("food_plate", .64, .735, .9)])
S(8, set="bedroom_sleep", frame="wide", cam="push_in", actors=[A(R, .40, "neutral", {"at": 1.2, "face": "smile"}, turn=.6, look=.8, holds="gift_jamdani")])
S(9, set="bedroom_sleep", frame="wide", cam="still", actors=[A(R, .42, "neutral", {"at": .4, "walk_to": .30}, holds="gift_jamdani")])
part(9, .68, set="bedroom_open_sleep", frame="medium", cam="still", actors=[A(R, .33, "neutral", turn=-.6, look=-.8, holds="gift_jamdani")])
S(10, set="bedroom_open_sleep", frame="close", cam="still", actors=[A(R, .33, "neutral", {"at": .7, "face": "shocked"}, turn=-.4, look=-.8)])
S(11, set="shelf", frame="wide", cam="push_in")
S(12, set="bedroom_open", frame="medium", actors=[A(R, .33, "worried", turn=-.5, look=-.8, holds="gift_jamdani")])
part(12, .55, frame="insert", prop="gift_teal", hands=False)
S(13, set="shelf", frame="wide", cam="pan_right")
part(13, .42, frame="insert", prop="saree_white", hands=False)
S(14, set="bedroom_open", frame="close", cam="still", actors=[A(R, .33, "shocked", {"at": 1.3, "face": "worried"}, turn=-.3, look=-.6)])
S(15, set="bedroom_open_sleep", frame="wide", cam="pull_out", actors=[A(R, .33, "worried", turn=-.5, look=-.7)])
# --- mother
S(16, set="shop", light="warm", frame="wide", transition="dissolve", actors=[A("ma", .36), A("rafiq_boy", .27, "smile"), A("seller", .66, "neutral")], props=[P("saree_tant", .55, .715, 1.2)])
S(17, set="shop", light="warm", frame="two", actors=[A("rafiq_boy", .27, "smile", look=.8, turn=.4), A("ma", .36, "smile", turn=.3)])
S(18, frame="insert", light="warm", prop="saree_tant", skin="#c98a63")
part(18, .36, set="shop", light="warm", frame="medium", cam="still", actors=[A("ma", .36, "neutral", {"at": 1.4, "face": "sad"}, holds="saree_tant"), A("rafiq_boy", .27, "worried", look=.8, turn=.5)])
part(18, .68, set="shop", light="warm", frame="medium", cam="still", actors=[A("seller", .62, "neutral", look=-.8, turn=-.4), A("ma", .40, "sad", {"at": .3, "arms": "reach"}, turn=.5)], props=[P("saree_tant", .535, .715, 1.2)])
S(19, set="shop", light="warm", frame="close", cam="still", actors=[A("ma", .36, "sad", {"at": 1.3, "face": "smile"}, turn=.3)])
S(20, set="shop", light="warm", frame="close", actors=[A("rafiq_boy", .27, "sad", {"at": 2.2, "face": "angry"}, look=.7, turn=.4)])
part(20, .5, set="street", light="warm", frame="wide", cam="pull_out", actors=[A("ma", .44, "tired", turn=.4), A("rafiq_boy", .36, "sad", look=.9, turn=.6)])
# --- fourteen-hour days
S(21, set="office", light="day", frame="medium", transition="dissolve", actors=[A(R, .5, "smile", pose="sit")])
S(22, set="office", light="lamp", frame="wide", actors=[A(R, .5, "tired", {"at": 1.2, "arms": "phone"}, pose="sit")])
part(22, .24, set="dining", light="dawn", frame="wide", cam="still", actors=[A("nabila_day", .45, "sad", pose="sit", look=.6)], props=[P("bowl", .56, .73), P("food_plate", .64, .735, .9)])
part(22, .52, set="office", light="blue", frame="close", actors=[A(R, .5, "tired", pose="sit")])
part(22, .76, frame="insert", prop="gift_plum")
S(23, set="room", frame="medium", actors=[A(N, .42, "neutral", {"at": 1.4, "face": "smile"}, turn=.3), A(R, .62, "tired", turn=-.4)])
S(24, set="room", frame="medium", cam="still", actors=[A(N, .42, "smile", {"at": 2.5, "face": "sad"}, holds="gift_green")])
part(24, .56, set="kitchen", frame="wide", actors=[A(N, .62, "sad", turn=.6, look=.8, arms="reach")])
S(25, set="shelf", frame="wide", cam="push_in")
# --- the boxes
S(26, set="bedroom_out_sleep", frame="wide", cam="still", transition="dissolve", actors=[A(F, .44, "worried", {"at": .8, "arms": "reach"}, pose="sit", facing=-1)], props=[FLOOR[2], FLOOR[3]])
S(27, frame="insert", prop="gift_plum")
part(27, .30, set="balcony", frame="medium", light="blue", actors=[A(R, .5, "tired", pose="stand", arms="phone")])
part(27, .66, set="dining", frame="wide", cam="still", actors=[A(N, .45, "sad", pose="sit"), A(R, .82, "worried", turn=-.6, look=-.8)], props=[P("bowl", .56, .73, 1.2)])
S(28, frame="insert", prop="gift_gold")
part(28, .32, set="office", light="day", frame="medium", actors=[A(R, .5, "worried", pose="sit", arms="phone")])
part(28, .62, set="street", light="dawn", frame="wide", cam="pan_right", actors=[A("nabila_day", .40, "sad")], props=[P("car", .62, .80, 3.0)])
S(29, set="bedroom_out", frame="medium", actors=[A(F, .49, "worried", pose="sit", tilt=4, arms="hold")], props=FLOOR)
S(30, frame="insert", prop="tag", light="bulb")
part(30, .48, set="bedroom_out", frame="close", cam="still", actors=[A(F, .49, "worried", {"at": 1.0, "face": "sad"}, pose="sit", tilt=5)])
S(31, set="bedroom_out_sleep", frame="wide", cam="pull_out", actors=[A(F, .49, "sad", pose="sit", tilt=6)], props=FLOOR)
# --- blue saree, diary
S(32, set="bedroom_out", frame="medium", cam="still", actors=[A(F, .49, "worried", {"at": 2.2, "holds": "saree_blue", "arms": "hold"}, pose="sit")], props=FLOOR)
S(33, frame="insert", prop="saree_blue")
part(33, .55, frame="insert", prop="diary", hands=False, changes=[{"at": .1, "lift": True, "over": .6}])
S(34, frame="insert", prop="saree_blue")
S(35, set="bedroom_out", frame="close", actors=[A(F, .49, "sad", {"at": 1.8, "face": "smile"}, pose="sit", tilt=4)])
S(36, set="shop", light="warm", frame="medium", transition="dissolve", actors=[A("rafiq_young", .36, "worried", {"at": 3.5, "face": "smile"}, holds="saree_blue")])
part(36, .62, set="room", light="warm", frame="two", cam="still", actors=[A("rafiq_young", .40, "smile", turn=.4, holds="saree_blue"), A(N, .58, "neutral", {"at": .8, "face": "smile"}, turn=-.4)])
S(37, set="street", light="storm", frame="wide", cam="still", fx=["rain"], actors=[A("rafiq_young", .47, "shocked", {"at": 1.0, "face": "smile"}), A("nabila_blue", .57, "smile")], props=[P("umbrella", .52, .315, 3.2)])
S(38, set="street", light="storm", frame="two", cam="push_in", fx=["rain"], actors=[A("rafiq_young", .47, "smile", turn=.4), A("nabila_blue", .57, "smile", turn=-.4)], props=[P("umbrella", .52, .315, 3.2)])
part(38, .38, set="tea_stall", light="warm", frame="wide", fx=["rain"], actors=[A("rafiq_young", .43, "smile", turn=.4, front=True, holds="cup"), A("nabila_blue", .57, "smile", turn=-.4, front=True, holds="cup")])
part(38, .70, set="tea_stall", light="warm", frame="close", cam="still", fx=["rain"], actors=[A("nabila_blue", .57, "smile", turn=-.3, look=-.6)])
S(39, set="bedroom_out", frame="medium", cam="still", transition="dissolve", actors=[A(F, .49, "sad", {"at": 1.6, "holds": "diary", "arms": "hold"}, pose="sit")], props=FLOOR)
S(40, set="bedroom_out", frame="close", actors=[A(F, .49, "worried", pose="sit", tilt=4)])
part(40, .45, frame="insert", prop="diary")
S(41, set="bedroom_out", frame="medium", cam="still", actors=[A(F, .49, "worried", {"at": .8, "face": "shocked"}, pose="sit", holds="diary")], props=FLOOR)
S(42, 43, set="bedroom_out", frame="close", cam="still", actors=[A(F, .49, "worried", pose="sit", tilt=4)])
S(44, frame="insert", prop="page_title")
S(45, set="bedroom_out_sleep", frame="wide", actors=[A(F, .49, "worried", pose="sit", tilt=5, holds="diary")], props=FLOOR)
S(46, frame="insert", prop="page_feb")
S(47, 48, set="balcony", light="lamp", frame="wide", transition="dissolve", actors=[A(R, .46, "neutral", {"on": 48, "face": "smile"}, turn=.4), A(N, .58, "smile", turn=-.4)])
S(49, set="balcony", light="lamp", frame="two", actors=[A(R, .46, "smile", turn=.4), A(N, .56, "smile", turn=-.4)])
S(50, frame="insert", prop="page_jul")
S(51, set="street", light="storm", frame="wide", fx=["rain"], cam="still", actors=[A(R, .30, "neutral", {"at": .2, "walk_to": .55})])
S(52, set="room", light="storm", frame="wide", fx=[], cam="still", door="open", actors=[A(R, .80, "smile", {"at": .3, "walk_to": .62}), A(N, .36, "neutral", {"at": .8, "face": "smile"}, turn=.6, look=.8)])
S(53, frame="insert", light="warm", prop="khichuri", hands=False)
S(54, frame="insert", prop="page_oct")
S(55, set="office", light="day", frame="medium", cam="still", actors=[A(R, .5, "tired", {"at": .9, "face": "smile"}, pose="sit", holds="phone")])
S(56, frame="insert", light="warm", prop="fuchka", hands=False)
part(56, .5, set="street", light="warm", frame="wide", cam="still", actors=[A(R, .28, "smile", {"at": 0, "walk_to": .50}), A(N, .38, "smile", {"at": 0, "walk_to": .60})])
S(57, set="bedroom_out", frame="medium", transition="dissolve", actors=[A(F, .49, "sad", pose="sit", holds="diary")], props=FLOOR)
S(58, set="bedroom_out", frame="close", cam="still", actors=[A(F, .49, "sad", pose="sit", tilt=4)])
S(59, frame="insert", prop="page_title")
part(59, .33, set="bedroom_out_sleep", frame="wide", cam="pull_out", actors=[A(F, .49, "sad", pose="sit", tilt=6, holds="diary")], props=FLOOR)
part(59, .68, frame="insert", prop="diary")
S(60, set="bedroom_out", frame="close", cam="still", actors=[A(F, .49, "sad", {"at": .5, "face": "crying"}, pose="sit", tilt=5)])
# --- she wakes
S(61, set="bedroom_out", frame="medium", cam="still", actors=[A(F, .49, "crying", {"at": 1.6, "turn": .7, "look": .9}, pose="sit", holds="diary")], props=FLOOR)
S(62, set="bedroom_out", frame="wide", cam="still", actors=[A(N, .70, "tired", turn=-.5, look=-.7), A(F, .44, "sad", pose="sit", holds="diary")], props=FLOOR)
S(63, set="bedroom_out", frame="close", cam="still", actors=[A(N, .70, "tired", {"at": .6, "turn": -.8, "look": -1}, {"at": 2.0, "face": "worried"})])
part(63, .33, set="bedroom_out", frame="wide", cam="pan_left", actors=[A(N, .70, "worried", turn=-.6, look=-.8), A(F, .44, "sad", pose="sit", holds="diary")], props=FLOOR)
part(63, .66, frame="insert", prop="diary", fx=["shake"])
S(64, set="bedroom_out", frame="close", actors=[A(N, .70, "neutral", turn=-.4, look=-.7)])
S(65, set="bedroom_out", frame="medium", cam="still", actors=[A(N, .70, "worried", {"at": .8, "arms": "chest"}, turn=-.4, look=-.6)])
S(66, set="bedroom_out", frame="wide", actors=[A(N, .70, "worried", turn=-.5, look=-.7), A(F, .44, "sad", {"at": .8, "turn": .7, "look": .9}, pose="sit", holds="diary")], props=FLOOR)
S(67, set="bedroom_out", frame="close", cam="still", actors=[A(N, .70, "sad", turn=-.4, look=-.6)])
S(68, 69, set="bedroom_out", frame="close", cam="still", actors=[A(F, .44, "sad", {"at": .3, "tilt": 0, "turn": .5, "look": .8}, pose="sit", tilt=8)])
S(70, set="bedroom_out", frame="medium", actors=[A(F, .44, "sad", pose="sit", turn=.5, look=.8, holds="diary")], props=FLOOR)
S(71, set="bedroom_out", frame="two", cam="still", actors=[A(F, .48, "sad", pose="sit", turn=.5, look=.8), A(N, .70, "sad", turn=-.4, look=-.6)], props=[FLOOR[0], *FLOOR[2:4]])
S(72, set="bedroom_out", frame="wide", cam="still", actors=[A(N, .72, "sad", pose="sit"), A(F, .44, "sad", pose="sit", turn=.5, look=.8)], props=[FLOOR[0], *FLOOR[2:4]])
S(73, set="bedroom_out", frame="close", actors=[A(N, .72, "tired", pose="sit", tilt=3)])
S(74, set="bedroom_out", frame="medium", actors=[A(N, .72, "tired", pose="sit", turn=-.3, look=-.7, arms="hold")])
S(75, set="bedroom_out", frame="close", cam="still", actors=[A(F, .44, "sad", {"at": .5, "tilt": 6}, pose="sit", turn=.3)])
S(76, set="bedroom", frame="medium", light="warm", cam="still", transition="dissolve", actors=[A(N, .32, "smile", {"at": 2.6, "face": "neutral"}, turn=-.4, holds="gift_cream")])
S(77, set="shelf", frame="wide", cam="pan_right")
part(77, .45, set="bedroom_out", frame="close", cam="still", actors=[A(N, .72, "neutral", {"at": .8, "face": "smile"}, pose="sit", turn=-.2)])
S(78, set="room", light="blue", frame="wide", cam="push_in", transition="dissolve", actors=[A("nabila_rich", .60, "sad")])
S(79, set="bedroom_out", frame="close", cam="still", actors=[A(N, .72, "crying", pose="sit", turn=-.2, look=-.6)])
S(80, set="bedroom_out", frame="close", cam="still", actors=[A(F, .44, "crying", pose="sit", tilt=5)])
S(81, set="bedroom_out", frame="wide", cam="still", actors=[A(N, .72, "sad", pose="sit", turn=-.4), A(F, .50, "sad", pose="sit", holds="saree_blue")], props=[FLOOR[2], FLOOR[3]])
part(81, .5, frame="insert", prop="saree_blue", skin="#d29c76")
S(82, set="bedroom_out", frame="close", cam="still", actors=[A(N, .72, "sad", {"at": .9, "face": "smile"}, pose="sit", turn=-.3)])
S(83, set="tea_stall", light="warm", frame="wide", transition="dissolve", fx=["rain"], actors=[A("rafiq_young", .43, "smile", turn=.6, look=1, front=True), A("nabila_blue", .57, "smile", turn=-.2, front=True, holds="cup")])
part(83, .55, set="tea_stall", light="warm", frame="close", cam="still", fx=["rain"], actors=[A("rafiq_young", .43, "smile", turn=.6, look=1)])
S(84, set="bedroom_out", frame="medium", transition="dissolve", actors=[A(N, .72, "smile", {"at": 2.2, "face": "sad"}, pose="sit", turn=-.4, look=-.6)])
S(85, set="bedroom_out", frame="wide", cam="pull_out", actors=[A(N, .72, "sad", pose="sit", turn=-.3), A(F, .50, "sad", pose="sit", tilt=5, holds="saree_blue")], props=[FLOOR[2], FLOOR[3]])
S(86, set="bedroom_out", frame="close", actors=[A(F, .50, "sad", pose="sit", turn=.3)])
S(87, set="office", light="blue", frame="wide", actors=[A(R, .5, "tired", pose="sit")])
S(88, set="bedroom_out", frame="two", cam="still", light="dawn", transition="dissolve", actors=[A(F, .56, "tired", pose="sit", turn=.3), A(N, .72, "neutral", pose="sit", turn=-.3)])
# --- morning
D, ND = "rafiq_day", "nabila_day"
TEA = [P("cup", .43, .715, .9), P("cup", .59, .715, .9), P("food_plate", .51, .74, .9)]
S(89, set="morning", light="day", frame="wide", transition="fade", actors=[A(D, .37, "neutral", pose="sit"), A(ND, .65, "neutral", pose="sit")], props=TEA)
S(90, set="table_top", light="day", frame="wide", cam="push_in", props=[P("cup", .28, .60, 2.6), P("phone_ring", .56, .66, 3.4), P("food_plate", .80, .72, 2.4)])
S(91, set="morning", light="day", frame="medium", actors=[A(D, .37, "worried", {"at": .8, "look": .9, "tilt": 4}, pose="sit")], props=TEA)
S(92, set="morning", light="day", frame="close", cam="still", actors=[A(D, .37, "tired", {"at": 1.4, "face": "neutral"}, pose="sit", tilt=5, look=.7)])
part(92, .44, set="table_top", light="day", frame="wide", cam="pan_right", props=[P("cup", .28, .60, 2.6), P("phone_down", .78, .56, 3.0)])
S(93, set="morning", light="day", frame="medium", cam="still", actors=[A(D, .40, "neutral", {"at": .8, "face": "smile"}, pose="sit", turn=.5, look=.8, front=False), A(ND, .65, "neutral", pose="sit", turn=-.4)], props=[P("gift_jamdani", .53, .70, 1.2), P("cup", .60, .715, .9)])
part(93, .55, set="morning", light="day", frame="close", cam="still", actors=[A(D, .37, "neutral", pose="sit", turn=.4, look=.8)])
S(94, set="morning", light="day", frame="medium", actors=[A(ND, .65, "neutral", pose="sit", turn=-.4, look=-.7)], props=[P("gift_jamdani", .53, .70, 1.2), P("cup", .60, .715, .9)])
S(95, set="morning", light="day", frame="two", actors=[A(D, .40, "smile", pose="sit", turn=.5, look=.8), A(ND, .62, "neutral", {"at": 1.8, "face": "smile"}, pose="sit", turn=-.5, look=-.8)], props=[P("gift_jamdani", .51, .70, 1.2)])
S(96, set="table_top", light="day", frame="wide", cam="still", props=[P("cup", .28, .60, 2.6), P("phone_down", .78, .56, 3.0)])
S(97, 98, set="morning", light="day", frame="close", cam="still", actors=[A(D, .37, "neutral", {"on": 97, "face": "smile"}, pose="sit", turn=.4, look=.8)])
S(99, set="morning", light="day", frame="medium", cam="still", actors=[A(ND, .65, "neutral", {"at": .5, "tilt": 5, "look": .8, "turn": .3}, {"at": 3.4, "turn": -.5, "look": -.8, "tilt": 0}, pose="sit")], props=[P("gift_jamdani", .53, .70, 1.2), P("cup", .60, .715, .9), P("phone_down", .73, .735, .9)])
S(100, set="morning", light="day", frame="close", actors=[A(ND, .65, "neutral", {"at": .8, "face": "smile"}, pose="sit", turn=-.4, look=-.7)])
S(101, set="table_top", light="day", frame="wide", cam="still", props=[P("cup", .17, .58, 2.4), P("gift_last", .52, .58, 5.0)])
thumbs = [
 {"set": "bedroom_open", "light": "warm", "frame": "close", "actors": [A(R, .33, "shocked", turn=-.15, look=-.3, holds="gift_jamdani", arms="show")],
  "text": {"headline": "কেন পরেনি?", "side": "right"}},
 {"set": "bedroom_out", "light": "blue", "frame": "two", "actors": [A(N, .63, "shocked", pose="sit", turn=-.4, look=-.9), A(F, .49, "worried", pose="sit", look=-.4, holds="diary", arms="show")],
  "text": {"headline": "ডায়েরিতে কী?", "side": "left"}},
 {"set": "bedroom_out", "light": "warm", "frame": "close", "actors": [A(F, .49, "crying", pose="sit", tilt=4, holds="saree_blue", arms="show")],
  "text": {"headline": "৬৫০ টাকার শাড়ি", "lines": ["এত যত্নে লুকানো কেন?"], "side": "left"}},
]
(here / "shots.json").write_text(json.dumps({"cast": cast, "hero_prop": "gift_jamdani", "shots": shots, "thumbnails": thumbs}, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(shots), "shots")
