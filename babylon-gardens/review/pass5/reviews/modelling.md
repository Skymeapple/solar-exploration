# Pass 5 review: 3D modelling and spatial integrity
Reviewer role: senior environment and modelling supervisor.

Material I used:
- `review/pass5/hanging_gardens_pass5.mp4` (the brief names it `..._pass4.mp4`; only the pass5 file exists), the seven contact sheets, and the raw 1920x804 frames.
- The pass-5 diff, mainly `f366c46` (moat, culverts, niches, wet strips, drain), `7e9e154` (s5a keys) and `adc5c32` (operator stairs). The pavilion door leaves and the arbour bases are in `architecture.js buildPavilion`.
- 36 diagnostic stills rendered on port 8263.

Where the files are:
- Views: `/tmp/claude-0/s/256094680244/scratchpad/rev5_modelling/views1.json` and `views2.json`
- Stills: `/tmp/claude-0/s/256094680244/scratchpad/rev5_modelling/out1/` and `out2/`
- Crops and the film montage: `/tmp/claude-0/s/256094680244/scratchpad/rev5_modelling/` (`crop_*.jpg`, `m_film.jpg`)

How I cite things:
- Stills are cited as `out1/name` and `out2/name`.
- Raw frames are cited as `shotN/f####`. Frame k of shot i is at t = t0 − 0.5 + k/24.

## 1. Scores

| Area | P1 | P2 | P3 | P4 | **P5** | Verdict |
|---|---|---|---|---|---|---|
| (a) Geometric integrity | 5 | 7.5 | 8.5 | 9 | **9** | **Fixed:** the moat streak, the s5a eave sliver, and the plinth that crossed the culverts. **New intersection:** the summit planting bed east of the pavilion runs through the pavilion's inner chamber. Its kerb shows as a lit brick sill inside the doorway, behind the king, for 42–50 s (N5-1). |
| (b) Scale & proportion | 7 | 8 | 8.5 | 9 | **9** | Nothing is out of scale. The arbour bases (0.5 × 0.5 × 0.25 m under 0.22 m posts) and the door leaves (1.75 × 3.3 m in a 3.8 × 3.4 m opening) are sized correctly. |
| (c) Spatial logic | 4 | 7 | 8.5 | 9 | **9** | **Fixed:** the culverts are now honest blind relieving arches, the moat stops at the end of the walls, and the drain has stone cheeks. **New logic errors:** (1) the planter passes through a roofed room (N5-1). (2) The water-stair niches now read as a row of doorways into a solid platform (N5-2). |
| (d) Modelling detail vs. camera | 5 | 6.5 | 7 | 8 | **8.5** | The niches are now visible, but they are overstated: they read as voids. The wet-brick strips read, but as flat, untextured terracotta panels (N5-3). The feeder wall has a good rhythm: strips, string course and blind arches (`out1/f4_feeder_long`). |
| (e) Vegetation placement | 6 | 7.5 | 7.5 | 8 | **8.5** | With the brighter falls and the dark strips, the chutes now register in s4 (`out1/film_33`, at 31–37 s). The arbour vine stocks come straight out of the paving, with no planting pit (N5-5). |
| (f) Rig animation | 5.5 | 7.5 | 8.5 | 9 | **9** | The five-riser operator flights are an improvement. From the s3 NW camera, the north face still carries a jagged stepped shadow that reads as a pedestal with a sawtooth (`crop_ops_s3`, at 19 s). |

**MUST-FIX: N5-1 only** (one constant in `layout.js`). Everything else is polish.

---

