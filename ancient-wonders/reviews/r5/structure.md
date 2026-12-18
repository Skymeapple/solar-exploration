# structure review — round r5

**Method.** I looked at all eight r5 contact sheets and opened full-size stills, with 2–4× crops, wherever geometry mattered:
- 01: s1/0096, s2/0120, s2/0221, s3/0120, s4/0020
- 02: s4/0199, s5/0096 (left and right halves)
- 03: s3/0133, s4/0018, s4/0108, s4/0199 (feet crop), s5/0132, s6/0084, s7/0221
- 04: s3/0020 (fire crop)
- 05: s4/0132, s6/0108, s6/0199
- 06: s1/0096, s1/0177, s3/0096, s5/0096
- 07: s1/0018, s3/0108, s5/0014, s5/0084
- 08: s3/0108, s4/0120, s5/0014–0155, s6/0018

I checked every r4 item against the stills and the source, not the notes alone:
- 01: `qfloor_z`, `QBed` and the thole blocks.
- 03: `Zeus_toes` and `SOLE_TOP`.
- 05: the voxel `fuse` remesh in `horse_statue`.
- 06: `hull_w`/`hull_gw` and the aphlaston root, `_remesh_smooth`, and the un-remeshed lock shell (l. 340, 425).
- 07: `TRITON_TURN`.
- 04: `flame_mat` and the tongue builder.

Film 01's shot list changed, so frame numbers refer to the r5 shots.json. I did not render.

## 01 Great Pyramid — score 8/10
r4 status:
- Oars: FIXED (1/0096: the looms pass over the rail on thole blocks).
- Quarry blocks: PARTLY.

Issues:
- [minor] **Shot 4, 0020: the half-cut blocks still read as loose boxes set on a floor.**
  - What is wrong: the ±12 % size jitter and the 3 cm bevel are there. But the open floor around each group is at the channel level, so every block stands about 0.55 m proud of a flat plaza, and the 0.1 m trench does not read. Stone still bound to the bedrock has its top flush with the uncut bench around it.
  - FIX:
    - Raise `QBed` (or an equivalent bench slab) to block-top height around every group, so the only openings are the channels themselves, about 0.6–0.7 m wide.
    - Keep the low floor only where blocks have already been lifted out.
    - Add 2–3 empty sockets (rectangular pits 0.55 m deep) where blocks were removed. These sell the process.
- [minor] **Shot 4, 0020: about 5 of the floor men swing their mallets at empty air, more than 1 m from any block face** (crop x 270–560, y 170–300). FIX: snap each floor worker to the nearest channel, facing the block with the mallet head 0.1 m from its face. Alternatively, put them on block tops with pounders aimed at the channel.
- [minor] **Shot 4, 0020: the quarry walls are smooth ashlar planes.** FIX: step the faces in 1.2 m lifts with a 0.3 m set-back, and displace them (noise 0.6 m scale, 0.04 m strength) so they read as cut bedrock, not masonry.

## 02 Hanging Gardens — score 8/10
r4 status:
- Cypress and faceted near crown: FIXED (5/0096: fine scale-leaf cards).
- Ground-cover pillows: FIXED (the `bed_herb` clumps read as leafy beds and leek rows).
- Stacked balls: PARTLY.

Issues:
- [minor] **Shot 5, 0096 (crop x 240–420, y 150–280; also 0016 and 0177): the centre-right pomegranate/fig still reads as a bunch of smooth green spheres.** The outlier cards do not break the lobe silhouettes at this distance (4–6 m). FIX:
  - Lower the lobe count to 3 and enlarge the lobes, so they merge.
  - Shrink-wrap the card cloud to the hull of the lobe union, rather than to each lobe.
  - Raise the outer-card share to 40 % at 0.3–0.5 m out.
  - Displace the lobe skins (noise 0.25 scale, 0.12 strength) before scattering.
- [minor] **Shot 5, 0096 (x 140–240, y 100–290): a bare Y-shaped sapling with two straight prongs and no twigs or leaves reads as a slingshot.** FIX: give it 3 orders of branching (6–10 tips, 0.6 length ratio, 25–40° splay) with a small leaf cloud, or cull it.
- [minor] **Shot 5, all frames: the date-palm trunks are perfectly vertical, untapered cylinders on a near-regular spacing.** In the upper half of the frame they read like a colonnade. FIX: lean each trunk 2–6° in a random direction, and taper the radius 1.0 → 0.85 toward the crown with a slight S-bow (0.1 m).

