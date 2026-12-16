# Hanging Gardens of Babylon: review pass 2, cinematography and editing

Reviewer role: feature-film cinematographer and editor (documentary and epic VFX), the same speciality as pass 1.

Material reviewed:
- `review/pass2/hanging_gardens_pass2.mp4`, 1440 frames. I measured the picture area with `crop=1280:536:0:92`.
- The 0.5 s stills and contact sheets.
- Raw 960x402 shot frames.
- My own extractions in `/tmp/claude-0/s/256094680244/scratchpad/rev2_cinematic/`:
  - per-frame luma and difference stats (`gray.raw`, `diff.npy`, `stats.py`);
  - dense tiles of every transition (`diss_s23.jpg`, `diss_s34.jpg`, `diss_s45.jpg`, `join48.png` for the 3 frames around 48.0 s, and `s6dense.jpg` at 8 fps for 48.9–52.3 s);
  - 2x nearest-neighbour crops (`crops2x.png`, `s4_consec.png`, `s5_consec.png`);
  - camera kinematics computed from the rendered camera.js (928e9ca) with `cam_old.mjs`;
  - diagnostic renders on port 8162 (`views_grid.jpg`, `views/*.jpg`).

Note: HEAD (d7f1df8) changed camera.js, main.js and compose.py about 2 min after the video was written. The changes are the s6 `exposureAt` ramp, the s6 end target y 30 → 56, the s5 walk pace, and the end-title gradient. This review scores the video as rendered and says where HEAD already addresses a point.

## Scores

| | Category | Pass 1 | Pass 2 |
|---|---|---|---|
| a | Composition and framing | 5 | **6** |
| b | Camera movement | 5 | **6** |
| c | Shot selection, pacing and edit | 5 | **6.5** |
| d | Colour grade, tonal range and mood | 5 | **6** |
| e | Lens and post (aliasing, noise, DOF) | 6 | **6** |
| f | Typography and captions | 6 | **6.5** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | **5.5** |

Summary: this is a real step up.
- The ghost dissolve is gone, as are the s2 slab, the black s3 troughs and the canopy-crushing opening title.
- s3 is now a good shot, and the exposure range across the film is roughly halved.

What still keeps it below broadcast:
- **A one-frame exposure pop at 48.000 s** in what is meant to be an invisible continuous move.
- A 20 °/s whip-tilt with a simultaneous zoom over the arbour at 49–50.5 s.
- Two-line captions that run to **2–3 px from the bottom of the frame**.
- Captions 3 and 4 read at 18.5 characters/s.
- Shimmering, speckled alpha foliage in s4.
- s5, the climax, is still a static, frontal proscenium tableau.

## Measured data (luma 0–255, picture area)

| Shot | Mean luma (P1 → P2) | p2 / p98 (P2) | Mean frame diff (P1 → P2) |
|---|---|---|---|
| s1 0–9 | 124–132 → 125–129 | 28–44 / 188–191 | 2.9–4.0 → 5.3–5.7 |
| s2 9–18.5 | 110–118 → 126 → 113 | 41–59 / 187–193 | 1.3–1.6 → 2.8–5.5 |
| s3 18.5–27.5 | **75 → 121** | 39–46 / 202–205 | 5.1–5.9 → 2.8–3.4 |
| s4 27.5–37.5 | 82–93 → 112 → **92** | 16–23 / 173–198 | 4.0–5.3 → **12.5 → 7.0** |
| s5 37.5–48 | **50 → 83–90** | 10–14 / 186–197 | 1.0 → 1.5–2.0 |
| s6 48–60 | 41–92 → **74 → 31 (51 s) → 117 (56 s)** | 2–35 / 145–189 | 7.9–13.6 → 10–17 → 2.5 |

What the numbers show:
- Peak whites now reach 188–205 (p98), against 150–170 in pass 1. Water glints in s1 and s6 hit p99.9 240, and the S-curve is working.
- Shot-to-shot mean luma (128 / 120 / 121 / 95 / 87 / var.) is much tighter than in pass 1 (132 / 118 / 75 / 87 / 50 / 90).
- The darkest stretch of the film is now s6 at 50–52 s (mean 31). That is a known issue.

---

## Status of pass-1 findings

