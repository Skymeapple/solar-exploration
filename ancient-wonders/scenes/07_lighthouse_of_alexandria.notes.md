# 07 — Pharos of Alexandria: scene notes

Current contact sheets (r4, preview quality, stills at 8 / 50 / 92 % of each shot): `/tmp/claude-0/s/435046331946/scratchpad/r07r4/a/sheet.png` (all shots) and `/tmp/claude-0/s/435046331946/scratchpad/r07r4/b/sheet.png` (shots 1–2 after the last fixes); shot 2 with the hinterland fix: `/tmp/claude-0/s/435046331946/scratchpad/r07r4/d/sheet.png`.

## Key decisions
- **Coordinates:** origin = tower axis at the podium foot; island rock G = 2 m above sea; +Y north. The faces of tier 1 point to the cardinal directions, per the brief's table. Total height is 117 m: podium 0–7, tier 1 7–64, cornice and terrace 64–66, octagon 66–94, lantern 94–104, cap 104–109, granite plinth, then a 7 m bronze Zeus Soter facing NE out to sea.
- **Tier 1:** `battered_box` 30 → 26.5 m, coursed limestone #E9E1CF (courses mat, joint depth 0.3). Sparse slit windows (0.5 × 1.4 m) with granite lintels on 8 levels. Red/blue painted cornice band. Greek dedication on the seaward (north) face: ΣΩΣΤΡΑΤΟΣ ΔΕΞΙΦΑΝΟΥΣ ΚΝΙΔΙΟΣ / ΘΕΟΙΣ ΣΩΤΗΡΣΙΝ ΥΠΕΡ ΤΩΝ ΠΛΩΙΖΟΜΕΝΩΝ, as V-cut mono-line lapidary capitals with red paint in the grooves, in a plaster skin flush with the battered wall (`build_inscription`). Four bronze Tritons (~3.8 m: broad-shouldered torso with a pectoral plate and a waist tapering to 0.6× the chest, a head with hair, beard and nose turned three-quarters toward the conch, both hands holding a big ribbed conch at the lips, fish tail coiling down onto the plinth and rising outward to a forked fluke) on the corner acroteria.
- **Upper tiers:** octagon 18 → 16.5 m with windows. Lantern of 8 fluted red-granite columns on a 9 m stylobate. Conical cap 9 → 3 m.
- **Fire, no beam:** open wood fire on a granite hearth with charred logs. Since r6 the flames are the toolkit's `W.flame_tongues` (9 curved, twisting body tongues spread 1.35 m plus 3 tall thin licking tongues) in `W.flame_mat('Fire', 1.2, core_strength=30, core_from=0.82)`, around a hot inner lathe tongue in `W.flame_mat('FireCore', 2.0, core_strength=40)`: a ragged heat field drives the FLAME_RAMP colour (#A0280A → #FF8A30 orange tips → #FFF4DC), a body emission and a hot-core emission above the AgX clip, with alpha-faded tips and transparent noise valleys. A 1900 K point light (3000 W) sits at the core; weak spill lights (300 W) sit just outside the colonnade. Four narrow 1900 K spots light only the statue from below (justified as glow escaping round the cap). There are 12 small embers on cycling paths, and a thin smoke plume of 11 camera-facing transparent cards drifts ESE on the Etesian wind (visible by day). There are no volumes. There is no lens, mirror, beam or sweep.
- **Fire animation:** `set_fire()`, called from each shot's `setup`, keys both emissions of each flame material (`emit_node`, `hot_node`), light energy and flame scale every 2 frames, and re-keys the flame noise W. It uses an ignition envelope (shot 5: 0 → full over frames 14–95) times a 2.3/3.7/5.9/7.6 Hz flicker. Flames are hidden in day shots.
- **Lighting per shot (via `W.Shot(setup=...)`):** `W.set_sun`, sky strength, exposure, fog, harbour-lamp emission and a compositor Fog-Glow glare are set per shot. Below about -3° the physical sky is black, so a custom twilight gradient (horizon/mid/zenith plus an afterglow lobe toward the sunset azimuth of 296°) is blended into the world for blue hour and night.
- **Site:**
  - Tower on the eastern tip of Pharos island inside a 140 m walled courtyard (corner towers, merlons, west gate).
  - Ramp ~104 m on arches from the west to a raised entrance at +12 m with a granite door frame and an oil lamp.
  - Heptastadion 600 m west: 200 m wide, ~1.4 km, quays, two bridged channels.
  - Great Harbour with merchantmen and galleys at anchor and on the Heptastadion quay.
  - Cape Lochias ~1.5 km SE: peristyle palaces with tiled roofs, irrigated garden beds, and a seaward portico, set in palace parks of date palms and sycomore figs. Antirhodos islet palace.
  - Quay front with warehouses. City of ~17k houses on a rotated Hippodamian grid with neighbourhood tones, a colonnaded Canopic Way and cross street, gardens with palms, Brucheion parks and the Paneion grove (cleared blocks with beds, palms and sycomores), Brucheion public buildings, a harbour temple, and the Serapeum on its hill ~3 km SW.
  - Island village and the Isis Pharia temple.
