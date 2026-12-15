# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 1

Reviewer: Lighting / Look-Development Supervisor
Material reviewed: `review/pass1/hanging_gardens_pass1.mp4`, the 0.5 s stills, per-shot contact sheets, native-res grabs, and 8 diagnostic renders. The grabs and renders are in `review/pass1/work_lighting/`: `v*.png` are video grabs, `d1..d8*.jpg` are diagnostic stills from `tools/preview.js`, and the views are in `diag.json` / `diag2.json`.
Code read: `src/main.js`, `src/lib/materials.js`, `src/lib/water.js`, `src/lib/clouds.js`, `src/camera.js`, plus the material table in `src/lib/architecture.js`.

## Scores

| Area | Score | One-line verdict |
|---|---|---|
| (a) Sun/sky plausibility & consistency | **6/10** | The sun direction is correct (WSW) and the same in every shot, and its colour is plausible. The clouds read as smoke, and there is a bright fog band at the horizon. |
| (b) Shadow quality | **4/10** | Crisp and acne-free, but a 1.36 m depth bias and a 0.6 m normal bias make figure shadows detached and short. The far city and ziggurat cast no shadows, and the river receives none. |
| (c) Ambient / fill / exposure | **4/10** | The summit and the garden interiors are crushed (lawn about RGB 12/23/12). No shot's highlights go above about 75 % of white. The IBL is about 2.6x weaker than the sky you can see. |
| (d) Reflections | **4/10** | The planar river reflection is good in principle. But the moat slab covers the river, still water renders black, reeds reflect as white blobs, and the glaze has no sheen. |
| (e) Atmospheric perspective & haze, clouds | **6/10** | The height fog and city fall-off in the wide shots work well. The fog/sky colour mismatch shows as a stripe, and the clouds are darker than the sky. |
| (f) Material response | **5/10** | The triplanar brick holds up very well in close-up (s3/s4). The cascades blow out to a glowing rectangle, foliage in shade goes black, and skin and cloth are basic. |

**Overall lighting grade: about 4.8/10.** It is a credible real-time golden-hour base with consistent key-light geometry. It is held back by several clear bugs (moat over the river, environment intensity being overridden, shadow bias) and by a missing fill and occlusion model. Most of the top fixes are one-line parameter changes.

---

## What works

- **Key-light geometry is consistent.** `sunAt()` gives az 247° to 250° and el 9.5° to 4.4°. I checked shadow directions against the maths in s1 (palms on the promenade, 8.5 s), s3 (shaduf posts), s5 (path, d6 top-down) and s6 (promenade palms, 57 s). All of them point ENE as they should. The colour shift from (1, .65, .37) to (1, .58, .29) as the sun drops is a believable 3000–3500 K and does not jump between cuts.
- **Close-range brick.** Triplanar brick with normal maps in s3 and s4 (19–33 s) reads well. The sunlit and shaded faces separate clearly, the courses do not swim, and there is no shadow acne anywhere (bias is far too large, if anything; see below).
- **Mid-range shadows.** Mid-range sun shadows are crisp and carry the story: shaduf operators on the walls at 19–27 s, palm shadows across the promenade in s1, crenellation shadows on the terraces.
- **Planar river reflection.** The basic setup in s1 is right. Fresnel rises toward grazing angles, and the reflection of the terraces sits correctly at the waterline with tasteful ripple distortion (0.022, attenuated with distance).
- **Atmospheric perspective in wides.** In s2 and the s6 pull-out, the city falls off into warm dust haze with a believable height falloff (`fogH = 0.012`, about 80 m scale height). The ziggurat at about 1 km sits back in the haze.
- **Grade.** Restrained: mild warm/cool split, gentle vignette, fine grain. The grain dithers the sky gradient, so I saw no 8-bit banding in the preview.

---

## Issues (priority order)

