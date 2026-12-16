# structure review — round r2

Scope: the r2 packs for all eight films (stills sheets plus close stills), each scene's "r2 changes" notes checked against its source, and my r1 report. Most r1 placement faults are really fixed: the causeway, the queens' pyramids, the cistern, the Nike, the 06 ruin, the 07 bundles and the 04 roofs. What remains is mostly **sculpted forms that read as primitives** (blocks, skittles, pillars, sticks), plus two places where the notes claim more than the code builds.

## 01 Great Pyramid — score 6/10
**r1 status:** causeway FIXED (about 12 segments that follow the ground, continuous in shot02_0221). Queens' pyramids FIXED (y −52/−110/−168, separate in shot 4). Ropes through hips FIXED (grips on the hand sockets). Sledge in frame FIXED.
- [major] **Shot 3, all stills: the granite colossus reads as a robot made of boxes.**
  - What is wrong: the torso is one tapered box (`_hexa(...,3.66,5.32,(0.31,0.5),(0.34,0.8))`) and the arms are rectangular slabs. The shoulders (y ±0.8 plus a 0.27 ellipsoid) span 2.14 m on a 5.76 m figure, a ratio of 0.37.
  - Why: legs from sole to hip are only 2.1 m, about 0.40 of the figure height. The Old Kingdom grid puts the hip near half height and the shoulders near 0.30. This is the hero object of the shot.
  - FIX:
    - In `build_statue`, lengthen the leg tubes to hip z ≈ 3.55 and move the kilt and torso up to match.
    - Cut the shoulder half-width to 0.68.
    - Replace the torso box with a lofted section (pectorals, waist taper to 0.6 of shoulder width).
    - Build the arms as `W._tube` with a 0.16→0.12 taper, fused to the flanks.
- [major] **Shot 4: the quarrymen raise empty hands.**
  - What is wrong: the notes say "quarrymen with mauls raised", but `Quarryman%d` is only `pose='raised'` with no prop. The instances also get a random yaw, so they do not face the blocks.
  - FIX: `W.hold()` a dolerite pounder or wooden maul in the raised hand before `bake_person`. Set yaw = atan2 toward the nearest `QCut` block.
- [minor] **Shot 3: the time-caller crowds the statue's striding foot.**
  - What is wrong: `tc.location = (1.55, 0.5, 1.3)` puts him 0.08 m from the left foot's toe (x 1.47, y 0.09–0.45), so he reads as standing inside the stride.
  - FIX: move him to (1.65, 0.62) and face him toward the crew.
- [minor] **The lashing band round the legs passes through the front leg.**
  - Why: the ring centre is 0.2, radius 0.62 at sled z 2.05, but the left-leg surface there reaches x ≈ 0.95.
  - FIX: set the ring centre x to 0.35 and radius x to 0.7.

## 02 Hanging Gardens — score 7/10
**r1 status:** plumb shaduf ropes FIXED (the counter-rotating `Tip` empty works, and ropes are vertical in shot02_0155). Cistern and tower clash FIXED (cistern y −107..−93 clears both towers). Shrine merlons FIXED (all four sides, shot 6).
- [major] **Shots 2 and 4: the shaduf operators do not touch their ropes.** This contradicts the notes ("under the bucket end, both arms raised on the rope").
  - River shadufs: the pivot is at `RIVER_WALL_X−3.6` with L = 3.2 toward −X, so the rope hangs at about x−6.6, beyond the ledge. The `ShadufMan` stands at x−4.55, y+0.8, so his hands are about 2 m from the rope (still 0155: he reaches up at empty air).
  - Relays: `RelayManA` and `RelayManB` stand at yr+1.05 while the rope is at y = yr, so the hands are about 0.85 m off.
  - FIX:
    - River shadufs: a man cannot stand over the water, so reverse the arrangement. He pulls down on the pole's long arm near the ledge edge: put the hand socket on the pole at 0.4·L with a Child-Of to `Piv`.
    - Relays: set y = yr ± 0.25 and x at the tip, and drive the hand height from the tip empty's z.
- [minor] **Shot 5: in the foreground, the tree crowns read as faceted low-poly shells, and the fig leaf cards read as 0.3–0.4 m flat triangles** (right edge of 0020).
  - FIX: cull leaf cards within 4 m of the shot-5 camera path, or give fig cards a lobed alpha mask and limit them to the 20 cm spec.
