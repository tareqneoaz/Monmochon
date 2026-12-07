# নিখুঁত পাপ — Style Bible (v2, approved at Step 4 on 2026-12-07)

Silhouette noir with layered parallax. Bengali psychological drama, Rajshahi, 2026,
with one 2008 flashback thread. Narrator: Shafiqul Islam, retired bank cashier.
Length: 2624.86 s (43 min 45 s), so the shot list targets about 320–330 shots
(one per ~8 s, scaled from the 48-per-6–7-minute default).

## 1. Look

- **Darkness is the default.** Frames sit mostly between `Ink Night` and `Charcoal`.
  Only one region per frame is bright: the area where the motivated light falls.
- **One motivated light per shot:** a window, the veranda opening, a bare bulb,
  a table lamp, a doorway, a match flame, the CNG headlight, a street sodium lamp,
  or the community-centre lights. The light has a physical position, and everything
  falls off from it smoothly (inverse-square-like radial falloff plus a soft cone).
- **Fog:** a low, slow atmospheric haze. It is denser in the alley, rain and night
  scenes, and almost absent in the dry, sharp confrontation scenes. A faint
  volumetric cone through the fog is allowed where the light source is a window or a
  lamp, built only from smooth gradients.
- **Characters are pure silhouettes:** solid near-black fills with a thin rim light
  (1.5–3 px at 1080p) on the edge facing the light. No faces, ever. Characters are
  seen from behind, in profile silhouette, partly cropped by frame edges or door
  frames, or as hands only.
- **Hands and objects carry the emotion:** a fist under the glass table, a finger on
  a date, a key left in a lock, a cooling tea cup, a red ribbon untied.
- **Restraint:** fewer elements, stronger light, cleaner frames. Every object in a
  frame must be needed by the story.

## 2. Palette (7 named colours)

| Name | Hex | Use |
|---|---|---|
| Ink Night | `#070A10` | Base background, silhouettes, deepest shadows |
| Charcoal | `#15181D` | Walls, furniture masses, near foreground |
| Slate Fog | `#2B3440` | Haze, far layers, night sky, cool ambient |
| Moon Steel | `#7E93A6` | Cool light: windows by day, rain, moon, rim light in cold scenes |
| Lamp Amber | `#C8913F` | **Warm accent:** lamps, sodium street lights, the dinner scene. Rare. |
| Sindoor | `#7A2420` | The red ribbon, the red wedding card, Nusrat's red Benarasi. Only those three objects. |
| Bone | `#F1EBDD` | Caption text, paper highlights (the forged letter, the voucher), the brightest light core |

