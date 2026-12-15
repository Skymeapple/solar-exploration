# Pass 2 review: Flora and fauna (archaeobotany and zooarchaeology)

Reviewer brief: authenticity of plants and animals (c. 575 BCE, late October, golden hour).
Materials checked: `review/pass2/hanging_gardens_pass2.mp4` (sheets, 0.5 s stills, raw frames in `scratchpad/pass2/shot*`), `src/lib/planting.js`, `src/lib/vegetation.js`, `src/lib/fauna.js`, `src/lib/textures.js` (reeds), `src/main.js` l.170–197, `src/camera.js`, `tools/audio.py` (birds).
Diagnostic stills (20 views, port 8165) are in `/tmp/claude-0/s/256094680244/scratchpad/rev2_florafauna/out/`; view definitions are in `.../rev2_florafauna/views.json`. Several repeat pass-1 views (`E`=v3, `F`=d3, `G`=d5, `H`=v4, `I`=d2, `J`=v1, `K`=v2, `L`=v9, `N`=v10) so the two passes can be compared directly.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Verdict |
|---|---|---|---|
| (a) Species selection and placement | 7 | **8** | The palette is now complete and correctly zoned. The summit is a dense mountain grove of cedar, pine, cypress, juniper and oak on bare earth, with herb basins (no lawn). Olive, almond and kitchen-garden basins were added on the lower tiers. Euphrates poplar now grows in tugai clumps with tamarisk and scrub. The reeds stand on natural banks and on the bar. The one placement failure: in the s5 summit shot (37.5–48 s, fov 20) none of these trees is in frame. |
| (b) Botanical form and seasonal state | 4 | **6.5** | The date bunches are now pendant orange strand clusters, so the coconut read has gone (`F_d3_palm_side`). Fig, pomegranate, quince, almond and poplar carry autumn yellowing. The reeds are *Phragmites* panicles and the cypress is a dark spire. Remaining problems: distant riparian trees and far palms read as **bare, leafless sticks**; the quince fruit reads as **lemons**; the tamarisk is a cold teal-blue; palm trunks are smooth tan poles; the parapet vines hang in regular strands. |
| (c) Fauna selection, behaviour and form | 4 | **6** | There is a scripted egret echelon in s1 (it reads against the sky at 0.25–2 s), waders on the mud bar with a strike animation, pelicans, barn swallows, doves on the summit walk, a hoopoe, sparrows and a much better donkey. However, the pelicans are built like **upright-necked swans or decoys**, the s5 doves read as **pale pebbles**, and the hoopoe and sparrows are outside the s5 frame. |
| (d) Anachronisms and errors | 7 | **8** | Every pass-1 anachronism is fixed: no lawn, no stone pine, no collared-dove call, no ivy, no swifts. New risks are misreads of form, not wrong species: swan-like pelicans and lemon-like quinces. The bare "winter" trees on the horizon contradict the season. No buffalo, peacock, citrus or chicken was added. |
| (e) Visual believability of vegetation and wildlife | 5 | **6.5** | s4 (27.5–37.5 s) is now genuinely convincing: palms with fruit, mixed orchard and cypress spires. s1 has a believable low-water bar with birds. s5, however, shows timber, paving and brick with almost no plant life under the "planted with every kind of tree" caption. The s6 summit grove is a near-black mass, which is a known lighting issue. |

**Overall: about 7 / 10, up from 5.5.** The research choices are now largely visible on screen. What remains is mainly (1) getting plants into the s5 frame, (2) fixing the distant-foliage alpha loss, and (3) the shapes of a few animals and fruit.

---

