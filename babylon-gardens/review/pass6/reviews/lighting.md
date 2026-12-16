# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 6

Reviewer: Lighting / Look-Development (same speciality as passes 1–5)

**Material reviewed**
- `review/pass6/hanging_gardens_pass6.mp4`, the contact sheets, and all raw render frames (`scratchpad/pass6/shot*/`, 1920x804). Every 0.5 s was measured and compared frame for frame with the pass-5 raws.
- Code: the pass-6 diff `7eb663f` (grade shoulder, throne joints and roughness, contact decals, ws-niche material, wet strips) and `fe6f66e` (contact decal gradient).
- 5 diagnostic stills from a scratch copy of the project (port 8264, 1920x804, t = 46.5 s) testing glaze and paving variants.

**Scratch files** are in `/tmp/claude-0/s/256094680244/scratchpad/rev6_lighting/`:
- Scripts: `stats.py`, `chan.py`. Per-frame numbers: `stats6.txt`.
- Pass-5 vs pass-6 crops: `cmp_s1_wall.png`, `cmp_s5a_sun.png`, `cmp_s5_glaze.png`, `cmp_s3_culv.png`, `cmp_s4_wet.png`, `cmp_feet.png`.
- Tests: `d1/s5_*.jpg`, `cmp_glaze6.png` (base / roughness 0.4 / roughness 0.4 + blue tint), `cmp_pave6.png`.
- The scratch project `proj/` exposes `window.__M`, `__grade` and `__hemi`. `tools/preview2.js` runs a `pre` JS snippet per view. Nothing in the project tree was changed.

## 1. Scores

| Area | P1 | P2 | P3 | P4 | P5 | **P6** | Verdict |
|---|---|---|---|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | 6 | 7.5 | 8 | 8 | **8** | Unchanged and correct. The sun sits at 260° with a warm low key. The s5a contre-jour and s5 front light are consistent. The residual is cosmetic: s6 envs are still built at `envT: 42`. |
| (b) Shadow quality | 4 | 6 | 7 | 7.5 | 7.5 | **8** | The contact decals (r 0.55, opacity 0.55, denser core) now read as soft pools behind every hem at 46.5 s (`cmp_feet.png`). The black-void recesses at 18.5 s are gone. Niche back luma is about 80 vs 22 in pass 5, against a shaded wall face of about 95. They now read as shallow blind niches, though the depth cue is slight. Texel snap and PCF `radius` are unchanged (deferred). |
| (c) Ambient / fill / exposure | 4 | 5 | 5 | 6.5 | 7.5 | **8.5** | **The must-fix is done.** R ≥ 250 is 6.3–10.2 % → **0.6–1.1 %** in s1 and 4.9–5.7 % → **0.2 %** in s2. On the riverside wall at 4.5 s, the R = 255 share is 40 % → 7.9 % and the hue is back to orange-buff (R/G 1.311 → 1.286). p99.5 lost only 2 levels (218 → 216–219), so the glow survives. Everything else is unchanged to ±1 level: the s6 trough fix holds (51.0 s: 4.9 %<20, p50 41) and the 41.5 → 42 s step is p50 54 → 70. |
| (d) Reflections | 4 | 6 | 7 | 7.5 | 8 | **8** | The river and moat are unchanged and good. Throne glaze at 46.5 s is (149,135,153) → **(115,111,143)**: bluer, but still a pale periwinkle with a bright specular nick on every course. The roughness-0.28 step was too small for this sun-behind-camera geometry (N2 below). |
| (e) Atmospheric perspective, haze, clouds | 6 | 6 | 7.5 | 8 | 8.5 | **8.5** | Unchanged. Side effect of the shoulder: in s5a the sun-gap no longer reaches white. The brightest pixel is (250,245,226), the >245 share is 1.7 % → 0 %, and p99.5 is 247 → 236. The burst now reads creamy rather than hot (`cmp_s5a_sun.png`). That is defensible for a hazy dusk, but it is a small loss of punch (N3). |
| (f) Material response | 5 | 6 | 6.5 | 7 | 7 | **7.5** | The throne joints landed: column std 0.8 → 10.1 and row std 20.2 → 11.0, so the panel reads as glazed brick, not a blind. The wet strips are lighter and less saturated: (130,88,44) → (151,111,64), R/B 2.95 → 2.36. They are still untextured. New observation: the summit paving in arbour shade reads olive/khaki (87,79,54) with teal-grey bricks, against warm walls (190,144,73) (N4). |

