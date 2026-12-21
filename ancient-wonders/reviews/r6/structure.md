# structure review — round r6

**Method.** I looked at all eight r6 contact sheets and opened full-size stills, with 2–4× crops, wherever geometry mattered:
- 01: s4/0020 (wall and floor halves)
- 02: s5/0096 (palm block), s5/0177 (upper left)
- 03: s3/0133 (front view), s4/0108 (relief band), s6/0084, s7/0221
- 04: s1/0096 (pool margins), s3/0020 (fire)
- 05: s4/0132 (frieze strip), s6/0108, s6/0199 (quadriga)
- 06: s1/0096 (galleys), s5/0016, s5/0096, s5/0177 (head and neck), s7/0096 (ruin)
- 07: s1/0018 (boulders), s4/0108
- 08: s3/0199 (lions), s5/0014, s5/0155

I checked every r5 item against the stills and the source, not the notes alone: `horse_statue` in 05 (l. 634–700 and the `QHorse` call), `make_hair` and `_head_disp` in 06, and `assert_contact` / `assert_near` in lib (l. 6581, 6652). I did not render.

## 01 Great Pyramid — score 8.5/10
r5 status:
- Loose boxes on a plaza: FIXED. The blocks are cut into a flush bench with 0.7 m channels and pits where blocks were levered out.
- Mallets in air: FIXED. The near men strike block tops.
- Quarry walls: PARTLY. The lifts read as cut bedrock, but see the slots below.

Issues:
- [minor] **Shot 4, 0020: black vertical slots where the lift segments meet.**
  - Where: left wall, x 238–258, y 130–195; centre, x 527–533, y 5–85; right, x 945–950, y 30–80.
  - What is wrong: they are full-height voids, 3–6 px wide, between adjacent `QLift*` boxes whose ±0.3 m set-back wander leaves an open seam.
  - FIX: extend every lift box 0.35 m past its neighbours along the run (overlap rather than abut), or quantise the y-wander so that adjacent segments share the same set-back at the junction.
- [minor] **Shot 4, 0020: a black, stepped "E"-shaped hole in the far wall** at x 330–355, y 5–35. It comes from the lift corners, where the y-running segments now run 1.6 m past the x-running ones and leave notches open to the shadowed interior. FIX: cap each wall corner with a solid bedrock block of 2 × 2 m × the full lift height, or trim the overrun to 0.3 m.

## 02 Hanging Gardens — score 8/10
r5 status:
- Pomegranate spheres: FIXED (5/0096: the centre crown reads as a leaf mass).
- Slingshot sapling: FIXED (the limbs are leafed).
- Palm colonnade: PARTLY. Leans and bows are present, but the right half of the frame is still a palisade of 8–9 bare trunks in about 420 px.

Issues:
- [minor] **Shot 5, 0016 and 0177: a large, pale, faceted card mass in the upper-left corner** (x 0–120, y 0–200; about 10 % of the frame). Its leaf cards are about 0.3 m planar quads, lit flat, so it reads as crumpled paper or a pine cone. FIX: for any foliage instance within 4 m of the shot-5 camera, use the hero card set (cards of 6–8 cm, density ×2.5, a 25 % darker back-face tint), or push the instance 1.5 m out of frame.
- [minor] **Shot 5, all frames: the trunk density in the right third.** Two trunks at x 500–620 (0096) nearly touch. FIX: enforce a minimum spacing of 2.5 m between avenue palm trunks after the jitter, and drop every third palm of the second row behind the path.

## 03 Statue of Zeus — score 8/10
r5 status:
- Feet: FIXED (3/0133, 7/0221: a thin sandal with every toe on the sole).
- Lower himation: PARTLY. The hem now meets the instep and the pegs are gone. In the front view, though, the shins still read as two smooth gold columns either side of a flat recessed panel.
- Base relief: PARTLY. There are seated figures, a few three-quarter turns and stepping legs, but most figures are still frontal columns.