## 2. Status of pass-1 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| C1 | Waders buried in the quay | **Fixed** | `makeMudbar()` and `mudbarPoint()`. There are 12 waders on the bar's east edge plus 4 on the silt shelves. Visible as white birds at s1 1–6 s (`f0006` right edge, `f0096`). `A_waders` shows them standing on mud with reflections. |
| C2 | Date bunches read as coconuts | **Fixed** | `dateBunch()` has an orange stalk arching out and drooping, with an amber and orange strand cluster; there are 8–10 bunches per palm, or a "few" variant. `F_d3_palm_side` reads unmistakably as a date palm in fruit. Minor point: the clusters are thin tassels rather than heavy masses (see N6). |
| M1 | Cedar bare stick-branches | **Fixed** (code); **partly** (legibility) | No scaffold on conifers (`nb = conifer ? 0 : 5`), 750 cards, `plates: 0.8`. No sticks are visible in `G` or `I`. The tabular, layered cedar silhouette still cannot be picked out from the other dark conifers in `I_d2_summit_above` or in s6. |
| M2 | Cypress lathe core shows | **Fixed** | `core: 0.45`, core colour (0.012, 0.026, 0.014), `transl 0`. The cypresses read as dark spires in s4 (`shot3 f0144`) and s6 (`shot5 f0156`). |
| M3 | Summit is a mown lawn | **Fixed in the garden; not fixed in the shot** | The lawn has gone: earth, basin ridges, hedges, a juniper and cypress inner row at \|z\| 7–9 and cedar and pine at \|z\| 12–14 (`planting.js` summit block). But the s5 lens (fov 20, `camera.js`) covers only about ±4–6 m at x 22–29. Every summit tree sits at \|z\| ≥ 6.5, so `R_film42` shows only a pergola, paving and brick. |
| M4 | Poplar as dark oak avenue | **Fixed** | Hue [132,142,112], `irregular`, multi-stem, tilt, 30% and 10% gold tints, tugai clumps (`L_v9_countryside`, a good result). |
| M5 | Reeds read as cattails, set against the quay | **Fixed** | `reedTexture` panicles, banks only. Minor: `transl 0.7` turns the reed beds rust-orange in backlight, and the stands come out as alternating pale and rust stripes (`B_pelicans`, s1 0.25–2 s). |
| M6 | Tamarisk dull mauve | **Partly fixed** | The code has [122,140,126] with a pink bloom card set. On screen the bar tamarisks read **teal-blue/near-black** (`crop_bar_fg`, s1 0.25–2 s; `D_barplants`), and the pink plumes are not legible at any distance used in the film. |
| M7 | Monotone summer green | **Fixed** | Per-species `autumn` tints and spread hues. `J`, `K` and s4 show yellowing fig, pomegranate and almond, and the vines have red and yellow leaves. |
| M8 | Fauna invisible | **Partly fixed** | Egret echelon: visible in s1 (`crop_horizon`, `C_egretline`). Waders: visible. Doves: 14 perched on the s5 walk, but they read as white lumps (see N3). Hoopoe at (22.2, 6.4): **out of frame**. Sparrows at \|z\| 5.7–6.4: **out of frame**. |
| m1 | Palm frond dark and fern-like | **Fixed** | Fronds are glaucous grey-green and stiff, and dry fronds appear only on LOD palms. |
| m2 | Smooth trunk | **Partly fixed** | A normal map and a 0x7a6448 boot were added, but at film distances the trunks still read as smooth, uniform tan-orange poles (`F`, `Q_swallows`, `M_donkey`). |
| m3 | Stone pine | **Fixed** | Irregular Aleppo/Calabrian form. |
| m4 | Common swift in late October | **Fixed** | Barn swallows hawk over the river and promenade, low. |
| m5 | Wader specification | **Fixed** | Great egret, little egret (black bill) and grey heron (k 1.0, eye-stripe, crest) with a strike animation. |
| m6 | Toy donkey | **Mostly fixed** | Grey-dun colour, dorsal stripe and shoulder cross, muzzle, mane, hooves, tail (`M_donkey`). The legs are still stiff and splayed, and the head is a box. Acceptable at the distance it is seen. |
| m7 | Ivy-like drapes | **Partly fixed** | Grape and caper variants with autumn colour (`N_v10_vines`). They still hang as evenly spaced, equal-width vertical strands with blunt ends ("curtain tassels"), not as sprawling, branching vine. |
| m8 | Fruit too small | **Fixed** (size); **new issue** for quince (N2) | — |
| m9 | Missing species | **Fixed** | Olive, juniper, oak, almond, herb and vegetable basins. |
| m10 | Wind | **Partly fixed** | Frond flutter is 0.08. There is still no mean directional (Shamal) bend in `materials.js` l.113–116. |
| m11 | Audio | **Mostly fixed** | Laughing dove replaces the collared dove, and there is a hoopoe, heron, egret, sparrow and swallow. There is still no distant donkey bray (s3 and s4). |
| m12 | Cheap extra fauna | **Partly fixed** | Hoopoe, sparrows and pelicans were added. Kingfisher, pygmy cormorant, fish rises, flocks of sheep and goats, and dog are not. |