- [minor] **Shot 4, still 0199: the relay-A pole tip shows no rope or bucket.** It is probably hidden behind the stair post, but then the lift into the landing basin cannot be read. FIX: rotate relay A 15° about z, toward the camera side.

## 03 Statue of Zeus — score 6/10
**r1 status:** floating wreath FIXED (parented under `build_nike`). Nike as a stick figure FIXED: it is a real figure, and her feet sit at z 0.414 = palm centre 0.398 + 0.016 thickness. Footstool lions PARTLY fixed. Beard seam FIXED as far as the preview shows.
- [major] **Shots 4 and 7: the gold relief figures on the base are twelve identical bottle-shaped skittles in a row.**
  - Why: Pausanias (5.11.8) describes a narrative relief on the base (Helios, Zeus, Hera, Hephaistos, the birth of Aphrodite…), not repeated pegs.
  - FIX: reuse the `plane_relief` height-field method from film 04 for a 3–4 figure composition per panel, in gold on the dark ground, mirrored and varied.
- [major] **Shot 5, still 0132: the himation over the knees forms a flat horizontal shelf with a straight front edge, then drops as a cylindrical curtain.** It reads as a table, not cloth over thighs.
  - FIX: in the lap loft, add a z-sag between the knees (−0.03K at the midline) and let the front edge follow the knee spheres. Add 3–4 catenary folds that run from knee to knee.
- [major] **Shots 4 and 5, still 0022: the footstool lions are still crumpled blobs.**
  - Why: `remesh_smooth(ob, 0.022, 5, 0.5)` merges the mane locks, forepaws and muzzle into one lump, and the legs do not read.
  - FIX: keep the paws and muzzle out of the remesh (join them after), lower the smoothing to 2 iterations, and enlarge the forepaw ellipsoids by 1.5×.
- [minor] **Shot 7, still 0199: the torso reads inflated, a barrel chest with a soft belly, and the left upper arm is a thick stump.**
  - Why: the voxel remesh plus 14 smoothing passes rounds off the muscle masses.
  - FIX: smooth the torso 6–8 passes, and taper the upper arm from 0.06K to 0.045K at the elbow.

## 04 Temple of Artemis — score 8/10
**r1 status:** altar-court roof voids FIXED (solid wedges, shots 3 and 7). Corner capitals FIXED in the source (a crossed capital); this is not legible at preview size. Front bays FIXED (9.64/8.07/7.17/5.94, the same 1.62 grading as the brief, summing to 52.0 m).
- The new fused drum and pedestal reliefs (shot 4) are the best sculpture in the set: they are grounded with no gap, the figures overlap, and they hold up at 0.15 m depth.
- [minor] **The roof is a zero-thickness tile sheet.**
  - What is wrong: `roof_piece` has `RoofUnder` 0.3 m below, so the long edges of the hypaethral opening are knife-edged sheets. In the closing crane (shot07_0018) the opening reads as a pale inset panel, not a void.
  - FIX: close the opening's edges with a 0.6 m fascia (sima strip) between the tiles and `RoofUnder`.
- [minor] **Shot 3, still 0020: the altar-court colonnade posts are very slender** (about 1:14) for a stone Ionic stoa. FIX: thicken them to about 1:9.

## 05 Mausoleum — score 7/10
**r1 status:** trees on roofs FIXED (the 10.5 m house exclusion is in the code, and no crowns sit on roofs in shot 2). Quadriga clump FIXED (spacing ±0.85/±2.5 m, nothing rears).
- [major] **Shot 6, still 0199: the quadriga horses read as chess knights on posts.**
  - What is wrong: `horse_statue` legs are straight chains of four tubes (radii 0.12→0.065) with no knee, fetlock or hoof modelling. The hind legs barely angle, and all four horses have the same stance.
  - Why: this is the silhouette hero, and a silhouette exposes leg anatomy completely.
  - FIX:
    - Add a carpal (knee) bulge of r 0.08 at z 0.55 on the forelegs.
    - Add a hock angle on the hind legs: move the joint to (−0.9, y, 0.5) with the cannon raked forward.
    - Add a pastern and hoof (r 0.075, flattened).
    - Use `step` and `head_up` variants per horse, and give one horse a raised foreleg (`pose=1`).
- [minor] **Shot 4: the portrait statues are columnar and armless-looking, with arms pinned to the sides of cylinder bodies.**
  - FIX: give the `chest`/`down` types a contrapposto hip shift of 0.04 and let the mantle fold over the bent arm, so the arms separate from the body silhouette.
