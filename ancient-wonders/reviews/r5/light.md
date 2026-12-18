# light review — round r5

Method: I viewed all eight r5 contact sheets, and the critical stills at full size (01 s3/s6, 02 s4, 03 s3/s4, 04 s3/s5, 05 s6, 06 s1/s7, 07 s2/s5, 08 s3), next to the matching r4 stills. On all 159 stills I measured mean luma, the clipped (≥250) and crushed (<8) fractions, p5/p95, mean RGB and top-third crush with PIL/numpy. I sampled horizon columns, shade patches, sky patches, fire pixels and glaze. I checked every r4 item against the stills and against the scene source or `lib/wonders.py` (`_visible_horizon`/`VIS_HORIZON_MIN`, `fog_near_ground_keyed`, `set_sky_bg`, 02 `ArchSkyC`, 03 `SUN_ELEV/AZ`, 06 shot setups). The notes alone were not taken as proof. Nothing was edited or rendered.

## 01 Great Pyramid — score 8/10
r4 status: shot-3 horizon step **NOT**. At 0120, x=20, the sky goes 220/196/172 → 195/168/141 in 1 px. The builder's diagnosis is right: at a 2.2 m eye height the ground just under the horizon is inside the fog start. A darker ground band under a hazy desert sky is physically defensible, so I no longer count it against the score. Shot-2 crown crush **PARTLY**: 6.2 % at 0020 (p5 6.4) and 6.7 % at 0120, against 8.1 % in r4. The new silt floor added back some of the dark. The crane-shot washout regression was caught and fixed (`fog_near_ground_keyed` is now in lib): 2/0221 p5 is 49.
- [minor] Shot 2 @0020/@0120: 6–7 % crushed, centred on rows 110–240 and x 70–460 (the backlit sycomore and acacia crowns and their floor shade). FIX: hold −0.45 EV to frame 130 instead of easing to −0.75 (the late −0.3 EV is what put 0120 back up to 6.7 %). Or raise the near grove floor's specular back to 0.1 only inside the shade of the crowns. Target is under 4 %.
- [minor] Shot 6 @0309 (contre-jour): the pyramid's shadow on the sand is 44/44/36, a neutral olive. Under a clear sky with the sun in front, the umbra should carry blue skylight, with B ≥ R. The sunlit sand beside it is 176/133/89, so the warm/cool split that sells contre-jour is missing. FIX: tint the world fill toward #9DB0D0 for shot 6 only, or add a camera-invisible 6500 K 60×60 m card 40 m up over the shadow (about 3000 W). Target: shadow about 40/44/52.

## 02 Hanging Gardens — score 7.5/10
r4 status: gallery hue split **PARTLY**. The `ArchSkyC` cards exist (110 W, 6500 K). Floor B/R is 0.79 against 0.75 in r4, which you can measure but not see. Shot-7 crush **FIXED** (2.3 %, a deliberate silhouette). The fog-wall regression from the toolkit's visible horizon was caught. It is now guarded in lib (`VIS_HORIZON_MIN = 400`).
- [major] Shot 4 (all frames): the gallery now reads as an evenly lit lightbox, not a vaulted brick passage lit through side arches. Luma is 167, p5 is 130 and p95 is 222, so the whole frame spans under one stop. The far bays glow brighter than the near ones, and the porter at 0108 has almost no contact shadow. Three stacked fill-card sets per bay (`ArchSky`, `ArchSkyB`, `ArchSkyC`) have flattened the falloff that a 4–5 m-deep vault with openings on one side must have. FIX: drop `ArchSkyB` to 50 % and `ArchSkyC` to 60 W, then apply −0.35 EV. Target: sun patches about 230, shaded inner wall 110–130, vault haunches 70–90, and visible darkening between the arches.
- [minor] Shot 4 @0018/@0108: a hard-edged dark strip, the width of a card, runs the whole length of the vault crown (it was also present in r4; I missed it). No card faces it, and its parallel edges read as a slot or a seam, not as soft occlusion. FIX: tilt the `ArchSkyC` cards 25° toward the arch side, or add a 0.6×4 m, 30 W up-facing card per bay at `VAULT_SPRING`, so the crown falls off smoothly to about 60 % of the haunch luma.
- [minor] Shot 4: the arch-shaped patches on the inner wall have 10–15 px penumbrae. That is right for the skylight cards but too soft to be the sun's. The 12° WNW sun should also lay crisp, elongated arch patches across the floor. FIX: check that the sun reaches the gallery (`light(..., gal=...)` with sun strength > 0 in shot 4). If it does, lower the sun angle for this shot to 0.5°.

