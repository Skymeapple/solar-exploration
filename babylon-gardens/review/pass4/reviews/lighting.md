# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 4

Reviewer: Lighting / Look-Development (same speciality as passes 1–3)
Material: `review/pass4/hanging_gardens_pass4.mp4`, the contact sheets, all raw render frames (`scratchpad/pass4/shot*/`, measured every 0.5 s), and 23 diagnostic stills from `tools/preview.js` on port 8264.
Scratch: `/tmp/claude-0/s/256094680244/scratchpad/rev4_lighting/`. Stills are in `d1/`–`d3/`, views in `v1–v3.json`, crops in `c_*.png`, comparisons in `cmp_*.jpg`, and the luminance script is `stats.py`. For the what-ifs I ran a scratch copy of the project (`rev4_lighting/proj/`). In that copy, `renderAt(t, overrides)` and `renderView` accept `sunAz`, `exposure`, `black` and `white` overrides, and `grade` has a `uWhite` uniform. It also uses a separate moat material. Nothing in the project tree was changed.
Code read: the diff of `f0d1e15` (pass-4 fixes) for `camera.js`, `main.js`, `water.js` and `textures.js`, plus the current `main.js` (sun, env, grade, frameShadow).

## 1. Scores

| Area | Pass 1 | Pass 2 | Pass 3 | **Pass 4** | Verdict |
|---|---|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | 6 | 7.5 | **8** | The s5 cheat is now 260° in both s5a and s5, so the two angles of the summit share one sun. The new contre-jour reverse (s5a) makes the cheat *motivated*: we see the sun low in the WSW down the arbour axis, then cut round to the party lit by it. The 11° azimuth jump at the 37.5 s cut can't be seen, because s5a looks into the sun and s4 doesn't. s6 now eases 260° → ~250° over 48–54 s, before any sky is in frame. `envT: 42` makes the s6 opening IBL identical to s5. Small residual: every s6 env is built with the sun elevation at t = 42 (4.85°), while by 56 s the direct sun is at 3.8°. That is invisible in practice. |
| (b) Shadow quality | 4 | 6 | 7 | **7.5** | s5a has the best shadow image in the film. Long raking post, tree and figure shadows run toward the lens and converge correctly on the sun's position. The party is finally grounded there (39.5 s). Remaining: in the s5 front the sun is behind the camera at 4.6° elevation. On the horizontal paving N·L is only about 0.08, so sun and shade differ little, and the figures have **no readable contact shadow** (crop `c_s5_feet.png`, 46.5 s). There is still no AO (a deliberate deferral). PCFSoft still ignores `radius`. The shadow camera is still not texel-snapped. |
| (c) Ambient / fill / exposure | 4 | 5 | 5 | **6.5** | The clipped glaze is gone: s5 has 0 % of pixels above 245, against 0.19–0.35 % before. s5 → s6 is seamless (1.28 → 1.28). The s6 trough is shallower but **still misses target**: %<20 peaks at 25 % at 50.5 s (pass 3: 40 %), and p50 bottoms at 32 (pass 3: 25). The black point is in the code but has almost no measurable effect: s1 p5 is 37–55 against 39–59, and **p99.5 is still ≤ 200**. The real limit is the highlight end (N3 below). |
| (d) Reflections | 4 | 6 | 7 | **7.5** | Glaze is no longer a sun mirror. s5 glaze reads (111,113,151). The river is unchanged and good: soft fresnel, correct quay contact line, reed reflections free of speckle. The env RTs are now disposed. **New:** the inner moat (`MOAT2`, x 470 → 14 000) is a 13.5 km sheet of roughness-0.04 water. It draws a bright white "laser line" to the vanishing point right under the end title (54–58 s): peak 206–224 against 172 around it. The pass-3 N7 streak was this moat, and it is now longer. |
| (e) Atmospheric perspective, haze, clouds | 6 | 6 | 7.5 | **8** | The s5a contre-jour gives the film its first veiling-glare, sun-in-haze image, and it is lovely. The horizon blend still holds: 56 s column 150 → 187 at the horizon, ground 178 → 107 below, no band. Minor: bloom on the bright sky turns the left cypress at 38–42 s into a milky smear with no texture over a 150 px band. The moat line punctures the haze under the title (N1). |
| (f) Material response | 5 | 6 | 6.5 | **7** | Cypress core is lifted to (0.075,0.11,0.065), and the 56 s wide cypresses are no longer black holes. The leaf atlas shade range is narrowed (0.78–1.12), so striping is softer. The cascade sheets still read well. Remaining: under frontal sun the pavilion glaze shows bright **horizontal course highlights with no head joints**. It reads as corrugated sheet or venetian blinds directly behind the king for 6 s (N4). The glazes still take the ground-tinted IBL (`envExplicit` not set). Skin and cloth are still plain Standard materials, and there is no rim light on the backlit figures in s5a. |

