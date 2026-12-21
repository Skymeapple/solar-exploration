# light review — round r4

Method: I viewed all eight r4 contact sheets and the critical stills at full size. On all 159 stills I measured mean luma, clipped (≥250) and crushed (<8) fractions, p5/p95/p99.9, mean RGB and top-third crush with PIL/numpy. I sampled pixel columns across every horizon flagged in r3, radial profiles around each visible sun disc, and patches on materials and shadows (quarry floor, gallery walls, ivory/gold, oil reflection, fire, glaze, paving). Every r3 item was checked against the stills and the scene source or `lib/wonders.py`, not the notes alone. The viewer brightens dark frames, so every judgement below comes from the numbers. Nothing was edited or rendered.

## 01 Great Pyramid — score 7.5/10
r3 status: hard horizon in ground shots **PARTLY** (`fog_near_ground` clamp in toolkit). Shot-2 crowns crush **NOT** (8.1 % <8 at 0020; the notes accept this). Quarry bounce **FIXED** (shaded floor 56/51/41, warm, against 58/60/55 neutral in r3). Sun disc **FIXED**: shot 6 now has a real aureole (255 core, 248 at r=10, 242 at r=30).
- [minor] Shot 3 @0144, x=150: the horizon is still a step. Sky 219/199/178 → 190/164/139 → 185/149/114 in 4 px, so the ground just under the horizon is at b/r 0.62 (target ≥0.8). Shot 4 @0221 is now acceptable (150/145/139 → 145/123/109 over 6 px). The clamp works, but this camera is only about 2 m up (D ≈ 5 km), and the far band is a sand dune field about 2–3 km out that sits inside `far0n` = 0.7·D. FIX: in `fog_near_ground` use `n0 = min(f0, 0.4*D)` and `n1 = min(f1, 1.0*D)`. Or for shot 3 only, pass `fog=dict(FOG_DAY, maxf=0.8)`, so that ground within 0.3° of the horizon reaches ±10 levels of the sky.
- [minor] Shot 2 @0020: 8.1 % crushed and p5 4.9 in the backlit palm and acacia crowns (100–300 × 100–200 patch, p50 12). FIX, unchanged: +0.3 EV over frames 1–60, or `translucency` 0.25 on the crown cards.

## 02 Hanging Gardens — score 8/10
r3 status: gallery wall out of gamut **FIXED**: the arch wall measures 168/110/49 at 0108 (r3: 166/93/1), and blue is ≥30 everywhere (`ArchSkyB` cards confirmed in source). Shot-7 sun wedge **FIXED** (0 % >250 at the left edge; 1.2 % clip is now the sun glow at the top-left, which is acceptable).
- [minor] Shot 4: the gallery is still one hue. Its mean is 191/145/99 at 0018 and 0108, and the only contrast is the sun patches (219 vs 139 wall luma). The floor and vault never go cool, so the space has no light/shade temperature split. FIX: add a 6500 K term to the floor bounce. Either put one more camera-invisible `ArchSkyB`-type card (200 W, 4×2 m) facing down at the vault crown every second bay, or tint the floor to #C9B9A0 so it reflects the cool fill.
- [minor] Shot 7 @0188: 2.6 % crushed in the garden mass. As a silhouette against the dusk this is acceptable; it is listed only to keep it below 3 % after grading.

