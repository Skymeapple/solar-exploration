# Lighting & Look-Dev Review: Hanging Gardens of Babylon, pass 5

Reviewer: Lighting / Look-Development (same speciality as passes 1–4)

**Material reviewed**
- `review/pass5/hanging_gardens_pass5.mp4` and the contact sheets.
- All raw render frames (`scratchpad/pass5/shot*/`), measured every 0.5 s and compared frame for frame with the pass-4 raw frames.
- 12 diagnostic stills from a scratch copy of the project (port 8264, 1920x804).

**Scratch files** are in `/tmp/claude-0/s/256094680244/scratchpad/rev5_lighting/`:
- Luminance and channel-clip scripts: `stats.py`, `chan.py`. Per-frame numbers: `stats4.txt` and `stats5.txt`.
- Stills: `d1/`. Comparisons and crops: `cmp_*.png` and `c_*.png`.
- The scratch project is `proj/`. In it, `renderAt(t, ov)` accepts `shoulder`, `throneJ`, `trough`, `cr` and `co` overrides, `grade` has a `uShoulder` uniform, and `glazedTextures` has a `joints` flag. Nothing in the project tree was changed.

**Code read:** the pass-5 diffs `f366c46` (lighting/modelling), `7e9e154` (cinematic), `10c9dfc` (glaze head joints, contact shadows) and `ab23edb`, plus the current `grade`, `render()`, `frameShadow()` and `addContactShadow()`.

## 1. Scores

| Area | Pass 1 | Pass 2 | Pass 3 | Pass 4 | **Pass 5** | Verdict |
|---|---|---|---|---|---|---|
| (a) Sun/sky plausibility & consistency | 6 | 6 | 7.5 | 8 | **8** | Nothing in the sun or sky changed, and nothing needed to. One sun at 260° covers s5a and s5. The s5a contre-jour motivates the cheat, and the s6 azimuth eases out before any sky is framed. The residual is unchanged: every s6 env is still built at `envT: 42` (N7, invisible). |
| (b) Shadow quality | 4 | 6 | 7 | 7.5 | **7.5** | Contact decals now exist (`addContactShadow`, r 0.42, opacity 0.35), but at that radius most of the decal is hidden under the robe hems. Measured darkening beside the hems at 46.5 s is about 5–10 %, which you can't see (`c_feet_pass5.png`). The new blind culverts in the feeder wall render as **black voids** at 18.5–20 s: their backs measure 22 luma, while cast shadows on brick in the same frame are 52–55 (N4). The s5a cast shadows remain the best in the film. Texel snap and PCF `radius` are unchanged. |
| (c) Ambient / fill / exposure | 4 | 5 | 5 | 6.5 | **7.5** | **The s6 trough is fixed.** At 50.5 s, %<20 is 25 → 10.7 % and p50 34 → 44. At 51.0 s it is 4.7 % with p50 42, and every frame over 49.5–53 s now meets the target. **The white point lands:** s1 p99.5 is 196–200 → 218–221, s2 is 199 → 214–220, the title wide is 199 → 216, and the walls finally glow. The 41.5 → 42 s cut is p50 54 → 73, which reads as a natural step from contre-jour to front light. **New regression (N1):** the white point drives the **red channel into clipping**, with 6–10 % of the frame at R ≥ 250 in s1 and 5–6 % in s2 (pass 4: 0.0–0.1 %). The sunlit wall faces flatten and drift from orange-buff to yellow. That is my pass-4 recommendation failing. I measured luma only. |
| (d) Reflections | 4 | 6 | 7 | 7.5 | **8** | **The moat laser line is gone.** At 56 s, x 1000–1400 and y 255–320 contain no line (`c_moat_pass5.png`). `MOAT2` now ends at x 1500 and uses rough water at env 0.55. The river is unchanged and still good. Glaze now takes the sky env (0.9), so the brown-disc tint is gone. At s5, though, the pavilion glaze sits inside the low-sun specular lobe and reads as **pale lavender (149,135,153) rather than lapis** (N2). |
| (e) Atmospheric perspective, haze, clouds | 6 | 6 | 7.5 | 8 | **8.5** | Bloom threshold 0.96 in s5a fixed the left cypress: at 40 s it keeps its texture (crown mean 92) instead of a 150 px milky smear. Exposure 0.92 trims the sun-gap clip from 2.2 % to 1.0–1.7 %, all of it inside the sun disc and haze, which is legitimate. The horizon blend still holds at 56 s. The end wide is now clean under the title, and the white point gives the haze a believable luminous top. |
| (f) Material response | 5 | 6 | 6.5 | 7 | **7** | Lower `normalScale` softened the glaze course highlights: row-stripe std at 46.5 s fell from 26.8 to 18.6. But **the head-joint fix landed on the wrong material.** The pavilion surround uses `M.throne`, which is built with `band:true`, so the joints are never drawn. Column std across the panel is 0.9, which means no vertical structure at all, and the louvre look persists behind the king (N2). The new wet-brick strips behind the cascades are a flat, untextured orange-brown slab, (128,74,30) at 28.5 s, and read as a timber door (N3). Skin and cloth are unchanged, and there is no s5a rim (deferred). |

