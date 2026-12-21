# structure review: round r1

Scope: all eight films. For film 03 the pack in reviews/r1/03 was empty, so I used the fallback sheet and stills in /tmp/claude-0/s/435046331946/scratchpad/r03final4/. I checked dimensions in each scene file against its research brief, and the core dimensions hold in every film: Khufu 230.33 × 146.6 m, Artemision stylobate and 17.65 m columns, Etemenanki stage list, Ishtar Gate 14/25 m, Zeus about 12.4 m under a ceiling at about 14.9 m. The faults are local: intersections, things floating or sunk, and props that are not attached to the hands holding them.

## 01 Great Pyramid: score 6/10
- **[major] shot 2 (harbour), stills 0020 and 0221: the causeway disappears into the plateau.**
  - What is wrong: it reads as a white wedge stub that ends in a slanted cut in mid-desert.
  - Why: in `segment_wall`, point c1 = (480, −18, −12) puts the causeway top at −6 m at x = 480. `height_fn` there is about 0, because the escarpment drop only starts near x ≈ 550. So roughly 250 m of causeway is buried, but Khufu's causeway ran on a raised embankment all the way to the mortuary temple.
  - FIX: set the c1 z to `height_fn(480, −18) + 1`. Add a point at the escarpment lip (about x = 560, z ≈ 0), then descend to c2. Better still, build the causeway from about 8 segments with z = `height_fn(x, y) + 1.5`.
- **[major] shot 4 (orbit), stills 0020 and 0221: the queens' pyramids G1a–c touch or overlap.**
  - Why: the code places centres at y = −55, −103 and −150 with bases 49, 47 and 46. Queen0 and Queen1 meet exactly at y = −79.5, and Queen1 and Queen2 overlap by 0.5 m. In the stills they merge into one mass. The real G1a–c stand separately in a N–S row with gaps of several metres between them.
  - FIX: use y = (−50, −110, −168). Check each `QueenChapel` box still clears the next base.
- **[major] shot 3 (haulers): the hauling ropes pass straight through the haulers' hips.**
  - Why: the `Rope%d` tubes run at lateral ±0.5 to ±0.9 and z 0.5 to 1.0. That is exactly the haulers' offset of ±0.9 × `Vector((-head.y, head.x, 0))`. Nobody grips the rope, and the rope runs past the front man into empty air (it ends at 14.45 m; the last row is at 12.75 m).
  - FIX: put the haulers at side ±1.15. Run the rope at about 0.95 m, the hand height of a leaning hauler, and end it at the front man. Give the haulers a forward lean and arms forward instead of `arm_deg = 8` swing.
- **[minor] shot 3: the sledge and casing block never appear in frame.**
  - Why: the 60 mm frame covers only about 13 m, and the sledge is about 4 m behind the first rope pair. The shot shows a rope crew with nothing to pull.
  - FIX: aim at `sl_start + head*2`, or shorten `off` to `head*(2.5 + row*1.1)` so the sledge sits in the left third of the frame.

## 02 Hanging Gardens: score 7/10
- **[major] shots 2 and 3 (quay), still 0199: the shaduf ropes do not hang plumb.**
  - Why: `ShadufRope%d` and `ShadufBucket%d` are parented rigidly to the rotating pivot `ShadufPiv`. As the pole swings ±16°, the rope tilts with it, which is visible in shot02_0199.
  - FIX: parent the rope and bucket to an empty at the pole tip. Give that empty a driver of rotation_y = −pivot rotation_y, so the rope stays vertical.
- **[minor] quay: the cistern box intersects a river-wall tower.**
  - Why: the cistern spans y −104 to −80 at x `RIVER_WALL_X − 1.9..0`. The tower at y = −90 spans y −92.2 to −87.8 and x −2.2 to 0, so the two overlap.
  - FIX: move the cistern to y −112 to −94, or skip the tower at k = 57.
- **[minor] the top shrine of Etemenanki has merlons on one face only.**
  - Why: there is a single `W.merlons('ZigTopM', … 'X' …)` call at zy − 10.1. In shot 6 (rack) the shrine reads as a bare blue box.
  - FIX: add the other three sides.

