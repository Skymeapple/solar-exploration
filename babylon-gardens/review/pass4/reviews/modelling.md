# Pass 4 review: 3D modelling and spatial integrity
Reviewer role: 3D modelling and technical-art supervisor.

Material I used:
- `hanging_gardens_pass4.mp4`, the seven contact sheets, and the raw 1920x804 shot frames.
- The diff since pass 3 (`486939b..bd840bf`, mainly `f0d1e15`, `adbdacf` and `043d139`).
- 31 diagnostic stills rendered on port 8263.

Where the files are:
- Views: `/tmp/claude-0/s/256094680244/scratchpad/rev4_modelling/views1.json`
- Stills: `/tmp/claude-0/s/256094680244/scratchpad/rev4_modelling/out1/`
- Montages `m_a.jpg` … `m_h.jpg` and crops `crop_*.jpg`: `/tmp/claude-0/s/256094680244/scratchpad/rev4_modelling/`

How I cite things:
- Diagnostic stills are cited as `out1/name`.
- Raw frames are cited as `shotN/f####`. Frame k of shot i is at t = t0 − 0.5 + k/24.
- I also ran two automated frame-difference passes (whole frame and 10x20 blocks) over s1, s2, s4 and s6 to look for LOD popping. Neither found a spike, so the new `lod: 2, cull: true` grove palms do not pop.

## 1. Scores

| Area | Pass 1 | Pass 2 | Pass 3 | **Pass 4** | Verdict |
|---|---|---|---|---|---|
| (a) Geometric integrity | 5 | 7.5 | 8.5 | **9** | All three pass-3 collisions are fixed: the coplanar drain cheeks, the chute and basin against the gallery jamb and lintel, and the half-crenellated corner tower. New defects: (1) the 14 km inner moat plane runs on past the end of the walls and shows as a bright streak to the horizon in s2 and s6 (N4-1). (2) In s5a the pavilion roof underside creeps out through the top of frame (N4-2). (3) The bitumen plinth on the feeder wall runs straight across the culvert mouths (N4-5). |
| (b) Scale & proportion | 7 | 8 | 8.5 | **9** | The foam is now sized per spout, so the cistern puff is a small splash (`out1/e2_cistern_outlet`). The operators' mud-brick steps have a fourth low tread and run 0.8 m west, which shows as a notch in s3 (`crop_ops`). From the NW camera they still read slightly as pedestals (N4-7). Nothing is out of scale. |
| (c) Spatial logic (water, stairs, paths) | 4 | 7 | 8.5 | **9** | The last water link is now there. The paving is cut at z ±21 and the drain water sits 8 cm below the walk, so it reads as one sunk channel, not two cracks (`out1/n1_drain_close`, `crop_drain_s4`). The outfall still falls from the coping cut (`out1/n3_outfall`). New logic gaps: (1) the feeder-wall "culverts" run 3.6 m into the garden's flank wall and stop, so they carry nothing (N4-5). (2) The inner moat outruns the walls it defends by 12.5 km (N4-1). |
| (d) Modelling detail vs. camera | 5 | 6.5 | 7 | **8** | The s3 left half now has rhythm: buttress strips per platform, a bitumen footing and a limestone socle on the water-stair face, and a solid feeder wall with strips and a string course (`shot2/f0130`, `out1/w1_ws_face`, `out1/d1_feeder_north`). The service range has strips, a socle and west merlons (`crop_s1end`). Residue: the blind niches on the high stages cannot be seen in any frame (N4-6), and the s6 city is unchanged (deferred). |
| (e) Vegetation placement | 6 | 7.5 | 7.5 | **8** | The crown keep-out over the chutes works: there is a slot above each chute on tiers 1–3 in s4 (`shot3/f0144`). But the falls themselves are pale grey-white on pale buff brick and barely register from the oblique NW camera (N4-3). The grove core reads well in s2 and s6 and does not pop. The tree pits replace the tubs cleanly. |
| (f) Rig animation | 5.5 | 7.5 | 8.5 | **9** | Between grips the operators now turn their body and head toward the pour and hold their hands ready at chest height. They no longer stand arms-down (`out1/i1_stage4`, `i2`). The river operator keeps his toes on the coping (`out1/a1_river_t23`). The coracle boatman now sits at y −0.05 (`fauna.js:329`). |