---

## 3. New findings

**N1. MAJOR: the s5 summit shot (37.5–48 s) contains almost no vegetation, under the caption "planted with every kind of tree".**
- Evidence: `R_film42` and the s5 sheet. The frame holds the pergola posts, paving, the pavilion wall and the royal party. Trees show only as dark slivers at the left and right edges.
- Cause 1, the lens: the camera runs from x 12.5 to 16.5, fov 20–21, so the half-width visible at x 26 is only about 5 m.
- Cause 2, the planting is just outside that: the pomegranate standards are at \|z\| 6.6, the cypress pair at (x1 − 1, ±6.5), the hedges at \|z\| 6.15 and 7.6, and the hoopoe and sparrows at \|z\| ≥ 5.7.
- Cause 3, the arbour is nearly bare: the summit arbour (`pergolaVines`, `open` branch, density `1.1` with a sine gap mask) shows bare beams and a few grape bunches. A late-October grape arbour is still in full, yellowing leaf.
- Fix (in `planting.js`, summit block, without changing the camera):
  - Bring the framing plants inboard: cypress pair `z: sg*6.5` → `sg*4.9`; pomegranate standards `z: sg*6.6` → `sg*4.6` at x = 21.5, 25 and 28.5 (three per side, `s: 0.55`).
  - Plant these in **terracotta tubs** on the walk edge: a `CylinderGeometry(0.45, 0.35, 0.6)` with colour 0xa8643a. Tree pits along walks are well attested in Neo-Assyrian and Achaemenid gardens.
  - Hedge line `z: sg*6.15` → `sg*5.3`.
- Fix (in `vegetation.js` `pergolaVines`): set the `open` density `1.1` → `2.4`, and change the gap mask threshold from `0.35 && r()<0.8` to `0.6 && r()<0.6`. Give the grape leaves a 35% autumn yellow card mix (`yellow: 0.12` → `0.35`). The light can stay dappled.
- Move the hoopoe to (24.5, walkY, −2.6) and three sparrows to \|z\| 3–4.5 on the walk, so they actually appear in the lens.
- Re-check `R_film42`-style stills at 39, 42 and 46 s.

**N2. MAJOR (anachronism by misreading): the quince fruit reads as lemons.** (`J_v1_tier0`; s4 27.5–31 s, lower tier.)
- Small, smooth, bright lemon-yellow ovals (`col '#cfa92c'`, `hi '#f4e48c'`) on a rounded glossy tree give the classic citrus-orchard image. Citrus is the dossier's first forbidden plant.
- Ripe *Cydonia* fruit is larger, lumpy and pear-shaped, deep golden-ochre and slightly downy, and it hangs singly on short stalks among broad, grey-backed leaves.
- Fix, in `SPECIES.quince.tex.fruit`: `{ n: 3, r: 13, col: '#b98a22', hi: '#dcc060', rim: '#7a5a12', pear: true }`.
- In the fruit drawer, make the pear stronger: draw a second, smaller ellipse offset up by `r*0.7` for the neck, and a 2 px dark calyx dot at the bottom.
- Quince leaf hue `[96,118,74]` → `[104,122,88]` with a pale underside (add `under: [150,160,140]` if the leaf painter supports it).

