# structure review — round r3

**Method.** I looked at all eight r3 contact sheets, and opened the full-size stills (with 3× crops) wherever geometry mattered: 01 s3/s4, 02 s2/s4/s5, 03 s4/s5/s6, 04 s3/s7, 05 s3/s4/s6, 06 s1/s5/s7, 07 s1/s3/s4, 08 s3/s5/s6. I checked every r2 item against both the stills and the scene source, and did not rely on the notes alone. Dimensions quoted below come from the code (`build_statue`, the quarry block grid, `horse_statue`, the Zeus sandal and toe block, and the Babylon `arched_block` and door code). Real progress since r2: the colossus in 01 is replaced by a sound seated king, the shaduf operators in 02 now hold their ropes, the neck and oars in 06 are fixed, the Tritons in 07 are rebuilt, the Processional-Way lions in 08 are reliefs, and the stoa posts and roof fascia in 04 are fixed. What remains is mostly at the scale of the hero sculpture (feet, laps, manes, horse heads, dragon legs), plus one new staging fault in 01.

## 01 Great Pyramid — score 7/10
r2 status: colossus proportions FIXED (replaced by a seated 2.75 m king with a lofted torso and tube arms; reads correctly in s3). Quarrymen holding tools FIXED in code, but see the new major below. Time-caller FIXED, at (1.7, 0.45) on the deck. Lashing band FIXED: centre x 0.12, radius 0.76 × 0.53, which clears the shins at x ≤ 0.86.
- [major] **Shot 4, still 0020: the floor quarrymen are buried to the chest.**
  - What is wrong: `QCut` blocks are 1.1 m high on a 2.3 × 1.7 grid, which leaves channels only 0.4 m wide. The men stand at (bx+1.1, by+0.8), at the channel crossings. Only heads, raised arms and mallets clear the blocks, so the foreground reads as a field of mallets sprouting from the stone. This is the opening frame of the shot.
  - FIX:
    - Make the half-cut blocks genuinely half-cut: height 0.55, z = −QSTEP·3 + 0.275.
    - Widen the grid pitch to 2.6 × 2.0, so the channels are 0.7 m wide.
    - Place the men at (bx+1.3, by+1.0).
    - Alternatively, stand a third of them on the block tops: z = −QSTEP·3 + 0.55, offset 0.5 m from the block centre.
- [minor] **The seated king does not touch his throne back (not legible in s3, but wrong).**
  - What is wrong: the torso loft is centred at x 0.0 with a 0.15 half-depth, so the back is at x −0.15. The back slab's front face is at x −0.43, which leaves 0.28 m of air behind the king. Khafre-type statues are carved against the back pillar.
  - FIX: shift the torso, belt and head groups by −0.2 in x (thighs stay; lengthen them by 0.2 at the hip end), or move the back slab front to x −0.2.
- [minor] **Plinth lashing runs through the throne.** The rope at `sx = −0.3`, z 0.82 runs inside the throne block (x −0.57…0.27). FIX: move it to sx = 0.45, in front of the throne, over the feet.