## 03 Statue of Zeus — score 7/10
r4 status:
- Lap cavity and folds: FIXED (5/0132: the cavity is closed, the fall has deep, varied folds, and tension folds run from the knees).
- Footstool shields: FIXED (flat discs, no mirror pairs).
- Feet: PARTLY.
- Base relief: PARTLY (the chariot is scaled, but the figures are still frontal).

Issues:
- [minor, was major] **Shot 4, 0018–0199 (top edge), and s7/0221: the feet now have toes and an instep, but they read as white mittens splayed over a narrow gold block.**
  - What is wrong: the big toe and the little toe stick out sideways past the sole (4/0199 crop: the left big toe overhangs about 30 % of the sole width). The sole is a tall, narrow plinth, not a sandal.
  - FIX:
    - Make the sole width the forefoot width + 0.006 U.
    - Make the sole 0.010 U thick, with a rounded toe outline following the toe tips.
    - Re-aim the toe chains forward: splay 4° about the foot axis, not laterally, so every tip lies inside the sole outline.
    - Lower the toe height above the dorsum to 0.005 U.
- [minor] **Shots 3/0133 and 7/0221 (front view): from the knee down, the himation falls as a flat vertical curtain standing about 0.08 U in front of the shins.** The ankles show below it as bare pegs, so the figure reads as a standing skirt on stilts rather than as cloth over seated shins. FIX:
  - Shrink-wrap the lower fall to the shin cylinders (offset 0.015 U), and recess the panel between the legs 0.04 U.
  - Let the hem dip 0.02 U over each instep, so it meets the foot instead of floating above the ankle.
- [minor] **Shot 4, 0108: the base relief is still a row of frontal standing columns.** FIX (as in r4): turn every other figure three-quarter (width ×0.74, with a 15° twist), and give 30 % of them a stepping leg.

## 04 Temple of Artemis — score 9/10
r4 status: altar fire PARTLY.
- [minor] **Shot 3, 0020 (crop): the tongues are curved now, but they are still opaque, sharp-edged orange blades** with a hard silhouette like cut paper.
  - FIX:
    - Drive alpha (or mix to transparent) from the same heat field, so the upper 40 % of each tongue fades out, and lift `alpha_gain` so the edges go soft.
    - Add a volume-emission core (density 2, about 0.6 m tall) inside the tongue cluster for body.

## 05 Mausoleum — score 7/10
r4 status:
- Horses: PARTLY (much improved: a fused skin, a shoulder and hindquarter mass, a 45° head, and a three-quarter read).
- Mantles: FIXED (4/0132: curved hems and diagonal folds).

Issues:
- [major] **Shot 6, 0108/0199 (the hero shot, 9 s): the horses still read as stylised toys.** An ordinary viewer will notice this in the film's hero shot.
  - What is wrong:
    - The neck is as thick as the chest and rises almost vertically, so the barrel looks tilted up.
    - The heads are small: about 0.4 m against a correct 0.6 m for a horse with a 1.6 m withers.
    - The lower legs are uniform tapering pegs with no knee or fetlock break, and no hooves read.
    - No tail is visible.
  - FIX:
    - Lower the withers relative to the croup: barrel pitch 0°, with the chest underside and the belly line level at z 0.93.
    - Lengthen the head: muzzle at (1.46, 0, 1.52), cheek radius 0.15, and add ears (cones r 0.04, h 0.14).
    - Neck radii 0.26 / 0.16, with the neck-mid joint pushed forward to (0.88, 0, 1.74).
    - Add a carpal knob (r 0.07) and a fetlock knob (r 0.06), and taper the cannon to r 0.045. Finish each leg with a flared hoof cylinder (r 0.07 → 0.085, h 0.09).
    - Add a tail: a tube from (−0.95, 0, 1.38) curving to (−1.15, 0, 0.75), r 0.08 → 0.03.
- [minor] **Shot 4, 0022–0243: the Amazonomachy frieze visibly tiles.** The same 5-figure group (including the fallen pair) repeats about every 1/3 of the frame. FIX: build at least 3 distinct group variants, choose among them at random per slot with a mirror flag, and jitter each slot ±0.1 slot-width.

## 06 Colossus of Rhodes — score 7/10
r4 status:
- Floating aphlaston and cheniskos: FIXED (1/0096: the posts grow out of the hull run).
- Hull sliver: FIXED, with a caveat (below).
- Hair, face and deltoid: NOT fixed; arguably worse.
- Mast in the town: unchanged, accepted.