**Overall: about 7.4 / 10 (pass 1 about 4.8, pass 2 about 5.8, pass 3 about 6.8).** The pass-3 glare problem is solved, and solved elegantly: the s5a reverse turns the cheat into a motivated contre-jour. The s5 key is healthy (sunlit wall 183–191, robes 186). This is close to a final grade. Two items remain must-fix, because they are visible defects in the last 10 s: the s6 rise still dips too dark, and the moat line sits under the title. The rest is polish.

### Luminance per shot (raw frames, Rec.709 Y, 0–255)

| t (s) | p1 | p5 | p50 | p95 | p99.5 | % < 20 | % > 245 |
|---|---|---|---|---|---|---|---|
| 0.5 / 4.5 / 8.5 (s1) | 25–33 | 40–54 | 152 | 183–188 | 196–200 | 0.1–0.3 | 0 |
| 9.5 / 13.75 / 18 (s2) | 26–48 | 46–66 | 105–148 | 185–190 | 195–199 | 0–0.2 | 0 |
| 19 / 23 / 27 (s3) | 39–40 | 55–56 | 123–135 | 188 | 207–208 | 0 | 0 |
| 28 / 32.5 / 37 (s4) | 18–22 | 24–37 | 93–106 | 186–198 | 201–211 | 0.6 → 2.1 | 0 |
| 37.5 / 39.5 / 41.5 (**s5a**, backlit) | 10–14 | 18–20 | **57–58** | 238–239 | 247–248 | 4.9–6.2 | **1.2–2.2** (sun glare in the sky, acceptable) |
| 42 / 45 / 47.5 (s5) | 10 | 14–15 | 59–62 | 157–159 | 201–204 | 9.2–10.7 | **0** |
| 48 / 49 (s6 start) | 10 | 14–15 | 55–59 | 159–160 | 200–204 | 10–11 | 0 |
| 49.5 / 50 / **50.5** / 51 / 51.5 (s6 rise) | 10–15 | 13–19 | 49 / 44 / **34** / 32 / 47 | — | 194–205 | 10.7 / 15.8 / **25.0** / 16.8 / 7.7 | 0 |
| 52 / 53 / 54 | 12–15 | 17–19 | 53 / 66 / 99 | 178–181 | 194–202 | 6.5 / 10.2 / 8.9 | 0 |
| 56 / 57 (s6 wide) | 19–22 | 28–36 | 133–134 | 183–184 | 199–200 | 1.3 / 0.5 | 0 |

The s5 %<20 (about 10 %) comes almost entirely from the pergola beams in the top third and the shaded posts. The subject key is correct, so I do not count it as under-exposure.

Colour temperature across cuts, measured on comparable objects: s5a cream robe in shade (95,76,44), s5 cream robe in sun (186,142,84), both with B/R about 0.46. Hue is consistent across the 42 s cut. The overall mean shift (s5a 0.65 → s5 0.40) is content: neutral haze in s5a, a sunlit brick wall in s5.

---

## 2. Status of pass-3 findings