**Overall: about 7.8 / 10.** For comparison: pass 1 about 4.8, pass 2 about 5.8, pass 3 about 6.8, pass 4 about 7.4.

Both pass-4 must-fixes are solved and measured: the s6 trough and the moat line. The white point gives the wides the photographic top end they lacked. What remains:
- One must-fix that I caused (the per-channel red clip). It is a tested one-line change.
- A cluster of polish items on the hero s5 frame: glaze joints, glaze hue and contact shadows.

## 2. Status of pass-4 findings

| # | Pass-4 finding / top fix | Status | Evidence |
|---|---|---|---|
| Top 1 / N1 | Moat laser line under the title (54–58 s) | **Fixed** | `moatWater` (roughness 0.14, envExplicit 0.55) and `MOAT2.x1` 14 000 → 1500, with end walls at both ends. At 56 s the max luma in the title band is 225, but that comes from the brightened wall tops and haze. There is no line (`c_moat_pass5.png` vs `c_moat_pass4.png`). |
| Top 2 / N2 | s6 rise too dark (50–51 s) | **Fixed** | The curve differs from my proposal: it starts at 1.5, matching the new s5 exposure, and peaks at 1.7. The target is met everywhere: %<20 is 6.6–7.3 % at 49–50 s, 10.7 % at 50.5, 4.7 % at 51.0 and 1.5–2.2 % at 51.5–52.5. p50 is ≥ 42 throughout. At 53.5 s %<20 is 10.3 %, but that is the cypress mass with the new black point ramping in. That is legitimate, and the frame reads (`f0144`). |
| Top 3 / N3 | Add `uWhite` to `grade` | **Fixed, with a side effect** | Implemented exactly as specified. p99.5 targets are met: s1 218–221, s2 214–220, s6 wide 216. The side effect is red-channel clipping in s1 and s2. See new N1. |
| Top 4 / N4 | Glaze louvre look, `envExplicit` on glazes, `normalScale` | **Partly fixed** | `envExplicit 0.9` is on all four glazes. `normalScale` is 0.45 on glaze and 0.6 on throne. Head joints were added to `glazedTextures` only for `!band`, i.e. `M.glaze`. The s5 pavilion surround (`pav-glaze`, `architecture.js:201`) uses **`M.throne`**, so nothing changed where it matters. See N2. |
| Top 5 / N5 | Contact grounding of the royal party in s5 | **Partly fixed** | `addContactShadow(rig, 0.42, 0.35)` is on every summit figure. At 0.42 m the decal barely clears the hem, so the visible ring is about 5 cm. Tested at r 0.62 and opacity 0.5 (`cmp_contact.png`, lower half): soft pools read clearly behind every hem and nothing looks pasted on. See N5. |
| Top 6 / N6a | s5a rim light | Deferred (accepted) | Robe backs measure (85,69,40), darker than the sunlit floor streaks (93,75,47). That is physically right for contre-jour. A rim would be a grace note, not a fix. |
| N6b | s5a bloom threshold 0.96 | **Fixed** | The left cypress has texture at 38–42 s. |
| N6c | s5a exposure | **Done (0.92)** | p50 54–55. Clip is 1.0–1.7 %, all of it in the sun and haze gap. |
| N7 | s6 env frozen at envT 42 | Not fixed (cosmetic) | Unchanged. Invisible. |
| p3 N6 | Shadow texel snap | Deferred (accepted) | `frameShadow` is unchanged. No crawl is visible in the 24 fps raws of s6. |
| p1 #11 | PCFSoft ignores `radius` | Not fixed | Cosmetic. |

