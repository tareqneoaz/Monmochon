"""Authored shot plan for নিখুঁত পাপ (Step 5).

Each row starts a shot at a transcript sentence id (`sid`). A shot runs until the
next row's sid. `198.5` means: inside sentence 198, at the caption boundary
nearest its middle (fraction after the dot).

Row format (pipe separated):
  sid | type | setup | chars | assets | description | reason | opts
type:  W wide, M medium, C close-up, D detail, O over-the-shoulder
chars: S Shafiqul, J Jahangir, Sj Sajjad, N Nusrat, Nb Nusrat (bride), H Habib,
       Mo Nusrat's mother, G groom, Se mosque-committee secretary, Cr crowd,
       A audit men, X creditors, B Sajjad as a boy (2008), K Nusrat as a child,
       P pharmacist, R Habib's absence (empty)
opts:  cam=push|pull|pan_l|pan_r|static ; s0= ; s1= (scale %) ;
       tr=cut|crossfade|dip|match (transition OUT of this shot)
A line '## key' switches the location preset (see LOCATIONS).
"""

LOCATIONS = {
 # key: (location, light_source, light_mood, fog, particles, vignette)
 "liv_tue":  ("Shafiqul's sitting room, Tuesday 4 pm", "west window through the diamond grille (hard afternoon sun)", "cold, high contrast", "very low", "dust motes in the light patch", 0.30),
 "liv_fri":  ("Shafiqul's sitting room, Friday 9 am", "east window, soft morning daylight", "cool with faint warm bounce", "low", "dust motes", 0.18),
 "ver_am":   ("Veranda, Friday morning (Kartik)", "open veranda: soft morning daylight through the grille, mango tree outside", "cool with faint warm bounce", "low", "dew drips, faint mist", 0.18),
 "stair_am": ("Stairwell and collapsible gate, Friday morning", "morning daylight through the collapsible-gate lattice", "cool, soft", "low", "dust motes", 0.20),
 "bed_day":  ("Bedroom, Friday", "one cold window", "cold", "low", "dust motes", 0.24),
 "bank08":   ("Bank cash section, May 2008 (memory)", "flat overhead tube light", "cold, desaturated (memory)", "medium", "dust", 0.26),
 "ext08":    ("Rajshahi exteriors, 2008 (memory)", "dusk sky / one street lamp", "cold, desaturated (memory)", "medium", "haze", 0.26),
 "mem_now":  ("Imagined / reported scenes (present)", "single practical light", "cold", "low-medium", "haze", 0.24),
 "lane_dusk":("Saheb Bazar lane, dusk", "last sky light between roofs, one shop bulb", "amber-dim inside, slate outside", "medium-high", "drifting haze", 0.24),
 "hab":      ("Habib's room, dusk", "one bare bulb", "amber-dim", "medium", "dust in the bulb light", 0.24),
 "din_amber":("Dining table, Friday night", "pendant lamp", "warm amber (false comfort)", "low", "steam from the rice", 0.16),
 "bed_night":("Bedroom, night", "moonlight through the window", "cold", "low", "none", 0.24),
 "gate_tue": ("Collapsible gate, Tuesday 4 pm", "hard afternoon sun through the gate lattice", "cold, high contrast", "very low", "dust", 0.30),
 "storm":    ("Rajshahi at dusk, storm gathering", "low storm light under clouds", "cold", "high", "haze", 0.30),
 "cng":      ("CNG ride to Saheb Bazar", "oncoming headlights", "cold", "high", "haze", 0.30),
 "hab_night":("Habib's room, evening (panic)", "one bare bulb, very slight flicker", "amber-dim, cold edges", "medium-high", "dust", 0.30),
 "lane_rain":("Saheb Bazar lane, drizzle", "one shop bulb, wet reflections", "cold", "high", "fine drizzle", 0.30),
 "home_8pm": ("Home, 8 pm", "match flame / one cold window", "cold", "low", "smoke wisps", 0.30),
 "ver_rain": ("Veranda, night rain", "room spill behind, occasional far lightning", "cold", "high", "rain streaks", 0.30),
 "din_cold": ("Dining table, night (exposure)", "pendant lamp, now cold-white", "cold", "low", "none", 0.30),
 "din_night":("Dining table, the whole night", "pendant lamp, cold, slowly dimming", "cold", "low", "none", 0.28),
 "dawn":     ("Bedroom window, before dawn", "pre-dawn blue in the window", "cold, soft", "low", "faint mist", 0.22),
 "hall":     ("Lakshmipur community centre, Thursday 1:30 pm", "colour string lights, then the hard daylight of the doorway", "mixed, then cold", "low", "dust", 0.26),
 "hall_gate":("Community-centre gate", "hard daylight from the open gate", "cold, high contrast", "low", "dust", 0.28),
 "street":   ("Lakshmipur road, dusk", "sodium lamps switching on one by one", "amber accent (release)", "low", "dust", 0.20),
}

