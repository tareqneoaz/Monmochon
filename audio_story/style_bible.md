# Style bible: silhouette noir

Version 2: approved at the style test (Dec 1). Approved additions are in section 10.

## 1. Look
- Deep near-black frames. **One motivated light source per shot** (bare bulb, hurricane
  lantern, window grille, street light, headlights, evening sun). Everything else falls off
  into darkness.
- Soft atmospheric fog in every shot. It is thicker in storm scenes and almost none in daylight.
- **Characters are pure silhouettes** (Night Ink fill) with a thin rim light on the side facing
  the light source. **No faces**: we see figures from behind, in profile, or cropped. Hands
  and objects (the ledger, a teacup, an envelope, a key) carry emotion.
- Light is built from gradients with smooth falloff: radial pools, window light shafts, and a
  faint volumetric cone through fog. Gradient layers are rendered in float, saved as 16-bit
  PNG, and dithered.
- **Banned**: blur-based glow or bloom, lens flares, cheap filters, outlines or strokes around
  characters, and any face detail.

## 2. Palette
| Name | Hex | Use |
|---|---|---|
| Night Ink | `#07090D` | silhouettes, deepest shadows, base of every frame |
| Deep Charcoal | `#16191F` | walls, architecture in shadow |
| Slate Haze | `#2C3642` | far layers, fog body, atmospheric haze |
| Monsoon Blue | `#5B7896` | the cool tone: rain, night windows, headlights, rim light at night |
| Lantern Amber | `#D9A04A` | **the warm accent**: the bulb, the brass padlock, the evening sun. Rare. |
| Oxblood | `#6B1E1C` | **only** the red ledger's cover; it reads almost black until light touches it |
| Bone | `#F1EBDD` | captions, the brightest highlights (rim peaks, paper) |

Accent discipline: Lantern Amber appears only where a real warm source exists. It is
strongest in the opening bulb and the brass lock, gone in the bank and threat scenes, and
returns in full at the release (new shop, veranda sunset).

## 3. Layers and parallax
Back to front, with the speed of each layer relative to the camera move:

| Layer | Content | Speed | Depth treatment |
|---|---|---|---|
| L0 far backdrop | sky, far wall, light-source gradient | 0.2x | haze: contrast −40%, lifted toward Slate Haze |
| L1 far shapes | distant roofs, far shelves, window grille | 0.2x | haze: contrast −25% |
| L2 mid architecture | walls, counter, door, fan | 0.5x | light haze |
| L3 subject | characters, the key object | 1.0x | **sharpest**; rim light is its only separation |
| L4 near foreground | door frames, shelf edges, chair backs | 1.6x | **darkest**, Gaussian blur σ ≈ 1.5 px at 1080p |
| L5 atmosphere | fog sheets, dust motes, rain streaks | 1.0–1.8x | drifts on its own |

Layers are rendered at 118% of the frame (2266×1274) so moves never reveal an edge.

## 4. Finishing
- Animated film grain (luma, σ ≈ 2.2/255, refreshed every frame) plus ±0.5 LSB dither.
- Soft elliptical vignette, about −35% at the corners. In tension it becomes stronger
  (about −50%) and tighter.
- Light flicker only where the source justifies it: the bulb during the storm (±4%,
  irregular) and the lantern (±3%). Daylight never flickers.

## 5. Bangladeshi setting, only what the script needs
- **Karim's shop**: a narrow stall. Ribbed corrugated-tin door (ঝাঁপ), plank shelves of tins
  and jars, one bare bulb on a wire, a wooden chair with a loose floorboard beneath it, and
  a wooden counter.
- **Bazaar alley**: narrow lane, tin awnings, sagging electric wires, one street light, rain.
  A tea stall (টং দোকান) is opposite.
- **Bank quarters**: window with an iron grille, a ceiling fan, and a hurricane lantern
  during the load-shedding night. The roof drips. The living room has a sofa.
- **Bank office/archive**: tall steel file racks, a ceiling fan, a desk lamp, a grilled window.
- **River ghat godown** (implied only): a rusted door and a torch beam.
- **New shop** (main road, Friday afternoon): wider counter, daylight, a glass frame on the wall.
- **Quarters veranda**: grille railing, two teacups and a plate, golden low sun.

## 6. Characters (fixed outlines)
| Character | Recognizable by shape |
|---|---|
| **Tanvir** (narrator, bank officer) | slim, upright; short side-parted hair; collared shirt with rolled sleeves; tucked-in trousers |
| **Raisa** (wife) | sari with the *aanchal* draped over the left shoulder; a low bun (*khopa*) at the nape; sari pleats flare at the hem |
| **Karim chacha** (60+) | stooped; a shawl over his shoulders; short beard; round spectacles in profile; lungi |
| **Haji Matin** | heavy, broad, thick neck; knee-length panjabi under a sleeveless waistcoat (*koti*); short beard |
| **Henchmen** (2) | lean; vest and lungi; one holds an iron rod, which is only ever a thin straight line |

## 7. Motif map
1. **The red ledger and its brass padlock**
   - clutched, locked, glinting (cold open)
   - hidden under the floorboard
   - found and opened under bank light
   - the decoy's lock broken in the dark
   - lying open on the new counter in daylight, with a new lock
2. **The empty wooden chair**
   - empty in the storm (the opening question)
   - Karim sits in it in the calm scenes
   - empty with the shutter half-open (he is gone)
   - in the release, the chair is filled again at the new shop
3. **The tin door and the light behind it**
   - shut, with shadows pressing in under the gap
   - pulled shut on them (trap)
   - burst open, with headlights flooding the shop
   - the release has no door at all: the new shop is open to the street

## 8. Opening hook (0:00–0:07)
A tight frame on **hands clutching the red ledger** against a chest, with the brass padlock
catching the bulb's amber light. Behind, **three long shadows fall across the ribbed tin
door**, one with a straight rod-line, and rain glints through the gap under the door.
The question it raises: *what's in that ledger, and who is outside?* It is not an
establishing shot.

## 9. Never include
Faces or facial features · text inside scenes (signs, labels, legible documents) · logos ·
watermarks · phones, laptops, modern cars or other modern clutter · explicit violence,
injury or blood (implied only, through shadow, a fallen shelf, or dust) · religious symbols
the script does not mention · bloom, glow or lens flares.

## 10. Approved at the style test
- **Captions:** 52 px, Hind Siliguri, Bone `#F1EBDD`. 52 was chosen over 48: 48 looked thin against the dark frames.
- **Caption band rule:** key scene content (feet, hands, objects, horizon detail) stays above frame
  y ≈ 780. The lowest ~28% of every frame is bare floor, darkness or sky. The bottom gradient appears
  only where the luminance check says the band is bright.
- **Title card:** not used, since none was chosen; the sample is kept in `build/style_test/`.
- **Near layer:** shaded too, so it always stays the darkest element. Fog sits behind the near layer.
- **Rim light:** soft (wide and faint). It must never read as an outline stroke.
