# Pass 3 review: Flora and fauna (archaeobotany and zooarchaeology)

Reviewer brief: authenticity of plants and animals (c. 575 BCE, late October, golden hour). I looked at species choice and period plausibility, how each plant and animal reads on screen, planting design, seasonal and colour consistency, and animal behaviour.

Materials checked:
- `review/pass3/hanging_gardens_pass3.mp4`: all six contact sheets, the 0.5 s stills and the raw frames in `scratchpad/pass3/shot*`.
- The diff `f7ac98a..HEAD` of `src/lib/{planting,vegetation,fauna,textures}.js`, plus `tools/audio.py` (birds) and `review/pass3_audio_notes.md`.

Diagnostic stills (30 views, port 8265, 1600×670) are in `/tmp/claude-0/s/256094680244/scratchpad/rev3_florafauna/out/`. The view definitions are in `views.json` and `views2.json` in the same folder. Pass-2 views are repeated under the same letters (A, B, C, D, F, I, J, M, N, R) so the passes can be compared directly. Crops of raw frames are `c_s1_*.jpg` in the same folder.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Verdict |
|---|---|---|---|---|
| (a) Species selection and placement | 7 | 8 | **8.5** | The s5 lens now holds plants: pomegranate standards in terracotta tubs, a myrtle hedge and the cypress pair (`R_film42`, 37.5–48 s). The hoopoe and sparrows are on the walk inside the frame. The species list is unchanged and correct. Two things hold the score back: the countryside date groves are still sparse single palms on bare sand (`L2_countryside`), and quince dominates the s4 foreground tier (weight 0.35). |
| (b) Botanical form and seasonal state | 4 | 6.5 | **7.5** | Distant crowns no longer drop out, so the "winter sticks" on the s1 horizon (0–2 s) and on the west bank have gone. The quince is now ochre and pear-necked with felted leaves. Date bunches are heavy, with a tamr-brown share (`F_d3_palm_side`). The parapet vines fork, taper and carry gold leaves (`N_v10_vines`). The tamarisk reads grey-green rather than teal. Remaining problems: the summit arbour canopy cannot be seen in the film and has no vine stems; palm trunks are still smooth tan poles; pomegranates carry far too much fruit; and at mid distance some quince still read as round oranges (`J2_quince_close`). |
| (c) Fauna selection, behaviour and form | 4 | 6 | **7** | The pelicans now sit low with the head on the shoulders and the bill along the breast (`B2_pelicans_side`). The hoopoe is in frame at s5 (bottom left, 39–47 s). The doves are darker, and four are put up by the royal party (a dove takes off near the king at 41.75–42.25 s, which is good behaviour). However, the s5 doves now read as **tan gourds or slugs** rather than white pebbles; the hoopoe body **glows peach** and its wing barring is three blocks; the pelicans' black primaries float as detached dashes; and there is still no donkey bray. |
| (d) Anachronisms and errors | 7 | 8 | **8.5** | The "winter" horizon is fixed. The quince is no longer lemon-yellow, but some fruit still read as small oranges in warm light (J2, top left), so the citrus misread is reduced, not gone. No anachronistic species have been introduced. |
| (e) Visual believability of vegetation and wildlife | 5 | 6.5 | **7.5** | s5 is now framed by fruiting trees under the "every kind of tree" caption. The s6 summit grove is dark green, not black (`Z_film52`, 50–53 s), and palm, cypress and broadleaf can be told apart. s4 is still the strongest sequence. Weak points: the s1 mud bar still reads slate grey-green at 0–2 s, the s5 arbour roof reads as bare beams with leafless grape bunches dangling, and the s4 palms are uniform (same height, all near-vertical, regular spacing). |

**Overall: about 7.8 / 10, up from 7.** Every pass-2 major finding has been addressed in code, and most are visible in the film. What remains is mostly polish at the scale of a few pixels: the arbour, the shapes and colours of the doves and hoopoe, the fruit load and the palm trunks. The one larger gap is the countryside groves.

---

