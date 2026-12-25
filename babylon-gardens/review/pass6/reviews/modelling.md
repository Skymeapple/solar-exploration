# Pass 6 review: 3D modelling and spatial integrity
Reviewer role: senior environment and modelling supervisor.

Material I used:
- `review/pass6/hanging_gardens_pass6.mp4`, the seven contact sheets, and the raw 1920x804 frames (`pass6/shot0..6`).
- The pass-6 diff: `88cbbfa` (summit east bed moved out of the chamber) and `7eb663f` (brick niche backs, culvert-infill footing, narrower and lighter wet strips).
- 25 diagnostic stills at 1920x804, rendered on port 8263.

Where the files are (all under `/tmp/claude-0/s/256094680244/scratchpad/rev6_modelling/`):
- Views: `views1.json`
- Stills: `out1/*.jpg`
- Crops and the montage: `crop_*.jpg`, `m_film.jpg`

How I cite things:
- Stills are cited as `out1/name`.
- Raw frames are cited as `shotN/f####`. Frame k of shot i is at t = t0 − 0.5 + k/24.

## 1. Scores

| Area | P1 | P2 | P3 | P4 | P5 | **P6** | Verdict |
|---|---|---|---|---|---|---|---|
| (a) Geometric integrity | 5 | 7.5 | 8.5 | 9 | 9 | **9.5** | **Fixed:** N5-1. The doorway behind the king is now a clean dark chamber with no lit kerb (`shot5/f0084`, `crop_door45`, `out1/c3_door_eye`), and the door-leaf tips no longer clip anything. I found no new intersections, floating objects or z-fighting in any of the 25 stills or the raw frames I sampled. |
| (b) Scale & proportion | 7 | 8 | 8.5 | 9 | 9 | **9** | Nothing is out of scale. The stepped merlons on the 2 m quay breastwork are full-size (1.0 m) and a little heavy for so low a wall (`crop_breast_merl`). That is acceptable. |
| (c) Spatial / structural logic | 4 | 7 | 8.5 | 9 | 9 | **9** | **Fixed:** the niches now read as blind niches, the infill has a footing, and the bed is out of the roofed room. The south flank closure (corner tower, closing wall, a 4 m alley, the service range) is coherent in plan (`out1/sf1`, `sf2`, `sf3`). **New finding (older than this pass, first flagged now):** the summit pavilion roof spans 24 m across its west front with no support. All six columns stand on the z = ±12 rows, and the palm-log rafters run 26.4 m in one piece (N6-1). This is plainly visible at 49.8–53 s. |
| (d) Modelling detail vs. camera | 5 | 6.5 | 7 | 8 | 8.5 | **8.5** | **Improved:** the niches (`out1/n2_niche_close`) now have brick backs in the frame's shadow and read correctly. **Remaining:** the wet strips are still a flat, untextured colour, and the lighter tone `0x726250` now reads as a pale salmon plaster panel rather than wet brick (`crop_chute_s4`, 34 s; `out1/w1_wet_chute_t1`) (N6-2). The service range's west face is a blank, smooth mud panel 28 m wide behind the breastwork in s1, 6–9 s (`crop_s1_south`) (N6-3). |
| (e) Vegetation placement | 6 | 7.5 | 7.5 | 8 | 8.5 | **8.5** | Unchanged. The vine stocks are darker now, but they still come straight out of the paving with no pit or collar (`out1/a2_arbour_base_close`, `crop_vinestock`). No crown clips the pavilion roof. The cypress pair at x 29.6 clears the eave (x 31.4). |
| (f) Rig animation | 5.5 | 7.5 | 8.5 | 9 | 9 | **9** | Unchanged and deferred. The north face of each operator stage still carries the sawtooth shadow in s3 (`crop_s3_20`, at 20 s; `out1/o1_ops_steps`). |

**MUST-FIX: N6-1 (pavilion front clear span).** Everything else is polish.

---