- [minor] **Shot 3, still 0177: on the middle podium ledge, the warrior statues' spears stick out at varied angles and cross their neighbours.**
  - FIX: hold the spears vertical (rot 0 ± 3°) in `hold(...)`.

## 06 Colossus of Rhodes — score 7/10
**r1 status:** ruin intersecting the krepis FIXED (thighs at `local_dir(0,13)`, clear in shot07_0096). Raft-like trireme FIXED (the bulwark and outrigger boxes are present). Pedestal docstring FIXED (it now says 15 m, matching `PED_H`). Hand on the fillet FIXED (the hand is clear above the brow in shot 5).
- [minor] **Shot 5: the neck is a narrow column, about 0.5 of the head width, under massive deltoids.** It is a structural proportion fault at 85 mm. FIX: widen the neck tube radius by about 25% and run the trapezius higher onto it.
- [minor] **Shot 1, still 0096: the trihemiolia's oars render as one dark flat plate at the waterline.**
  - Why: `make_boat`'s oars start at depth·0.35, inside the new bulwark box, so they do not come out of the outrigger.
  - FIX: start the oars at the outrigger (y = beam·0.47 + 0.4, z = top + 0.05), and give them about 8° of individual stagger.
- [minor] **Coda: the leg stumps on the pedestal read as a bundle of thin pipes.** That is acceptable as armature, but the knee-height break Strabo describes is not readable. FIX: close the outer bronze shell up to about 60% of the stump height.

## 07 Lighthouse of Alexandria — score 7/10
**r1 status:** bundles through heads FIXED (`hold(pose='shoulder')`, clear in shot04_0243). Acroteria coplanar FIXED (inset ±12.5 and 5 cm taller). Stiff donkeys FIXED (`walk_quadruped` four-beat walk).
- [minor] **Shot 3, still 0108: the corner Tritons are small hook-shaped figures, about 2 m.** They read as ornaments, not conch-blowing Tritons, on a terrace over 30 m wide. FIX: scale them to about 4 m and model a torso, arm and conch instead of the curled tail alone.
- [minor] **Shot 4: the lead rope runs to the donkey's neck rather than its halter.** FIX: put the Stretch-To target at the noseband empty: muzzle local (+0.32, 0, −0.05).

## 08 Walls of Babylon / Ishtar Gate — score 7/10
**r1 status:** relief as a cut-out plate FIXED (the brick joints now run through the mušḫuššu, shot 5). Glassy passage jambs PARTLY fixed (the right jamb in shot06_0108 still shows a sheet sheen). Rear rows cut by the front gate FIXED (registers clear in shot 4).
- [major] **Shot 5: the mušḫuššu is a stick creature.**
  - What is wrong: in `DRAGON_SPEC`, the body radius is 0.10 on a body about 1.7 m long (about 1:8), and the legs taper to 0.04. The lion forelegs read as greyhound sticks.
  - Why: on the Berlin panels the body is deep and scaly, the forelegs are muscular feline legs with paws, and the eagle legs have a heavy shank.
  - FIX: raise the body radii to 0.13–0.15 and the neck to 0.09. Make the near foreleg 0.09→0.06 with a paw ellipsoid of (0.07, 0.04). Thicken the hind shank to 0.05.
- [minor] **Shot 3: the striding lions stand well proud and cast a deep gap shadow,** whereas the gate's dragons are now only 1.6 cm deep. FIX: apply the same depth (`moulded_relief` depth ≈ 0.06) to the lion template so the two relief types match.

## Cross-cutting issues (toolkit level)
- **Hero sculpture is built from rigid primitives.** This covers the statue in 01, the horse legs in 05, the base relief and lions in 03, and the mušḫuššu in 08. Film 04's `plane_relief` height-field method and 06's displaced head show the toolkit can do better. Make them shared helpers (`W.relief_panel`, `W.quadruped_statue` with knee and hock joints) and retire `skeleton_statue` for anything closer than 30 m.
- **The notes claim more than the code builds** (01 mauls, 02 operators on ropes). Add a build-time assert that each `hold`/operator hand socket lies within 0.1 m of its target prop or rope.
- **Smoothing that is too strong** (remesh plus 14 passes in 03) erases the forms the r2 work added. Cap smoothing at about 6 passes and join crisp details after the remesh.
