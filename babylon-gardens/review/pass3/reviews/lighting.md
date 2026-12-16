# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 3

Reviewer: Lighting / Look-Development (same speciality as passes 1 and 2)
Material: `review/pass3/hanging_gardens_pass3.mp4`, the contact sheets, the raw render frames (`scratchpad/pass3/shot*/`), and 19 diagnostic stills from `tools/preview.js` on port 8264.
Scratch: `/tmp/claude-0/s/256094680244/scratchpad/rev3_lighting/`. Stills are in `d/`, views in `views.json` / `views2.json`, crops in `c_*.png`, and the luminance script is `stats.py`. For the sun-azimuth and exposure what-ifs I ran a scratch copy of the project (`rev3_lighting/proj/`). In that copy, `renderView` and `renderAt` also accept `sunAz`, `exposure` and `envKey` overrides. Nothing in the project tree was changed.
Code read: `src/main.js`, `src/camera.js`, the diffs of `55d8ab8` (pass-2 lighting fixes) and `756f84b` (water and architecture), `src/lib/water.js`, `vegetation.js` (core and reeds), and `materials.js` (foliage).

## 1. Scores

| Area | Pass 1 | Pass 2 | Pass 3 | Verdict |
|---|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | 6 | **7.5** | The sky now blends into the haze at the horizon. Rayleigh 2.8 gives the east sky a clean cream-to-blue gradient instead of slate. The env is rebuilt per shot (`envKey`), so the IBL no longer depends on which worker rendered first. The s5 sun cheat (az 268°) works for the story. Against that, the sun jumps 19° in azimuth at the 37.5 s cut. That is acceptable as a cheat, but at 268° the sun sits almost exactly behind the s5 camera, which causes the glare in N1. |
| (b) Shadow quality | 4 | 6 | **7** | The city and ziggurat now cast shadows in s2 and s6 (`d4_zig.jpg`: a long, clean ziggurat shadow; `d3_s2_top.jpg`: house blocks shadowed inside the 900 m frustum). The royal party is now in sun. Remaining: at az 268° each figure's shadow falls straight behind it, so the party has no visible contact shadow on the paving (42.75 s). `radius` is still ignored by PCFSoft. There is still no AO. |
| (c) Ambient / fill / exposure | 4 | 5 | **5** | s3/s4 are better: at 37 s 2.5 % of pixels are below 20/255, against 6.6 % in pass 2. The cypress core albedo went from 0.012 to 0.05. **Regressions:** the s6 rise (49.5–53 s) is now a dark trough, with 27–40 % of pixels below 20/255 and p50 25–36. The s4 → s5 cut is now a p50 step of 95 → 64 (pass 2: 87 → 74). There is still no AO. s1/s2 are still milky: p5 39–69, and p99.5 never above 198. |
| (d) Reflections | 4 | 6 | **7** | The coverage-thresholded river reflection has removed the blue speckle (`c_s1_reeds.png`). The river is silty olive-grey. Glaze now reflects as gloss (`d7_glaze.jpg`). Remaining: the s5 pavilion glaze reflects the sun as a clipped white sheet (N1), there is still no distance LOD on the water normals, and `updateEnv()` leaks GPU resources (N5). |
| (e) Atmospheric perspective, haze, clouds | 6 | 6 | **7.5** | **The horizon stripe is fixed.** Sky luminance rises monotonically to the horizon: 13.75 s 167 → 217, 56 s 130 → 218, with no band. The end title now sits on a soft, plausible haze glow. A slight inverse step remains just below the horizon (far fogged ground 186 against sky 206–217), and the s2 sky is a little beige and flat. |
| (f) Material response | 5 | 6 | **6.5** | The glaze is now 0.18–0.2 rough with a normal map, a gloss streak and a bluer ground (`d7`). The reeds read as warm plumes and are no longer lilac. The cascades are still good. Remaining: the s5 glaze blow-out (N1), cypresses and summit trees blue-black in shade (49–56 s), striped leaf atlas still there (`d6_casc.jpg`), skin and cloth still basic. |

**Overall: about 6.8 / 10 (pass 1 about 4.8, pass 2 about 5.8).** The two flaws I most wanted fixed, the horizon stripe and far shadows, are fixed. s1, s2, s3 and the end wide (54–60 s) are now consistently good-looking golden-hour frames. Two things now hold the score back: an exposure and fill problem around the summit (s5 and the first five seconds of s6), and a glare artefact that the s5 sun cheat itself created.

### Luminance per shot (raw frames, Rec.709 Y, 0–255)