| # | Pass-3 finding / top fix | Status | Evidence |
|---|---|---|---|
| Top 1 / N1 | s5 glaze reflects the sun as a clipped sheet (az 268°) | **Fixed** | `s5a_reverse.sunAz 260` and `s5_summit.sunAz 260`. The s5 glaze is (111,113,151) and (111,101,119), with 0.00 % > 245 at every s5 timestamp. The king is still sunlit: robe (140,41,40). |
| Top 2 / N2 | s6 rise dark trough | **Partly fixed** | `sunAzAt` now eases over 6 s, `exposureAt` peaks at 1.48, and the cypress core is lifted. %<20 peak is 40 → **25 %** (50.5 s) and p50 minimum is 25 → **32**. The target (< 12 %, p50 ≥ 45 over 49–53 s) is still missed over 50.0–51.0 s. Holding the sun at 260° gives no gain (`d1/f505_az260`: 26.1 %), because the darkness is the cypress masses, not the sun move. Exposure is the remaining lever (see N2). |
| Top 3 / N3 | s5 under-keyed vs s4 | **Fixed (superseded)** | s5 exposure is 1.28. The 37.5 s cut now goes into the s5a contre-jour. p50 93 → 57 there is a legitimate backlit drop, and the mean RGB hue is continuous (117,104,71 → 90,81,57). The s5a → s5 cut at 42 s is level (p50 58 → 62). |
| Top 4 | AO | **Deferred (deliberate)** | No GTAO, for CPU cost. I accept that for this cut. A cheap substitute for the one place it matters is in N5. |
| Top 5 / N4 | Milky wides; add a black point | **Partly fixed** | `uBlack` is in, with s1/s2 at `black 0.035` and exposure 1.0. Effect: s1 p5 37–55 (pass 3: 39–59), **p99.5 196–200 (pass 3: 193–196)**. The target (p5 ~30, p99.5 ~215) is not reached. The ACES shoulder caps the sunlit brick near 200. Tested: a black point alone at 0.06 with exposure 1.08 moves p99.5 only 198 → 201. A white point is needed (N3). |
| Top 6 / N5 | `updateEnv()` leaks | **Fixed** | `envRTs` disposes `crt`, `crt2` and `skyRT`, and the s2 scene geometry and materials are traversed and disposed. The geometry count stays flat across env rebuilds in my run. Growth only appears when new objects first enter view. |
| Top 6 | `envExplicit` on glazes | Not fixed | Nothing in `architecture.js`. |
| Top 6 | Water distance-LOD normals | Not fixed (low impact) | Only the existing `clamp(80/dist,0.2,1)` on the reflection offset. No visible aliasing at 1920. |
| Top 6 / p2 N5 | Striped leaf atlas | **Partly fixed** | `leafCardTexture` shade range is now 0.78–1.12, and midrib alpha 0.18 → 0.1. Banding no longer catches the eye in the cut. |
| N6 | Shadow-map shimmer risk in s6 (no texel snap) | Not fixed | `frameShadow()` is unchanged. I saw no crawl in the 0.5 s stills, but the camera moves throughout s6, so a frame-diff test isn't conclusive. Still worth the 3-line fix. |
| N7 | Bright line on the far horizon at 54–60 s | **Not fixed, now worse** | Identified: it is the still-water moat. Pass 4 replaced the 3 km moat with `MOAT2` running x 470 → **14 000**. See N1. |
| p1 #15 | No backlit shot | **Fixed** | s5a, 37.5–42 s. |
| p1 #11 | PCFSoft ignores `radius` | Not fixed | Cosmetic now. |
| p1 #16 | Skin and cloth basic | Not fixed | With the sun at 260° the faces are three-quarter lit in s5 (skin (120,47,19)), which is fine. In s5a the figures have no rim light (N6). |

---

## 3. New findings

### N1. MUST-FIX: the inner moat draws a white laser line under the end title (54–58 s)
- **Evidence:** raw frame 56 s (`shot6/f0204`), x 1100–1320, y 255–300. A thin bright line runs from the end of the north wall to the horizon. Peak (224,204,169), Y 206, against a median of 172 around it. It sits directly under "THE HANGING GARDENS" and pulls the eye down the street.
- **Cause:**
  - `buildMoat()` in `water.js` lays `MOAT2` (`layout.js`: `x0 470, x1 14000`) with the shared `stillWater` material: roughness 0.04 and `envExplicit 1.0`, so it reflects the sky-only PMREM.
  - At grazing incidence the fresnel term is about 1, so the strip mirrors the brightest band of the horizon haze.
  - Fog doesn't fully take it out until about 5 km, and the strip continues for 13.5 km.