Issues:
- [major] **Shot 5, 0016–0177 (the hero close-up, 8 s): the head reads as a flat, box-shaped mask wearing snakes.**
  - What is wrong:
    - The face front is a single plane with a wedge nose. The cheek-to-hair transition is a hard 90° turn.
    - The locks are a separate, un-remeshed shell (l. 340/425): round tubes that coil like serpents, so the head reads as Medusa.
    - A large knot of locks sits on the brow like a crab.
    - The rays root on a ring floating above the hair.
  - FIX:
    - Head: give the face plane a 0.06 U forward bulge at the cheekbones, round the jaw corners (r 0.04 U), and set the eyes 0.015 U deep under a brow ridge.
    - Locks: flatten the cross-section to ellipses at 3:1, sink them 50 % into the hair mass, and cap the lock length at 0.12 U so none hangs free past the jaw.
    - Brow knot: replace it with a low anastole (2 lifted locks, height ≤ 0.025 U).
    - Crown: embed the ray roots in a 0.02 U fillet band sitting on the hair.
- [minor] **Shot 1, 0096/0177: the moored galleys now have freeboard, but the hulls read as long, flat stacked planks.**
  - What is wrong: the strake top is a straight, level slab, there is no rise at the bow, and there is no oar-port row or deck furniture at 10–40 m.
  - FIX:
    - Add bow sheer: rise = 0.03·L·(max(0, 2t−1))³.
    - Cut one row of oar ports (0.12 m dark squares at 0.95 m pitch) in the outrigger.
    - Add a raised central catwalk (0.6 m wide, 0.3 m high) and a stern deck.

## 07 Lighthouse of Alexandria — score 8/10
r4 status:
- Corner Tritons: FIXED (3/0108: torso, raised arm and conch read in three-quarter view).
- Boulders: PARTLY.

Issues:
- [minor] **Shot 1, 0018 (x 540–900, y 300–400): the silhouettes are smooth now, but the boulders read as soft, doughy pillows**, all with the same rounded loaf profile. Coastal limestone is blocky and undercut. FIX:
  - Tighten the fracture-plane clamp (tanh width ×0.4) so the arrises stay crisp.
  - Add 1–2 planar undercuts at the waterline.
  - Scale the instances non-uniformly (x 0.7–1.4, z 0.5–0.9), so not every rock is the same loaf.

## 08 Walls of Babylon / Ishtar Gate — score 8/10
r4 status: mušḫuššu head and pose FIXED (5/0014–0155: a serpent head with a jaw line and an incised mouth, a forked tongue, a horn swept back with its tip curled, an inverted-V stride, and loins tapering behind a deep chest). The flush-relief fix removed the duck-bill blob.

Issues:
- [minor] **Shot 5, 0014/0084: the neck rises too steeply and too long.** The head sits about 0.45 body-lengths above the back, so the silhouette reads as a llama or giraffe. On the Pergamon panels the head is carried only about 0.25–0.3 body-lengths above the withers, on a forward-leaning S-neck. FIX: pitch the neck spine 20° forward, cut the head height above the back to 0.3 body-lengths, and keep the head level.
- [minor] **Shot 5, 0014: the tail ends in a plain hook.** FIX: add the scorpion sting, a 0.04 m bulb and a 0.05 m curved barb in ochre at the tip.

## Cross-cutting issues (toolkit-level)
- **Hero heads are the weakest structure in the set.** The Colossus face and hair (06), the Mausoleum horse heads (05) and the Zeus feet (03) all fail at close range for the same reason: separate primitives are layered on, rather than one sculpted mass. The 05 remesh worked. Extend it with a shared `W.head()` built from a remeshed base (skull, cheekbones, jaw corners, brow ridge) plus sunk relief locks, so that no hero part sits as a free shell over a plane.
- **Contact checks are still missing.** There is no `W.assert_contact` in lib. Ship posts were fixed by hand, but the 01 mallets in air and the 03 toes overhanging their sole show the same class of fault. Add `assert_contact(part, base, tol)` and a "tool within 0.15 m of its target" check for working figures.
- **Repetition.** Frieze tiling (05) and grid-like palm and trunk placement (02) need variant pools and jitter, not one instance repeated.

| Film | r4 | r5 |
|---|---|---|
| 01 Great Pyramid | 8 | 8 |
| 02 Hanging Gardens | 8 | 8 |
| 03 Statue of Zeus | 6 | 7 |
| 04 Temple of Artemis | 9 | 9 |
| 05 Mausoleum | 7 | 7 |
| 06 Colossus of Rhodes | 7 | 7 |
| 07 Lighthouse of Alexandria | 8 | 8 |
| 08 Walls of Babylon | 7 | 8 |