- **Sea:** one `W.ocean` (Ocean modifier) moved per shot to where the camera needs real swell (memory: each Ocean modifier at res 12 cost ~1.2 GB). Calm harbour water plane. A surf/foam mesh on reefs and the rocky tip uses a depth attribute times animated noise. Reef shoals are seaward of the tip.
- **Life:**
  - Keepers in exomis carrying firewood on the shoulder (`hold`) and leading toolkit donkeys (sacks or firewood panniers, `walk_quadruped`) up the ramp on lead ropes to the noseband.
  - At the ramp foot: two men talking (one greets) with a third listening, a loader lifting a bundle off a woodpile, and a fisherman walking home with basket and rod. A fisherman on the north shore in shot 1.
  - Alexandrians in Greek (himation/chiton, petasos) and Egyptian (kilt, sheath, wig) dress in the courtyard, on the podium terrace and on the Heptastadion (baked instances).
  - Sailors on the hero ship, which runs east along the island's north shore in shot 1.
  - Toolkit gulls round the tower, the ramp and the north shore (hidden at night).
  - Date palms, shrubby tamarisk thickets, saltbush and sea-lavender cushions, dry grasses and rubble round the ramp foot and along the north shore.
  - No camels, no lateen sails, no domes.
- **Ships:** the toolkit merchant hull is dressed in-scene with wales, a goose-neck (chenoskiskos) stern ornament, stem post, after-cabin, forestay, shrouds and brails over a seamed, warm square sail.

## Shot list (60 s, r3 timing; unchanged in r5 and r6)
| # | Name | Time | Camera | Light |
|---|---|---|---|---|
| 1 | shore | 0–9 s | 24 mm (r5) at ground level off the island's north shore: a 25 m diagonal truck inshore with a crane from 2.6 to 8.5 m over the surf and boulders, panning ~15° so the tower travels from near centre to the right third; lantern and smoke puff with headroom; the merchantman running east | Sun 5°, 3500 K, sun behind camera |
| 2 | aerial | 9–19 s | 400 → 330 m drone arc ~1.3 → 1.15 km north (r5: end 15 % nearer the tower, view pitched 3.5° further down), 35 mm: tower foreground; Lochias palaces and palm parks left, harbour, Heptastadion right, city to the top edge; r6: two merchantmen under sail in the lower-left third, haze starting past the near city | Sun 3.5°, raking from the WNW |
| 3 | tiers | 19–28 s | 24 mm crane up the north face: incised inscription → NE-corner Triton at terrace level → lantern and Zeus over the city | Sun 1.5°, 2700 K |
| 4 | ramp | 28–37 s | 50 mm on the ramp deck looking down-ramp (west) into the afterglow, dollying back 4.8 m up the ramp and rising 0.9 m ahead of the keepers who lead loaded donkeys up toward camera; groups at the ramp foot | Sunset +1.2° below, cool sky fill, door lamp |
| 5 | ignite | 37–44 s | 35 → 28 mm (r5): starts inside the colonnade as the hearth catches (flame appears at frame 14 = 0.58 s, full by frame 95 = 4 s), pulls out and up to frame the burning lantern, cap and Zeus with the sceptre clear of the top edge | Blue hour (sun -4°), fire 0 → full; exposure +1.0 EV for frames 1–40 easing to 0 by frame 95; 1100 W 8000 K camera-invisible sky fill |
| 6 | beacon (hero) | 44–51 s | 125 → 150 mm slow zoom from a ship 3 km north, wave bob plus a 25 m truck that slides the near merchantman's mast across the frame past the tower; r6: 1.0° pan west (target x −95 → −148) so the tower drifts from x 0.38 toward the left third. Beacon and glitter path over the dark sea | Sun -5.5° |
| 7 | night_arc | 51–60 s | 28 mm slow arc at ~420 m and z 150–152 (target z 108–110) round the burning tower from NE to E: harbour and Heptastadion lamp lines and city behind, night sky in the upper third | Night (sun -8°), deep blue-violet twilight |