Issues:
- [minor] **Shots 3/0133 and 7/0020–0120: the lower fall reads as stiff tubes.**
  - What is wrong: the folds on the shin covers are vertical, evenly spaced flutes that run the full shin length, so they read like column fluting.
  - FIX: break the flutes with 2–3 oblique catenary folds (sag 0.015 U) between the knees, let the panel between the shins belly forward 0.01 U at mid-height, and taper the flute depth to 0 over the top 30 % of the shin.
- [minor] **Shot 4, 0018–0199: the Helios quadriga on the base reads as a comb.** About 14 identical vertical leg strokes hang under one merged body (crop x 330–560). FIX: give each of the four horses its own leg pairs, at staggered x (0.08 m), with alternating forward and back cannon angles of ±12°. Hide the far horses' legs behind the near horse's legs rather than repeating them at full relief.

## 04 Temple of Artemis — score 9/10
r5 status: altar fire FIXED (3/0020 crop: translucent tongues that fade at the tips, with a hot core and soft edges). No structural issues left at viewing distance. The willow clumps in 1/0096 stand on the banks, not in the water.

## 05 Mausoleum — score 8/10
r5 status:
- Horses: PARTLY. Downgraded from [major] to [minor]. The heads are now long with ears, the knees, fetlocks and hooves read, and there is a tail. In 6/0199 the team reads as horses.
- Frieze tiling: FIXED at the group level.

Issues:
- [minor] **Shot 6, 0108/0199: the necks still rise near-vertical and as thick as the chest.**
  - What is wrong: the neck runs from the base at (0.62, 1.5) to the poll at (1.0, 1.98), about 52° above horizontal before `head_up`. The shoulder mass (0.3/0.15/0.2) merges with the neck, so the front of each horse is one upright column with no crest.
  - FIX:
    - Move the neck mid to (0.92, 0, 1.68) and the poll to (1.08, 0, 1.92), for a crest of about 42°.
    - Cut the shoulder-mass z radius to 0.15.
    - Make the mane crest (`chain` at l. 682) a raised ridge: radius 0.05 → 0.035, offset +0.04 along the dorsal line, with 8–10 notched tufts.
- [minor] **Shot 4, 0022–0243: residual template reuse in the frieze.** The panels no longer tile, but one figure pose (a lunging warrior with a shield and a red cloak) appears 6–7 times in every frame. FIX: add 2 alternative warrior armatures (a thrusting spear pose and a backward-leaning parry) and assign them per figure, not per panel.

## 06 Colossus of Rhodes — score 7/10
r5 status:
- Head [major]: PARTLY.
  - The hair is now one shingled sculpted mass, the brow knot is gone and the ray roots sit in the fillet. All three are FIXED.
  - The face and its junction with the neck and torso are NOT fixed.
- Galleys: PARTLY. The sheer, oar ports, catwalk and stern deck are there, but the outrigger still reads as a long rectangular box (1/0096).

Issues:
- [major] **Shot 5, 0016–0177 (hero close-up, 8 s): the face is a block, and the neck joins the torso with a step.**
  - What is wrong:
    - In profile (0016), the face has a flat side plane and a flat underside to the jaw, which meet at a near-90° edge from the ear down to the chin.
    - The neck is a straight cylinder. It meets the chest with a horizontal ledge at about y 270 (crop 06c y≈340) and a ball-shaped lump on the trapezius.
    - A dark cavity sits below the left pectoral (0016, x≈500–530, y≈365–400).
    - In 0177 the chin sits almost on the clavicles, so the neck is not visible from the front.
  - FIX:
    - Remesh the head, neck and upper torso as one voxel mass (0.008 U), then apply 3 iterations of corrective smooth, so the neck flows into the trapezius and pectorals (the same treatment as the 05 horses).
    - Round the jaw-underside edge with a 0.035 U radius and add a 0.02 U submandibular hollow.
    - Lengthen the neck 0.035 U and add sternomastoid ridges of 0.012 U.
    - Check the chest cavity for an open shell or a missing face (it should be manifold) and fill it.
