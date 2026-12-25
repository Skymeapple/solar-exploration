# Pass 2 review: 3D modelling and spatial integrity
Reviewer role: senior 3D environment artist / technical artist.
Material: `hanging_gardens_pass2.mp4`, the 0.5 s stills, the six contact sheets, the raw shot frames, the code in `src/`, and 45 diagnostic stills I rendered on port 8163. The views are in `/tmp/claude-0/s/256094680244/scratchpad/rev2_modelling/views{1,2,3}.json` and the images in `.../rev2_modelling/out{1,2,3}/`. Still names are cited as `out2/a_...`.

## 1. Scores

| Area | Pass 1 | Pass 2 | Verdict |
|---|---|---|---|
| (a) Geometric integrity | 5 | **7.5** | All five pass-1 defects the camera could see are gone: the moat over the river, the pavilion on the parapet, the aqueduct running into a wall, the invisible ground pool, and figures walking through stairs and falls. What remains are defects at the two ends of the water chain. The river shaduf's bucket dips into the 3 m quay masonry, and the outfall fall is buried inside the same quay wall. |
| (b) Scale & proportion | 7 | **8** | The soil is now 0.55 m of raised planter over a 0.4 m walk with a 1.1 m guard, the pavilion is inset, and the bucket reach is correct. New proportion issues: the river shaduf has 5.4 m gallows posts and a 4.8 m rope, the chutes are only 0.8 m wide (they read as threads at s4 distances), and the feeder wall is a 56 × 27 m blank cliff. |
| (c) Spatial logic (water, stairs, paths) | 4 | **7** | The chain now reads end to end: river → 11-stage shaduf stair → head basin → feeder channel → summit cistern → summit rill → notched spouts → foot basins → rills → ground basins. It breaks at the very bottom (the bucket goes into brick, and the drain dead-ends against the quay coping) and at the cistern outlet (water leaves through a solid wall). Walks are bridged and porters are re-pathed. The bridges stand 27 cm proud of the walks, and one sits on the royal route at the summit stair head. |
| (d) Modelling detail vs. camera | 5 | **6.5** | Big gains: the rebated gallery openings, buttress strips and bitumen plinth hold up in s4. The brick-rimmed shaduf tanks, the workers' stair and the shaduf frames read well in s3. Weak where the camera dwells: the 27 m blank feeder wall fills a third of s3; the pavilion "doorway" in s5 (10.5 s on axis) is a brick-textured panel, not an opening; the ground drain is a black rail across the s4 opening frames; the city blocks are still boxes in s6. |
| (e) Vegetation placement | 6 | **7.5** | Poisson-style beds with keep-outs, crown-overhang margins, raised planters, varied palms, vine cards on the parapets, and pergola keep-outs. No crown clips the pavilion roof any more (`out1/L_pavilion_top`). The summit reads as a dark uniform forest from above, mostly a lighting issue the lead is handling. One residual: a promenade palm frond at the s4 head (27.5–28.2 s). |
| (f) Rig animation | 5.5 | **7.5** | The operators on stages 1–10 now hold the rope at the dip and haul hand over hand (`out3/q_op3_dip`, `out3/r_op3_haul`). The legs are IK with planted feet (`out1/U_woman_feet`), gardeners bend at the hip, the parasol is over the king, the jar is on the head, egrets never wrap and doves fly clear of the tree tops. The river unit is broken (the bucket is inside the quay), and the "prune" gardener cuts at empty air. |

Overall: the pass-1 critical and major list is essentially closed. The scene is now spatially coherent and would survive a technical-art review except at the river end of the water system, which is the first thing s3 shows.

---

## 2. Status of pass-1 findings

