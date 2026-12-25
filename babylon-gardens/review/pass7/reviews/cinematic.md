# Hanging Gardens of Babylon: review pass 7, cinematography and editing

Reviewer role: feature-film director of photography and editor (epic VFX and high-end documentary). Same speciality as passes 1 to 6.

Material reviewed:
- `review/pass7/hanging_gardens_pass7.mp4`: 1440 frames, 24 fps, 1920x1080, 60.0 s. Measured on the picture area (`crop=1920:804:0:138`) at 480x201, the same method as passes 4 to 6.
- Raw 1920x804 frames in `scratchpad/pass7/shot0..6`, the per-shot contact sheets, the 0.5 s stills, `loudness_summary.txt`, `rms_per_second.txt`.
- The diff since pass 6 (2bdf8a9..HEAD). Relevant to my department:
  - dfdaf1d: end title. The gradient is now `int(OH*0.56)`, `**1.0`; a Gaussian band (sigma 70*S, x-width 0.40*OW, alpha 0.42) sits behind the two small lines; shadow alpha is 0.85.
  - e21d30d: s6 `exposureAt` ramp is `sm(e/0.17)`; summit paving tint; tighter contact shadows (0.42 / 0.7); pavilion girders and rafters; sparrow colours.
  - 52491e7: score polish (final lyre chord at 0.35, creaks 2.6). The score is in a film for the first time this pass.
- Not changed: the shot list, the edit timings, every camera key except the s6 exposure ramp, the grade shader, and the cypress material.

Working files in `/tmp/claude-0/s/256094680244/scratchpad/rev7_cinematic/`:
- `stats.py`, `gray.raw`, `m.npy`, `diff.npy`: the luma and frame-difference data;
- `end.png`, `end_crop.png`, `end_small.png`: the end title at 57.25 s;
- `s5a_top.jpg` (shot4 f0060), `s5_head.jpg` (shot5 f0060), `s5_bl.jpg`, `bl_12.jpg`, `bl_60.jpg` (shot5, bottom-left), `s6_51.jpg` (shot6 f0084): native crops.

I did not need `tools/preview.js`: no camera or framing change is proposed, and every check could be made on the delivered frames.

## 1. Scores

| | Category | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Pass 5 | Pass 6 | Pass 7 |
|---|---|---|---|---|---|---|---|---|
| a | Composition and framing | 5 | 6 | 6.5 | 7.5 | 8 | 8 | **8** |
| b | Camera movement | 5 | 6 | 7 | 7.5 | 7.5 | 7.5 | **7.5** |
| c | Shot selection, pacing and edit | 5 | 6.5 | 6.5 | 7.5 | 8 | 8 | **8** |
| d | Colour grade, tonal range and mood | 5 | 6 | 5.5 | 6.5 | 7.5 | 8 | **8** |
| e | Lens and post (aliasing, noise, DOF) | 6 | 6 | 6 | 7 | 7 | 7 | **7** |
| f | Typography and captions | 6 | 6.5 | 7 | 8 | 8 | 8 | **8.5** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | 5.5 | 6 | 7 | 7.5 | 7.5 | **8** |

**a. Composition: 8 (unchanged).**
- The s5 proscenium is better. The pavilion now has cedar girders and a run of palm-log rafters across the top of frame (`s5_head.jpg`, y 0–150). This gives the frame a proper lintel and a rhythm of verticals and horizontals around the glazed door, which is still the vanishing point. The king's red still reads against the black doorway.
- s5a (`s5a_top.jpg`): the cypress wings, the arbour lintel, the parasol on the light axis and the shadow stripes leading in are all kept.
- The s6 rise at 51 s (`s6_51.jpg`) is better anchored than I said in pass 6. The arbour and the royal party sit at frame centre, with the pavilion as a horizontal band above. Only the edges are dark cypress mass.
- The s5 edge bird is partly resolved (see the status table).
- Why not 9: s3 and s4 are still "parallel to the façade" compositions with no strong foreground layer. Unchanged, and accepted for this cut.