**Overall: about 8.2 / 10.** For comparison: P1 4.8, P2 5.8, P3 6.8, P4 7.4, P5 7.8.

**MUST-FIX: none.** The one pass-5 must-fix, the red-channel clip, is solved and measured. Everything below is polish. The lighting is at delivery quality for this renderer.

## 2. Status of pass-5 findings

| # | Pass-5 finding | Status | Evidence |
|---|---|---|---|
| N1 (MUST) | The white point clips red on sunlit brick in s1 and s2 | **Fixed** | Shoulder line in `grade` as specified. `chan.py`: s1 R≥250 is 0.6–1.1 % (was 6.3–10.2), s2 0.2 % (was 4.9–5.7), s3–s6 0.0 %. G never clips. Pier faces have brick modulation again (`cmp_s1_wall.png`). |
| N2 | Pavilion glaze louvred and lavender | **Partly fixed** | Joints are fixed: column std 0.8 → 10.1. The colour is only partly fixed: (149,135,153) → (115,111,143), with B−R 4 → 28. It still reads periwinkle, with a white nick on each brick top. Tested `roughness 0.4`: **(77,88,138)**, a clear lapis, with row std 11.0 → 4.5 and joints still legible (`cmp_glaze6.png` middle). |
| N3 | Wet strips are flat slabs | **Partly fixed** | Narrower, starting 0.3 m below the lip, colour `0x726250` at roughness 0.4. At 28.5 s they measure (151,111,64), much less "timber door". They are still a plain `MeshStandardMaterial` with no courses or joints. Visible only at 27.5–30 s at small size. |
| N4 | Black recesses on the water-stair face (18.5–20.5 s) | **Fixed** | They were the `ws-niches` (I mislabelled them as culverts in pass 5). Their material is now `M.brick`. Niche back (102,76,38) vs shaded face (121,88,43), with lit reveals (96,71,35). They now read as blind niches, not doorways. Slightly under-recessed, but acceptable (`cmp_s3_culv.png`). |
| N5 | Contact decals too small | **Fixed** | r 0.55, opacity 0.55, with a denser core. A soft pool is visible under the king, the queen and the attendants at 46.5 s. No halo on the paving. |
| N6 | s5 → s6 exposure join | Holds | p50 at 47.5 s / 48.0 s is 68 / 68. |
| P4 N7 | s6 env frozen at `envT 42` | Not fixed (cosmetic) | Invisible. |
| P3 N6 | Shadow texel snap | Deferred (accepted) | No crawl is visible in the s6 raws. |
| P1 #11 | PCFSoft ignores `radius` | Not fixed | Cosmetic. |
| — | s5a rim light | Deferred (accepted) | — |

## 3. New findings

### N1. (none at must-fix level)

### N2. POLISH: the throne glaze still reads periwinkle under the frontal low sun (42–49 s)
- **Evidence:** right panel at 46.5 s (x 1012–1045, y 240–330) is (115,111,143). Every course carries a bright specular nick on its upper bevel (row std 11).
- **Cause:** the camera is down-sun, so the whole panel sits in the specular lobe of a warm sun and a warm sky. At roughness 0.28 the lobe still has enough peak to desaturate the cobalt.
- **Fix (tested, `d1/s5_glazeA.jpg`):** in `architecture.js` `makeMaterials`, set `throne` roughness **0.28 → 0.4**.
  - Result: (77,88,138), a true lapis. Row std is 4.5 and the joints are still visible (col std 5.8). Shading and the dark chamber are unaffected.
  - Adding `color.setRGB(0.8,0.88,1.1)` gives (75,84,144). The gain is marginal, so it is not needed.
  - Leave `ishtar` and `lions` at 0.2, because they are seen raking.

