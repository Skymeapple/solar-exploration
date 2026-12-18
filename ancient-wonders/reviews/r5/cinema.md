# cinema review — round r5

Method: I read all eight r5 contact sheets (frames at 8/50/92 % of each shot). I opened full-size stills where framing, crop or headroom mattered: 01/3 (0221), 01/6 (0309), 02/7 (0188), 03/4 (0108), 03/7 (0221), 04/7 (0199), 05/2 (0108, 0199), 06/1 (0177), 06/4 (0022) and 08/4 (0221). I checked each r4 item against the stills and the `W.Shot(...)` keys in `scenes/NN_*.py`, not the notes alone. `lib/motion_check.py` builds every scene in bpy, which costs 2–13 min of CPU per film, so I did not run it. Its figures below come from the builders' notes, and where they disagree with the stills I judged by the stills. The toolkit now has the `subj` and HEAD checks I asked for in r4. Its docstring confirms both.

## 01 Great Pyramid — score 8/10
r4 status: shot 3 FIXED as a move. The camera pushes in at 22 mm, the statue grows by about 1.2× against the pyramid, the queens' group is whole, and the empty sky is gone (3/0221). The face still never shows, and the builder's geometric argument for that holds. Shot 6 PARTLY (the walkers are 3× larger and the pyramid sits at x ≈ 0.46, but the end frame is still essentially symmetrical).
- [minor] Shot 6 end (0309): the leftmost queen's pyramid is cut by the left edge. The shadow, the walkers and the main pyramid are all centred. Combined with the sun flare above the apex, this is the series' most symmetric closing frame. FIX: keep `A6b` but move `CLOSE_CAM1` about 12 m to the south (camera-left), so the queens slide right and clear the left edge. Split the walkers into two groups at x ≈ 0.35 and 0.62 of the frame, so the shadow's apex is not flanked symmetrically.
- [minor] Shot 3 (0020→0221): the pyramid does not move at all (apex at x ≈ 0.64 in all three stills), and the statue moves only about 5 %. The shot reads as a push, but the bare minimum of one. FIX: add 2 m of lateral travel to `C3b` (along the track normal, toward +x) so the pyramid drifts against the statue. That gives parallax, not only scale.

## 02 Hanging Gardens — score 8/10
r4 status: shot 4 end FIXED (the stair and relay are the subject, and the vine is a right-edge frame). Shot 6 FIXED (the ziggurat sits at x ≈ 0.29). Shot 7 PARTLY (see below).
- [minor] Shot 7 end (0188): the dead foreground has moved but not shrunk. The lower 38 % of the frame (rows 250–402) is still a flat, unlit parapet wall and roof boxes. The notes say the parapet line is at 79 % of the frame height, but in the still it is at about 61 % from the top. The garden silhouette is lovely, but it is squeezed into the upper-middle band. FIX: put the end camera *on* the near wall-walk, with `(146,-144,16)` → `(150,-140,19.5)` and the aim kept at z 26. The parapet then becomes a leading line receding to the left rather than a facing slab. Alternatively, keep the camera and stand two lamp-bearing figures on the near roof at 10–14 m, at x ≈ 0.7, as rim-lit silhouettes.

## 03 Statue of Zeus — score 8/10
r4 status: shot 6 FIXED (the Nike stands whole on the hand at 0155). Shot 4 PARTLY (see below). Opening NOT changed (a riverbank version was tested and rejected for a bare foreground, which is a fair reason).
- [minor] Shot 4 (0108): the top edge now falls on the throne base, but two white fragments still poke in at the top: the feet and hem, at x ≈ 0.43 and 0.62. Gold throne-leg fragments sit in the upper corners. Slivers like these read as accidental. FIX: lower the target by a further 0.25 m on both keys (`Z - 0.1 → Z - 0.35` and `Z + 0.2 → Z - 0.05`), so the top edge sits just under the footstool and no part of the feet shows. Alternatively, raise it by 0.5 m so the feet are whole.
- [minor] Shot 7 is now a genuinely different closing. The view is off-axis, with the god on the right-centre and the orans pilgrims as a lower-left foreground (0221). Only one small point remains: the base relief is cut by the bottom edge for the whole shot. FIX: end lens 22 mm (from 24), or end camera 0.4 m higher.