## 3. New findings

### N1. MUST-FIX: the white point clips the red channel on sunlit brick in s1 and s2 (0–18.5 s)
- **Evidence** (`chan.py`): the fraction of the frame with R ≥ 250 is:

  | Shots | Pass 4 | Pass 5 |
  |---|---|---|
  | s1 | 0.0–0.1 % | **6.3–10.2 %** |
  | s2 | 0.0 % | **4.9–5.7 %** |
  | s6 wide | — | 0.9 % |

  - On the sunlit riverside wall at 4.5 s (x 1100–1400, y 380–460), 39 % of pixels have R = 255, and 49 % on the quay face.
  - G and B never clip, so each pixel's hue moves toward yellow as its brightness rises. The lit pier faces of the garden front lose their brick modulation (`cmp_s1_wall_p4_p5.png`).
  - Luma p99.5 (218) hides this. My pass-4 test measured luma only.
- **Cause:** `col = max(col - uBlack, 0.0) / (uWhite - uBlack)` scales each channel by 1/0.81 (s1). The ACES and S-curve output for sunlit brick is already about (0.86, 0.66, 0.33), so R goes above 1 and is hard-clipped.
- **Fix (tested, `d1/s1_045_sh1.jpg`, `cmp_s1_shoulder.png` middle):** in `main.js` `grade`, directly after the black/white line, add a C1 per-channel shoulder with its knee at 0.85:
  ```glsl
  col = mix(col, 1.0 - 0.15*exp(-(col - 0.85)/0.15), step(0.85, col));
  ```
  - Result at 4.5 s: R ≥ 250 goes 6.58 % → **0.88 %**, p99.5 stays at **218**, and p5 and p50 are unchanged (56/171). The pier faces get their brick texture back.
  - A max-channel, hue-preserving variant (`sh2`) is also clean (0.47 %, 0.13 % in s2, 0 % at 56 s), but it lowers p99.5 to 206–211 and gives back part of the "glow". I recommend the per-channel version.
  - The cost is zero, and the change does nothing to any pixel below 0.85, so the darker shots are unaffected.

### N2. SHOULD-FIX: the pavilion glaze behind the king is still louvred, and it reads lavender, not lapis (42–49 s)
- **Evidence at 46.5 s** (right panel x 1012–1045, y 240–330):
  - Mean colour is **(149,135,153)**.
  - Column std is **0.9**, so there are no head joints.
  - Row std is 18.6, so the courses read as horizontal slats. The left panel is the same.
- **Cause:**
  - The pass-5 head joints are drawn only when `band:false`, which covers `M.glaze` alone. `pav-glaze` uses `M.throne` (`rows: ['palmette','lion']`). The surround is about 1 m wide, so it only ever shows that texture's plain blue ground, with no joints.
  - The glaze's colour comes from the frontal low sun behind the camera. That sun puts the whole surround inside the roughness-0.2 specular lobe of a warm sun and a warm low sky, and the specular washes the cobalt to mauve.
  - `specularIntensity` has no effect on `MeshStandardMaterial`. I tested it: identical pixels.
- **Fix (tested, `cmp_glaze.png`: base / joints / joints + roughness 0.3):**
  1. In `textures.js` `glazedTextures`, add a `joints = false` option and draw the staggered head joints when `!band || joints`. In `architecture.js`, build `throne` with `joints: true`. Result: column std 0.9 → 13.8, and the surround reads as glazed brick, not a blind.
  2. Set `M.throne.roughness` 0.2 → **0.28**. Result: the glaze goes (149,135,153) → **(103,99,126)**, visibly blue, with the course glint halved (row std 10.5). Leave `M.ishtar` and `M.lions` at 0.2, because they are seen at a raking angle where the gloss reads well.
  - Optional: raise the `throne` ground from `[26,66,146]` to `[22,60,160]` for a deeper cobalt under the warm key.

### N3. POLISH: the wet-brick strips behind the cascades are flat slabs (27.5–37.5 s)
- **Evidence:** at 28.5 s (`c_wetstrip.png`, x 1172–1196) the strip is (128,74,30) with std 16, while the dry brick beside it is (216,171,97) with std 38. It has no courses and no joints, and its saturated orange-brown reads as a timber door leaf beside the arch.
- **Cause:** in `water.js` `buildCascades`, `wetM` is a plain `MeshStandardMaterial({ color: 0x5e4a30, roughness: 0.3 })`.
- **Fix:**
  ```js
  const wetMat = M.brick.clone(); wetMat.color.setHex(0x7a6a58); wetMat.roughness = 0.4;
  ```
  - This needs `M` passed in, or `triplanar` applied to a clone of the brick map at 0.25 with normal 1.0.
  - Darkened, slightly desaturated real brick with a sheen is how wet fired brick looks. Physically, wetting darkens albedo by about 40–50 % and does not add saturation of that kind.