## 03 Statue of Zeus — score 8/10
r4 status: sun in the cella **FIXED**. `SUN_ELEV, SUN_AZ = 15, 88.5` are in source and `SunShaft` is matched to the real beam. Shot 4 shows a hot, hard-edged diagonal band across the kerb and the base frieze, repeated in the oil. It is convincing and it is the best light in the film. Shot-4 crush **FIXED** (3.1–4.7 %).
- [minor] Shot 4 (all frames): 1.4–1.5 % clipped, in a flat white strip on the top of the kerb (rows 235–242, x 246–533) and on the base front. The kerb loses all texture, and the oil reflection doubles the flat strip. FIX: make the kerb top roughness 0.35 → 0.5, or put a highlight roll-off on this shot only (Filmic "High Contrast" → "Medium High", or a −0.2 EV shoulder). Target: max 245 with marble veining visible.
- [minor] Shots 5–7: the grade is one temperature. Mean B/R is 0.37–0.45 (for example 85/54/32 at 6/0084), and the only cool note is the painted ceiling. Over 20 s the whole frame reads amber and muddy (p95 101–130 in shot 6). FIX: give the cella fill (`CeilingSkyBounce`) a 5500 K colour, so that the marble columns away from the lamps sit near neutral (B/R about 0.75) and the gold and lamps stay warm.
- [minor] Shot 2 @0018: 5.5 % crushed in the plane-tree crowns either side of the façade. FIX: +0.2 EV over frames 1–40.

## 04 Temple of Artemis — score 8/10
r4 status: altar fire **PARTLY**. It is now a much better flame: a white-hot base (431 px ≥ 245), noise-broken tongues, and the brightest thing in the court. Shot-5 pteron crush **FIXED** at the end (whole frame 1.1 %).
- [minor] Shot 3 @0020: the upper tongues are saturated dark-red cut-outs with crisp, pointed edges, and the alpha fade the notes describe is not visible at the tips. In daylight, a flame's red outer zone is almost invisible, so these read like painted cloth flames. FIX: change the tip colour from dark red to #FF8A30, widen the alpha smoothstep from 0.1→0.24 to 0.0→0.45, and multiply alpha by a Layer Weight facing term (edge 0.3), so that edges go transparent.
- [minor] Shot 5 @0132: 5.5 % of the top third is crushed (coffers) while `PteronFill` is still off. FIX: start its fade-in at local frame 100 instead of 184, at about 600 W.

## 05 Mausoleum — score 8.5/10
r4 status: shot-5 grey cut-out **FIXED**. The orbit is reversed, and the lit west face is now the brightest large object (182/156 against paving at 152). Shot-6 sun disc **FIXED** by the toolkit's aureole compensation: the falloff is smooth, and the backlit horses are 90/78/65 against sky 82/101/116 to 181, which is a readable, correct silhouette.
- [minor] Shot 1 (all frames): very milky. Luma is 161–173 with p5 at 108–138, so the tomb's contrast against the city at about 1 km is under 1.3:1, and it reads as a fog bank rather than a clear Aegean afternoon. FIX: for shot 1, `fog=(FOG_DAY far0 × 1.6, maxf 0.7)`, and −0.2 EV. Target: p5 about 70, with the tomb face against the shade at ≥ 2:1.

