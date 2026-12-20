# nature review — round r6

Method: I looked at all eight r6 contact sheets and opened full-size stills, with crops enlarged 2–5×, wherever flora or fauna matter: 01 s1 (ibis, ducks), s2; 02 s2, s3, s5 (all three frames), s6; 03 s1, s2; 04 s1, s2, s7; 05 s2; 06 s1, s2, s4, s6; 07 s1, s2, s4; 08 s2, s3, s4, s5, s6, s7. I read each scene's "Round-6 changes" section and checked the claims against the source and `lib/wonders.py`. The source checks were: the PASS 6 split cores (`TREE_CORE_SCALE`, `TREE_CORE_DARK`, `core_scale`), `scatter_clustered`, the frond panicles, the gull underwing, `LION_SPEC`, `BULL_SPEC` and `DRAGON_SPEC`. Every r5 item is marked FIXED, PARTLY or NOT from what is on screen. Pass 6 removed the worst artefacts: the mossy-boulder crowns, the polka-dot hill lattice, the hyena aurochs and the llama mušḫuššu are all gone. One [major] is left, in 02 shot 5. The other remaining issues are minors of finish: smooth relief animals, far-LOD pines and bare, uniform ground.

## 01 Great Pyramid — score 8/10
r5 status: grove floor **FIXED** (`shot02_0020` is a dark silt floor, no longer pale sand). Litter and fronds: **PARTLY**. They read only as a slight mottling, which is acceptable. Crane-top grove: **FIXED** (88 palms on the bank strip in `0221`). Ibis and ducks are still good.
- [minor] `shot02_0221`, bottom right (x 510–880, y 320–370): the new bank palms form an even-height, evenly spaced row, so they read as a plantation hedge. FIX:
  - Height jitter 0.7–1.3.
  - Group them in 3–7-palm clumps (`scatter_clustered`, gaps of 10–25 m).
  - Mix in 20 % doum palms (forked) and 4–5 sycomore domes.
- [minor] `shot02_0020`, lower half: the silt floor is now one flat, uniform brown, and the grass tufts sit at a regular ~4 m spacing. It looks like a raked clay court. FIX:
  - Cluster the tufts (60 % in patches of 5–15, the rest sparse).
  - Add a 0.3 albedo variation at 2 m and 12 m scales, with damp-dark `#4E4434` patches near the water's edge.

## 02 Hanging Gardens — score 7.5/10
r5 status:
- Stacked-ball shrub: **FIXED** (Myrtle0 is ragged now).
- Cycad fronds: **FIXED**. The offshoots read as feathery palm fronds in `shot05_0177`.
- Bare fig Y: **FIXED**.
- Vine leaf: **FIXED**. It reads as *Vitis*, not maple.
- Quay reeds: **PARTLY**. They are green with a brown plume fringe, but still one hard-edged block.
- Near-lens fig leaves: **NOT**.

Issues:
- [major] `shot05_0016/0096/0177`, top-left corner (x 0–120, y 0–210, about 12 % of the frame for the whole 7 s shot): a large, pale lime mass made of flat-shaded, angular facets 20–40 px across. It reads as crumpled paper or a cabbage, not foliage, and it sits at the brightest edge of the frame. It is the near tree, probably Fig0 or the pomegranate whose `leafify` cards are within ~3 m of the lens. FIX:
  - Find the tree by ray probe.
  - Within 5 m of the shot-5 path, use the fig outline cards at 0.14 m with smooth shading and a 0.3 random normal tilt.
  - Darken that template's leaf albedo to 0.8× and add translucency 0.25.
  - Or move the tree 2 m out of frame left.
- [minor] `shot02_0084`, quay clump: still a rectangular block with a flat top. FIX: give the clump an elliptical, ragged outline (radius noise 0.4) and a height gradient (culms 1.6 m at the edge, 2.6 m in the middle), and spill 8–12 single culms 0.5–1.5 m outside it.
- [minor] `shot03_0156/0287`: the trailing-vine and caper curtains on the terrace faces are uniform, saturated lime strips that read as turf hung on the wall. FIX:
  - Leaf colour `#5E7A3E` with ±15 % per-strand variation.
  - Break the curtain lengths to 0.4–1.0 of the tier height, with 20 % gaps.
