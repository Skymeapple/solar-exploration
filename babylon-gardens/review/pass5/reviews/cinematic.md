# Hanging Gardens of Babylon: review pass 5, cinematography and editing

Reviewer role: feature-film director of photography and editor (epic VFX and high-end documentary). This is the same speciality as passes 1 to 4.

Material reviewed:
- `review/pass5/hanging_gardens_pass5.mp4`. The brief names `hanging_gardens_pass4.mp4`, but the file in `review/pass5/` is `_pass5.mp4`. It has 1440 frames at 24 fps, 1920x1080.
- I measured the picture with `crop=1920:804:0:138`, analysed at 480x201, the same method as pass 4.
- The raw 1920x804 frames in `scratchpad/pass5/shot0..6`. `tools/frame_check.py` reports 0 outliers on them.
- `src/camera.js`, `src/main.js` and `tools/compose.py` at HEAD (583eaaf). The relevant commits are 7e9e154 (cinematic fixes), f366c46 (per-shot white point and bloom threshold, s6 rise exposure) and ab23edb (s3 key nudge).

My working files are in `/tmp/claude-0/s/256094680244/scratchpad/rev5_cinematic/`:
- data and script: `stats.py`, `m.npy`, `diff.npy`;
- `flash.jpg`: frames 658–661 (27.42–27.54 s);
- `cut42.jpg` and `cut_native.jpg`: frames 1006–1009, and native shot4 f0131 against shot5 f0012;
- `s5a_head.jpg` and `s5a_top_native.jpg`: the head of s5a;
- `overview.jpg`: 21 stills from the film;
- `end.jpg`: the end title at 56.5 s;
- `zig.jpg` and `views/`: s2 ziggurat diagnostics, rendered on port 8262 through `renderView`, so judge composition only, not tone.

## 1. Scores

| | Category | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Pass 5 |
|---|---|---|---|---|---|---|
| a | Composition and framing | 5 | 6 | 6.5 | 7.5 | **8** |
| b | Camera movement | 5 | 6 | 7 | 7.5 | **7.5** |
| c | Shot selection, pacing and edit | 5 | 6.5 | 6.5 | 7.5 | **8** |
| d | Colour grade, tonal range and mood | 5 | 6 | 5.5 | 6.5 | **7.5** |
| e | Lens and post (aliasing, noise, DOF) | 6 | 6 | 6 | 7 | **7** |
| f | Typography and captions | 6 | 6.5 | 7 | 8 | **8** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | 4.5 | 5.5 | 6 | 7 | **7.5** |

**a. Composition: 8.**
- s5a is now clean from its first frame (37.0 s handle, 37.5 dissolve, 38.0 s; `s5a_head.jpg`). The eave bar is gone. The cypress wings, the arbour lintel as a frame within the frame, the king on the right third and the shadow stripes leading to the light all survive the key shift (`s5a_top_native.jpg`).
- The rest is unchanged:
  - The s5 proscenium is accepted.
  - The s3 wall mass is deliberate.
- Residual:
  - **s2 ziggurat:** it is still trimmed by the right edge at 14.5–16.5 s (`overview.jpg`, t14). My pass-4 suggestion, a 3 m pan, does not work. `zig.jpg` shows that shifting the last s2 target by −3 m or −6 m barely moves it at 15.5 or 16.25 s, because the camera is trucking away from it. It is a motivated exit during a lateral move, so I now **accept** it.
  - **s5 bird:** a small bird is cut by the bottom-left frame edge (shot5 f0012, x 130–200, y 1590 in `cut_native.jpg`; at 1080, about x 130, y 925). This is polish.