## 2. Status of pass-2 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| N1 | No vegetation in the s5 frame | **Fixed** (planting); **partly** (arbour) | There are 3+3 pomegranate standards in tubs at \|z\| 4.6–4.75, the cypress pair at \|z\| 4.9 and the hedge at \|z\| 5.3. Fruiting trees frame both sides of every s5 frame (`R_film42`, `R2_film39`, `R3_film46`). The tubs are well proportioned, and their colour 0x845238 is right for fired clay. The hoopoe is at (24.5, walkY, −2.6) and is visible. Three sparrows are on the walk. The arbour density has gone 1.1 → 2.4 and the yellow share is 0.35, so the canopy is full and autumnal when seen from below (`U_arbour_under`). However, the film lens sits under the letterbox top, so on screen only the bare beams and leafless purple bunches show (42.25 s, top of frame). See NF1. |
| N2 | Quince reads as lemons | **Mostly fixed** | `#b98a22` ochre, r 13, pear neck, calyx and `under` grey leaf backs. At s4 distance (27.5–31 s) the fruit now reads as golden pome fruit. In close or warm-lit views some fruit is still round and orange (`J2_quince_close` top left). See NF4. |
| N3 | s5 doves read as white pebbles | **Partly fixed** | The darker albedo, slate tail with dark band, dark wing tips, bill, `shape [1, 1.1, 1]`, and 4 perch points at \|z\| < 2 put up by the party are all in. The clipping has gone, but under the s5 sun cheat (exposure 1.12, sun az 268) the warm key turns 0x7e624e a saturated tan-orange. With the pecking pitch (−0.22 base) the head is down, so the birds read as gourds or slugs (`R_film42` bottom; `O_walkbirds`). See NF2. |
| N4 | Distant trees read as bare winter sticks | **Fixed** | Castaño coverage-preserving mips (`coverageMips`) on all leaf, needle, frond, reed and vine cards. The s1 far banks now read as a continuous green tugai line (`c_s1_left.jpg`, 0.75 s). The west-bank poplars and tamarisks have crowns (`M2_donkey` background, `T_westbank`), and the far LOD palms keep their fronds (`C_egretline`). |
| N5 | Pelicans built like swans or decoys | **Mostly fixed** | Low bulky body, folded-wing back, head on the shoulders, 0.5 m bill and pouch forward-down, pink-flushed white (`B2_pelicans_side` is convincing in profile). Remaining: the black primary "edges" (`BoxGeometry(0.02,0.022,0.34)` at x ±0.258) stand proud of the body and read as floating black dashes, and from behind as a painted "V" (`B_pelicans`). See NF7. In the film the pelicans are specks (s1 1–6 s), so this is low priority. |
| N6 | Date clusters are thin tassels | **Fixed** | 14 strands, a 56-date mass and a 0.16 × 0.27+ m core. `TAMR` accounts for 30%. The bunches read as heavy pendant amber-to-brown masses (`F_d3_palm_side`; s4 33–37 s). |
| N7 | Tamarisk and bar read cold | **Partly fixed** | Tamarisk `[142,152,132]`, transl 0.2 and a warm tint: it now reads grey-green and feathery (`D_barplants`), though the pink plumes are still not legible. Reed transl 0.35 has ended the rust striping, and the beds are an even buff in the film (`c_s1_bar5.jpg`, 4.6 s). In shade (`D_barplants`) the panicles turn slate blue-violet. The bar silt colours were changed, but **in the film the bar still reads dark slate grey-green** at 0.25–2 s. This is a sky-reflection or env-lighting effect on a dark albedo, not the base colour. See NF8. |
| N8 | Parapet vines too regular | **Fixed** | Jittered spacing (1.4–3.0 m), lean ±0.25, Y-forks, tapering tips, caper in 0.6–1.2 m clumps. The red leaves are now russet. `N_v10_vines` reads as sprawling grape over brick. |
| N9 | Countryside date groves sparse | **Not fixed** | `planting.js` l.178–181 is unchanged (2,600 samples under the grove mask). `L2_countryside` shows isolated palms about 30–60 m apart on bare sand. This is barely visible in the film (s2 and s6 backgrounds are city), so it is lower priority. |
| M6 | Tamarisk colour, pink plumes | **Partly fixed** | Colour fixed; plumes still invisible at film distances. |
| M1 | Cedar form legible | **Partly fixed** | The transmission fill (`transmit`, `trans 0.45`) lifts the summit conifers from black to dark green (`I_d2_summit_above`, `Z_film52`). The cedar's tabular tiers are still not distinguishable from pine and juniper at s6 range. |
| m2 | Palm trunk smooth | **Not fixed** | The trunks are still uniform tan cylinders (`F_d3_palm_side`, `M2_donkey` foreground, s4 33–37 s). See NF6. |
| m10 | Wind (Shamal bend) | **Not fixed** | There is no mean directional bend. Minor. |
| m11 | Donkey bray | **Not fixed** | `tools/audio.py` has no bray. The bird roster (sparrow, laughing dove, heron, egret, hoopoe, swallow) is good and now panned from live positions. |
| m12 | Cheap extra fauna | **Not fixed** | No kingfisher, pygmy cormorant, fish rises or flocks. Optional. |

---

## 3. New findings

