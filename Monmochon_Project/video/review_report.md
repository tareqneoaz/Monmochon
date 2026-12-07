# Self-review report (step 7)

Shots: 342 · **pass 323** · **flagged 19** · fail 0

Every shot's first, middle and last frame was rendered from `layers/` through the real compositor (camera, fog, grain, vignette) and measured; the middle frame was also viewed with a gamma 2.2 boost for banding. Sheets: `build/review/tri_*.jpg` (first|middle|last), `build/review/boost_*.jpg` (boosted middles), `contact_sheet.jpg` (all middles, flagged ids in orange).

## Checks

| Check | How | Result |
|---|---|---|
| Contrast | p2 / p99.5 sRGB luminance, near-black share | low-key frames are rim-lit silhouettes by design; 4 muddy photo-motif shots relit |
| One light source | scene rebuilt, key lights counted per lighting state | 333 shots have exactly one light per state; 9 documented exceptions (a dim key plus one visible practical, or the finale's street lamps) |
| Clipping | share of pixels at 254-255 | 2 failures fixed (S176, S194); remaining clips are the bulb/flame cores (< 1.3 %) |
| Caption overlap | caption-box p80/p99 luminance | gradient rule engages where the box is bright; verified in the test render |
| Palette | mean saturation of lit pixels | warm/red frames are Lamp Amber (bulb, hall lamps, street lamps) and Sindoor (red card) only; 91 of 342 shots warm-tinted (rule: about 1 in 4 = 85) |
| No faces / no text | sheets | silhouettes only; papers carry ruled lines and scrawl, no letters or digits (card scrawl fixed earlier) |
| Glitches | NaN/Inf, mean jump between two consecutive frames | none |
| Parallax gaps | frames at both camera extremes re-rendered with a magenta void | 30 shots failed -> sky backdrop fix -> 0 |
| Banding | middle frame x gamma 2.2 boost, 16-bit layers, TPDF dither | no visible steps in fog, sky or light-patch gradients |
| Depth / motifs | sheets | layered parallax on every non-insert shot; tick, empty chair, red-ribbon file, clock read on their shots |

## Fixed during review

- **S008, S021, S027, S030, S040, S047, S048, S061, S064, S067, S070, S076, S100, S104, S109, S110, S112, S116, S137, S151, S183, S204, S212, S287, S289, S293, S303, S318, S329** — parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check)
- **S078** — parallax gap band under the parapet (nothing drawn between skyline and wall) -> lower wall extended up to y 900 (pass 1)
- **S022** — dawn read as black blobs on a white page, far brighter than the film -> cool grey dawn sky, smaller branches from the corner (pass 1)
- **S176** — paper clipped on 34 % of the frame -> paper glow 1.5 -> 0.95 (pass 1)
- **S194** — shop shelves clipped -> shop glow 2.2 -> 1.0, phone 5 -> 3 (pass 1)
- **S209** — phone glow nearly invisible -> larger phone, brighter screen glow and key (pass 1)
- **S105** — pads illegible in the dark -> key moved closer and raised (pass 1)
- **S020** — photo motif grey on grey -> the photograph lit as the subject (pass 1 too weak, pass 2 light_gain 2.4)
- **S037** — same as S020 (pass 2)
- **S038** — same as S020 (pass 2)
- **S180** — same as S020 (pass 2)
- **S275** — seated bride read as a lump with a stick leg -> standing still, waist-up (pass 1)
- **S323** — same lump, far -> small standing figure on the stage (pass 1)
- **S333** — compositor crash on an empty layer (bounding-box crop) -> fixed in compose.py
- **S335** — same as S333

## Documented exceptions (kept on purpose)