- [minor] `shot06_0011`: the vine leaves fill the frame but are flat, single-tone polygons with no venation. FIX: add a 5-vein palmate bump (or vein mask darkening of 0.85) to the vine leaf material, and a slight cup (0.03 m) on each card.

## 03 Statue of Zeus — score 8/10
r5 status:
- Hero planes: **FIXED**. `shot02_0018/0108` show leafy crowns with palmate cards and no shell.
- Vineyards: **FIXED**. Rows are visible in `shot01_0177`.
- Elis hills: **PARTLY**. Maquis flecks are present, but the whole basin still reads as pale sand.

Issue:
- [minor] `shot01_0016–0177`: the ground inside 600 m is smooth pale beige with soft dune-like shading, so the Alpheios valley reads as semi-desert. FIX:
  - Inside 600 m: stubble/dry-grass albedo `#B49A62` with a fine 0.5 m streak noise along the field direction.
  - Field-boundary lines of shrubs and olives at 40–80 m spacing.
  - A green riparian band (`#5E6A34`, with planes and poplars) along the river course and the Kladeos.

## 04 Temple of Artemis — score 8/10
r5 status:
- Reed panicles: **FIXED**. They are feathery fronds now.
- Mid-ground clumping: **FIXED**.
- Pool margins: **FIXED** (`shot01_0177`).
- White-poplar bark: **FIXED**.
- Stone pine pads: **NOT** (toolkit, admitted in the notes).

Issues:
- [minor] `shot02_0014`: several panicles hang at y 280–340, below the surrounding culm tops, so they read as mid-stem. FIX: in the hero clump, put panicles only on culms whose top is within 0.15·H of the clump maximum.
- [minor] `shot01_0177` (Ayasoluk) and `shot02_0155` (left of the stoa): the stone pines are lollipops, a flat pad on a bare pole, scattered evenly over the hill. FIX:
  - Cross-cutting item 1.
  - Place them with `scatter_clustered` (groves of 4–10, 40 % open).
- [minor] `shot02_0155`, deer: a flat, saturated orange coat, box bodies, and four of five heads up in the same pose. FIX:
  - Fallow coat `#9A6436` with a pale belly and rows of white spots (point texture).
  - Vary the pose: 50 % grazing, one lying down.

## 05 Mausoleum — score 8/10
r5 status:
- Goats: **FIXED** (moved to 15–24 m; they read as goats, and some are browsing).
- City ground: **PARTLY**.
- Stone pines: **NOT** (toolkit).

Issue:
- [minor] `shot02_0018–0199`, bottom-left third: the avenue verge is still near-white sand, with goats under a flat-topped umbrella pine. Together these read as an African acacia savanna. FIX:
  - Verge and road albedo `#A08A68` and a dry-grass tint, extended to the avenue strip outside the town polygon.
  - Use a rounded olive or a stone pine with the cross-cutting dome for that tree.

## 06 Colossus of Rhodes — score 7.5/10
r5 status: acropolis lattice **PARTLY**. The clumps and gaps are there now, but `shot02_0014–0155` still shows each tree as a pale grey-green ball standing on bare ground. Gull underwings: **FIXED** (`shot01_0096`: narrow wings, pale undersides).
- [minor] `shot02`, hill band behind the statue (7 s, hero backdrop): the crowns are round, uniform and too light for *P. brutia*. FIX:
  - Darker `#3E4A2E`, with 30 % crown-flat irregular tops (`far_lod` with `crown_flat` 0.5, displacement 0.3·R).
  - Merge the groves into canopy masses, with crowns overlapping 20 %.
  - Raise the maquis patches to 40 % and darken them to `#5A5A36`.