| t (s) | p1 | p5 | p50 | p95 | p99.5 | % < 20 | % > 245 |
|---|---|---|---|---|---|---|---|
| 0.5 / 4.5 / 8.5 (s1) | 26–36 | 39–59 | 151 | 182–186 | 193–196 | 0–0.2 | 0 |
| 9.5 / 13.75 / 18 (s2) | 33–52 | 52–69 | 108–147 | 184–188 | 192–198 | 0 | 0 |
| 19 / 23 / 27 (s3) | 39–41 | 56–58 | 116–137 | 188 | 205–206 | 0 | 0 |
| 28 / 32.5 / 37 (s4) | 17–24 | 24–39 | 95–108 | 186–197 | 199–210 | 0.3 → 2.5 | 0 |
| 38 / 42.75 / 47.5 (s5) | 10–11 | 15–17 | **63–64** | 165–173 | **240–243** | 6.9–9.2 | **0.19–0.35** |
| 48.5 (s6 start) | 10 | 15 | 60 | 165 | 243 | 9.8 | 0.35 |
| 49.5 / 50.5 / 51.5 / 52.5 (s6 rise) | — | 10–13 | **25–49** | — | 182–187 | **16 → 40 → 27 → 26** | 0 |
| 54 / 57 (s6 wide) | 17 / — | 22 / 46 | 108 / 136 | 181 | 195–201 | 3.2 / 0 | 0 |

---

## 2. Status of pass-2 findings

| # | Pass-2 finding / top fix | Status | Evidence |
|---|---|---|---|
| Top 1 / N3 | Horizon stripe (sky to fog blend) | **Fixed** | `patchSkyHaze()` is applied to both `sky` and the env `Sky`. Rayleigh is 2.8. Column profiles: 13.75 s 167 → 217 at the horizon, and 56 s 130 → 218, both smooth and with no band (`d/f_1375.jpg`, `d/f_56.jpg`). The title at 54–60 s now sits on a clean haze glow. |
| Top 2 / N1 | Royal party in flat shade | **Fixed, with a side effect** | `sunAz: 268` and `sunAzAt` easing back over 48–51 s are in. The party is now sunlit: the king's robe is (132,58,46) at 42.75 s. But the near-straight-behind sun produces the glaze glare (new N1), gives the faces flat front light, and throws the figures' shadows straight back where they cannot be seen. The s5 exposure went 1.35 → 1.12, but p50 fell to 63 (see N3). |
| Top 3 / p1 #5 | City and ziggurat cast no shadows | **Fixed** | s2 now uses `shadowRadius 900, shadowCenter [60,0,120]` (0.44 m texels), and s6 ramps to 900. `d4_zig.jpg` shows the ziggurat laying a long, clean shadow across the temenos, and the houses are shadowed in `d3`. Houses beyond the 900 m square are still unshadowed, but at that distance the fog hides it. CSM was not adopted. That is fine for this cut. |
| Top 4 / N2 / p1 #14 | AO and foliage lift | **Partly fixed** | The cypress `core` went from 0.012 to (0.05,0.08,0.045), and the cypress median in the 56 s wide is now about 36/255, no longer black. **No GTAO** (there is no `GTAOPass` in `main.js`). The view-independent transmission term was not added. s4 crush is fixed (< 3 %), but s5 is at 7–9 % and the s6 rise at up to 40 %. |
| Top 5 / p1 #12 | Glazed brick | **Mostly fixed** | Roughness is 0.2 / 0.18, `plainGlaze` has a normal map, and the ground is (40,78,130). `d7_glaze.jpg` shows a gloss streak and deep blue. On the Ishtar Gate (`d8_ishtar.jpg`) the sunlit and shaded faces now differ slightly but are still well short of the 1.6× target. `envExplicit` was not set on the glazes (they still take the ground-tinted IBL). New problem: N1. |
| Top 6 / p1 #4/#7/#13 | Env follows sun; reflection speckle; water LOD | **Partly fixed** | The env is rebuilt per shot and per s6 azimuth step. The coverage threshold `smoothstep(0.25,0.75,rr.a)` has removed the speckle in the reflected planting (`c_s1_reeds.png`). **Not done:** disposing `crt`, `crt2` and `skyEnv` and the env scene (N5), and distance-LOD normals. `hookSkyless` is still in place but harmless now. |
| N4 | Frosted lilac reeds | **Fixed** | `reeds()` now has colour 0.93, roughness 0.9 and `envExplicit 0.45`. At 4.5 s they read as warm plume-brown. |
| N5 | Striped "camouflage" leaves | **Not fixed** | `d6_casc.jpg`, top right: the canopy still has yellow and green bands. It is not visible in the cut. |
| N6 | Exposure step s4 → s5 | **Regressed** | p50 is now 95 → 64 (pass 2: 87 → 74), and %<20 goes 2.6 → 6.9. |
| p1 #6 | River receives no shadows | Not fixed (low impact) | Unchanged. Not visible in the current framing. |
| p1 #11 | PCFSoft ignores `radius` | Not fixed | Still `PCFSoftShadowMap`, `radius 2.5`. The penumbra on the s5 pergola-post shadows is the same width at the foot and the top. |
| p1 #15 | No backlit shot | Not fixed | Still none. This is less important now that s5 is sunlit. |
| p1 #16 | Skin and cloth | Not fixed | Plain `MeshStandardMaterial`. With front light at 268° the faces have no modelling. |
| Known issue | Murky s6 rise 50–52 s | **Regressed** | See N2. |

