# Hanging Gardens of Babylon: review pass 4, cinematography and editing

Reviewer role: feature-film director of photography and editor (epic VFX and high-end documentary). This is the same speciality as passes 1 to 3.

Material reviewed:
- `review/pass4/hanging_gardens_pass4.mp4`: 1440 frames at 24 fps, 1920x1080. I measured the picture with `crop=1920:804:0:138` (analysed at 480x201) and the caption band with `crop=1920:138:0:942`.
- The per-shot sheets and the raw 1920x804 shot frames in `scratchpad/pass4/shot0..6`.
- `src/camera.js`, `src/main.js`, `tools/compose.py` and `tools/render.js` at HEAD (bd840bf).

My working files are in `/tmp/claude-0/s/256094680244/scratchpad/rev4_cinematic/`:
- data and scripts: `gray.raw`, `band.raw`, `diff.npy`, `stats.py`;
- `trans.jpg`: the frames at 37.5, 41.96, 42.0 and 49.5 s;
- `s5a_head.jpg`: the eave across the top of s5a;
- `s3glitch.jpg`: the one-frame flash at 27.5 s;
- `crops.png`: native-resolution foliage crops from s4 and s5a;
- `grid.jpg` and `views/`: diagnostic renders on port 8262. They cover s5a start-key variants and s5 off-axis, tight and low variants. They were rendered through `renderView` with default env and exposure, so judge composition only, not tone.

Frame diffs in this pass are measured at 480 px wide. Pass 3 measured them at 1280 px, so the absolute values are not directly comparable. Luma means and percentiles are comparable.

## 1. Scores

| | Category | Pass 1 | Pass 2 | Pass 3 | Pass 4 |
|---|---|---|---|---|---|
| a | Composition and framing | 5 | 6 | 6.5 | **7.5** |
| b | Camera movement | 5 | 6 | 7 | **7.5** |
| c | Shot selection, pacing and edit | 5 | 6.5 | 6.5 | **7.5** |
| d | Colour grade, tonal range and mood | 5 | 6 | 5.5 | **6.5** |
| e | Lens and post (aliasing, noise, DOF) | 6 | 6 | 6 | **7** |
| f | Typography and captions | 6 | 6.5 | 7 | **8** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | 5.5 | 6 | **7** |

**a. Composition: 7.5.**
- **The new s5a (37.5–42 s) is the film's hero image** (raw shot4 f0072, t 40.0). It looks west out of the pavilion, over the backs of the party, down the arbour and into a low sun.
  - The cypress pair frames it like wings. The arbour lintel gives a second frame within the frame.
  - The king, in red, sits on the right third with the parasol over him, and the lit paving stripes lead to the light.
  - This is the composition a documentary DP builds the sequence around.
- The parasol tangent is gone. The bearer now stands to the king's left as seen from s5 and carries a diagonal pole, so the canopy no longer grows out of the tiara (t42.0 and t47.75).
- What remains:
  - s5 (42–48 s) is still the symmetrical proscenium: posts on both edges and the door dead centre. It now holds for 6 s, not 10.5 s, and it reads as the reverse of a strong shot, so it is acceptable.
  - s3 still gives about 40 % of the frame to the flat wall. This is a deliberate choice and it works as graphic mass.
  - The s2 ziggurat is still trimmed by the right edge at 14.75–16.25 s.
  - New: a soft dark eave bar runs across the top of s5a from 37.1 to about 39.9 s (N2).

**b. Camera movement: 7.5.**
- The 48.0 s join is now seamless. At frames 1151–1153 the luma is 68.5 / 68.3 / 68.4 and the diff is 2.74 / 2.73 / 2.61, which matches the neighbouring frames.
- The s6 end key was pulled in to `[-205,73,62]`. Per-second frame diff now peaks during the rise over the arbour (16.1 at 49 s, 15.4 at 52 s) and falls to 10.1 by 54 s, so the pull-back no longer races.
- s5a is a slow 2 m creep (0.44 m/s), the right energy for the shot.
- The s4 opening is still the busiest moving image: diff 15.5 in the first second, as the low camera crosses foliage. This is polish only.