**b. Camera movement: 7.5 (unchanged).**
- The s6 ramp is now `sm(e/0.17)`, as I asked. The per-second diff for 48–59 s is `[7.0, 17.6, 14.8, 16.4, 16.7, 14.0, 10.7, 7.4, 4.7, 3.0, 2.5, 2.4]`. This is effectively the same as pass 6 (17.7 at 49 s).
- My pass-6 target (diff ≤ 15 at 49 s) was mis-specified. That diff is driven by the camera translation over foliage, not by the exposure ramp. The ramp change is correct and harmless, and the luma path through 48–50 s is now smooth: 74.8 -> 74.0 -> 72.5 -> 69.5 -> 64.6, with no kink.
- The settle under the end title (4.7 -> 2.4) is still graceful.
- s4: diff median 10.2, max 15.7, unchanged.

**c. Shot selection, pacing and edit: 8 (unchanged).**
- **Cut at 9.0 s:** 152.5 -> 145.4, diff 36.7 for one frame. Clean.
- **Dissolve at 27.5 s:** 125.6 -> 118.9 over frames 650–671, strictly monotonic, diff ramp 3.5 -> 14.8. No flash.
- **Dissolve at 37.5 s:** 104.8 -> 75.4 over frames 890–908, monotonic.
- **Cut at 42.0 s:** 77.2 -> 75.3 (Δ −1.9; pass 6: −0.2), diff 56.6 for one frame, then 2.6. Slightly less level than pass 6, because s5 is about 3 luma darker after the paving tint change. It is still inside my ±3 tolerance and reads as a motivated step into shade.
- **Join at 48.0 s:** 75.0 / 74.9 / 74.8, diff 2.7–3.3. Seamless.
- Whole-film outlier scan: 0 outliers. The only diff spikes are the two intended hard cuts (9.0 s, 42.0 s).
- Rhythm 9 / 9.5 / 9 / 10 / 4.5 / 6 / 12 s: still right.
- Sound and picture: the music arc still peaks on the summit dissolve (RMS −15.2 to −14.7 dBFS at 37–40 s), and the final D-A cadence lands at 55.5 s with the title fully up. The audio `cos^2` fade (57.8–60 s) and the picture fade (59–60 s, luma 58.8 -> 2.3) end together. The mix is −16.0 LUFS with −2.1 dBTP. Good.

**d. Colour grade: 8 (unchanged).**
- s5a: p98 204–233, p99.9 238, mean 75.4–89.1. The soft shoulder still holds the sun gradient.
- s1: p98 208–212, p99.9 238. Unchanged.
- s5: mean **74.9–75.6** (pass 6: 78.0–78.7), p2 16, p98 184–193. The summit is now about 3 luma darker, which follows from the paving tint against the olive shadow cast (lighting fix). The figures still read and the blacks are not crushed, but the climax is slightly heavier than in pass 6. Polish only (N1).
- s6 trough: **59.1** at 51 s (pass 6: 61.2). It is lower for the same reason.
- The brightest s1 brick is still a little creamy (knee at 0.85 not changed). Polish.
- Why not 9: s2 (p2 33–60) and s3 (p2 47–61) are still milky in the blacks.

**e. Lens and post: 7 (unchanged).**
- **Backlit cypress alpha "hair" in s5a: not fixed.** The stippled, dithered silhouettes are still clear at delivery resolution on both cypress wings (`s5a_top.jpg`, x 0–300 and x 1050–1300 of the crop, i.e. x 300–600 and x 1350–1600 of the frame, y 0–420) for the whole of 37.5–42 s. This is the most visible CG tell left in my department. It is polish, not must-fix, because it reads as backlit foliage at normal viewing distance.
- Mild foliage crunch in s4 and some cypress edge shimmer in the s6 rise remain (`s6_51.jpg`, cypress edges at x 0–330 and x 960–1280).
- DOF in s5 and s5 -> s6: clean. Grain: well judged.

**f. Typography: 8.5 (up from 8).** The pass-6 must-fix is closed.
- At 57.25 s (`end.png`), the background under the sub-line is now luma **115–125** (10th percentile), against text at **213–216**. That is a separation of about 90 luma values, against 20 in pass 6. The line reads cleanly at 1080 and in the half-scale contact sheet at 55.75–58.75 s.
- The band does not read as a box. It is Gaussian in both axes, its tint (10, 8, 6) matches the dusk haze, and the upper sky stays warm.
- Slight cost: the haze just behind the two small lines is a little greyer and flatter than the sky above it (`end_crop.png`, y 230–300). Acceptable.
- The captions and the opening title remain excellent.
- Why not 9: the two small lines are set close together (`cormi(34)` at y0+172, `cormi(30)` at y0+214) with a small step in size. The second line is a long 86-character italic line that runs nearly the full title width. See fix 5.