## 02 Hanging Gardens — score 7/10
r2 status: operators on the ropes FIXED (0155: river men under the long arm with their hands on the grip ropes; 0199: relay men on their ropes, and relay A's rope and bucket are now visible). Faceted foreground crowns and fig cards PARTLY. Relay A not reading FIXED.
- [major] **Shot 5, all stills: the date-palm trunks are oversized and saw-toothed.**
  - What is wrong: `make_palm` hard-codes the trunk radius at 0.32 → 0.22. The boot relief adds a coarse zig-zag silhouette, so the trunks at 3–6 m (right of frame in 0221) read as 0.8 m serrated columns, wider than the walkers.
  - FIX:
    - Add a `trunk_r` argument to `make_palm` and pass 0.22 → 0.16 for the garden palms.
    - Halve the boot radial amplitude in `_palm_trunk`, and double its rings per metre, so the edge reads as texture, not teeth.
- [minor] **Shot 5, 0221, right edge (x 880–960): a foreground shrub is still built from flat 0.25 m triangles.** The pomegranate crowns also read as stacked faceted balls. FIX: cull the card plants within 3 m of the shot-5 camera path, and add one SUBSURF level to the crown-clump ellipsoids of the hero trees in this shot.
- [minor] **Shot 2: the shaduf counterweights are visibly faceted polyhedra** (8–10 sides, 0155). FIX: build them at sub = 2 with smooth shading, as a flattened clay lump (scale z 0.8).

## 03 Statue of Zeus — score 6/10
r2 status:
- Base relief PARTLY: the skittles are gone (height-field figures), but s4 0108 still shows 13 evenly spaced, equal-height, frontal figures with no overlap, which reads as a row of figurines.
- Lap shelf PARTLY: see below.
- Footstool lions PARTLY: the muzzle is crisp now, but the mane is a cluster of balls (s5 0022).
- Torso and arm PARTLY: smoothing is down to 7 passes and less bloated.
- [major] **Shot 4, all stills: the feet are wrong.**
  - What is wrong: the ivory shins swell outward toward the ankle (bowling-pin silhouette). The toes are five separate ellipsoids (`Zeus_toes`) sitting on the sole with no foot body joining them, so they read as a row of pearls. They are centred top of frame for 9 s.
  - FIX:
    - Taper the shin to an ankle radius of 0.6 × calf, with the malleoli as small ellipsoids.
    - Loft a foot wedge from the ankle ring to the toe line: height 0.045 → 0.012 U, width 0.034 → 0.043 U.
    - Make the toes `tube`s starting 0.02 U inside the wedge, then remesh the foot alone at voxel 0.006 with 2 smoothing passes.
- [major] **Shot 5, 0132 and 0243: the lap himation now forms a wavy, frilled brim that projects past the knees** like a lampshade, then drops as a smooth cylinder. From below it still reads as a stiff tablecloth.
  - FIX:
    - Limit the front-edge overhang to knee sphere + 0.01 K.
    - Give the edge a 0.025 K rolled hem.
    - Start 5–7 vertical folds from the knee crowns, with fold depth 0.02–0.05 K varying along the fall, and flare them only in the bottom 15 %.
- [major] **Shot 4, 0108: the base relief composition.** FIX:
  - Space the figures at 0.75 of their width, so they overlap.
  - Turn alternate figures three-quarter (narrow to 0.74, as in film 04).
  - Let the Helios chariot span two slots.
  - Scale the central Aphrodite and Peitho group 1.25×.
- [minor] **Shot 5, 0022: the lion mane reads as blisters.** FIX: replace the separate lock ellipsoids with 3 rows of elongated swept `tube` locks (length 3 × width), run the remesh at voxel 0.03, and show the forelegs below the chest ruff.
- [minor] **Shot 6, 0084: the gold beard and moustache climb to the cheekbones, so the face reads as a gold mask.** FIX: lower the beard's upper boundary by about 0.02 K, so ivory cheeks show between the eye and the beard.

## 04 Temple of Artemis — score 9/10
r2 status: knife-edged roof opening FIXED (the fascia reads in s7 0018). Slender stoa posts FIXED (about 1:9 in s3 0020 and 0120).
- [minor] **Shot 3, 0120: the altar-court posts are bare square prisms with no capital or abacus under the architrave,** so they read as balusters. FIX: add a 0.12 m abacus slab and a 0.1 m base plinth to each post.

## 05 Mausoleum — score 7/10
r2 status: horse legs PARTLY (the knee, hock, fetlock and hoof chain is correct in code, and the lifted foreleg reads). Portrait statues PARTLY. Spears FIXED (vertical in s3 0177).
- [major] **Shot 6, 0199: the horses still read as toys.**
  - What is wrong: the head is a single cone tapering from poll r 0.11 through cheek r 0.13 to muzzle r 0.085, with no jowl or throat latch. The neck runs straight into the barrel with no withers.
  - Why the legs look stubby: the plinth's front edge hides the lower cannons and hooves from this low camera.
  - FIX:
    - Add a jowl ellipsoid (0.17, 0.09, 0.13) at (0.97, 0, 1.84).
    - Add a withers bump r 0.2 at (0.28, 0, 1.55).
    - Pinch the throat to r 0.09 at (0.86, 0, 1.74).
    - Seat the quadriga on a 0.5 m inner plinth, or raise the shot-6 camera by 2 m, so the hooves clear the edge.
- [minor] **Shot 4, 0132: the dynasts' mantles are flat, straight-edged boards hung over one shoulder.** FIX: give `cloth2` a curved lower edge, 3–4 displaced diagonal folds (0.02 m), and a 0.025 m solidify with a rounded rim.

## 06 Colossus of Rhodes — score 8/10
r2 status: thin neck FIXED (s5: neck at about 0.8 of head width, with trapezius). Flat oar plate FIXED (s1 0096: separate staggered oars). Stump shell FIXED in code (bisected at the knee); the pedestal top is not in any r3 frame.
- [minor] **Shot 5, 0072: the hair cap sits like a separate nest over a flat face plane,** with a hard crease along the jaw and hairline. The left deltoid reads as a detached ball. FIX: blend the face into the hair with a 0.004 voxel remesh band along the hairline, and fuse the deltoid ellipsoid into the shoulder with 2 smoothing passes.
- [minor] **Shot 7, 0177: the fallen thighs (`RuinThighs`) read as uniform green pipes beside the torn torso.** FIX: apply `_tear` and the patina variation to them as well, and add the knee bulge at the broken end.
- [minor] **Shot 3: the galley's mast rises from among the rooftops, with no hull visible,** so it reads as planted in the town. FIX: move the moored galley 15 m toward the camera, or tilt the camera 2° down, so its gunwale shows at the frame bottom.

## 07 Lighthouse of Alexandria — score 8/10
r2 status: small Tritons FIXED (s3 0108: about 3.8 m, torso, conch and coiled tail, legible). Lead rope at the neck FIXED (s4 0199: rope to the noseband and the keeper's hand).
- [minor] **Shot 3, 0108: the Tritons are thin for 3.8 m bronzes at 40 m.** The torso and arms read as rods. FIX: scale the torso and arm radii by 1.3 and the tail root by 1.2.

## 08 Walls of Babylon / Ishtar Gate — score 7/10
r2 status: stick mušḫuššu PARTLY. Proud lions FIXED (moulded reliefs, cap 10 cm, matching the gate animals).
- [major] **Shot 5, all stills: the mušḫuššu is still a stick creature, now reading as a greyhound-giraffe.**
  - What is wrong: the forelegs are near-uniform tubes about 0.06 thick with a round blob paw, and leg length is about 1.8× chest depth. The tail and neck are thin. The ochre forked tongue reads as a duck bill.
  - Why: on the Berlin panels the legs are about 1.2× chest depth, with a heavy feline forearm.
  - FIX:
    - Shorten all legs by 20 %.
    - Forelegs: 0.13 at the shoulder, a 0.10 forearm swell at 35 %, 0.06 at the wrist; paw ellipsoid (0.09, 0.05).
    - Body radii +15 %, and neck base 0.14.
    - Shorten the tongue to 0.04 m and part the fork 0.015 m.
- [minor] **Shot 6, 0018: the open cedar leaves stand within 3 cm of the passage wall** (x 2.22 vs 2.25), with no stop or recess. FIX: set them in a 0.25 m door rebate cut into the jamb, or angle them about 8° off the wall.

## Cross-cutting issues (toolkit-level)
- **Hero sculpture extremities are still built from loose primitives.** This covers Zeus's toes and lion mane, the horse heads in 05, the dragon legs in 08, and the Triton arms in 07. Add a `W.limb()` helper that lofts a muscle profile (root → swell → wrist or ankle → paw or foot) and remeshes it once. Ban separate unjoined spheres for digits.
- **Occlusion and scale staging.** Figures are buried in 0.4 m channels (01), and plinth edges hide the hooves (05). Add a build-time check: for every instanced person or hero statue, ray-cast from the shot camera and warn if under 50 % of the height is visible.
- **Faceting.** Shaduf weights, palm boots and crown clumps in 02, and the 01 mallets, are built at sub = 1. Default `_ell` to sub = 2 for anything within 10 m of a camera path.
- **Contact checks.** Throne gaps, lashing through solids and floating toes: extend the r2 hand-socket assert into a general `assert_contact(a, b, tol=0.02)` for seated figures, lashings and feet.

| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 6 | 7 |
| 02 Hanging Gardens | 7 | 7 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 8 | 9 |
| 05 Mausoleum | 7 | 7 |
| 06 Colossus of Rhodes | 7 | 8 |
| 07 Lighthouse of Alexandria | 7 | 8 |
| 08 Walls of Babylon | 7 | 7 |