**c. Shot selection, pacing and edit: 7.5.**
- The climax now has coverage: a contre-jour reverse, then a hard cut at 42.0 s to the frontal shot.
- Figure positions are continuous across the cut. They are driven by the same `t`, and the walkers are at x ≈ 30.5 on both sides. Screen positions mirror correctly: the queen is screen-left of the king in s5a and screen-right in s5, and the harp is left in s5a and right in s5. The 180° axial reverse does not break screen direction.
- Shot lengths are now 9 / 9.5 / 9 / 10 / 4.5 / 6 / 12 s, a much better rhythm than six near-equal blocks.
- Two defects:
  - **a one-frame flash at 27.500 s** inside the s3 → s4 dissolve (N1);
  - **a −14 luma drop at the 42.0 s cut** (82.9 → 68.8), going from the backlit shot to the front-lit one (N3).

**d. Colour grade: 6.5.**
- The film now has its golden contre-jour image, with warm haze, rim-lit figures and long shadow stripes.
- The s2 black floor is better: p2 is 36–61 (pass 3: 47–64).
- The s6 trough at 51.0 s rose from mean 38 to **51.5**.
- **s5 is darker again: mean 68–69 with p2 13**, against 74 in pass 3 and 83–90 in pass 2. That is despite `exposure` 1.28, against 1.12 in pass 3. The frontal, sun-behind-camera reverse is darker than the into-the-sun shot before it, which is backwards.
- s5a highlights clip: p98 reaches 245 and p99.9 reaches 249 at 40–41 s.

**e. Lens and post: 7.**
- Rendering at native 1920x804 has largely cured the leaf speckle and the 2x upscale softness (`crops.png`, s4 frames 84–85). s4 foliage now holds detail, with only mild crunch on the sunlit olive canopies.
- Residual: the cypress edges against the bright sky in s5a and s6 still show alpha-test "hair" (s5a f0072, x 350–600).
- The s5 → s6 DOF fade is clean.
- The 27.5 s frame is a render-pipeline glitch, counted here and under c.

**f. Typography: 8.**
- All four captions are now single lines. Ink runs from row 966 to rows 1032–1036 at 1080, leaving **44–48 px below** (29–32 px at 720p) and side margins of 246–398 px, all inside title-safe.
- The opening and end titles are elegant, with correct Cinzel tracking.
- Minor issues:
  - The second end-title sub-line ("No trace of the garden…") crosses the hazy horizon at about y 435, where cream on pale haze is low-contrast (t56.5).
  - Caption 4 (38.6–47.3 s) straddles the 42.0 s hard cut. This is acceptable in documentary practice, because it is a single continuous thought, but noted.

**g. Overall: 7.** The film now has an arc:
- river approach;
- establishing aerial;
- labour (shadufs);
- water and abundance (cascades);
- a backlit procession, the emotional peak;
- the royal tableau;
- the farewell rise to the city and the end title in the sky.

It reads as a credible broadcast reconstruction sequence. What keeps it from 8:
- the dark, flat s5 against its brilliant reverse;
- toy-like figure finish in frontal light;
- the two small editorial defects below, which are cheap to fix.

### Measured data (picture area, luma 0–255)

| Shot | Mean P3 → P4 | p2 / p98 / p99.9 (P4) | Frame diff median (P4, 480 px) |
|---|---|---|---|
| s1 0–9 | 130–137 → 130–137 | 24–46 / 189–194 / 239 | 6.3 |
| s2 9–18.5 | 117–135 → 115–135 | **36–61** / 182–194 / 202 | 3.6 |
| s3 18.5–27.5 | 123–126 → 119–126 | 46–59 / 180–196 / 211 | 3.6 |
| s4 27.5–37.5 | 119 → 102 became 120 → 93 (min at 37.46) | 21–58 / 178–205 / 213 | 10.2 |
| s5a 37.5–42 (new) | 82–85 | 16–29 / 210–**245** / **249** | 2.3 |
| s5 42–48 | 73–75 → **68–69** | 13 / 170–184 / 212 | 2.2 |
| s6 48–60 | trough 38 → **51.5** (51.0 s); 121 at 57.5 s | 0–29 / up to 194 / 246 | 9.4 |
| Cut 42.0 | — | 82.9 → 68.8 (Δ −14.1) | diff 51 (hard cut) |
| Join 48.0 | 74.6 → 71.8 became **68.5 → 68.3** | — | 2.73 (neighbours 2.6–2.7) |

---

## 2. Status of pass-3 findings