---

## 3. New findings

### N1. MAJOR: the s5 pavilion glaze reflects the cheated sun as a clipped white sheet behind the king (37.5–49 s)
- **Evidence:** contact sheet `s5_summit.jpg`, 37.75–41.25 s: a white halo frames the dark doorway. The raw frame at 38 s has glaze pixels at (255,244,214). In my diagnostic at 42.75 s the glaze patch is (238,216,188) at az 268°. In s5 0.19–0.35 % of pixels are above 245. These are the only clipped pixels in the film, and they sit exactly behind the principal.
- **Cause:** `sunAz 268` puts the sun about 8° from directly behind the s5 camera (which looks along az ≈ 96°). The pavilion's west face is almost normal to the view. The specular lobe of the newly glossy glaze (roughness 0.18–0.2) therefore reflects the sun straight back into the lens. Physically this is correct, but it is unwanted here.
- **Fix:** move the cheat to **`sunAz: 260`** in `camera.js` `s5_summit` and in the `sunAzAt` start value of `s6_farewell` (`return 260 + ((247 + t*0.05) - 260) * kk`). Tested (`d/a_s5_260.jpg` against `a_s5_268.jpg` and `a_s5_254.jpg`):
  - az 260: glaze (100,98,127), a saturated blue with a soft sheen, and nothing above 245. The king stays sunlit (115,43,38). The figures get three-quarter modelling, and their shadows fall diagonally forward-right across the paving, which finally grounds the party.
  - az 254 starts to put the king in the shadow of the south bed (68,28,29), so do not go below about 258.

### N2. MAJOR: the s6 rise (49.5–53 s) is a dark trough
- **Evidence:** %<20 goes 16 → 40 → 34 → 27 → 26 between 49.5 and 52.5 s, and p50 bottoms out at 25 at 50.5 s (`d/f_51.jpg`). The summit beds and cypresses read as blue-black masses. Two things in pass 3 did this together:
  1. `exposureAt` was cut from a peak of 1.4 to 1.12 and decays to 1.0 by e = 0.3.
  2. `sunAzAt` swings the sun from 268° back to about 249° over just 3 s (48–51), so the shadow of the south bed sweeps over the axis while the camera rises.
- **Fix (tested in `d/g_s6_51_hold.jpg`):**
  - Hold the cheat longer and ease it more slowly. In `sunAzAt` use `k = clamp((t - 48) / 6)` (48–54 s). No sky is in frame until about 53 s, so nobody can see the sun move.
  - Give the rise an exposure bump: `exposureAt: (e) => 1.0 + 0.12*(1 - clamp(e/0.3)) + 0.4*Math.sin(Math.PI*clamp((e - 0.04)/0.36))`, so it peaks at about 1.45 around 51 s and returns to 1.0 before the wide.
  - The test frame at 51 s, with az held at 268° and exposure 1.45, is at %<20 **11 %** (film: 34 %) and p50 38 (film: 28), with nothing clipped. The core-colour lift below should take p50 past 45.
  - Also raise the cypress `core` colour again in `vegetation.js` line 195, from (0.05,0.08,0.045) to (0.075,0.11,0.065).
  - Target: %<20 below 12 % and p50 at least 45 for every frame from 49 to 53 s.

### N3. MAJOR: s5 is under-keyed relative to s4 (37.5 s cut)
- p50 is 95 at 37.25 s and 64 at 37.75 s. Most of the dark area is the shaded paving, the pergola posts and the potted trees, but the jump in brightness is obvious at the cut.
- The pass-2 exposure cut to 1.12 was made to protect the sunlit wall. With the glare gone at az 260°, there is headroom.
- **Fix:** set s5 `exposure: 1.25` (and the `exposureAt` start in s6 to 1.25, since s6 starts on the same pose). Tested (`d/g_s5_260_e125.jpg`): p50 67, p99.5 202, nothing above 245, wall about 185. To close the remaining gap, add a slight lift on the paving: set `M.paving` `userData.envExplicit`-style `envMapIntensity` to 1.3, or raise the hemi to 0.12 for s5 only via a `view.hemi` field.