## Known weaknesses
- Away from Lochias, city greenery and the Canopic Way colonnades read only faintly in the grazing 400 m aerial (front rows of houses hide the parks behind the waterfront). The city is still a fairly uniform low mass, which is correct for "low and flat" but not very rich in detail. The flat land beyond the city is featureless (Lake Mareotis is not modelled).
- Human figures are toolkit proxies. The lead rope is straight (Stretch To), not slack.
- The fire is emissive meshes with a noise cutout, and the smoke is transparent cards (no volumes, for render time). The statue uplight is a stylised justification, since the cap would block direct firelight. Point-light noise shows in night shots at thumb quality.
- There is no rotating-beam risk, but the hero beacon is somewhat brighter than physical (fire_gain 11 in shot 6, 6 in shot 7, on a base of 0.7) so it reads at 3 km on a thumbnail.
- Only one Ocean-modifier patch exists at a time (memory). Beyond it the sea is a bump-mapped plane, and the patch edge can show in wide aerials as a change in wave texture.
- The tower is shown from the north/west mostly. The east face of the corner acroteria is almost black in shot 3 (shadow side at a 1.5° sun).
- The inscription is a hand-built stroke set (19 letters) rendered as a texture with a bump; the grooves are not real geometry, so they flatten at grazing angles.
- The audio items for 07 (hydraulis entry at the ignite cut, hydraulis as lead from 38 s) live in `audio/score.py`, which this builder may not edit.
- Toolkit notes (no bug fixed in lib): each `W.ocean` at resolution 12 costs ~1.2 GB at render time, so I used one ocean at res 10 and moved it per shot. `make_boat('merchant')` lacks stern ornament and rigging, so these were added in-scene (`dress_merchant`).