**N3. MAJOR: the s5 doves read as white pebbles.** (`R_film42` bottom-left, `P_s5wide`, `O_hoopoe`.)
- The pecking doves use `wingsOff` and `shape [1.2, 1.35, 0.85]`, a single-colour ellipsoid. With s5 exposure at 1.35 and low sun, laughing dove 0x9e806c clips to near-white. They have no head, tail or wing contrast.
- Fix, in `birdGeo('dove')` and `flock()`:
  - Add a slate-grey tail block (0x4a4c54) and dark primaries (0x3a3a40) as a separate vertex colour on the wings.
  - Lower the laughing-dove albedo to 0x7e624e and 0x86684f, and rock dove to 0x5e626c.
  - For rock doves, add two black wing-bar boxes.
  - Give perched doves `shape [1, 1.1, 1]` with the head sphere 1.3×, so the head and neck read clearly.
  - Put 4 of the 14 perch points at \|z\| < 2 between x 22 and 28 (the party disturbs them at 40–45 s, which is good behaviour).

**N4. MAJOR: distant trees read as bare, dead "winter" trees.** (s1 0–2 s, left and right horizon, `crop_horizon`; `M_donkey` and `T_westbank` background; s2 wides.)
- The alpha-tested leaf cards lose coverage in the lower mip levels, so the far poplars, tamarisks and LOD palms keep their trunks but lose their crowns. Row after row of leafless sticks on both banks says "January", not irrigated October.
- Fix, in `textures.js`, for every card texture used by `leafMat`, `palmFrondTexture` and `reedTexture`. Use either of these:
  - Generate mipmaps manually with alpha-coverage preservation: per mip level, scale alpha by `(target coverage)/(level coverage)`, where target coverage is measured at mip 0 with alphaTest 0.3.
  - Or, more cheaply, set `alphaTest` 0.3 → 0.12 for the `lod: 1` palms and add a second far-LOD crown for countryside trees: one `IcosahedronGeometry(R*0.8, 1)` blob per instance in the species' mean colour, faded in beyond 250 m.
- At the same time, lift the trunk/crown ratio for far instances: `palmFar` `s 0.7+0.4r` with the crown scaled 1.3×.

**N5. MINOR: pelicans are built like swans or decoys.** (`B_pelicans`; specks in s1 at about 3–6 s.)
- The neck is an upright 0.45 m cylinder with a small head on top, and there is a black slab on the back.
- A resting great white pelican carries its head drawn back onto the shoulders, neck folded in an S. The huge pink-yellow bill (about 40 cm) lies forward-down along the breast. The black primaries show only as a narrow dark edge along the rear flanks.
- Fix, in `pelicans()`:
  - `neck` length 0.45 → 0.22, `position (0, 0.32, 0.30)`, `rotation.x = +0.5` (leaning back).
  - `head` at (0, 0.46, 0.22).
  - `bill` `ConeGeometry(0.05, 0.5, 6)` with colour 0xe8b070, `position (0, 0.36, 0.48)`, `rotation.x = Math.PI/2 + 0.35`.
  - Add a pouch: `SphereGeometry(0.06).scale(1, 0.8, 3.2)` in 0xe09a50, under the bill.
  - Replace `prim` with two `BoxGeometry(0.04, 0.06, 0.45)` boxes at x = ±0.28, y 0.14, z −0.35.
  - Body colour 0xf4e8e0 (a faint pink flush is right for autumn adults).