## 2. Status of pass-4 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| N4-1 | The inner moat ran 12.5 km to the horizon and showed as a streak | **Fixed** | `MOAT2.x1 = 1500`. The ground strip `[1500, -175, 14000, -140]` and the east end wall at `x1 + 1` are both in place (`out1/m1_moat_end`, `out1/m2_moat_end_low`). There is no streak at 15–18.5 s or 52–60 s (`out1/film_16`, `film_55`, `film_58`, and the s6 sheet). The moat end lines up with the end of the city wall. The moat also has its own rougher material (`roughness 0.14`, `envExplicit 0.55`). |
| N4-2 | Pavilion eave crept out of the top of frame in s5a | **Fixed** | The keys are now pos x `44.0 / 43.5 / 43.0`. The top edge of frame is clean at 37.6 s and 41 s (`out1/film_37_6`, `film_41`). |
| N4-3 | Chutes had no contrast | **Mostly fixed** | `fallMat` is now `0xe8f0ee` at opacity 0.96, with a wet strip `0x5e4a30` behind each fall. The falls read on tiers 1–3 at 31–37 s. The strip is a flat colour with no brick texture, so in sun it reads as a painted terracotta panel beside the fall, not as wet brick (`crop_chute33`). See N5-3. |
| N4-4 | Drain read as a dark channel between black rails | **Fixed** | Stone cheeks and `yw 0.05`. It now reads as a light, stone-edged rill flush with the paving (`out1/r1_drain`). |
| N4-5 | Culverts led nowhere; the plinth crossed their mouths | **Fixed (verified visually)** | See §3a. Each opening is backed by brick infill set 0.5 m back, and the bitumen plinth stops at each jamb (`out1/f2_culvert_close`, `f3_culvert_oblique`). |
| N4-6 | Water-stair niches invisible | **Over-fixed** | The frames are now 0.45 m proud and the back uses `M.gallery`. The backs render near-black, so the seven niches read as doorways or windows. This shows in s3 at 18.5–19.7 s (`shot2/f0012`, `crop_niches_s3`) and in s2 at 17–18.5 s as a row of black slots (`crop_s2_feeder`). See N5-2. |
| N4-7 | Stage steps read as pedestals | **Partly fixed** | The flight now has five 1/6 risers plus the top tread (`people.js makeShaduf`). From the NW the block still shows a sawtooth shadow on its north face (`crop_ops_s3`, `out2/o1_ops_steps`). It reads better than in pass 4, but not yet as a stair. |
| N4-8 | Cosmetic items off camera | Unchanged / moot | The moat colour is moot. |

---

## 3. New findings

### 3a. Diagnostic view of the feeder wall (requested; not verified in pass 5)

Geometry, from `buildWaterStair`:
- The wall runs from x −31.1 to 20.4, z −63.6 to −60.0, and is 3.6 m thick.
- There are five openings, 3.0 m wide and 4.2 m high, centred at x −23.35, −14.35, −5.35, 3.65 and 12.65.
- Each infill box runs `x ± 1.5, y 0…4.2, z −63.1…−60.0`.

What I checked:
- **Front, square-on (`out1/f2_culvert_close`):** a clean round-headed blind arch. The 0.5 m reveal reads, and the brick soffit ring catches light.
  - The infill sits flush to the jambs. There are no gaps and no z-fighting.
  - The infill's side and top faces are coplanar with the hole's jambs, but they face away from the opening and are back-face culled, so nothing flickers.
  - The plinth stops exactly at each jamb.
- **Raking views (`out1/f3_culvert_oblique`, `f4_feeder_long`, `out2/f8_feeder_s3_angle`):** all five arches read as a regular blind arcade under the limestone string course. Near the openings the buttress strips start at 5.1 m, so no strip crosses an arch.
  - There is no light leak through the infill.
  - The back face of the infill (z −60.0) lies against the garden flank and cannot be seen.
- **Long view (`out1/f1_feeder_front`):** the wall faces north and is in shade, so the arches read only faintly at range. That matches how the wall should look.
- **In the film:** the culverts are visible only in s2, at a few pixels (`crop_s2_feeder`, 18 s). In s3 the water-stair mass hides the foot of the feeder wall.

Residual polish:
- The infill has no footing, because the plinth stops at the jamb. A blind arch would carry the plinth across the infill face. Add `fwBit.push(box(x - 1.5, 0, -63.22, x + 1.5, 0.6, -63.1))` for each `x` in `ox`.
- The hole's lower edge is at y 0.001, which leaves a 1 mm brick sliver flush with the ground. It is sub-pixel at every film distance, so no action is needed.

Verdict: **N4-5 closed. Correct and clean.**

### Must-fix

**N5-1. The summit planting bed runs through the pavilion's inner chamber. Its kerb shows as a lit brick sill inside the doorway, directly behind the king, for 42–48 s and into s6 until about 50 s.**
- **Evidence:** `shot5/f0072` (44.5 s, `crop_s5_door`), `out1/film_45`, `out2/c3_door_eye`, `out1/d1_pav_door`, `out2/c1_chamber_inside`, and the s6 sheet at 48.25–49.75 s.
- **Cause:** `layout.js bedRects`, summit case:
  - The bed is `out.push([PAVILION.x1 + 3, PAVILION.z0 - 1, t.xe - 1.25, PAVILION.z1 + 1])`, which starts at x 49.0.
  - `buildPavilion` builds the dark chamber from `wx1` (47.5) to `wx1 + 2.4` (49.9) at |z| ≤ 3.
  - So the bed kerb (x 49.0 to about 49.3) and its soil stand inside the room, in front of the dark back wall at x 49.3.
  - The swung leaves reach x ≈ 49.2 and also clip the kerb.
  - The kerb is lit by the low western sun through the door, so it reads as a bright bench inside a dark room.
