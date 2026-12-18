# nature review — round r5

Method: I looked at all eight r5 contact sheets and opened full-size stills, with crops enlarged ×2–5, wherever flora or fauna matter: 01 s1/s2; 02 s1/s2/s5/s6; 03 s1/s2; 04 s1/s2; 05 s1/s2/s5; 06 s1/s2/s4/s7; 07 s1/s2; 08 s2/s4/s5/s7. I checked each r5 claim in the notes against the scene source and `lib/wonders.py`: `_LOBE_PROFILE`, the `core_ao` default for lobed crowns, the gull species dict, `make_flock`/`graze`, `_grove_floor`, `BULL_SPEC` and `DRAGON_SPEC`. Each r4 item is marked FIXED, PARTLY or NOT from what is on screen. The best results this round are the 06 pines, the 05 mid-distance trees, the 01 ibis and the 02 vine. The worst remaining problem is new: the smooth core of the lobed crown now reads as a mossy boulder in close-ups (cross-cutting item 1).

## 01 Great Pyramid — score 8/10
r4 status:
- Ibis: **FIXED**. `shot01_0096` shows white birds with black heads and necks.
- Far-bank sycomores: **FIXED**. In `shot01_0177` they are flatter and darker with ragged tops. A few at the right still read as domes, but that is acceptable at 1 km.
- Grove floor: **NOT visible**. `_grove_floor()` exists, but the floor in `shot02_0020` still reads as clean, even, pinkish dune sand.
- [minor] `shot02_0020`, lower half (y 260–402): the floor shows no silt or litter patches at all. The 1.7 m litter noise averages out at this distance, and the camera may be standing in the 0.75–1.0 fade ring of the mask. FIX:
  - Move the mask centre onto the shot-2 crane start, or enlarge `radii` to (170, 140).
  - Change the litter noise scale to 5 m with a hard ramp (0.45→0.55), so patches read as 2–4 m blotches.
  - Scatter 300 instanced fallen palm fronds and 600 leaf-litter cards (`#6E5A3A`) under the crowns, within 1.2·R of each trunk.
- [minor] `shot02_0221`: from above, the harbour grove the crane rose through looks like 15 isolated trees standing in water. That does not match the dense grove of 0020. FIX: extend the date and doum blocks 60 m along the mound edge that is visible at the end of the crane, at 7 m spacing.

## 02 Hanging Gardens — score 7/10
r4 status:
- Terrace topiary: **PARTLY**. The pomegranates and the fig now merge. The cypress cards are fine.
- Vine leaves: **FIXED**. `shot06_0011` has a 5-lobed outline, a sinus and tendrils silhouetted against the sky.
- Quay reeds: **PARTLY**.
- City palms: **FIXED** (they now read as courtyard groves in `shot01_0199`).
- [major] `shot05_0096/0177`, right of the path (x 600–700, y 180–260): there is still a shrub made of 8–10 stacked, smooth, pale-green balls. Below and right of it are low fronds with large triangular leaflets, 15–25 cm long, that read as a cycad or a tree fern. Both look alien to a Mesopotamian garden. FIX:
  - Find the shrub by ray probe (probably myrtle or oleander, now `crown='lobed'`) and run it through `bed_herb()`-style outliers: 30 % of the cards pushed 2–3 card-lengths out, and core displacement 0.15 m.
  - The fronds are presumably the date-palm offshoots. Use the normal `_frond` with leaflets 0.35×0.03 m, 40 pairs, and droop 0.5, so they read as feathery palm fronds.
- [minor] `shot05_0177`, left (x 130–230, y 90–300): a bare, smooth, two-pronged limb with no foliage sticks up through the crowns and reads as a dead stake. FIX: on that fig template, either end each scaffold limb inside a lobe (limb length ≤ 0.85 × the distance to the lobe centre) or put a 0.4 m card cluster on each limb tip.
- [minor] `shot05_0177`, left edge: the fig leaves near the lens render as pale, crumpled polygons with no lobe outline. FIX: cards within 4 m of the shot-5 path use the `vitis_outline`-style fig outline (3–5 deep lobes), at 0.14 m.
- [minor] `shot02_0084`: the quay reed clump is still one block. Its upper two-thirds reads as mauve-brown, and the "continuous fringe" is not visible. FIX:
  - Plume height ≤ 0.35 m on a 2.5 m culm.
  - Plume alpha 0.6 (as in 04).
  - Check that the fringe instances lie on the visible ledge foot (y −90 → +40, at x of the quay face −0.8 m); the camera currently sees only the corner clump.