## 04 Temple of Artemis — score 8.5/10
r4 status: shot 3 apex FIXED (clear sky above the palmette at 0221). Shot 1 FIXED (85 mm, the temple on the right third, the hill as a counterweight). Shot 7 FIXED (a lateral dolly, the facade on the left, the fire right of centre, and the facade's apex moving about 17 % across the stills). Shot 2's apex touch was found and fixed by the builder.
- [minor] Shot 7 end (0199): the altar court's tiled roof crosses the west front's lower column drums and steps (x 0.38–0.55). It makes a tangent with the facade's base, so the two buildings merge into one mass. FIX: end the dolly 3 m higher (camera z 13 → 16), so the court roof drops below the stylobate line, or end 4 m further north-west so the court clears the facade's south corner.
- [minor] Shot 6 (sekos): a centred, symmetric push onto the naiskos, at subj 3.2 %. It is acceptable as a sanctum beat, but it is the only centred push in the film. FIX: add a 1.5 m lateral drift so the naiskos settles at x ≈ 0.45 with a lamp stand at the right third.

## 05 Mausoleum — score 7.5/10
r4 status: shot 1 FIXED (sky band from frame 1). Shot 7 FIXED (a lateral truck, the tomb settling on the left third). Shot 2 PARTLY: the motion now reads, from the goats and the two crossing walkers at 4–6 m, but the composition fix was not made.
- [major] Shot 2 (0108/0199): the grey retaining wall and the blank white flank of the building at the right edge are together still the largest mass in the frame. They run from about x 0.17 to x 1.0 across the middle band, and from about 0.5 to 1.0 vertically on the right: roughly 35–40 % of the image is untextured grey or white. The 8° azimuth swing asked for in r4 was not made (`_aim(c2a, 295…)` → `_aim(c2b, 300…)`). The tomb, the subject, sits small at x ≈ 0.42 above this wall. FIX: swing both aims 10° left (`295 → 285`, `300 → 290`), so the wall becomes a receding diagonal along the right third instead of a facing slab. Alternatively, move `c2a`/`c2b` 6 m south along the verge, so the white building leaves the frame and the wall drops below the eye line.
- [minor] Shot 5 (orbit): the tomb is dead centre in all three stills. Together with shot 3's end and shot 7's start, the film shows the same three-quarter facade with no change of scale three times. FIX: offset the orbit target 6 m to the right of the tomb axis, so the building rides the left third and the city opens on the right.

## 06 Colossus of Rhodes — score 8/10
r4 status: shot 1 FIXED and much improved. It is now a dawn quayside among moored galleys, with the masts and aphlasta against the pink horizon, a figure entering on the left, and no detached hook. Shot 7 FIXED (the crane-down lifts the fallen head against the town on the left third). Shot 4 PARTLY.
- [minor] Shot 4 (0022): the near pilgrim group, said to be 5.5–7 m from the lens, reads only as a row of heads and hats along the bottom 8 % of the frame. The upper 65 % is empty blue sky, so the size ratio still does not read. The builder's reason for refusing 20 mm is accepted. FIX: lower the rising front from `shift_y 0.185` to 0.10 and raise the aim 1 m. The pilgrims then show to the waist and the pedestal base touches the ground line. Also place one pilgrim pointing up at x ≈ 0.25, so the eye travels from the figure to the statue.

## 07 Lighthouse of Alexandria — score 8.5/10
r4 status: shot 1 FIXED (24 mm, a 14.7° pan, the tower travelling from centre to the right third, the lantern 18 % below the top, and the plume clear). Shot 2 FIXED (the city meets the top edge, and the tower is about 20 % of the frame height).
- [minor] Shot 2 (0120/0221): the fix has moved the dead area to the bottom. The lower 45 % is now unbroken dark harbour water, with the tower confined to the right-centre band. FIX: end the arc 5° further round, so the Heptastadion diagonal enters the bottom-right corner, or place two merchantmen under sail at the lower-left third as scale and depth markers.
- [minor] Shot 6: the tower is static at x ≈ 0.38 for 7 s while only the ship moves. That is acceptable at 125 mm, but a 1° pan following the ship would make the tower drift to the left third and motivate the cut to the arc.

## 08 Walls of Babylon — score 8.5/10
r4 status: shot 4 end FIXED (the crowd shows to mid-body and the crenellations have about 9 % headroom, 0221). Shot 1 FIXED (the target is fixed, the gate crosses from left-centre to right and the city visibly turns). Shot 3 FIXED (the rosette band is at about 15 % from the top, and the crowd builds into a strong foreground by 0199).
- [minor] Shot 4 end (0221): an out-of-focus yellow blob, probably a standard or a fan, sits in the bottom-right corner (x 0.97, y 0.9) and pulls the eye. FIX: move that crowd element 2 m inward or out of frame.
- [minor] Shot 2 start (0018): the left 45 % is a near-black shadowed brick face. It is dramatic, but it is unmotivated for 2 s before the street opens. FIX: start the truck 1.5 m nearer the street centreline.

## Cross-cutting issues (toolkit-level)
- **motion_check: DONE.** `subj`/`scale`-based STATIC and the HEAD flag are in the toolkit and were used in every scene. Several real headroom faults were caught and fixed by the builders themselves (04/2, 05/3, 08/5, 07/5). One gap remains: CROP and HEAD test only the top edge and the declared subject. They cannot see fragments of a neighbouring object at the frame edge (03/4's feet, 01/6's cut queen's pyramid, 08/4's blob). FIX: add an `EDGE` check that, for the `SUBJECTS` list plus any object whose bounding box is less than 15 % inside the frame, warns when such an object is visible at all at the last frame.
- **Openings: PARTLY.** 06 now opens on the quay (good), so only 01 opens on water. 02, 03, 05 and 08 still all open on a descending aerial. The builders tested alternatives for 03, 05 and 08 and gave documented reasons to keep them, which I accept for 08 (the only view of the double circuit) and 03. FIX: change 05's opening only. Hold 2 s on an 85 mm view of the tomb from the harbour hill, then pull out to the existing aerial. That turns four identical openings into three, with a different grammar.
- **Closings: new rhyme.** 04 and 05 now both end on a slow lateral truck at golden hour, with the facade settling on the left third. FIX: give 05 a different end, for example a crane-up past a foreground cypress that ends on the quadriga silhouette against the sky, or a 50 mm push.
- **Centre-weighted holds** are down to 01/6, 04/6, 05/5 and 06/4 (08/4 is justified for a gate). Fix them as described per film.
- **The notes over-claim once:** 02 shot 7 ("parapet at ~79 % of the frame height"; the still shows about 61 % from the top, with 38 % dead foreground).

## Scores
| Film | r4 | r5 |
|---|---|---|
| 01 Great Pyramid | 7.5 | 8 |
| 02 Hanging Gardens | 8 | 8 |
| 03 Statue of Zeus | 7.5 | 8 |
| 04 Temple of Artemis | 8 | 8.5 |
| 05 Mausoleum | 7.5 | 7.5 |
| 06 Colossus of Rhodes | 7.5 | 8 |
| 07 Pharos | 8 | 8.5 |
| 08 Walls of Babylon | 8 | 8.5 |