### N3. COSMETIC: the s5a sun-gap lost its hot core (37.5–42 s)
- **Evidence:** max pixel (255,254,229) → (250,245,226). Share >245 is 1.7 % → 0 %, and p99.5 is 247 → 236.
- **Cause:** the shoulder `1 − 0.15·exp(−(c−0.85)/0.15)` compresses everything above 0.85. The core only reaches 250 at about c 1.3 after the white mapping.
- **Fix (optional):** add a `uShoulder` uniform (1 = on), multiply the `step(...)` mix by it, and set it to **0.4** in s5a in `render()` / `cameraForShot`. That lets the sun core reach about 253 again. The s5a shot has no red-on-brick risk: R ≥ 250 is already 0 % there. Alternatively, accept it as-is: the creamier burst suits the haze.

### N4. POLISH: the summit paving in arbour shade reads olive/khaki (42–49 s)
- **Evidence:** at 46.5 s the paving (x 900–1300, y 700–790) is (87,79,54), R/G 1.10. Individual bricks read teal-grey (`cmp_pave6.png` top). In the same frame the sunlit brick wall is (190,144,73), R/G 1.32.
- **Cause:** sky-dominated IBL in shade, plus the grade's cool shadow tint (`col*vec3(0.94,1.0,1.04)` on l < 0.45), applied to a pale buff albedo. Pass 5 is identical, so this is not a regression. It is the largest surface in the hero frame, and it pulls the royal palette toward drab.
- **Fix (tested, `d1/s5_pavwarm.jpg`):** `M.paving.color.setRGB(1.1, 1.0, 0.9)` in `makeMaterials`. Result: (93,79,50), R/G 1.18. That is warm-neutral, as sun-baked brick in skylit shade with warm bounce from the walls should be. It also nudges s2/s3 walkway tops slightly warmer, which is harmless.
  - Alternative, s5 only: lower the cool-shadow mix from 0.18 to 0.10 via a uniform during s5. I could not verify this, because a runtime shader swap did not recompile in the preview.

### N5. POLISH (carry-over of pass-5 N3): the wet strips are untextured
- Use a clone of `M.brick` (map plus triplanar) with `color 0x9a8a78` and roughness 0.4, instead of the flat `0x726250`. That gives darkened real brick with courses.
- Low priority: the strips are small and short-lived on screen.

## 4. Top-6 prioritised fix list

**MUST-FIX: none.**

**Polish (in order):**
1. **Throne glaze roughness 0.28 → 0.4** (`architecture.js` `makeMaterials`, `throne`). Tested: (115,111,143) → (77,88,138), a true lapis, with joints kept. One number.
2. **Warm the paving albedo**: `M.paving.color.setRGB(1.1,1.0,0.9)`. Tested: s5 paving goes olive (87,79,54) → warm-neutral (93,79,50).
3. **Optional s5a shoulder relief**: a `uShoulder` uniform in `grade`, set to 0.4 in s5a, so the sun-gap core goes back from 245 to about 253. Zero clip risk there.
4. **Textured wet strips**: a darkened `M.brick` clone (`0x9a8a78`, roughness 0.4) in `water.js` `buildCascades`.
5. **Niche depth cue**: tint the `ws-niches` brick by about 0.8 (`M.brick.clone()` with `color 0xcccccc`), so the backs sit about 25 % below the shaded face rather than 15 %.
6. **Carry-overs, only if the files are touched anyway**: per-frame `envT` in s6, shadow texel snap, PCF `radius`, and the s5a rim (all deferred, none visible).
