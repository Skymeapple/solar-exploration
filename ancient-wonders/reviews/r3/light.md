# light review — round r3

Method: I viewed all eight r3 contact sheets and the critical stills at full size. On all 159 stills I measured mean luma, clipped (≥250) and crushed (<8) fractions, p5/p95 and mean RGB. I sampled pixel columns across every horizon I had flagged and patch-sampled materials (ivory, gold, bronze, glaze, fire, paving). Every r2 item was checked against the scene source and `lib/wonders.py`. Caution for later reviewers: the image viewer brightens dark stills noticeably. For example, film 05's shot-6 horses *look* lit but measure 42–52. Every value judgement below comes from the numbers, not from viewing. Nothing was edited or rendered.

## 01 Great Pyramid — score 7/10
r2 status: horizon seams in shots 4/6 **PARTLY** (the dark seam line is gone, but there is still a hard saturated edge). Sun-disc bloom **NOT** (deferred to the final bloom). Shot 2 contre-jour **FIXED** (−0.75 EV is in source; 0120 mean 136). Pyramidion glint is dropped from the notes, which is accepted.
- [major] Shots 4 and 6: the far desert still meets the sky as a hard, saturated step. Shot 4 @0221, x=100: sky 164/150/137 → ground 151/129/108 → 152/111/77 within 4 px. Shot 6 @0265, x=900: sky 206/184/160 → 189/156/121 within 4 px. The probe fix works, but from ground or quarry height the terrain edge is only 3–5 km away. `FOG_DAY` far=(6000, 16000) with maxf 0.62 never engages there, so the horizon sand keeps its full saturation. FIX: for shots 3–6, pass `fog=dict(FOG_DAY, maxf=0.8, far=(2200.0, 5000.0))`. Target: ground within 0.5° of the horizon within ±8 levels of the sky and with blue/red ≥ 0.8.
- [minor] Shot 2 @0020: 11.6 % crushed (p5 = 3). The palm and acacia crowns are pure black, although they stand over sand with an albedo of about 0.5. Real crowns here would get strong ground bounce. FIX: open the exposure +0.3 EV over frames 1–60 and ease it back, or give the tree templates a backlit translucency of 0.25.
- [minor] Shot 4 @0020 (quarry): the shaded floor measures 58/60/55, a neutral grey. It sits 13 m below sunlit limestone faces at 165/125/87, so it should pick up a warm bounce. FIX: add a camera-invisible 3500 K area light, 60×20 m at about 2000 W, on the sunlit bench face, facing the shaded floor. Or raise the diffuse bounces to 4 for this shot.