### N4. POLISH: the blind culverts in the feeder wall render as black voids (18.5–20.5 s)
- **Evidence:** at 18.5 s the recess backs at y 720–790 (x 175, 260, 355, 600, 740, 910) all measure about (26,17,9), luma 22. In the same frame, cast shadows on vertical brick (the shaduf-post shadows on the stair) measure (65,43,22), and the pier faces 115/85/42.
- A recess 0.5 m deep and 3 m wide (`architecture.js` blind-arch infill at z -63.1, wall face -63.6) sees most of the sky. Its back should be at least as bright as an ordinary cast shadow, about 50–60 luma.
- At 22 the recesses read as open, deep tunnels, which also defeats the modeller's intent to make them "blind".
- **Likely cause:** the infill sits inside the 3.6 m-thick `placeWall` arch tunnel. The front faces of the infill boxes are shadowed by the tunnel's soffit and cheeks, and they get only the 0.05 hemi plus a dim IBL.
- **Fix:** bring the infill to z -63.35 (0.25 m recess). Alternatively, give the infill its own `M.brick` clone with `emissive 0x1a1208` as a stand-in for the missing sky bounce. Target: recess luma about 50 at 18.5 s.

### N5. POLISH: the contact decals are too small to read (42–48 s)
- **Evidence:** `addContactShadow` defaults to r 0.42 and opacity 0.35, which barely clears the robe hems (radius about 0.35–0.45).
- **Fix (tested, `d1/s5_465_contact.jpg`):** in `main.js:233`, call `addContactShadow(p, 0.62, 0.5)`.
  - The pools read under every hem at 46.5 s. They add no halo on the pale paving, and the s5a shot is unaffected, because there the figures' real cast shadows dominate.
  - Optionally stretch the decal 1.3× along the away-from-sun direction (az 80°), so it merges with the real cast shadow.

### N6. COSMETIC: the s5 → s6 join exposure moved
- s5 is now 1.5, and s6 starts at 1.5. The join is seamless: 47.5 s p50 71 → 48.0 s p50 71.
- Noted only so nobody "fixes" one side without the other.

### Carried over (unchanged, low priority)
- N7 (pass 4): set `envT` per frame after `ec > 0.05` in `cameraForShot`.
- Pass-3 N6: shadow texel snap in `frameShadow` (deferred by decision).
- PCFSoft `radius`.
- s5a rim light (deferred by decision).

---

## 4. Top-6 prioritised fix list

**MUST-FIX**

1. **Per-channel highlight shoulder in `grade` (N1).**
   - One GLSL line after the black/white mapping, knee 0.85: `col = mix(col, 1.0 - 0.15*exp(-(col-0.85)/0.15), step(0.85, col));`.
   - Tested: s1 R-clip 6.6 % → 0.9 %, p99.5 kept at 218, and below 0.85 nothing changes.

**Should-fix**

2. **Pavilion glaze (N2).** Add `joints: true` to the `throne` `glazedTextures` call, and draw the joints when `!band || joints`. Set `M.throne.roughness` to 0.28. Tested: the joints appear (col std 0.9 → 13.8) and the glaze turns blue again: (149,135,153) → (103,99,126).

**Polish**

3. **Contact decals (N5).** `addContactShadow(p, 0.62, 0.5)` in `main.js`. Tested.
4. **Wet chute strips (N3).** A darkened brick clone (`color 0x7a6a58`, roughness 0.4) instead of the flat `0x5e4a30` slab.
5. **Blind culvert recesses (N4).** Make the recess 0.25 m deep, or add a small emissive bounce, so the backs read at about 50 luma, not 22.
6. **Carry-overs if the files are touched:** per-frame `envT` in s6, shadow texel snap, and an s5a rim term.

**MUST-FIX: N1 only (the red-channel clip in s1/s2).** Everything else is polish. With N1 in, the lighting is at final quality for this renderer.