| # | Pass-3 finding | Status | Evidence |
|---|---|---|---|
| N1 | Environment-map step at 48.0 s | **Fixed** | `envT: 42` on s6, and `cameraForShot` returns `envT: s.envT ?? s.t0`. Frame-1152 luma step is 0.2 and the diff equals its neighbours, so the join is invisible. |
| N2 | Climax too dark, s6 trough murky | **Partly fixed / s5 regressed** | The trough went from 38 to 51.5, short of the target of about 55. `exposureAt` follows my shape (1.28 → 1.48 → 1.0). s5 is set to 1.28 but measures 68–69, darker than pass 3. Likely causes are the lower sun (envT 42) and sunAz 260, which leaves more of the arbour in post shadow. Either way, the outcome is darker. See N3. |
| N3 | Unused contre-jour climax image | **Fixed** | s5a is in at 37.5–42 s with my keys, at sunAz 260, followed by a hard cut. It is the best shot in the film. Two follow-ups: N2 (the eave) and N4 (the clip). |
| N4 | Two-line captions near the frame edge | **Fixed** | The threshold is `OW*0.78`, all captions are on one line with 44–48 px below at 1080, and captions 3 and 4 were retimed to 28.6–37.1 and 38.6–47.3 s. |
| N5 | Parasol tangent on the king's tiara | **Fixed** | The bearer is at z −1.7 (`main.js:173`) and the pole is diagonal. At t47.75 the canopy is over the king and the bearer is clear. |
| N6 | s6 pull-back speed | **Fixed** | The end key is `[-205,73,62]`. Diff is 10.1 at 54 s, and the peak has moved earlier into the arbour rise. |
| N7 | Lifted s2 blacks | **Partly fixed** | `black: 0.035`. p2 is 36–61 against 47–64. s2 is still the flattest shot, which is acceptable for a hazy aerial. |
| Fix 6 | Supersample, s4 and s1 speckle | **Fixed (native res)** | Rendered at 1920x804, not downsampled. Speckle is largely gone. Residual alpha hair remains on backlit cypress edges. |
| P2-N6 | s2 ziggurat tangent | Not fixed (minor) | Still cut by the right edge at 14.75–16.25 s. |
| P2-N8 | King's face reads as a dark block | **Mostly fixed** | Eyes, beard and tiara band read at t47.75 (shot5 f0150). |

---

## 3. New findings

**N1. MUST-FIX: one-frame flash at 27.500 s (frame 660), inside the s3 → s4 dissolve.**
- Raw `shot2/f0228.jpg` (s3 at t 27.5) was rendered without aerial haze. Its mean RGB is 133/118/91, against 144/124/90 on frames 227 and 229. The sky is bluer and the shadows are denser (`s3glitch.jpg`).
- At the 50 % dissolve this gives a one-frame luma dip of 3.5 (121.3 → 117.9 → 120.5) and a visible flicker.
- No other shot has an outlier at its boundaries: I checked every frame at t0 and t1. The most likely cause is a stale or restarted worker in `tools/render.js`, which fills in missing frames on resume.
- Fix:
  1. Delete `scratchpad/pass4/shot2/f0228.jpg`.
  2. Run `node tools/render.js <pass4 dir> 1920 804 1 2`, which re-renders only the missing frame.
  3. Re-run `tools/compose.py`.
- Guard: in `tools/review_kit.sh`, flag any frame where `|m[i] − (m[i−1]+m[i+1])/2| > 1.5` inside a shot.

**N2. MUST-FIX (cheap): the pavilion eave runs as a soft dark bar across the top of s5a, from 37.1 to about 39.9 s.**
- Its depth in rows (luma under 200 at frame centre) is about 60 px at 37.0, 42 px at 38.0, 24 px at 39.0 and 6 px at 39.75 s (`s5a_head.jpg`).
- It sits parallel to the letterbox edge and is blurred by the bloom, so it reads as a mis-set matte or a gate problem, not as architecture. It is fully visible in the dissolve at 37.5 (`trans.jpg`).
- Fix in `src/camera.js` s5a keys: `pos [44.6,27.4,-0.2]` → `[43.8,27.3,-0.15]` → `[43.0,27.2,-0.1]`, targets unchanged, fov 34 → 33 → 32. That is a 1.6 m creep at 0.36 m/s.
- `views/a1_start_x446.jpg` confirms that x 44.6 clears the eave with the same composition. `a2` (pos `[45,27.1,-0.2]`, target `[22,27.0,0.2]`) is an equivalent alternative.

**N3. MAJOR: s5 is the darkest shot in the film, and the 42.0 s cut drops 14 luma from a backlit image to a front-lit one.**
- The reverse of a contre-jour should be the brighter image: the sun is behind the lens. Instead, s5 sits at mean 68–69 with p2 13, and it has headroom, because p99.9 is only 212.
- Fix in `src/camera.js`:
  - s5 `exposure: 1.28` → **1.5**.
  - s6 `exposureAt`: `e < 0.17 ? 1.5 + 0.2*sm(e/0.17) : 1.7 - 0.7*sm((e-0.17)/0.3)`.