Overall: every pass-3 finding has been acted on, and five of the nine are fully fixed. Only two items are must-fix before final, and both are cheap: the moat streak and the s5a roof sliver. Both are new in pass 4. The rest is polish.

---

## 2. Status of pass-3 findings

| # | Finding | Status | Evidence / note |
|---|---|---|---|
| P3-1 | Drain water buried; cheeks coplanar with the paving | **Fixed (polish remains)** | `main.js` now builds `prom` as three boxes with gaps at \|z ∓ 21\| < 0.55. `water.js` drain is `channel(..., 0.02, 0.22, 0.10)`. The water is at 0.02 and the cheeks at 0.12, so nothing is coplanar. It reads as a single sunk channel (`out1/n1_drain_close`, `out1/n2_drain_low`, `crop_drain_s4` at 28.0 s). Two things remain. The still-water material (`0x141a14`, roughness 0.04) reflects little at the s4 angle, so the channel looks dark navy. The bitumen cheeks read as two black rails on either side. I did not add the trough floor I proposed, and it is not needed. See N4-4. |
| P3-2 | Water-stair north face is a blank cliff | **Mostly fixed** | `buildWaterStair` adds two 0.6 m strips per platform, a 0.6 m bitumen footing, a limestone socle from 0.6 to 1.45, and niches where `top > 7`. In s3 the strips give the face a vertical rhythm that matches the feeder wall beside it (`shot2/f0130`, `crop_wsface`). The niches are invisible (N4-6). |
| P3-3 | Foot basins and chutes collide with the gallery openings | **Fixed** | `arcadeShape` now pushes openings clear of avoided points, called with `avoidR: 3.9`, and the basins are `z ± 1.3`. The lintel and jamb now clear the chute and basin (`out1/c1_ground_chute`, `shot3/f0024`). |
| P3-4 | Tower and service range only partly crenellated; blank boxes in s1 | **Fixed** | Merlons now run on all four tower faces. The service range has a west merlon run, strips every 3.5 m, and a socle with bitumen. Seen in `out1/j1_south`, `out1/j5_tower_sw` and `crop_s1end` (8.5 s). The range is still a pale, flat plane next to the tower, but it reads as palace masonry. |
| P3-5 | Crowns close over the cascades | **Fixed in placement; legibility only partly fixed** | `planting.js fillBed` rejects trees within `rc + 1.6` of a chute (palms within 2.2). The slot is there at 31–37 s, but the falls are faint (N4-3). |
| P3-6 | Foam oversized on narrow spouts | **Fixed** | Per-point scale `k2 = min(1, w/1.6)`, and surplus points are parked at y −500 (`out1/e2_cistern_outlet`). This works. Parking points 500 m down is crude but harmless. |
| P3-7 | Stage operators idle on plinths | **Mostly fixed** | There is a fourth tread at `STEP_H/6`, the treads run 0.8 m west, and the operator watches the pour with hands ready. From the s3 NW angle the step still reads somewhat as a block on which a man stands, because the treads face west (`crop_ops`). See N4-7. |
| P3-8 | Moat saturated blue against the silty river | **Not fixed** | The colour is unchanged (`out1/k2_moat_join`). The moat is still off camera except for the new streak (N4-1). Once N4-1 is fixed this is moot. |
| P3-9 | Diagonal sky seam in free previews | **Not seen** | It does not appear in any pass-4 free view. Tooling only. Closed. |
| m10 | Coracle boatman sunk | **Fixed** | `fauna.js:329 p.g.position.set(0.3, -0.05, 0)`. |
| N10 | City is single boxes | **Deferred (accepted)** | Unchanged. It sits under the end title. |