**b. Camera movement: 7.5.**
- The s5a creep is now 1.0 m over 4.5 s (`[44.0,27.4,-0.2]` → `[43.0,27.2,-0.1]`), at 0.22 m/s. That is very gentle and right for a contemplative reverse.
- The 48.0 s join stays seamless: frames 1151–1153 read 80.1 / 80.0 / 80.1 luma, and the diff is 3.04 / 3.06 / 2.80 against neighbours of 2.9–3.1.
- **s6:** the per-second diff now peaks at **18.0 at 49 s** (pass 4: 16.1). The faster exposure ramp (`sm(e/0.12)`) adds a brightness change on top of the rise, so the first 3 s of s6 are the most active seconds in the film.
  - The rise does not race visibly.
  - The settle (4.9 → 2.6 from 56 to 59 s) is graceful under the end title.
- The s4 opening still shows diff 15.5. This is polish, unchanged.

**c. Shot selection, pacing and edit: 8.**
- **The 27.5 s flash is gone** (`flash.jpg`). Luma through the s3 → s4 dissolve falls monotonically: 122.1, 121.6, **121.4**, 120.8, 120.4 at frames 658–662. The diff rises smoothly (7.64 / 8.33 / 9.02 / 9.89). No frame in the film departs from its neighbours' mean by more than 1.0, and `frame_check.py` passes on the raw frames.
- **The s5a → s5 cut at 42.0 s is now smooth.**
  - Luma goes **79.3 → 80.4** (Δ +1.1, pass 4: −14.1).
  - The frame diff is 56 for one frame and returns at once to 2.7, a clean hard cut with no flash frame and no pre-cut drift.
  - The motivated change of light (contre-jour to front-lit) now happens at constant exposure, which is the textbook way to cut a reverse.
  - Continuity holds:
    - The parasol bearer is screen-right of the king in s5a and screen-left in s5.
    - The harp is left in s5a and right in s5.
    - The king's staff is in his left hand in both.
    - The party faces west in both.
- The s4 → s5a dissolve is a monotonic ramp: 104.7 → 82.0 over frames 890–908.
- The 9.0 s hard cut steps 153.2 → 145.9. That is acceptable for an exterior-to-aerial change.
- The rhythm is unchanged and good: 9 / 9.5 / 9 / 10 / 4.5 / 6 / 12 s.
- Caveat: the 27.5 s fix is a workaround (key nudged by about 1 cm), not a root-cause fix. Keep `frame_check.py` as a gate on every render.

**d. Colour grade: 7.5.**
- **s5 lift achieved:** the mean is 79.9–80.8, against 68–69 in pass 4. p2 is 16–17, p98 191–198 and p99.9 220. There is real front light on the glazed door wall and the figures, and the shot no longer reads as the dark reverse of a bright shot.
- **s6 trough:** 61.4 at 51.0 s (pass 4: 51.5, target about 58). The arbour-top rise now reads as dusk, not murk.
- **s5a highlights:**
  - p98 is 243–244 and p99.9 247–248. That is only 1–2 points below pass 4.
  - 1.1–1.8 % of pixels are at or above 245.
  - With `bloomThreshold 0.96` the arbour mouth now has a visible gradient toward the sun (`s5a_top_native.jpg`), not a flat plate. That is acceptable for a sun-in-frame contre-jour, but it is still at the edge.
- **s1** is brighter (mean 145–153, against 130–137) with `black 0.07` and `white 0.88`. It has more punch, and p98 211–214 is safe.
- **s2:** p2 34–60. It is still the flattest shot. Hazy aerial, acceptable.

**e. Lens and post: 7.**
- The render glitch is gone.
- The backlit cypress edges in s5a still show stippled alpha "hair" against the bright sky (`s5a_top_native.jpg`, x 0–260 and x 1060–1200), despite the pass-5 cypress `alphaTest` change. At 1080 this is the most visible remaining CG tell in the hero shot.
- s4 foliage crunch: unchanged, mild.
- DOF on s5 and the s5 → s6 fade: clean.

**f. Typography: 8.**
- The captions are unchanged: single lines, 44–48 px of bottom margin, inside title-safe.
- The end title gradient went from 0.32 to 0.42. The main title is excellent.
- The sub-line "No trace of the garden…" still sits on the hazy horizon (y about 455 at 1080; `end.jpg`). It is legible but low-contrast in its middle third (x 700–1400). The second fix I offered, `y0 = OH*0.185`, was not taken.