| # | Pass-1 finding | Status | Evidence |
|---|---|---|---|
| a1 | Opening subtitle on the palm crowns (1.8–6.8 s) | **Fixed** | `OH*0.205`, +132*S. At t03.75 and t06.25 the subtitle clears the canopy by about 6 px at 960. It is tight but clean. |
| a2 | s1 sun behind camera, flat facade | Not fixed | Still front-lit. Acceptable for an opener. |
| a3 | s2 untextured slab at lower left | **Fixed** | Replaced by a canal with a gradient. |
| a4 | s2 hero small, ziggurat out-competes it | Partly fixed | The lower path is in and the hero is about 30 % of frame width. New issue: the ziggurat is **cut by the right frame edge** at 11–14 s (see N6). |
| a5 | s3 wall fills the left 40 %, black troughs, seam | **Mostly fixed** | The wall is now sunlit (luma 75 → 121). The shaduf chain reads as a diagonal silhouetted on the sky, and the troughs are no longer black holes. The wall still takes about 40 % of frame and workers are about 5 % of frame height. |
| a6 | s4 cascade hotspot | Fixed | p99.9 is 203–210 in s4 and no hotspot is visible at 31–35 s. |
| a7 | s5 couple small, dark, chess-set tableau | Partly fixed | The fov 20 recompose was taken. Figures are about 30 % of frame height (was 13–22 %) and sunlit, and mean luma is 50 → 88. The frame is still dead-frontal and symmetrical, boxed by pergola posts like a proscenium (N4). |
| a8 | s6 end frame has no sky; title over terraces | Not fixed in the render | Final pitch is −9.8°. HEAD raises the end target to y 56 (pitch −4.2°). Known issue. |
| b1 | s5 → s6 speed lurch | **Fixed (mostly)** | Arc-length `getPointAt` plus smootherstep, and s6 starts from s5's last pose. There is a small residual hesitation: s5 moves at 0.4 m/s and s6 starts at 0, so the frame diff dips from 1.9 to 0.7 at 48.04–48.2 s. |
| b2 | Camera backs through tree crowns | Partly fixed | It no longer passes through foliage. It now cranes up and **whip-tilts down −27° at 20 °/s while zooming 21 → 28°** over the arbour at 49.0–50.5 s. The frame diff peaks at 19.9 at 49.33 s, the highest in the film (N2). |
| b3 | s5 too static | Not fixed | Mean diff is 1.5–2.0. HEAD raises the walk pace from 0.5 to 0.72. Known issue. |
| b4 | s2 sluggish | **Fixed** | Diff 1.3 → 2.8–5.5, with good parallax. |
| b5 | s4 speed step | **Fixed** | Constant 3.23 m/s. |
| c1 | Ghosted s5 → s6 dissolve | **Fixed, with a regression** | `DISS[4]=0` and the move is continuous. However, frame 1152 (48.000 s) **pops in exposure (mean 90.6 → 74.1 in one frame, diff 16.6)** and loses s5's DOF. It reads as a jump cut (N1). |
| c2 | Uniform rhythm | Partly fixed | Transitions now vary: hard cut at 9.0 s (well matched, 16.7 → 16.9 m/s forward), 0.75 s dissolve, 1.0 s dissolve, 0.75 s dissolve, then a continuous move. Shot lengths are unchanged at 9 / 9.5 / 9 / 10 / 10.5 / 12. |
| c3 | Climax has least energy and light | Partly fixed | It has light now. Energy is still the lowest in the film after s2. |
| c4 | Captions back-to-back | Not fixed | Four captions, 10.4–46.6 s, about 2 s apart. They are also now faster to read (N3). |
| d1 | Low peak, flat curve, milky blacks | **Mostly fixed** | S-curve 0.3 and teal 0.18 are in, and p98 is 188–205. s2 blacks are still lifted (p2 41–59), and its sky is a flat grey-teal band with none of the pink cloud seen in s1, s3 and s4. |
| d2 | Shot-to-shot exposure inconsistency | **Mostly fixed** | Per-shot `exposure` is in. s4 now sags 112 → 92 within the shot (N5). |
| d3 | No shot faces the sun | Not fixed | Still no contre-jour anywhere. |
| e1 | s5 dithered foreground foliage | **Fixed** | The recompose removed it, and s5 crops are clean. |
| e2 | s4 bloom hotspot | Fixed | |
| e3 | Bloom unused | Partly fixed | s1 water glints now reach 240. |
| f1 | Opening title over canopy | **Fixed** | |
| f2 | End title over busiest region, fades in during the rush | Partly fixed | Start moved to 53.2 s. It is still over the city (known issue). HEAD adds a 32 % top gradient. |
| f3 | Caption 3 one wide line | Fixed by wrapping, with a regression | `wrap2` gives 2 lines, but those blocks now overflow the safe area (N3). |
| f4 | Source line too small and faint | **Fixed** | 23 px, (190,172,140). |

---

## New findings