## 03 Statue of Zeus: score 6/10
- **[blocker] shot 6 (detail): the Nike's gold wreath floats in front of Zeus's chest, about 0.7 m from her hands.**
  - Why: `Nike_wreath` is placed at the world offset U(0.36, −0.29, 0.43) + (0.15, 0.55, 1.25). That offset is not rotated by the Nike's 25° turn. Her offering hand is at about local (0.55, 0, 1.55), which is how `hand` is computed for the taenia.
  - FIX: set `wr.location = hand`, or parent the wreath to `nk` at local (0.49, −0.24, 1.55).
- **[major] shot 6: the Nike reads as a thin white stick figure, with her wing fans hanging apart from her back.**
  - Why: in `figure()`, the wing root is at −0.07·s and feathers fan out up to 0.8·s, while the skeleton radii at s = 1.18 are very thin. Her feet also hover about 0.12 m above the palm: the palm centre is at z 0.398·K and is 0.016·K thick, but the Nike's z is 0.43·K.
  - FIX: set the Nike's z to U(…, 0.414). Move the wing roots onto the shoulder blades (−0.12·s) and shorten `L_` to 0.6·s. Thicken the torso radii, or add the robe lathe in `mat2` gold so her body has mass.
- **[major] shot 5 (reveal), still 0037: the footstool lions are shapeless gold blobs.**
  - Why: `lion(..., couchant=True)` at small s with subdiv 1 collapses the legs and head. Pausanias names gold lions as a defining feature of the footstool.
  - FIX: raise subdiv to 2, enlarge the head and mane radii (index 3 to 0.22) and the paw lengths. Scale s so each lion is at least 1.2 m long.
- **[minor] shot 6: the beard is a separate gold ellipsoid cluster sitting proud of an ivory face, with a visible seam.** This is a known weakness.
  - FIX: sink the beard ellipsoids 30% into the jaw, and blend the material at the jawline.

## 04 Temple of Artemis: score 7/10
- **[major] shot 3 (altar), still 0108: the altar-court roofs leave black voids at the wing ends and corners.**
  - Why: `AltarRoof` and `AltarRoofE` are zero-thickness single quads. The N/S wings rise toward the court, and the E wing slopes the other way. Nothing closes the corner where they meet, and the gable ends are open.
  - FIX: give the roof planes a Solidify modifier (0.25 m). Add triangular end gables, and a hip piece where the wings meet at (ax1, ±18.6).
- **[minor] shot 5: the corner capitals are not canted (known).**
  - Why: every capital is a normal two-faced capital rotated per row, so at the corners the volute bolsters clash and read as side faces.
  - FIX: at the four corners, swap in a variant with a 45° corner volute.
- **[minor] the front intercolumniations depart from the brief.**
  - Why: `FRONT_Y` gives bays of 9.6, 7.8, 6.9 and 6.5 m, against the brief's ≈ 8.6, 7.2, 6.4 and 5.3 m. The grading is flatter than the brief's and the corner bays are too wide.
  - FIX: re-derive the bays from the brief's ratios, scaled to the 52 m axis.

## 05 Mausoleum: score 7/10
- **[major] shot 2 (crane), still 0018: low-poly tree crowns sit on house roofs with no trunks.** The trunks are buried inside the house boxes.
  - FIX: in the tree scatter's mask, reject points inside house footprints plus a 1.5 m margin. Alternatively, snap tree z to the ground and cull any crown that intersects a house bounding box.
- **[minor] shot 6 (quadriga): the four horses crowd together and the two figures are almost hidden.**
  - Why: `QY` spacing is 1.32 m for horses at scale 1.5, and the outer horses rear (pitch −0.28). The heads overlap in silhouette and the group reads as a clump. A chariot group needs about 1.6 m between yoke horses.
  - FIX: set QY = (−2.5, −0.85, 0.85, 2.5). Lift the figures by 0.15 m, or reduce the horse scale to 1.35 so the figures read.
- **[minor] shot 1: harbour ships read as hull slivers and lone sails at 1 km.** At this distance that is acceptable.

