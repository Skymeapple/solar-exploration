# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 7

Reviewer: Lighting / Look-Development (same speciality as passes 1–6)

**Material reviewed**
- `review/pass7/hanging_gardens_pass7.mp4` and all raw render frames (`scratchpad/pass7/shot*/`, 1920x804). Every 0.5 s was measured and compared with the pass-6 raws (`stats7.txt`: p1/p50/p99.5, % < 20, R ≥ 250 share, and mean RGB for both passes side by side).
- Code: the pass-7 diff `e21d30d`, covering throne roughness, paving tint, wet-brick strips, contact shadows, the s6 exposure ramp and the new pavilion columns, girders and rafters.
- 7 diagnostic stills at 1920x804 on port 8264, from a scratch copy of the current `src/` that exposes `window.__M`, `__grade`, `__casc` and `__scene`. They test wet-strip tints, the s5a column albedo and the niche tint. The `*_base` stills match the film raws exactly: wet strip (123,72,32) in both.

**Scratch files** are in `/tmp/claude-0/s/256094680244/scratchpad/rev7_lighting/`:
- Numbers: `stats7.txt`.
- Film comparisons: `cmp_s5a_39.jpg`, `cmp_s5_46.jpg`, `cmp_s5_42.jpg`, `cmp_s6_50.jpg`, `cmp_s4_28.5.jpg`, `wet_zoom.jpg`, `glaze_pass6.jpg` / `glaze_pass7.jpg`.
- Test stills: `d1/*.jpg`, `cmp_wet7.png`, `cmp_s5a_col.png`.
- The scratch project is `proj/`. Nothing in the project tree was changed apart from this file.

## 1. Scores

| Area | P1 | P2 | P3 | P4 | P5 | P6 | **P7** | Verdict |
|---|---|---|---|---|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | 6 | 7.5 | 8 | 8 | 8 | **8** | Unchanged and correct: the sun at 260° with a warm low key, s5a contre-jour against s5 front light. The new rafters cast correctly oriented slat shadows on the s5/s6 paving. The cosmetic residual is still s6 `envT: 42`. |
| (b) Shadow quality | 4 | 6 | 7 | 7.5 | 7.5 | 8 | **8** | The contact decals are tighter (r 0.42, opacity 0.7, core to 0.6) and read as a hem contact, not a stain, at 46.5 s. The pavilion girders and rafters add plausible slatted shade on the s5 paving: p50 68 → 63. Niche depth is unchanged and still slight (18.5–20.5 s). Texel snap and PCF radius are deferred. |
| (c) Ambient / fill / exposure | 4 | 5 | 5 | 6.5 | 7.5 | 8.5 | **8.5** | s1/s2/s3/s4 are identical to pass 6 within ±1 level, and red clip stays solved (R ≥ 250: s1 0.6–1.1 %, s2 0.2 %, the rest 0 %). The s6 ramp is gentler: p50 per frame falls 64 → 60 over 48.0–49.0 s with no step, then 60 → 38 (50.9 s) → 62 (51.9 s) smoothly, while the mean stays 59–80. The s5 → s6 join is 63 → 64. s5a is darker: **< 20 % 7.9 → 13.0 %**, p1 12 → 8. That comes from the new foreground column pair, not from exposure (p50 54 → 54) (N1). |
| (d) Reflections | 4 | 6 | 7 | 7.5 | 8 | 8 | **8.5** | **The throne glaze is now a true lapis.** The door-jamb glaze at 46.5 s is (87,90,134) → (75,83,132) in the same crop, and it reads cobalt with no white nicks (`glaze_pass7.jpg`). The river and moat are unchanged and good. The wet strips show no visible sheen at this sun angle, which is correct for a recess in shade. |
| (e) Atmospheric perspective, haze, clouds | 6 | 6 | 7.5 | 8 | 8.5 | 8.5 | **8.5** | Unchanged. The s5a sun-gap is still creamy (p99.5 236–237, max about 250). The optional shoulder relief was not taken. That is acceptable. |
| (f) Material response | 5 | 6 | 6.5 | 7 | 7 | 7.5 | **8** | The glaze is fixed. The paving is warmer: (87,79,54) → (90,79,51), R/G 1.09 → 1.14. That is less than the 1.18 tested, because the tint used was (1.06,1.0,0.94), but it no longer reads olive. The wet strips now carry brick courses (row std 8.1 → 13.7). Their hue is redder than the dry wall (H 0.07 vs 0.11, S 0.74), but that matches the shaded arch reveals beside them (N2). New: the pavilion posts use flat untextured `M.timber`, because `M.palmPost` is undefined (N3). |

**Overall: about 8.3 / 10.** For comparison: P1 4.8, P2 5.8, P3 6.8, P4 7.4, P5 7.8, P6 8.2.

**MUST-FIX: none.** Every pass-7 change landed without a regression in exposure, clipping or continuity. What remains is polish.

## 2. Status of pass-6 findings