- **Fix, tested (`d2/f56_moat.jpg`, crop `c_moatfix.png`; the line is gone):** in `main.js`, replace `scene.add(W.buildMoat(stillWater));` with:
  ```js
  const moatWater = W.stillWaterMaterial(); moatWater.roughness = 0.14; moatWater.userData.envExplicit = 0.55;
  anim.push((t) => moatWater.userData.animate(t)); scene.add(W.buildMoat(moatWater));
  ```
  - Also cap `MOAT2.x1` at about 2500 in `layout.js`. Nothing beyond that is ever framed, and a 14 km moat is not historical (flag to the modeller).
  - The garden basins and rills keep the glossy `stillWater`.

### N2. MUST-FIX: the s6 rise is still too dark over 50.0–51.0 s
- **Evidence:** 50.0 / 50.5 / 51.0 s give %<20 of 15.8 / 25.0 / 16.8 % and p50 of 44 / 34 / 32. The film exposure at 50.5 s is about 1.43.
- **What doesn't work:** holding the sun at 260° (`d1/f505_az260`: 26.1 %).
- **What works (tested):**
  - Exposure 1.65 at 50.5 s gives 12.0 %, p50 42, p99.5 212, nothing clipped (`d3/f505_e165.jpg`).
  - Exposure 1.6 at 51.5 s gives 4.5 %, p50 52.
- **Fix:** in `camera.js` `s6_farewell.exposureAt`:
  ```js
  exposureAt: (e) => { const sm = (x) => { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); };
    return e < 0.17 ? 1.28 + 0.4 * sm(e / 0.12) : 1.68 - 0.68 * sm((e - 0.17) / 0.3); },
  ```
  - Resulting values: 49.5 s ≈ 1.40, 50.0 ≈ 1.55, 50.5–51.5 ≈ 1.66–1.68, 52 ≈ 1.54, 53 ≈ 1.15. From about 53 s the curve matches the current one, so the title wide is unchanged.
  - Optional extra lift: raise `hemi.intensity` from 0.05 to 0.12 while `0.05 < e < 0.35`, via a `hemiAt` field read in `render()`.
- **Target:** %<20 ≤ 12 % and p50 ≥ 42 at every frame over 49.5–53 s.

### N3. SHOULD-FIX: the wides' highlights are capped at about 200, and the black point alone can't open them
- **Evidence:**
  - s1 p99.5 is 196–200, s2 195–199, the s6 wide 199–200.
  - With `black 0.06` and exposure 1.08 (`d2/f45_b06_e108`) p99.5 moves only 198 → 201.
  - The ACES shoulder followed by the 0.3 S-curve compresses the sunlit brick into 180–200, so the "golden" walls never actually glow.
- **Fix, tested:**
  - Add `uWhite` to `grade` (uniform default 1) and change the black-point line to `col = max(col - uBlack, 0.0) / (uWhite - uBlack);`. In `render()` set `grade.uniforms.uWhite.value = view.white ?? 1`, and pass `white` through `cameraForShot` the same way as `black` (`whiteAt` for s6).
  - Values:
    - s1: `black 0.07, white 0.88`. Result: p5 55, p50 171, p99.5 **218** (`d3/f45_w.jpg`, comparison `cmp_s1_white.jpg`).
    - s2: `black 0.08, white 0.90`. Result: p99.5 **218**, p5 59.
    - s6 wide: `blackAt` ramp to 0.04 and `whiteAt: (e) => 1 - 0.08*clamp((e-0.3)/0.3)`. Result at 56 s: p5 27, p99.5 216 (`cmp_s6_white.jpg`).
  - Nothing clips in any of these.
- This is the single biggest step from "nice CG" to "photographed golden hour" left in the wides.

### N4. POLISH: the pavilion glaze reads as corrugated sheet behind the king (42–49 s)
- **Evidence:** crop `c_s5_glaze.png` (46.5 s). Each course has a bright top-bevel highlight with no vertical head joints, so the blue panels look like horizontal louvres.
- **Fix:**
  - In `textures.js` `glazedTextures`, when `band:false` and `rows:[]`, draw staggered head joints (brick length about 4× course height) into the height canvas, the same as the plain brick texture.
  - Reduce the bevel normal strength: `M.glaze.normalScale.set(0.45, 0.45)` and `M.throne.normalScale.set(0.6, 0.6)`.
  - Set `userData.envExplicit = 0.9` on `ishtar`, `lions`, `throne` and `glaze`, so the glaze picks up sky blue instead of the brown ground disc (still open from pass 3).

