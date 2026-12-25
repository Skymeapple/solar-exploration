# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 2

Reviewer: Lighting / Look-Development (same speciality as pass 1)
Material: `review/pass2/hanging_gardens_pass2.mp4`, the contact sheets, raw render frames (`scratchpad/pass2/shot*/`), and 12 diagnostic stills from `tools/preview.js` (port 8164). The stills are in `/tmp/claude-0/s/256094680244/scratchpad/rev2_lighting/d/` and the views are in `views.json` / `views2.json` next to them. Crops are `rev2_lighting/c_*.png`, and the luminance script is `rev2_lighting/stats.py`.
Code read: `src/main.js`, `src/camera.js`, `src/lib/materials.js`, `src/lib/water.js`, `src/lib/clouds.js`, material table in `src/lib/architecture.js`, shadow flags in `people.js` / `vegetation.js`, and `tools/render.js`.

## 1. Scores

| Area | Pass 1 | Pass 2 | Verdict |
|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | **6** | The cirrus is fixed: it is now brighter than the sky and pink-gold (s1: cloud 169–176 vs sky 155). The sun path is still consistent. Against that, the horizon stripe is now *stronger*, and the east-facing sky in s2/s6 is a slate grey that is darker than the haze below it. The env cube is still built once per render worker, at t ≈ 0. |
| (b) Shadow quality | 4 | **6** | The bias and depth-range fix worked. Shadows are now attached and full-length, with no acne and no peter-panning (donkey `d9`, shaduf operators `d5`). The city and ziggurat still cast no shadows in s2/s6. `radius` is still ignored, and in s5 the royal party stands in flat shade. |
| (c) Ambient / fill / exposure | 4 | **5** | IBL 0.9, ground bounce, per-shot exposure and hemi 0.05 are all in, and brick now reaches 245–255 in small areas. There is still no AO. Foliage masses are crushed: 6.6 % of pixels are below 20/255 at 37 s, 11 % at 38–43 s and 11 % at 48.5 s. The cypress core albedo is 0.012. |
| (d) Reflections | 4 | **6** | The moat no longer covers the river. The shaduf basins and moat reflect the sky (`d5`), still water and cascades get an explicit envMap, and the river compositing is premultiplied. Remaining: bluish speckle in the reflected bank planting, moiré on the far river and no distance LOD on the water normals, and the env does not follow the sun. |
| (e) Atmospheric perspective, haze, clouds | 6 | **6** | Clouds are much better and the haze falloff in the wides is still good. The fog-to-sky stripe was not addressed and is now the single most visible lighting flaw. It sits right under the end title (50–60 s). |
| (f) Material response | 5 | **6** | The cascades no longer bloom, and still water and brick are good. The glaze is still flat electric blue, going lavender in sun. Foliage in shade goes black, the reeds look frosted and mottled, and skin and cloth are still basic. |

**Overall: about 5.8 / 10 (pass 1: about 4.8).** The four critical pass-1 bugs (moat, env override, shadow bias, missing fill) are fixed or mostly fixed, and it shows: s3 (18.5–27.5 s) is now a good-looking shot. What remains is integration (horizon, far shadows, AO) and key-lighting the story beats (s5).

### Luminance per shot (raw frames, Rec.709 Y, 0–255)

| t (s) | p1 | p5 | p50 | p95 | p99.5 | % < 20 |
|---|---|---|---|---|---|---|
| 0.5 / 4.5 / 8.5 (s1) | 22–32 | 33–50 | 142–146 | 178–183 | 195 | 0–0.5 |
| 9.5 / 13.75 / 18 (s2) | 29–50 | 43–64 | 99–135 | 184–188 | 199 | 0 |
| 19 / 23 / 27 (s3) | 31–34 | 49–53 | 114–140 | 193 | 213 | 0 |
| 28 / 32.5 / 37 (s4) | 12–14 | 18–25 | 87–114 | 164–196 | 198–209 | 2.6 → 6.6 |
| 38 / 42.75 / 47.5 (s5) | 9–12 | 14–17 | 74–77 | 181–184 | 208–210 | 7–11 |
| 48.5 / 54 (s6) | 7–15 | 12–20 | 59–109 | 164–180 | 196 | 11 → 4.7 |

