# Pass 3 review: 3D modelling and spatial integrity
Reviewer role: 3D modelling and technical-art supervisor.
Material: `hanging_gardens_pass3.mp4`, the 0.5 s stills and six contact sheets, the raw shot frames, the diff since pass 2 (`756f84b`, `b90e981`, `11defa6`, `4f955fe`), and 46 diagnostic stills I rendered on port 8263.
- Views: `/tmp/claude-0/s/256094680244/scratchpad/rev3_modelling/views{1,2,3}.json`
- Images: `.../rev3_modelling/out{1,2,3}/`, with montages `m_a1.jpg` … `m_k.jpg` and crops `crop_*.jpg` in the same folder.
- Stills are cited as `out1/name`. Raw frames are cited as `shotN/f####`.

## 1. Scores

| Area | Pass 1 | Pass 2 | Pass 3 | Verdict |
|---|---|---|---|---|
| (a) Geometric integrity | 5 | 7.5 | **8.5** | The two pass-2 end-of-chain defects are gone. The river bucket now hangs 13 cm off the quay face and dips in open water (`m_a1`, t 22–24). The outfall falls from a real cut in the coping (`out1/b1`). What remains is small: the sunk drain's cheeks are coplanar with the promenade top (y 0.10) and its water is buried under the paving box; each foot basin and chute overlaps the jamb and lintel of the gallery opening at z ±24; and the new corner tower is crenellated on only two sides. |
| (b) Scale & proportion | 7 | 8 | **8.5** | The river shaduf is now a believable 3 m frame on the coping with a 3.2 m rope. The chutes are 1.6 m and read as water at s4 range. New issues: the stair operators' 2.1 m mud-brick steps read as statue plinths from the s3 angle (`crop_f23`), and the 0.8 m foam sprite is shared by the 0.3 m cistern spout, where it looks like a cotton ball (`out2/e2`). |
| (c) Spatial logic (water, stairs, paths) | 4 | 7 | **8.5** | The whole loop now closes physically: river → 11 shadufs → head basin → channel on the arcaded feeder wall → cistern → horizontal spout and fall → summit rill under a flush bridge → notched spouts → 1.6 m chutes on piers → foot basins → rills under flush bridges → ground basins → drain → coping cut → outfall into the river. The south flank is closed logically (tower, closing wall, service range, low breastwork), and the donkey halts short of it. Remaining gap: the drain has no visible water, so the last link reads as two black cracks. |
| (d) Modelling detail vs. camera | 5 | 6.5 | **7** | The feeder arcade, open pavilion door with cedar leaves, limestone socle and lintels, blue-glazed royal frames, and flush slab bridges all hold up. The biggest blank surface in the film is still in s3, but it has moved. With the feeder wall arcaded, the north face of the shaduf platforms and workers' flight (a 27 m stepped brick cliff) fills 40–50% of every s3 frame from 18.5 to 27.5 s (`out2/film_20`). The s1 end frames (7.5–9 s) add new blank boxes: the service range and the corner tower. The s6 city is unchanged. |
| (e) Vegetation placement | 6 | 7.5 | **7.5** | Beds, overhang margins and pergola keep-outs are all good, and the pruners now work real shrubs. The cascades on tiers 1–4 vanish behind crowns overhanging the 2 m rill gap from about 30 s on (`out2/film_33`), which undoes much of the chute widening. The promenade frond at the s4 head (27.5–28.3 s, `shot3/f0012`) is unchanged; I now judge it acceptable as foreground framing. |
| (f) Rig animation | 5.5 | 7.5 | **8.5** | The river unit is fixed. Its operator stands on the coping, reaches out and grips the rope at the dip (`m_a1` t 23–24), and the bucket pours into tank 1 (t 21). Stage operators are on steps against the rims. The pruners reach into a shrub (`out2/h5`). Residue: during the swing and pour (about 40% of each cycle) the stage operators stand arms-down on top of their plinths, 1.2–1.5 m from the rope, and look like statues (`crop_f23`, 23 s). The coracle boatman is still sunk (fauna.js:314). |

Overall: every critical and major item from pass 2 has been addressed, and the scene now holds together as a working hydraulic system. The remaining defects are second-order: one buried water plane, a few overlaps, and some blank faces. Most of them sit in s3 and s4, the two shots that tell the water story.