- **Fix:** `layout.js:63`, change `PAVILION.x1 + 3` to `PAVILION.x1 + 4.5` (bed x0 = 50.5, 0.6 m clear of the chamber's back face).
  - Then check that `planting.js` `keepOut` (`L.PAVILION.x1 + 2`) still keeps trees off the chamber roof. It does: the bed now starts beyond the chamber.
  - Re-render `{"at":45}` to confirm that the doorway shows only the black chamber and the two cedar leaves.

### Polish

**N5-2. The water-stair niches now read as doorways or windows** (18.5–19.7 s in s3; 17–18.5 s in s2).
- `ws-niches` uses `M.gallery`, which renders near-black. The back sits only 2 cm proud of the face, and 0.45 m frames throw a shadow on it.
- The result is seven black rectangles with pilaster jambs and stone sills, which is the vocabulary of an opening, not of a blind niche (`crop_niches_s3`, `out1/n1_ws_niches`).
- **Fix (`architecture.js buildWaterStair`):** give the niche back a shadowed-brick material, not the gallery void. For example, `const nicheM = M.brick.clone(); nicheM.color = new THREE.Color(0x8a7864);` and `mesh(wsNiche, nicheM, …)`.
- Better still, make it a Mesopotamian stepped recess: add a second frame ring 0.2 m proud inside the first, at `cx ± 1.15`, and remove the stone sill `wsStone` under each niche. The sill is what makes it read as a window.

**N5-3. The wet-brick strips are flat terracotta panels** (`crop_chute33`, 33 s).
- **Fix (`water.js buildCascades`):** use a brick-textured material, `wetM = M.brick.clone()` with `color 0x6a5844` and `roughness 0.3`, through the same triplanar mapping. If `M` is not passed in, pass it to `buildCascades`.
- Narrow the strip to `w/2 + 0.1` and start it 0.3 m below `yTop`, so it does not read as a rectangle cut through the coping.

**N5-4. Operator steps: the sawtooth shadow on the north face** (`crop_ops_s3`, 19–23 s).
- The 1/6 risers run along −z on the west side only, so the s3 camera still sees one tall north face carrying the flight's stepped cast shadow.
- **Fix (`people.js makeShaduf`):** turn the flight to rise toward +z (south, away from the camera), or add a 0.3 m return on the north side whose top steps with the treads.
- This is cosmetic; the operators' hands and feet are correct.

**N5-5. The arbour vine stocks rise straight out of the brick paving** (`out1/a2_arbour_base_close`).
- **Fix (`architecture.js buildPavilion`, summit arbour):** add a 0.6 × 0.6 m soil pit, or a raised brick collar 0.12 m high, at each post's outboard side. Use `M.soil` at `yy + 0.01`, offset 0.35 m in z from each post.

**N5-6. Feeder culverts: the plinth should continue across the infill** (§3a). Add `fwBit` boxes at z −63.22…−63.1.

**Note (free views only).** In `out1/n1_ws_niches`, a dashed, one-pixel white horizontal line crosses the first two niches at about 4.3 m. It looks like a thin rope or wire aliasing. It does not appear in any film frame. No action is needed.

### Confirmed clean this pass
- **Door leaves (`out1/d1_pav_door`, `d2_pav_door_obl`):** they pivot on the inner face at z ±1.86, swing 70° into the chamber and stand against the reveals. There is no penetration of the jambs, except the leaf tips clipping the bed kerb (N5-1).
- **Arbour bases:** posts start at `yy + 0.25` on the bases. There are no gaps or float, and the bases sit on the paving (`out1/a2_arbour_base_close`).
- **Moat end:** the banks, the end wall and the ground strip are tight. The coplanar tops at y 0 are at 1.5 km and never seen.
- **s5a → s5 cut:** unchanged from pass 4, with no new intersections.

---

## 4. Top-6 prioritised fixes

**Must-fix**

1. **N5-1, planter through the pavilion chamber.** In `layout.js bedRects` (summit), change `PAVILION.x1 + 3` to `PAVILION.x1 + 4.5`. This clears the lit kerb from the doorway behind the king at 42–50 s and stops the leaf-tip clipping.

**Polish**

2. **N5-2, niches read as doorways.** Change the `ws-niches` material from `M.gallery` to a brick clone `0x8a7864`, and drop the stone sills (`wsStone` under each niche), or add a stepped inner frame.
3. **N5-3, wet strips.** Give them a brick-textured material (`0x6a5844`, roughness 0.3), make them `w/2 + 0.1` wide, and start them 0.3 m below the lip.
4. **N5-4, operator flights.** Turn the risers to climb toward +z, or step the north face, to remove the sawtooth-pedestal read in s3.
5. **N5-5, vine stocks.** Add a soil pit or brick collar beside each summit arbour post.
6. **N5-6, culvert infill footing.** Add a bitumen plinth across each infill (`box(x ± 1.5, 0…0.6, z −63.22…−63.1)`).
