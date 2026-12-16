# Hanging Gardens of Babylon: review pass 3, cinematography and editing

Reviewer role: feature-film director of photography and editor (epic VFX and high-end documentary). This is the same speciality as passes 1 and 2.

Material reviewed:
- `review/pass3/hanging_gardens_pass3.mp4`, 1440 frames at 24 fps. I measured the picture with `crop=1280:536:0:92` and the caption band with `crop=1280:92:0:628`.
- The 0.5 s stills, the per-shot sheets and the raw 960x402 shot frames.
- `src/camera.js`, `src/main.js` and `tools/compose.py` at HEAD (d9afada).

My own working files are in `/tmp/claude-0/s/256094680244/scratchpad/rev3_cinematic/`:
- per-frame luma, RGB and difference data: `gray.raw`, `rgb.raw`, `band.raw`, `diff.npy`, `stats.py`;
- camera kinematics from the live `camera.js`: `cam.mjs`;
- 2x crops: `s4_consec.png`, `king_b.png`;
- diagnostic renders on port 8262: `views/grid.jpg` (figure orientation, s5 three-quarter tests, the 48.0 join, the s6 trough) and `views/grid2.jpg` (reverse-angle contre-jour tests for s5).

## 1. Scores

| | Category | Pass 1 | Pass 2 | Pass 3 |
|---|---|---|---|---|
| a | Composition and framing | 5 | 6 | **6.5** |
| b | Camera movement | 5 | 6 | **7** |
| c | Shot selection, pacing and edit | 5 | 6.5 | **6.5** |
| d | Colour grade, tonal range and mood | 5 | 6 | **5.5** |
| e | Lens and post (aliasing, noise, DOF) | 6 | 6 | **6** |
| f | Typography and captions | 6 | 6.5 | **7** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | 5.5 | **6** |

**a. Composition: 6.5.**
- Better:
  - The s6 back-out (49–51 s) now keeps the royal party in frame under the arbour as the camera leaves.
  - The end frame (54–60 s) has a real sky band, and the end title sits in it.
  - The s2 ziggurat is whole on the right third from 9 to 14 s.
- Still wrong:
  - s5 (37.5–48 s) is the same frontal proscenium: posts on both edges and the gate dead centre.
  - In s5 the parasol canopy and its bearer stack directly above the king's tiara, so a red column seems to grow out of his head (t42.25, t47.75).
  - s3 still gives about 40 % of the frame to a flat wall.

**b. Camera movement: 7.**
- The s6 tilt now peaks at **−9.1 °/s** (it was −20 °/s), and the frame diff peaks at 15.3 (it was 19.9).
- At the 48.0 s join the camera speed is matched: **0.40 m/s on both sides**.
- s5 still has the least camera energy: a 4 m dolly in 10.5 s.
- The s6 pull-back peaks at **41 m/s at 54 s**, about 150 km/h. That is brisk for a farewell.

**c. Shot selection, pacing and edit: 6.5.**
- The 48.0 s join is much closer to invisible, but a luma step remains (section 3, N1).
- The climax is still a single frontal angle held for 10.5 s with no coverage. The edit rhythm is unchanged.

**d. Colour grade: 5.5.** This is a regression.
- s5 fell from mean 83–90 to **74** (p2 13–15).
- The s6 trough at 50–51 s is still **mean 38–46**.
- The s2 blacks lifted further, to p2 47–64 (pass 2: 41–59).
- The s4 sag improved: 119 → 102, where pass 2 had 112 → 92.
- There is still no contre-jour image. The test renders show the film has one ready (N3).

**e. Lens and post: 6.**
- The s5 DOF now carries into s6 and fades out.
- Render resolution is still 960x402, upscaled to the master. The s4 leaf speckle is unchanged (`s4_consec.png`), and s4 frame diff is still 12.3 at 27.5–30.5 s.

**f. Typography: 7.**
- One-line captions now have **29–30 px** below them at 720p. That clears action-safe (25 px).
- The end title over the sky with its gradient reads cleanly.
- The two-line captions (28.8–36.6 s and 38.8–46.6 s) still end **5–6 px** from the frame edge.

**g. Overall: 6.** The film now reads as a competent reconstruction with one strong shot (s3) and a properly motivated ending. It still lacks a hero image at the climax.

### Measured data (picture area, luma 0–255)