**NF1. MAJOR: the s5 arbour reads as bare timber with leafless grape bunches hanging in the frame, and the vine has no stems.** (s5 37.5–48 s, top fifth of the frame; `R_film42` compared with `U_arbour_under`.)
- The leaf cards lie flat on top of the rails at y + 0.05–0.35. From the s5 lens, which is below and nearly level, they are seen edge-on and cropped by the letterbox. What does show are the dangling fruit clusters (`fruit` at `s.y − 0.05`), and leafless grapes hanging from beams look wrong.
- The `hangs` strands are placed only at `za`/`zb` (z ±3.2), outboard of the lens.
- No grape stock climbs any post, so the canopy floats. A trained arbour vine (as in the Ashurbanipal Garden Party relief) has a thick, twisted stem up each post.
- Fix (in `vegetation.js` `pergolaVines`, `open` branch):
  - Add inner hanging fringes along the beams: `for x in xa+0.45..xb-0.45 step 0.9, z in [-2.6, 2.6]` with `r() < 0.7`, `len: 0.5 + r()*0.7`, `ry: z<0 ? Math.PI : 0`. This puts leafy curtain tips about 0.6–1.2 m below the beams, into the visible frame.
  - Move the bunches to `s.y − 0.25` and attach each to a hang so that no bunch hangs bare. Alternatively, cut the open-arbour bunch count to `0.12` per m².
  - Add vine stocks in `architecture.js` or `pergolaVines`: for each summit post, a `TubeGeometry` helix (radius 0.07 tapering to 0.04, 1.5 turns, colour 0x4e3c2a, rough bark) from walkY to the rail top, with one `hangs` strand (`len 1.6–2.6`) down the post face.
- Check with `{"at":42}` and the `U_arbour_under` view.

**NF2. MODERATE: the s5 doves read as tan gourds or slugs.** (`R_film42` bottom; `O_walkbirds`; s5 39–47 s.)
- The warm key makes the pinkish-brown body saturated orange-tan, and the perched pecking pose keeps the head below the back.
- Fix, in `fauna.js` `makeBirds`:
  - Use a greyer laughing dove, `[0x7a6a64, 0x806e66, 0x74645e]`, and a cooler rock dove, `[0x60666f, 0x6a707a]`. The vinous pink is subtle in life, and the warm light supplies the rest.
  - Change the pecking pitch from `0.5*k*k − 0.22` to `0.55*k*k − 0.05`, so the bird is head-up between pecks.
  - Add two leg cylinders (r 0.006, 0.04 m, 0xa0504a) under the body so it stands off the paving, and lift `P0.y` by 0.03.
  - In `birdGeo('dove')`, add a darker neck/nape spot on the laughing dove, `tint [0.7,0.6,0.55]`: a 0.03 box at the front of the neck. This gives the bird a pattern point.

**NF3. MINOR: the hoopoe body glows, and the wing barring is too sparse.** (`H_hoopoe`; `R_film42` bottom left.)
- `buff 0xd09a68` under the s5 key reads as emissive peach. A hoopoe is cinnamon-pink, 0xb47a52.
- Its most diagnostic feature is the boldly zebra-barred black-and-white wing, which crosses the whole folded wing and back. Here it is three tiny blocks on each flank.
- Fix:
  - `buff` → `0xb07650`.
  - Replace the 3 × 2 bar boxes with 5 alternating bars spanning z −0.0 to −0.16, each `BoxGeometry(0.02, 0.04, 0.03)`, set so that they wrap over the back (x ±0.045, y 0.15) as well as the flanks.
  - Make the tail black with one white band (a white box at z −0.17).
  - Lengthen the bill 0.09 → 0.11 and curve it (two cones).

**NF4. MINOR (citrus risk): the quince still reads as small oranges in some lights, and dominates the s4 foreground tier.** (`J2_quince_close` top left; `J_v1_tier0`.)
- Fix in `vegetation.js` `SPECIES.quince.tex.fruit`:
  - `col '#a88420'` (olive-ochre), `hi '#d0b45a'`.
  - Add `fuzz: 'rgba(220,214,190,0.35)'`, a light grey overlay stroke drawn in the fruit painter for the downy skin.
  - Reduce `n` 3 → 2.
- In `planting.js` l.62, tier 0: quince weight `0.35` → `0.18`, fig `0.08` → `0.15` and olive `0.04` → `0.14`. Quince was a minor orchard tree; date, fig, pomegranate, apple and vine dominate the Neo-Babylonian garden lists.

**NF5. MINOR: the pomegranates are over-fruited.** (`W_tier1_mid`, `V_tub_pomeg`, `N_v10_vines` background.) Hundreds of small red dots per crown read as holly or cherry. A ripe *Punica* carries a few dozen large (8–12 cm) fruit, many already split in late October.
- Fix: in `SPECIES.pomegranate.tex.fruit`, `n: 4` → `2` and `r: 11` → `15`.
- Add `split: 0.25`: on 25% of fruit, a dark crimson wedge (`#5a0e14`) with a few `#c0303a` aril dots.

