# Hanging Gardens of Babylon: review pass 6, cinematography and editing

Reviewer role: feature-film director of photography and editor (epic VFX and high-end documentary). Same speciality as passes 1 to 5.

Material reviewed:
- `review/pass6/hanging_gardens_pass6.mp4`: 1440 frames, 24 fps, 1920x1080. Measured on the picture area (`crop=1920:804:0:138`) at 480x201, the same method as passes 4 and 5.
- The raw 1920x804 frames in `scratchpad/pass6/shot0..6`, the per-shot contact sheets, and the 0.5 s stills.
- The diff since my pass-5 review (535bc7c..HEAD). Relevant to my department:
  - 24c275c: `frame_check.py` is a hard gate in `compose.py`; end-title block `y0` 0.205 -> 0.185.
  - 7eb663f: soft highlight shoulder in the grade (`main.js`, after the black/white mapping); contact shadows 0.55 m / 0.55; greyer sparrows. The other changes are modelling and flora.
- Not changed: `src/camera.js`, the shot list and the edit timings, cypress alpha, the s5a and s6 exposure keys, the s5 edge bird.

Working files in `/tmp/claude-0/s/256094680244/scratchpad/rev6_cinematic/`:
- `stats.py`, `gray.raw`, `m.npy`, `diff.npy`: the luma and frame-difference data;
- `end.png`: the end title at 57.25 s, crop of the sub-line;
- `end_ab.jpg`, `end_a_full.jpg`, `out_orig/`, `out_a/`: an end-title test composed from the real frames with a scratch copy of `compose.py` (`c_orig.py`, `c_a.py`). The project file was not edited;
- `s5a_top.jpg` (shot4 f0060), `s5_head.jpg` (shot5 f0012), `s1_brick.jpg` (shot0 f0168): native crops.

I did not need `tools/preview.js` this pass: no camera or framing change is proposed, and every check could be made on the delivered frames.

## 1. Scores

| | Category | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Pass 5 | Pass 6 |
|---|---|---|---|---|---|---|---|
| a | Composition and framing | 5 | 6 | 6.5 | 7.5 | 8 | **8** |
| b | Camera movement | 5 | 6 | 7 | 7.5 | 7.5 | **7.5** |
| c | Shot selection, pacing and edit | 5 | 6.5 | 6.5 | 7.5 | 8 | **8** |
| d | Colour grade, tonal range and mood | 5 | 6 | 5.5 | 6.5 | 7.5 | **8** |
| e | Lens and post (aliasing, noise, DOF) | 6 | 6 | 6 | 7 | 7 | **7** |
| f | Typography and captions | 6 | 6.5 | 7 | 8 | 8 | **8** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | 5.5 | 6 | 7 | 7.5 | **7.5** |

**a. Composition: 8 (unchanged).** No camera or framing change since pass 5.
- s5a (`s5a_top.jpg`) keeps the cypress wings, the arbour lintel as a frame within the frame, the parasol and king on the axis of the light, and the shadow stripes leading in.
- s5 (`s5_head.jpg`) is a strong symmetrical proscenium: the glazed door is the vanishing point and the king stands in front of the dark doorway, so his red reads against black.
- The s2 ziggurat exit (14.5–16.5 s) is accepted, as in pass 5.
- The s5 bottom-left bird is still cut by the frame edge (shot5 f0012, x 150–215, y 715–785; 42–44 s). Polish.
- Why not 9: s3 and s4 are still mostly "parallel to the façade" compositions with no strong foreground layer, and the s6 rise (50–52 s) goes through a dark, cluttered treetop band where nothing anchors the frame for about 1.5 s.

**b. Camera movement: 7.5 (unchanged).** No keys changed.
- The s6 per-second diff is `[7.1, 17.7, 15.1, 16.5, 16.7, 14.1, 11.2, 7.7, 4.8, 3.0, 2.7, 2.6]` for 48–59 s. The peak is 17.7 at 49 s (pass 5: 18.0), and the activity runs through 53 s. The `sm(e/0.12)` exposure ramp was not changed (P5-N4 open).
- s4 diff max 15.7, median 10.2, unchanged and acceptable for a crane-and-truck move over foliage.
- The settle under the end title (4.8 -> 2.6) is still graceful.