---

## 3. New findings

### Must-fix before final (both cheap)

**N4-1. The inner moat plane runs 12.5 km past the end of the walls and reads as a bright streak to the horizon.** This is a pass-4 regression.
- **s6, 52–60 s:** a sharp white diagonal line continues from the end of the inner city wall into the horizon haze, right of the end title (`crop_streak` from `shot6/f0200`; `out1/film_54`, `film_58`).
- **s2, 15–18.5 s:** a pale band runs to the horizon at the top-left corner (`shot1/f0200`).
- **Cause:** `layout.js MOAT2 = { x0: 470, x1: 14000, … }`. The inner walls in `buildWalls` stop at `xs[1] = 1500`. At grazing angles the still-water material mirrors the bright horizon sky, and the fog does not hide it.
- **Fix:**
  - In `layout.js`, set `MOAT2.x1 = 1500` to match `buildWalls xs[1]`.
  - In `main.js`, the ground currently has a hole along z −175…−140 for the whole old moat length. Close it by adding `[L.MOAT2.x1, L.MOAT2.z0, 14000, L.MOAT2.z1]` to `parts`.
  - In the moat-bank loop in `main.js`, add an east end wall for MOAT2: `box(2, 4, z1 - z0 + 4)` at `x1 + 1`. The current ternary only builds the west one at `x0 - 1`.

**N4-2. In s5a the pavilion roof underside sits as a dark bar along the top of the frame and creeps out of it, 37.5–41.2 s.**
- The camera (`camera.js s5a_reverse`, pos x 45.5 → 43.5) is under the pavilion roof, which runs from x 32.5 to 46.
- The underside shows as a near-black band, about 55 px at 37.5 s, shrinking to about 25 px at 39 s, 8 px at 40.5 s and none from about 41.3 s (`s5a_tops.jpg`, built from `shot4/f0000`…`f0131`).
- A thin black strip that slides out of frame reads like a letterbox or matte error, not a deliberate frame.
- **Fix (choose one):**
  - Move the dolly forward so the eave is already out of frame. Keys pos x `[44.0, 43.5, 43.0]`, with target and fov unchanged. The band was gone by about x 43.8.
  - Or tilt down by about 2.5°: target y `26.8 → 25.9 / 26.2 / 26.5` across the three keys.
  - Or make the frame deliberate: keep the eave at a constant 90–120 px by holding the camera at x 45.5 and dollying only in z or fov.

### Polish

**N4-3. The chutes have a slot in the crowns but no contrast.** At 30–37.5 s the falls on tiers 1–3 are faint, short, pale lines (`shot3/f0144`, at roughly x 1180, 870 and 710).
- The fall colour `0xc4d0cc` at opacity 0.92 sits on sunlit buff brick of about the same value.
- The s4 camera sees the west-facing falls at 50–60° off-axis, so each one is only a few pixels wide.
- **Fix (`water.js buildCascades`, in `chute()`):**
  - Add a wet-stain strip on the wall behind every fall: `wet.push(boxG(xTop - 0.26, yBot, z - w/2 - 0.2, xTop - 0.25, yTop, z + w/2 + 0.2))`.
  - Draw it with `MeshStandardMaterial({ color: 0x5e4a30, roughness: 0.3 })` and `envExplicit 0.5`.
  - Raise `fallMat` to `color 0xe8f0ee`, `opacity 0.96`.
  - The dark streak behind a bright fall reads at any angle, and it is physically right: the brick is wet.

**N4-4. The drain reads as a dark channel between two black rails** (`crop_drain_s4`, 28 s).
- **Fix:** give the ground drain stone cheeks instead of bitumen.
  - Add a `cheekArr = edge` parameter to `channel()`.
  - Pass `stone` for the drain call at `water.js:137`.
  - Lift the drain water to `yw = 0.05`, so it is 5 cm below the walk and catches more sky.