- [minor] `shot06_0011`: the vine lobes are acuminate and very deeply cut, which reads as *Acer* (maple). FIX: lobe tips get 0.15 rounding, the side sinuses go to 0.25 R (from 0.35), and the teeth become broad and blunt.

## 03 Statue of Zeus — score 7/10
r4 status:
- Hero planes: **PARTLY**. They now look different, but they are still wrong.
- Vineyards: **PARTLY**. They are green on brown soil, but still a regular dot grid.
- Sheep: **FIXED** (present, a few pixels as asked).
- White-poplar silvering: **NOT** checked or visible.
- [major] `shot02_0018/0108`, left and right edges: the plane crowns are solid, smooth, olive-coloured lobe shells. They show contour-line shading, and sparse *Platanus* leaf cards are stuck flat on the surface, with a few flying loose. At this range they read as mossy boulders or a hedge sculpture with leaves glued on. Cause: `make_tree` sets `core_ao = 0.0 if lobed`, so the core is lit as brightly as the leaves, and the card density cannot hide it at 3–10 m. FIX (cross-cutting item 1). For these two hero trees also:
  - `card_density` 3.0 and `leaf_size` 0.16 m.
  - `max_cards` 30000.
  - Shrink the core lobes to 0.7× the card-shell radius, so no core surface is within 0.1 m of the skin.
- [minor] `shot01_0177`, foreground left and right: the vineyards are green dots on a visibly regular grid, so they still read as a polka-dot cloth. FIX:
  - Plant in rows: 1.2 m within a row and 2.2 m between rows, oriented per block.
  - Jitter only along the row (±0.25 m).
  - Mix bush size 0.6–1.3 m.
  - Add an inter-row tilled stripe (`#8E7A52` against `#9A8659`), so the eye reads rows rather than dots.
- [minor] `shot01`: the Elis hills beyond the river are still sand-coloured. FIX: apply the straw base `#B9A46A` beyond 600 m, with darker maquis patches `#6A6A3E` at 25 % coverage.

## 04 Temple of Artemis — score 7.5/10
r4 status:
- Planes and poplars: **FIXED**. They now fork lower, and the crowns merge.
- Reed-bed colour: **FIXED** (`shot01_0016` reads mostly green).
- Reed panicles: **PARTLY**. They are translucent, but still single cards.
- Orchard regularity: **PARTLY**.
- [minor] `shot02_0014/0084`: the panicles are now translucent mauve "moths". They float detached from the culms and are spread through the whole height of the bed. FIX:
  - Toolkit `make_reeds`: 10–14 alpha fronds per panicle (cross-cutting item 3).
  - Meanwhile, confine plumes to the top 12 % of the culms that reach the canopy top. No plume should sit below 0.8·H.
- [minor] `shot01_0177`: the mid-ground still reads as an East African savanna. Single trees with pale bare trunks stand about 25 m apart on open grass, and the new willows are not visible. FIX:
  - Raise the clump fraction to 50 % (2–5 trees within 4 m).
  - Put the willow clumps on the margins of the two pools in this frame.
  - Darken the poplar bark below the crown to `#8C8A80`.
- [minor] `shot01_0177`: the two pools are clean pale ellipses with no margin vegetation. FIX: a 1.5–3 m ring of `make_reeds` (leaf-only) and rush tufts around each pool, broken over 30 % of its perimeter.
- [minor] `shot02_0084`, behind the north stoa: the stone pine is stacked flat green pads (cross-cutting item 4).