**g. Overall: 8 (up from 7.5).**
- The edit is technically clean from end to end: no flash frames, a gated build, level cuts, one continuous exposure through the climax (77 -> 75 -> 75), controlled highlights in the hero shot, and now a legible scholarly caveat on the last image with the score landing under it.
- What still separates it from top-tier broadcast: (1) the CG cypress edges in the backlit hero shot, (2) the doll-like figure finish in frontal light (outside my department), (3) the flat "parallel to the façade" framing of s3 and s4.

### Measured data (picture area, luma 0–255, 480 px analysis)

| Shot | Mean P6 -> P7 | p2 / p98 / p99.9 (P7) | Diff median / max (P7) |
|---|---|---|---|
| s1 0–9 | 144–153 -> 144–153 | 25–48 / 208–212 / 238 | 7.2 / 8.5 |
| s2 9–18.5 | 121–146 -> 121–146 | 33–60 / 191–213 / 220 | 4.0 / 6.8 |
| s3 18.5–27.5 | 122–126 -> 122–126 | 47–61 / 183–193 / 208 | 3.5 / 7.9 |
| s4 27.5–37.5 | 93–122 -> 91–122 | 23–61 / 185–201 / 212 | 10.2 / 15.7 |
| s5a 37.5–42 | 78–92 -> 75–89 | 8–26 / 204–233 / 238 | 2.0 / 7.3 |
| s5 42–48 | 78–79 -> **75–76** | 16 / 184–193 / 215 | 2.3 / 3.1 |
| s6 48–60 | trough 61.2 -> **59.1** (51 s) | 1–33 / up to 199 / 247 | 10.0 / 20.2 |
| Cut 42.0 | −0.2 -> **−1.9** | — | 56.6 for 1 frame, then 2.6 |
| Join 48.0 | 78.2 / 78.0 -> 75.0 / 74.8 | — | 2.7–3.3 |
| End sub-line (57.25 s, 1080) | background 195 -> **115–125**; text 215–225 -> 213–216 | — | separation 20 -> about 90 |

---

## 2. Status of pass-6 findings