---

## 2. Status of pass-2 findings

| # | Finding | Status | Evidence / note |
|---|---|---|---|
| N1 | River shaduf dips into the quay | **Fixed** | `people.js makeShaduf`: `D = (qx − 3.3, …)` gives a bucket centre at x −85.3, against a quay face at −85, so the bucket clears it by 13 cm. The frame is on the coping (platformY 0.6) and La is 4.2. `m_a1`: the bucket descends past the face at t 22, dips at t 23–24 and pours into tank 1 at t 21. The posts are about 3 m, so the gallows look is gone. |
| N2 | Drain is a raised rail; outfall hidden in the quay | **Mostly fixed** | Quay coping split at z ±21 (`buildWalls` `splitRun`), stone spout, and a chute from the river face with foam (`out1/b1`). The black rail is gone from s4. **New residue (P3-1):** the drain water (yw 0.06) lies 4 cm *under* the promenade top (box 0…0.10, which is not cut), and the cheeks top out at exactly 0.10. The channel therefore reads as two black cracks with paving between them (`out3/n1_drain_close`, `crop_c1`), and the cheek tops are coplanar with the paving. |
| N3 | Chutes too narrow | **Fixed** (legibility now limited by planting) | `CW = 1.6`, notch half-width 1.0, foam NP 90 / 0.8 / 0.45, basins z ±1.5, fall colour 0xc4d0cc. Reads well at 27.5–30 s (`out1/c1`, `out1/c2`). The upper-tier chutes are hidden by crowns after about 30 s (P3-5). |
| N4 | Feeder wall a blank cliff | **Fixed** | `placeWall(arcadeShape(len, cy − 0.3, 0, {archW 4.6, archH 20.5, spacing 7.5}))`, string course and merlons (`out1/d1`). In s3 the arcade sits at the left edge (`out2/film_20`). The blank mass has moved to the shaduf platforms (P3-2). |
| N5 | Pavilion door a brick panel | **Fixed** | Dark reveals, ceiling and back wall at 0x0e0b08, plus cedar leaves at 70° (`out1/g1`, `out2/film_42`). It reads as a doorway into a shaded room. |
| N6 | Cistern outlet through a solid wall; 27 cm bridges | **Fixed** | Horizontal spout with cheeks and a 0.3 m fall into the channel (`out2/e2`, `e3`). Bridges are 9 cm slabs with 5 cm chamfer strips, and the cheeks are at +0.03 (`out2/f2`, `f3`). New nit: the foam puff at the spout is oversized (P3-6). |
| N7 | Operator toes on the rim; dip clips the rim | **Fixed** | The step is now built against the rim and the operator stands on it (`G.sx/sz`). Dip at `lower.z − 0.72`. I saw no clipping (`out1/i1`, `i2`). |
| N8 | Pruners cut at air | **Fixed** | They are re-sited at z −16.0 and 17.5 beside shrubs, and the arms go into foliage (`out2/h5`). |
| N9 | Slits in the pavilion glaze | **Fixed / moot** | The register reads as a palmette band (`out2/film_42`). |
| N10 | City is single boxes | **Not fixed** | s6 52–60 s is unchanged. Low priority; it sits under the end title. |
| m6 | Promenade frond at the s4 head | **Not fixed (accepted)** | Still there at 27.5–28.3 s. It works as a foreground wipe, so I withdraw it. |
| m10 | Coracle boatman sunk 0.35 m | **Not fixed** | `fauna.js:314 p.g.position.set(0.3, -0.35, 0)`. Invisible at s1 range. |
| m13 | Depth precision | **Fixed** | `camera.js`: near = 1.0 in s2, and ramps 0.3 → 1.0 in s6. |

---

## 3. New findings

### Major

**P3-1. The ground drain shows no water, and its cheeks z-fight with the promenade.** Visible in s4 at 27.5–30 s (two black lines from the foot basin to the quay, `shot3/f0012`, `crop_c1`) and in `out3/n1_drain_close`.
- `water.js buildCascades`: `channel(L.RIVER.xEast − 3, z − 0.3, x0 − 0.25, z + 0.3, 0.06, 0.22, 0.04)` puts the water at y 0.06 and the cheek tops at 0.10.
- `main.js` builds `prom` as one `BoxGeometry(22, 0.1, 177)` with its top at 0.10 and no cut. The water plane is therefore inside the paving box, and the cheek tops are coplanar with the paving.