**N6. MINOR: the date clusters are thin tassels.** (`F_d3_palm_side`, `E`.) At garden distances they read as orange streamers, with not enough fruit mass.
- In `dateBunch`, double the inner-mass ellipsoid (the "inner mass so the bunch reads solid" part) to about 0.32 × 0.55 m, and push the strand count up by about 50%.
- Make 30% of bunches the deep amber-brown tamr colour (0x6e3014 is in pass 1's list but not in `DATE_COLS`; add it).

**N7. MINOR: the tamarisk and the bar read cold.** (s1 0.25–2 s.)
- The tamarisk on the bar is teal or near-black. Raise its base `col` to `[142,152,132]`, `transl` 0.35 → 0.2, and add `tint: [1.1, 1.05, 0.95]` to the bar instances (`planting.js` mud-bar block).
- The reed `transl 0.7` → 0.35 stops the rust-orange striping in backlight.
- Not strictly flora: the bar surface is a smooth slate grey-green "asphalt". Euphrates low-water silt is grey-buff, roughly 0x8a7c62 when dry and 0x5e5444 at the wet margin.

**N8. MINOR: the parapet vines are too regular.** (`N_v10_vines`; s4 28–37 s.) Equal-width strands sit 2.1 m apart, each a straight vertical strip.
- In `planting.js`, jitter the spacing (`z += 1.4 + R()*1.6`) and the lean (`ry ± 0.25`).
- In `vineTexture`, branch 30% of strands into a Y and taper the tips. Let caper hang as short (0.6–1.2 m), rounded clumps (`len` 0.6 + R()*0.6 for `kind==='caper'`), not as long strands.

**N9. MINOR: the countryside date groves are sparse single trees on bare sand.** (`L_v9_countryside`.)
- Babylonian *gišimmaru* orchards were dense: about 7–9 m spacing, with an understorey of pomegranate, vegetables and barley stubble.
- The grove mask (`grove < 0.2`) spreads 2,600 palms very thinly. Increase to about 6,000, sampled on a jittered 8 m grid inside the mask, and give the orchard floor patches of `shrub` with tint `[0.9, 0.95, 0.7]`.
- Not my lane: irrigation ditches and field strips would sell it.

---

## 4. Top 6 fixes (priority order)

1. **N1. Put plants in the s5 frame.** Move the cypress pair to \|z\| 4.9 and the pomegranate standards (in terracotta tubs) to \|z\| 4.6 at x 21.5, 25 and 28.5. Move the hedge to \|z\| 5.3. Thicken the summit arbour leaves in `pergolaVines` (`open` density 1.1 → 2.4, `yellow` 0.35). Move the hoopoe to (24.5, walkY, −2.6) and 3 sparrows to \|z\| 3–4.5.
2. **N4. Stop distant foliage disappearing.** Use alpha-coverage-preserving mipmaps for the card textures in `textures.js`, or `alphaTest` 0.12 plus a far-LOD crown blob beyond 250 m, so the horizon tugai and palm groves have crowns, not bare sticks.
3. **N2. De-citrus the quince.** Fruit `{n: 3, r: 13, col: '#b98a22', hi: '#dcc060'}` with a pear neck and calyx; greyer leaves.
4. **N3. Make the s5 doves read as doves.** Darker albedo (0x7e624e / 0x5e626c), a dark tail and primaries, wing bars on rock doves, a bigger head on perched birds, and 4 perch points at \|z\| < 2.
5. **N5. Re-shape the pelicans.** Folded S-neck leaning back, head on shoulders, a 0.5 m bill and pouch lying along the breast, black primaries as narrow flank edges.
6. **N7 + M6 + N6. Seasonal riverbank and fruit polish.** Warmer glaucous tamarisk `[142,152,132]` with `transl` 0.2; reed `transl` 0.35; buff silt bar 0x8a7c62; heavier date clusters with a 30% tamr-brown share (0x6e3014).

Known issues noted but not reviewed further: the s6 summit grove at 50–55 s is near-black, which hides the cedar, pine and juniper distinction the planting now has (lighting fix is in hand). The s5 royal party is static.