## 05 Mausoleum — score 7.5/10
r4 status:
- Mid-distance eggs: **FIXED**. `shot05_0084` shows leafy small trees and real cypresses.
- Hill clumping: **FIXED** (`shot01_0177`).
- City ground: **NOT**.
- [major] `shot02_0018–0199`: the goat herd is now 3–6 m from the lens, and at that size the toolkit goats read as cardboard toys. The bodies are box-section with uniform flat colour, the legs are straight sticks with no hock angle, and there is no coat texture or beard. In all three frames every head is up, so nobody is browsing. FIX (toolkit `make_goat`):
  - Hock bend 35° on the hind legs.
  - Barrel taper and a belly sag of 0.04·H.
  - A coat bump (noise 0.02 m), with 20 % lighter flanks on the black coats.
  - A 6 cm beard on the females and bucks.
  - Set `graze_frac` 0.8 and stagger the `graze` phases, so at least 5 of 8 heads are down in any frame.
  - Or, cheaper: move the herd back to 12–18 m, where r4 had it reading well.
- [minor] `shot02` and `shot01`: the verge and the open city ground are bright white dune sand with ripples, which reads as the Sahara rather than Caria. FIX: trampled earth `#A08A68` at 70 % inside the city polygon and along the verge, plus a 20 % dry-grass tint `#B4A060` in a 6 m noise.
- [minor] `shot02_0108`, left: the stone pines are flat pads on bare trunks, which looks like bonsai (cross-cutting item 4).

## 06 Colossus of Rhodes — score 7/10
r4 status:
- Hero pines: **FIXED**. `shot04_0243` shows merged, flat-topped crowns of *P. brutia*.
- Coda trees: **FIXED**. They use one leaf colour, and none is lit yellow.
- Acropolis lattice: **NOT**.
- Gull underwing: **NOT**.
- [major] `shot02_0014–0155`: the band of hill trees behind the statue, which fills about 15 % of the frame for 7 s, is still an evenly spaced lattice of round grey-green balls, like polka dots or an olive nursery. It is the backdrop of a hero shot. FIX:
  - Replace the scatter with Poisson-disc plus cluster placement: `cluster_sigma` 15, 40 % empty gaps, crown size ×0.6–1.6.
  - Use `far_lod` pine templates with `crown_flat` 0.5 and the `_rough_far_crown` 0.3·R displacement from 05.
  - Add 30 % maquis patches (`#6A6A3E`) between the trees, so the ground is not bare tan.
- [minor] `shot01_0096`: the gulls' underwings are still dark, and their broad, short wings make them read as pigeons. The toolkit gull uses one wing colour (`#9EA4AA`) on both faces. FIX: in the gull wing material, mix by `Geometry.Backfacing` or normal-z, with underside `#EEEEEA` and upperside `#9EA4AA`. Make the wing narrower: `root` 0.13, `tip` 0.03, `sweep` 0.18.

## 07 Lighthouse of Alexandria — score 7.5/10
r4 status:
- Skyline palms: **FIXED** (clumped, with no row).
- City parks: **PARTLY**. A few darker patches show in `shot02_0120`, but the city is still a uniform white grain.
- [minor] `shot02_0020–0221`: the parks still do not read. FIX: at this distance only colour mass reads, not height. Give each park a ground tint (`#5E6A34`, irrigated grass) under the palms, and double the sycomores to 8 per park with 14 m crowns. The Paneion grove and the Brucheion parks should each show as a 60–120 px green blot.
- [minor] `shot01_0108`: the two shrubs on the island are smooth domed cushions, and the palm trunks are a saturated orange-brown. FIX:
  - Make the shrubs *Tamarix* sprays (the `tamarisk` kind, 2.5–3.5 m) or give them a 0.15 m displacement.
  - Change the palm trunk to `#6E5A44` (as in 01).