**g. Overall: 7.5.**
- The two editorial defects that marked pass 4 are both gone, and the climax now plays as one continuous exposure from the dissolve into s5a through the cut to s5 and on to the 48 s join (82 → 80 → 80 → 80).
- The film reads as a credible broadcast reconstruction sequence with a proper arc and a genuine hero image.
- What still separates it from a top-tier NatGeo/BBC sequence is mostly outside my department: toy-like figure finish in frontal light, and CG foliage edges in backlight. Within my department, only polish items remain.

### Measured data (picture area, luma 0–255, 480 px analysis)

| Shot | Mean P4 → P5 | p2 / p98 / p99.9 (P5) | Diff median (P5) |
|---|---|---|---|
| s1 0–9 | 130–137 → **145–153** | 24–47 / 211–214 / 238 | 7.4 |
| s2 9–18.5 | 115–135 → 122–146 | 34–60 / 193–215 / 223 | 4.1 |
| s3 18.5–27.5 | 119–126 → 122–126 | 42–60 / 184–195 / 211 | 3.6 |
| s4 27.5–37.5 | 93–120 → 94–121 | 23–60 / 186–204 / 214 | 10.3 |
| s5a 37.5–42 | 82–85 → 79–92 | 15–28 / 209–244 / 248 | 2.1 |
| s5 42–48 | 68–69 → **80–81** | 16–17 / 191–198 / 220 | 2.4 |
| s6 48–60 | trough 51.5 → **61.4** (51 s); 127 at 57 s | 1–33 / up to 204 / 246 | 10.6 |
| Frame 660 (27.5 s) | dip −3.5 → **none** (121.6 / 121.4 / 120.8) | — | 8.33 / 9.02 / 9.89 |
| Cut 42.0 | −14.1 → **+1.1** (79.3 → 80.4) | — | 56 for 1 frame, then 2.7 |
| Join 48.0 | 68.5 → 68.3 became **80.1 → 80.0** | — | 3.06 (neighbours 2.9–3.1) |

---

## 2. Status of pass-4 findings

| # | Pass-4 finding | Status | Evidence |
|---|---|---|---|
| N1 | One-frame flash at 27.500 s | **Fixed** | Frame 660 luma 121.4 sits between 121.6 and 120.8 and the dissolve diff ramp is monotonic. `frame_check.py` reports 0 outliers on the raw frames. Root cause: a degenerate render at an exact camera pose, worked around by nudging the s3 last key 1 cm (ab23edb). The outlier check exists as `tools/frame_check.py`. |
| N2 | Eave bar across the top of s5a | **Fixed** | Keys are `[44.0..43.0]`, slightly tighter than the suggested 44.6 → 43.0. Rows 0–60 are clean from 37.0 s (`s5a_head.jpg`). |
| N3 | s5 darkest shot, −14 luma at the 42 s cut | **Fixed** | s5 `exposure 1.5`, s6 `exposureAt` as specified. s5 measures 80, the cut is +1.1 and the trough is 61.4. |
| N4 | s5a highlight clip | **Partly fixed** | `exposure 0.92` and `bloomThreshold 0.96`. The gradient into the sun is now visible, but p99.9 is still 247–248 and p98 243–244. |
| N5 | End-title sub-line over the horizon | **Partly fixed** | Gradient 0.42. The sub-line is still on the haze band, with low contrast at x 700–1400. |
| N6 | s5 proscenium | Deferred, as recommended | — |
| N7 | Caption 4 straddles the 42 s cut | Kept, as recommended | Reads as one continuous thought over a now-level cut. |
| Fix 6 | s2 ziggurat edge, alpha hair | Ziggurat **withdrawn/accepted**; alpha hair **not fixed** | `zig.jpg`: a −3 or −6 m target pan does not keep the ziggurat whole, because it is a motivated exit. Cypress hair is still visible in s5a. |