**c. Shot selection, pacing and edit: 8 (unchanged).**
- **Cut at 9.0 s:** 152.5 -> 145.4 (Δ −7.1), diff 36.7 for one frame. Clean.
- **Dissolve at 27.5 s:** luma 125.6 -> 118.9 over frames 650–671, strictly monotonic. Frame 660 is 122.2, between 122.3 and 121.6. The diff ramps smoothly from 3.5 to 14.7. **No flash.** The renderer workaround still holds, and `compose.py` now refuses to cut if `frame_check.py` finds an outlier (P5-N6 closed).
- **Dissolve at 37.5 s:** 104.8 -> 80.5 over frames 890–908, monotonic.
- **Cut at 42.0 s:** 78.4 -> 78.2 -> 78.4 (Δ −0.2), diff 55 for one frame, then 2.7. That is a perfectly level reverse cut.
- **Join at 48.0 s:** 78.2 / 78.1 / 78.0, diff 2.7–3.1. Seamless.
- The whole-film outlier scan (|Δ to neighbour mean| > 1.0) finds nothing. The only diff spikes are the two intended hard cuts.
- Rhythm 9 / 9.5 / 9 / 10 / 4.5 / 6 / 12 s: still right.

**d. Colour grade: 8 (up from 7.5).** The new soft shoulder (`main.js` grade pass, `col = mix(col, 1 - 0.15*exp(-(col-0.85)/0.15), step(0.85, col))`) has done what my P5-N2 asked for, without a shot-4 exposure change:
- **s5a:** p98 is 204–233 (pass 5: 209–244), p99.9 is **238** (pass 5: 248), and the mean is 78.4–91.7 (pass 5: 79–92). The sun gradient through the arbour mouth now has real tonal steps (`s5a_top.jpg`, x 700–1250, y 0–300) instead of a near-flat plate. This meets the target I set (p99.9 at or below 242, mean at or above 78).
- **s1:** p98 208–212, p99.9 238, mean 144–153. Unchanged in level, but the red channel no longer clips on sunlit brick.
- **s5:** 78.0–78.7 (pass 5: 80–81), still well lifted from pass 4's 68.
- **s6 trough:** 61.2 at 51.0 s, unchanged.
- Cost of the shoulder: the brightest sun-facing brick in s1 now reads slightly creamy and low in texture (`s1_brick.jpg`, the tower face at x 140–260 and the wall at x 270–560). It is a soft-roll-off look, not a defect, and much better than clipped red. If anything is touched, start the knee at 0.88 instead of 0.85 to give back a little separation in the top stop. Polish only.
- Why not 9: s2 (p2 34–60) and s3 (p2 47–60) are still milky in the blacks, so the middle of the film has less tonal depth than its opening and climax.

**e. Lens and post: 7 (unchanged).**
- **Backlit cypress alpha "hair" in s5a:** not fixed. The stippled, dithered silhouettes are still clear at 1080 on both cypress wings against the bright sky (`s5a_top.jpg`, x 380–580 and x 1360–1470, y 0–420) for the whole shot, 37.5–42 s. This is the most visible CG tell in the hero image, and the only real item left in my department.
- Also not fixed: mild foliage crunch in s4 and treetop shimmer in the s6 rise (50–52 s).
- DOF in s5 and the s5 -> s6 move: clean. Grain: well judged.

**f. Typography: 8 (unchanged).**
- The captions are excellent: single lines, Cormorant italic with a tracked small-caps source line, inside title-safe, fades of 0.7 s.
- The opening title is excellent.
- **The end-title sub-line is still not fixed** (see N1 below). Raising the block 22 px (`y0` 0.185) did not help, because the haze band is wider than that and the darkening gradient has almost no strength at that height.

**g. Overall: 7.5 (unchanged).** The edit is now technically clean from end to end:
- no flash frames;
- a gated build;
- level cuts;
- one continuous exposure through the climax (80 -> 78 -> 78 -> 78);
- controlled highlights in the hero shot.