Rules:
- Amber never appears in more than about 1 shot in 4. It marks false comfort (the
  hilsa dinner, Sajjad's smile), and the final street lamps at the release.
- Sindoor is never a light colour. It belongs only to the three red objects above,
  so the eye learns that red means **the evidence and the cost**.
- Rim light is Moon Steel in cool scenes and Amber only when the key light is a lamp.

## 3. Layers and parallax

Back to front:

| # | Layer | Parallax (× camera move) | Depth treatment |
|---|---|---|---|
| 1 | Far backdrop (sky, far wall, light source glow) | 0.2× | Strong haze: contrast −45 %, lifted 12 % toward Slate Fog |
| 2 | Far shapes (trees, far roofs, far crowd) | 0.2× | Haze: contrast −30 %, lifted 8 % |
| 3 | Mid architecture (walls, windows, furniture) | 0.5× | Light haze: contrast −12 % |
| 4 | Subject (characters, key objects) | 1.0× | Sharpest; rim light for separation |
| 5 | Near foreground silhouettes (grille, door jamb, chair back, foliage) | 1.6× | Darkest; soft blur σ ≈ 1.5 px at 1080p |
| 6 | Fog and particles (dust motes, rain, drifting haze) | 1.0–1.8× plus their own drift | Low opacity, gradient-only |

Layers are rendered at 118 % of the frame (2266 × 1274) to leave room for parallax
and camera moves. Layers containing gradients (backdrops, fog, light cones) are
16-bit PNG.

## 4. Finishing

- **Film grain:** animated, luminance-weighted (stronger in mid-tones, weaker in deep
  blacks), σ ≈ 1.6 % in mid-tones, plus ±0.5 LSB triangular dither before the
  8-bit conversion so dark gradients and fog do not band.
- **Vignette:** soft elliptical, −18 % at the corners in calm shots, −30 % in tension
  shots.
- **Flicker:** only where the light justifies it: the bare bulb in Habib's room
  (very slight), the match flame, lightning in the rain at night, and the colour
  lights at the wedding. Never on window daylight.
- **Banned:** blur-based glow or bloom, lens flares, chromatic aberration, light
  leaks, "cinematic" LUT filters, shake.

## 5. Setting details (only what the script needs)

- **Shafiqul's house (Rajshahi suburb, first floor):**
  - Sitting room: a glass-top table, a wall clock, the framed 2008 group photo, a
    ceiling fan, a window.
  - Veranda: a window grille, a cane chair, a mango tree outside.
  - Bedroom: a steel almirah with an inner locker, a bed.
  - Dining table under a pendant lamp.
  - Collapsible gate downstairs.
- **2008 bank cash section (flashback):** desks, a ceiling fan, a brass seal and pen on
  Rafiq's desk, a drawer, the counter grille. Rendered in colder, flatter light,
  with slightly stronger grain, so the flashback reads as memory.
- **Saheb Bazar lane:** narrow walls, tin roofs, tangled overhead wires, an open
  drain, dusk falling.
- **Habib's room:** a wooden cot (taktaposh), tin trunks, one bare bulb, a damp wall.
- **The courier office:** a counter and a receipt book, implied only.
- **The CNG ride:** a dark cabin and a passing lane, with a headlight as the only light.
- **Night rain on the veranda:** the grille and rain streaks.
- **Dawn:** a prayer mat in the window's pre-dawn light. The script makes this
  moment explicit, so it is justified. It is shown restrained, with no other
  religious imagery.
- **Lakshmipur community centre:** a marigold gate, pillars, strings of small
  colour lights, the stage, crowd silhouettes.
- **The street at dusk:** sodium lamps switching on one by one, a dusty, empty road.

## 6. Depth cues (so parallax never looks like paper cut-outs)

- Far layers get atmospheric haze: lower contrast, lifted slightly toward Slate Fog.
- Near foreground silhouettes get a slight blur (σ 1–2 px) and stay the darkest
  thing in the frame.
- The subject layer stays the sharpest, with the rim light as its separation.
- Light falloff is applied per layer: far layers receive more of the light's haze
  and near layers receive less. This is what makes the depth read even when the
  frame is static.

## 7. Characters (fixed outlines, recognisable by shape alone)

| Character | Height (head units) | Defining outline |
|---|---|---|
| **Shafiqul** (narrator, ~62) | 7.0 | Knee-length white panjabi flaring at the hem, pyjama; soft paunch; shoulders slightly rounded, head carried forward; short receding hair. A chador over the shoulders in the night scenes. |
| **Jahangir Chowdhury** (~65) | 7.8 (tallest) | Ramrod-straight spine, broad squared shoulders; pressed panjabi with a sharp hem; swept-back hair; spectacle frame visible in profile (a thin bar at the eye and a temple arm). |
| **Sajjad** (29) | 7.4 | Slim; shirt tucked into trousers (a narrow waist and a belt break); short neat hair; office bag strap across the body. |
| **Nusrat** (24) | 6.8 | Salwar-kameez with an orna draped over one shoulder and trailing behind; a long braid. At the wedding: a red Benarasi with the veil over her head, forming a soft triangle. |
| **Habib** (old, thin) | 6.4 (smallest) | Hunched, sunken chest; sleeveless vest showing thin arms; lungi with a flared hem; bald crown with a fringe of hair. |
| **Nusrat's mother** | 6.6 | Sari with the anchal over her head; a heavier, sloping posture. |
| **Crowd** | 6.6–7.4 | Generic panjabi, sari and shirt figures, never in front of a principal. |

**Rafiq** (dead) is never shown as a figure. He is the empty chair.

## 8. Motif map

1. **The bent triangle tick (the habit that is his signature).** A small, hooked
   triangle-like tick.
   - Opening: blue ink on the market ledger, harmless and lit warm.
   - The 2008 voucher: the same tick pressed into the carbon, half hidden in shadow.
   - Sajjad's trembling finger over it: cold light. The tick is the only bright mark
     in the frame.
   - The red wedding card: Shafiqul draws it in public, in full light. It is the
     confession.
   - It always sits in the lower-left corner of the paper, as in the script.
2. **The empty chair (Rafiq's absence).**
   - In the 2008 farewell photo: a small empty chair in the corner of the frame.
   - Rafiq's empty desk chair during Zuhr prayer in the flashback.
   - Shafiqul's chair at the dining table through the night: occupied, but he is
     alone.
   - The final street: no chair at all, only the empty road and an empty house ahead.
     **Lit to dark, small to total.**
3. **The red-ribboned khaki file (the hidden weight).**
   - Buried under the land deeds in the almirah, in a closed locker in darkness.
   - Untied on the bed under a single cold window.
   - Lying on the dining table beside the seal, exposed by Sajjad.
   - In his panjabi pocket at the wedding, a weight in the silhouette.
   - Handed over at the gate.
   - Finally, his hand on the empty pocket.
   - **Closed and hidden, then open, then given away, then empty.**

**The clock** is a secondary rhythm device and not a full motif: it reads 4:00 in
the opening, 9:00 when Nusrat arrives, and 4:00 again on Tuesday. It is used only
in those beats.

## 9. Opening hook (first 5–8 s)

A low, flat angle across the glass table top in near-darkness. A folded, yellowed
paper skids into frame and stops; its reflection hangs in the glass. A tall man's
hand, in silhouette, lands one index finger on it. Behind, out of focus in the
window's light, a framed photograph hangs on the wall, and in its corner an empty
chair. The clock reads four.

The question it raises: what is on that paper, and why does it frighten the
narrator?

## 10. Light mood by story beat

| Beat | Light | Temperature | Vignette | Fog |
|---|---|---|---|---|
| Calm memory (Friday morning, veranda) | Soft window daylight | Cool, with faint warm bounce | −18 % | Low |
| Guilt and confession to self (bedroom, file) | One cold window | Cold | −24 % | Low |
| Flashback 2008 | Flat overhead tube light | Cold, desaturated | −26 % | Medium |
| The lie being built (alley, Habib) | Bare bulb, dusk | Amber-dim inside, Slate outside | −24 % | Medium-high |
| False relief (dinner) | Pendant lamp | **Amber** | −16 % | Low |
| Confrontation (Jahangir) | Hard afternoon window | Cold, high contrast | −30 % | Very low |
| Panic (rain, CNG, Habib again) | Headlight or bulb, lightning | Cold | −30 % | High, plus rain |
| Exposure (Sajjad, the dining table at night) | Pendant lamp, now cold-white | Cold | −30 % | Low |
| The wedding | Colour string lights, then a hard work light | Mixed, then cold | −26 % | Low, plus dust |
| Release (the street) | Sodium lamps switching on | **Amber** single accent | −20 % | Low dust |

## 11. Never include

- Faces or facial features beyond a pure-silhouette profile outline.
- Readable text, numbers, letters, signage or calendar dates inside scenes. The
  voucher and the forged letter are blank paper with only an implied line texture.
  The tick mark is a drawn symbol, not text.
- Logos, watermarks, brand marks, and television or computer screens with content.
- Explicit violence, injury, a body, a coffin or a funeral bier. Rafiq's death is
  only the empty chair.
- Generic horror imagery: skulls, blood, jump-scare shapes, red eyes.
- Modern clutter that breaks the setting: smart-home gadgets, neon signs, cars in
  the lane.
- Religious imagery beyond what the script requires (one prayer mat at dawn, and
  the mosque mentioned in narration but never shown).

## 12. Approved at the Step 4 style test (2026-12-07)

- **Look approved** as rendered in `style_test/`: linear-light lighting, the projected
  window-grille light patch (Bangladeshi diamond grille) as the house's signature
  light, cast shadows inside the patch, rim light only on the light side, drifting
  low fog, a volumetric cone only where a window or lamp justifies it, animated
  luminance-weighted grain plus TPDF dither, vignette last.
- **Detail shots** are composed top-down (or near top-down) on the object, with the
  grille light crossing it and the hand's own shadow on the paper.
- **The empty chair** is staged facing the occupied one, with its shadow inside the
  light patch.
- **Captions: 52 px** Hind Siliguri Medium (emphasis SemiBold), Bone `#F1EBDD`,
  line-height 1.5, centred, bottom 9 %, width ≤ 76 %, soft shadow only.
- **Caption gradient rule:** the soft bottom gradient (to 40 % black) is used only
  when the 80th-percentile sRGB luminance inside the measured text box exceeds 0.22.
- **No title card** (not requested; the story opens straight on the hook). The
  sample stays in `style_test/` in case it is wanted later.