## 06 Colossus of Rhodes — score 8/10
r4 status: coda cool shade **PARTLY**. `CodaSkyFill` (#7890C8, 7000 W) and `sky_bg` 0.07 moved the shaded paving to 48/47/47. That is neutral, not cool, as the notes admit. Coda head reading as gold **FIXED**: it is green like the torso, with a narrow rim.
- [minor] Shot 7: because a light-only fix cannot overcome the warm paving bounce, do it in the grade. Put a coda-only Color Balance (lift) node with lift B +0.025 and R −0.01 (or offset/power on shadows only). This leaves the sunlit stucco at 2600 K untouched and gives shaded paving about 44/48/56.
- [minor] Shot 1 @0177: 10.1 % crushed (6.2 % at 0096), rows 290–390: the near galley hulls and the quay edge are pure black under a bright dawn sky. Pre-dawn silhouettes are right, but hull planking should hold at about 12–20. FIX: ramp exposure +0.35 → +0.6 over frames 96–192, or add a camera-invisible 2 × 12 m, 4500 K card at 80 W low on the quay, facing the hulls (skylight off the water).

## 07 Lighthouse of Alexandria — score 8/10
r4 status: shot-5 flame gradient **PARTLY**. It now has tongues, gaps and orange tips, but the core was lost (see below). Shot-5 opening crush **FIXED**: 3.7 % at 0014, with the floor at p50 29. Shot-6 slope break **FIXED** (smoothstep and a B-spline ramp; the red channel rises smoothly). The 32 transparent bounces are a good catch.
- [minor] Shot 5 @0084/@0155: the fire has lost its hot core. The brightest pixel is 255/246/235 on only 3 px, and the brightest 1 % is 230/219/201, so at the climax it reads as a pale cream ghost flame and will not trigger bloom at final. In r4 the core was clipped and correct. FIX: keep the new gradient, but raise the core emission strength ×2.5 in the lowest 25 % and the centre (heat > 0.75) and keep the orange tongues at 0.4×. Target: 0.5–1 % of the fire area ≥ 250, with an orange envelope at 200–230 R.
- [minor] Shot 2 (all frames): with the sky band now gone, the top 12 % of the frame is the `Hinterland` haze, and its brightness runs the wrong way. It is 125 at the frame top and darkens to 96 just behind the city, while the far city edge itself is 140. Farther ground reads darker than nearer ground, which is inverted aerial perspective, and it shows as a flat brown stripe. FIX: give `Hinterland` an albedo or fog ramp so that its near edge is ≥ 145 (matching the city's far edge) and it lightens toward the top (about 160). Or raise the fog density on that plane only.

## 08 Walls of Babylon — score 8.5/10
r4 status: shot-3 glaze **FIXED**. The wall top is 67/110/174, against the 55/95/175 target, and it now reads as lapis. The same street wall in shot 7 is 43/81/138, so the shot-only darkening causes no continuity jump. Shot-6 high key **FIXED** (preview mean 178; final 173 per the notes, not clipped).
- [minor] Shot 2 @0018: 6.2 % crushed (4.7 % in the top third), at the base of the shaded east wall (x 850–918) and the lower left. In a 10 m-wide street, the shaded wall should be filled by the sunlit opposite wall, as the 66/45/31 mid-wall patch shows. FIX: +0.25 EV over frames 1–40, or a camera-invisible 2 × 20 m, 3500 K, 150 W bounce card along the sunlit wall, facing across the street.

## Cross-cutting issues (toolkit-level)
- **The fog regressions were handled well.** Two scene builders found toolkit regressions, and both fixes are now in lib: the per-frame keyed near-ground ramp (crane shots) and `VIS_HORIZON_MIN` (river banks). Low-camera horizons remain the one case the clamp cannot reach (01 shot 3). Accept it, or add a low "ground haze" term that acts on ground within 1° of the horizon.
- **The aureole is fixed** (`set_sky_bg` / `_aureole_update` compensate). 05 shot 6 is now smooth.
- **[minor] Emissive fire has no shared material.** 04 and 07 each rebuilt flames, and each got one half right: 04 has a hot core with opaque tips, and 07 has graceful tips with no core. FIX: add a toolkit `flame_mat(heat_noise, core_strength, tip_alpha)` with both behaviours: core ≥ 1.5× the clip level, tips transparent orange, and edges faded by facing. Use it in 04, 07 and any lamp.
- **[minor] Shade colour is left to chance.** Cool-shade problems are now the most common light issue (01 s6, 06 s7; 02 s4 the other way round). Warm-albedo ground bounce cancels the sky tint. FIX: add a per-shot shadow-lift tint to the toolkit's compositor grade (`W.grade(shadow_tint=(r,g,b), amount)` on a luminance key below about 0.25). Then the skylight colour can be set directly instead of with huge fill cards.
- **[minor] Fill-card stacking.** 02's gallery shows that adding a camera-invisible card to fix each measured patch slowly flattens a space. Check every interior fill against a frame contrast budget (p95/p5 ≥ 3 for interiors with direct sun).

| Film | r3 | r4 | r5 |
|---|---|---|---|
| 01 Great Pyramid | 7 | 7.5 | 8 |
| 02 Hanging Gardens | 7 | 8 | 7.5 |
| 03 Statue of Zeus | 6 | 7 | 8 |
| 04 Temple of Artemis | 7 | 7.5 | 8 |
| 05 Mausoleum | 7.5 | 7.5 | 8.5 |
| 06 Colossus of Rhodes | 8 | 8 | 8 |
| 07 Lighthouse of Alexandria | 6.5 | 7.5 | 8 |
| 08 Walls of Babylon | 7 | 8 | 8.5 |
| **Mean** | 7.0 | 7.6 | 8.06 |