### 1. CRITICAL: Moat water plane covers 118 m of the Euphrates
- **When:** 9.0–18.5 s (dark slab across the river, mid-frame left); also 0–3 s (hard horizontal break in the river reflection at far left); 55–59 s.
- **Evidence:** `d2_moat.jpg` shows a near-black, flat, rectangular slab spanning the river and ending mid-stream.
- **Cause:** In `water.js` `buildMoat()`, `PlaneGeometry(3200, …)` is translated to x = 1400, so it spans x = -200 to 3000. The river spans x = -232 to -82. The moat sits at y = -1.4, above the river level of -2.6, so it hides both the river and its reflection.
- **Fix:**
  ```js
  const x0 = L.RIVER.xEast, x1 = 3000;
  const g = new THREE.PlaneGeometry(x1 - x0, L.MOAT.z1 - L.MOAT.z0); g.rotateX(-Math.PI/2);
  g.translate((x0 + x1)/2, -1.4, (L.MOAT.z0 + L.MOAT.z1)/2);
  ```

### 2. CRITICAL: `envMapIntensity` is silently overridden, so all still water, cascades and glaze use 0.38
- **When:** 18.5–27.5 s (shaduf basins are pure black boxes; `d3_basin.jpg`), 9–18 s and 55–59 s (moat reads as asphalt), 28–30 s (cascade foot pools are blue-black), 37–48 s (glazed panel has no sheen).
- **Cause:** In three r170, `WebGLRenderer.js:2111` sets `envMapIntensity = scene.environmentIntensity` for any `MeshStandardMaterial` that has `envMap === null` while `scene.environment` is set. The values in `stillWaterMaterial()` (1.4) and `fallMat` (1.5) are ignored, and every surface gets 0.38. A roughness-0.06 water surface therefore reflects the sky at about 0.38 × Fresnel, which is near black. The river reflects at 1.0, so water bodies disagree with each other in energy.
- **Fix:** In `main.js` `updateEnv()`, after creating the PMREM:
  ```js
  const env = pmrem.fromCubemap(crt.texture).texture; scene.environment = env;
  for (const m of [stillWater, casc.mats[0], M.ishtar, M.lions, M.throne, M.glaze]) { m.envMap = env; m.needsUpdate = true; }
  stillWater.envMapIntensity = 1.0;   // physically matches the visible sky
  casc.mats[0].envMapIntensity = 0.8;
  M.ishtar.envMapIntensity = M.lions.envMapIntensity = M.throne.envMapIntensity = M.glaze.envMapIntensity = 0.9;
  ```
  Also in `stillWaterMaterial()`: `color: 0x141a14` (water albedo is about 0.02–0.05; 0x3c4636 is a painted surface), `roughness: 0.04`, `normalScale` 0.12. The basins will then mirror the sky and the shaduf frames, which is the shot's point.

### 3. CRITICAL: Shadow bias causes peter-panning and short, detached figure shadows everywhere
- **When:** 0–9 s (people and donkey on the promenade), 18.5–27.5 s (shaduf operators), 37.5–48 s (royal party).
- **Evidence:** `d7_donkey.jpg` / `d8_donkey_tight.jpg`. The driver's and donkey's shadows start well away from the feet and are about half the correct length. A 1.7 m figure at 9.5° should throw a 10 m shadow.
- **Cause:** In `main.js` the light has `sun.shadow.bias = -0.0004` with an ortho depth range of `near 100 / far 3500`. That is 0.0004 × 3400 = **1.36 m** of depth bias, so the first 1.36 m of every shadow is cut off. `normalBias = 0.6` m raises each receiver 0.6 m, which at a 9.5° sun shortens each shadow by 0.6 / tan 9.5° = **3.6 m**, and anything under 0.6 m (feet, basin rims, rill edges, low shrubs) casts nothing. This is also the likely cause of the bright vertical hairlines at abutting wall boxes in s3 (19–27 s, `v19_crop.png`).
- **Fix:** In `frameShadow()`:
  ```js
  sun.position.copy(target).addScaledVector(sunDir, 900);
  c.near = 900 - radius*1.6; c.far = 900 + radius*1.6;            // depth range ~ 3.2 R instead of 3400 m
  const texel = 2*radius/4096;
  sun.shadow.normalBias = 1.5*texel;                               // 0.044 m (R=60) … 0.31 m (R=420)
  sun.shadow.bias = -0.5*texel/(c.far - c.near);                   // about half a texel of depth
  ```
  Make sure tall casters (the ziggurat, the 23 m walls) still fall inside near/far. Use `radius*1.6 >= 600` if needed. Overlap abutting wall boxes by 2–3 cm in `architecture.js` `box()` (or merge them) to close the seams.