| # | Pass-6 finding | Status | Evidence |
|---|---|---|---|
| N1 | Red clip (pass-5 must-fix) | **Holds** | R ≥ 250 is s1 0.6–1.1 %, s2 0.2–0.3 %, s3–s6 0 %, identical to pass 6. |
| N2 | Throne glaze periwinkle, roughness 0.28 → 0.4 | **Fixed** | `throne` roughness is 0.4. The jamb crop is (75,83,132), a clear lapis, with joints legible and no white specular nicks (`glaze_pass6/7.jpg`). |
| N3 | s5a sun-gap lost its hot core (optional `uShoulder`) | **Not fixed (accepted)** | p99.5 is 236–237 and max about 250. The creamy burst suits the haze. Still optional. |
| N4 | Summit paving olive in shade | **Mostly fixed** | Tint (1.06,1.0,0.94), milder than the recommended (1.1,1.0,0.9). Result: (90,79,51), R/G 1.14, warm-neutral enough. No teal bricks are seen at 46.5 s. |
| N5 | Wet strips untextured | **Fixed** (new tint note, N2 below) | A `M.brick` clone, `0x8a7a68`, roughness 0.3, with triplanar kept. Courses are visible at 28.5 s (`wet_zoom.jpg`). |
| P6 #5 | Niche depth cue weak | **Not fixed** | The niche backs are still about 15 % below the face. In my test (`ws-niches` tinted 0xb0b0b0) the change is confined to the bottom 80 px of the 19.5 s frame, so it is barely visible. I am downgrading this to "drop". |
| P4 N7 | s6 env frozen at `envT 42` | Not fixed (cosmetic) | Invisible. |
| P3 N6 / P1 #11 | Shadow texel snap, PCF radius | Deferred | No crawl in the s6 raws. |
| — | s5a rim light | Deferred | — |
| — | s6 exposure join / ramp | **Improved** | Smoothstep over e < 0.17. Per-frame p50 has no step > 3 levels per 2 frames anywhere in 48–52 s. |

## 3. New findings

### N1. POLISH: the new s5a foreground posts are featureless black bars (37.5–42 s)
- **Evidence:** the column pair at z ±6 now frames s5a at x 205–255 and 1670–1730. The shafts measure (22,15,8) and (17,12,6), against the plinth (56,47,30) and the paving (55,50,32). The frame's < 20 share is 7.9 → 13 %.
- **Judgement:** physically correct. A dark palm post with albedo `0x4e3826` (about 0.07 linear), in contre-jour with only east-sky fill, should sit at about 0.4× the paving, and it does. It is also good framing.
- **Problem:** the shaft is a perfectly flat, untextured cylinder with no edge separation, so at 1920 it reads as a CG slab rather than a palm trunk.
- **Tested:** albedo `0x7a5a3e` gives (38,24,12) (`cmp_s5a_col.png`). It reads as pale lumber and loses the silhouette. **Reject.**
- **Fix:** give the posts texture rather than more light. See N3.

### N2. COSMETIC: the wet strips are redder than the dry wall (27.5–30 s)
- **Evidence:** the strip is (123,72,32) at H 0.07, S 0.74. The sunlit wall is H 0.11, S 0.55. The adjacent shaded arch reveal is a similar red-brown.
- **Cause:** the `0x8a7a68` tint is applied on top of the warm shade bounce.
- **Tests:** `0x7a746c` gives (108,68,32) and `0x8a8680` gives (123,80,37). The hue barely moves (0.08), because the shade grade dominates (`cmp_wet7.png`).
- **Verdict:** it reads as damp shaded brick and is consistent with the other reveals. Optional: `0x8a8680` for a touch less rust. Not worth a re-render alone.

### N3. POLISH: `M.palmPost` is undefined, so the pavilion posts fall back to flat `M.timber`
- **Location:** `architecture.js` `buildPavilion`, line `mesh(cols, M.palmPost || M.timber, …)`. `makeMaterials` never defines `palmPost`.
- **Fix:** in `makeMaterials`, add `palmPost: new THREE.MeshStandardMaterial({ map: T.palmTrunkTexture({}), normalMap: <its userData.normalMap>, normalScale: new THREE.Vector2(2, 2), color: 0x9a8070, roughness: 0.95 })`. Use the same texture as `vegetation.js` PALM `trunkMat`, with the map repeat set to about (1, 4) along the shaft.
- **Result:** the leaf-base relief would break the flat bars in s5a and in s5 at 42–48 s, and the posts would match the relief-sourced "palm-trunk posts" in the comment. Keep the mean albedo near the current value so the contre-jour silhouette survives.

### N4. NOTE: s5a → s5 cut step
- p50 goes 54 → 68 at 42.0 s. Pass 6 was 54 → 70. This is the intended contre-jour to front-light reverse, and it is fine.

## 4. Top-6 prioritised fix list

**MUST-FIX: none.**

**Polish (in order):**
1. **Define `M.palmPost`** (`architecture.js` `makeMaterials`): use the palm-trunk map and normal map, tint about `0x9a8070`, roughness 0.95, repeat about 4 along the shaft. This removes the flat black bars in s5a (37.5–42 s) and the plain posts in s5. Do not lighten the albedo; tested, it kills the silhouette.
2. **Paving tint to the tested value** `setRGB(1.1,1.0,0.9)` (currently 1.06/1.0/0.94). R/G goes 1.14 → about 1.18 at 46.5 s. Only if the summit is re-rendered anyway.
3. **Optional s5a shoulder relief** (`uShoulder` 0.4 in s5a), so the sun core reads hot again (p99.5 237 → about 250). Zero clip risk.
4. **Wet-strip tint** `0x8a7a68 → 0x8a8680` in `water.js` `buildCascades`. Marginal (H 0.07 → 0.08); bundle it with any other s4 change.
5. **s6 `envT`** per frame (or set to 54), with no visible effect expected. Do it only if `camera.js` is touched.
6. **Carry-overs, all deferred and none visible:** shadow texel snap, PCF `radius`, s5a rim. Drop the niche tint (tested; negligible at screen size).