**NF6. MINOR: the s4 palms are uniform, and the trunks are still poles.** (s4 33–37 s; `F_d3_palm_side`.) All the trunks are near-vertical (`tl = 0.07`), similar in height and smooth.
- Fix in `vegetation.js` `palms()`:
  - `tl` 0.07 → 0.16, so the lean is up to about ±9°. Real grove palms lean toward the light and the open.
  - Spread `s` from `0.75 + r()*0.4` → `0.6 + r()*0.65` for the garden palms (or widen the tier `s` ranges in `planting.js` l.64–65 to `[0.55, 1.0]`).
- In `palmTrunkTexture`: draw the persistent leaf-base "boots" as a diamond lattice (rows 22 px apart, each boot a 26 × 14 px rhomb with a 3 px dark gap) instead of horizontal rings, at normalScale 2.0, and darken the lower 40% of the trunk to 0x6e5a44.

**NF7. MINOR: the pelican primaries float.** (`B_pelicans`, `B2_pelicans_side`.)
- In `pelicans()`, change the `ed` boxes to position `(sx*0.22, 0.2, −0.3)` and size `(0.03, 0.03, 0.3)` so that they are half-embedded in the `back` ellipsoid.
- Change the `tp` boxes to `(sx*0.04, 0.23, −0.46)` with `rotation.x −0.15`, so that they meet over the tail rather than sticking out behind it.
- Scale the bill from `(1,1,0.55)` → `(0.8,1,0.7)` and colour its tip 0xd07040 (the hook).

**NF8. MINOR: the s1 mud bar reads slate green.** (0.25–2 s, `c_s1_left.jpg`, `D_barplants`.)
- The base colours are now buff, but the bar surface takes on the blue-green sky and water ambience.
- Fix: on the mud-bar material in `makeMudbar()`, set `envMapIntensity 0.35` (set `userData.envExplicit` as for the reeds), `roughness 0.95`, and raise `silt` 0x9e8c6c → 0xa8946e.
- Reeds in shade: add a minimum warm floor in `reeds()`, either `color (0.98, 0.94, 0.88)` or `transmit(m, 0.2)`, so the panicles do not go slate violet.

**NF9. MINOR: the countryside palm groves are still sparse (pass-2 N9).**
- In `planting.js` l.178–181, sample a jittered 8 m grid inside the `grove > 0.2` mask (for `x` step 8, `z` step 8, `if R() < 0.85`), capped at about 7,000 LOD palms.
- Scatter `shrub` (tint `[0.9,0.95,0.7]`) at 1 per 3 palms under the canopy.
- At the s2 and s6 distances this would put the green orchard belt of the dossier around the city.

---

## 4. Top 6 fixes (priority order)

1. **NF1. Make the s5 arbour read as a living vine.** In `pergolaVines`, add inner leafy hangs at z ±2.6 (len 0.5–1.2, step 0.9, p 0.7). Attach every bunch to a hang, or cut the open-arbour bunches to 0.12/m². Add a twisted grape stock (r 0.07 → 0.04, 0x4e3c2a) up each summit post, with a leafy strand down it.
2. **NF2 + NF3. Fix the shapes and colours of the s5 doves and hoopoe.**
   - Doves: greyer laughing dove 0x7a6a64, rock dove 0x60666f; head-up pecking pitch `0.55k² − 0.05`; legs; a neck patch.
   - Hoopoe: body 0xb07650; five zebra bars across the back and wings; black tail with a white band; a longer curved bill.
3. **NF4 + NF5. Fix the fruit loads.**
   - Quince: `#a88420`, n 2, with a downy overlay. Tier-0 weights: quince 0.18, fig 0.15, olive 0.14.
   - Pomegranate: n 2, r 15, with a 25% share of split fruit.
4. **NF6 + m2. Make the palms look natural.** Lean `tl` 0.16; scale spread 0.6–1.25; a diamond leaf-base boot lattice in `palmTrunkTexture` at normalScale 2.0, with the lower trunk darkened.
5. **NF8 + N7. Warm the s1 riverbank.** Mud-bar `envMapIntensity` 0.35, silt 0xa8946e; a warm floor on the reed colour; make the tamarisk bloom cards legible (`bloom.card` 0.6 → 1.0, `frac` 0.4 → 0.6, colour `[236,170,190]`).
6. **NF9 + NF7 + m11. Background and polish.** Countryside groves on a jittered 8 m grid inside the mask (about 7,000 palms with shrub understorey); embed the pelican primaries (x ±0.22, half inside the back); add one distant donkey bray (s4, about 31 s, −30 dBFS, low-passed at 3 kHz, panned left toward the promenade).

Outside my lane, noted only: the audio notes' bird-pan table still lists the hoopoe at (22.2, 6.4). The source now places it at (24.5, −2.6), and `fauna_dump.mjs` should follow it, but someone should confirm that `build/score.wav` was rendered after `b90e981`.