| # | Pass-6 finding / fix | Status | Evidence |
|---|---|---|---|
| N1 / fix 1 | MUST-FIX: end-title sub-line illegible | **Fixed** | dfdaf1d applied my gradient (`0.56`, `**1.0`) and shadow (0.85), plus a Gaussian band behind the small lines. Background under the sub-line is 115–125 against text 213–216 (`end.png`, `end_crop.png`). |
| N2 / fix 4 | Grade knee 0.85 -> 0.88 (s1 brick) | **Not fixed** (not attempted) | `main.js` grade unchanged; s1 p99.9 still 238. Polish. |
| N3 | s6 treetop passage 50–52 s | **Accepted** | Trough 59.1 at 51 s; the frame is anchored on the arbour and royal party (`s6_51.jpg`). |
| fix 2 | s5a cypress alpha hair | **Not fixed** | `vegetation.js` cypress material unchanged; hair visible on both wings, 37.5–42 s (`s5a_top.jpg`). |
| fix 3 | s6 exposure ramp `sm(e/0.17)` | **Fixed** (parameter) | Applied in `camera.js`. The 49 s diff is unchanged (17.6) because it is motion-driven; my target was wrong, not the fix. Join diff 2.7–3.3, luma path smooth. |
| fix 5 | s5 bottom-left edge bird | **Partly fixed** | The sparrow at shot5 f0012 now sits fully in frame beside the left column (x 170–215, y 715–745). A small blue-grey stub (a dove's tail behind the column) still pokes out at x 135–170, y 776–782 near the frame edge at 42.0–42.5 s (`bl_12.jpg`). |
| fix 6 | End-title still in the review kit | **Fixed** | `review/pass7/frames/t57.25.jpg` exists; `STILLS` supported in `compose.py`. |

No regressions in my department. The darker s5 (Δ −3) is a side effect of the lighting fix, still within tolerance (N1 below).

---

## 3. New findings

**N1. POLISH: the summit is about 3 luma darker than in pass 6** (42–50 s).
- s5 mean 78.0–78.7 -> 74.9–75.6; the 42.0 s cut step −0.2 -> −1.9; the s6 trough 61.2 -> 59.1.
- Cause: the summit paving tint against the olive shadow cast (e21d30d). It is a lighting choice, and it does give the paving more body.
- It is within tolerance. If shots 5 and 6 are ever re-rendered for another reason, raise s5 `exposure` 1.5 -> 1.56 in `src/camera.js`, and in s6 `exposureAt` change the base `1.5 + 0.2*sm(...)` to `1.56 + 0.14*sm(...)` (so the peak stays 1.7 and the 48.0 s join stays level). Target: s5 mean 77–78, the 42.0 s step within ±1, the 48.0 s join diff ≤ 3.5. Do not re-render just for this.

**N2. POLISH: dove-tail stub at the s5 bottom-left edge** (42.0–42.5 s, shot5 f0012, x 135–170, y 776–782).
- A thin blue-grey bar beside the left column, at the bottom of frame. Few viewers will see it.
- Fix in `src/lib/fauna.js`: move that summit dove 0.5 m toward +x, or 0.4 m further behind the column (−z in camera space). Otherwise accept.

**N3. POLISH: end-title sub-line spacing.**
- The two small lines are 42 px apart (y0+172 and y0+214, at S = 1), with sizes 34 and 30. They read as one dense block.
- In `tools/compose.py overlay()`: move the second line to `y0 + 220*S`, and move the band centre `yc` to `OH*0.185 + 226*S` to match. Optional: break the 86-character line in two at "Babylon," for a calmer shape. Polish only.

**What works and must be kept:**
- the legible end title and its band;
- the level cuts and the seamless 48.0 s join;
- the grade shoulder and the s5a sun gradient;
- the `frame_check` gate;
- the single-line captions and the opening title;
- the new pavilion rafters as the top frame of s5;
- the audio and picture fades ending together.

---

## 4. Top 6 prioritised fixes

**MUST-FIX: none.** The pass-6 must-fix (end-title legibility) is closed. Everything below is polish for a candidate final.

1. **Polish. s5a cypress alpha hair** (`src/lib/vegetation.js`, cypress leaf material only). This is the most visible CG tell left.
   - `alphaToCoverage: true`, if the composer target has MSAA (samples 4); or
   - `alphaTest` +0.05 together with a darker card-edge alpha falloff.
   - Zero-geometry alternative: s5a `dof.aperture` 0.00005 -> 0.00007 in `src/camera.js`, to soften the far silhouettes without touching the figures.
   - This re-renders shot 4. Check that the 37.5 s dissolve stays monotonic and the 42.0 s step stays within ±3.
2. **Polish. Grade knee** (`src/main.js` grade shader): 0.85 -> 0.88, `1.0 - 0.12*exp(-(col-0.88)/0.12)` with `step(0.88, col)`. This restores texture in the top stop on s1 brick. Check that s5a p99.9 stays ≤ 242 and s1 red ≥ 250 stays under 1.5 %. It re-renders all shots, so do it only with fix 1 if a full re-render is planned.
3. **Polish. Summit exposure** (N1, `src/camera.js`): s5 `exposure` 1.5 -> 1.56; s6 `exposureAt` base `1.56 + 0.14*sm(e/0.17)`. Only with a re-render of shots 5 and 6.
4. **Polish. s2/s3 black level** (the reason d is not 9): in `src/camera.js` SHOTS, s2 `black` 0.08 -> 0.10, and give s3 (which has none, so 0) `black: 0.05`. Targets: p2 ≤ 35 in s2 and ≤ 30 in s3, with the 18.5 s cut and the 27.5 s dissolve still monotonic (s4 also has no `black`, so check the 27.5 s luma path). Only with a re-render of s2 and s3.
5. **Polish. End-title spacing** (N3, `tools/compose.py overlay()`): sub-line 2 at `y0 + 220*S`, band `yc = OH*0.185 + 226*S`. Compose only, no render cost.
6. **Polish. s5 dove-tail stub** (N2, `src/lib/fauna.js`): move that dove 0.5 m toward +x, or accept.