What still separates it from top-tier broadcast is (1) the CG foliage edges in the backlit hero shot, (2) the doll-like figure finish in frontal light (outside my department), and (3) the illegible scholarly caveat on the last image.

### Measured data (picture area, luma 0–255, 480 px analysis)

| Shot | Mean P5 -> P6 | p2 / p98 / p99.9 (P6) | Diff median / max (P6) |
|---|---|---|---|
| s1 0–9 | 145–153 -> 144–153 | 25–48 / 208–212 / 238 | 7.2 / 8.5 |
| s2 9–18.5 | 122–146 -> 121–146 | 34–60 / 191–213 / 220 | 4.0 / 6.8 |
| s3 18.5–27.5 | 122–126 -> 122–126 | 47–60 / 183–193 / 208 | 3.5 / 7.9 |
| s4 27.5–37.5 | 94–121 -> 93–122 | 23–61 / 185–201 / 212 | 10.2 / 15.7 |
| s5a 37.5–42 | 79–92 -> 78–92 | 15–27 / 204–**233** / **238** (P5: 244 / 248) | 2.1 / 7.1 |
| s5 42–48 | 80–81 -> **78–79** | 16–17 / 189–196 / 216 | 2.4 / 3.1 |
| s6 48–60 | trough 61.4 -> 61.2 (51 s); 127 at 57 s | 1–33 / up to 201 / 246 | 10.4 / 20.2 |
| Cut 42.0 | +1.1 -> **−0.2** | — | 55 for 1 frame, then 2.7 |
| Join 48.0 | 80.1 / 80.0 -> 78.2 / 78.0 | — | 2.7–3.1 |
| End sub-line (57.25 s, 1080) | background 195, text 215–225 | — | contrast about 1.1:1 |

---

## 2. Status of pass-5 findings

| # | Pass-5 finding | Status | Evidence |
|---|---|---|---|
| P5-N1 | Backlit cypress alpha hair in s5a | **Not fixed** | `vegetation.js` cypress material untouched; hair still visible at x 380–580 and x 1360–1470 (`s5a_top.jpg`). |
| P5-N2 | s5a near clip (p99.9 248) | **Fixed** (by another route) | The grade soft shoulder brings p99.9 to 238 and p98 to at most 233, with the mean still at least 78. The 42 s cut is level (−0.2). No exposure change was needed. |
| P5-N3 | End-title sub-line on the haze horizon | **Not fixed** (attempted) | `y0` 0.205 -> 0.185 was applied, but the sub-line (y about 418–440 at 1080) still sits on haze of luma about 195 with text at 215–225. The 0.42 gradient is about 4 % strong at that height (`(1 − 420/540)^1.6 · 0.42`). `end.png`. |
| P5-N4 | s6 opening activity (diff 18 at 49 s) | **Not fixed** | 17.7 at 49 s; `sm(e/0.12)` unchanged. Shot 6 was re-rendered for flora changes, so this was a missed free fix. |
| P5-N5 | Bird cut at the s5 bottom-left edge | **Not fixed** | shot5 f0012, x 150–215, y 715–785. Polish; accept. |
| P5-N6 | `frame_check.py` as a hard gate | **Fixed** | `compose.py` calls `frame_check.py` before muxing and exits on outliers (`FRAME_CHECK=0` to bypass). The whole-film scan shows 0 outliers. |

No regressions in my department. The contact-shadow change (0.55 m / 0.55) reads correctly under the s5 figures. It grounds them without visible dark discs at 1080 (`s5_head.jpg`).

---

## 3. New findings