- Both sides of 48.0 move together, so the seamless join is kept.
- Expected: s5 ≈ 80 (p99.9 about 235), and the 51 s trough ≈ 58.
- Combined with N4, the 42.0 s cut becomes about 78 → 80, a level cut where the light changes but the exposure does not.

**N4. MODERATE: s5a highlight clipping.**
- p98 is 210–245 and p99.9 is 247–249 from 38 to 42 s. The arbour mouth and the upper-centre sky are a flat cream plate with no gradient toward the sun (f0072, top-centre 25 % of frame).
- For a contre-jour this is stylistically defensible, but a little roll-off would make it far more filmic.
- Fix: s5a `exposure: 1.0` → **0.92**. Optionally soften the shoulder for this shot only: per-shot grade uniform `uShoulder` 0.22 for `l > 0.8`, as proposed in pass 3, N2.

**N5. MINOR: the second end-title sub-line crosses the horizon** at about y 435 of 1080 (t56.5), so it is low-contrast against the pale haze.
- Fix in `compose.py overlay()`, end title: either raise the gradient strength `0.32` → `0.42`, or set `y0 = OH*0.185` so the sub-line sits wholly in sky.

**N6. POLISH (not for this cut): the s5 proscenium.**
- I tested alternatives:
  - `views/b1_offaxis.jpg`: pos `[16.8,26.3,-2.3]`, target `[30.2,26.95,0.5]`, fov 23. The tubs do not foul it now, but the gain is small.
  - `views/b3_low_hero.jpg`: the posts dominate.
  - `views/b2_tight_end.jpg`: pos `[19.5,26.5,-0.7]`, fov 22. This is a much stronger closing medium on the king and queen, but it would move the s6 start pose and re-open the 48.0 s join.
- Not recommended for a candidate final. The s5a insert already solves the problem the proscenium created.

**N7. Note: caption 4 straddles the 42.0 s cut.** It is acceptable, and moving it would break reading speed. Keep.

**What works and must be kept:**
- s5a as built (with the N2 key shift);
- the seamless 48.0 s join;
- the s6 back-out and the sky end title;
- the s3 shaduf diagonal;
- the hard cut at 9.0 s;
- the single-line caption layout;
- the parasol staging;
- native-resolution rendering.

---

## 4. Top 6 prioritised fixes

Must-fix before final:
1. **Re-render the flash frame at 27.5 s.** Delete `scratchpad/pass4/shot2/f0228.jpg`, run `node tools/render.js <dir> 1920 804 1 2` and recompose. Add a per-frame luma outlier check (more than 1.5 against the mean of its neighbours) to `tools/review_kit.sh`.
2. **Clear the eave bar in s5a** (`src/camera.js` s5a keys): `[44.6,27.4,-0.2]` → `[43.8,27.3,-0.15]` → `[43.0,27.2,-0.1]`, target `[22,26.8,0.2]`, fov 34/33/32. Verified in `views/a1_start_x446.jpg`. Re-render shot 4 only.
3. **Lift s5 and keep the join** (`src/camera.js`): s5 `exposure` 1.28 → 1.5. s6 `exposureAt` = `e<0.17 ? 1.5+0.2*sm(e/0.17) : 1.7-0.7*sm((e-0.17)/0.3)`. The targets are s5 mean about 80, the 51 s trough about 58, and the 48.0 s step still under 1. Re-render shots 5 and 6.

Strongly recommended (re-renders shot 4 anyway):

4. **Tame the s5a clip**: s5a `exposure` 1.0 → 0.92. The targets are p99.9 at or below 245 and a 42.0 s cut step under 5 luma together with fix 3.

Polish:

5. **End-title sub-line contrast** (`tools/compose.py overlay()`): gradient 0.32 → 0.42, or `y0 = OH*0.185`.
6. **s2 ziggurat edge and residual alpha hair**: pan the last s2 target 3 m left, `[-18,15,-22]` → `[-21,15,-22]`, to keep the ziggurat whole through 16.25 s. I did not render-check this; preview `{"at":15.5}` before adopting it. For backlit cypress edges, raise leaf `alphaTest` from 0.3 to 0.4 on the cypress material only (`vegetation.js`).