## r2 changes
- **Inscription:** line 1 now reads ΣΩΣΤΡΑΤΟΣ ΔΕΞΙΦΑΝΟΥΣ ΚΝΙΔΙΟΣ (genitive). Letters are set in a serif face (DejaVu Serif, Greek), cut 4 cm into the band with an exact Boolean, and red paint is laid in the bottom of the grooves. They are incised, not stuck on.
- **Keepers and donkeys (director's decision):**
  - Four keepers in `garment='exomis'` (sandals, some in a pilos) walk up the ramp with knee flex at 0.85 m/s.
  - Each carries a corded firewood bundle on the far shoulder via `W.hold(pose='shoulder')`, lying fore-and-aft and offset off the head; no more head clipping.
  - The near hand is in the 'carry' pose, holding a lead rope (Stretch-To constraint from the hand socket to an empty on the donkey's muzzle).
  - Each leads a `W.make_donkey` (alternately `load='sacks'` and `load='panniers'` with firewood, varied coats) driven by `W.walk_quadruped` at the keeper's speed on the ramp-deck height. This uses the lateral four-beat walk instead of the old trot.
  - Two empty-handed keepers come back down. The old in-scene donkey and walk code was removed.
- **Build order:** people, held props and donkeys are built right after the materials, before terrain, city and vegetation instancing. Sailors are parented to the hero ship after the ships are built.
- **Shot 4 reframed:** the camera is on the ramp deck looking down-ramp into the afterglow, so faces, donkeys and the rope read, with the island, palms and sunset behind. The dark shore-rock wedge is gone: there are no boulders on the ramp-foot plain, shore boulders sit only on the shore (h < 1.3 m), and the ramp foot is kept clear.
- **Ground cover:** the grey icosphere "shrubs" are replaced by `W.scatter_herbs` (saltbush and sea-lavender cushions, dry halfa and straw tufts, clustered) plus small rubble.
- **Vegetation:**
  - The tamarisk stand-ins are now `make_tree(kind='tamarisk')`, and one date-palm template has offshoots.
  - Palm and tamarisk clumps sit on the island near the ramp foot.
  - Palace and city gardens are irrigated soil beds, not lawn.
- **Fire:**
  - Emission base 14 → 1.6, and the ramp is #E0661E / #FF8A2A (outer tongues) / #FFA048 (core only), so the core no longer clips white.
  - The smoke volume is replaced by 11 camera-facing (locked-track) transparent noise cards, which skip the opaque fog mix.
  - An additive beacon-glow card is used only in the far hero shot.
  - A camera-invisible, glossy-only sphere light at the lantern draws a broken glitter path on the sea in shot 6, with sea roughness 0.12 in that shot.
- **Stone:** limestone and plain limestone get more block-tone variation (block_var 0.12), a pitting bump and salt/soot dirt.
- **Acroteria:** 2.3 m inset to ±12.5 and 5 cm taller, so they are no longer coplanar with the parapet.
- **Fog:**
  - Per shot via the new `set_fog` (sky-matched): dist 5000–8000, maxf 0.5–0.7.
  - Shot 2 uses sky_mix 1.0 and far=(3200, 7500), so the land beyond the city dissolves into the horizon sky. There is no fog wall.
  - The Ocean patch is moved out of view in shot 2 (no tile edge), and the harbour plane's ripple bump is raised to 0.32.
- **Timing:** 8 / 10 / 9 / 11 / 7 / 6 / 9 s (total 60).
  - The ignite shot ends wider (target G+105, 30 mm), so both the fire and Zeus are in frame.
  - The beacon shot is trimmed to 6 s with a 2 m drift.
  - The closing shot is 9 s, a slower rise ending at (380, 900, 380) looking at (0, -200, 40). The glow card is off there and the glare is reduced.
- **Gulls:** toolkit `species='gull'` at cruise speed (9–11 m/s; before, some circled at up to 40 m/s). They are in their own collection and hidden in shots 5–7.

## r3 changes
- **Tritons:** rebuilt (`make_triton`) at ~3.8 m.
  - Thick torso, a head with a curly hair mass and beard, and a fin frill at the waist.
  - Both arms are raised to a 1.15 m ribbed conch blown up and outward.
  - The fish tail coils down onto the acroterion and rises outward to a forked fluke, so the silhouette separates.
  - Placed centred on the acroteria (±12.5).
- **Opening:** the old open-sea boat shot is replaced by `shore`, a ground-level view on the island's north shore. It has surf on new shore boulders (smoother noise-displaced templates), a fisherman with rod and basket, herbs and rubble, and the hero merchantman (moved here from 2 km out) passing behind. The ocean patch sits off the shore for this shot.
- **Closing (`night_arc`, was `night_rise`):** a slow 35° arc round the tower at ~420 m instead of a rising pull-back. The night sky takes the upper third.
  - The pale horizon band is fixed: fog in-scatter used a constant beige fog colour (15 % weight) that read grey at exposure 2. Night and dusk shots now pass a dark blue fog colour (`fog_col`), and the twilight is deeper blue-violet (#2A2C5A / #18234A / #080D20).
- **Shot 2:** my earlier sky_mix and far overrides are removed; it uses the default `set_fog`, with the probe fix in lib.
  - Palace parks of date palms and sycomore figs with irrigated beds now fill the open ground of Lochias between the palaces, and read in the aerial.
  - Large Brucheion parks and the Paneion grove are added to the city garden clearings, and garden palms are denser.
- **Inscription:** new `build_inscription`.
  - The two lines are drawn from a hand-built mono-line lapidary stroke set: small floating Ο/Θ, Ω with feet, splayed Σ and Μ, short-legged Π.
  - The strokes are rasterised to a 6 mm/px map (V-groove depth plus red paint) on a plaster skin that follows the battered wall (flush, no proud plate or shadowed edge).
  - The font object and Boolean cut are removed.
- **Fire:** three tall thin tongue lathes, crisper noise cut-out (map range 0.1–0.2, noise scale 2.2, detail 5), outer colour #C8400E and emission base 0.7. Gains are raised in shots 6 and 7 to keep the beacon brightness.
- **Shot 6:** 7 s with a 25 m lateral truck (mast slides against the tower); glitter light 3e7.
- **Shot 4:** trimmed to 9 s with exposure 0.85.
  - Keepers get mixed hair (cropped, greek_short, shaved), with headgear assigned per keeper.
  - The scattered baked figures at the ramp foot are replaced by live groups: talkers, a loader at a woodpile, and a fisherman walking home.
  - Lead-rope target checked numerically: it sits 5.6 cm from the muzzle tip (noseband), not at the neck.
- **Vegetation colour:** tamarisk leaf #8A9886. Tamarisks are low and shrubby (3.6 m, crown 3.4) and planted as 3-shrub thickets. Saltbush is #7E8A6A, so it no longer reads as stones.
- **Timing:** shore 9, aerial 10, tiers 9, ramp 9, ignite 7, beacon 7, night_arc 9 (total 60).
- **Per-shot frame check:** every animation either starts at shot-local frame 1 or is keyed continuously over 0–1500: walks, donkeys, hero ship, fire envelope (re-keyed per shot in setup), embers (cycling), gulls (1500), ocean and water noise (0–1500/1000).

## r4 changes
- **Shot 5 fire (light major):**
  - Flame emission is 3× higher (base 0.7 → 2.1) and has a new hot yellow-white inner tongue (`FireCoreTongue`, #FFE4A6).
  - The core point light is cut 40 % (5000 → 3000 W) and the spill lights to 300 W.
  - Measured on preview frame 0084: the flame core is 252/216/186, brighter than the lit entablature underside at 214/119/61, and 0 % of pixels are above 250.
  - Fire gain in shots 6 and 7 was rescaled (3.7 and 2.0) to keep the beacon brightness.
- **Shot 5 opening crush:** exposure is keyed +0.8 EV for frames 1–30, easing to 0 by frame 95 (`exp_lift`). A camera-invisible 8000 K, 400 W area light (`BlueFill`) sits above the entablature on the seaward side.
  - Frame 0014 below-8 pixels: 37.6 % → 10.1 %; the colonnade is no longer pure black.
  - I deviated slightly from "above the cap": the fill is above the entablature on the camera side, so it reaches the column faces seen from inside.
  - Visual catch at frame 14 (0.58 s), full at frame 95 (3.96 s), which matches the score's whoomp at 0.6 s and full roar at 4 s.
- **Shot 2 haze band:** found the cause by ray-casting through the band's pixels. The terrain stops at y −16 km, and rows 52–68 (of 402) were the sea plane 19–100 km beyond it, which the fog flattened to one colour (about 136/123/126) above a hard step to the land (111/97/94). Fog settings alone (dist 20000, maxf 0.92, far ramp 8000–60000) did not change it. The fix is a flat `Hinterland` land plane 10.8 m up, just under the terrain's 12 m plateau, from y −4.5 km to −400 km. The same column now runs smoothly 136 → 128 → 123 → 119 → 114 → 111 from horizon to land. The toolkit fog is used with no override. Shot 2 still: `/tmp/claude-0/s/435046331946/scratchpad/r07r4/d/shot02/0120.png`. Shot 7 checked with the plane: `/tmp/claude-0/s/435046331946/scratchpad/r07r4/e/shot07/0108.png`. The sea plane was also enlarged to 400 km; on its own this changed nothing.
- **Camera moves (motion_check):** before r4, shots 1, 4 and 6 were flagged STATIC; now none are.
  - Shot 1: truck plus crane, tower on the right third (move 5.1 %).
  - Shot 4: dolly back and rise (14.4 %, pan 6.5°).
  - Shot 6: 125 → 150 mm zoom (ratio 1.20) on top of the truck.
  - Shot 7: camera z 150, target z 110, so the night sky takes about a third of the frame.
  - `SUBJECTS` is defined for crop checks; shore, beacon and night_arc report 0 % crop.
- **Tritons:** torso and arm radii ×1.3, tail root ×1.2.
- **Zeus Soter:** contrapposto. The free left leg is 0.1 m back on its toes with the knee forward, the hip is tilted 4°, and the himation drapes from the left shoulder to the knee and wraps the hips.
- **Keepers:** the bundle hold offset is (0, 0.05, -0.06), resting on the trapezius.
- **Ground cover:** the all-straw "dry" grass kind is removed. Halfa and tufts now use a green #7A8050 material (make_grass adds about 20 % straw blades) at ~0.9 m for halfa, scale 0.8–1.15.
- **City parks:** garden and park ground tint is #4E5A32, parks are larger (160–220 m), and palm density inside them is doubled. They still barely read in the aerial, because the front rows of houses hide them at that grazing angle. The Lochias palace parks do read.
- **Not done:** the `text.json` comma in the shot-5 quote (post/ is not mine). Audio is the coordinator's.

## Round-5 changes (r4 reviews)
Shot names and timing are unchanged (9/10/9/9/7/7/9 s, total 60), so `out/shots/07.json` was not re-dumped. Verification stills (preview): `/tmp/claude-0/s/435046331946/scratchpad/r5_07/a/` (shots 1, 2, 3, 5, 6), `.../r5_07/b/` (shots 1, 4, 7), `.../r5_07/c/` (shots 1 and 5 after the last fixes, including the last frame of each).

**Light**
- **Shot 5 flame gradient:** the flame material is rebuilt. Colour runs from #FFE4A6 to #FF7A1E, driven by height (pale in the lower 30 %, smoothstep 0.3–0.85), by the silhouette edge (Layer Weight facing) and by the rims of the noise gaps. The orange parts emit at 0.4× and the pale core at 1.0× (core strength kept), and the tips fade in alpha (z 0.6–1.0). Measured at preview 0084 (fire pixels): top quarter 214/113/30, middle 220/150/102, base 217/159/117, brightest 1 % 230/219/201, 0 pixels clipped. The flame now shows separate tongues, dark gaps and orange tips (`r5_07/s5fire.png`). The fire timing is unchanged (catches at frame 14, full at 95).
- **Black cards (found while testing):** the toolkit's 8 transparent bounces rendered the smoke cards as an opaque dark square when they line up along the view (shot 1), and they also cut short the ~26 transparent layers of the fire. `mk_setup` now sets `transparent_max_bounces = 32` per shot.
- **Shot 5 opening crush:** the exposure lift is now +1.0 EV held to frame 40 (was +0.8 to 30), and `BlueFill` is raised from 400 to 1100 W (700 W measured floor p50 19, short of the 25–35 target). Measured at 0014: crushed (<8) 12.4 % → 3.6 %, floor p50 11 → 29, near column p50 13 → 31. The hearth p50 is 11; those pixels are the charred logs, which are dark material.
- **Shot 6 slope break:** the dusk-glow `low` MapRange now uses SMOOTHSTEP. The twilight colour ramp also had a linear kink at its mid stop (position 0.3 × span 0.16 ≈ 2.7°, which is where row 85 falls at 150 mm), so it is now B_SPLINE. Red channel at x 850–900 (rows 0–240): r4 was flat at 17–23 down to row 80 and then jumped to 34 by row 90; r5 rises smoothly 40 → 56 → 65 → 123. The peak 5-row-smoothed second difference fell from 0.6 to 0.2. Side effect: the zenith is a little more mauve (R 17 → 40 at the top of shot 6).

**History**
- **Shot 3:** north-face slit windows whose box or lintel would come within 0.6 m of the dedication panel band (T1_Z0 + 9.7 … 13.1) are skipped. No slit cuts the panel now (`r5_07/a/shot03/0018.png`); the level-0 slit sits below the lower ruled line, with its lintel top 0.67 m under the panel.

**Cinema**
- **Shot 1 headroom and STATIC:** after the motion_check update, the r4 move was also flagged STATIC (subject travel 2.9 %). The lens is now 24 mm (was 28), the view is pitched about 9°, and the aim pans 14.7° during the truck and crane, so the tower travels from near centre to the right third (subj 13.0 %, scale 1.11, no flags). The lantern now sits about 18 % below the top edge at 0108. `SUBJECTS['shore']` now includes ZeusSoter and Smoke0–5 for the HEAD check.
  - Plume: I first tried a flat plume (34 m rise over 100 m drift), but seen end-on from shot 1 (the camera looks ESE, the same way the Etesian drift runs) it collapsed into one puff. It is now a 48 m rise over 80 m of drift. In shot 1 it still reads mostly as a puff above the lantern because it runs away from the camera; it streams sideways in shots 3, 6 and 7.
- **Shot 2:** the view is pitched 3.5° further down, and the arc closes 15 % toward the tower (`_aerial_key`). The far city now meets the top edge, with the haze band at about 10 % (was 25 %), and the tower is about 20 % of the frame height at the end. The frame is now more water-heavy in its lower half.
- **Shot 5:** ends at (52, 29.4, G+102) → G+107.6 at 28 mm, so the sceptre tip has about 6 % headroom at the last frame (`r5_07/c/shot05/0168.png`).

**Structure**
- **Shot 3 Triton:** the two seaward corner instances are turned an extra 0.44 rad (`TRITON_TURN`; +25° on the NE corner, mirrored on the NW). The conch no longer points at the crane camera. The NE Triton now shows torso, raised arms and conch (`r5_07/a/shot03/0108.png`).
- **Shot 1 boulders:** the templates are icosphere level 5 (was 3, i.e. +2 subdivision levels). Each has 2–3 fracture planes with rounded arrises (a soft tanh clamp acting as a bevel) and Voronoi crack grooves (cell 0.4 m, depth 0.15 × 0.4 of the unit radius), baked into the shared mesh so the 780 instances stay instanced. The silhouettes are no longer faceted (`r5_07/rocks1.png`).

**Nature**
- **City parks:** each large park (Brucheion parks, Paneion grove) now has 16 tall date palms (scale 1.45–1.75, about 17–24 m, above the houses) and 4 sycomores (scale 1.1–1.3, crowns about 13–16 m). A row of date palms runs down the centre of the Canopic Way every 12 m. At preview size, darker tree clumps now show among the near city blocks (`r5_07/s2city.png`). The far Canopic row is near sub-pixel at preview and at final (1280 px, `r5_07/fin/shot02/0120.png`); there it adds texture along the avenue rather than reading as a row.
- **Shot 4 skyline palms:** the 120 evenly scattered island palms are replaced by 72 (40 % fewer) in clumps of 1–6, each jittered ±15 m, at scale 0.7–1.2 with a slight lean. The village roofline no longer carries a regular row (`r5_07/b/shot04/0018.png`).

**People**
- **Zeus Soter himation:** the skin-modifier slab is replaced by `_zeus_himation`, a draped 2 cm shell that falls from the left shoulder round the left arm and side. Its width tapers to 50 % at the hem. It has three vertical fold ridges whose depth grows toward the hem, and a hem that dips 4 cm. The front fall is caught up over the forearm (a diagonal edge) and the back is shorter, so the hanging end points down at the side. A rolled upper edge runs from the left shoulder diagonally to the right hip. The free foot is 0.06 m further out, and the leg separation now reads in silhouette. Turntable check (0/50/90/180/250°): `r5_07/zeus_sheet.png`.
- **Keepers:** the rope hand was a straight `carry` arm. The toolkit `walk()` does not swing it, because `hold()` has posed both arms. In-scene it now has a bent elbow (-0.55), the forearm slightly forward and a cyclic ±0.12 rad swing on a 36-frame (1.5 s) cycle, phase-shifted per keeper. The Stretch-To lead rope follows the hand.
- **Toolkit body/waist/hair:** checked in shot 4 (r5 b/shot04). The new trapezius, deltoids and ears read on the near keeper, and the hair cap sits back off the face. No scene figure tilts its root, so no waist migration was needed.

**Toolkit fog change:** checked shot 1 (camera 2.6–8.5 m over the sea, shore within 300 m) and shot 6 (3.6 m, sea horizon). Neither shows a horizon step or fog wall (`r5_07/c/shot01/*`, `r5_07/a/shot06/*`).

**motion_check (r5 final):**
```
#   shot      dur  move%   pan  zoom  subj%  scale flags
1   shore     9.0  13.1   14.7  1.00  13.0   1.11  crop 0/0/0
2   aerial   10.0  27.9   17.1  1.00  32.4   1.08  crop 0/0/0
3   tiers     9.0  41.5   30.6  1.00     -      -
4   ramp      9.0  14.3    6.5  1.00     -      -
5   ignite    7.0  36.4   25.3  0.80     -      -
6   beacon    7.0   2.6    0.5  1.20   1.9   1.20  crop 0/0/0
7   night_arc 9.0   9.4   29.4  1.00   7.7   0.96  crop 0/0/0
```
There are no STATIC, CROP or HEAD flags. Shot 5 declares no subject, because Zeus is outside the frame at the start (inside the colonnade); its end headroom was checked in the still.

**Final-quality timing:** shot 5 frame 84 rendered in 50.3 s (build 98 s, load average 5.2 → 8.6 with other builders running). Shot 2 frame 120 rendered in 43.2 s (build 92 s, load 5.1 → 6.2). Sampled peak RSS was 2.4 GB. The 32 transparent bounces did not push shot 5 past budget.

**Not done**
- The [people] cross-cutting `walk()` free-arm fix is lib (not mine); it would not apply here in any case, since both keeper arms are posed. The scene-level arm swing is the workaround.
- The Zeus head is still the skeleton-statue egg (no reference-coin check); at the shot distances (≥ 45 m) it is a few pixels.
- Shot 1's plume reads only as a puff above the lantern, for the end-on wind reason given above.

## Round-6 changes (r5 reviews)
Shot names and timing are unchanged (9/10/9/9/7/7/9 s, total 60), so `out/shots/07.json` was not re-dumped. Verification stills (preview, stills at 8 / 50 / 92 %): `/tmp/claude-0/s/435046331946/scratchpad/r6_07/f/` (all shots; sheet `r6_07/f_sheet.jpg`). Shot 2 after the last fixes (ships turned, haze gain 1.9): `r6_07/g/s2/` (0020, 0120, 0221). Final-quality frames: `r6_07/fin/shot04/0100.png`, `r6_07/fin/shot05/0100.png`. Test renders of the new Triton and boulders: `r6_07/t/r2/sheet.png`, `r6_07/t/r1/sheet.png`. Fog and fire A/B tests: `r6_07/e1/`, `r6_07/e2/`.

**Light**
- **Beacon fire (hot core lost in r5):** the in-scene 'Fire' and 'FireCore' materials are replaced by the toolkit's PASS 6 `W.flame_mat`: `W.flame_mat('Fire', 1.2, core_strength=30, core_from=0.82)` for the body and `W.flame_mat('FireCore', 2.0, core_strength=40)` on the inner lathe tongue. The 9 straight lathe cones and 3 thin tongues are replaced by `W.flame_tongues` (9 curved, twisting tongues, h 2.0–3.8 m, r 0.45–1.0, spread 1.35 m; plus 3 tall thin ones, h 4.2–5.4 m). The orange FLAME_RAMP tips are kept. `set_fire()` now keys both emissions of each material (`emit_node`, `hot_node`) and re-keys the noise W (66 dummy draws keep the global random stream, so palms, logs and embers are where they were).
  - Measured at preview 0084 (fire box): 534 px clipped (all channels ≥ 250), 14.5 % of the fire area (r5: 3 px). Brightest 1 % is 255/255/255 (r5: 230/219/201). The envelope is orange: top quarter 191/103/55, middle 205/122/61, base 231/201/176. At 0155 (smaller in frame): 163 px clipped, 6.3 % of the fire. Final quality 0100 (1280 px): 442 px clipped, and the core blooms through the compositor glare.
  - Deviation from the review target (0.5–1 % of the fire area ≥ 250): with core_from 0.75 (toolkit default) the core was 17 % of the fire; 0.82 gives 13–14 %. I kept it there rather than cut the core to 1 %, which would bring back the "pale ghost" look the review complained about; the clipped area is the hearth bed and the lower centre, and the tongues stay orange.
- **Shot 2 inverted aerial perspective:** fog for this shot is now `fog=(2000, 0.95, 2900)` with `sky_gain=1.9` (was dist 20000, start 400, gain 1.0); the far ramp (8–60 km) is unchanged. Fog starts just past the near city, so the near city and harbour are untouched, and beyond it the land converges quickly to 1.9× the horizon-sky colour. Column profile (mean of x 300–700, rows 0–84, 0120): r5 113 → 82 just behind the city (darker with nearness to the city) → now 155 (top) → 154 → 150 → 147 → 143 behind the city, then the city at 147–123. Distance now brightens and desaturates monotonically; the far city is softly hazed. The Hinterland plane is kept (it still prevents the sea band).

**Structure**
- **Boulders (doughy pillows):** new `make_rock_templates()` (6 templates, icosphere 5): a boxy, slightly anisotropic base with weak noise (0.1, was 0.3), a tilted top bed plus 4–6 steep joint planes clamped with a 0.032 arris (`ROCK_ARRIS`, r5 0.08 = ×0.4 as asked), 1–2 planar undercut planes facing down and out at the waterline, shallow Voronoi cracks, edges > 35° marked sharp so facets shade as planes. Instances get a non-uniform scale (`rock_scale`: x, y 0.7–1.4, z 0.5–0.9 of the size) from a separate random stream, so positions are unchanged, and tilt is halved. Shot 1 0018 now shows angular, fractured limestone blocks (`r6_07/f/shot01/0018.png`, compared with r5 in `r6_07/e1/s1cmp.png`).

**Cinema**
- **Shot 2 dead lower half:** two 1.6× merchantmen under sail (about 38 m, grain-ship size) run SSW for the harbour mouth at 2.5 m/s in the lower-left third (start (520, 150) and (330, 340)). I first headed them WSW, but the sails were then edge-on to the drone and read as slivers (`r6_07/ship_crop.png`). Headings of 205° and 215° put the sails square to the camera. I did not take the "end the arc 5° further round" option: the Heptastadion already enters at the right edge, and turning further moves the tower toward the frame edge.
- **Shot 6 static tower:** the end target moves from x −93 to −148 (about 1.0° of pan west along with the truck). The tower drifts from x ≈ 0.38 to ≈ 0.30 (`f/shot06/0014 → 0155`); motion_check subject travel is 9.2 % (was 1.9 %). I tried 1.3° first (`e2/s6`): the near merchantman then left the frame early, with only rigging left at the edge.

**Nature**
- **City parks:** the garden and park ground is now #5E6A34 with a weaker brown variation (var 0.25, was 0.5), and every large park has 8 sycomores (was 4) at scale 1.15–1.35 (crowns about 14–16 m). In `g/s2/0120` the Brucheion parks and the Paneion grove now show as dark-green blots along the city front.
- **Shot 1 domed shrubs:** the tamarisks use the PASS 6 split crown (`core_scale=0.7`: sprays on the full shell over a smaller, dark core of leaf clumps), `card_density=1.6`, at 3.2 m. In `f/shot01/0108` and `f/shot04/*` they read as ragged shrubs, not cushions.
- **Palm trunks:** the scene material was already #6E5A44; the orange read comes from the 3500 K sun at 5°. It is now a greyer #5E5648.

**People**
- **Triton (frog/seahorse read):** `make_triton` is rebuilt. It has a shoulder girdle with deltoids, a flattened pectoral plate, and a waist at 0.6× the chest. The head is smaller and sculpted (skull, brow, nose, beard, curled hair cap), and it is turned 39° (three-quarter) toward the conch. The conch sits at the lips, held by both hands out along the shell, with the elbows raised clear of the face. The waist fin frill is 14 leaf fins laid down along the tail instead of spikes. Comparison with r5 at shot 3 0108: `r6_07/e1/tri_cmp.png`. From the shot-3 crane, the NE Triton is seen against the tower wall, not the sky, so its face profile shows against stone.
- **Keeper rope arm:** the swing is ±0.3 rad (was 0.12) and the elbow −0.35 (was −0.55). The near keeper's arm is visibly in different phases across `f/shot04/0018, 0108, 0199`.

**Toolkit PASS 6 adoption:** flame_mat / flame_tongues (above); tamarisk core_scale. The default drape, auto rest stance, gull wings and 32 transparent bounces are in effect unchanged (5 idle figures got contrapposto). The scene still sets `transparent_max_bounces = 32` per shot, which is now redundant but harmless.

**motion_check (r6 final):**
```
#   shot      dur  move%   pan  zoom  subj%  scale flags
1   shore     9.0  13.1   14.7  1.00  13.0   1.11  crop 0/0/0
2   aerial   10.0  28.1   17.1  1.00  32.4   1.08  crop 0/0/0
3   tiers     9.0  41.5   30.6  1.00     -      -
4   ramp      9.0  14.2    6.5  1.00     -      -
5   ignite    7.0  36.4   25.3  0.80     -      -
6   beacon    7.0   6.4    0.5  1.20   9.2   1.20  crop 0/0/0
7   night_arc 9.0   9.6   29.4  1.00   7.7   0.96  crop 0/0/0
```
There are no STATIC, CROP or HEAD flags. Shots 3, 4 and 5 declare no subject: 3 is a crane whose subject changes (inscription → Triton → lantern), 4 is a group of walkers with no single hero, and 5 starts inside the colonnade. Their headroom was checked in the stills.

**Final-quality timing:** a single build covered shot 4 frame 100 (60.2 s) and shot 5 frame 100 (49.5 s). The build took 95 s, sampled peak RSS was 2.6 GB, and the load average was 5.3 → 5.7 with other builders running.

**Measured luma (preview):** shot 5 0014: 2.8 % crushed (< 8), mean 67. Shot 6 0084: 0.5 % crushed, 0.29 % clipped (beacon and glitter path). Shot 7 0108: 1.7 % crushed. Shot 1 0018: 0 % clipped.

**Not done**
- The fire's clipped area (13–14 % of the fire at 0084) is above the light review's 0.5–1 % target, by choice (see above). If the grade wants it smaller, `core_from` 0.86–0.9 in `build_fire` is the knob.
- Shot 2's haze top is a flat ~155 rather than rising to 160: the fog reaches its maximum, and the plain fog colour is uniform there. Pushing `sky_gain` higher washed out the far third of the city in the tests.
- The Triton face profile is not against the sky in shot 3 (the wall is behind it at that angle); moving the crane would change the inscription framing, which history signed off.
- The Zeus head is still the skeleton-statue egg (≥ 45 m in every shot).