*Fix:*
- In `main.js`, build `prom` as three boxes that skip `|z ∓ 21| < 0.55`. Use z −115 … −21.55, −20.45 … 20.45, and 21.55 … 62, all from x −82 to −60, y 0 to 0.1.
- Add a bitumen trough floor under each cut: `box(-82, -0.3, z - 0.55, -60, -0.28, z + 0.55)`.
- In `water.js`, set the drain to `yw = 0.02` with `top = 0.1` (cheeks flush at 0.12, 2 cm proud, so not coplanar).
- The water then sits 8 cm below the paving and reflects the sky. That is the read we want for the film's last water link.

**P3-2. The north face of the shaduf platforms is now the largest blank surface in the film.** It covers 40–50% of the frame for the whole of s3, 18.5–27.5 s (`shot2/f0024`, `f0150`, `out2/film_20`).
- In `buildWaterStair`, the workers' flight is 15 boxes per stage from y 0 to the stage height at z −75.3 … −71, plus a 0.9 m kerb. Its north face is a sheer sawtooth of brick up to 27 m with no articulation.

*Fix (`architecture.js buildWaterStair`, inside the `for k = 2..stages` loop):*
- Buttress strips at each platform centre: `fl.push(box(x - 0.35, 0, W.z - 5.8, x + 0.35, ya + 0.9, W.z - 5.55))`, with `x = W.x0 + k * W.dx`.
- A limestone socle under the whole run, collected into a `stone` array drawn with `M.limestone`: `box(xa, 0.3, W.z - 5.65, xb, 1.3, W.z - 5.55)`.
- A bitumen footing band from 0 to 0.55 at z −5.6, as on the tiers.
- For stages k ≥ 5 (height > 11 m), add one blind arched niche per platform with `placeWall(arcadeShape(W.dx, ya, 0, {archW: 2.2, archH: Math.min(ya - 2, 7), spacing: W.dx}), 0.35, x - W.dx/2, 0, W.z - 5.55, 0, -1)`. Set it back 0.35 m so it shades.
- This gives the s3 left half the same rhythm as the arcaded feeder wall beside it.