## 08 Walls of Babylon — score 7/10
r4 status:
- Mušḫuššu: **PARTLY**. The head is now long and serpent-like with a forked tongue, and the hind talons read.
- Moat reeds: **PARTLY**. Three thin clumps are visible in `shot07_0108`, and the grey twigs are gone.
- Egret wing: **NOT**.
- [major] `shot05_0014/0084`: the forelegs are still straight columns. There is no readable elbow, and the paws are small rounded blobs. The torso is an even tube, and the tail ends in a loop rather than a scorpion sting. In profile it still reads as a long-necked dog or llama. FIX (`DRAGON_SPEC`):
  - Upper arm angled back 25°, with a visible elbow point protruding 0.04.
  - Forearm forward 12°.
  - Paw 1.8× wrist width, with three toe lobes resting flat.
  - Chest depth ×1.35, belly line rising to ×0.8 at the loins.
  - Tail tip: replace the curl with a hooked sting segment (a 0.08 cone, bent 70°).
- [major] `shot04_0120/0221`: the gate aurochs (yellow) read as hyenas or dogs. They have lowered heads, slim bodies, long thin legs and horns that cannot be seen at this distance. The white mušḫuššu beside them read as greyhounds. On the gate the rimu stride with the head level and the horn clearly visible against the blue. FIX (`BULL_SPEC`):
  - Head raised to level.
  - Horn ×1.6 in length and thickness, tinted bright `#3FA08A` for contrast.
  - Neck and shoulder depth ×1.3.
  - Legs 15 % shorter and 20 % thicker.
  - A tail tuft hanging to the hock.
- [minor] `shot07_0108`: the moat reeds show as three sparse tufts, not a bed. FIX: double the density along the visible bank (x 120–500 px). Use culm height 2–2.5 m and clump radius 1.2 m, and run them continuously at 1.5 m spacing with 25 % gaps.
- [minor] `shot02_0199`: the right egret still shows a brown, blotchy wing. The notes call it a single-sided wing seen from behind in shadow. FIX: make the egret wing mesh double-sided (solidify 0.004 m) and give the wing emission 0.4 on both faces.

## Cross-cutting issues (toolkit-level)
1. **The lobed crown's core is visible** (03 hero planes, 02 shrubs). `make_tree` sets `core_ao = 0.0` for `crown='lobed'`, so the smooth core shell is lit like the leaves and shows as a contour-shaded boulder between sparse cards. FIX:
   - Default `core_ao` 0.9 for lobed crowns, and darken the core albedo to 0.45× the leaf colour.
   - Shrink the core to 0.7 of the card-skin radius.
   - Add a "near" profile (`card_density` ≥ 2.5) automatically for templates used within 15 m of any shot camera.
2. **Regular far scatter** (06 acropolis, 03 vineyards, 04 mid-ground). Lattice-like spacing is the most visible artificial pattern left. FIX: a shared `scatter(..., mode='poisson_cluster', sigma, gap_frac)` helper with a minimum 40 % size jitter. Ban plain jittered grids for anything wider than 50 px on screen.
3. **Reed panicles** (`make_reeds`): still single cards (02, 04). FIX: 10–14 alpha fronds, 25–35 cm long, drooping to one side. Plumes only on culms in the top 20 % of the height.
4. **`stone_pine` pads** (04 shot 2, 05 shot 2): stacked flat pads on bare limbs. FIX: merge the pads into one umbrella dome (pad radius 0.35·R, 6–9 pads overlapping 40 %, vertical thickness 0.3·R) with outlier cards, as done for `pine` in pass 5.
5. **Close-up quadrupeds and birds**: goats and gulls were designed for a 5–20 px read. FIX: add a near-LOD (hock angles, coat bump, two-tone wings) for any animal within 10 m of a shot camera. The flock legibility warning (under 6 px wingspan) is still missing too.

## Scores
| Film | r4 | r5 |
|---|---|---|
| 01 Great Pyramid | 7.5 | 8 |
| 02 Hanging Gardens | 6.5 | 7 |
| 03 Statue of Zeus | 6.5 | 7 |
| 04 Temple of Artemis | 7 | 7.5 |
| 05 Mausoleum | 7 | 7.5 |
| 06 Colossus of Rhodes | 6.5 | 7 |
| 07 Lighthouse | 7.5 | 7.5 |
| 08 Walls of Babylon | 6.5 | 7 |
| **Mean** | 6.9 | 7.3 |