### N4. MINOR: s1/s2 tonal range is still compressed (milky wides)
- p5 is 39–69 and p99.5 is 192–198, so roughly 130 of the 255 code values carry the whole picture. The haze is right for golden hour, but the brightest sunlit brick never goes above 200, and nothing in the frame is truly dark.
- **Fix:** add a per-shot black point in the `grade` pass. Add a `uBlack` uniform and, before the S-curve, `col = max(col - uBlack, 0.0) / (1.0 - uBlack);`. Set `uBlack = view.black ?? 0.0`, with `black: 0.035` for s1 and s2 and 0.02 for the s6 wide. Also raise the s1/s2 `exposure` from 0.95 to 1.0. Target: p5 about 30 and p99.5 about 215.

### N5. MINOR: `updateEnv()` leaks GPU memory and geometry on every env rebuild
- `stats().geos` rose by 3–4 on every `envKey` change in my run (1342 → 2720 across 14 views). The same happens per shot and per s6 azimuth step in the film render.
- `crt`, `crt2`, the sky-only `skyEnv` PMREM, the temporary `Sky`, the clouds and the ground `CircleGeometry` are never disposed. Only `scene.environment` is disposed.
- Fix: keep references and call `.dispose()` on all six at the top of `updateEnv()`, or build the env scene once and only update its uniforms.
- This is harmless at the current 6–12 rebuilds per worker, but it will bite with finer `sunAzAt` steps (N2).

### N6. MINOR: shadow-map shimmer risk in s6
- `shadowAt` changes the ortho frustum size every frame (50 → 900 m) and moves its centre. The shadow camera is not snapped to texel increments, so shadow edges may crawl during 48–53 s.
- Fix: in `frameShadow()`, round `radius` to steps of 25 m, and snap the centre to the texel grid in light space: `texel = 2*radius/4096`, then round the light-space x and y of the target to multiples of `texel` before `sun.target.position.copy()`.

### N7. COSMETIC: a thin bright line on the far city horizon at 54–60 s
- In `d/f_56.jpg` at x 690–820, y 190–210 there is a straight bright streak toward the vanishing point (peak 224/255, against 190 around it), probably a canal or paved way catching the sun under the title.
- It is not clipped, but the eye catches it under the title. Check its material roughness. If it is water, give it the `stillWater` material at roughness 0.08 or more, and fog it.

---

## 4. Top-6 prioritised fixes

1. **Move the s5 sun cheat from 268° to 260° (N1).** In `camera.js` set `s5_summit.sunAz: 260`, and in `s6_farewell.sunAzAt` change the base value from 268 to 260. This removes the only clipped pixels in the film (the glaze sheet behind the king, 37.5–49 s), restores the blue of the doorway glaze, gives the faces three-quarter modelling, and puts visible contact shadows on the paving. Tested in `d/a_s5_260.jpg`.
2. **Fix the s6 rise trough (N2).** In `sunAzAt` use `k = clamp((t-48)/6)`. Change `exposureAt` to `1.0 + 0.12*(1-clamp(e/0.3)) + 0.4*sin(PI*clamp((e-0.04)/0.36))`. Raise the cypress `core` colour to (0.075,0.11,0.065). Target: %<20 below 12 % and p50 at least 45 from 49 to 53 s (now 16–40 % and 25–49).
3. **Re-key s5 (N3 / pass-2 N6).** Set `s5_summit.exposure` from 1.12 to 1.25 and the s6 `exposureAt` start to 1.25. Tested: p50 63 → 67, p99.5 202, no clipping. Optionally add a `view.hemi` of 0.12 for s5 to lift the shaded paving.
4. **AO (still outstanding from passes 1 and 2).** Add a `GTAOPass` after the `RenderPass`, gated by `view.ao`, for s3–s5: `radius 0.8, distanceExponent 1, thickness 1, scale 1`, `blendIntensity 0.85`. It grounds the gardeners, porters and shaduf operators in the shaded beds (28–37 s) and the musicians and guards under the pergola.
5. **Open up the wides' tonal range (N4).** Add a `uBlack` black-point uniform in `grade` (0.035 for s1/s2, 0.02 for the s6 wide) and set s1/s2 `exposure` to 1.0. Target: p5 about 30 and p99.5 about 215 at 4.5 s and 13.75 s.
6. **Housekeeping for the env and water (N5, pass-1 #13, pass-2 N5).**
   - Dispose of `crt`, `crt2`, `skyEnv`, the temporary `Sky`, the clouds and the ground disc in `updateEnv()`.
   - Add distance-LOD normals in `water.js` `buildRiver()`: `float lod = clamp(dist/400.,0.,1.); n.xz *= mix(1.0, 0.25, lod);`.
   - Set `userData.envExplicit = 0.9` on `ishtar`, `lions`, `throne` and `glaze` in `architecture.js` so the glaze reflects sky rather than the brown ground disc.
   - Fix the striped leaf atlas in `textures.js`.

Not re-reviewed: the Ishtar Gate's sun/shade ratio is still below target, but the gate is barely visible in the cut (a small blue patch at the far left at 9–18 s), so I left it out of the top 6.