| # | Finding | Status | Evidence / note |
|---|---|---|---|
| C1 | Moat plane over the Euphrates | **Fixed** | `water.js buildMoat` now starts at `RIVER.xEast`, with a sluice block in `main.js`. There is no wedge in s2 (`out2/l_s2_aerial_wall`). |
| C2 | No cistern; aqueduct unconnected | **Fixed** (detail left) | Head basin → bitumen channel on the feeder-wall crown → right-angle turn over the tier-4 parapet (merlons split) → 12 × 10.5 m raised cistern → outlet → N–S rill at x 14 → both cascades (`out1/F_cistern`, `out1/E_head_channel`). The outlet is a stone post, not a spout; see N5. The feeder is a solid wall, not arches; see N4. |
| M1 | Water through solid parapets | **Fixed** | `notchGaps` cuts a 1.2 m notch at each `CASCADE_Z`, the merlons are split, and there is a stone lip with cheeks (`water.js`, the `stone.push` at the spout). |
| M2 | Falls in front of open arches | **Fixed** | `arcadeShape(... avoid: CASCADE_Z, avoidR: 2.6)`. Each chute falls on a solid pier between buttress strips (`out2/g_ground_chute`). |
| M3 | Ground pool invisible; drain dead-ends | **Partly fixed** | The raised stone basin is now visible. The drain is a raised black channel 0.47 m tall on the paving, and it still dead-ends against the 0.6 m quay coping. The outfall chute is generated *inside* the quay wall (x −82.45…−83.35 against a wall at x −85…−82), so it is never seen (`out1/J_outfall_river`, `out2/k_drain_top`). See N2. |
| M4 | Pavilion on/over the east parapet | **Fixed** | `PAVILION` x 32.5–46, back wall at x 46.5–47.5 (`out1/L_pavilion_top`). |
| M5 | Walks blocked; porters through stairs and falls; summit z-fight | **Fixed** (minor residue) | Slab bridges are in place, and porters are kept between the stair and the basins with ping-pong paths (`out2/j_porter_walk`). The `pv` pavement was removed. Residue: the bridges are 27 cm steps (N6). |
| M6 | Operators don't touch the rope; bucket misses the basin; post overhang | **Fixed for stages 1–10, regressed for the river unit** | `makeShaduf` now solves pitch from horizontal distance, the operator grips the rope, the crossbar lies across the mean yaw, and the pour lands 8 cm inside the east rim. The river unit dips into masonry (N1). |
| M7 | 35 cm soil | **Fixed** | Raised kerbed planters, soil top at y1 + 0.95, walk at y1 + 0.4, parapet at y1 + 1.5. |
| M8 | Stage 0 in the quay; waders inside walls; reeds in the quay | **Waders and reeds fixed; stage 0 replaced but the same class of error recurs** | Stage 0 is gone (basins[0] is the river), but its bucket now goes into the quay (N1). The waders are 2.2 m off the quay face, and the reeds are at x −89…−92 (`out1/Q_waders_quay`). |
| m1 | Merlons on the face line | **Fixed** | Merlons are centred on the 0.7 m parapet (`t.xw + PT/2`). |
| m2 | Stair-head pocket and soil slot | **Fixed** | The last tread runs to `t.xw + PT`, flush with the paving. |
| m3 | Etemenanki side stairs as pillars | **Fixed** | Nested flights rising to the centre (`out1/R_etemenanki`). |
| m4 | Flat tier faces | **Fixed** | Buttress strips every 3 m (west) and 3.5 m (flanks), with rebated frames. |
| m5 | Crowns into facades and the pavilion | **Fixed** | `fillBed` overhang margins and pavilion/pergola keep-outs. |
| m6 | Promenade palm in the s4 camera path | **Partly fixed** | A frond still sweeps the right edge at 27.5–28.2 s (`shot3/f0012`). |
| m7 | Basins read as black blocks | **Fixed** | Brick rims, a bitumen lip, and water 10 cm below the rim. |
| m8 | Hover, plank-lean gardeners, parasol, jar | **Fixed** | IK legs, `upper.rotation` hip pivot, `parasolAhead`, jar on the head. |
| m9 | Doves in trees; egret wrap; slow flaps | **Fixed** | Doves at y 38.5–47.5, egrets linear in t, flap 30 rad/s. |
| m10 | Coracle boatman 0.3 m high | **Not fixed** | `fauna.js:291` still has `p.g.position.set(0.3, -0.35, 0)`. Invisible at s1 distances, so low priority. |
| m11 | Coplanar arcade corners | **Not checked / moot** | Same material; invisible. |
| m12 | Donkey driver brushes the pool kerbs | **Fixed** | The driver starts at z 28.4 and heads south, away from the z = 21 drain. |
| m13 | Depth precision (near 0.3 / far 30000) | **Not fixed** | `main.js` still has `PerspectiveCamera(35, …, 0.3, 30000)`. Rill water sits 2–5 cm over the paving; that is about 1 depth step at 300 m in s2. I saw no shimmer in the 960 px frames, but it is a latent risk. |

---

## 3. New findings

### Critical

**N1. The river shaduf dips into the quay wall, not the river.** It is seen in s3 at the bottom right (18.5–27.5 s) and in `out1/A`, `out2/a`, and `out3/u_river_op_close`: the rope ends in the paving next to the operator.
- `people.js makeShaduf`, river branch: `westX = upper.x − 2.3 = −81.7`, so the dip point is `D.x = westX − 0.5 = −82.2`.
- `architecture.js buildWalls` builds the quay as `box(xEast − 3, level − 2, WALL_N.z, xEast, 0.6, 2400)`, which is solid from x −85 to −82 up to y 0.6.
- The bucket therefore descends 3.2 m through brick, 2.8 m short of open water. The operator stands at x −81.45 on a 0.3 m plinth, beside a coping 0.3 m higher, hauling a rope that disappears into the coping.
- With that geometry the river unit also gets 5.4 m posts and a 4.8 m rope: a gallows, not a shaduf.