## 03 Statue of Zeus — score 7/10
r3 status: interior crush **FIXED** (2.0–5.8 % <8, against 12–18 % in r3. `CeilingSkyBounce` is 200 W on 26×8 m, and the ceiling is #8A6A4A). Shot-3 exposure pumping **FIXED**: means are 88 → 72 → 87 (r3: 82 → 40 → 59) with keys −0.8/−0.5/+0.5/+0.9. Inlays are rosettes **FIXED**. Door sun patch **NOT**: the notes say "not done". A 70 W `SunPatch` exists but lights nothing visible.
- [major] Shots 3–5: there is no direct sun in the cella, which is physically wrong for this setup. `SUN_AZ` 86° / `SUN_ELEV` 18.5° puts the sun 4° off the axis of an east door 4.7×9 m. The top-edge ray reaches the floor about 27 m inside (9 m / tan 18.5°), so a 4.7 m-wide slab of hot sunlight should run from the threshold across the floor, the pool and the base. Shot 2 shows the façade in full frontal sun, and then the interior shows none. I found no floor pixel above 200 in shots 3–7, and the pool reflection is lamp-lit only (patches 81/45/14). FIX: first check whether the pronaos/pteron ceiling slab occludes the sun (ray from door top → (CX1+10, 0, SZ+12.3)). If it does, the geometry is fine but the setup is not: lower `SUN_ELEV` to 12° for shots 3–5, or set the porch ceiling slab `visible_shadow=False` for the sun only. If you keep the fake, rebuild `SunPatch` as a 4.5×9 m area light at the door plane, rotated to `-sun_d`, spread 8°, about 1500 W at 5000 K. Target: floor patch luma 220–240, against about 90 for the floor around it, with a soft edge.
- [minor] Shot 4: 5.2–5.8 % crushed (p5 6.8), mostly in the black Eleusinian stone and the pool depths. This is just over target. FIX: `PoolBounce` 180 → 260 W, or +0.15 EV for shot 4.

## 04 Temple of Artemis — score 7.5/10
r3 status: altar flame **PARTLY**. `hot_base=8` is in source, and 191 pixels reach 250 in one channel (max 255/231/218), but no pixel reaches luma 245. Shot-2 crush **FIXED** (1.8 %, mean 49). Shot-5 pteron ceiling **PARTLY**: total crush is 2.2–2.9 %, but the top band at 0243 still has p5 5 and 5.6 % <8.
- [minor] Shot 3 @0020: the fire still reads as three faceted orange cones with a paler base. Inside it the luminance is uniform, and it never becomes the brightest thing in a sunlit marble court (marble 230–240). FIX: raise the `hot_base` emission strength from 8 to 20 over the lowest 35 %, and add a noise-driven alpha gradient (fade the tips to 0). Add a camera-invisible 2000 K point light at the flame (150 W) so the priests' white robes facing it pick up a visible warm lift.
- [minor] Shot 5 @0243: the coffers at the top edge sit at 0–10. FIX: a camera-invisible 3500 K area light, 20×6 m at 300 W, facing up under the pteron ceiling, active over the last 80 frames only.

## 05 Mausoleum — score 7.5/10
r3 status: shot 2 high-key **FIXED** (mean 162, p95 243; −0.35 EV in source). Orbit face separation **NOT, changed**: the orbit now ends with both faces in shade. Shot-6 sun disc **NOT**: a 255 core to r≈8, then a straight drop to 205 at r=15, with no aureole. 01 got an aureole and 05 did not, because shot 6 runs at `sky_bg` 0.06 and −2.3 EV.
- [minor] Shot 5 @0155: both visible faces measure 115/119/124 and 120/114/110, against sunlit paving at 217 and sky at 239. The hero is the darkest large object in a washed, high-key frame, and it reads as a grey cut-out. FIX: end the orbit 20–25° earlier, so that one face is at grazing sun (about 190) and the other in shade (about 110). Or keep the path and apply −0.4 EV over the last 60 frames, so that the sky drops below 225.
- [minor] Shot 6: the hard disc is right above the quadriga for the whole shot. FIX: in the shot-6 setup, after setting `sky_bg`, multiply `W.S['aureole_str']` by 1/0.06×0.13 (≈2.2) so the aureole survives the lowered background. Or add a compositor Glare (Fog Glow, threshold 0.9, size 8) for this shot only. The horse values (70–80 against sky 120–175) are right; keep the silhouette.

## 06 Colossus of Rhodes — score 8/10
r3 status: the coda shade is **NOT** cool. The paving in shadow measures 58/56/53 and 67/60/56 at 0096, which is neutral to warm under a sky with an open zenith.
- [minor] Shot 7: the shade still carries no skylight colour. FIX, unchanged: tint the world fill / sky toward #8FA2C8 for this shot (or add a 6500 K camera-invisible 20×20 m card at about 600 W, 30 m up). Target: shaded paving about 46/50/58.
- [minor] Shot 7: the fallen head and crown (rays up to 221/131/74, warm gold) read as polished bright metal, while the torso beside them is uniform teal verdigris. The ruin reads as two materials. FIX: give the head the `BronzeWeathered` + patina mix (patina mask 0.5–0.7), and keep only a thin warm sun rim on the upper curls.

## 07 Lighthouse of Alexandria — score 7.5/10
r3 status: the fire is darker than the lit stone **FIXED**: the core now reaches 255/204/164, and the entablature underside is 185/94/32. Shot-5 opening crush **PARTLY**: 37.6 % → 12.4 % at 0014. The hearth and floor area still measure p50 12, and the near column p50 17. Shot-2 haze band **FIXED**: the `Hinterland` plane gives a smooth 136 → 124 → 111 ramp over rows 52–78, with no dark line.
- [minor] Shot 5 @0084: the flame is now hot but reads as a pale peach blob (core 255/204/164 on almost all of its area). It has no orange-red outer envelope and no dark gaps between tongues. FIX: drive the emission colour by height and edge. #FFE4A6 in the lower 30 % and the centre, #FF7A1E toward the tips and edges, alpha-faded tips. Keep the core strength and drop the outer tongues to about 0.4× so the gradient reads.
- [minor] Shot 5 @0014: still 12.4 % crushed. FIX: extend the +0.8 EV hold to frame 40, and raise `BlueFill` from 400 to 700 W so the hearth floor and bowl read at about 25–35.
- [minor] Shot 6 (all frames): the sky shows a slope break at row ≈ 85. The red channel is flat at 22 from rows 0–80, then rises linearly (34 → 130 by row 240), which reads as a straight mauve band under the blue at 150 mm. FIX: smooth the world horizon-glow term (`_fill_world_ramp` / the dusk glow gradient) with a smoothstep over about 3° instead of a linear start. Or render shot 6 with the glow scaled 0.7.

## 08 Walls of Babylon — score 8/10
r3 status: glaze glint **FIXED**: shot 4 @0020 shows a field of brick-by-brick specular flashes on the east flank of the west tower (0.6 % >250), and it is convincing. Shot-3 periwinkle glaze **PARTLY**. `glaze_wall` is now coat 0.25 and rough 0.4 (verified in source), but the sunlit wall still measures 96/136/189 (r3: 89/134/188), against a base colour of #1F4FA0.
- [minor] Shot 3: the Processional Way walls read as pale cornflower rather than lapis. The shaded gate in shot 4 (43/74/120) shows that the material itself is right. The sheen comes from the grazing view: the dolly is about 80° from the wall normal for most of the frame. FIX: for shot 3 only, set the `glaze_wall` coat to 0.1 and specular to 0.3. Alternatively, move the dolly line 3 m further from the wall and pan the camera 10° toward it. Target: sunlit wall about 55/95/175.
- [minor] Shot 6 @0199: high-key paving (209/192/178, p99 212, frame mean 183) after the blue gate. This is not clipped but sits next to it. FIX: −0.2 EV over the last 60 frames of shot 6.

## Cross-cutting issues (toolkit-level)
- **The near-ground fog clamp is FIXED in principle.** `fog_near_ground` clamps `far0n/far1n` to 0.7·D / 1.6·D only for rays at or below the horizon, which is a good design. For cameras under about 5 m, though, the visible ground horizon (dunes, low relief) sits well inside 0.7·D, so the step survives (01 shot 3). FIX: use `0.4·D / 1.0·D`, or scale the factor with h (0.4 at 2 m → 0.7 at 50 m).
- **The aureole is FIXED** in `sky()`. But any scene that lowers `sky_bg` after `sky()` also scales the aureole down (05 shot 6). FIX: have `_aureole_update` read the current `sky_bg` strength and compensate, or expose `W.set_sky_bg(v)` that rescales `aureole_str`.
- **[minor] There is still no elevation term in the far ramp** for aerial shots. 07 was fixed with geometry (the `Hinterland` plane), not in the toolkit. Watch any new aerial for zero-gradient bands.
- **[minor] The dusk world glow has a linear start** that produces a visible slope break at long focal lengths (07 shot 6). Use a smoothstep.
- **Sun-through-door interiors.** 03 is the only interior with a sun axis through an opening, and it is the one place where the light is factually wrong. A toolkit helper `sun_patch(opening_obj)` that builds a matched area light from `sun_vector` would prevent this recurring.

| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7 | 7.5 |
| 02 Hanging Gardens | 7 | 8 |
| 03 Statue of Zeus | 6 | 7 |
| 04 Temple of Artemis | 7 | 7.5 |
| 05 Mausoleum | 7.5 | 7.5 |
| 06 Colossus of Rhodes | 8 | 8 |
| 07 Lighthouse of Alexandria | 6.5 | 7.5 |
| 08 Walls of Babylon | 7 | 8 |
| **Mean** | 7.0 | 7.6 |