| Shot | Mean P2 → P3 | p2 / p98 / p99.9 (P3) | Frame diff (P3) |
|---|---|---|---|
| s1 0–9 | 125–129 → 130–137 | 33–51 / 187–191 / 197–239 | 4.9–5.2 |
| s2 9–18.5 | 113–126 → 117–135 | **47–64** / 185–193 / 196–200 | 2.4–4.7 |
| s3 18.5–27.5 | 121 → 123–126 | 48–54 / 192–195 / 209 | 2.7–3.2 |
| s4 27.5–37.5 | 112 → 92 became **119 → 102** | 21–35 / 188–199 / 203–211 | 12.3 → 7.0 |
| s5 37.5–48 | 83–90 → **73–75** | 13–15 / 199–206 / **247** | 1.6–2.8 |
| s6 48–60 | trough 31 → trough **38** (50.6 s); 122 at 56–57 s | 3–36 / 147–189 | 2.5–12 |

---

## 2. Status of pass-2 findings

| # | Pass-2 finding | Status | Evidence |
|---|---|---|---|
| N1 | Exposure and DOF pop at 48.000 s | **Partly fixed** | The frame-1152 step is now 74.6 → 71.8 luma, with diff 3.77 against 2.2 on the neighbouring frames. Pass 2 had 90.6 → 74.1 with diff 16.6. DOF carry and fade-out (`dofAt`), the speed match (0.018 linear blend) and the exposure match (1.12/1.12) are all in. It still misses my < 1.5 target. The cause is the environment map (N1 below), confirmed in a preview: 73.7 → 70.6. |
| N2 | Whip-tilt, crane and zoom over the arbour | **Fixed** | Key 2 `[6,32,-0.8]` and key 3 `[-60,58,8]` were adopted. The tilt peaks at 9.1 °/s and the party is held from behind and above (t49.75, t50.75). The darkness is still there (N2 below). |
| N3 | Caption safe area and reading speed | **Partly fixed** | One-line captions are at y +16·S, leaving 29–30 px below. Captions 3 and 4 were shortened to 111–112 characters, which is 14.4 characters/s gross. They are still **wrapped to two lines** by `wrap2(..., OW*0.7)` and end at rows 713–714, **5–6 px from the edge** (N4 below). |
| N4 | s5 proscenium tableau | **Not fixed** | s5 keys are still on the axis (yaw 3–6°) at fov 20–21. The royal staging is richer: musicians, guards, priest, parasol, walking party. However, the frame is still boxed by posts with the gate dead centre. My pass-2 three-quarter keys were re-tested on today's set (`views/grid.jpg`, s5_34A/B/C): the pomegranate tubs and posts now foul them. I withdraw that fix in favour of a reverse contre-jour cut (N3 below). |
| N5 | s4 speckle, shimmer and exposure sag | **Partly fixed** | s4 `exposure` was raised to 1.2, and the sag is now 119 → 102 (p2 21). The render is still 960x402 and leaf `alphaTest` is still 0.3 (`vegetation.js:105`). The speckle in `s4_consec.png` is unchanged, and frame diff at 27.5–30.5 s is still 12.0–12.3. |
| N6 | s2 ziggurat tangent | **Partly fixed** | The targets were panned as suggested. The ziggurat is whole on the right third at 9–14 s, but it is cut by the right edge again at 14.75–16.25 s before it exits. Better than before. |
| N7 | s1 reed speckle | Not fixed | Same cause as N5 (no supersampling). |
| N8 | Figure finish at the s5 framing | Partly fixed | Beards, eyes and parasol now exist. At fov 20 and ~25 px head height, the king's face under the tiara still reads as a dark block (`king_b.png`). In t47.75 he looks as though he has his back to the lens. My render `views/kingW.jpg` confirms he faces the camera, so this is a lighting and finish problem. |
| d1/d3 (P1) | Lifted s2 blacks, no contre-jour | Not fixed / regressed | s2 p2 is now 47–64. No shot faces the sun. |
| a8/f2 (P1) | End frame without sky, title over the city | **Fixed** | The end pitch is −4.2°, the title sits in the sky band with a 32 % gradient, and both sub-lines are legible at t56.25. |

---

## 3. New findings

