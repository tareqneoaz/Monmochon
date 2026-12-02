# Sounds that need a real recording

**Status (Dec 2):** at your request the six action sounds (X03-X08) are now **synthesized** and in
the mix. A real recording dropped into `sounds/library/<cue_id>.wav` still replaces any of them
automatically. Only `A09_bazaar_street_day` is still silent.

These can't be made convincingly with synthesis, so they stay **silent** until a file exists.
To add one, save it in `sounds/library/` named exactly after its cue (for example
`X03_tin_door_shut.wav`; wav, flac, mp3 or ogg all work), then run `python mix.py`. A library
file always takes priority over the cue's selection.

Licenses that suit a monetized YouTube video:
- **Freesound.org** with the "CC0" or "Attribution" license filter. Note the author and URL
  of every Attribution file for `licenses.txt`.
- **Pixabay** sound effects (Pixabay Content License).

Avoid sources that are "personal / non-commercial only".

| Cue file name | Time in story | What it is | Search keywords |
|---|---|---|---|
| `X03_tin_door_shut` | 3:33.4 (on "আটকে দিল") | Corrugated tin shop door pulled shut and bolted: metallic rattle and clank, close, indoors | tin door slam · corrugated metal door shut · shop shutter close · metal latch bolt |
| `X04_lock_smash` | 4:01.8 (on "বাড়িতে") | One heavy iron-rod blow on a small brass padlock; lock snaps. Short and dry | padlock smash · lock break metal hit · iron bar strike metal |
| `X05_page_flip` | 4:04.3 (just before "পাতা উল্টেই") | Quick flip of several pages of an old thick ledger, close | page flip book · old paper pages turning · ledger page turn |
| `X06_police_siren` | 4:45.6 → 5:08 (on "সাইরেন") | Police vehicle siren approaching from a distance through rain, muffled by walls; ideally South Asian / Bangladeshi police siren | police siren approaching · bangladesh police siren · india police siren · siren distant rain |
| `X07_shelf_crash` | 4:56.1 (on "ঠেলে দিলাম") | Heavy wooden shop shelf toppling: wood crash, small tins and jars scattering, dull thud. No glass shatter-fest | wooden shelf crash · furniture fall crash · shelf topple items |
| `X08_tin_door_burst` | 5:01.2 (on "দরজা ভেঙে") | Tin door forced open from outside: violent metal bang and rattle | metal door kicked open · tin door break · door burst metal bang |
| `A09_bazaar_street_day` | 5:33 → 5:51 (loop ok) | Daytime market road in Bangladesh, medium distance: indistinct chatter, a few rickshaw bells, an occasional far horn; no music | bangladesh market street · rickshaw bell street · dhaka bazaar ambience · south asia market crowd |

## Optional upgrades (a synthesized version is already in place)
| Cue file name | Time | Upgrade | Search keywords |
|---|---|---|---|
| `X01_thunder_far` | 0:06.95 | A real distant thunder roll (low, no sharp crack) | distant thunder roll · thunder rumble far |
| `X02_thunder_9pm` | 3:26.65 | Second distant thunder roll (different take) | distant thunder roll · rolling thunder low |
| `A04_morning_shop` | 2:08 → 2:19 | Quiet morning air with a few distant crows | crows distant morning · bangladesh morning ambience |
| `A10_veranda_dusk` | 5:51 → 6:20 | Dusk with crows settling far away (no azan; the script doesn't mention it) | evening crows distant · village dusk ambience |

When you've added files, or if you want to go ahead without them, tell me and I'll re-mix.
