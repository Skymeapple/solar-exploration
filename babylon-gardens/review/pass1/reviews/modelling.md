# Pass 1 review: 3D modelling and spatial integrity
Reviewer role: senior 3D environment artist / technical artist
Material: `hanging_gardens_pass1.mp4`, the 0.5 s stills, the six contact sheets, the code in `src/`, and 12 diagnostic stills I rendered (`review/pass1/work_modelling/01..12_*.jpg`; views in `views.json`. `tools/preview.js` port 8124 was busy, so I ran a copy on port 8177).

## Scores

| Area | Score | One-line verdict |
|---|---|---|
| (a) Geometric integrity | **5 / 10** | Massing is clean, but there are visible defects: a moat plane floats over the Euphrates, the ground pool z-fights, the pavilion sits on and over the parapet, the aqueduct runs into a wall, and figures walk through stairs and waterfalls. |
| (b) Scale & proportion | **7 / 10** | Core dimensions are good and consistent: 1.65 m people, 0.165/0.36–0.40 m stairs, 3 × 3.7 m arches, 5 m tiers, 91 m Etemenanki. Soil depth, prop sizes and some tree reach are off. |
| (c) Spatial logic (water, stairs, paths) | **4 / 10** | The plan is mostly right (river, shadufs, aqueduct, rills, twin cascades, pools, river), but the chain is broken at the summit (no cistern, aqueduct not connected). Water passes through solid parapets, cascades fall over open arches, the ground pool is invisible, and the walks and stair landings are blocked by basins and rills. |
| (d) Modelling detail vs. camera | **5 / 10** | Arcades, stepped merlons, the stair and balustrade, and the shadufs read well. Elsewhere it is box modelling (water stair, aqueduct, houses, palace ranges, pavilion roof). Detail is thinnest exactly where the hero shots look: the cascade heads, shaduf basins and the pavilion. |
| (e) Vegetation placement | **6 / 10** | Species mix, scale ranges and grounding are good. Rows are grid-regular, there are only 3 palm variants, crowns push into the next facade and the pavilion, reeds are buried in the quay, and trees stand on 35 cm of soil. |
| (f) Rig animation | **5.5 / 10** | The shaduf cycle (dip, lift, swing, pour, return) is well timed and the walk has little foot slide. But the operators never touch the rope, the bucket overshoots the upper basin, feet hover up to 9 cm, gardeners bend at the ankles, and egrets teleport. |

Overall: a solid procedural base with correct macro-proportions. Not production-ready: there are two visible critical defects (moat over river, missing summit cistern and connection) and a cluster of major water-logic and collision errors in the three hero close-ups (s3, s4, s5).

---

## Issues (ordered by severity)

### CRITICAL

**C1. The moat water plane hangs 1.2 m above the Euphrates and ends mid-river.** Visible at 9.0–18.5 s (s2 lower-left: a dark wedge across the river, clearest at 11.25 s), as a dark band on the left horizon at 0–5 s, and in still 06.
`water.js buildMoat`: `PlaneGeometry(3200, …).translate(1400, -1.4, …)` covers x = −200…3000, but the river spans x = −232…−82. So a y = −1.4 sheet covers the river from x −200 to −82 and stops with a hard edge 32 m short of the west bank.
*Fix:* start the moat at the east bank: `const x0 = L.RIVER.xEast, x1 = 3000; new THREE.PlaneGeometry(x1 - x0, L.MOAT.z1 - L.MOAT.z0)…translate((x0 + x1) / 2, -1.4, zc)`. Close the moat's river end with a sluice wall `box(L.RIVER.xEast, L.RIVER.level - 2, L.MOAT.z0, L.RIVER.xEast + 3, 0.6, L.MOAT.z1)`, or set the moat water to `L.RIVER.level` so it joins the river.