**N1. Major: the remaining 48.0 s step is an environment-map discontinuity, not exposure.**
- At frame 1152, midtones drop by 3–5 code values across all channels. That pattern means the ambient/IBL changed while the direct sun stayed the same.
- Cause, in `main.js render()`: the environment is rebuilt when `envKey` changes. s5 builds it with `sunAt(envT = 37.5)`, giving a sun elevation of 5.19°. s6 builds it with `envT = 48`, giving 4.40°, so the sky and IBL are dimmer and redder.
- Everything else matches at the join: exposure 1.12, sunAz 268, shadow box r 50, DOF and near plane.
- Fix: in `camera.js`, return `envT: s.envT ?? s.t0` from `cameraForShot`, and give s6 `envT: 37.5`. This freezes the s6 IBL at s5's sun height. The drift over 12 s is minor and is masked by the move.
- Expected result: a luma step under 1 at frame 1152.

**N2. Major: the climax got darker, and the s6 trough is still murky.**
- s5 dropped to mean 74, because its `exposure` was cut from 1.35 to 1.12 to meet s6 rather than lifting s6. The pass-2 note was to make `exposureAt(0)` equal s5, not to lower s5.
- Fix:
  - Set s5 `exposure: 1.3`.
  - Change s6 to `exposureAt: (e) => e < 0.32 ? 1.3 + 0.2*Math.sin(Math.PI*Math.max(0,e-0.02)/0.30) : 1.3 - 0.3*sm((e-0.32)/0.15)`, where `sm` is smoothstep clamped to 0–1. This holds the join (1.3 at e 0), lifts the cypress trough at e ≈ 0.05–0.2 (50–52 s) to about 1.48, and lands at 1.0 for the bright city (mean ~120 at 56 s).
  - Expect s5 to reach about 86 and the 50.6 s trough about 55.
- The hot doorway glints (p99.9 247) will clip harder at 1.3. Add `col = mix(col, 1.0 - exp(-col*1.6)/1.0, step(0.85, l)*0.5)` or simply lower the shoulder: in `main.js` grade, change the S-curve mix 0.3 → 0.22 for `l > 0.8`. Alternatively, cut the white glaze emissive on the door jambs.

**N3. Major: the film has its contre-jour climax image, unused.**
- `views/rev4.jpg` is pos `[44,27.2,-0.2]`, target `[22,26.8,0.2]`, fov 34, t 40. It looks west from the pavilion door down the arbour, over the backs of the party walking into the low sun. Palms are haloed, the haze is warm, the arbour lines converge on the light and the parasol is rim-lit.
- It is the best frame in any of my three passes. It is the image a BBC or NatGeo DP would build the sequence around.
- `views/rev3.jpg` (pos `[38,27.6,2.2]`, target `[22,26.2,-1.2]`, fov 24) is the tighter over-the-shoulder version.
- Proposal: split s5 into two shots with a hard cut on action at 42.0 s. This gives the climax coverage, a real cut and the film's only sun-in-frame image, and it removes the 10.5 s proscenium hold.
  - **s5a_reverse, 37.5–42.0 s:** `{ name: 's5a_reverse', t0: 37.5, t1: 42, shadowRadius: 50, shadowCenter: [28,25,0], exposure: 1.0, sunAz: 268, dof: { aperture: 0.00005, maxblur: 0.004 }, keys: [{ pos: [45.5,27.4,-0.2], target: [22,26.8,0.2], fov: 34 }, { pos: [43.5,27.2,-0.1], target: [22,26.8,0.2], fov: 32 }] }`. That is a 2 m push behind the party. With the sun at az 268 the disc sits nearly on the axis, so check the bloom does not exceed p99.9 245.
  - **s5_summit, 42.0–48 s:** start at `[14.2,26.6,-1.2]` with the existing middle and last keys, so the end pose and the s6 start are unchanged.
  - Update `tools/shots.json`. In `compose.py`, `DISS = [0, 0.375, 0.5, 0.375, 0, 0]`: keep the s4 → s5a dissolve and hard-cut at 42.0.
  - The axial 180° reverse does not break screen direction, because the party moves along the lens axis in both shots.
  - Tell the sound team: the hoopoe call at 42.8 s and the music-bus peak at 37.4 s are panned from the s5 camera.