## 2. Status of pass-5 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| N5-1 | Summit bed ran through the pavilion chamber; lit kerb in the doorway | **Fixed** | `layout.js bedRects`: the bed now starts at `PAVILION.x1 + 4.5`, and the planting keep-out matches. The doorway is uniformly dark at 42–50 s (`shot5/f0084`, `crop_door45`, `out1/c3_door_eye`). The leaves stand free inside the chamber. |
| N5-2 | Water-stair niches read as doorways | **Fixed** | `ws-niches` now uses `M.brick`. The backs show brick in shadow and the lintel soffit catches a little warm light, so they read as recessed panels (`out1/n1_ws_niches`, `n2_niche_close`). Their courses do not line up with the wall's courses (triplanar offset), but that is sub-pixel at film range. |
| N5-3 | Wet strips are flat terracotta panels | **Partly fixed** | The strip is narrower (`w/2 + 0.1`), starts 0.3 m below the lip, and is lighter (`0x726250`, roughness 0.4). It is still an untextured `MeshStandardMaterial`, so it now reads as a pale salmon render patch, and it is not darker than the dry brick around it (`crop_chute_s4`, 34 s). See N6-2. |
| N5-4 | Operator stage: sawtooth shadow on the north face | **Not fixed (deferred)** | Same as pass 5 (`crop_s3_20`, 19–23 s). |
| N5-5 | Vine stocks rise straight out of the paving | **Not fixed** | The colour changed only. There is still no pit or collar (`crop_vinestock`). The camera sees the stocks in s5 at 42–48 s, at about 20 px wide near the frame edges. |
| N5-6 | Culvert infill had no footing | **Fixed** | `fwBit` now has a box at `z −63.22…−63.1` on each infill. It reads as a continuous bitumen band stepping 0.5 m back into each arch (`out1/f2_culvert_close`, `f3_culvert_oblique`). |

---

## 3. New findings

### N6-1. MUST-FIX: the summit pavilion roof spans 24 m with no support
- **Geometry (`architecture.js buildPavilion`, lines ~176–183):** columns stand only at `x ∈ {px0, mid, px1}` × `z ∈ {pz0, pz1}` = ±12. The girders (`beams` boxes) run along x on those two rows. The palm-log rafters are single cylinders `pz1 − pz0 + 2.4 = 26.4 m` long, laid across z.
- **The result:** a reed-and-clay roof 15 × 26.6 m whose west front spans 24 m between corner posts. Palm logs span about 4–5 m. Even Neo-Babylonian cedar girders top out at about 8–10 m.
- **Where it shows:**
  - In s6, from 49.8 s to about 53 s: the pull-back over the arbour shows the roof as a long, thin, flat slab on three posts per side (`out1/film_50`, `crop_pav_span50`; s6 sheet at 50.25–51.75 s).
  - At 52–53 s the bare front edge is still readable (`m_film` lower right).
  - In s5 (42–48 s) the front edge is out of frame, so the error belongs to s6 only.
- **Fix:**
  - Add two columns at `z = ±6` on the front row (`x = px0`) and two on the middle row (`x = (px0 + px1) / 2`). Use the same `CylinderGeometry(0.22, 0.26, ph)` plus bases.
  - Add cedar girders along z on those two rows: `box(x − 0.25, y + ph + 0.25, pz0 − 0.9, x + 0.25, y + ph + 0.65, pz1 + 0.9)`. The bays then become 6 / 12 / 6 m. A 12 m central cedar bay is at the generous end but acceptable for a royal kiosk.
  - Turn the rafters to run along x (`rotateZ(π/2)`, length `px1 − px0 + 2`, spaced 0.9 m in z). Each rafter then spans only 6.75 m between girder rows and the back wall.
- **Framing check (s5):** I projected the s5 key at t 45 (pos 15.35, 26.6, −0.85; fov 20.5).
  - The new front columns at `(32.5, ±6)` fall about 0.6–0.7 of the half-frame out from centre.
  - The mid columns at `(39.25, ±6)` fall at about 0.45–0.5.
  - Both pairs stand outboard of the arbour's last posts (about 0.4–0.47) and clear of the royal walk (|z| < 2.5). They will frame the door as a second, deeper colonnade behind the arbour.
  - Render `film_45` and `film_50` after the change to confirm.
  - Fallback if the director rejects the mid pair: put the front-row columns at `z ±4`. Each one then hides almost exactly behind an arbour end post from the s5 lens. Keep a single deep girder on the middle row.