**C2. The water chain is broken at the top: there is no summit cistern and the aqueduct is not connected.** Visible in s4's end (35–37 s) and s6 (52–56 s); still 02.
- `architecture.js buildWaterStair`: the N–S aqueduct leg `box(28.8, top-1.2, W.z, 31.2, top+0.4, -38)` has its top at 25.3. It runs into the tier-4 north parapet (z −40…−38.8, top 26.15) and ends inside it, 0.85 m below the parapet top, with no opening.
- The summit rill (`water.js`, the `x0 === x1` branch) starts at x 13.3–14.7, z −38, which is 15 m west of the aqueduct's end. Nothing joins them, and there is no cistern anywhere (`grep cistern` finds only comments).
- The aqueduct is a solid brick bar with no channel and no water, and "on arches" is really rectangular piers (still 12 reads as a 24 m colonnade).

*Fix:*
1. Add a cistern on the summit's NE: a bitumen-lined tank `box(14, 25.35, -38.6, 31.2, 25.95, -30)` with a water plane at 25.85 (stillWater).
2. Notch the tier-4 north parapet where the aqueduct crosses (see C3/M1: `arcadeShape` gap list `gaps:[{c:30-((12+52)/2), w:2.6}]` for i = 4, N face).
3. Raise the aqueduct so the channel floor is at ≥ 25.9, or lower the cistern rim. Model the channel as a floor plus two 0.3 m cheek walls with a water strip.
4. Start the summit rill at the cistern's south edge (z −30) and have it leave from the cistern's west wall.
5. Replace the piers with `placeWall(arcadeShape(len, top-1.2, 0, {archW: 4.0, archH: top-3.5, spacing: 6}), 2.2, …)` so it really stands on arches.

### MAJOR

**M1. Water flows through solid parapets, with no spout, notch or weir.** Visible 27.5–31 s and 33.25 s; still 08.
Each tier's rill (`water.js`, `rills.push([t.xw + 0.5, t.y1 + 0.37 …])`) runs west into the 1.15 m parapet (inner face at xw+1.2). The fall (`top = t.y1 + 0.55`, offset x −0.35) appears 35 cm in front of the wall at mid-parapet height, with merlons continuing unbroken above it.
*Fix:*
- In `arcadeShape` add a `notches` option. For each `z` in `L.CASCADE_Z`, cut the parapet from `top` down to `h + 0.45`, 3.4 m wide (the same mechanism as `gap`).
- In `buildGardens`, split the west `merl` segments around z = ±24 the way they are split at the stair.
- Add a projecting stone or bitumen lip `box(t.xw - 0.6, t.y1 + 0.3, z - 1.7, t.xw + 1.2, t.y1 + 0.42, z + 1.7)`.
- In `buildCascades` start the sheet at `top = t.y1 + 0.42`, `x = t.xw - 0.6`.

**M2. Cascades fall in front of open gallery arches.** Visible at 28.25 s (tier 0) and 33.25 s; stills 05, 08, 11.
The arch centres at z = ±24.5 coincide with `CASCADE_Z` on tiers 0, 3 and 4 (`arcadeShape` spacing 7 with `start = -((n-1)*7)/2`). Physically the water would pour into the vault.
*Fix:* add `skipAt: L.CASCADE_Z` to `arcadeShape` (`if (skipAt.some(c => Math.abs(cx - c) < 3.5)) continue;`). This leaves a solid pier behind every fall, which is also the honest place for a bitumen-lined chute. Optionally add a 0.3 m-deep bitumen chute strip on the face, `box(t.xw-0.05, t.y0+0.4, z-1.6, t.xw, t.y1+0.42, z+1.6)` in `M.bitumen`.

**M3. The ground pool and drain at the foot of the cascades are invisible (z-fight).** Visible 27.5–29.5 s (28.25: only two black kerbs on the paving); still 11.
The pool water `boxG(-66, 0.05, …, 0.1)` and drain `boxG(L.RIVER.xEast, 0.05, …, 0.1)` have their top at y 0.10, the same as the promenade top (`main.js` `prom` box 0…0.1). The pool also has rims on only two sides, and the drain dead-ends against the 0.6 m quay kerb.
*Fix:*
- Cut the promenade around z = ±24: build `prom` as three boxes skipping |z ∓ 24| < 3. Sink the pool by setting the water top at −0.05 and adding a floor box at −0.5.
- Make rims on 4 sides from −0.5 to 0.35, and run the drain as a sunk channel (water −0.1).
- At x −85…−82 add an outfall spout `box(-86, -0.3, z-0.5, -82, -0.1, z+0.5)` plus a small fall sheet down to the river (reuse the cascade plane, 2.5 m high).