**N1. MUST-FIX: end-title sub-line illegible at 56–59 s** (carries over P5-N3, upgraded).
- "No trace of the garden has yet been found at Babylon, and its site is still debated." is the film's one statement of scholarly uncertainty, and it is on screen over the final image. At 1080 it reads at about 1.1:1 contrast: text 215–225 on haze at 195. In the 0.5 s contact sheet it vanishes at 55.75–57.75 s.
- This is compose-only, so it costs no render. I tested it with a scratch copy of `compose.py` on the real frames (`end_ab.jpg`: top is current, bottom is the fix; `end_a_full.jpg`: the full frame).
- The fix, in `tools/compose.py overlay()`, end-title block:
  - `gy = np.linspace(1, 0, int(OH * 0.5))[:, None] ** 1.6` -> `np.linspace(1, 0, int(OH * 0.56))[:, None] ** 1.0`;
  - shadow alpha `int(v * 0.65)` -> `int(v * 0.85)`.
- Result: the background under the sub-line drops from 195 to 175, which doubles the luma separation (20 -> 40). The upper sky drops only 126 -> 114 and still reads as dusk, not as a matte. The city below is untouched.
- If that is still not enough after QC, also set the sub-line to `cormi(30, 600)` and fill `(240, 230, 206, 255)`.
- An alternative with the same effect: move the sub-line into the lower letterbox bar, using the caption style (`cormi(34)`, y = `OH - bar + 16*S`). No caption is live after 47.3 s, so the bar is free.

**N2. POLISH: highlight shoulder slightly flattens the brightest brick** (s1 tower face, 0–9 s; `s1_brick.jpg`).
- If the grade is touched again, raise the knee from 0.85 to 0.88: `1.0 - 0.12*exp(-(col-0.88)/0.12)` with `step(0.88, col)`.
- Check that red ≥ 250 in s1 stays under 1.5 %.

**N3. POLISH: s6 treetop passage (50–52 s).**
- The rise passes through a dark band of cypress and palm crowns, at mean 61–68, while the diff peaks at 16–17. For about 1.5 s the frame has no clear subject.
- It is the motivated dark beat before the reveal, so I accept it. If shot 6 is re-rendered for P5-N4, the slower exposure ramp also softens this passage.

**What works and must be kept:**
- the level 42.0 s cut and the seamless 48.0 s join;
- the grade shoulder;
- the s5a sun gradient;
- the `frame_check` gate;
- the single-line captions;
- the opening title;
- native-resolution rendering;
- the s5 proscenium.

---

## 4. Top 6 prioritised fixes

**MUST-FIX: N1 (end-title sub-line legibility), compose only.** There is nothing else.

1. **MUST-FIX. End-title sub-line** (`tools/compose.py overlay()`):
   - gradient `int(OH*0.5)`, `**1.6` -> `int(OH*0.56)`, `**1.0`;
   - shadow alpha 0.65 -> 0.85.
   - Target: the background under the sub-line at or below 178 at 57 s, against text at 215 or above.
   - Alternatively, move the sub-line into the lower bar in the caption style. It is tested in scratch (`end_ab.jpg`).
2. **Polish. s5a cypress alpha hair** (`src/lib/vegetation.js`, cypress leaf material only):
   - `alphaToCoverage: true`, if the composer target has MSAA (samples 4); or
   - `alphaTest` +0.05 together with a darker card-edge alpha falloff.
   - Zero-geometry alternative: s5a `dof.aperture` 0.00005 -> 0.00007, to soften the far silhouettes without touching the figures.
   - This re-renders shot 4. Check that the 42.0 s step stays within ±3.
3. **Polish. s6 exposure ramp** (`camera.js`, s6 `exposureAt`): `sm(e/0.12)` -> `sm(e/0.17)`. Targets: per-second diff at 49 s at or below 15, and the 48.0 s join diff still at or below 3.5. Only if shot 6 is re-rendered anyway.
4. **Polish. Grade knee** (`main.js` grade shader): 0.85 -> 0.88, as in N2. This restores texture in the top stop on s1 brick. Check that s5a p99.9 stays at or below 242.
5. **Polish. s5 edge bird** (`src/lib/fauna.js`): move the bottom-left sparrow or dove 0.6 m toward +x, or accept it.
6. **Process. Keep the gate:** run `frame_check.py` on every re-render (now automatic). After fix 1, also add an end-title still to the review kit (`STILLS=57.25`), so that the sub-line contrast is checked each pass.