## 02 Hanging Gardens — score 7/10
r2 status: terrace crush **FIXED** (2.8–3.4 % <8, mean 79–86, `WalkFill` 1500 W + `WalkFillLow` 900 W confirmed). Gallery monochrome **PARTLY**. Shot 1 horizon **FIXED** (233 → 222 over 3 px). River glint **NOT visible** (the notes admit this; acceptable).
- [major] Shot 4 (gallery) @0108: the arch-side wall measures **166/93/1**. Its blue channel is crushed to zero, which is an out-of-gamut orange. It reads as flat paint and has no visible cool fill, although `ArchSky` 400 W lights stand right next to it. The cool lights face the opposite wall (238/215/193), which they make cream. FIX: reduce the gallery brick saturation by about 30 % (about #B98A5E). Turn two `ArchSky` lights 180° (or add a 6500 K 300 W card on the opposite side) so that the arch wall gets sky-coloured light. Target: blue ≥ 35 on that wall.
- [minor] Shot 7: a hard clipped wedge at the left frame edge (x 0–55, y 112–194, 0.9 % at 0166) from the sun just out of frame. FIX: pan 3° right, or −0.2 EV over the last 60 frames.

## 03 Statue of Zeus — score 6/10
r2 status: notes vs source **FIXED** (the "Current values" section now matches the code: Ivory #E2D2AE, SSS 0.2; HeadKey 110 W above-front; PoolBounce 180 W). Ivory/gold separation **FIXED**: chest 145/105/65 against gold beard 105/56/2. Interior darkness **NOT fixed**. Inlay confetti **PARTLY** (smaller, but still scattered).
- [major] Shots 3, 5 and 6 are still heavily crushed: 3@0084 16.4 %, 5@0132 14.6 %, 5@0243 18.5 %, 6 12–13 %, with means 40–55. The crush sits in the **ceiling** (top third 25–35 % <8; coffers measure 20/5/0) and the floor (32/14/6). `INT_EXPOSURE` 0.9 lifted the statue, but nothing lights the roof. A cella lit by a sunlit door and a pool of oil would show a readable warm ceiling. FIX: `CeilingSkyBounce` 28 → about 200 W, made broad (8×30 m, facing up, camera- and glossy-invisible). Ceiling albedo to at least 0.35 (about #8A6A4A painted wood). Target: crush below 5 % in every interior shot.
- [major] Shot 3: exposure pumps. Means are 82 → 40 → 59 at 0014/0084/0155, because the key (60, −0.6) holds the exposure low while the camera is already inside. FIX: re-key to `[(1, -0.8), (40, -0.5), (96, 0.5), (168, 0.9)]` so the eye adapts as the camera crosses the threshold, not afterwards.
- [minor] There is still no readable sun shaft or patch from the door in shots 3–5 (I found no region above 200 on the floor). FIX: confirm that the door opening lies on `SUN_AZ` 86° / `SUN_ELEV` 18.5°. If it does not, add a 2.5×5 m spot-shaped "SunPatch" area light (5500 K) through the door onto the floor in front of the pool.
- [minor] Shot 5 @0132: the inlays still read as evenly scattered dots. FIX: cluster them into rosettes, as in r2.

## 04 Temple of Artemis — score 7/10
r2 status: altar fire **PARTLY**. Sekos statue **FIXED** (gold reads; `GoldReflector` 10, StatueKey frontal-high confirmed). Dusk plain **FIXED** (+0.3 EV is in source; 0199 mean 90).
- [minor] Shot 3 @0020: the flame colour is now right (saturated, 210/95/20 tips → 240/140/90 base), but its brightest pixels (about 245) sit at the level of the sunlit marble beside it (230–240). Nothing in it is near-white, so it reads as an orange paper cut-out. FIX: in `FlameCore` add a narrow yellow-white base (#FFE2A0) at strength 8 and alpha gain 2.4, covering the lower 30 % only, so that a few dozen pixels reach 250+ and bloom.
- [minor] Shot 2 @0014: 13.6 % crushed (mean 32) on the opening backlit reed wall. FIX: +0.4 EV over frames 1–40, easing to 0 by frame 80.
- [minor] Shot 5 @0243: 8.8 % crushed under the pteron ceiling. FIX: +0.25 EV keyed over the last 80 frames, or a camera-invisible warm ceiling bounce of about 300 W.

## 05 Mausoleum — score 7.5/10
r2 status: shot 6 sun disc **NOT** (still a hard 255 core, r ≤ 6 px, then straight to 173). Orbit flat faces **PARTLY** (−0.3 EV is in source, but p95 still reaches 239 at 0155). The quadriga silhouette holds (horses 42–52 against sky 118–170).
- [minor] Shot 2 (new avenue shot): high-key and washed. Mean 180–185, p95 246–247, and the sky near the top edge is at 250. FIX: −0.35 EV for this shot, or `sky_bg` −20 %.
- [minor] Shot 5 @0155: both faces of the tomb stay within about 15 levels of each other. FIX, unchanged from r2: end the orbit about 15° further, so that the east face turns into shade.
- Shot 6 disc: see cross-cutting.

## 06 Colossus of Rhodes — score 8/10
r2 status: shot 1 brightness **FIXED** (mean 128–130). Coda bronze **FIXED** (`BronzeWeathered` #8A6A48 rough 0.45, verdigris patina, `RuinRimLight` linked to the bronze; it measures 40/30/20 with green patches, against 21/13/9 in r2).
- [minor] Shot 7: the whole plaza and the ruin sit in shadow at about 50 (neutral grey) under an orange sky (144/86/47). Neutral is acceptable, but the shade should lean cool from the open zenith. FIX: shift the sky tint (or a large camera-invisible fill) toward #8FA2C8 so the paving reads about 46/50/58.

## 07 Lighthouse of Alexandria — score 6.5/10
r2 status: shot 2 flat band **PARTLY** (the band is still there, now 28 px of 136/124/126 with zero gradient, plus a darker line at the true horizon, 131/116/119). Fire tongues **PARTLY**. Shot 7 pale band **FIXED** (smooth deep-blue gradient, 11/47/105 → 32/57/121).
- [major] Shot 5 @0084/0155: **the fire is darker than the stone it lights**. The fire peaks at about 200/120/40 (luma about 130), while the entablature underside it illuminates measures 222/117/38. An emitter can never read darker than a diffuse surface it lights. That is the main reason the flame looks like a dull orange egg. FIX: raise the lantern flame emission about 3× (core about 245/215/150 after the view transform) **and/or** lower the fire point light by about 40 %. Add a hot yellow-white inner tongue.
- [major] Shot 5 @0014: **37.6 % crushed**. The colonnade measures 3/1/2, which is pure black against the sunset at sun −4°. At blue hour the zenith sky still lights stone. FIX: +0.8 EV over frames 1–30, easing to 0 by the time the hearth reaches full, plus a camera-invisible 8000 K fill of about 400 W from above the cap.
- [minor] Shot 2: the band is acceptable as sea haze, but the zero gradient and the dark line over it look synthetic. FIX: add the elevation term to the far ramp (sample the probe at 0.15° and 1.5°, mix by the view-ray Z), or reduce the cap from 0.92 to about 0.8 for this shot.

## 08 Walls of Babylon — score 7/10
r2 status: glaze sheen **PARTLY**. Coat 0.5 at coat roughness 0.08 is in source, and the facet tilt drives the coat normal. Shot 5 now shows a believable brick-by-brick sky sheen (p50 98, p99 114). But no frame shows a single specular glint: shot 3 in sun has p99.9 165 against a median of 137. Canyon crush **FIXED** (6 %, opens at +0.9 EV). Pavement **FIXED** in shot 4 (shaded, about 99), but see shot 6.
- [minor] Shot 3: in the sunlit Processional Way, the glaze reads pale periwinkle (89/134/188) because of the grazing sky reflection, rather than deep lapis. FIX: lower `glaze_wall` coat to 0.25 and raise its `rough` 0.32 → 0.4 so the grazing Fresnel sheen drops. Move the camera 2–3 m off the wall so the view angle is under 70° from the normal.
- [minor] No glint anywhere: the geometry (sun az 105° on a N–S street) never puts the mirror direction into a camera. FIX: in shot 4's tilt-up, place the camera on the east side of the forecourt so the forward-gate tower's south-east return face (sunlit) reflects toward it. ±3° facet tilt then gives travelling sparkles over 2–3 s.

## Cross-cutting issues (toolkit-level)
- **The probe contamination is FIXED.** `_horizon_probe` now sets `world_mr` From Max to 1e-7 and disables the sun disc during the probe. The seam at north is gone from all films.
- **[major] For ground-level shots, the far-ramp start (5–6 km by default) lies beyond the terrain horizon.** Near-ground cameras therefore never get the convergence, and horizons stay hard and saturated (01 shots 3–6; check 03 shot 1 and 05 shot 2 as well). FIX in `set_fog`: when the camera is under 50 m, clamp `far0` to `0.7 × horizon_distance` (horizon distance ≈ 3570·√h m) and `far1` to `1.6 × horizon_distance`.
- **[minor] The far ramp has no elevation term** (only the cap moved from 1.0 to 0.92). This still gives zero-gradient bands from high aerials (07 shot 2).
- **[minor] The sun disc is a hard 255 disc with no aureole** (01 shot 6, 05 shot 6: 255 at r=6 px, 173 at r=10). The final bloom must be checked on these two shots specifically. If the bloom threshold is above 1.0, add a compositor Glare (Fog Glow, threshold 0.9, size 8) for shots that show the disc.
- **[minor] `fog_sync` still keys only on sun, sky strength and world, and runs once per shot.** render.py does not call `frame_set(f0)` first. This is harmless now, but 06 shot 2 animates the sun.
- **Notes accuracy has improved.** The notes for 02, 03, 06 and 08 matched the source on every light value I checked.

| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 7 | 7 |
| 02 Hanging Gardens | 5 | 7 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 7 | 7 |
| 05 Mausoleum | 7 | 7.5 |
| 06 Colossus of Rhodes | 7 | 8 |
| 07 Lighthouse of Alexandria | 7 | 6.5 |
| 08 Walls of Babylon | 6 | 7 |
| **Mean** | 6.5 | 7.0 |