**N4-5. The feeder-wall culverts lead nowhere, and the bitumen plinth runs across their mouths.**
- The `arcadeShape(len, cy − 0.3, 0, {archW 3.0, archH 4.2, spacing 9})` openings go through the 3.6 m wall and stop at the garden's north flank, whose socle and bitumen show inside (`out1/d3_feeder_culvert`, `crop_culvert`).
- `fwBit` (0 to 0.6, 12 cm proud) is one box across the whole length, so it crosses each opening.
- They are only visible in s2, at tiny size.
- **Fix:**
  - Either make them blind relieving arches: back each opening with a brick infill set 0.5 m back, `box(cx − 1.5, 0, −63.1, cx + 1.5, 4.2, −63.0)`. That is honest Mesopotamian practice.
  - Or keep them as through-culverts, but then split `fwBit` around the centres with `splitRun(fx0, fx1, centres.map(c => [fcx ± c, 1.5]))`.

**N4-6. The blind niches on the water-stair face cannot be seen.**
- `wsNiche` is a 2 cm slab *on* the face, so the niche back stands proud of the wall instead of being recessed. Its frame is 0.22 m proud, in the same brick material, and the niche has `cast: false`.
- Nothing shows at s3 range (`crop_wsface`).
- **Fix:**
  - Make the frame boxes 0.45 m proud and set `cast: true`.
  - Give the niche back a darker material: a `M.brick` clone with `color 0x9a8a70`.
  - Or remove the niches entirely: the strips already carry the face.

**N4-7. The stage steps still read as pedestals from the NW.**
- The treads now step down to the west, but the s3 camera sees the north face of each step, which is a full-height block (`crop_ops`, 23 s).
- **Fix (`people.js makeShaduf`):** add a second, half-height block on the north side, `[z1 − 0.35 … z1, STEP_H / 2]`, so the north elevation is stepped too. Alternatively, rotate the tread run to −z.

**N4-8. Cosmetic, off camera.**
- P3-8 moat colour: moot after N4-1.
- In free views a dove flies through the pavilion rafters (`out1/p2_party_side`). This is not in any film frame.

### Continuity check of the new s5a → s5 cut (41.95 → 42.0 s)

I rendered both sides of the cut (`out1/film_41_95`, `out1/film_42_0`). The mirror reversal is consistent:
- The king leads, with the parasol ahead of him and to his right.
- The harpist is on frame-left in s5a and frame-right in s5. The guards keep their sides.
- The arbour's east end sits just ahead of the party in both shots.
- The parasol (top at about 2.7 m) clears the arbour rails (3.3 m) and vines (3.6 m) throughout.

No jumps and no intersections.

---

## 4. Top-6 prioritised fixes

**Must-fix**

1. **Truncate the inner moat (N4-1).** `layout.js`: `MOAT2.x1 = 1500`. `main.js`: add the ground strip `[L.MOAT2.x1, L.MOAT2.z0, 14000, L.MOAT2.z1]` and an east end wall. This removes the horizon streak at 15–18.5 s and 52–60 s.
2. **Remove the creeping roof sliver in s5a (N4-2).** `camera.js s5a_reverse`: keys pos x `44.0 / 43.5 / 43.0`, or tilt target y to `25.9 / 26.2 / 26.5`.

**Polish**

3. **Make the chutes read in s4 (N4-3).** In `water.js chute()`, add a wet-brick strip `0x5e4a30`, roughness 0.3, 0.4 m wider than the fall and 1 cm proud of the wall. Set `fallMat` to `0xe8f0ee` at opacity 0.96.
4. **Finish the drain (N4-4).** Stone cheeks for the ground drain (a `channel()` cheek-array parameter set to `stone`) and `yw = 0.05`.
5. **Resolve the feeder culverts (N4-5).** Brick infill 0.5 m back in each opening, or split `fwBit` around them.
6. **Make the water-stair niches and operator steps legible (N4-6, N4-7).** Niche frames 0.45 m proud with `cast: true` and a darker niche back, or delete the niches. Add a half-height north block to each shaduf step.