*Fix (`people.js makeShaduf`, river branch only, plus `main.js`):* stand the river unit on the quay coping and dip over its face.
- `stand = new V3(L.RIVER.xEast − 1.6, 0.6, lower.z − 1.55)` (x −83.6, on the coping)
- `P = new V3(L.RIVER.xEast − 1.0, 0, lower.z − 2.3)`
- `D = new V3(L.RIVER.xEast − 3.7, L.RIVER.level − 0.05, stand.z)` (0.7 m clear of the quay face)
- `La = 4.2`
- Pour point `U.x = upper.x − 1.2` instead of `+1.45` (dh ≈ 3.5 m < La). This keeps the pour in platform 1's tank.
- Pass `platformY = 0.6` for k = 0 in `main.js` so the posts stand on the coping. The rope becomes about 3.3 m and the posts about 3 m.
- Optionally add a bitumen-lined dipping notch in the coping: split the quay box at z −66.2 ± 0.8 down to y 0.1.

### Major

**N2. The ground drain and outfall: a raised black rail that dead-ends, and an outfall hidden inside the quay.** Seen in s4 at 27.5–29.5 s (the black bar crossing the promenade in `shot3/f0012` and `f0024`), and in `out1/I`, `out1/J` and `out2/k`.
- `water.js buildCascades`: `channel(L.RIVER.xEast + 0.2, …, 0.32)` gives a 0.44 m kerb of `0x2a221c` on a 0.1 m promenade.
- `chute(L.RIVER.xEast − 0.2, 0.28, L.RIVER.level, z, 0.55)` puts the fall at x −82.45…−83.35, inside the quay.

*Fix:*
1. Sink the drain: `channel(L.RIVER.xEast − 3, z − 0.3, x0 − 0.25, z + 0.3, 0.06)`, and in `channel()` add an option so ground channels' edges run `yw − 0.35 … 0.10` (flush with the promenade top).
2. In `buildWalls`, split the quay box at each `CASCADE_Z` (gap z ± 0.45 from y 0.0 to 0.6). Put a stone spout across the cut: `box(L.RIVER.xEast − 3.6, −0.05, z − 0.45, L.RIVER.xEast, 0.02, z + 0.45)`.
3. Start the fall at the river face: `chute(L.RIVER.xEast − 2.8, 0.04, L.RIVER.level, z, 0.55)`. The chute's −0.25 offset puts the sheet at x −85.05 and lands it at −85.95.

**N3. The chutes are too narrow to tell the water story in s4.** The cascade shot (27.5–37.5 s) is the film's water close-up. With `CW = 0.8` a chute is 2–3 px wide at 25–40 m (`shot3/f0024`, `f0100`), and from 30 s on the water is effectively invisible.

*Fix:*
- `water.js`: `CW = 1.6`, and the spout lip/cheeks at `z ± 0.95` (the cheeks at `z ± 0.8…0.95`).
- `architecture.js notchGaps`: half-width 0.6 → 1.0. In `planting.js` the vine skip around `CASCADE_Z` goes 2.5 → 3.0.
- Foam: `NP 36 → 90`, `size 0.45 → 0.8`, `opacity 0.3 → 0.45`.
- Basin: widen to `z ± 1.5`.
- Brighten `fallMat.color` to `0xc4d0cc`.

**N4. The feeder wall is a 56 m × 27 m blank cliff.** It fills the left 25–30% of every s3 frame (`shot2/f0084`, `out2/n_s3_mid`) and is the biggest mass in the s2 aerial (`out2/l`). `buildWaterStair` builds it as a solid `box(head.x − 2.3, 0, −63.6, C.x0 + 4.4, cy − 0.3, −60)` with 0.25 m strips. Pass 1 asked for arches.

*Fix:*
- Since `arcadeShape` and `placeWall` live in the same file, use: `fw.push(placeWall(arcadeShape(C.x0 + 4.4 − (head.x − 2.3), cy − 0.3, 0, { archW: 4.4, archH: 15.5, spacing: 7.5 }), 3.6, (head.x − 2.3 + C.x0 + 4.4) / 2, 0, −63.6, 0, −1))`.
- Add a 0.5 m string course at `cy − 1.0` (`box(…, cy − 1.0, −63.85, …, cy − 0.6, −63.6)`).
- Add a stepped merlon run along the crown with `crenellations(…, M.brick, 0.6)`.
- Behind the arches the garden flank shows through, which also explains the structure.

**N5. The pavilion doorway, the focal point of s5, reads as a bricked-up panel.** It is dead centre of frame for 10.5 s (37.5–48 s; `out3/t_pav_door`). `buildPavilion` builds `dark.push(box(wx0 + 0.3, …, wx1 + 3, …))` in `M.gallery`, which is a brick texture.