**N1. Critical: exposure and DOF pop at the "invisible" s5 → s6 join (48.000 s, frame 1152).**
- Measured: mean luma goes 90.6 → 74.1 in one frame, with frame diff 16.6. The frames either side differ by 1.9 and 0.7. See `join48.png`: the third frame is visibly darker.
- Cause: s5 `exposure: 1.35` against s6 `exposure: 1.0`. s5 also has `dof`, which turns off at 48.0.
- HEAD's `exposureAt(0) = 1.0 + 0.4*0.85 = 1.34` nearly closes the exposure gap, a 0.7 % step that should be invisible. **Verify it in the re-render: the luma step at frame 1152 should be < 1.5.**
- Still open:
  - DOF: give s6 `dof: { aperture: 0.00006, maxblur: 0.004 }` and fade `aperture` to 0 over the first 1.5 s. That needs `dofAt` in `cameraForShot`, or setting `bokeh.uniforms.aperture.value = 0.00006*Math.max(0,1-(t-48)/1.5)` in `render()`.
  - Velocity: in `cameraForShot`, use `e = 0.018*u + 0.982*smoother(uc)` for s6. The path is about 270 m, and 0.018*270/12 ≈ 0.4 m/s, which matches s5's exit speed.

**N2. Major: whip-tilt, crane and zoom all at once at 49.0–50.5 s** (`s6dense.jpg`, camera table).
- Pitch goes from +1° to −27° in 1.5 s, peaking at −20 °/s at 50.0 s.
- At the same time the fov opens 21 → 28° and the speed ramps from 2 to 16 m/s.
- The camera passes about 0.5 m above the arbour rails at 49.3 s, where the frame diff is 19.9.
- In broadcast grammar this reads as a drone operator losing the subject, not a farewell.
- Fix: replace s6 key 2 (`pos [6,41,-1], target [44,30,0], fov 28`) with a back-out-and-rise key that holds the party in frame: `{ pos: [6, 32, -0.8], target: [32, 27, 0], fov: 26 }`.
  - I rendered it (`views/s6_backout.jpg`). The pitch is −11°, the arbour and royal party read from behind and above, and the pavilion with its blue gate sits on the top third.
  - Then key 3 becomes `{ pos: [-60, 58, 8], target: [24, 32, -2], fov: 33 }`.
  - This keeps the tilt rate under about 8 °/s and gives a motivated "leave them in their garden" move.
- The darkness at 50–52 s is the known issue.

**N3. Major: caption safe area and reading speed.**
- At 1280x720, two-line captions (28.8–36.6 s and 38.8–46.6 s) occupy rows 640–717. That leaves **2–3 px** below the source line. Title-safe (5 %) needs 36 px and action-safe needs 25 px. One-line captions leave 22–23 px, which is also below action-safe.
- Caption 3 (144 characters) and caption 4 (145 characters) run at **18.5 characters/s** (20.3 net of fades). The broadcast norm is about 15; captions 1 and 2 are 13.4–13.8, which is fine.
- Fix in `tools/compose.py` `CAPTIONS`: shorten both to one line of about 100 characters:
  - 3: *"Over the vaults: reeds in bitumen, baked brick set in gypsum, then sheets of lead to keep out the damp."*
  - 4: *"He raised lofty stone terraces, like mountains, planted with every kind of tree, for his Median queen."*
- Change the one-line start `y = OH - bar + 26*S` to `16*S`. That gives about 30 px of margin at 720p and 45 px at 1080p.
- If two lines must stay, use `y = OH - bar + 2*S`, line pitch `40*S` and a source gap of `4*S`. Even so, two-line blocks will not reach title-safe inside a 2.39 letterbox, so the shorter text is the real fix.

**N4. Major: s5 is still a proscenium tableau.**
- The camera is on the arbour axis (yaw 3–6°), the blue gate is dead centre, and posts frame both sides.
- The figures are a flat line facing the lens, so the climax has no depth layering.
- Fix (`camera.js` s5): move to a 3/4 angle between the first two posts (posts are at x 20, 23.5, 27, 30.5 and z ±2.9):
  `keys: [{pos:[20.2,26.5,-4.1], target:[30,26.8,0.6], fov:24}, {pos:[21.0,26.5,-3.9], target:[29,26.8,0.4], fov:24}, {pos:[21.8,26.5,-3.7], target:[28,26.8,0.2], fov:25}]`.
  - My test from `[18.5,26.5,-4.0]` (`views/s5_offaxis.jpg`) already shows receding post lines, the gate off-centre left, and figures overlapping in depth. It has a post in the right foreground, which x ≈ 20.2–21.8 avoids. **Verify.**
- s6 key 1 must then start from the new s5 end pose.
- The low-pace walk is a known issue.