**P3-3. The foot basins and chutes collide with the gallery openings at z ±24 on every tier.** Visible at 27.5–30 s (`crop_c1`: the chute's left edge crosses the limestone lintel, and the basin rim butts the jamb).
- `arcadeShape(..., spacing: 12, avoid: CASCADE_Z, avoidR: 2.6)` keeps the arch centred at ±24, only 3 m from the chute.
- The arch spans 22.5–25.5, the outer jamb reaches 22.05, and the lintel (+0.3) reaches 21.75.
- The chute spans 20.2–21.8, so it is 5 cm into the lintel. The basin rim reaches 22.75, so it is 0.25 m into the door opening.

*Fix:* in `arcadeShape`, push openings away from avoided points instead of keeping them in place.
- Replace the avoid test with `let c = cx; for (const a of avoid) if (Math.abs(c - a) < avoidR) c = a + Math.sign(c - a || 1) * avoidR;`, then use `c`.
- Call it with `avoidR: 3.9`. The arch moves to ±24.9, the jamb to 22.95 and the lintel to 22.65.
- In `water.js`, narrow the basins to `z ± 1.3` (rim at 22.55).
- Check that the shifted centres still clear the buttress-strip filter, which reads `frames`, so it adapts automatically.

### Minor

**P3-4. The new corner tower and the service range are crenellated on only some faces, and both are blank boxes in the s1 end frames (7.5–9 s, `crop_s1`, `out3/j5`).**
- `buildWalls` pushes merlons only on the tower's west (x = xE+0.5) and north (z 60.2) edges. The south (z 68) and east faces, which s1 sees, are flat-topped.
- *Fix:* add `merl.push([L.RIVER.xEast + 0.5, 68, L.RIVER.xEast + 9, 68, 14], [L.RIVER.xEast + 9, 60.2, L.RIVER.xEast + 9, 68, 14])`.
- Service range (`buildPalace`): add a merlon run on the west end, `merl.push([-70, 64, -70, 92, h0])`.
- Add 3 m buttress strips on its west face (`for z = 65.5; z < 92; z += 3.5`: `box(-70.25, 0, z - 0.3, -70, h, z + 0.3)`).
- Add the same 0.55 m bitumen and limestone socle used on the tiers, so it reads as palace masonry, not a placeholder.

**P3-5. The crowns close over the cascades on tiers 1–4 from about 30 s.** By 31–37.5 s only the tier-0 chutes are visible (`out2/film_33`, the s4 sheet). The beds stop at |z| 20/22, and crown overhang `ov[2]` lets the canopies meet over the rill.
- *Fix (`planting.js fillBed`):* after the keep-out test, add `if (!palm && L.CASCADE_Z.some((c) => Math.abs(z - c) < rc + 1.6)) continue;`. Palms keep `Math.abs(z - c) < 2.2`.
- This opens a 3–4 m slot over each rill and chute, so the water reads as a white line down the whole hillside as the camera rises in s4.

**P3-6. The foam sprite is sized for the 1.6 m chutes but is also used on the 0.3 m cistern spout and the 0.55 m outfall** (`out2/e2`, `e3`: a 1 m white puff).
- *Fix (`water.js`):* make the size per point. Either add a `size` attribute with a small `onBeforeCompile` patch, or split into two `Points` objects. Use `size = 0.8 * Math.min(1, w / 1.6)` and `NP = Math.round(90 * w / 1.6)`.

**P3-7. The stage operators stand idle on 2.1 m plinths through the swing and pour** (`crop_f23`, 23 s).
- From the s3 camera (NW) only the tall west face of each mud-brick step is visible. The treads at z −2.45 … −1.75 are hidden behind it, so each man reads as a statue on a pedestal.
- *Fix (`people.js makeShaduf`):*
  - Add a tread on the camera side: `[[-0.92, -0.6, STEP_H * 2 / 3]]`, or turn the three treads to run in x.
  - In `operateShaduf`, while `swing > 0.2` and the rope is out of reach, give the operator a half-turn toward the beam with one hand raised (steadying/pointing), instead of the neutral arms-down pose.

**P3-8. The moat water is saturated blue against the silty brown river** (`out2/k2`). Not on camera in any shot, so it is cosmetic only.
- *Fix:* give the moat the river material's `waterColor`, `(0.37, 0.41, 0.31) × 0.62`.

**P3-9. A diagonal sky seam appears in free preview views** (`out1/k1`, top right). It does not appear in film frames, so it is probably the per-shot environment dome. Noted for tooling only.

---

## 4. Top-6 prioritised fixes

1. **Make the drain water visible and remove the coplanar cheeks** (P3-1).
   - `main.js`: split `prom` into three boxes around `|z ∓ 21| < 0.55`.
   - `water.js`: drain `channel(..., 0.02, 0.22, 0.10)`.
   - This completes the water story at the s4 opening (27.5–30 s).
2. **Articulate the north face of the shaduf platforms** (P3-2).
   - `buildWaterStair`: buttress strip per platform at z −5.8 … −5.55, limestone socle 0.3–1.3, bitumen footing, and blind arched niches 0.35 m deep on stages ≥ 5.
   - This is 40–50% of every s3 frame.
3. **Clear the gallery openings from the chutes and basins** (P3-3).
   - `arcadeShape`: push avoided openings to `avoidR = 3.9` instead of keeping them at ±24.
   - `water.js`: basins `z ± 1.3`.
4. **Open the crowns over the cascades** (P3-5).
   - `planting.js fillBed`: reject non-palm trees within `rc + 1.6` of `CASCADE_Z`, and palms within 2.2.
   - This keeps the 1.6 m chutes visible on all tiers through 30–37.5 s.
5. **Finish the south-closure massing for s1** (P3-4).
   - Corner tower merlons on the south and east faces.
   - Service range: west merlons, buttress strips every 3.5 m, bitumen and limestone socle.
6. **Fix the operator plinth read and the foam scale** (P3-7, P3-6).
   - Add a camera-side tread to the mud-brick steps, and give the operator a steadying pose while the beam swings.
   - Make the foam sprite size and count proportional to chute width.
   - Cheap extra: sit the coracle boatman at y −0.05 (`fauna.js:314`).