*Fix:*
- Use `new THREE.MeshStandardMaterial({ color: 0x0e0b08, roughness: 1 })` for `pav-door`, and extend the box to `wx1 + 6` so it reads as a deep room.
- Add two cedar door leaves swung open at 70°, each `box(0, 0, 0, 0.08, 3.3, 1.75)` in `M.cedar`, hinged at z ±1.9, x = wx0 + 0.3.
- Also lower `glz` so the lion register sits above the paving line: it is currently cut at about 0.6 m.

**N6. The cistern outlet passes through a solid wall, and the bridges stand 27 cm proud.**
- `water.js`, the summit block, builds the "spout" as a vertical stone post `boxG(outlet.x − 0.2, yw4 + 0.1, …, outlet.x + 0.1, cistern.y − 0.05, …)`, so there is no opening (`out2/m_cistern_outlet`).
  *Fix:* use a horizontal spout `boxG(C.x0 − 0.7, cistern.y − 0.22, z − 0.2, C.x0 + 0.1, cistern.y − 0.1, z + 0.2)` plus `chute(C.x0 − 0.45, cistern.y − 0.15, yw4, z, 0.35)`.
- The summit stair-head bridge (`yw4 + 0.22`, which is 25.67 against a 25.40 walk) is a pale step across the royal route (`out2/i`). The terrace bridges are the same at `yw + 0.22`.
  *Fix:* lower the channel cheeks on bridged runs to `yw + 0.03` and set the bridge tops to `t.y1 + WK + 0.06`, with 0.1 m chamfer boxes either side.

### Minor
- **N7.** The shaduf operator's stance (`stand.z = lower.z − 1.44` → −66.04) is 0.19 m from the north rim's outer face (−65.85). The toes touch the rim at the dip. Use `lower.z − 1.6`. The dip point `lower.z − 0.84` clips the inner rim by about 1 cm (bucket r 0.17); use `lower.z − 0.75`.
- **N8.** The gardeners with the `prune` activity (`gardenerSpots` [2,−14] and [0,12]) reach at 1.5 m height into empty air. The nearest crown is at least 1 m behind the kerb (`out1/O_gardener`). Either face them toward the walk-edge hedge/myrtle clumps (`x1 − 0.55`) and drop the target to 0.9 m, or place a pomegranate standard at `nx.xw − 3.6` beside each pruner.
- **N9.** The vertical pale slits in the glazed lintel of the pavilion door (visible at 37.75–48 s) are probably the palmette motif. Check that they are not gaps between the `glz` boxes; if they are, extend the top glaze box by 0.02.
- **N10.** The far city is still single extruded boxes in a 46 m grid with no street alignment. It fills half of s6 (54–60 s) under the end title. This is out of the camera-critical path now that the end-frame pitch is being fixed, but 3–4 house prototypes would still help (pass-1 note 4).

---

## 4. Top-6 prioritised fixes

1. **Rebuild the river shaduf on the quay coping** (N1). `people.js makeShaduf` river branch: `stand = (xEast − 1.6, 0.6, …)`, `P.x = xEast − 1.0`, `D.x = xEast − 3.7`, `La = 4.2`, `U.x = upper.x − 1.2`. In `main.js` pass `platformY = 0.6` for k = 0. This removes the only visible "bucket into brick" in the film (s3 bottom right) and the 5.4 m gallows.
2. **Make the outfall real** (N2). Sink the ground drain flush (`yw = 0.06`, cheeks topping out at 0.10), cut the quay coping at z = ±21 in `buildWalls`, and start the fall at the river face with `chute(L.RIVER.xEast − 2.8, 0.04, L.RIVER.level, z, 0.55)`. This removes the black rails from the s4 opening frames and closes the water loop.
3. **Widen the chutes to 1.6 m and strengthen the foam** (N3). `CW = 1.6`, notch half-width 1.0, foam `NP 90 / size 0.8 / opacity 0.45`, basins `z ± 1.5`. This makes the s4 water legible.
4. **Arcade the feeder wall** (N4). Use `placeWall(arcadeShape(len, cy − 0.3, 0, {archW 4.4, archH 15.5, spacing 7.5}), 3.6, …, −63.6, 0, −1)`, a string course at `cy − 1.0`, and crenellation. This turns the s3 left-third cliff into an aqueduct.
5. **Open the pavilion doorway** (N5). Use a near-black `pav-door` material (0x0e0b08) and a 6 m-deep box, add open cedar leaves, and raise the lion register. This is the focal point of s5.
6. **Fix the cistern outlet and flush the bridges** (N6). Use a horizontal spout with a small fall, channel cheeks at `yw + 0.03` on bridged runs, and bridge tops at `y1 + WK + 0.06`. Also, cheaply, set the camera near plane to 1.0 for s2 and s6 (m13).