### 4. MAJOR: Too little fill, crushed shadows, no highlights, IBL not matched to the visible sky
- **When:** s5 37.5–48 s: 15–20 % of picture pixels below 20/255; lawn RGB (12, 23, 12); figures in shade lose their form. s3, s4, s6 (48–53 s): foliage in shade goes black-green. Every shot: the 99.5th percentile peaks at about 170–194/255, so there are no true highlights, and the wides (s1/s2, p5 = 50–73, p95 = 165) look milky and low-contrast.
- **Cause:** `scene.environmentIntensity = 0.38` makes the IBL 2.6x weaker than the sky in frame, so the visible sky is not what lights the scene. At a 5–9° sun, sky irradiance on horizontal surfaces should *exceed* direct sun (sin 7° = 0.12). `HemisphereLight(0xb8c4d8, 0x8a6a48, 0.12)` is negligible. The PMREM's lower hemisphere is the Preetham "below horizon" colour, not the sunlit alluvium, so there is no warm ground bounce. `toneMappingExposure 0.55` then keeps the sunlit brick around 0.65 display.
- **Fix:**
  - `main.js`: `scene.environmentIntensity = 0.9` (1.0 is the physically consistent value). Drop the hemisphere light to `0.05`, or remove it.
  - In `updateEnv()`, add a ground disc to the env scene `s2` so the IBL includes warm bounce:
    ```js
    s2.add(new THREE.Mesh(new THREE.CircleGeometry(950, 48).rotateX(-Math.PI/2).translate(0,-2,0), new THREE.MeshBasicMaterial({ color: new THREE.Color(0.14, 0.10, 0.065) })));
    ```
  - `renderer.toneMappingExposure` 0.55 to about 0.62, then trim per shot if needed. Target: sunlit brick about 200–215/255, sky about 180–200/255, shaded lawn no lower than about 35/255.
  - Add ambient occlusion so the extra fill does not flatten interiors: `GTAOPass` (`three/addons/postprocessing/GTAOPass.js`) after the `RenderPass`, with `blendIntensity 0.8`, `radius 1.5`, `distanceFallOff 1`. Today the IBL is completely unoccluded: arch and gallery interiors (28–36 s), the pergola soffit (37–48 s) and the vault mouths receive full sky, and the figures on the lawn have no contact darkening.
  - Re-run `updateEnv()` at each shot change, not once at t = 0 (`envBuilt`). The sun drops 5° over the film, and the env, river `tSky` and still-water reflections should follow.

### 5. MAJOR: Shadow coverage cut-off; distant city and ziggurat cast no shadows
- **When:** 9–18.5 s (s2), 53–60 s (s6). `d4_zig.jpg`: the ziggurat (about 90 m tall at x = 330, z = 850) and the whole southern city are flat-lit. At an 8° sun the ziggurat should lay a shadow about 600 m long across the city, which would be the strongest graphic element in the establishing shot. The near city, inside the 420 m frustum, does carry shadows, so shadowed and unshadowed districts sit side by side with nothing explaining the change.
- **Fix:** Use cascaded shadows: `three/addons/csm/CSM.js` with `cascades: 3`, `maxFar: 3000`, `mode: 'practical'`, `shadowMapSize: 4096`, `lightDirection: sunDir.clone().negate()`, and call `csm.setupMaterial(m)` in `finalizeMaterials`. Simplest option: for s2 and s6 only, set `shadowRadius: 1100` with `shadowCenter: [250, 0, 450]` and accept 0.5 m texels on the city. Coarse but correct shadows beat no shadows at this sun angle.

