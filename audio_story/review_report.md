# Self-review report (Step 7)

Checked for every shot: first, middle and last composited frames with the camera move, animation, flicker, rain, dust and that moment's caption.
Automatic checks per shot:
- Edge coverage of all layers at the start and end of the camera move (1.0 = no gaps).
- Mean and 90th-percentile luminance of the caption band (decides the bottom gradient).
- Gamma-boosted middle frame for banding (`build/review/NN_banding.png`).

Banding: no steps found in the boosted views (bulb pools, fog cones, skies, floors); grain and dither cover them.
Faces, text in scenes, logos: none. Caption band: key content stays above it in every shot.

| Shot | Time | Result | Coverage | Caption band (mean / p90) |
|---|---|---|---|---|
| 01 | 0.0-7.5 | pass | 1.0 | 0.007 / 0.022 |
| 02 | 7.5-17.3 | pass | 1.0 | 0.008 / 0.016 |
| 03 | 17.3-27.6 | pass | 1.0 | 0.004 / 0.007 |
| 04 | 27.6-39.4 | pass | 1.0 | 0.014 / 0.026 |
| 05 | 39.4-46.2 | pass after fix 1 (window was painted black, hiding the night outside; Raisa enlarged) | 1.0 | 0.006 / 0.011 |
| 06 | 46.2-51.8 | pass after fix 1 (bowl and drip made readable) | 1.0 | 0.006 / 0.009 |
| 07 | 51.8-62.7 | pass after fix 2 (lamp-thrown wall shadows read as two extra people; removed) | 1.0 | 0.006 / 0.011 |
| 08 | 62.7-67.0 | pass after fix 1 (window opening cut through) | 1.0 | 0.003 / 0.005 |
| 09 | 67.0-72.7 | pass | 1.0 | 0.006 / 0.008 |
| 10 | 72.7-80.4 | pass | 1.0 | 0.006 / 0.008 |
| 11 | 80.4-90.0 | pass | 1.0 | 0.006 / 0.008 |
| 12 | 90.0-94.6 | pass after fix 1 (pages overexposed) | 1.0 | 0.002 / 0.003 |
| 13 | 94.6-107.1 | pass | 1.0 | 0.004 / 0.008 |
| 14 | 107.1-115.9 | pass after fix 1 (floorboard asset had its own background box; floor now continuous) | 1.0 | 0.003 / 0.004 |
| 15 | 115.9-120.7 | pass | 1.0 | 0.012 / 0.015 |
| 16 | 120.7-128.1 | pass after fix 1 (ledger overexposed) | 1.0 | 0.002 / 0.002 |
| 17 | 128.1-132.4 | pass after fix 1 (half-open shutter rebuilt; it read as an abstract block) | 1.0 | 0.002 / 0.003 |
| 18 | 132.4-139.2 | pass after fix 1 (as 14) | 1.0 | 0.006 / 0.009 |
| 19 | 139.2-142.8 | pass | 1.0 | 0.005 / 0.007 |
| 20 | 142.8-149.7 | pass after fix 1 (glowing window painted over its grille) | 1.0 | 0.007 / 0.009 |
| 21 | 149.7-158.2 | pass after fix 1 (wall shadows projected so large only legs showed) | 1.0 | 0.063 / 0.123 |
| 22 | 158.2-166.0 | pass | 1.0 | 0.003 / 0.004 |
| 23 | 166.0-172.4 | pass after fix 1 (vouchers overexposed; crude hand replaced by a hand asset) | 1.0 | 0.002 / 0.003 |
| 24 | 172.4-179.8 | pass after fix 1 (as 20) | 1.0 | 0.014 / 0.02 |
| 25 | 179.8-188.3 | pass after fix 1 (removed a floating teacup) | 1.0 | 0.009 / 0.018 |
| 26 | 188.3-196.0 | pass after fix 1 (as 20) | 1.0 | 0.009 / 0.017 |
| 27 | 196.0-205.3 | pass after fix 1 (glass floated above the hand) | 1.0 | 0.012 / 0.017 |
| 28 | 205.3-209.7 | pass after fix 2 (lane read as a box; rebuilt from converging wall masses) | 1.0 | 0.009 / 0.015 |
| 29 | 209.7-214.4 | pass | 1.0 | 0.007 / 0.011 |
| 30 | 214.4-224.2 | pass | 1.0 | 0.004 / 0.006 |
| 31 | 224.2-234.1 | pass | 1.0 | 0.005 / 0.008 |
| 32 | 234.1-238.8 | pass | 1.0 | 0.005 / 0.009 |
| 33 | 238.8-244.1 | pass | 1.0 | 0.037 / 0.085 |
| 34 | 244.1-249.7 | pass after fix 1 (overexposed) | 1.0 | 0.002 / 0.003 |
| 35 | 249.7-253.6 | pass | 1.0 | 0.006 / 0.008 |
| 36 | 253.6-260.8 | pass after fix 1 (the reveal was nearly invisible; rim now reads) | 1.0 | 0.004 / 0.002 |
| 37 | 260.8-264.9 | pass | 1.0 | 0.008 / 0.012 |
| 38 | 264.9-271.5 | pass after fix 1 (CNG looked like a van; redrawn as a three-wheeler; Raisa visible through the grille) | 1.0 | 0.006 / 0.007 |
| 39 | 271.5-277.3 | pass (same image as 27, match cut) | 1.0 | 0.012 / 0.017 |
| 40 | 277.3-283.5 | pass after fix 1 (station front did not fill the frame) | 1.0 | 0.019 / 0.032 |
| 41 | 283.5-288.9 | FLAGGED after 2 fixes: the men are fully backlit by the headlights, so their cool rim reads as an outline. The harsh U-shaped gap lines are fixed. Options: accept, weaken the rim further, or relight from one side | 1.0 | 0.022 / 0.036 |
| 42 | 288.9-296.9 | pass | 1.0 | 0.016 / 0.029 |
| 43 | 296.9-304.8 | pass | 1.0 | 0.035 / 0.067 |
| 44 | 304.8-316.7 | pass | 1.0 | 0.007 / 0.013 |
| 45 | 316.7-328.0 | pass (bright band: caption gets the bottom gradient automatically) | 1.0 | 0.399 / 0.614 |
| 46 | 328.0-333.1 | pass after fix 1 (warehouse wall was flat beige; now a dark wall with an opening) | 1.0 | 0.006 / 0.009 |
| 47 | 333.1-341.3 | pass | 1.0 | 0.028 / 0.068 |
| 48 | 341.3-351.0 | pass | 1.0 | 0.025 / 0.038 |
| 49 | 351.0-361.1 | pass | 1.0 | 0.009 / 0.009 |
| 50 | 361.1-369.3 | pass (bright band: gradient automatically) | 1.0 | 0.243 / 0.376 |
| 51 | 369.3-380.0 | pass | 1.0 | 0.009 / 0.009 |
| 52 | 380.0-397.5 | pass | 1.0 | 0.139 / 0.156 |

Flagged for you: **41** (see above). Override any shot by its id.