**N4. Major: two-line captions still sit 5–6 px from the frame edge.**
- Measured: rows 637–714 at 720p. The fix is now trivial. At `cormi(37)`, captions 3 and 4 are 923 px and 928 px wide at 1280, which is 72 % of OW. The wrap threshold `OW * 0.7` is what forces the split.
- In `compose.py overlay()`, change `wrap2(d, txt, fnt, OW * 0.7)` to `OW * 0.78`. Both then go to one line with 176 px side margins (title-safe) and about 30 px below.
- To keep reading speed under 15 characters/s net, extend caption 3 to `(28.6, 37.1)` and caption 4 to `(38.6, 47.3)`.

**N5. Moderate: the parasol tangent in s5.**
- The bearer (`main.js:166`, x 35.0, z −0.95) stands 1 m directly behind the king on the lens axis. From the s5 camera, the bearer's red-robed torso and the canopy stack exactly on the king's tiara (t42.25, t47.75).
- Move the bearer to z −1.7, keeping `parasolOffset` so the canopy still reaches over the king. That opens about 0.75 m of separation, and the pole then reads as a diagonal.
- The same move helps the queen read on the right.

**N6. Minor: the s6 pull-back peaks at 41 m/s at 53.5–54.5 s.**
- Smootherstep on a 270 m path gives 1.9x the mean speed at the midpoint, and the frame diff is about 12 through 52–53.5 s.
- Pull the last key in: `[-230,75,70]` → `[-205,73,62]`, target unchanged. That cuts the peak to about 37 m/s with an almost identical end frame. Alternatively, use `0.018*u + 0.982*(0.5*smoother(uc) + 0.5*ease(uc))` for a flatter peak.

**N7. Minor: s2's dark end is lifted.** p2 is 47–64 against 21–33 in s1, s4 and s5, so the establishing aerial looks washed against its neighbours. Set s2 `exposure: 0.95` → 0.9 and add a per-shot black offset: grade uniform `uLift` = −0.03 for s2, applied as `col = max(col + uLift, 0.0)` before the S-curve.

**What works and must be kept:**
- the s6 back-out over the arbour;
- the end frame with sky and title;
- the s3 shaduf diagonal;
- the hard cut at 9.0 s;
- the matched 0.40 m/s join at 48.0 s;
- the single-line caption placement;
- the richer royal staging (musicians, harp, guards, priest, parasol).

---

## 4. Top 6 prioritised fixes

1. **Close the 48.0 s join completely** (`src/camera.js`): return `envT: s.envT ?? s.t0` from `cameraForShot` and give s6 `envT: 37.5`. The target is a luma step under 1 at frame 1152.
2. **Restore the climax exposure and lift the s6 trough** (`src/camera.js`): set s5 `exposure: 1.3`. Set s6 `exposureAt` to hold 1.3 at e 0, peak about 1.48 at e 0.17 and ease to 1.0 by e 0.47 (formula in N2). The targets are s5 mean about 86 and the 50.6 s trough about 55 instead of 38. Tame the door glints if they clip.
3. **Captions on one line** (`tools/compose.py overlay()`): change the `wrap2` threshold `OW*0.7` → `OW*0.78`. Retime caption 3 to 28.6–37.1 s and caption 4 to 38.6–47.3 s. This takes the bottom margin from 5 px to about 30 px.
4. **Give the climax a contre-jour reverse** (`camera.js` SHOTS, `tools/shots.json`, `compose.py DISS`): add s5a at 37.5–42.0 s, keys `[45.5,27.4,-0.2]` → `[43.5,27.2,-0.1]`, target `[22,26.8,0.2]`, fov 34 → 32, sunAz 268, exposure 1.0. Hard-cut at 42.0 s to the existing frontal s5, which starts at `[14.2,26.6,-1.2]`. Render check: `views/rev4.jpg`.
5. **Separate the parasol from the king's head** (`src/main.js:166`): move the bearer from z −0.95 to −1.7 and keep the canopy over the king with `parasolOffset`.
6. **Supersample the render** (`tools/render.js` at 1920x804; downscale with LANCZOS in `compose.py load()`). This cures the s4 and s1 leaf speckle and the 2x upscale softness. Fallback: leaf `alphaTest` 0.3 → 0.45 with mipmaps and anisotropy 4 at `vegetation.js:105`. Also pull the s6 end key to `[-205,73,62]` (41 → about 37 m/s peak) and add the s2 black lift −0.03.