## 06 Colossus of Rhodes: score 7/10
- **[major] shot 7 (coda): the fallen body intersects the pedestal krepis and plinth.**
  - Why: in `make_ruin`, MB puts the knee break at `local_dir(0, 9.0)` with z ZS + 1.6. But the plinth's half-width is 9.0 m, the steps reach 10.4 m, and the steps rise to about ZS + 1.7. The thighs, about 1.7 m in radius at that scale, are therefore embedded in the base, which still 0060 shows.
  - FIX: use `local_dir(0, 13.0)` and z = ZS + thigh radius (about 1.5). Keep the torso roll as it is.
- **[minor] shot 1: the trireme hull reads as a flat raft.** The freeboard is about 1:32 of the hull length, and no wale or outrigger shows.
  - FIX: in `make_ship`, raise the gunwale (`top = depth*0.45` → 0.7) and add an outrigger box along each side.
- **[minor] the code is inconsistent about the pedestal height.** The `make_pedestal` docstring and the header say 12 m, but `PED_H = 15`. Align them so the documentation matches what is built.
- **[minor] shot 5: the shading hand reads as resting on the crown fillet.** In 3D the two do not touch, but the hand silhouette overlaps the rays.
  - FIX: drop the hand 0.02 figure-units, toward the brow.

## 07 Lighthouse of Alexandria: score 7/10
- **[major] shot 4 (ramp): the keepers' firewood bundles pass through their heads.**
  - Why: `KeeperLoad` tubes sit at z 1.50 to 1.57 and x 0.13 for figures that are 1.62 to 1.74 m tall. Shoulder height is about 0.82·H, roughly 1.38 m, so the logs float at ear height and clip the skull, which still 0108 shows.
  - FIX: set z = 0.83·height + 0.05 and x = 0.17, reading `height` from the figure. Rotate the bundle slightly forward.
- **[minor] shot 3: the Acroterion boxes share their outer faces with `T1Parapet`.**
  - Why: both end at x, y = 13.8, so the coplanar faces can z-fight under a grazing sun.
  - FIX: inset the acroteria to ±12.5 with size 2.3, or extend them 0.05 m beyond the parapet.
- **[minor] shot 4: the donkeys' legs look stiff and splay on the slope.** Walk is linear in z, so the hooves are not placed per step. Acceptable at this distance.

## 08 Walls of Babylon / Ishtar Gate: score 7/10
- **[major] shot 5 (glaze macro): the mušḫuššu relief reads as a cut-out plate standing proud of the wall.**
  - Why: the figure has its own brick pattern, which does not continue the wall's courses, and it casts a uniform dark outline shadow. On the gate the reliefs were moulded on the same bricks as the wall, so the joints run straight through the figure, and the relief is only a few centimetres deep.
  - FIX: drive the relief's brick-joint texture from world-space coordinates shared with the wall material. Reduce the relief depth to about 0.06 m and bevel the outline.
- **[minor] shot 6 (through arch), still 0096: the passage jamb faces read as glassy panels, and the passage looks open to the sky.** Mostly this is a light issue, but it makes the wall read as missing.
  - FIX: roughen the passage-wall glaze to 0.4, or use unglazed brick inside the passage.
- **[minor] shot 4: from this angle the rear gate's top relief rows are cut at their midline by the front gate's top.** The two faces read as one wall with half-animals.
  - FIX: add the front gate's centre merlons, or shift the rear gate's relief rows up by about 1 m so they clear the front gate's silhouette.

## Cross-cutting issues (toolkit level, affect several films)
- **Held props are placed by absolute offsets, not attached to hands.** This causes the floating or clipping wreath (03), logs (07), ropes (01) and spears held at the side (08). Add a `W.hand_socket(person, side)` empty to `make_person`, at the wrist joint and following the walk animation, and parent every carried prop to it.
- **Rigidly parented hanging elements do not stay vertical** (shaduf ropes in 02, potentially the bucket chain). Add a toolkit helper `W.plumb(obj)` that adds a counter-rotation driver.
- **Scatter functions do not know about buildings** (trees on roofs in 05). Give `W.scatter` an optional `exclude_bboxes` list built from the building collections.
- **Zero-thickness quads are used for roofs and panels** (04 altar roofs, sails in several films). Apply Solidify by default in `quad_mesh` and `obj_from_mesh` for architectural parts.
- **Placements are hand-tuned against pedestals and platforms** (06 ruin, 01 queens' pyramids). A cheap automated overlap check in the build step would catch these before render: bounding-box intersection between named hero objects, warning above a threshold.