PLAN = r"""
## liv_tue
1    |D|hook_letter|J|glass_table,folded_letter,framed_photo,wall_clock|Low flat angle across the glass table in near-darkness: the folded yellowed paper skids in and stops, its reflection in the glass; a tall man's finger lands on it. Out of focus behind: the photo with the empty chair, the clock at four.|The opening hook: one paper, one finger, and a photograph that will decide everything.|cam=push;s0=100;s1=104
2    |D|liv_clock|-|wall_clock|The wall clock alone in the window light, hands at four, the second hand moving.|Time is running out; the clock becomes the story's metronome.|cam=static
3    |O|liv_ots_jahangir|S,J|glass_table,sofa|Over Shafiqul's rounded shoulder: Jahangir sits bolt upright across the glass table, the grille light between them.|Puts the two men in one frame: the accused and the accuser.|cam=push;s0=100;s1=106
5    |D|liv_letter_top|J|glass_table,folded_letter,hand_top|Top-down on the letter; the grille sunlight crosses it as the index finger taps, its shadow touching the paper.|The finger and the paper: evidence, not words.|cam=push;s0=100;s1=105
7    |M|liv_two_seated|S,J|glass_table,sofa,window_grille|Both men in profile across the table, Jahangir leaning forward, Shafiqul sunk back.|Posture shows who holds the power.|cam=pan_r
9    |C|jahangir_profile|J|-|Jahangir's profile close against the bright window, spectacle bar catching a thin rim.|His cold certainty in one outline.|cam=push;s0=100;s1=106
10   |C|liv_fists|S|glass_table|Under the glass table edge: two fists on the knees, the panjabi breast pocket dark with sweat in the shadow.|Fear is shown in the hands the other man cannot see.|cam=push;s0=100;s1=107;tr=crossfade
## liv_fri
12   |M|shafiqul_portrait|S|window_grille|Shafiqul standing at the window in a white panjabi, back straight, soft morning light — a respectable man.|Introduces the public face he has built.|cam=pull;s0=104;s1=100
14   |W|salish_circle|S,Cr|chairs|A courtyard salish: a semicircle of seated men, Shafiqul on the central chair, hands raised in judgement.|The neighbourhood trusts him to judge others.|cam=pan_l
15   |M|sajjad_landing|Sj|bag|Sajjad on the stair landing in shirt and trousers, bag strap across his chest, standing tall.|The son whose pride rests on the father's honesty.|cam=push;s0=100;s1=103;tr=crossfade
## bank08
17   |W|bank_wide|-|desks,ceiling_fan,counter_grille|The 2008 cash section, empty under flat tube light, the fan turning slowly.|The memory opens on the scene of the crime, emptied of people.|cam=push;s0=100;s1=104
17.5 |D|cash_bundles|-|drawer,money|Banded bundles of notes lying in an open steel drawer under the tube light (no text).|The amount made physical, never spoken on screen.|cam=static
18   |D|bank_drawer_slide|S|desk,drawer,paper|A hand slides a paper into another man's desk drawer and closes it.|The crime shown as one quiet gesture.|cam=static
19   |W|bank_chair_dark|-|desk,chair,tube_light|Rafiq's desk cleared, his chair pushed back and empty; the tube light above it fades and goes out.|Dismissal and death implied by an empty chair and a light going out.|cam=static;tr=crossfade
## mem_now
21   |D|card_red|-|wedding_card|The red-and-gold wedding card lying on dark wood, a single cold light across it.|The cost lands on a second generation.|cam=push;s0=100;s1=104
22   |D|letter_fold|S|paper|Top-down: two hands fold a blank sheet into thirds under a desk lamp.|The secret fix he chose, made with his own hands.|cam=pan_r;tr=crossfade
## liv_tue
24   |W|liv_wide_seated|S,J|sofa,glass_table,window_grille,wall_clock|The sitting room wide: Jahangir upright on the sofa, Shafiqul small in his chair, the grille patch on the floor between them.|The intruder sits in the narrator's own room.|cam=pull;s0=105;s1=100
26   |D|letter_in_hand|J|folded_letter|Jahangir's hand holding the folded yellowed letter against his knee.|The forged paper is now in the enemy's hand.|cam=push;s0=100;s1=105
27   |O|ots_to_photo|J|framed_photo|Behind Jahangir's head and glasses: his gaze lands on the framed photo across the room.|We see what he is looking at before we know why.|cam=push;s0=100;s1=106
28   |C|photo_empty_chair|-|framed_photo|Slow push into the corner of the photo: the small empty chair.|Poses the question with the story's central symbol.|cam=push;s0=100;s1=106;tr=dip
## ver_am
29   |W|ver_dawn|-|window_grille,cane_chair,mango_tree|The quiet veranda at morning: the cane chair, the grille shadow, mango leaves outside.|A reset to calm, seven days earlier.|cam=pull;s0=104;s1=100
31   |D|mango_dew|-|mango_tree|Mango leaves backlit; a drop of dew gathers and falls.|Quiet time, before the trouble.|cam=static
33   |W|ver_wide|S|cane_chair,ledger,window_grille|Shafiqul in the cane chair, ledger on his knee, the grille light across the floor.|His ordinary, orderly life.|cam=push;s0=100;s1=103
34   |C|ver_hand_pen|S|ledger,pen|His hand with the blue ballpoint resting over the ledger column.|The habit lives in this hand.|cam=pan_r
36   |D|ledger_tick|S|ledger,pen,tick_mark|Top-down: the pen draws the small bent triangle tick at the lower-left of a sum, in warm light.|Motif 1 introduced harmless and warm: the tick is his signature.|cam=push;s0=100;s1=105
37   |M|ver_sajjad_door|Sj|tea_cup,door_frame|Sajjad steps into the veranda doorway with a tea cup, steam in the light.|The son arrives into the father's calm.|cam=static
39   |C|tea_steam|-|tea_cup|The cup in Sajjad's hand, steam curling through a beam of light.|A warm domestic beat before the needle.|cam=push;s0=100;s1=103
40   |O|ots_ledger|S,Sj|ledger,tick_mark|Over Sajjad's shoulder, looking down at his father's ledger and the little ticks.|The son already knows the tick; the plant for the payoff.|cam=push;s0=100;s1=104
42   |D|pen_cap|S|pen|The pen being capped slowly.|"Habits don't go easily" — the habit closed, not ended.|cam=static
44   |M|ver_two_seated|S,Sj|cane_chair,chair,tea_cup,window_grille|Father and son seated side by side behind the grille, tea between them.|A loving frame that will break later.|cam=pan_l
46   |W|almirah_day|-|steel_almirah|Cutaway: the closed steel almirah in the bedroom, a stripe of morning light across its door.|The locker is named; the hidden weight sits behind that door.|cam=push;s0=100;s1=104
48   |C|ver_father_profile|S|-|Shafiqul's profile nodding, eyes down to the ledger.|He guards the almirah with a casual voice.|cam=static
52   |M|ver_sajjad_profile|Sj|tea_cup|Sajjad in profile, cup lifted, smiling at the clove joke.|Innocent warmth.|cam=pull;s0=103;s1=100
## liv_fri
55   |D|clock_nine|-|wall_clock|The clock at nine.|The day's doorbell is about to ring.|cam=static
56   |M|sajjad_at_photo|Sj|framed_photo|Sajjad stops before the framed photo on the left wall, back to camera.|The photo is introduced through the son's eyes.|cam=push;s0=100;s1=103
58   |D|photo_full|-|framed_photo|The framed 2008 farewell photo: a row of figures, a gold date strip beneath.|The evidence hangs in plain sight.|cam=push;s0=100;s1=104
60   |C|photo_pair|-|framed_photo|Closer: two figures side by side in the photo, the manager and Shafiqul.|He stands beside the man whose seal he will use.|cam=pan_r
61   |D|photo_chair|-|framed_photo|Into the photo's corner: the small empty chair.|Motif 2: Rafiq is present only as absence.|cam=push;s0=100;s1=106
## stair_am
64   |W|stair_gate_bell|S|collapsible_gate,stairs|From the top of the stairwell: the collapsible gate below in morning light, a shadow waiting beyond it.|Someone has come; the past is at the door.|cam=push;s0=100;s1=103
66   |M|stairs_up|Sj,N|stairs|Sajjad climbs the stairs; a young woman follows, orna over one shoulder, her braid behind.|A stranger enters the house.|cam=pan_l
68   |M|ver_nusrat_stand|N|door_frame|Nusrat in the veranda doorway, calm and tired in her posture.|Her stillness says more than a description.|cam=static
69   |D|card_in_hands|N|wedding_card|Her two hands holding the red-and-gold wedding card.|Sindoor appears: the card is the cost.|cam=push;s0=100;s1=104
## ver_am
70   |M|ver_salam|S,N|-|Nusrat bends to touch his feet; Shafiqul steps back.|He cannot accept respect from her — and we don't know why yet.|cam=static
73   |C|nusrat_profile|N|-|Nusrat's profile, still, a soft rim of light.|The name lands on a quiet image.|cam=static
76   |D|ledger_slip|S|ledger,table|The ledger slipping from his hand; his palm pins it to the table.|Shock shown through the hands.|cam=push;s0=100;s1=106
79   |W|child_doorway|K|door_frame|A small girl alone in a dim doorway, holding the frame, back to us.|Memory of the six-year-old, without showing grief directly.|cam=static;tr=crossfade
80   |O|ots_nusrat_adult|S,N|door_frame|Over Shafiqul's shoulder: adult Nusrat standing in the same pose; he lifts a hand toward a chair.|Eighteen years collapse into one frame.|cam=push;s0=100;s1=104
83   |M|ver_two_standing|S,N|chair|Shafiqul gestures her to a chair, his posture over-warm.|The performance resumes.|cam=pan_r
85   |M|ver_nusrat_seated|N|chair,wedding_card|Nusrat on the very edge of a chair, holding the card out with both hands.|Her humility makes his guilt heavier.|cam=static
89   |C|card_handover|S,N|wedding_card|Two pairs of hands with the card between them.|The invitation passes to the man who caused the wound.|cam=push;s0=100;s1=104
92   |D|card_envelope|S|wedding_card|Top-down: the envelope with neat blue handwriting (implied as unreadable lines).|The address that names him a friend.|cam=pan_r
94   |C|cold_fingers|S|wedding_card|His fingers on the envelope go still; the light cools.|"Father's beloved colleague" cuts deepest.|cam=push;s0=100;s1=106
## ext08
96   |W|rafiq_lane_2008|Cr|-|2008: a narrow lane before a modest house at dusk, a few figures walking away from it.|Everyone avoided the "thief's" home.|cam=pan_l
98   |M|shafiqul_alone_2008|S|-|Shafiqul alone in that courtyard, head bowed, white panjabi.|The only mourner — and the culprit.|cam=push;s0=100;s1=104
100  |D|money_into_hand|S,Mo|-|His hand pressing folded notes into a woman's hand, sari edge visible.|The charity that bought eighteen years of trust.|cam=static
101  |C|half_lit_profile|S|-|Shafiqul's profile split by light and dark.|The two faces of one man.|cam=push;s0=100;s1=105;tr=crossfade
## ver_am
102  |D|tray_untouched|-|tray,glass,biscuits|A tray: a glass of water, biscuits untouched.|Her unease shown in what she doesn't take.|cam=static
104  |D|card_open|S|wedding_card|The card opened in his hands, red and gold, lines of print implied.|The groom's details, the future at stake.|cam=pan_r
106  |M|ver_father_speaking|S|wedding_card|Shafiqul seated with the card, leaning toward her.|The hollow blessing.|cam=push;s0=100;s1=103
108  |C|nusrat_down|N|-|Nusrat's bowed profile, eyelids lowered.|Fear she has carried alone.|cam=static
110  |W|ver_three|S,Sj,N|cane_chair,chair,window_grille|The veranda wide: three still figures, the grille light dimming.|Her whisper makes the room go quiet.|cam=push;s0=100;s1=104
111  |C|shafiqul_startle|S|-|Shafiqul's profile lifts sharply.|Real alarm under the polite surprise.|cam=static
114  |D|orna_fingers|N|-|Her fingers twisting the corner of the orna.|Anxiety without a face.|cam=push;s0=100;s1=104
116  |W|jahangir_doorway|J|door_frame|A tall ramrod silhouette in a bright doorway, glasses, hands behind his back.|Introduces the antagonist by outline alone.|cam=push;s0=100;s1=105
118  |C|nusrat_profile2|N|-|Nusrat's profile, head lifted to say the bank case.|The old case returns.|cam=static
119  |C|chest_pocket|S|-|His hand pressed to the panjabi breast pocket.|Heart and pocket: the guilt's physical place.|cam=push;s0=100;s1=106
## mem_now
121  |W|mother_house_night|J,Mo|door_frame|Night: a small room, a seated woman small in the lamp light, a tall silhouette filling the doorway.|The humiliation she describes, seen as scale.|cam=push;s0=100;s1=104
123  |M|mother_bowed|Mo|-|Nusrat's mother bowed on a bed edge, anchal over her head.|Insult received in silence.|cam=static
125  |C|jahangir_finger|J|-|Jahangir's raised index finger, rim-lit, laying down terms.|His demand: paper from the bank.|cam=push;s0=100;s1=105
## ver_am
128  |M|ver_sajjad_lean|Sj|tea_cup|Sajjad leans forward, cup set down, asking.|The son's innocent question is the sharpest.|cam=pan_l
131  |C|sajjad_question|Sj|-|Sajjad's profile turned to his father, waiting.|"What really happened with Rafiq uncle?"|cam=push;s0=100;s1=104
133  |O|ots_nusrat_eyes|S,N|-|Over Shafiqul's shoulder (he does not turn to his son): Nusrat looking up at him.|Her helpless trust.|cam=push;s0=100;s1=104
135  |D|dismissal_letter|-|official_letter,tin_trunk|A single old official letter, blank but for a round seal shape, on a tin trunk lid.|The only paper the family ever got.|cam=static
138  |C|nusrat_question|N|-|Push in on Nusrat's profile as she asks who took the money.|The direct question.|cam=push;s0=100;s1=107
140  |W|ver_air_heavy|S,N|window_grille,mango_tree|The veranda wide; the leaves outside stop moving, the light dims.|The air itself turns heavy.|cam=static
142  |M|blessing_hand|S,N|-|Shafiqul's hand raised over her head in a fatherly blessing.|A lie told as comfort.|cam=pull;s0=104;s1=100
145  |W|ver_lie_wide|S,N|window_grille,cane_chair|Wide: the two figures on the veranda, the morning light gone flat and grey.|The promise of help, made by the culprit.|cam=static
147  |W|gate_nusrat_leaving|N|collapsible_gate,lane|From the veranda above: Nusrat walks out through the gate, glancing back once.|He is her last hope.|cam=pan_r
## bed_day
149  |D|door_bolt|S|door_bolt|He enters the bedroom; the door bolt slides shut from inside.|He shuts the world out.|cam=static
151  |M|almirah_open|S|steel_almirah,window|The steel almirah's doors open; his silhouette in the cold window light.|The hiding place is opened.|cam=push;s0=100;s1=104
152  |D|locker_key|S|locker,key|The small key turns in the inner locker.|A ritual of secrecy.|cam=static
153  |D|file_reveal|-|khaki_file,red_ribbon,land_deeds|Beneath the deeds in darkness: the khaki file tied with a red ribbon, one blade of light on it.|Motif 3 introduced: closed and hidden.|cam=push;s0=100;s1=105
155  |M|bed_sit_untie|S|bed,khaki_file,red_ribbon,window|Shafiqul sits on the bed edge, the file on his lap, and pulls the red ribbon loose; the window cold behind.|Alone with the truth, opening it.|cam=push;s0=100;s1=103
157  |D|voucher_top|S|voucher|Top-down: the carbon voucher, blank lines, a round seal shape, no readable text.|The original evidence of 2008.|cam=push;s0=100;s1=104
160  |C|bed_profile|S|-|His profile on the bed, looking down.|He asks himself why he kept it.|cam=static
161  |D|match_flame|S|match,voucher|In darkness a match flares near the paper's edge, trembles, and is shaken out.|The burning he couldn't finish.|cam=static
163  |D|khalil_note|-|note_slip|A small signed slip of paper, a scrawl shape, under the light.|His insurance against others.|cam=pan_r
## bank08
164  |M|auditors_miss|A,S|desks,files|2008: auditors leafing through files at a desk; behind them a man stands very still, a hand over his shirt pocket.|The original carbon hidden from the audit, on his body.|cam=static
## bed_day
165  |D|voucher_tick_shadow|-|voucher,tick_mark|The voucher's lower-left corner: the tick pressed into the carbon, half in shadow.|Motif 1 turns dangerous: his habit is the proof.|cam=push;s0=100;s1=103;tr=crossfade
## ext08
167  |W|creditors_gate|X|gate|2008, night: a house gate, several male silhouettes with raised arms, their shadows huge on the wall.|The pressure that pushed him, shown as shadow.|cam=push;s0=100;s1=105
170  |D|dead_account|S|bank_ledger|A finger runs down a column in a bank ledger (no readable text) and stops.|The dormant account chosen.|cam=static
## bank08
172  |W|audit_arrive|A|door_frame|The bank entrance: three suited silhouettes with briefcases stepping in.|The audit arrives too early.|cam=push;s0=100;s1=104
174  |W|bank_empty_zuhr|-|desks,ceiling_fan,brass_seal,pen,chair|The cash section empty at Zuhr: Rafiq's chair empty, his brass seal and pen on the desk.|Motif 2 in the past: the empty chair at the moment of the crime.|cam=push;s0=100;s1=104
176  |D|seal_stamp|S|brass_seal,voucher|A hand presses the brass seal onto the voucher.|Three minutes that end a man.|cam=static
177  |D|tick_carbon|S|pen,voucher,tick_mark|The pen, in a hurry, adds the little tick at the lower-left.|The slip that will expose him.|cam=push;s0=100;s1=105
178  |M|carbon_pocket|S|voucher|His torso in profile slipping the folded carbon copy into his shirt pocket.|The proof hidden on his own body.|cam=static
179  |M|drawer_opened|A|desk,drawer|An auditor's hand pulls Rafiq's drawer open; the paper is inside.|Judgement on a planted paper.|cam=push;s0=100;s1=104;tr=crossfade
## bed_day
180  |W|hug_file|S|bed,khaki_file,window|The bedroom wide: Shafiqul on the bed in profile, the closed file pressed to his chest.|He holds the secret like a child.|cam=push;s0=100;s1=104
182  |M|sajjad_memory|Sj|door_frame,bag|Sajjad in a bright doorway in office clothes, shoulders back.|What the truth would cost: his son's pride.|cam=pull;s0=104;s1=100
184  |W|neighbours_turn|S,Cr|lane|Shafiqul small in a lane while neighbours' silhouettes turn their backs.|The disgrace he fears, imagined.|cam=push;s0=100;s1=106
187  |C|resolve_profile|S|-|His profile lifts; the window light hardens on its edge.|"No." He chooses himself.|cam=static
190  |D|ribbon_retie|S|red_ribbon,khaki_file|His hands tie the ribbon tight again.|The perfect solution begins with closing the file.|cam=push;s0=100;s1=104
## bank08
194  |W|records_clerk|H|files,shelves|2008: a records room of stacked files; a small hunched clerk carries a sack.|Habib introduced as the keeper of old things.|cam=pan_l
## lane_dusk
196  |W|lane_establish|-|lane,wires,tin_roofs,drain|The damp Saheb Bazar lane at dusk, tangled wires overhead.|Where the lie will be made.|cam=push;s0=100;s1=103
197  |D|sack_pads|-|sack,pads,rubber_seal|Old blank pads and a rubber seal spilling from a dusty sack.|The tools of the forgery exist.|cam=static
198  |M|typing_imagined|H|pads,bare_bulb|Imagined: a hunched clerk at a desk under a bulb, a blank pad before him.|The idea takes shape as a picture in his head.|cam=push;s0=100;s1=104
198.6|D|courier_envelope|-|khaki_envelope,counter|A khaki envelope slides across a counter into shadow.|Anonymous delivery: the plan feels clean.|cam=pan_r
## bed_day
199  |D|locker_lock|S|locker,khaki_file|The locker closes on the file; the key turns.|Back into hiding.|cam=static
## stair_am
200  |M|leaving_gate|S|collapsible_gate|Afternoon: Shafiqul walks out through the gate, his long shadow ahead of him.|Setting out to build the lie.|cam=pan_r
201  |W|house_dusk|-|house|The house at dusk from a low angle, one window lit.|The fortress he will destroy himself.|cam=push;s0=100;s1=104;tr=crossfade
202  |W|rooftops_dusk|-|rooftops,water_tanks,wires|Rajshahi rooftops at dusk, water tanks and wires against the sky.|A breathing space before the lane.|cam=pan_l;tr=crossfade
## lane_dusk
203  |M|lane_walk|S|lane,wires,drain|Shafiqul walking into the narrow lane, a white figure among dark walls.|A clean man entering a dirty place.|cam=push;s0=100;s1=104
204  |D|pyjama_mud|S|drain|The white pyjama hem beside the open drain; a splash of mud.|The first stain.|cam=static
205  |M|door_knock|S|wooden_door|His knuckles on a wooden door, a seam of bulb light beneath.|Knocking on the past.|cam=push;s0=100;s1=103
## hab
206  |M|habib_door_open|H|wooden_door,bare_bulb|The door opens: Habib's hunched silhouette in bulb light, thin arms.|Poverty shown by outline.|cam=static
209  |O|ots_habib|S,H|wooden_door|Over Shafiqul's shoulder: Habib in the doorway, surprised.|The visitor towers over the host.|cam=push;s0=100;s1=104
211  |W|hab_room_wide|S,H|taktaposh,tin_trunks,bare_bulb|The damp room: a wooden cot, tin trunks, one bare bulb, two men.|The world of the poor clerk.|cam=pull;s0=104;s1=100
213  |M|hab_two_standing|S,H|bare_bulb|The two men facing each other under the bulb.|"A humanitarian errand" — the lie in kind words.|cam=pan_l
217  |M|habib_sits|H|taktaposh|Habib lowers himself onto the cot, head bowed.|He remembers Rafiq as a good man.|cam=static
221  |C|throat|S|-|Shafiqul's profile close, a hard swallow.|Praise of the man he destroyed is a thorn.|cam=push;s0=100;s1=105
223  |W|bulb_two_small|S,H|bare_bulb|The bare bulb large in frame, the two men small beneath it.|The lie spoken under a naked light.|cam=static
226  |C|habib_profile|H|-|Habib's profile, brow drawn.|The honest objection.|cam=push;s0=100;s1=104
229  |M|heads_close|S,H|taktaposh|Two silhouettes side by side on the cot, heads close.|Conspiracy as intimacy.|cam=push;s0=100;s1=104
231  |D|storeroom_sacks|-|sack,shelves|Memory: sacks of discarded things in a dark storeroom.|What Habib took when he retired.|cam=static
232  |D|pad_three_lines|-|pads|Top-down: a blank yellowed pad; three lines of implied type appear.|The forgery described, unreadable by design.|cam=push;s0=100;s1=104
233  |M|seal_mime|S,H|taktaposh|Beside Habib on the cot, Shafiqul's hand mimes pressing a seal.|The manager's authority, borrowed.|cam=static
234  |M|habib_recoil|H,S|taktaposh|Habib jerks back; his shadow leaps on the damp wall.|"This is forgery!"|cam=push;s0=100;s1=107
238  |D|money_bundle|S,H|money,taktaposh|A bundle of notes set on the cot beside Habib's thin hand.|Money does the persuading.|cam=static
240  |O|ots_persuade|H,S|bare_bulb|Over Habib's shoulder: Shafiqul leans in, voice low.|Soft words, hard intent.|cam=push;s0=100;s1=104
244  |D|hand_near_money|H|money|Habib's hand near the notes, not touching.|Temptation and need.|cam=static
246  |D|inhaler_corner|-|inhaler,medicine_strips|In the corner: an asthma inhaler and empty medicine strips under the bulb.|Why he will say yes.|cam=push;s0=100;s1=104
248  |M|habib_nods|H|-|Habib's bowed head nods once.|Consent without pride.|cam=static
252  |W|trunk_pull|H|tin_trunk,taktaposh,bare_bulb|The room wide: Habib on his knees dragging a rusted trunk from under the cot.|The past comes out from under the bed.|cam=pan_r
253  |M|trunk_dust|H|tin_trunk,bare_bulb|The trunk lid lifts; old dust rises into the bulb light.|The past opened.|cam=static
253.6|D|trunk_open|-|tin_trunk,pads|Inside the trunk: dusty yellowed blank pads.|The raw material of the lie.|cam=push;s0=100;s1=104
254  |D|wooden_seal|-|rubber_seal|The wooden-handled rubber seal turned to the light; its face engraved but unreadable.|The dead manager's name in rubber.|cam=static
## lane_dusk
255  |W|lane_shop|-|lane,shop_shutter|The lane's end: a small shop's lit half-shutter at dusk.|The forgery goes out into the world.|cam=push;s0=100;s1=103
## hab
257  |M|drafting|S,H|pads,pen,bare_bulb,taktaposh|The two men bent over a sheet of paper on the cot under the bulb.|Two men writing a lie together.|cam=pan_l
258  |D|date_line|S|pads,pen|A pen writes one short line at the top of the page; nothing is readable.|The fatal date, unnoticed.|cam=static
260  |C|habib_stamps|H|rubber_seal,pads|Habib's hunched upper body as he brings the seal down with a trembling hand.|The forgery made real.|cam=push;s0=100;s1=105
261  |D|into_envelope|H|khaki_envelope|The folded paper slides into a khaki envelope.|Sealed and sent.|cam=static
261.6|W|courier_counter|H|counter,receipt_book|A courier counter; Habib's hunched figure at it, a receipt torn off.|Habib's face, not his, is on the record.|cam=push;s0=100;s1=104
## din_amber
263  |W|din_amber_wide|S,Sj|dining_table,pendant_lamp,plates|The dining table under an amber pendant lamp: father and son eating, steam rising.|False comfort, in the story's rare warm light.|cam=push;s0=100;s1=103
265  |D|plate_steam|-|plate|Rice and hilsa curry on a plate, steam in the lamplight.|For once, food has taste.|cam=static
266  |M|sajjad_laughs|Sj|dining_table|Sajjad leaning back, laughing.|The son sees a lighter father.|cam=pan_l
268  |M|father_smiles|S|dining_table|Shafiqul at the table, relaxed shoulders.|The lie is working.|cam=static
270  |O|ots_sajjad_dinner|S,Sj|dining_table|Over Shafiqul's shoulder: Sajjad reminding him about the receipt.|The receipt request is the thread that will pull.|cam=push;s0=100;s1=103
## bed_night
275  |W|bed_sleep|S|bed,steel_almirah,window|The bedroom at night, moonlight across the bed, the almirah in shadow.|He sleeps beside his secret.|cam=pull;s0=104;s1=100
277  |D|almirah_handle|-|steel_almirah|The almirah handle glinting in darkness.|Forty-eight hours of peace.|cam=static;tr=dip
## liv_tue
278  |D|clock_four|-|wall_clock|The clock at four again, hard afternoon light.|The opening time returns.|cam=static
## gate_tue
279  |W|stairs_down|S|stairs,collapsible_gate|Shafiqul descending the stairs toward the gate.|Going to answer the bell.|cam=pan_r
281  |W|gate_jahangir|J|collapsible_gate|A tall upright man behind the gate lattice, hard sun, glasses.|The antagonist arrives in person.|cam=push;s0=100;s1=105
283  |O|ots_gate|S,J|collapsible_gate|Over Shafiqul's shoulder through the lattice: Jahangir introduces himself.|Bars between them, for now.|cam=static
287  |D|gate_latch|S|collapsible_gate|His hand frozen on the gate latch.|One second of paralysis.|cam=push;s0=100;s1=106
## liv_tue
289  |M|water_refused|S,J|glass|A glass of water held out; Jahangir's palm raised.|He will take nothing from this man.|cam=static
291  |W|room_sweep|J|framed_photo,wall_clock,window_grille|Jahangir in profile; a slow pan along the wall toward the photo.|His eyes search the room.|cam=pan_r
293  |D|hook_letter_2|J|glass_table,folded_letter,framed_photo,wall_clock|The opening shot again: the folded paper skids onto the glass, the finger lands.|We are back where we began; now we know the paper.|cam=push;s0=100;s1=104
294  |M|two_seated_2|S,J|glass_table,sofa|Both men in profile across the table.|The confrontation begins.|cam=pan_l
296  |C|jahangir_profile_2|J|-|Jahangir's profile, still.|"Desperate to save the wedding."|cam=push;s0=100;s1=105
297  |C|fists_2|S|glass_table|The fists under the glass table again.|The same fear, now in context.|cam=push;s0=100;s1=107
299  |D|letter_tap_2|J|folded_letter,glass_table,hand_top|Top-down: the finger taps the letter.|The anonymous courier.|cam=static
301  |O|ots_jahangir_2|J,S|sofa|Over Jahangir's shoulder: Shafiqul small in his chair.|Nusrat's mother named him the closest colleague.|cam=push;s0=100;s1=105
303  |M|shafiqul_talking|S|-|Shafiqul in his chair, hands moving too much.|The false enthusiasm.|cam=static
307  |W|jahangir_walks|J|framed_photo|Jahangir rises and walks to the photo wall.|He heads for the evidence.|cam=pan_r
309  |C|spine_back|S|-|Shafiqul's back and neck close, a cold rim along the spine.|A cold current down the spine.|cam=push;s0=100;s1=106
310  |W|wide_photo|J,S|framed_photo,wall_clock,ceiling_fan,window_grille|Jahangir at the photo, finger on the gold date, his shadow in the grille patch; Shafiqul blurred in the foreground.|The trap closes.|cam=push;s0=100;s1=104
312  |M|jahangir_turns|J|framed_photo|Jahangir half-turned from the photo, glasses rim-lit.|Thirty-five years of audit.|cam=static
314  |D|letter_date|-|folded_letter|The letter's top corner: one short line where the date sits.|The wrong date.|cam=push;s0=100;s1=105
316  |D|photo_date_strip|J|framed_photo|The gold date strip under the photo with the fingertip beside it. Almost no motion.|THE REVEAL: the photo proves the letter false.|cam=static
317  |M|jahangir_at_photo_2|J|framed_photo|Jahangir beside the photo, upright, calm.|He was at that farewell himself.|cam=pull;s0=103;s1=100
319  |D|ceiling_fan|-|ceiling_fan|The ceiling fan from below, blades turning.|The fan's noise becomes deafening.|cam=static
320  |C|shafiqul_still|S|-|Shafiqul's profile, motionless.|"I dug my own grave."|cam=static
322  |M|hands_open|S|-|Shafiqul's open hands, a weak gesture.|A feeble excuse.|cam=pan_l
324  |M|two_close|S,J|glass_table|Jahangir sits again, leaning close across the table.|The voice drops.|cam=push;s0=100;s1=105
325  |C|jahangir_low_voice|J|-|Jahangir's profile very close, voice dropped.|Only the bank's own people could get a real pad.|cam=push;s0=100;s1=104
326  |D|paper_watermark|-|folded_letter|The letter held to the light; the real pad's texture glows through.|Real pad, so someone from the bank.|cam=static
327  |O|ots_jahangir_low|J,S|glass_table|Low over Jahangir's shoulder toward Shafiqul.|The suspect narrows.|cam=push;s0=100;s1=106
328  |C|two_profiles|S,J|-|Two profiles facing each other across the table, still.|He cannot look away.|cam=static
330  |M|jahangir_seated|J|sofa|Jahangir seated in profile, measured.|His suspicion turns.|cam=pan_r
332  |C|photo_chair_2|-|framed_photo|The empty chair in the photo again.|"Mercy or conscience?" — the chair answers.|cam=push;s0=100;s1=105
334  |C|chest_2|S|-|His hand on his chest, the breast pocket.|The heart hammering.|cam=static
336  |D|letter_pocketed|J|folded_letter|The letter folded into Jahangir's pocket.|He takes the evidence away.|cam=static
338  |W|jahangir_tall|J|window_grille|Low angle: Jahangir standing tall against the window.|CCTV, the regional office: the threat grows.|cam=push;s0=100;s1=106
340  |M|jahangir_door|J|door_frame|Jahangir in the doorway, half turned to leave.|"I will break the wedding."|cam=static
342  |C|jahangir_vow|J|door_frame|Jahangir's profile at the door, rim-lit.|"I will break the wedding."|cam=static
344  |W|alone_empty_chair|S|chair,wall_clock,window_grille|Shafiqul bowed in his chair beside an empty chair whose shadow lies in the grille patch.|Frozen, alone with the empty chair.|cam=push;s0=100;s1=103
346  |D|cctv_dome|-|cctv_dome|A small CCTV dome high above a counter, nothing on any screen.|The detail he never thought of.|cam=push;s0=100;s1=106
348  |M|habib_counter_cctv|H|counter|High angle from the camera: Habib at the courier counter.|Habib's face is on record.|cam=static
350  |D|trunk_seal_dark|-|tin_trunk,rubber_seal|The seal and pads in Habib's trunk, in darkness.|The evidence is still in the lane.|cam=push;s0=100;s1=105
## storm
351  |W|clouds_gather|-|rooftops|Rooftops under heavy clouds massing at dusk.|An untimely storm.|cam=pan_l
## cng
353  |W|cng_ride|S|cng_cabin|Inside a CNG cabin: Shafiqul hunched in a chador, headlights sliding past.|Running back to the lane.|cam=push;s0=100;s1=104
## hab_night
355  |M|door_bang|H|wooden_door|The door opens a crack: Habib's frightened silhouette.|"Disaster!"|cam=static
357  |M|room_tense|S,H|bare_bulb|The two men close under the bulb, door shut.|Panic in a small room.|cam=push;s0=100;s1=106
360  |W|pharmacy_corner|J,P|shop_shutter,phone_glow|A corner pharmacy at dusk: a tall silhouette holds out a phone's blank glow to the shopkeeper.|Jahangir is already hunting.|cam=static
362  |C|habib_tremble|H|-|Habib's profile, trembling.|The CCTV photo.|cam=push;s0=100;s1=106
364  |D|bulb_swing|-|bare_bulb|The bare bulb swaying slightly.|The world spins.|cam=static
367  |M|grip_shoulders|S,H|-|Shafiqul gripping Habib's shoulders.|Control turning into force.|cam=push;s0=100;s1=106
372  |D|seal_handed|H,S|rubber_seal,pads|Trembling hands pass the seal and pads.|The evidence changes hands.|cam=static
373  |D|money_pushed|S,H|money|More notes pushed into Habib's hand.|Buying his disappearance.|cam=push;s0=100;s1=105
374  |M|urging|S,H|tin_trunk|Shafiqul urging; Habib gathering things.|"Go to Natore tonight."|cam=pan_l
378  |C|habib_suspicion|H|-|Habib's profile turning, suspicious.|The poor man sees through him.|cam=static
381  |O|ots_habib_question|S,H|bare_bulb|Over Shafiqul's shoulder: Habib asking his question.|"Was that money actually…"|cam=push;s0=100;s1=107
384  |M|shadow_looms|S,H|-|Shafiqul's shadow looms on the damp wall over Habib.|He silences the truth.|cam=static
## lane_rain
388  |W|lane_drizzle|S|lane,wires|Shafiqul leaving the lane under drizzle, the chador wrapped over the hidden seal.|Carrying the evidence home.|cam=pan_r
## home_8pm
391  |W|dark_entry|S|door_frame|The dark flat; he enters alone.|Sajjad isn't home.|cam=static
393  |D|bath_flame|S|match,pads|In the dark, a match flame and burning paper, ash falling.|Destroying the pads.|cam=push;s0=100;s1=105
394  |C|seal_unburnt|S|rubber_seal|His hand holding the seal by the dying flame.|What he cannot burn.|cam=static
## bed_night
396  |D|seal_beside_file|S|locker,rubber_seal,khaki_file|The seal laid beside the red-ribboned file in the locker.|Both secrets in one place.|cam=push;s0=100;s1=104
398  |D|phone_glow|-|phone_glow|A phone lights up on the almirah shelf; only a blank glow.|Nusrat is calling.|cam=static
400  |M|almirah_rush|S|steel_almirah|He pushes the almirah door and hurries out.|Hurry makes mistakes.|cam=pan_l
402  |D|key_hanging|-|locker,key|The key left hanging in the locker lock, swaying, one light on it. Almost no motion.|The fatal slip.|cam=static
## ver_rain
403  |W|rain_grille_phone|S|window_grille,rain|Night veranda: Shafiqul at the grille with the phone to his ear, rain beyond.|The call.|cam=push;s0=100;s1=104
406  |M|mother_phone|Mo|phone_glow|Nusrat's mother in a dim room, the phone's glow, anchal over her head.|Her panic.|cam=static
408  |M|nusrat_stone|N|bed|Nusrat sitting motionless on a bed edge, back to us.|"Like stone."|cam=static
409  |C|phone_ear|S|phone_glow|His hand with the phone, rain spray on the grille.|Begging him to help.|cam=push;s0=100;s1=106
412  |D|phone_slip|S|phone_glow|The phone slipping in his fingers.|Shock.|cam=static
415  |C|grille_hand_rain|S|window_grille,rain|His hand gripping the wet grille, rain spraying.|The line goes dead.|cam=push;s0=100;s1=104
418  |W|rain_lightning|S|window_grille,rain|The veranda wide; far lightning silhouettes the grille.|A terrible relief: he is saved.|cam=static
420  |W|night_bus|-|road|A night bus's tail lights shrinking on a dark highway.|Habib gone to Natore.|cam=pan_r
421  |M|false_relief|S|window_grille|He straightens at the grille, chador over his shoulders.|Honour, pension, son — safe.|cam=pull;s0=104;s1=100
422  |D|card_in_rain|-|wedding_card,table|The red wedding card on the veranda table, raindrops landing on it.|The price: her wedding.|cam=push;s0=100;s1=104
## din_cold
424  |W|din_cold_wide|Sj|dining_table,pendant_lamp|The dining table under a cold-white pendant: Sajjad sitting silent.|The same lamp, now cold.|cam=push;s0=100;s1=104
427  |D|tea_cold|-|tea_cup|A cup of tea gone cold, no steam.|Something has changed.|cam=static
429  |M|father_standing|S|-|Shafiqul standing, chador still on, speaking lightly.|He doesn't know yet.|cam=pan_l
431  |C|sajjad_cold|Sj|-|Sajjad's profile, calm, not looking up.|"I took it out myself."|cam=static
433  |W|ground_gone|S,Sj|dining_table|A slow pull out from Shafiqul standing; the room grows around him.|The ground disappears.|cam=pull;s0=106;s1=100
435  |M|sajjad_still|Sj|dining_table|Sajjad seated, eyes on the table.|The clove smell, the key.|cam=static
437  |D|key_hanging_2|-|locker,key|The key in the lock again, in Sajjad's telling.|The slip explained.|cam=push;s0=100;s1=104
439  |M|approach_table|S|dining_table|Shafiqul edges toward the table.|Dread.|cam=static
441  |D|bag_zip|Sj|bag|The office bag's zip pulled open.|Something is coming out.|cam=push;s0=100;s1=105
443  |D|file_and_seal|-|khaki_file,red_ribbon,rubber_seal,dining_table|Top-down: the red-ribboned file and the wooden seal side by side in the cold pool of light. Still.|Exposure: the secret is on the table.|cam=static
445  |W|frozen_room|S,Sj|dining_table,window,rain|Wide: two figures frozen, rain on the window.|No sound but the rain.|cam=static
448  |M|sajjad_unties|Sj|red_ribbon,khaki_file,dining_table|Sajjad bent over the table untying the red ribbon.|The son opens the father's past.|cam=static
449  |M|voucher_lifted|Sj|voucher,pads,dining_table,pendant_lamp|Under the cold lamp Sajjad lifts out the voucher; the handwritten draft lies beneath it.|Both crimes, old and new.|cam=push;s0=100;s1=104
451  |D|finger_on_tick|Sj|voucher,tick_mark|Sajjad's slightly trembling finger over the tick, the only bright mark in the cold frame.|Motif 1: the son reads the signature.|cam=static;tr=match
453  |D|ledger_echo|S|ledger,tick_mark|Match cut from the voucher: Friday's warm ledger tick, for a moment.|The same hand made both marks.|cam=static
454  |C|sajjad_broken|Sj|-|Sajjad's bowed profile.|His voice breaks.|cam=push;s0=100;s1=104
456  |M|drop_into_chair|S|chair,dining_table|Shafiqul drops into a chair.|An iron rod in the chest.|cam=static
458  |C|plead_profile|S|-|Shafiqul's profile, pleading.|The excuse.|cam=push;s0=100;s1=104
461  |M|boy_window_2008|B,X|window,gate|2008: a boy at a window watching the creditors' shadows at the gate.|The son was there and didn't know.|cam=static;tr=crossfade
464  |C|sajjad_empty|Sj|-|Sajjad's profile, turned to his father, utterly still.|An emptiness worse than a scream.|cam=static
467  |O|ots_sajjad|S,Sj|dining_table|Over Sajjad's shoulder to the father.|The verdict, spoken plainly.|cam=push;s0=100;s1=105
469  |W|bank_chair_echo|-|chair,desks|The empty chair in the 2008 cash section.|"An innocent man died."|cam=static;tr=crossfade
471  |M|father_bowed|S|dining_table|Shafiqul's head bowed over the table.|"I wanted atonement."|cam=push;s0=100;s1=103
474  |C|sajjad_bitter|Sj|-|Sajjad's profile, a dry laugh.|"Or another cover-up?"|cam=static
478  |D|file_pushed|Sj,S|khaki_file,rubber_seal,red_ribbon|Sajjad stands; his hands retie the file and slide it with the seal across the table to his father.|The weight is handed back.|cam=push;s0=100;s1=104
480  |W|din_sajjad_standing|S,Sj|dining_table,pendant_lamp|Wide: Sajjad standing, the father seated under the lamp.|The cold offer of silence.|cam=pan_r
483  |M|sajjad_window|Sj|window|Sajjad's back at the window.|"No one will ever know."|cam=static
485  |C|father_listening|S|-|Shafiqul's profile, eyes down.|The temptation.|cam=push;s0=100;s1=104
487  |O|ots_look_up|S,Sj|-|Low, past the father's head, up to Sajjad.|He looks up at his son.|cam=static
488  |W|door_pause|Sj|door_frame|Sajjad at his bedroom door, pausing.|The last words.|cam=push;s0=100;s1=104
490  |C|sajjad_turned|Sj|-|Sajjad's profile, turned back.|"The father then, the daughter tomorrow."|cam=static
493  |D|door_light_out|-|door_frame|The strip of light under Sajjad's door goes dark.|He leaves the decision to the father.|cam=static;tr=crossfade
## din_night
494  |W|alone_all_night|S|dining_table,khaki_file,pendant_lamp,chair|Shafiqul alone at the dining table, the file before him, the other chairs empty.|Motif 2: occupied, but alone.|cam=push;s0=100;s1=103
496  |D|matchbox|-|matchbox,khaki_file|A matchbox beside the file.|Burn everything.|cam=static
497  |W|padma_wind|-|river|The Padma at night, wind over dark water.|Ash scattered on the wind.|cam=pan_l;tr=crossfade
499  |D|clock_night|-|wall_clock|The clock hands at night.|The hours pass.|cam=static
500  |C|night_profile|S|-|His profile in the dimming light.|Or tell the truth?|cam=push;s0=100;s1=104
502  |M|lamp_dimming|S|pendant_lamp,dining_table|Under the lamp, now dim; he sits motionless.|Jail, pension, shame.|cam=static;tr=crossfade
## dawn
504  |W|prayer_mat|S|prayer_mat,window|The window turns pre-dawn blue; Shafiqul stands on a prayer mat, back to us.|He stands before God.|cam=push;s0=100;s1=103
507  |C|head_bowed_dawn|S|-|His head bowed against the blue window. Still.|Even this was acting.|cam=static;tr=dip
## hall_gate
508  |W|hall_exterior|-|marigold_gate|The marigold gate in hard midday light, the strings of flowers stirring.|Thursday: the wedding.|cam=push;s0=100;s1=103
## hall
511  |W|hall_wide|Cr|pillars,string_lights,stage|Inside: pillars, coloured string lights, the crowd, the stage.|A heavy air beneath the celebration.|cam=push;s0=100;s1=103
512  |M|shafiqul_enters|S|pillars|Shafiqul in the white panjabi stepping across the threshold.|He has come.|cam=static
514  |C|pocket_weight|S|khaki_file|His side: the panjabi sagging over the hidden file and seal, his hand on it.|Motif 3: the weight carried.|cam=push;s0=100;s1=104
515  |W|sajjad_pillar|Sj,Cr|pillars|Across the hall: Sajjad leaning on a back pillar.|The son is watching.|cam=push;s0=100;s1=105
517  |O|ots_father_sajjad|S,Sj|pillars|Over Shafiqul's shoulder toward Sajjad.|Eyes locked.|cam=static
519  |C|sajjad_pillar_profile|Sj|pillars|Sajjad's profile against the pillar.|Will the father become a man?|cam=push;s0=100;s1=104
520  |W|hall_hush|Cr|string_lights|The crowd turning toward the stage; the murmur stops.|A shout from the stage.|cam=static
522  |W|stage_jahangir|J,G,Nb|stage,string_lights|Jahangir in front of the stage, the letter in one hand, pulling the groom up by the elbow.|The public humiliation begins.|cam=push;s0=100;s1=104
523.5|M|groom_elbow|J,G|stage|Jahangir's hand on the groom's elbow, pulling him up.|The groom dragged by the family's will.|cam=static
524  |C|letter_raised|J|folded_letter|Jahangir's hand holding the folded letter high.|"Stop the kabin!"|cam=push;s0=100;s1=104
527  |C|jahangir_shout|J|-|Jahangir's profile, jaw set.|"Forgery in the blood."|cam=push;s0=100;s1=106
528  |M|groom_pulled|G,J|stage|The groom pulled to his feet.|"Let's go."|cam=static
530  |M|bride_still|Nb|stage,benarasi|Nusrat seated on the stage in the red Benarasi, veil over her head, perfectly still.|She turns to stone.|cam=static
532  |W|mother_reaches|Mo,J|stage|Wide: Nusrat's mother hurrying across the floor to grab Jahangir's arm.|A mother's plea.|cam=push;s0=100;s1=104
534  |C|mother_hands|Mo|-|Her clasped hands, pleading.|"We didn't send it."|cam=static
536  |C|groom_looks|G|-|The groom's profile glancing back at the bride.|Helpless.|cam=static
537  |W|procession|J,G,Cr|pillars,string_lights|Jahangir leads the groom off the stage toward the door; the groom's party follows.|The wedding walks away.|cam=pan_r
539  |M|secretary_whisper|Se,Cr|-|Two men's silhouettes, one leaning to the other's ear.|"Sin never stays hidden."|cam=static
540.6|C|shafiqul_hears|S|-|Shafiqul's profile as the words land.|The sentence is about him.|cam=static
542  |W|near_gate|J,G,Cr|pillars|The party nearing the gate, bright daylight ahead.|Ten more steps.|cam=static
544  |M|mother_floor|Mo|-|Nusrat's mother sitting on the floor.|Defeat.|cam=static
545  |W|pillar_bow|Sj|pillars|Sajjad at the pillar lowers his head.|He expects nothing from his father.|cam=push;s0=100;s1=103
548  |W|block_gate|S,J|gate_opening|Shafiqul steps into the bright gate opening and stands in Jahangir's way.|His feet decide before he does.|cam=static
550  |M|jahangir_halts|J|gate_opening|Jahangir halted in front of him, brow drawn.|"Move aside."|cam=static
551  |O|ots_jahangir_gate|J,S|gate_opening|Over Jahangir's shoulder: Shafiqul blocking the light.|"Aren't you ashamed?"|cam=push;s0=100;s1=105
553  |D|file_from_pocket|S|khaki_file,red_ribbon|His hand draws the red-ribboned file from the panjabi.|Motif 3: the hidden weight comes out.|cam=static
555  |M|steady_hand|S,J|khaki_file|Shafiqul holding the file steady between them.|His hand no longer shakes.|cam=push;s0=100;s1=104
556  |C|jahangir_sneer|J|-|Jahangir's profile, head tilted in sarcasm.|"Fell from the sky?"|cam=static
560  |W|hall_eyes|Cr|pillars,string_lights|The crowd's silhouettes all turned toward the gate.|Fifty pairs of eyes.|cam=pan_l
562  |W|sajjad_straightens|Sj,Se|pillars|Sajjad straightening at the pillar; the secretary stepping forward.|The hall leans in.|cam=static
564  |M|confess_1|S|gate_opening|Shafiqul in the gate light, chin raised.|"I sent it."|cam=push;s0=100;s1=104
566  |M|jahangir_disbelief|J|-|Jahangir stepping back half a pace.|"You? Why?"|cam=static
570  |C|breath|S|-|Shafiqul's profile; one long breath.|Eighteen years in one breath.|cam=push;s0=100;s1=103
571.4|O|ots_jahangir_listens|S,J|gate_opening|Over Shafiqul's shoulder: Jahangir listening, motionless.|The weight comes out in one breath.|cam=static
572  |W|reveal_confession|S,Cr|gate_opening|Shafiqul alone, small and upright in the bright gate, the hall dark around him; the silence holds. No motion.|THE KEY REVEAL: "I took the money."|cam=static
575  |M|secretary_aghast|Se|-|The secretary's raised hands.|"Have you lost your mind?"|cam=pan_r
577  |O|ots_confess|S,J|gate_opening|Over Shafiqul's shoulder at Jahangir.|He speaks only to the accuser.|cam=push;s0=100;s1=104
## bank08
579  |W|bank_zuhr_echo|-|desks,brass_seal,pen,chair|Flash back: the empty cash section at Zuhr, the seal on Rafiq's desk.|The crime retold in his own voice.|cam=push;s0=100;s1=103
580  |D|drawer_echo|S|desk,drawer,voucher|A hand slides the voucher into Rafiq's drawer.|"I put it in his drawer."|cam=static
581  |D|chair_last|-|chair|Rafiq's empty chair, closer.|"He died without fault."|cam=static;tr=crossfade
## hall_gate
582  |C|jahangir_challenge|J|-|Jahangir's profile, sharp.|"What proof?"|cam=push;s0=100;s1=105
585  |D|voucher_handover|S,J|voucher|The carbon voucher passing from hand to hand.|The original, given up.|cam=static
587  |D|seal_handover|S,J|rubber_seal|The wooden seal placed in Jahangir's palm.|The tool of the new lie.|cam=push;s0=100;s1=104
589  |M|jahangir_examines|J|voucher|Jahangir holding the voucher close to his glasses.|Still not convinced.|cam=static
591  |C|jahangir_doubt|J|voucher|Jahangir's profile over the voucher.|"It's in Rafiq's name."|cam=static
593  |C|hand_to_pocket|S|pen|His hand at the breast pocket drawing out the blue ballpoint.|The habit's instrument.|cam=static
594  |D|red_card_back|S|wedding_card,pen|The red wedding card turned over; the pen writes a figure (implied strokes).|He writes on the card of the girl he wronged.|cam=push;s0=100;s1=104
595  |D|tick_on_card|S|wedding_card,tick_mark|The tick drawn in full light at the lower-left of the red card.|Motif 1 completed: the signature becomes the confession.|cam=static
596  |M|card_handed|S,J|wedding_card|The card handed over.|"Compare the corners."|cam=static
597  |W|sajjad_far|Sj|pillars|Sajjad far back at the pillar.|"Ask my son whose tick this is."|cam=push;s0=100;s1=104
598  |D|compare|J|wedding_card,voucher,tick_mark|The red card and the voucher side by side in Jahangir's hands, the two ticks identical. Still.|Proof.|cam=static
## hall
601  |W|hall_still|Cr|string_lights|The hall perfectly still.|The whispers stop.|cam=static
602  |M|groom_steps|G,J|-|The groom frees his arm and steps forward.|"I will marry her."|cam=push;s0=100;s1=104
603  |C|groom_firm|G|-|The groom's profile, calm and firm.|"I will marry her."|cam=static
## hall_gate
606  |D|evidence_pocketed|J|voucher,rubber_seal|Jahangir puts the voucher and seal into his pocket.|The evidence passes to the law.|cam=static
608  |C|close_whisper|J,S|-|Two profiles very close.|Words only he hears.|cam=push;s0=100;s1=104
611  |C|jahangir_final|J|-|Jahangir's profile, cold.|"Sunday, the vigilance office."|cam=static
613  |M|bowed_hall|S|gate_opening|Shafiqul with his head bowed.|"I won't run."|cam=static
## hall
616  |W|stage_resume|Cr,Mo,Nb|stage,string_lights|The stage behind: the crowd stirring again; the mother holding her daughter's hands.|The wedding resumes.|cam=pan_l
619  |O|ots_to_stage|S,Nb|stage|Over Shafiqul's shoulder toward the stage.|One last look.|cam=push;s0=100;s1=104
621  |M|bride_far|Nb|stage,benarasi|Nusrat in the red veil, facing him across the hall.|No thanks expected.|cam=static
623  |C|bride_profile|Nb|benarasi|The veiled profile, motionless. Still.|No gratitude, no forgiveness.|cam=static
625  |C|bride_turns|Nb|benarasi|She turns her veiled head away.|The truth took her light.|cam=static
627  |M|shafiqul_turns|S|pillars|Shafiqul turning from the stage toward the gate.|He leaves.|cam=static
629  |W|aisle_opens|S,Cr|pillars|On both sides the neighbours each step back a pace.|The community withdraws.|cam=push;s0=100;s1=103
630  |M|secretary_turns|Se|-|The secretary turns his face away.|No salaam today.|cam=static
631  |W|aisle_empty|S|pillars|An empty silent aisle opens before him.|He walks alone.|cam=pull;s0=104;s1=100
## street
632  |W|gate_sajjad|Sj|gate_opening|Outside the gate: Sajjad standing, pale.|The son waited.|cam=static
634  |M|father_son|S,Sj|-|Father and son facing each other outside.|A faint hope.|cam=push;s0=100;s1=103
636  |C|sajjad_no_abbu|Sj|-|Sajjad's profile, not answering the hope.|He does not call him Abbu.|cam=static
637  |D|keys_handover|Sj,S|keys|The bunch of house keys dropped into the father's palm.|No "Abbu".|cam=static
639  |C|sajjad_last|Sj|-|Sajjad's profile, eyes down.|"I'll stay at a friend's mess."|cam=static
640  |D|fist_keys|S|keys|His fist closing around the keys.|"When will you come back?"|cam=push;s0=100;s1=104
642  |M|sajjad_glance|Sj,S|-|Sajjad's glance falls once on the white panjabi.|The white that is no longer clean.|cam=static
643.4|W|sajjad_leaves|Sj,Cr|road|Sajjad walking fast into the crowd at the crossing, swallowed by it.|The son is gone.|cam=static
645  |M|hall_dusk|-|marigold_gate,string_lights|The centre's lit doorway at dusk, marigolds dark against it; the kabin heard inside.|An innocent girl's new life begins.|cam=pull;s0=104;s1=100
648  |W|sodium_lamps|S|road,street_lamps|Shafiqul alone on the dusty road as sodium lamps switch on one by one overhead.|The single warm accent: release.|cam=push;s0=100;s1=103
650  |D|empty_pocket|S|-|His hand resting on the empty pocket of the panjabi.|Motif 3 ends: the weight is gone.|cam=static
652  |W|road_ahead|S|road,street_lamps|He walks slowly into the dark, empty road toward an empty house.|No chair at all now: total emptiness.|cam=pull;s0=104;s1=100
654  |W|road_empty_hold|-|road,street_lamps|The empty road under the lamps, dust settling; fade to black.|Leaves the question with the audience.|cam=static;tr=dip
"""