---

## 3. New findings

**MUST-FIX: none.** The film is deliverable as a candidate final from a cinematography and editing standpoint.

**P5-N1. MODERATE (polish): backlit cypress alpha hair in s5a,** at 38–42 s, frame edges x 0–260 and x 1060–1200 of the native frame.
- It is the most visible CG artefact in the hero shot.
- Fix options, in `src/lib/vegetation.js`, cypress material only:
  - enable `alphaToCoverage: true`, if the composer target has MSAA samples set to 4; or
  - raise `alphaTest` by another 0.05 and darken the card edge alpha falloff.
- Alternative that costs nothing: s5a `dof.aperture` 0.00005 → 0.00007, which softens the far cypress silhouettes without touching the figures. Preview `{"at":40}` first.

**P5-N2. MINOR: s5a still sits near clip** (p99.9 248).
- Fix: s5a `exposure` 0.92 → 0.88 and `white: 1.02` (soft headroom via the new `uWhite`). The target is p99.9 at or below 242 with the mean still at or above 78, so the 42.0 s cut stays level within 3.
- Re-renders only shot 4. Skip it if no other change re-renders shot 4.

**P5-N3. MINOR: the end-title sub-line still crosses the haze horizon** (56–59 s).
- Fix in `compose.py overlay()`: `y0 = OH*0.205` → `OH*0.185`, so the sub-line rises about 22 px at 1080 into the gradient-darkened sky. Alternatively, add a 1 px soft drop shadow (alpha 0.35) to the sub-line only.
- Compose-only, so it costs no render.

**P5-N4. MINOR: s6 opening activity.** The diff of 18 at 49 s is the highest in the film. The `sm(e/0.12)` exposure ramp coincides with the start of the rise.
- If shot 6 is re-rendered anyway, restore `sm(e/0.17)`. That spreads the lift over the same span as the camera ease and keeps the join at 1.5.

**P5-N5. POLISH: bird cut by the frame edge in s5** at the bottom-left (about x 130, y 925 at 1080, 42–44 s).
- Fix: move that dove 0.6 m inward in `src/lib/fauna.js`, or simply accept it.

**P5-N6. PROCESS: the 27.5 s fix is a workaround for an unexplained renderer fault at an exact pose.**
- Make `python3 tools/frame_check.py <dir>` a hard gate in `tools/review_kit.sh` (or before `compose.py`), so that any recurrence on a future key edit is caught automatically.

**What works and must be kept:**
- s5a as now built;
- the level 42.0 s cut;
- the seamless 48.0 s join;
- s5 at mean 80;
- the s6 trough at 61;
- the single-line captions;
- the parasol staging;
- native-resolution rendering;
- `frame_check.py`.

---

## 4. Top 6 prioritised fixes

MUST-FIX: none.

Polish, in order of value against cost:
1. **End-title sub-line** (compose only, free): `tools/compose.py overlay()` end title `y0 = OH*0.185`, or a soft 1 px shadow on the sub-line.
2. **Gate on frame outliers**: run `tools/frame_check.py` in `tools/review_kit.sh` and fail the build on any outlier.
3. **s5a cypress alpha hair** (`vegetation.js`, cypress material): `alphaToCoverage`, or `alphaTest` +0.05. Alternatively, s5a `dof.aperture` 0.00005 → 0.00007. Re-renders shot 4.
4. **s5a highlight headroom**, only if shot 4 is re-rendered for fix 3: `exposure` 0.92 → 0.88 and `white` 1.02. The targets are p99.9 at or below 242 and a 42.0 s step at or below 3.
5. **s6 exposure ramp**, only if shot 6 is re-rendered: `sm(e/0.12)` → `sm(e/0.17)`, to calm the 49 s diff peak.
6. **s5 edge bird**: nudge the bottom-left dove 0.6 m inward, or accept it.