### N6-2. The wet strips read as pale plaster, not wet brick (polish)
- **Where it shows:** s4, 31–37 s (`crop_chute_s4`, 34 s) and `out1/w1_wet_chute_t1`.
- **Fix (`water.js buildCascades`):**
  - Pass `M` in and use `M.brick.clone()`, keeping its triplanar map.
  - Set `color 0x8a7a68` (a multiplier on the brick map, about 55–60 % of dry-brick albedo) and `roughness 0.25`.
  - That gives darker wet brick with its joints still visible. The flat `0x726250` cannot read as brick at any value.

### N6-3. The service range's west face is a blank 28 m slab (polish)
- **Where it shows:** s1, 5–9 s, right of the corner tower (`s1_f200`, `crop_s1_south`) and `out1/sf1_south_flank`.
- `M.mud` with 0.25 m pilasters at a 3.5 m pitch reads as a smooth pale plaster sheet.
- **Fix (`architecture.js` service range, `x === -70` branch):**
  - Add a top band of mud-brick toothing: a `box(x − 0.45, h − 1.2, z0, x, h − 0.9, z1)` course.
  - Add two or three small high slit windows (`M.gallery`, 0.5 × 1.2 m, at y 6–7).
  - Or simply apply `M.brick` with a darker tint to the lower 1.3 m socle.
- This is cosmetic. Plain walls are historically correct, but the scale is lost.

### N6-4. Vine stocks (carried over from N5-5, polish)
- **Fix (`architecture.js buildPavilion`, summit arbour):** add a 0.6 × 0.6 m `M.soil` pit at `yy + 0.01` with a brick kerb 0.08 m high, centred on each stock root.

### N6-5. Operator stage sawtooth (carried over from N5-4, deferred polish)
- **Fix (`people.js makeShaduf`):** if this is ever reopened, turn the flight to climb toward +z, or add a stepped 0.3 m north return.

### Confirmed clean this pass
- **Feeder wall:** five blind arches, each with a set-back footing, the string course and the buttress strips. No strip crosses an arch (`out1/f3_culvert_oblique`).
- **South flank closure:**
  - The corner tower (x −81.5…−73, z 60.2…68) does not touch the service range (x ≥ −70.35).
  - The closing wall (z 60.2–62) and the service range (z 64) leave a clean 2 m slot. A 4 m alley runs east of the tier-0 face.
  - The breastwork merlons sit on the coping with no float (`out1/sf2_alley`, `sf3_corner_close`, `crop_breast_merl`).
- **Arbour post bases, door leaves and threshold** (`out1/a2`, `c3`): tight to their surfaces.
- **s2 wide shots (`out1/film_17`) and s6 final:** the moat ends are capped, and there is no streak or stray plane.

---

## 4. Top-6 prioritised fixes

**Must-fix**

1. **N6-1, pavilion clear span.** In `buildPavilion`:
   - Add columns plus bases at `(px0, ±6)` and `((px0 + px1) / 2, ±6)`.
   - Add cedar girders along z on those rows.
   - Turn the palm-log rafters to run along x (about 6.75 m spans).
   - Re-render `film_45` and `film_50` to confirm the s5 framing.

**Polish**

2. **N6-2, wet strips.** Use a brick-textured clone, `M.brick.clone()` with `color 0x8a7a68` and `roughness 0.25`. Pass `M` into `buildCascades`.
3. **N6-4 (N5-5), vine stocks.** Add a soil pit with a 0.08 m brick kerb at each summit arbour stock.
4. **N6-3, service range west face.** Add a top toothing course, plus slit windows or a brick socle, to break the 28 m blank panel seen in s1.
5. **N6-5 (N5-4), operator stage.** Add a stepped north return, or reverse the flight. This item is deferred.
6. **Niche course alignment (very minor).** Offset the `ws-niches` triplanar UV by the 0.45 m frame depth so the back's courses line up with the wall's. This shows only in close views and not in the film.