The wides (s1/s2) are still slightly milky: p5 is 43–64 and p99.5 stays below 200. s4 and s5 drift into crushed foliage. s4 to s5 (37.5 s) is a visible drop in key (p50 87 → 74), even with s5 at exposure 1.35.

---

## 2. Status of pass-1 findings

| # | Finding | Status | Evidence / note |
|---|---|---|---|
| 1 | Moat plane over the Euphrates | **Fixed** | `buildMoat()` now starts at `RIVER.xEast`. The river is continuous in s2 (9–18 s) and s1. |
| 2 | `envMapIntensity` overridden | **Fixed** | `userData.envExplicit` together with `m.envMap = skyEnv` in `updateEnv()`. The basins now mirror the sky (`d5_basin.jpg`). Water is 0x141a14 at roughness 0.04. The glazes are not on the explicit list, but the global 0.9 makes this mostly moot. |
| 3 | Shadow bias / peter-panning | **Fixed** | `frameShadow()` uses ±1.6R depth, normalBias 1.5 texel and bias -0.5 texel. Shadows of the donkey and driver attach (`c_d9.png`). Shaduf post and operator shadows on the walls start at the base (`d5`). No acne anywhere I looked. |
| 4 | Fill / crushed shadows / IBL / AO | **Partly fixed** | `environmentIntensity 0.9`, ground disc in the env, hemi 0.05, exposure 0.62 × per-shot factor: all done. **Not done:** GTAO, and rebuilding the env per shot (`envBuilt` is set once per worker in `tools/render.js`, so every shot's IBL and water reflections use whichever t the worker rendered first). Foliage is still crushed (see the table). |
| 5 | City/ziggurat cast no shadows | **Not fixed** | `d3_s2_top.jpg`: the shadow frustum is a 520 m square around the garden, and the rest of the city is unshadowed. `d4_zig.jpg`: the ziggurat casts nothing on a plain where it should lay a shadow about 600 m long. In s2 (`c_s2_city.png`) and s6 (56 s) the house blocks have shaded faces but no cast shadows, so the city reads as flat-lit cardboard. |
| 6 | River receives no shadows | **Not fixed (low impact in this cut)** | There is still no shadow term in `EuphratesShader`. With the current framing, the shadows that would fall on the river are mostly out of frame, so this is lower priority now. |
| 7 | Reflected foliage turns into sky blobs | **Partly fixed** | Compositing is premultiplied (`rr.rgb + skyR*(1-rr.a)`), so the white blobs are gone. But `hookSkyless` is still active, and the reflected bank planting in s1 (3–6 s, `c_s1_reeds.png` right half) is still speckled pale blue where alpha-to-coverage leaves holes. |
| 8 | Cascades bloom to a white rectangle | **Fixed** | `fallMat` is 0x9aa4a2, roughness 0.25, envExplicit 0.8. No pixel above about 250 in s4. The foam sprite colour is unchanged (0xe8f0f0) and still shows as a white sparkle on the shaded quay basin at 28 s. Minor. |
| 9 | Cirrus darker than the sky | **Fixed** | `clouds.js` has the new lit/shade terms. At 0.5 s the cloud is (169,151,131) / (176,159,136) against sky (155,160,147): brighter and warm, which is correct. The streak term still reads more like altocumulus than fibrous cirrus, but that is acceptable. |
| 10 | Fog/sky horizon stripe | **Not fixed, worse** | 13.75 s: sky 158 → band 199 → city 186. 56 s: sky **115** → band **188**. There is no `onBeforeCompile` on `sky`. This is the most visible lighting flaw now, and the end title sits on it. |
| 11 | PCFSoft ignores `radius` | **Not fixed** | Still `PCFSoftShadowMap` with `radius 2.5`. Penumbrae are reasonable at R = 50–120, but leaf shadows are razor-sharp in s5. Minor. |
| 12 | Glaze has no gloss; lavender in sun | **Not fixed** | `d7_glaze.jpg`: shaded glaze (42,53,96), sunlit glaze (76,78,107), which is greyed lavender. Roughness is still 0.32, there is no normal map on `plainGlaze`, and the ground is still (30,80,148). In `d8_ishtar.jpg` the gate reads as an unlit poster: there is no visible difference between the sun-raked face and the shaded face. |
| 13 | Water normals without LOD | **Not fixed** | The shader is unchanged. Moiré is visible on the far river at left at 3–5 s (`c_s1_left.png`). The water body is still blue-grey, not silty. |
| 14 | Foliage dither / black in shade | **Not fixed, worse** | The cypress `core` albedo is now (0.012,0.026,0.014), *darker* than in pass 1. Cypress masses are black silhouettes at 33–37 s, 49–56 s and in `e1_s5_side.jpg`. The translucency term still only fires when looking into the sun. |
| 15 | No backlit shot | **Not fixed** | Every shot still looks away from or across the sun. `d1_s5_behind.jpg` shows how good a sun-facing angle looks with this setup: Mie glow, rim-lit robes, glowing palm fronds. |
| 16 | Skin and cloth | **Not fixed** | Still plain `MeshStandardMaterial`, roughness 0.92. Faces in s5 have no modelling, but that is mostly because they are in shade (see N1). |

---

## 3. New findings

### N1. MAJOR: the royal party (s5, 37.5–48 s) stands in flat shade; only the back wall is sunlit
- **Evidence:** `d2_s5_top.jpg` (top-down, t = 42) and `e1_s5_side.jpg`. The whole paved axis between the arbour and the pavilion is in the shadow of the southern summit beds. At az ≈ 249° and el ≈ 4.8°, the sun comes from (-x, +z), so trees in the bed `[15.5, 5.5, 30.5, 20]` shade the axis. The figures are lit only by the IBL, and exposure 1.35 lifts them so they look "front-lit" but with no direction, no shadow and no contact. The sunlit pavilion wall behind them out-competes them (`c_s5_party.png`). It is the film's human beat, and the principals are the least-lit thing in frame.
- **Fix (cheat the sun for the shot, standard practice):** add a per-shot azimuth override. In `camera.js` add `sunAz: 268` to `s5_summit` (and as the first key of `s6_farewell`, easing back to the timeline over 48–50 s). In `main.js` change `sunAt(t, azOverride)` to `const az = degToRad(azOverride ?? (247 + t*0.05))` and pass `view.sunAz` from `render()`. At az 268° the sun runs straight down the open E–W walk (|z| < 5.5). That puts the party in direct sun, throws long shadows forward toward the pavilion (graphic, and it reads as golden hour), and keeps the back wall lit. Also return `sunAz` from `cameraForShot()`. If cheating the azimuth is unacceptable, the fallback is `castShadow = false` on the palms and trees in that one bed during s5.

### N2. MAJOR: no contact or ambient occlusion, so figures float in shaded areas
- s5 feet on the paving (`c_s5_party.png`), the gardeners and porters in the shaded beds at 28–37 s, and the shaduf operators on the shaded north face at 19–27 s. In shade there is no cast shadow, so without AO nothing grounds them. GTAO (pass-1 fix 4) was not added. Add `GTAOPass` after the `RenderPass` in `main.js`: `new GTAOPass(scene, camera, WIDTH, HEIGHT)`, `updateGtaoMaterial({ radius: 0.8, distanceExponent: 1, thickness: 1, scale: 1 })`, `blendIntensity 0.85`. If CPU render time is a concern, enable it only for s3–s5 via a `view.ao` flag.

### N3. MAJOR: the horizon stripe is now the most visible artefact, and the end title sits on it
- At 53–60 s the sky above the horizon is a muddy slate (115,111,108) over a cream band (188,167,136). The eye reads this as a painted backdrop. In s2 (9–18.5 s) the step is 158 → 199. See top fix 1 for code.

### N4. MINOR: the reeds in the s1 foreground look frosted and mottled lilac
- `c_s1_reeds.png` (4.5 s): the reed bed itself (not its reflection) is blotched pale grey-lilac and brown. This comes from double-sided alpha-to-coverage cards picking up the full IBL with no occlusion, so the sky-facing card backs pick up the sky colour. Fix: in `vegetation.js` `reeds()`, use material `roughness 0.9`, `envMapIntensity 0.45` (set `userData.envExplicit = 0.45`) and `color` multiplied by 0.85. Or use `alphaHash: true` instead of `alphaToCoverage`.

### N5. MINOR: striped "camouflage" leaf texture in close-ups
- `d6_casc.jpg` top right: one leaf type (a pomegranate- or fig-sized canopy) renders as green, yellow and red stripes. It is not visible in the cut at present, but any closer s4/s5 framing will expose it. Check the leaf atlas in `textures.js`.

### N6. MINOR: exposure step at the s4 → s5 cut (37.5 s)
- p50 87 → 74 and %<20 6.6 → 11, despite exposure 1.35. Once N1 puts the party in sun, take s5 `exposure` down to about 1.1. Otherwise the now-sunlit wall will clip, since it is already at 208–210 at p99.5.

---

## 4. Top-6 prioritised fixes

1. **Blend the sky horizon into the fog (N3 / pass-1 #10).** In `main.js`, right after `const su = sky.material.uniforms;`:
   ```js
   su.hazeCol = { value: fog.color }; su.hazeSun = G.fogSunColor; su.hazeK = { value: 1.05 };
   sky.material.fragmentShader = sky.material.fragmentShader
     .replace('uniform vec3 up;', 'uniform vec3 up; uniform vec3 hazeCol; uniform vec3 hazeSun; uniform float hazeK;')
     .replace('gl_FragColor = vec4( retColor, 1.0 );', `
       vec3 dirH = normalize( vWorldPosition - cameraPosition );
       float hz = exp( -max( dirH.y, 0.0 ) * 16.0 );
       float sa = pow( max( dot( dirH, normalize( sunPosition ) ), 0.0 ), 6.0 );
       retColor = mix( retColor, mix( hazeCol, hazeSun, sa*0.85 ) * hazeK, hz*0.9 );
       gl_FragColor = vec4( retColor, 1.0 );`);
   sky.material.needsUpdate = true;
   ```
   Copy the same patch onto `sk` in `updateEnv()`. Tune `hazeK` (about 0.95–1.15) until the sky at 1° elevation matches the fogged ground within ±8/255 at 13.75 s and 56 s. Also raise `su.rayleigh` from 2.2 to about 2.8 so the anti-solar sky in s2/s6 is a clean blue-mauve rather than slate.
2. **Key the royal party (N1).** Add a per-shot `sunAz: 268` for s5, carried into s6 and easing back by 50 s. Then set s5 `exposure` from 1.35 to about 1.1.
3. **Far shadows: city and ziggurat (pass-1 #5).** Use `three/addons/csm/CSM.js` with `{ cascades: 3, maxFar: 2500, mode: 'practical', shadowMapSize: 4096, lightDirection: sunDir.clone().negate(), lightIntensity: sun.intensity, camera }`. Call `csm.setupMaterial(m)` in `finalizeMaterials` and `csm.update()` in `render()`. Cheaper interim: give s2 and s6 a second pass at `shadowRadius 1100, shadowCenter [200, 0, 400]` (about 0.54 m texels, fine for 4–6 m houses with an 8° sun).
4. **AO and foliage lift (N2, pass-1 #14).** Add the `GTAOPass` described above. In `vegetation.js` line 177, raise the `core` colour from (0.012, 0.026, 0.014) to (0.05, 0.08, 0.045). In `materials.js` `foliage()`, add a view-independent transmission term: `gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransl * 0.25 * max(dot(-normalize(vNormal), (viewMatrix*vec4(fogSunDir,0.)).xyz), 0.0);`. Target: % < 20/255 below 3 % in s4/s5.
5. **Glazed brick (pass-1 #12).** In `architecture.js` set `ishtar/lions/throne/glaze` to `roughness 0.18` and `userData.envExplicit = 0.9`. Give `plainGlaze` a normal map (`triNS 0.8`). In `textures.js` move the glaze grounds from (30, 80, 148) to about (40, 78, 130). Check that the sun-raked face of the Ishtar Gate in `d8` is at least 1.6x the shaded face and that the sunlit glaze stays blue, not lavender.
6. **Reflections and environment follow the sun (pass-1 #4/#7/#13).** In `render()` rebuild the env when the shot changes: `if (view.shot !== envShot) { updateEnv(); envShot = view.shot; }`, and have `renderShot` pass the shot name. This also makes the render independent of which worker renders which frame. Dispose of `crt`, `crt2` and `skyEnv` in `updateEnv()`. Remove `hookSkyless` and use `tSky` only outside the reflection UV, to stop the blue speckle in reflected planting. Add the distance-LOD normals: `lod = clamp(dist/400., 0., 1.)` and normal xz × `mix(0.35, 0.08, lod)`.

Known issues not re-reviewed: the s5 party advance, the murky s6 rise at 50–52 s, and the end-frame pitch. On the last of these, note that pitching up will put the title over the horizon stripe unless fix 1 lands first.