### N5. POLISH: no contact grounding in the s5 front (42–48 s)
- With the sun behind the camera at 4.6°, figure shadows fall straight away and the sun/shade contrast on the paving is about 1.1:1. The hems simply stop on a flat grey floor (`c_s5_feet.png`).
- GTAO is deferred, so use a cheap stand-in: in `people.js` give each figure a ground decal. That is a `CircleGeometry(0.42, 20)` at y + 0.01 with a radial-gradient alpha texture, `MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.32, depthWrite: false })`, scaled ×1.4 along the walk direction. Hide it in s1–s4, where figures are tiny.

### N6. POLISH: s5a contre-jour refinements (37.5–42 s)
- **(a)** The backlit figures have no rim. Add a back-light term to the robe and skin materials: `onBeforeCompile` adding `pow(1.0 - max(dot(N,V),0.0), 3.0) * max(dot(-V, sunDir), 0.0) * 0.35 * sunColor`. It is cheap and only shows in s5a.
- **(b)** Bloom from the clipped sky erases the left cypress texture over about 150 px. Set bloom `threshold` to 0.96 for s5a only (`view.bloomThreshold`), or lower the strength to 0.2.
- **(c)** Optionally set `exposure 1.1` (tested at 1.12: p50 73, >245 1.9 %, `d2/f40_e112`) to soften the 37.5 s step a little. This is a taste call. The current 1.0 is defensible.

### N7. COSMETIC: s6 env sun elevation frozen at t = 42
- `envT: 42` is applied to every s6 envKey, so the IBL, the river `tSky` and the sky-only glaze env keep a 4.85° sun while the direct sun sinks to 3.5°.
- Fix: in `cameraForShot`, set `envT: s.envT !== undefined && ec < 0.05 ? s.envT : t`. That keeps the seamless join at 48 s and tracks the sun afterwards. The effect is invisible today, so do this only if the file is touched anyway.

### Carried over (unchanged, low priority)
- N6 from pass 3 (shadow texel snap in `frameShadow`): `texel = 2*radius/4096`, and snap the light-space x/y of the target to multiples of `texel`.
- PCFSoft `radius`.

---

## 4. Top-6 prioritised fix list

**Must-fix before final**
1. **Moat laser line under the title (N1).**
   - In `main.js`, give the moat its own `stillWaterMaterial()` with `roughness 0.14` and `userData.envExplicit 0.55`.
   - In `layout.js`, cap `MOAT2.x1` at about 2500.
   - Tested: the line under "THE HANGING GARDENS" (54–58 s) disappears.
2. **Finish the s6 rise exposure (N2).**
   - In `camera.js`, set `s6_farewell.exposureAt` to `e<0.17 ? 1.28+0.4*sm(e/0.12) : 1.68-0.68*sm((e-0.17)/0.3)`.
   - Tested at 50.5 s: %<20 goes 25 → 12 % and p50 34 → 42. At 51.5 s: 4.5 %, p50 52. Nothing clips.

**Should-fix**

3. **Add a white point to `grade` (N3).**
   - Add `uWhite`, using `(col - uBlack)/(uWhite - uBlack)`.
   - Values: s1 `black 0.07 / white 0.88`, s2 `0.08 / 0.90`, s6 wide ramping to `0.04 / 0.92`.
   - Tested: p99.5 rises from about 198 to 216–218 with no clipping, so the golden walls finally glow.

**Polish**

4. **Glaze louvre look (N4).** In `glazedTextures`, add head joints for plain glaze. Set `normalScale` to 0.45 on `M.glaze` and 0.6 on `M.throne`. Set `envExplicit 0.9` on all glazes.
5. **Ground the royal party in the s5 front (N5).** Add a soft 0.42 m contact decal per figure, opacity 0.32, as the stand-in for the deferred AO.
6. **s5a contre-jour finesse (N6).**
   - Add a sun-facing rim term on robes and skin.
   - Raise the bloom threshold to 0.96 for s5a so the left cypress keeps its texture.
   - Optionally set exposure to 1.1.
   - If the files are touched anyway, add the shadow texel snap (pass-3 N6) and per-frame `envT` in s6 (N7).