**M4. The pavilion is built on, and past, the summit's east parapet.** Visible 37.5–49 s: merlons run across the lower third of the glazed panel (47.25 s). Still 03 shows the back wall overhanging tier 3 by 1.5 m.
`buildPavilion`: `px1 = 52 = TIERS[4].xe`. The last column row and its 1.2 m bases stand inside the 1.2 m parapet wall (x 50.8–52). The back wall `box(px1+0.5 … px1+1.5)` (x 52.5–53.5) and the roof edge (to 53.5) float 5 m above tier 3's terrace.
*Fix:* `px0 = 32.5, px1 = 46` (columns every 4.5 m → 32.5, 37, 41.5, 46) and back wall `box(px1+0.5, y, pz0, px1+1.5, y+5.6, pz1)` (x 46.5–47.5, inside the 50.8 parapet face). Then the frieze row of the glazed texture (`M.throne`, lions at the bottom) is no longer hidden behind the parapet. Move the walker start points (`main.js` `royalWalk` etc.: x 34–37) to x ≤ 44 if wanted; they already fit.

**M5. Walks and landings are blocked by water features (paths don't connect).**
- Each tier's facade walk (`paving` box `nx.xw-3 … nx.xw`) is entirely covered at z = ±21.4…26.6 by the landing basin (`water.js`: `x1-3.6 … x1-0.2`) and the falling sheet. The basket porters (`main.js` lines ~210–215, `x = nx.xw - 1.5`) walk straight through the basin and the waterfall. Still 05 (t = 6.8 s, tier-2 porter), and tier-1 porter at z = +24 at t ≈ 49 s.
- The porters also walk through the solid mass of the central stair at z = 0. The stair to the tier above is 4.6 m high at x = nx.xw-1.5, so the figure vanishes inside it: tier-1 porter t ≈ 22.4 s (still 04), tier-2 t ≈ 33.4 s (inside the s4 frame, far), tier-0 t ≈ 44.4 s.
- Summit: the N–S rill (x 13.3–14.7) runs straight across the top landing of the summit stair. Its water top (25.42) is coplanar with the processional pavement top (`main.js` `pv` box, 25.34–25.42), which z-fights where they overlap (x 14–14.7). Visible 49.5–51 s (50.25 s: dark band across the stair head).

*Fix:*
- Add a stone slab bridge on every walk just west of each basin: `box(nx.xw-4.6, t.y1+0.42, z-1.4, nx.xw-3.4, t.y1+0.52, z+1.4)`. Better still, move the walks to `nx.xw-4.6 … nx.xw-1.6` and shorten the basin to `x1-1.9 … x1-0.2` (the fall lands at `xw-1.45`, still inside).
- Re-path porters to avoid the stair. Use paths such as `[[x, y, -40], [x, y, -6.5]]` and `[[x,y,6.5],[x,y,40]]`, or detour around the stair foot at `nx.xw - 13.5`. Use `loop=false` or ping-pong.
- Summit: start the pavement at x = 15.2 and add a slab `box(12.9, 25.42, -3, 15.2, 25.5, 3)` over the rill.

**M6. Shaduf operators never touch the rope, and the bucket misses the upper basin.** Visible 18.5–27.5 s (20.25, 22.25 s): the labourers raise and lower their arms ~2 m from the rope.
- `main.js` places `op` at `(lo.x - 0.9, …, W0.z + 0.55)`. The rope hangs from the beam tip at about `(lo.x + 0.22, lo.z - 0.14)` in the dip pose, about 2.0 m away.
- `life.js makeShaduf` `cfg()` solves pitch from height only. The horizontal reach `La·cos(pitch)` is 2.83 m against a 3.1 m target for the dip, and 4.55 m against a 2.62 m target for the pour. The pour therefore lands about 1.9 m past the basin centre along the swing, about 5 cm outside the south rim (z −63.35 vs rim −63.4).
- One frame post (`P.x - 0.35 = x_k + 2.25`) stands 5 cm beyond the upper platform's edge (x_k + 2.3), with more than half its base hanging over the 2.5 m drop.

*Fix:*
- In `cfg`, solve pitch from horizontal distance: `const dh = Math.hypot(dx, dz); const pitch = -Math.acos(Math.min(1, dh / La)); const tipY = P.y + La * Math.sin(pitch); rope = tipY - (T.y + 0.1);`. Interpolate rope length between A and B, and choose `P.y` so both ropes are 0.8–1.8 m.
- Return `A`'s tip from `makeShaduf`, then place the operator 0.4 m from it on the platform side, facing it. Drive `pull()` so the hands meet the rope at about 1.3 m (shoulder pitch about −1.9…−0.6), and lower the hips (`body.position.y`) on the pull stroke.
- Move the posts to `P.x + 0.35 + 0.15` and `P.x - 0.35 + 0.15`, or set `P.x = mid + 0.5`.
- Rotate the crossbar so it is perpendicular to the mean yaw. Today the bar lies along world x while the beam pitches about an axis about 60–80° off it.

**M7. Terrace soil is 35 cm deep under 10–14 m cedars, pines and palms, and the parapet stands 0.8 m proud of it.** Visible in every terrace shot. The narration (31 s, "beneath the soil…") draws attention to this build-up.
*Fix:* add `L.SOIL = 1.0` and use it for `soil` (`t.y1 + SOIL`), every `t.y1 + 0.35` / `+0.4` in `main.js`, `water.js` and `architecture.js` (rills, walks, stairs `nSteps`, pergolas, people), and raise `PARAPET` to 1.9 so a 0.9 m guard remains. Cheaper alternative: 0.6 m brick tree-pit kerbs around each tree instance (an instanced ring), so trees visibly sit in raised planters.

**M8. Floating and buried props around the water stair and quay.**
- Stage 0 (`buildWaterStair`, k = 0, x −86.3…−81.7) is mostly inside the 3 m quay wall. Its top is exactly at the river level, −2.6, so it is coplanar with the Reflector plane and z-fights. Stage 1's top is −0.1, buried under the y = 0 ground and promenade, so its bitumen tub sits on the paving. Still 01.
  *Fix:* start the stair at `x0 = -90` (in the river, against the quay face). Give stage 0 a top at `level + 0.6`, and run stages from there.
- All five wading birds are inside the quay walls. `main.js waders`: x −86/−88/−85 at z < −112 are inside the `xEast-6…xEast` wall, x −84.5 at z = 160 is inside the 3 m wall, and x −229 is on the west wall's face. They are never seen (still 06).
  *Fix:* x = −89.5…−92 (z < −112), −86 (z > −112), −226 (west).
- Reeds `x = xEast - 4 - R*6` at z < −116 are partly embedded in the 6 m-thick quay wall (their 3.4 m blades poke through its top). *Fix:* `xEast - 6.5 - R*5`.

### MINOR

- **m1. Merlons centred on the outer face line.** `buildGardens` `merl.push([t.xw, …])` overhangs the face by about 0.28 m with nothing beneath. *Fix:* inset all garden segments by `D/2 = 0.6` (`t.xw + 0.6`, `±(t.zh - 0.6)`, `t.xe - 0.6`).
- **m2. 40 cm pocket at every stair head.** The last tread reaches `xw+0.6` at `y1+0.4`. The notch floor (wall top) is at `y1` until the soil starts at `xw+1.25`; visible at 50.25 s and in still 10. Also a 5 cm slot between every parapet's inner face (xw+1.2) and the soil box (xw+1.25). *Fix:* landing `box(t.xw+0.6, t.y1, -4, t.xw+1.25, t.y1+0.4, 4)` in `M.paving`, and soil `x0 = xw + 1.2`.
- **m3. Etemenanki side stairs collapse into two pillars.** `buildZiggurat`: the 30 boxes per side share the same x/z footprint (`x + sx*38 ± 3`, `z + 46.5…49.5`), so they make one 34 m column with 30 coplanar side faces (shimmer at distance). *Fix:* `const xx = x + sx*(44 - 36*t); box(xx-1.6, 0, z+45.5, xx+1.6, 33*(t+1/30), z+51.5)` so they climb along the south face toward the centre.
- **m4. Tier east faces are described as "solid, buttressed" but are flat.** Add pilasters every 4 m like the palace (`walls.push(box(...))` loop); seen in s2/s6 aerials.
- **m5. Crowns push into the next facade and the pavilion.** Figs on tiers 1–2 (R up to 5.25 at `x1 = nx.xw - 3.8`) pass about 1.5 m into the next arcade. Summit cedars at x ≈ 32 (R 5.5) reach the pavilion roof. *Fix:* `x1 = nx.xw - (t.i === 1 || t.i === 2 ? 6 : 3.8)`, and summit `x1 = 28`. Clamp scale by clearance.
- **m6. Promenade palm in the s4 camera's path** (frond sweeps the top-right of frame at 27.75–29.25 s). The palm at x −79, z ≈ −44 to −41 sits beside the camera key `(-79, 6, -47)`. *Fix:* skip promenade palms with |z + 45| < 6, or move key 0 to x −81.
- **m7. Basins on the water stair read as solid black blocks** (s3). They are 0.55 m bitumen tubs on top of the platform, with water 3 cm below the rim and dark. *Fix:* sink the basins 0.4 m into the platform (rim 0.15 above), lighten the water, and add a small spout lip on the downhill side.
- **m8. People rig hover and stiffness.** The walk swings straight legs ±0.5 rad from a fixed hip, so the feet float 1.5–9 cm at full stride (`body.position.y = |cos|*0.03` is inverted). *Fix:* `body.position.y = -0.86*(1 - Math.cos(0.5*Math.sin(phase))) + 0.02*Math.abs(Math.cos(phase))`, and add a shin joint bending about 0.6 rad during swing. Stride/speed are well matched: about 8% foot slide.
  - `tend()` rotates the whole `body` group, legs included, about the feet (`body.rotation.x = 0.55`), so gardeners lean like planks. Rotate a hip pivot (`torso` group at y 0.86) instead.
  - The parasol (`prop.position.z = 0.55`) is fixed to the torso and not in a hand, and its canopy covers the bearer rather than the king (bearer 1.6 m behind). Give it z = 1.1, tilt it 0.25 rad forward, and close the walk gap to 0.8 m.
  - The water jar is 30 × 39 cm, hangs from the elbow, and reads as a ball (still 09). Use r 0.11 and carry it on the shoulder or head.
- **m9. Birds.** Doves orbit at y 33–49 m through the summit cedars (top about 39.6) and cypresses (about 38). *Fix:* `36 → 44` in `path.dove`. Egrets wrap from z 640 to −260 (`% 900`), teleporting about 3–4 birds during the film; use a ping-pong path or respawn out of view. Flap rates are slow: doves 1.4 Hz, swifts 2 Hz. Use ×3.
- **m10. Coracle boatman stands 0.3 m above the hull floor** (`p.g.position.y = -0.35`; the hull floor at that radius is −0.66). Use −0.62.
- **m11. The two terrace arcade corners overlap with coplanar tops.** It is invisible today (same material and triplanar), but it breaks if the materials diverge. Shorten the N/S faces by D at each end.
- **m12. Donkey driver brushes the ground-pool kerbs.** `x = -66` crosses the rims at z ≈ 26.7 and 21.3 at t ≈ 11.5–17 s (off-camera). Use driver x = −67.8.
- **m13. Depth precision.** Near 0.3 / far 30000 gives about 3 cm depth steps at 400 m. In the s2/s6 aerials, 3–5 cm stacks (soil 0.35 / walk 0.36–0.40 / rill 0.42) are at the edge of z-fighting. Use `near = 1.0` for shots s2 and s6, or `logarithmicDepthBuffer: true`.

---

## Where extra modelling detail pays off most (camera-weighted)

1. **Cascade heads and chutes (s4, 10 s on screen):** a notched weir with a stone lip, a bitumen chute on a solid pier, a lipped landing basin with a slab bridge, and a foam ring. This is the most-seen water close-up and today the weakest.
2. **Water stair (s3, 9 s, 6–15 m from camera):**
   - Sunk basins with spouts between stages.
   - A bevelled coping course on each platform.
   - A wooden swivel post with a forked top instead of the two dowels.
   - Rope from the beam tip to the operator's hands, and wet darkening below spills.
   - Stage 0 at the quay foot.
3. **Summit (s5, 10.5 s at eye level):**
   - Pavilion column capitals (palm-leaf or volute), a projecting cornice and a fascia to the roof slab instead of a 0.5 m box.
   - A real cistern with an inflow spout from the aqueduct.
   - A raised planter kerb.
   - The glazed panel's frieze brought into view (M4).
4. **City fabric (s2 and s6, about 20 s combined, half the frame):** the 46 m block grid of identical extruded boxes reads as noise.
   - 3–4 house prototypes (L/U plans with a courtyard void, a roof parapet, a stair-hut, a doorway notch, timber rainspouts), still instanced.
   - Street alignment per block, plus a few larger temples and courtyards.
5. **Aqueduct (s6, s2):** true arches (reuse `arcadeShape`), a visible water channel, and string courses.
6. **Terrace walls:** a 0.3 m plinth and a cornice band under the merlons on each tier, plus drain spouts. Cheap, and it sharpens every wide silhouette.

## Vegetation notes
- Rows are grid-regular: `dz` 6.2 m and the 3-row x-lerp with ±0.7–0.75 jitter read as an orchard grid in the s6 aerials (54–56 s). Use Poisson-disc or blue-noise sampling within the strip, keep rows only on tier 1 (orchard), and cluster species.
- Uniform scale `0.8 + r*0.45` and only 3 palm variants make the tier-3 palm crest a repeated silhouette (28–33 s). Add 2–3 more variants (lean or height), a per-instance random X/Z tilt of ±4°, and age-based frond droop.
- Grounding is good: trunks start at −0.3 and palms are buried 0.1 into the promenade. There is no ground-contact detail: add a dark soil or mulch ring decal under trees and a root flare.
- Herbs at exactly `t.xw + 1.6` every 1.7 m make a hedge-line. Their reach overlaps the 5 cm parapet slot; this is fine.
- Pergola "vines" are shrub crowns on 1.1 m centres, so they read as a hedge on stilts (33.25 s). Use the trailing vine card draped over the rails instead.

## What works
- Correct macro-proportions, consistent across shots:
  - Tiers: 5 × 5 m.
  - Plan: 120 m square.
  - People and arches: 1.65 m figures against 3 × 3.7 m arches and 5.2 m pavilion columns.
  - Stairs: 0.165 m risers on 0.36–0.40 m treads (2R+T ≈ 0.70).
  - Merlons: 0.96 m.
  - Etemenanki: stage heights after the Esagila tablet (91 m base, about 90 m total).
- The arcade extrusion with true round-headed holes, dark gallery cores behind and vault slabs reads convincingly in s4. The stepped-merlon crenellation instancing is efficient and characterful.
- The central monumental stair with sloped balustrades and newels is walkable and well proportioned (still 04, 10).
- Water topology in plan is right: twin cascades line up tier over tier, each fall lands in the basin at the east end of the rill below, and the rills feed west. Once C2/M1/M3 are fixed it will tell the story clearly.
- The shaduf rig is mechanically expressive:
  - Counterweight and beam.
  - A clear five-phase cycle: dip, lift, swing, pour (with spill), return.
  - Periods of 6.5–8 s with per-unit offsets, so there is no synchronised look.
- Walk stride matches speed (about 8% slide). The donkey has a correct lateral-sequence gait, travel direction and a leading driver.
- Instancing discipline: one InstancedMesh per species part, houses and merlons instanced. There is no LOD swapping, so no popping.
- Camera paths do not clip architecture. The eye-height summit shot at y 27.0 (1.65 m above the soil) is correctly placed.