## 07 Lighthouse of Alexandria — score 8/10
r5 status:
- Parks: **FIXED**. Green blots are visible in `shot02_0120`.
- Tamarisk cushions: **FIXED**.
- Palm trunks: **FIXED**.

Issue:
- [minor] `shot04_0018–0199` and `shot01`, skyline palms: on the mainland and the Heptastadion they show as thin poles with tiny crowns, which read like telegraph poles against the sunset. FIX:
  - Far palms: crown radius ×1.6 with 18–22 fronds and droop 0.6.
  - Trunk height jitter 0.6–1.2.
  - Clump them in 3–6.

## 08 Walls of Babylon — score 8/10
r5 status:
- Mušḫuššu: **FIXED**. It has an elbow, a deep chest, a sting and a lower neck.
- Aurochs: **FIXED**. They read as horned bovines in `shot04_0120`.
- Moat reeds: **FIXED** (a continuous bed in `shot07_0108`).
- Egret wing: **PARTLY**. It is lighter, but the far wings still show a grey speckle in `shot02_0199`.

Issues:
- [minor] `shot03_0018–0199`, Processional Way lions (the closest fauna in the film): the mane is a smooth hood, the mouth is a closed line, and the tail hangs down. The source has `LION_SPEC` mane texture (0.055, 0.05, **0.009**) and a mouth crease of only 0.01. The originals have rows of tufted locks, open roaring jaws and an S-tail raised over the back. FIX:
  - Lock amplitude 0.03.
  - An open jaw wedge (upper and lower lip chains 0.06 apart, with a dark `r_line` mouth interior).
  - Tail chain rising from (−0.72, 0.66) to (−1.05, 0.95), curling to a tuft at (−0.95, 1.05).
- [minor] `shot05_0014/0084`: the new forepaws are pale bulbous ovoids, like club feet. FIX: flatten the pad to 0.6× its height, and make the three toes separate lobes of r 0.025 with grooves of 0.01 between them.
- [minor] `shot04_0120/0221`: at gate distance the mušḫuššu's upturned hook tail and upright neck still suggest a dog. FIX: carry the tail straight up and back at 30°, with only the sting curled, and tilt the neck 10° further forward.
- [minor] `shot02_0199`, egret far wing: speckle. FIX: translucency 0.25 → 0, and wing roughness 0.6 with a white base `#F2F2EE` on the back face.

## Cross-cutting issues (toolkit-level)
1. **`stone_pine` (and far `PineFar`) pads**: these are still lollipops (04, 05). It is the only cross-cutting item from r5 not addressed. FIX:
   - One merged umbrella dome (6–9 pads of radius 0.35·R overlapping 40 %, vertical thickness 0.3·R).
   - The PASS 6 split core underneath.
   - Outlier cards.
   - Visible candelabra limbs only below the dome.
2. **Relief and near animals** (08 lions and paws, 04 deer, 01 ducks): designed for a silhouette read. FIX: a near-LOD texture pass with coat or lock bump ≥ 0.02·L and a two-tone coat, plus pose variety from a seeded pose list (graze / alert / walk / lie).
3. **Ground under vegetation** (01, 03, 05): large flat single-albedo areas remain. FIX: a toolkit `ground_variation(mat, scales=(2, 12, 60), amp=0.25)` node group applied by default.

## Scores
| Film | r5 | r6 | Status | [major] to fix before render |
|---|---|---|---|---|
| 01 Great Pyramid | 8 | 8 | READY | – |
| 02 Hanging Gardens | 7 | 7.5 | NOT READY | shot 5 top-left pale faceted leaf mass |
| 03 Statue of Zeus | 7 | 8 | READY | – |
| 04 Temple of Artemis | 7.5 | 8 | READY | – |
| 05 Mausoleum | 7.5 | 8 | READY | – |
| 06 Colossus of Rhodes | 7 | 7.5 | READY | – |
| 07 Lighthouse | 7.5 | 8 | READY | – |
| 08 Walls of Babylon | 7 | 8 | READY | – |
| **Mean** | 7.3 | 7.9 | | |