- **S067** — bulb key in the mother's room + the open doorway's daylight as the backlight that silhouettes Jahangir
- **S104** — dusk sky key + the half-shutter shop's local warm spill (radius 380 px), the lane's only practical
- **S112** — same lane: dusk sky + shop spill
- **S137** — same lane: dusk sky + shop spill
- **S204** — same lane in drizzle: dusk sky + shop spill
- **S253** — the light under the door (goes out) + a 0.25 moon fill so the frame is not pure black after it does
- **S339** — the release: street lamps switch on one by one (1 -> 4 lamps), as written in the style bible
- **S341** — the release: the row of lit street lamps
- **S342** — the release hold: the row of lit street lamps, fading out
- **S110** — clipping 1.3 %: the single lit window (the shot's practical) is a solid core
- **S121** — clipping 0.5 %: bulb core
- **S196** — clipping 1.0 %: swinging bulb core

## Flagged for your notes (below the bar, not fixed inside the fix budget)

- **S272** — fist/arm reads as a rod (crude hand insert)
- **S289** — held file on a raised arm: arm reads as a post
- **S305** — fist/arm insert crude
- **S333** — keys handover: hands crude, keys small
- **S335** — fist with keys: hand barely reads
- **S340** — empty pocket: torso edge only, the pocket does not read
- **S113** — very dark insert (restraint, but close to unreadable on a phone)
- **S114** — door knock: only an outlined knuckle and the light under the door
- **S207** — seal unburnt: tiny flame and seal in black
- **S230** — bag zip: one rim edge on black
- **S063** — orna: fabric shape unclear
- **S140** — habib stamps: the stamp/pad action is not legible
- **S148** — sleeping figure barely visible
- **S156** — ceiling fan floats at the top of frame without a ceiling line
- **S158** — same fan as S156
- **S188** — habib at the counter on CCTV: figure stands on the wall plane (no floor)
- **S217** — grille hand in rain: hand reads as a pole
- **S277** — mother's hands: crop cuts the head, hands small
- **S322** — over-the-shoulder to the stage: seated bride is a small lump (same pose as the old S275)

## Per shot

| Shot | Setup | Verdict | p2 | p99.5 | black | gap % | Notes | Fix |
|---|---|---|---|---|---|---|---|---|
| S001 | hook_letter | PASS | 0.01 | 0.68 | 0.81 | 0.00 |  |  |
| S002 | liv_clock | PASS | 0.02 | 0.18 | 0.32 | 0.00 |  |  |
| S003 | liv_ots_jahangir | PASS | 0.01 | 0.71 | 0.30 | 0.00 |  |  |
| S004 | liv_letter_top | PASS | 0.00 | 0.68 | 0.82 | 0.00 |  |  |
| S005 | liv_two_seated | PASS | 0.01 | 0.70 | 0.29 | 0.00 |  |  |
| S006 | jahangir_profile | PASS | 0.02 | 0.76 | 0.25 | 0.00 |  |  |
| S007 | liv_fists | PASS | 0.01 | 0.44 | 0.32 | 0.00 |  |  |
| S008 | shafiqul_portrait | PASS | 0.02 | 0.82 | 0.17 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S009 | salish_circle | PASS | 0.03 | 0.62 | 0.06 | 0.00 |  |  |
| S010 | sajjad_landing | PASS | 0.02 | 0.82 | 0.32 | 0.00 |  |  |
| S011 | bank_wide | PASS | 0.05 | 0.38 | 0.00 | 0.00 |  |  |
| S012 | cash_bundles | PASS | 0.02 | 0.34 | 0.37 | 0.00 |  |  |
| S013 | bank_drawer_slide | PASS | 0.02 | 0.14 | 0.19 | 0.00 | low contrast: by design |  |
| S014 | bank_chair_dark | PASS | 0.05 | 0.30 | 0.00 | 0.00 |  |  |
| S015 | card_red | PASS | 0.01 | 0.24 | 0.79 | 0.00 | saturation 0.66: by design |  |
| S016 | letter_fold | PASS | 0.01 | 0.49 | 0.82 | 0.00 |  |  |
| S017 | liv_wide_seated | PASS | 0.01 | 0.71 | 0.31 | 0.00 |  |  |
| S018 | letter_in_hand | PASS | 0.02 | 0.19 | 0.43 | 0.00 |  |  |
| S019 | ots_to_photo | PASS | 0.01 | 0.71 | 0.35 | 0.00 |  |  |
| S020 | photo_empty_chair | PASS | 0.03 | 0.30 | 0.03 | 0.00 |  | photo motif grey on grey -> the photograph lit as the subject (pass 1 too weak, pass 2 light_gain 2.4) |
| S021 | ver_dawn | PASS | 0.04 | 0.81 | 0.01 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S022 | mango_dew | PASS | 0.04 | 0.61 | 0.01 | 0.00 |  | dawn read as black blobs on a white page, far brighter than the film -> cool grey dawn sky, smaller branches from the corner (pass 1) |
| S023 | ver_wide | PASS | 0.04 | 0.82 | 0.01 | 0.00 |  |  |
| S024 | ver_hand_pen | PASS | 0.04 | 0.81 | 0.01 | 0.00 |  |  |
| S025 | ledger_tick | PASS | 0.01 | 0.66 | 0.32 | 0.00 | bright object under captions: by design |  |
| S026 | ver_sajjad_door | PASS | 0.02 | 0.85 | 0.10 | 0.00 |  |  |
| S027 | tea_steam | PASS | 0.04 | 0.83 | 0.01 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S028 | ots_ledger | PASS | 0.01 | 0.69 | 0.51 | 0.00 | bright object under captions: by design |  |
| S029 | pen_cap | PASS | 0.01 | 0.08 | 0.68 | 0.00 | low contrast: by design |  |
| S030 | ver_two_seated | PASS | 0.03 | 0.82 | 0.02 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S031 | almirah_day | PASS | 0.02 | 0.64 | 0.25 | 0.00 |  |  |
| S032 | ver_father_profile | PASS | 0.03 | 0.84 | 0.08 | 0.00 | bright object under captions: by design |  |
| S033 | ver_sajjad_profile | PASS | 0.03 | 0.83 | 0.03 | 0.00 | bright object under captions: by design |  |
| S034 | clock_nine | PASS | 0.02 | 0.20 | 0.28 | 0.00 |  |  |
| S035 | sajjad_at_photo | PASS | 0.01 | 0.73 | 0.36 | 0.00 |  |  |
| S036 | photo_full | PASS | 0.02 | 0.30 | 0.20 | 0.00 |  |  |
| S037 | photo_pair | PASS | 0.01 | 0.33 | 0.06 | 0.00 |  | same as S020 (pass 2) |
| S038 | photo_chair | PASS | 0.03 | 0.31 | 0.02 | 0.00 |  | same as S020 (pass 2) |
| S039 | stair_gate_bell | PASS | 0.03 | 0.82 | 0.04 | 0.00 |  |  |
| S040 | stairs_up | PASS | 0.01 | 0.79 | 0.33 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S041 | ver_nusrat_stand | PASS | 0.03 | 0.85 | 0.06 | 0.00 |  |  |
| S042 | card_in_hands | PASS | 0.02 | 0.29 | 0.78 | 0.00 | saturation 0.64: by design |  |
| S043 | ver_salam | PASS | 0.03 | 0.81 | 0.02 | 0.00 |  |  |
| S044 | nusrat_profile | PASS | 0.02 | 0.83 | 0.11 | 0.00 | bright object under captions: by design |  |
| S045 | ledger_slip | PASS | 0.01 | 0.63 | 0.52 | 0.00 |  |  |
| S046 | child_doorway | PASS | 0.03 | 0.53 | 0.09 | 0.00 |  |  |
| S047 | ots_nusrat_adult | PASS | 0.02 | 0.86 | 0.24 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S048 | ver_two_standing | PASS | 0.03 | 0.82 | 0.02 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S049 | ver_nusrat_seated | PASS | 0.03 | 0.81 | 0.03 | 0.00 |  |  |
| S050 | card_handover | PASS | 0.04 | 0.82 | 0.01 | 0.00 |  |  |
| S051 | card_envelope | PASS | 0.01 | 0.64 | 0.47 | 0.00 |  |  |
| S052 | cold_fingers | PASS | 0.01 | 0.45 | 0.74 | 0.00 |  |  |
| S053 | rafiq_lane_2008 | PASS | 0.02 | 0.50 | 0.29 | 0.00 |  |  |
| S054 | shafiqul_alone_2008 | PASS | 0.03 | 0.63 | 0.08 | 0.00 |  |  |
| S055 | money_into_hand | PASS | 0.01 | 0.23 | 0.65 | 0.00 |  |  |
| S056 | half_lit_profile | PASS | 0.02 | 0.09 | 0.29 | 0.00 | low contrast: by design |  |
| S057 | tray_untouched | PASS | 0.03 | 0.83 | 0.06 | 0.00 |  |  |
| S058 | card_open | PASS | 0.01 | 0.42 | 0.39 | 0.00 | saturation 0.68: by design |  |
| S059 | ver_father_speaking | PASS | 0.03 | 0.83 | 0.04 | 0.00 |  |  |
| S060 | nusrat_down | PASS | 0.02 | 0.83 | 0.21 | 0.00 | bright object under captions: by design |  |
| S061 | ver_three | PASS | 0.04 | 0.81 | 0.02 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S062 | shafiqul_startle | PASS | 0.03 | 0.83 | 0.12 | 0.00 | bright object under captions: by design |  |
| S063 | orna_fingers | FLAG | 0.03 | 0.82 | 0.04 | 0.00 | orna: fabric shape unclear |  |
| S064 | jahangir_doorway | PASS | 0.03 | 0.88 | 0.03 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S065 | nusrat_profile2 | PASS | 0.02 | 0.84 | 0.16 | 0.00 | bright object under captions: by design |  |
| S066 | chest_pocket | PASS | 0.03 | 0.82 | 0.02 | 0.00 | bright object under captions: by design |  |
| S067 | mother_house_night | PASS | 0.01 | 0.73 | 0.08 | 0.00 | exception: bulb key in the mother's room + the open doorway's daylight as the backlight that silhouettes Jahangir | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S068 | mother_bowed | PASS | 0.02 | 0.17 | 0.25 | 0.00 |  |  |
| S069 | jahangir_finger | PASS | 0.01 | 0.10 | 0.31 | 0.00 | low contrast: by design |  |
| S070 | ver_sajjad_lean | PASS | 0.03 | 0.84 | 0.04 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S071 | sajjad_question | PASS | 0.03 | 0.84 | 0.14 | 0.00 | bright object under captions: by design |  |
| S072 | ots_nusrat_eyes | PASS | 0.03 | 0.84 | 0.07 | 0.00 |  |  |
| S073 | dismissal_letter | PASS | 0.01 | 0.74 | 0.16 | 0.00 |  |  |
| S074 | nusrat_question | PASS | 0.02 | 0.84 | 0.18 | 0.00 | bright object under captions: by design |  |
| S075 | ver_air_heavy | PASS | 0.04 | 0.76 | 0.02 | 0.00 |  |  |
| S076 | blessing_hand | PASS | 0.04 | 0.84 | 0.01 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S077 | ver_lie_wide | PASS | 0.03 | 0.75 | 0.05 | 0.00 |  |  |
| S078 | gate_nusrat_leaving | PASS | 0.04 | 0.86 | 0.01 | 0.00 |  | parallax gap band under the parapet (nothing drawn between skyline and wall) -> lower wall extended up to y 900 (pass 1) |
| S079 | door_bolt | PASS | 0.01 | 0.17 | 0.61 | 0.00 |  |  |
| S080 | almirah_open | PASS | 0.01 | 0.63 | 0.33 | 0.00 |  |  |
| S081 | locker_key | PASS | 0.03 | 0.15 | 0.08 | 0.00 | low contrast: by design |  |
| S082 | file_reveal | PASS | 0.00 | 0.45 | 0.50 | 0.00 |  |  |
| S083 | bed_sit_untie | PASS | 0.01 | 0.63 | 0.38 | 0.00 |  |  |
| S084 | voucher_top | PASS | 0.00 | 0.58 | 0.53 | 0.00 |  |  |
| S085 | bed_profile | PASS | 0.02 | 0.68 | 0.39 | 0.00 |  |  |
| S086 | match_flame | PASS | 0.00 | 0.51 | 0.61 | 0.00 |  |  |
| S087 | khalil_note | PASS | 0.00 | 0.47 | 0.89 | 0.00 |  |  |
| S088 | auditors_miss | PASS | 0.05 | 0.57 | 0.00 | 0.00 |  |  |
| S089 | voucher_tick_shadow | PASS | 0.00 | 0.57 | 0.23 | 0.00 |  |  |
| S090 | creditors_gate | PASS | 0.03 | 0.16 | 0.08 | 0.00 | low contrast: by design |  |
| S091 | dead_account | PASS | 0.01 | 0.38 | 0.37 | 0.00 |  |  |
| S092 | audit_arrive | PASS | 0.04 | 0.84 | 0.02 | 0.00 |  |  |
| S093 | bank_empty_zuhr | PASS | 0.05 | 0.38 | 0.00 | 0.00 |  |  |
| S094 | seal_stamp | PASS | 0.02 | 0.47 | 0.27 | 0.00 |  |  |
| S095 | tick_carbon | PASS | 0.02 | 0.48 | 0.14 | 0.00 |  |  |
| S096 | carbon_pocket | PASS | 0.02 | 0.79 | 0.29 | 0.00 | bright object under captions: by design |  |
| S097 | drawer_opened | PASS | 0.02 | 0.40 | 0.18 | 0.00 |  |  |
| S098 | hug_file | PASS | 0.01 | 0.63 | 0.43 | 0.00 |  |  |
| S099 | sajjad_memory | PASS | 0.02 | 0.87 | 0.14 | 0.00 |  |  |
| S100 | neighbours_turn | PASS | 0.02 | 0.63 | 0.53 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S101 | resolve_profile | PASS | 0.02 | 0.68 | 0.39 | 0.00 |  |  |
| S102 | ribbon_retie | PASS | 0.00 | 0.39 | 0.50 | 0.00 |  |  |
| S103 | records_clerk | PASS | 0.05 | 0.21 | 0.00 | 0.00 |  |  |
| S104 | lane_establish | PASS | 0.02 | 0.60 | 0.25 | 0.00 | exception: dusk sky key + the half-shutter shop's local warm spill (radius 380 px), the lane's only practical | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S105 | sack_pads | PASS | 0.03 | 0.11 | 0.04 | 0.00 | low contrast: by design | pads illegible in the dark -> key moved closer and raised (pass 1) |
| S106 | typing_imagined | PASS | 0.01 | 0.14 | 0.46 | 0.00 | low contrast: by design |  |
| S107 | courier_envelope | PASS | 0.01 | 0.08 | 0.54 | 0.00 | low contrast: by design |  |
| S108 | locker_lock | PASS | 0.03 | 0.16 | 0.04 | 0.00 | low contrast: by design |  |
| S109 | leaving_gate | PASS | 0.02 | 0.80 | 0.16 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S110 | house_dusk | PASS | 0.01 | 0.97 | 0.35 | 0.00 | exception: clipping 1.3 %: the single lit window (the shot's practical) is a solid core | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S111 | rooftops_dusk | PASS | 0.02 | 0.44 | 0.21 | 0.00 |  |  |
| S112 | lane_walk | PASS | 0.02 | 0.60 | 0.25 | 0.00 | exception: same lane: dusk sky + shop spill | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S113 | pyjama_mud | FLAG | 0.02 | 0.30 | 0.35 | 0.00 | very dark insert (restraint, but close to unreadable on a phone) |  |
| S114 | door_knock | FLAG | 0.03 | 0.97 | 0.14 | 0.00 | door knock: only an outlined knuckle and the light under the door |  |
| S115 | habib_door_open | PASS | 0.01 | 0.73 | 0.34 | 0.00 | saturation 0.45: by design |  |
| S116 | ots_habib | PASS | 0.01 | 0.73 | 0.35 | 0.00 | saturation 0.45: by design | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S117 | hab_room_wide | PASS | 0.02 | 0.18 | 0.10 | 0.00 | saturation 0.65: by design |  |
| S118 | hab_two_standing | PASS | 0.01 | 0.17 | 0.25 | 0.00 | saturation 0.65: by design |  |
| S119 | habib_sits | PASS | 0.02 | 0.17 | 0.12 | 0.00 | low contrast: by design; saturation 0.65: by design |  |
| S120 | throat | PASS | 0.01 | 0.10 | 0.27 | 0.00 | low contrast: by design; saturation 0.54: by design |  |
| S121 | bulb_two_small | PASS | 0.04 | 0.55 | 0.01 | 0.00 | exception: clipping 0.5 %: bulb core; saturation 0.65: by design |  |
| S122 | habib_profile | PASS | 0.02 | 0.10 | 0.24 | 0.00 | low contrast: by design; saturation 0.53: by design |  |
| S123 | heads_close | PASS | 0.01 | 0.18 | 0.29 | 0.00 | saturation 0.65: by design |  |
| S124 | storeroom_sacks | PASS | 0.02 | 0.13 | 0.17 | 0.00 | low contrast: by design; saturation 0.70: by design |  |
| S125 | pad_three_lines | PASS | 0.01 | 0.48 | 0.49 | 0.00 | saturation 0.64: by design |  |
| S126 | seal_mime | PASS | 0.01 | 0.18 | 0.28 | 0.00 | saturation 0.65: by design |  |
| S127 | habib_recoil | PASS | 0.02 | 0.19 | 0.15 | 0.00 | saturation 0.65: by design |  |
| S128 | money_bundle | PASS | 0.02 | 0.28 | 0.04 | 0.00 | saturation 0.75: by design |  |
| S129 | ots_persuade | PASS | 0.01 | 0.17 | 0.27 | 0.00 | saturation 0.65: by design |  |
| S130 | hand_near_money | PASS | 0.03 | 0.27 | 0.05 | 0.00 | saturation 0.76: by design |  |
| S131 | inhaler_corner | PASS | 0.02 | 0.10 | 0.30 | 0.00 | low contrast: by design; saturation 0.54: by design |  |
| S132 | habib_nods | PASS | 0.02 | 0.17 | 0.28 | 0.00 | saturation 0.65: by design |  |
| S133 | trunk_pull | PASS | 0.03 | 0.19 | 0.10 | 0.00 | saturation 0.65: by design |  |
| S134 | trunk_dust | PASS | 0.02 | 0.24 | 0.28 | 0.00 | saturation 0.56: by design |  |
| S135 | trunk_open | PASS | 0.01 | 0.47 | 0.20 | 0.00 | saturation 0.64: by design |  |
| S136 | wooden_seal | PASS | 0.03 | 0.11 | 0.16 | 0.00 | low contrast: by design; saturation 0.54: by design |  |
| S137 | lane_shop | PASS | 0.02 | 0.60 | 0.28 | 0.00 | exception: same lane: dusk sky + shop spill | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S138 | drafting | PASS | 0.02 | 0.19 | 0.27 | 0.00 | saturation 0.64: by design |  |
| S139 | date_line | PASS | 0.01 | 0.45 | 0.27 | 0.00 | saturation 0.66: by design |  |
| S140 | habib_stamps | FLAG | 0.02 | 0.10 | 0.30 | 0.00 | habib stamps: the stamp/pad action is not legible |  |
| S141 | into_envelope | PASS | 0.01 | 0.45 | 0.58 | 0.00 | saturation 0.62: by design |  |
| S142 | courier_counter | PASS | 0.03 | 0.17 | 0.02 | 0.00 | low contrast: by design; saturation 0.61: by design |  |
| S143 | din_amber_wide | PASS | 0.01 | 0.34 | 0.22 | 0.00 | saturation 0.58: by design |  |
| S144 | plate_steam | PASS | 0.01 | 0.48 | 0.69 | 0.00 | saturation 0.50: by design |  |
| S145 | sajjad_laughs | PASS | 0.01 | 0.34 | 0.34 | 0.00 | saturation 0.61: by design |  |
| S146 | father_smiles | PASS | 0.01 | 0.31 | 0.39 | 0.00 | saturation 0.61: by design |  |
| S147 | ots_sajjad_dinner | PASS | 0.00 | 0.27 | 0.42 | 0.00 | saturation 0.61: by design |  |
| S148 | bed_sleep | FLAG | 0.00 | 0.25 | 0.61 | 0.00 | sleeping figure barely visible |  |
| S149 | almirah_handle | PASS | 0.02 | 0.10 | 0.24 | 0.00 | low contrast: by design |  |
| S150 | clock_four | PASS | 0.02 | 0.19 | 0.27 | 0.00 |  |  |
| S151 | stairs_down | PASS | 0.01 | 0.79 | 0.32 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S152 | gate_jahangir | PASS | 0.02 | 0.80 | 0.05 | 0.00 |  |  |
| S153 | ots_gate | PASS | 0.02 | 0.80 | 0.21 | 0.00 |  |  |
| S154 | gate_latch | PASS | 0.02 | 0.16 | 0.16 | 0.00 | low contrast: by design |  |
| S155 | water_refused | PASS | 0.03 | 0.80 | 0.06 | 0.00 |  |  |
| S156 | room_sweep | FLAG | 0.01 | 0.70 | 0.29 | 0.00 | ceiling fan floats at the top of frame without a ceiling line |  |
| S157 | hook_letter_2 | PASS | 0.00 | 0.68 | 0.81 | 0.00 |  |  |
| S158 | two_seated_2 | FLAG | 0.01 | 0.71 | 0.29 | 0.00 | same fan as S156 |  |
| S159 | jahangir_profile_2 | PASS | 0.02 | 0.76 | 0.24 | 0.00 |  |  |
| S160 | fists_2 | PASS | 0.01 | 0.44 | 0.34 | 0.00 |  |  |
| S161 | letter_tap_2 | PASS | 0.01 | 0.68 | 0.82 | 0.00 |  |  |
| S162 | ots_jahangir_2 | PASS | 0.01 | 0.71 | 0.30 | 0.00 |  |  |
| S163 | shafiqul_talking | PASS | 0.01 | 0.19 | 0.40 | 0.00 |  |  |
| S164 | jahangir_walks | PASS | 0.01 | 0.71 | 0.29 | 0.00 |  |  |
| S165 | spine_back | PASS | 0.00 | 0.19 | 0.53 | 0.00 |  |  |
| S166 | wide_photo | PASS | 0.01 | 0.70 | 0.35 | 0.00 |  |  |
| S167 | jahangir_turns | PASS | 0.01 | 0.17 | 0.31 | 0.00 |  |  |
| S168 | letter_date | PASS | 0.01 | 0.69 | 0.16 | 0.00 | bright object under captions: by design |  |
| S169 | photo_date_strip | PASS | 0.01 | 0.35 | 0.19 | 0.00 |  |  |
| S170 | jahangir_at_photo_2 | PASS | 0.01 | 0.70 | 0.30 | 0.00 |  |  |
| S171 | ceiling_fan | PASS | 0.01 | 0.17 | 0.20 | 0.00 |  |  |
| S172 | shafiqul_still | PASS | 0.02 | 0.81 | 0.28 | 0.00 | bright object under captions: by design |  |
| S173 | hands_open | PASS | 0.01 | 0.19 | 0.44 | 0.00 |  |  |
| S174 | two_close | PASS | 0.01 | 0.36 | 0.47 | 0.00 |  |  |
| S175 | jahangir_low_voice | PASS | 0.02 | 0.81 | 0.27 | 0.00 | bright object under captions: by design |  |
| S176 | paper_watermark | PASS | 0.02 | 0.84 | 0.30 | 0.00 | bright object under captions: by design | paper clipped on 34 % of the frame -> paper glow 1.5 -> 0.95 (pass 1) |
| S177 | ots_jahangir_low | PASS | 0.01 | 0.70 | 0.32 | 0.00 |  |  |
| S178 | two_profiles | PASS | 0.01 | 0.28 | 0.32 | 0.00 |  |  |
| S179 | jahangir_seated | PASS | 0.01 | 0.20 | 0.42 | 0.00 |  |  |
| S180 | photo_chair_2 | PASS | 0.03 | 0.30 | 0.03 | 0.00 |  | same as S020 (pass 2) |
| S181 | chest_2 | PASS | 0.03 | 0.81 | 0.06 | 0.00 | bright object under captions: by design |  |
| S182 | letter_pocketed | PASS | 0.01 | 0.80 | 0.37 | 0.00 | bright object under captions: by design |  |
| S183 | jahangir_tall | PASS | 0.03 | 0.80 | 0.05 | 0.00 | bright object under captions: by design | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S184 | jahangir_door | PASS | 0.02 | 0.81 | 0.11 | 0.00 |  |  |
| S185 | jahangir_vow | PASS | 0.02 | 0.81 | 0.23 | 0.00 | bright object under captions: by design |  |
| S186 | alone_empty_chair | PASS | 0.01 | 0.71 | 0.29 | 0.00 |  |  |
| S187 | cctv_dome | PASS | 0.03 | 0.10 | 0.07 | 0.00 | low contrast: by design |  |
| S188 | habib_counter_cctv | FLAG | 0.04 | 0.15 | 0.02 | 0.00 | habib at the counter on CCTV: figure stands on the wall plane (no floor) |  |
| S189 | trunk_seal_dark | PASS | 0.00 | 0.64 | 0.52 | 0.00 | bright object under captions: by design |  |
| S190 | clouds_gather | PASS | 0.01 | 0.30 | 0.24 | 0.00 |  |  |
| S191 | cng_ride | PASS | 0.04 | 0.64 | 0.01 | 0.00 |  |  |
| S192 | door_bang | PASS | 0.02 | 0.72 | 0.21 | 0.00 | saturation 0.45: by design |  |
| S193 | room_tense | PASS | 0.02 | 0.18 | 0.22 | 0.00 | saturation 0.65: by design |  |
| S194 | pharmacy_corner | PASS | 0.03 | 0.86 | 0.03 | 0.00 |  | shop shelves clipped -> shop glow 2.2 -> 1.0, phone 5 -> 3 (pass 1) |
| S195 | habib_tremble | PASS | 0.02 | 0.11 | 0.18 | 0.00 | low contrast: by design; saturation 0.54: by design |  |
| S196 | bulb_swing | PASS | 0.06 | 0.96 | 0.00 | 0.00 | exception: clipping 1.0 %: swinging bulb core; saturation 0.66: by design |  |
| S197 | grip_shoulders | PASS | 0.02 | 0.18 | 0.23 | 0.00 | saturation 0.64: by design |  |
| S198 | seal_handed | PASS | 0.01 | 0.38 | 0.60 | 0.00 | saturation 0.65: by design |  |
| S199 | money_pushed | PASS | 0.01 | 0.27 | 0.62 | 0.00 | saturation 0.68: by design |  |
| S200 | urging | PASS | 0.03 | 0.23 | 0.11 | 0.00 | saturation 0.65: by design |  |
| S201 | habib_suspicion | PASS | 0.02 | 0.10 | 0.19 | 0.00 | low contrast: by design; saturation 0.54: by design |  |
| S202 | ots_habib_question | PASS | 0.01 | 0.17 | 0.31 | 0.00 | saturation 0.65: by design |  |
| S203 | shadow_looms | PASS | 0.01 | 0.18 | 0.27 | 0.00 | saturation 0.65: by design |  |
| S204 | lane_drizzle | PASS | 0.03 | 0.60 | 0.03 | 0.00 | exception: same lane in drizzle: dusk sky + shop spill | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S205 | dark_entry | PASS | 0.01 | 0.30 | 0.40 | 0.00 |  |  |
| S206 | bath_flame | PASS | 0.01 | 0.18 | 0.77 | 0.00 | saturation 0.59: by design |  |
| S207 | seal_unburnt | FLAG | 0.00 | 0.05 | 0.84 | 0.00 | seal unburnt: tiny flame and seal in black |  |
| S208 | seal_beside_file | PASS | 0.00 | 0.20 | 0.24 | 0.00 |  |  |
| S209 | phone_glow | PASS | 0.01 | 0.11 | 0.37 | 0.00 | low contrast: by design | phone glow nearly invisible -> larger phone, brighter screen glow and key (pass 1) |
| S210 | almirah_rush | PASS | 0.00 | 0.25 | 0.66 | 0.00 |  |  |
| S211 | key_hanging | PASS | 0.01 | 0.11 | 0.33 | 0.00 | low contrast: by design |  |
| S212 | rain_grille_phone | PASS | 0.04 | 0.22 | 0.01 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S213 | mother_phone | PASS | 0.02 | 0.16 | 0.21 | 0.00 | low contrast: by design |  |
| S214 | nusrat_stone | PASS | 0.04 | 0.31 | 0.00 | 0.00 | bright object under captions: by design |  |
| S215 | phone_ear | PASS | 0.03 | 0.25 | 0.08 | 0.00 |  |  |
| S216 | phone_slip | PASS | 0.05 | 0.23 | 0.00 | 0.00 |  |  |
| S217 | grille_hand_rain | FLAG | 0.05 | 0.14 | 0.00 | 0.00 | grille hand in rain: hand reads as a pole |  |
| S218 | rain_lightning | PASS | 0.04 | 0.22 | 0.00 | 0.00 |  |  |
| S219 | night_bus | PASS | 0.02 | 0.16 | 0.11 | 0.00 | low contrast: by design |  |
| S220 | false_relief | PASS | 0.03 | 0.23 | 0.03 | 0.00 |  |  |
| S221 | card_in_rain | PASS | 0.01 | 0.18 | 0.45 | 0.00 | saturation 0.51: by design |  |
| S222 | din_cold_wide | PASS | 0.02 | 0.32 | 0.09 | 0.00 |  |  |
| S223 | tea_cold | PASS | 0.00 | 0.27 | 0.86 | 0.00 |  |  |
| S224 | father_standing | PASS | 0.01 | 0.29 | 0.19 | 0.00 |  |  |
| S225 | sajjad_cold | PASS | 0.01 | 0.11 | 0.21 | 0.00 | low contrast: by design |  |
| S226 | ground_gone | PASS | 0.01 | 0.40 | 0.13 | 0.00 |  |  |
| S227 | sajjad_still | PASS | 0.01 | 0.30 | 0.16 | 0.00 |  |  |
| S228 | key_hanging_2 | PASS | 0.02 | 0.19 | 0.07 | 0.00 |  |  |
| S229 | approach_table | PASS | 0.01 | 0.39 | 0.13 | 0.00 |  |  |
| S230 | bag_zip | FLAG | 0.01 | 0.11 | 0.54 | 0.00 | bag zip: one rim edge on black |  |
| S231 | file_and_seal | PASS | 0.01 | 0.40 | 0.60 | 0.00 |  |  |
| S232 | frozen_room | PASS | 0.02 | 0.30 | 0.11 | 0.00 |  |  |
| S233 | sajjad_unties | PASS | 0.01 | 0.41 | 0.17 | 0.00 |  |  |
| S234 | voucher_lifted | PASS | 0.01 | 0.49 | 0.17 | 0.00 |  |  |
| S235 | finger_on_tick | PASS | 0.00 | 0.58 | 0.28 | 0.00 |  |  |
| S236 | ledger_echo | PASS | 0.01 | 0.66 | 0.32 | 0.00 |  |  |
| S237 | sajjad_broken | PASS | 0.00 | 0.11 | 0.20 | 0.00 | low contrast: by design |  |
| S238 | drop_into_chair | PASS | 0.02 | 0.34 | 0.11 | 0.00 |  |  |
| S239 | plead_profile | PASS | 0.01 | 0.11 | 0.25 | 0.00 | low contrast: by design |  |
| S240 | boy_window_2008 | PASS | 0.02 | 0.47 | 0.19 | 0.00 |  |  |
| S241 | sajjad_empty | PASS | 0.00 | 0.11 | 0.20 | 0.00 | low contrast: by design |  |
| S242 | ots_sajjad | PASS | 0.00 | 0.35 | 0.32 | 0.00 |  |  |
| S243 | bank_chair_echo | PASS | 0.03 | 0.32 | 0.06 | 0.00 |  |  |
| S244 | father_bowed | PASS | 0.01 | 0.36 | 0.18 | 0.00 |  |  |
| S245 | sajjad_bitter | PASS | 0.00 | 0.11 | 0.20 | 0.00 | low contrast: by design |  |
| S246 | file_pushed | PASS | 0.01 | 0.40 | 0.67 | 0.00 |  |  |
| S247 | din_sajjad_standing | PASS | 0.01 | 0.37 | 0.12 | 0.00 |  |  |
| S248 | sajjad_window | PASS | 0.01 | 0.27 | 0.24 | 0.00 |  |  |
| S249 | father_listening | PASS | 0.00 | 0.11 | 0.24 | 0.00 | low contrast: by design |  |
| S250 | ots_look_up | PASS | 0.01 | 0.19 | 0.17 | 0.00 |  |  |
| S251 | door_pause | PASS | 0.01 | 0.64 | 0.30 | 0.00 |  |  |
| S252 | sajjad_turned | PASS | 0.01 | 0.65 | 0.22 | 0.00 |  |  |
| S253 | door_light_out | PASS | 0.01 | 0.06 | 0.84 | 0.00 | exception: the light under the door (goes out) + a 0.25 moon fill so the frame is not pure black after it does; low contrast: by design |  |
| S254 | alone_all_night | PASS | 0.01 | 0.29 | 0.51 | 0.00 |  |  |
| S255 | matchbox | PASS | 0.00 | 0.29 | 0.72 | 0.00 |  |  |
| S256 | padma_wind | PASS | 0.03 | 0.21 | 0.05 | 0.00 |  |  |
| S257 | clock_night | PASS | 0.01 | 0.14 | 0.57 | 0.00 | low contrast: by design |  |
| S258 | night_profile | PASS | 0.00 | 0.08 | 0.50 | 0.00 | low contrast: by design |  |
| S259 | lamp_dimming | PASS | 0.01 | 0.25 | 0.65 | 0.00 |  |  |
| S260 | prayer_mat | PASS | 0.02 | 0.43 | 0.41 | 0.00 |  |  |
| S261 | head_bowed_dawn | PASS | 0.02 | 0.50 | 0.41 | 0.00 |  |  |
| S262 | hall_exterior | PASS | 0.05 | 0.60 | 0.01 | 0.00 |  |  |
| S263 | hall_wide | PASS | 0.03 | 0.44 | 0.07 | 0.00 |  |  |
| S264 | shafiqul_enters | PASS | 0.03 | 0.84 | 0.07 | 0.00 |  |  |
| S265 | pocket_weight | PASS | 0.02 | 0.11 | 0.29 | 0.00 | low contrast: by design |  |
| S266 | sajjad_pillar | PASS | 0.03 | 0.46 | 0.09 | 0.00 |  |  |
| S267 | ots_father_sajjad | PASS | 0.02 | 0.10 | 0.19 | 0.00 | low contrast: by design |  |
| S268 | sajjad_pillar_profile | PASS | 0.01 | 0.11 | 0.25 | 0.00 | low contrast: by design |  |
| S269 | hall_hush | PASS | 0.02 | 0.49 | 0.17 | 0.00 |  |  |
| S270 | stage_jahangir | PASS | 0.02 | 0.52 | 0.13 | 0.00 |  |  |
| S271 | groom_elbow | PASS | 0.02 | 0.17 | 0.20 | 0.00 |  |  |
| S272 | letter_raised | FLAG | 0.02 | 0.53 | 0.10 | 0.00 | fist/arm reads as a rod (crude hand insert) |  |
| S273 | jahangir_shout | PASS | 0.01 | 0.11 | 0.22 | 0.00 | low contrast: by design |  |
| S274 | groom_pulled | PASS | 0.01 | 0.17 | 0.20 | 0.00 |  |  |
| S275 | bride_still | PASS | 0.02 | 0.10 | 0.19 | 0.00 | low contrast: by design | seated bride read as a lump with a stick leg -> standing still, waist-up (pass 1) |
| S276 | mother_reaches | PASS | 0.02 | 0.42 | 0.10 | 0.00 |  |  |
| S277 | mother_hands | FLAG | 0.01 | 0.10 | 0.23 | 0.00 | mother's hands: crop cuts the head, hands small |  |
| S278 | groom_looks | PASS | 0.01 | 0.11 | 0.23 | 0.00 | low contrast: by design |  |
| S279 | procession | PASS | 0.02 | 0.53 | 0.14 | 0.00 |  |  |
| S280 | secretary_whisper | PASS | 0.01 | 0.11 | 0.15 | 0.00 | low contrast: by design |  |
| S281 | shafiqul_hears | PASS | 0.01 | 0.11 | 0.22 | 0.00 | low contrast: by design |  |
| S282 | near_gate | PASS | 0.02 | 0.84 | 0.21 | 0.00 |  |  |
| S283 | mother_floor | PASS | 0.02 | 0.41 | 0.12 | 0.00 |  |  |
| S284 | pillar_bow | PASS | 0.03 | 0.11 | 0.04 | 0.00 | low contrast: by design |  |
| S285 | block_gate | PASS | 0.02 | 0.84 | 0.10 | 0.00 |  |  |
| S286 | jahangir_halts | PASS | 0.03 | 0.75 | 0.08 | 0.00 |  |  |
| S287 | ots_jahangir_gate | PASS | 0.02 | 0.84 | 0.17 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S288 | file_from_pocket | PASS | 0.01 | 0.76 | 0.48 | 0.00 |  |  |
| S289 | steady_hand | FLAG | 0.02 | 0.77 | 0.13 | 0.00 | held file on a raised arm: arm reads as a post | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S290 | jahangir_sneer | PASS | 0.01 | 0.11 | 0.21 | 0.00 | low contrast: by design |  |
| S291 | hall_eyes | PASS | 0.02 | 0.51 | 0.13 | 0.00 |  |  |
| S292 | sajjad_straightens | PASS | 0.03 | 0.19 | 0.04 | 0.00 |  |  |
| S293 | confess_1 | PASS | 0.04 | 0.77 | 0.01 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S294 | jahangir_disbelief | PASS | 0.03 | 0.76 | 0.07 | 0.00 |  |  |
| S295 | breath | PASS | 0.01 | 0.11 | 0.22 | 0.00 | low contrast: by design |  |
| S296 | ots_jahangir_listens | PASS | 0.02 | 0.10 | 0.13 | 0.00 | low contrast: by design |  |
| S297 | reveal_confession | PASS | 0.02 | 0.85 | 0.30 | 0.00 |  |  |
| S298 | secretary_aghast | PASS | 0.02 | 0.11 | 0.11 | 0.00 | low contrast: by design |  |
| S299 | ots_confess | PASS | 0.02 | 0.85 | 0.13 | 0.00 |  |  |
| S300 | bank_zuhr_echo | PASS | 0.05 | 0.37 | 0.00 | 0.00 |  |  |
| S301 | drawer_echo | PASS | 0.02 | 0.40 | 0.17 | 0.00 |  |  |
| S302 | chair_last | PASS | 0.04 | 0.30 | 0.00 | 0.00 |  |  |
| S303 | jahangir_challenge | PASS | 0.02 | 0.88 | 0.22 | 0.00 | bright object under captions: by design | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S304 | voucher_handover | PASS | 0.03 | 0.75 | 0.04 | 0.00 |  |  |
| S305 | seal_handover | FLAG | 0.02 | 0.74 | 0.06 | 0.00 | fist/arm insert crude |  |
| S306 | jahangir_examines | PASS | 0.02 | 0.77 | 0.20 | 0.00 |  |  |
| S307 | jahangir_doubt | PASS | 0.02 | 0.77 | 0.20 | 0.00 |  |  |
| S308 | hand_to_pocket | PASS | 0.01 | 0.76 | 0.47 | 0.00 |  |  |
| S309 | red_card_back | PASS | 0.02 | 0.21 | 0.45 | 0.00 | saturation 0.66: by design |  |
| S310 | tick_on_card | PASS | 0.01 | 0.22 | 0.19 | 0.00 | saturation 0.67: by design |  |
| S311 | card_handed | PASS | 0.03 | 0.75 | 0.04 | 0.00 |  |  |
| S312 | sajjad_far | PASS | 0.03 | 0.47 | 0.09 | 0.00 |  |  |
| S313 | compare | PASS | 0.01 | 0.56 | 0.52 | 0.00 |  |  |
| S314 | hall_still | PASS | 0.02 | 0.50 | 0.15 | 0.00 |  |  |
| S315 | groom_steps | PASS | 0.02 | 0.30 | 0.20 | 0.00 |  |  |
| S316 | groom_firm | PASS | 0.01 | 0.11 | 0.23 | 0.00 | low contrast: by design |  |
| S317 | evidence_pocketed | PASS | 0.01 | 0.77 | 0.37 | 0.00 | bright object under captions: by design |  |
| S318 | close_whisper | PASS | 0.03 | 0.78 | 0.10 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S319 | jahangir_final | PASS | 0.02 | 0.88 | 0.22 | 0.00 | bright object under captions: by design |  |
| S320 | bowed_hall | PASS | 0.03 | 0.87 | 0.02 | 0.00 | bright object under captions: by design |  |
| S321 | stage_resume | PASS | 0.03 | 0.41 | 0.05 | 0.00 |  |  |
| S322 | ots_to_stage | FLAG | 0.02 | 0.13 | 0.13 | 0.00 | over-the-shoulder to the stage: seated bride is a small lump (same pose as the old S275) |  |
| S323 | bride_far | PASS | 0.03 | 0.10 | 0.07 | 0.00 | low contrast: by design | same lump, far -> small standing figure on the stage (pass 1) |
| S324 | bride_profile | PASS | 0.01 | 0.11 | 0.34 | 0.00 | low contrast: by design |  |
| S325 | bride_turns | PASS | 0.01 | 0.11 | 0.36 | 0.00 | low contrast: by design |  |
| S326 | shafiqul_turns | PASS | 0.03 | 0.27 | 0.07 | 0.00 |  |  |
| S327 | aisle_opens | PASS | 0.02 | 0.85 | 0.18 | 0.00 |  |  |
| S328 | secretary_turns | PASS | 0.02 | 0.10 | 0.10 | 0.00 | low contrast: by design |  |
| S329 | aisle_empty | PASS | 0.02 | 0.85 | 0.15 | 0.00 |  | parallax gap: the sky behind a window/door/lane opening was only as big as its gradient rect and slid off the opening's edge under the camera move -> the sky backdrop now fills the whole canvas, gradient clamped outside its rect (pass 1, all clear on re-check) |
| S330 | gate_sajjad | PASS | 0.02 | 0.41 | 0.36 | 0.00 |  |  |
| S331 | father_son | PASS | 0.03 | 0.41 | 0.17 | 0.00 |  |  |
| S332 | sajjad_no_abbu | PASS | 0.02 | 0.43 | 0.21 | 0.00 |  |  |
| S333 | keys_handover | FLAG | 0.03 | 0.09 | 0.08 | 0.00 | keys handover: hands crude, keys small | compositor crash on an empty layer (bounding-box crop) -> fixed in compose.py |
| S334 | sajjad_last | PASS | 0.03 | 0.43 | 0.17 | 0.00 |  |  |
| S335 | fist_keys | FLAG | 0.03 | 0.08 | 0.08 | 0.00 | fist with keys: hand barely reads | same as S333 |
| S336 | sajjad_glance | PASS | 0.02 | 0.43 | 0.24 | 0.00 |  |  |
| S337 | sajjad_leaves | PASS | 0.02 | 0.41 | 0.38 | 0.00 |  |  |
| S338 | hall_dusk | PASS | 0.03 | 0.76 | 0.15 | 0.00 | saturation 0.59: by design |  |
| S339 | sodium_lamps | PASS | 0.01 | 0.41 | 0.39 | 0.00 | exception: the release: street lamps switch on one by one (1 -> 4 lamps), as written in the style bible |  |
| S340 | empty_pocket | FLAG | 0.01 | 0.09 | 0.41 | 0.00 | empty pocket: torso edge only, the pocket does not read |  |
| S341 | road_ahead | PASS | 0.01 | 0.41 | 0.35 | 0.00 | exception: the release: the row of lit street lamps |  |
| S342 | road_empty_hold | PASS | 0.01 | 0.41 | 0.28 | 0.00 | exception: the release hold: the row of lit street lamps, fading out |  |