- [minor] **Shot 1, 0096/0177: the galley outrigger is a plain box.** FIX: bevel the outrigger top 0.08 m and set it 0.15 m in from the wale. Add 4–6 visible thwart ends or stanchions per 10 m, and step the wale (a 0.12 m proud rubbing strake).
- [minor] **Shot 7, 0016–0177: the fallen bronze reads as an inflatable.** The torso and limbs keep their full round section on the paving, and the ray crown is pristine. FIX:
  - Flatten the contact side 15 % (a scale along the ground normal below 0.3 of the height).
  - Add 3–4 crumple dents (0.4–0.8 m, depth 0.15 m) on the shoulders and back.
  - Bend 3 rays 20–40° and snap 2 of them off, laying them on the paving.

## 07 Lighthouse of Alexandria — score 8.5/10
r5 status: boulders FIXED (1/0018 crop: blocky joint facets, crisp arrises, waterline undercuts and varied proportions).

Issues:
- [minor] **Shot 4, 0018–0199: the ramp and its parapets are featureless slabs.** At 3–10 m from the lens, the parapets are unbevelled boxes with knife edges and the paving has only 3 grooves. FIX: bevel the parapet tops 0.04 m with a 0.06 m coping overhang, and give the ramp 1.2 × 0.6 m paving with ±1 cm height jitter.

## 08 Walls of Babylon / Ishtar Gate — score 8.5/10
r5 status:
- Neck: FIXED. The head now sits about 0.26 body-lengths above the withers.
- Scorpion sting: FIXED.

Issues:
- [minor] **Shot 3, all frames (and 7/0018): the street lions read as smooth toy figures in deep relief, not moulded brick.**
  - What is wrong:
    - They stand about 0.3–0.4 m proud and cast full shadows like freestanding statues.
    - The mane is a single smooth red or yellow cowl.
    - The heads are small, the legs are thin, uniform tubes, and there are no paws.
  - FIX:
    - Clamp the relief depth to 0.10–0.12 m with a flat back.
    - Model the mane as 3 rows of stepped flame-locks, each 0.03 m proud.
    - Scale the head ×1.25 and the forepaws to 1.6× the wrist radius (reuse `_forepaw`).
    - Align the body seams to the wall's brick courses.
- [minor] **Shot 5, 0155 (end frame): close up, the head is a plain tapered tube** with a painted mouth line. FIX: add a 0.01 m raised lip border, a nostril pit, a brow ridge of 0.012 m over the eye, and a slight cheek swell (+8 % width behind the eye).

## Cross-cutting issues (toolkit-level)
- **Abutting boxes leave seams.** The 01 lift slots show that randomised offsets on adjacent boxes open full-height voids. Any procedural wall built from jittered segments should overlap its segments (≥ the jitter amplitude) rather than abut them.
- **Fused masses for hero anatomy.** The 05 remesh worked again on the horses. The 06 neck and torso still lack it. Apply the same voxel-union-and-smooth pass to every hero figure seen closer than 10 m.
- **`assert_contact` / `assert_near` now exist** (lib l. 6581/6652), but `assert_near` measures vertex to vertex and gives false "TOOL FAR" reports on box targets (01 notes). FIX: measure with `closest_point_on_mesh` (BVHTree.find_nearest) from the tool's lowest vertex.
- **Reused templates.** The 05 frieze warrior pose and the 03 relief figures repeat a single armature. Variant pools should vary the armature, not only the mirror and order.

| Film | r5 | r6 | Status | [major] to fix before render |
|---|---|---|---|---|
| 01 Great Pyramid | 8 | 8.5 | READY | — |
| 02 Hanging Gardens | 8 | 8 | READY | — |
| 03 Statue of Zeus | 7 | 8 | READY | — |
| 04 Temple of Artemis | 9 | 9 | READY | — |
| 05 Mausoleum | 7 | 8 | READY | — |
| 06 Colossus of Rhodes | 7 | 7 | NOT READY | Shot 5 face block and neck-torso step (and chest cavity) |
| 07 Lighthouse of Alexandria | 8 | 8.5 | READY | — |
| 08 Walls of Babylon | 8 | 8.5 | READY | — |