### 6. MAJOR: The river receives no shadows
- **When:** s2 (9–18.5 s) and s6 (55–59 s). The west-bank walls (about 12–18 m) should throw 70–110 m shadows east across the 150 m wide river. The silty water should show them clearly, because the diffuse "body" term is significant. The custom `EuphratesShader` has no shadow-map code.
- **Fix (simple):** in `buildRiver()`, add a co-planar overlay:
  ```js
  const sh = new THREE.Mesh(geo.clone(), new THREE.ShadowMaterial({ color: 0x140f08, opacity: 0.35, depthWrite: false }));
  sh.rotation.x = -Math.PI/2; sh.position.set(river.position.x, L.RIVER.level + 0.02, 0); sh.receiveShadow = true; sh.renderOrder = 1;
  ```
  The proper fix is to include `<shadowmap_pars_fragment>` / `getShadow()` in the river shader and multiply only `body` and `spec` by the shadow term, leaving `refl` untouched.

### 7. MAJOR: Reflected foliage and reeds turn into white "sky blobs"
- **When:** All river shots. Clearest in `d5_crop.png` (west-bank reeds reflect as glowing white patches) and in s1 0–9 s (the garden planting's reflection is speckled with pale blue).
- **Cause:** `hookSkyless()` clears the reflection RT to alpha 0 and hides the sky. The shader then does `mix(skyR, rr.rgb, rr.a)`. Alpha-to-coverage foliage writes fractional alpha, especially on thin reeds, so the cube sky shows through opaque leaves. MSAA resolve also leaves rgb premultiplied by coverage, so `mix(…, rr.a)` double-weights the edges.
- **Fix (preferred):** Remove `hookSkyless`. The Preetham sky and the cloud deck reflect correctly in a planar mirror, because the sky dome is centred on the camera and has a 4 km radius. Use `tSky` only where the distorted UV leaves the texture:
  ```glsl
  bool inside = all(greaterThan(ruv, vec2(0.002))) && all(lessThan(ruv, vec2(0.998)));
  vec3 refl = inside ? rr.rgb : skyR;
  ```
  Keeping the fallback compositing is also an option, but then make it premultiplied: `refl = rr.rgb + skyR * (1.0 - rr.a);`.

### 8. MAJOR: Cascade sheets bloom into a glowing white rectangle
- **When:** 31.5–36 s: the upper cascade lip is a hot white lamp (`v33_crop.png`); also at 51–52 s.
- **Cause:** `fallMat` uses a near-white map (albedo about 0.9) at `roughness 0.08`. The curved lip faces up and west into full sun, giving diffuse of about 4.7 × 0.9 / π plus specular, which exceeds the bloom threshold of 0.92. Foam `PointsMaterial` (0xe8f0f0, unlit) also stays white in shade (28–30 s, `d7` right edge).
- **Fix:** In `buildCascades()`:
  - `fallMat.color.setRGB(0.42, 0.48, 0.47)`, `roughness: 0.22`, `opacity: 0.85`, with an explicit envMap as in issue 2.
  - Clamp the lip normal so it is not facing straight up: tilt the top 2 rows of `g`, or reduce the `-1.1*s*s` bulge to `-0.6`.
  - Foam: `pm.color.setRGB(0.55, 0.58, 0.58)`. Better, multiply in the vertex shader by a `uShade` uniform (0.4 in shade shots s3/s4, 1.0 otherwise), or switch to a lit sprite.

### 9. MAJOR: The cirrus deck renders darker than the sky ("smoke", not sunlit cirrus)
- **When:** All shots with sky: 0–9 s, 9–18 s, 27.5–37 s.
- **Evidence:** At 3.0 s, cloud pixels are (131, 122, 114) against adjacent sky (143, 139, 131) to (154, 162, 152). Lit cirrus at a 9° sun, seen 90–180° from the sun, should be brighter than the sky behind it and slightly pink-gold. Here they read as grey-brown smudges.
- **Cause:** `clouds.js`: `gl_FragColor = vec4(col*0.55, …)`, with `lit = sunColor*1.1*(1,.8,.62)`, where `sunColor` is the fog sun colour (about 0.85, 0.6, 0.37). The `shade` term has no skylight component.
- **Fix:**
  ```glsl
  vec3 lit   = sunColor * (2.2 + 5.0*fwd) * vec3(1.0, 0.86, 0.74);
  vec3 shade = vec3(0.42, 0.47, 0.60) + sunColor*0.35;           // sky-lit underside + multiple scatter
  vec3 col = mix(lit, shade, smoothstep(0.45, 1.0, d)*0.45);
  gl_FragColor = vec4(col, d*0.6*horizon);
  ```
  Then check that the lit edges are about 1.2–1.4x the local sky luminance. Also lower `fbm` contrast in the streak term so it reads as fibrous cirrus rather than blobby altocumulus (`p.y*3.0` to `p.y*5.0`, `0.35` to `0.5`). The PMREM copy (`cl2`) inherits the change, which also warms the IBL.

### 10. MAJOR: Fog colour does not match the sky horizon, leaving a bright stripe at the horizon
- **When:** 9–18.5 s, 53–59 s, 0–9 s (weaker).
- **Evidence:** At 10 s the horizon band is (193, 173, 141), the sky above (167, 161, 152) and the ground below (169, 139, 97). That is a cream ribbon brighter than both. Fogged ground converges to `fogColor (0.86, 0.74, 0.58)`, but the Preetham sky near the horizon is a cooler, darker blue-white, so the two never meet.
- **Fix:** Apply the same haze to the sky. Patch `Sky` material `onBeforeCompile` (in `main.js` after creating `sky`) to blend toward the fog in-scatter colour near the horizon:
  ```glsl
  float hz = exp(-max(direction.y, 0.0) * 18.0);
  float sa = pow(max(dot(direction, sunDirection), 0.0), 6.0);
  texColor = mix(texColor, mix(fogColorU, fogSunColorU, sa*0.85) * hazeScale, hz * 0.85);
  ```
  Pass `fogColor` / `fogSunColor` as uniforms. `hazeScale` is about 1.0–1.15, tuned so ground and sky meet without a line. Apply it to both `sky` and the env `sk` so the IBL matches. Alternatively, derive `fog.color` each shot by sampling the sky at elevation 1° and the camera azimuth. Also give the fog a little blue at low density (`fogColor 0.80, 0.74, 0.64`) so distant shaded faces cool down.

### 11. MINOR: PCFSoft penumbra is a fixed texel width, so softness changes from shot to shot
- `sun.shadow.radius = 2.5` does nothing with `PCFSoftShadowMap`, which ignores `radius`. The penumbra is about 1.5 texels: 3 cm in s5 (R = 60, razor-sharp palm-frond shadows 15 m from their trunks) versus 20 cm in s2. Sun penumbra is 0.0093 rad × occluder distance, stretched 6x on the ground at grazing incidence, so a palm crown 10 m up should give about 0.5 m of softness on the lawn.
- **Fix:** Use `THREE.PCFShadowMap` and set `sun.shadow.radius = clamp(0.25 / texel, 1, 8)` per shot in `frameShadow()`. Or use `VSMShadowMap` with `radius 4`, `blurSamples 16`, watching for light bleeding at the pergola.

### 12. MINOR: Glazed brick has no gloss; the sunlit glaze goes lavender
- 37.5–48 s pavilion panel; Ishtar/Processional glaze at 53–59 s. In shade the blue reads like emissive plastic (26, 37, 75), and in sun like greyed lavender (80, 75, 102), with no sky sheen or brick-edge highlights. The env override (issue 2) is the main cause.
- After issue 2: set `roughness: 0.18` for `ishtar/lions/throne/glaze`, and give `glaze` (plain) a normal map (`plainGlaze.normalMap`, `triNS 0.8`) so each glazed brick catches its own highlight. Clamp glaze albedo saturation: ground (30, 80, 148) to about (40, 78, 130). Lapis glaze is deep but not pure primary blue.

### 13. MINOR: Water normals have no distance LOD, causing a mottled "pool" look and moiré near the horizon
- 0–9 s: the river shows a blotchy blue-white cloud pattern up close and line moiré far out (left of frame at 3 s). The 48 m-period octave (`p*0.021`) at amplitude 0.55 makes swells that a broad, slow Euphrates would not have.
- **Fix:** In the `EuphratesShader` fragment:
  ```glsl
  float lod = clamp(dist/400.0, 0.0, 1.0);
  n = normalize(vec3(n.x*mix(0.35,0.08,lod), 3.0, n.z*mix(0.35,0.08,lod)));
  vec3 skyR = textureLod(tSky, Rd, mix(1.0, 4.0, lod)).rgb;   // GLSL3; or textureCubeLodEXT
  ```
  Stretch the first octave along the flow, `p*vec2(0.03,0.012)`, for current-aligned streaks. Lerp `waterColor` toward silt (0.16, 0.14, 0.09) for a more Euphrates-brown body.

### 14. MINOR: Foliage dithering and dark foliage in shade
- 37.5–53 s cypresses and pomegranates show a speckled, noisy alpha-to-coverage pattern (`d1_feet.jpg`, `v50.5.png` left). The translucency term (`foliage()`, `bl = pow(dot(vd,sun),3)`) only fires when looking toward the sun, which never happens in this cut, so leaves never get warm transmitted light.
- **Fix:** Add a view-independent wrap/transmission term so backlit leaves glow on any shaded side that faces the sun:
  ```glsl
  gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransl * 0.25 * max(dot(-normal_world, fogSunDir), 0.0);
  ```
  Raise `core` material albedo `(0.10, 0.16, 0.09)` to `(0.13, 0.20, 0.10)`. Use `alphaHash: true` instead of `alphaToCoverage`, combined with the temporal grain, or raise the composer RT to `samples: 8` for less structured dither.

### 15. MINOR: No backlit shot, so the best golden-hour cues are never used
- Every shot looks away from or across the sun, so there is no sun glitter on the river, no sun-side Mie glow, no rim light on figures, and no leaf translucency. The look therefore reads as "warm afternoon" rather than golden hour. This is a camera note more than a lighting one. Turning s1's opening 20–30° toward the WSW, or ending s6 with the sun at frame edge, would use the existing `uSunI` glitter and `fogSunColor` in-scatter.

### 16. MINOR: Skin and cloth
- Skin reads as a flat dark brown and cloth as uniformly matte. Fine at these sizes, but in the s5 medium shot (37.5–48 s) the faces have no modelling.
- Skin: `roughness 0.55`, `sheen` via `MeshPhysicalMaterial` (`sheen 0.3`, `sheenColor 0xff9a70`) to fake SSS rim.
- Robes: `MeshPhysicalMaterial({ sheen: 0.5, sheenRoughness: 0.6 })` for wool/linen, and keep saturation below about 0.75 (the reds 0x9c2a22 are fine; the blue 0x2f5aa0 is a little electric).

---

## Top 6 fixes (priority order)

1. **Moat plane over the river:** start the moat at `L.RIVER.xEast` in `buildMoat()`.
2. **Environment intensity override:** assign `envMap = env` explicitly to still water, cascades and glaze in `updateEnv()`. Darken the still-water albedo to 0x141a14 and set roughness 0.04.
3. **Shadow bias:** tighten near/far to about ±1.6R, set `normalBias = 1.5 × texel` and `bias ≈ -0.5 texel` in `frameShadow()`. This restores contact shadows and full-length shadows.
4. **Fill and exposure:** `environmentIntensity 0.9`, a ground-bounce disc in the env scene, hemi 0.05, exposure about 0.62, GTAO, and rebuild the env per shot.
5. **Shadow coverage and river shadows:** CSM (or a larger s2/s6 frustum) so the ziggurat and city cast shadows. Add a `ShadowMaterial` overlay (or `getShadow()`) on the river.
6. **Sky integration:** relight the clouds (brighter than the sky; skylight on the shade side) and blend the sky horizon into the fog colour to remove the horizon stripe. Fix the reflection sky-alpha leak by not hiding the sky in the Reflector pass.