**N5. Major: s4 foliage speckle, shimmer and exposure sag.**
- The near-field leaf canopies at 27.5–33 s render as single-pixel dithered speckle (`s4_consec.png`), even with MSAA 4 and alphaToCoverage already on.
- Motion energy is 12.5 at 27.5–30 s (it was 4–5 in pass 1). Much of that is leaf-scale noise crawling, not real image motion.
- Mean luma falls from 112 to 92 as the frame fills with dark canopy, and p2 is 16.
- Fixes:
  - Supersample the film render. Render at 2x (1920x804), then in `compose.py` `load()` downscale with LANCZOS. Delivery is in any case 1920 wide, so the current 960 → 1920 upscale is a 2x softening that broadcast QC would query.
  - If render time forbids that, set the leaf textures' `minFilter = LinearMipmapLinearFilter` with `anisotropy = 4`, and raise `alphaTest` 0.3 → 0.45 in `vegetation.js:88`.
  - Raise s4 `exposure` from 1.08 to 1.2 so the shot holds about 105 mean through its rise.

**N6. Minor: s2 ziggurat tangent.**
- From 10.5 s to 14 s the ziggurat sits half-cut on the right edge, then slides out. That is an awkward tangent in the establishing shot.
- Panning the target right fixes it. `views/s2_pan.jpg`, with target `[-5,16,-12]` at fov 32, keeps the ziggurat whole on the right third and the hero left of centre.
- Suggested s2 targets: `[-5,15,-8]`, `[-10,15,-14]`, `[-18,15,-22]`, all at fov 32.

**N7. Minor: s1 reed-bank speckle.** The foreground reed bed at 0–6 s is a noisy brown and white speckle at 2x crop. The fix is the same supersampling as N5.

**N8. Minor: figure finish is exposed by the closer s5 framing.** At 30 % of frame height the royal figures read as smooth dolls with featureless faces (`crops2x.png`). This is mainly the people modeller's remit. For the camera, a 3/4 angle and backlight (N4) hide it better than the frontal key light does.

**What now works and should be kept:**
- s3: the shaduf diagonal against a pink-clouded sky, with sunlit brick and a soft background.
- The s3 → s4 1.0 s dissolve: both cameras rise, so the vertical motion matches.
- The hard cut at 9.0 s, matched at 17 m/s forward.
- s4's layered depth.
- The new grade's highlight range.
- The arc-length camera code.

---

## Top 6 prioritised fixes

1. **Remove the 48.000 s pop.**
   - Confirm that HEAD `exposureAt` gives a < 1.5 luma step at frame 1152.
   - Carry s5's DOF into s6 and fade it out over 1.5 s.
   - Use `e = 0.018*u + 0.982*smoother(uc)` for s6 so the move does not stall (`src/camera.js`, `src/main.js render()`).
2. **Fix caption safe area and reading speed.** Shorten captions 3 and 4 to one line of about 100 characters (text above). In `tools/compose.py`, change the one-line y offset from `26*S` to `16*S`. Two-line blocks currently end 2–3 px from the frame edge.
3. **Replace the s6 whip-tilt over the arbour.** Key 2 becomes `{pos:[6,32,-0.8], target:[32,27,0], fov:26}` and key 3 becomes `{pos:[-60,58,8], target:[24,32,-2], fov:33}`. That caps the tilt at about 8 °/s and holds the royal party in frame as the camera leaves (`src/camera.js` s6).
4. **Recompose s5 at a 3/4 angle** between the arbour posts: keys `[20.2,26.5,-4.1]` → `[21.8,26.5,-3.7]`, targets `[30,26.8,0.6]` → `[28,26.8,0.2]`, fov 24–25. Start s6 from the new end pose. This turns the climax from proscenium to depth.
5. **Supersample the render at 2x (1920x804) and downscale in `compose.py`.** This cures the s4 and s1 leaf speckle and shimmer, and removes the 2x upscale softness of the 1080p master. If that is too slow, raise leaf `alphaTest` to 0.45 with mip and anisotropy 4. Also raise s4 `exposure` 1.08 → 1.2.
6. **Golden-hour signature and continuity.**
   - Give s2 the same cloud and sky gradient as s1, s3 and s4, and pull its lifted blacks down (p2 41–59 → about 25), e.g. by `exposure` 1.0 → 0.95 plus a local S-curve.
   - Pan the s2 targets to keep the ziggurat whole.
   - Consider one contre-jour beat, e.g. the s6 tail or s1 looking west, so that at least one image has the sun in it.

(Known issues not scored further: s5 walk too slow, s6 50–52 s murk, end-frame pitch.)
