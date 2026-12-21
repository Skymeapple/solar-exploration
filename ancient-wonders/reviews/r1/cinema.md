# cinema review — round r1

Note: the `reviews/r1/03/` pack was still empty when I finished, so I reviewed film 03 from `/tmp/claude-0/s/435046331946/scratchpad/r03final4/sheet.png`. That sheet has only two stills per shot.

## 01 Great Pyramid — score 6/10
- [major] Shot 3 (haulers): about 70 % of the frame is the untextured casing face, and in still 0221 the crew is cut off at the knees. Whatever they are hauling never appears, so the ropes lead to nothing. A long-lens compression shot needs a foreground action you can read. FIX: in `Shot('haulers')`, keep the target z near `z3+1.2` instead of rising to `z3+3.4`. Drop to 45–50 mm and move the keys along with the sledge so the sledge and block stay in the lower third.
- [major] Shot 1 (flood): the camera moves 18 m against a subject 2.4 km away over 10 s, which reads as a still frame. In stills 0120 and 0221 the sail's edge touches the pyramid silhouette, a tangent that flattens the two planes into one. FIX: add 60–80 m of lateral travel for boat-to-pyramid parallax. Offset the camera so the sail sits on the right third, clear of the pyramid.
- [minor] Shot 4 (orbit), still 0020: the queens' pyramids overlap the main pyramid's edge, and the triangles merge. FIX: start the first key about 60 m further south (e.g. `(420,-320,55)`) so they separate.
- [minor] Shot 2 (harbour): the crane rises 59 m in 10 s, so the reveal through the palms is over by about 3 s. Still 0020 is weighted by a heavy dark blob tree in the upper right. FIX: add a mid key at t=4, z≈Z+12, to hold the palm layer longer, and push that tree out of the upper third.
- [minor] Shots 5→6: consecutive frames are both a near-full-frame frontal pyramid. The angle change is small, so the cut feels like a jump cut. FIX: start pullback wider (e.g. `(-520,60,110)`).

## 02 Hanging Gardens — score 7/10
- [major] Shots 6→7: rack holds about 2.5 s after the focus lands (0084 and 0155 are identical). Then the closing dusk shot runs only 5 s and repeats shot 3's high SW oblique over the river wall. The ending neither breathes nor adds a new view. FIX: trim rack to 5.5 s and give dusk 6.5 s. Move dusk to a different azimuth, e.g. from the east bank with Etemenanki silhouetted against the sunset, or make it a slow crane-down.
- [major] Shot 1 (plain): the camera moves 140 m at about 1 km over 9 s, so motion barely shows. The opening image centres Etemenanki while the gardens are illegible. FIX: double the travel and descend 170→110 m, aiming between the ziggurat and the palace so the gardens' block is legible.
- [minor] Shot 5 (terrace): the walkers are centred and seen from behind, so they occlude the vista. In 0108 a trunk splits the frame. FIX: put the camera at `WALK_X+1.1` so the group sits on the left third and the avenue recedes on the right.
- [minor] Shot 2 (quay): the right quarter of the frame is a flat, featureless wall plane all shot long. FIX: aim 3–4 m further out over the river (target x −20).
- Gallery (4) and reveal (3) are the film's best moves: clear motivation and good depth.

## 03 Statue of Zeus — score 6/10
- [major] Shot 5 (reveal): this is the climax, but at 18 mm from about 1.6 m the end frame (0204) is dominated by the lap and mantle. The face is small, partly hidden behind the knees and pushed to the top, so the brief's "face visible, heroic low angle" is not met. FIX: move the end key back to about x+3.5 (5–6 m from the knees) at Z+1.75 with a 24 mm lens, and raise the target to `head.z-0.5` so the knees don't occlude the face.
- [major] Repetition: shots 3 (end), 4 (end), 5 (end) and 7 (both ends) all use the same axial low angle with the colonnades converging. 7/0123 nearly duplicates 3/0163, and shots 4 and 5 are back-to-back base-to-torso tilts. FIX: make shot 4 a low lateral move along the pool kerb that ends on the reflection, not a tilt to the lap. End shot 7 with dark pilgrim silhouettes in the doorway foreground (figures around x≈12) so the final image differs from shot 3.
- [major] Shot 6 (detail): 2.2 m of lateral travel at about 9 m on a 50 mm lens gives almost no parallax, and 0030 and 0163 are near-identical. The wreath touches the top edge. The code has no rack, though the comment and notes promise one (comment: 85 mm; notes: 50 mm). FIX: use 85 mm at f/2.8 with focus keyed Nike→head, 5 m of lateral travel, and drop the target 0.6 m for headroom.
- [minor] Shot 4 (pool) opens (0037) on cluttered railing with an attendant cut by the frame edge, and the oil reflection doesn't read. FIX: lower the camera to Z+1.2 so the oil fills the bottom third.
- [minor] Shot 2 (east_front) ends on the pediment with the column shafts cut at mid-height. Acceptable, but the Nike acroterion sits on the top edge. FIX: end the target 1 m lower.

## 04 Temple of Artemis — score 7/10
- [major] Shot 3 (altar): over 9 s, three Bezier keys swing the target about 80 m from the altar to the façade while the camera climbs 15 m. The mid-frame (0108) is an incoherent high angle onto the altar-court roof with no subject. FIX: add a t=6 key with the target on the façade centre (`(-58,2,10)`) and the camera already high, so the swing finishes early. Or split into an altar crane plus a façade beat.
- [major] Shot 7 (dusk): dolly-out combined with a 24→50 mm zoom holds the temple at a constant size, so the "pull-back" reads as a static frame drifting. A cypress also pops into the bottom right at 0177. FIX: hold 35 mm constant so the pull-back actually reveals the plain, and cull trees within 80 m of the end key.
- [minor] Shot 2 (reeds): after the rack, out-of-focus stems still cover the façade centre and pediment window. FIX: shift the camera 0.3–0.5 m so the stems frame the edges.
- [minor] Shot 6 (sekos): 41 m of travel in 8 s plus a 32→50 mm zoom makes the approach feel like rushing for a cult interior. FIX: end at x≈−5 and hold the lens at 40 mm.
- [minor] Shot 5 (forest) ends (0221) on a dark beam cutting diagonally across the upper right. FIX: lower the end target 0.5 m.

## 05 Mausoleum — score 6/10
- [major] Shot 5 (orbit): with the target at z 25–26 on a 35 mm lens, the pyramid roof and quadriga are cropped for all 9 s. The building looks decapitated. FIX: raise the targets to z≈33, or widen the radius to about 60 m.
- [major] Shot 7 (pullback): the closing image puts the Mausoleum in the lower left, clipped by the bottom edge (0060/0110), with the sun on the right edge. It runs 5 s. FIX: in `_aim(...)`, use pitch −11 to −12 so the building sits fully on the lower-left third, and extend to 7 s (trim orbit to 7 s).
- [major] Shot 6 (quadriga): the sun disc sits right behind the horses' heads (0108/0199). By the end the wheels and base fall out of the bottom of frame (camera z 34 vs target 45 at 70 mm). FIX: end with the camera at z≈31 and the target at 44.5, and swing the camera azimuth 15–20° so the sun clears the heads.
- [minor] Shot 1 (harbour): the subject is about 2 % of the frame and the horizon is pinned to the top edge. FIX: 50 mm, with the end target on the Mausoleum `(0,0,30)`.
- [minor] Shot 3 (propylon): the end frame is a strongly keystoned 24 mm look-up. Straight after shot 2's flat 50 mm it feels abrupt. FIX: end the lens at 28 mm with the target z≈22.

## 06 Colossus of Rhodes — score 6/10
- [major] Shot 4 (scale): this should be the film's scale shot. It opens (0020) on people's backs against a blank plinth wall and ends with the 33 m statue taking about 15 % of the frame against empty sky, which shrinks the giant. FIX: put the camera near the plinth foot (about `local_dir(-7,8,ZS+1.4)`) with a 14–16 mm lens, keep the pilgrims in the lower foreground through the tilt, and end with the statue filling the frame top to bottom.
- [major] Shot 7 (coda): the fallen colossus, the coda's subject, is cut off at the bottom edge and lies in shadow, so the standing stumps read as the hero. A white box intrudes at bottom left. 5 s is too short for the tonal turn. FIX: raise the camera to ZS+28 and aim at the ruin's centre, and extend to 7 s (trim crown to 7 s).
- [major] Composition monotony: the statue is dead centre in shots 2–7. In shots 2 and 3 it is a tiny figure in mid-frame (2 % to 4 %), so two consecutive shots carry the same information. FIX: in shot 2, either go longer (200 mm) or put the statue on the right third against the sunrise. In shot 3, place it on a third with the moored ships as the foreground.
- [minor] Shot 1 (predawn) repeats the opening grammar of films 01 and 07: a lone boat centred on flat water (see Cross-cutting).

## 07 Lighthouse of Alexandria — score 7/10
- [major] Shot 7 (pullback): in 6 s the camera climbs from G+112 to 800 m and travels about 1.8 km. Bezier peak speed is several hundred m/s, so the tower collapses to a dot in about 2 s. The closing frame (0133) has no horizon. FIX: end key around `(380,900,380)` with the target `(0,-200,40)`, and run it 8 s by trimming beacon to 6 s.
- [minor] Shot 6 (beacon): an 8 s, essentially static 135 mm hold where 0016, 0096 and 0177 are identical. FIX: trim to 6 s, or add a slow 2 m lateral drift for parallax between the boat and the tower.
- [minor] Shot 5 (ignite): the end frame (0177) crops the fire at the bottom edge, and that fire is the event of the shot. FIX: end target z G+103.5.
- [minor] Shot 4 (ramp): a static 50 mm shot where the keepers walk out of frame left and a dark rock wedge weighs on the lower right. FIX: pan the target −4 m in y over the shot to follow the lead donkey, and cull the rock.
- Shots 1 (open sea), 3 (tiers) and 2 (aerial) are strong: well-balanced boat and tower, and a motivated crane up the tiers.

## 08 Walls of Babylon — score 7/10
- [major] Shots 3→4: shot 3 (lions) already shows the full Ishtar Gate frontally for 10 s while barely moving (14 m over about 120 m). So shot 4's "gate_reveal" reveals nothing, and its end frame (0221) is unbalanced, with the gate pushed left. FIX: in shot 3, aim along one frieze wall (target about `(-8,90,3)`, 50 mm) so the gate is off-frame or tiny. Save the frontal gate for shot 4, ending with the target x=0.
- [major] Shot 5 (glaze_macro): the 55→85 mm push ends (0177) with the dragon chopped up: head on the left edge, legs and tail cut off, no clear subject. FIX: end on the head and horn only, placed on the right third (end target `head` + `(0.2,0,0.1)`), or keep 55 mm so the whole mušḫuššu stays in frame.
- [minor] Shot 1 (aerial): 120 m of travel at about 600 m in 8 s is near-static, and there is no sky. Shot 7 ends on almost the same frame. The bookend is fine, but the film opens without motion. FIX: add a 100 m descent and include a sky band (target z +60).
- [minor] Shot 7 (pullback): the gate, the film's subject, is clipped by the bottom-left edge at 0133. FIX: lower the end target y to −480.
- Shots 2 (military road) and 6 (through the arch) are well conceived: strong one-point depth and good reveals.

## Cross-cutting issues (toolkit-level, affect several films)
- **Formulaic openings and closings.** Films 01, 06 and 07 open on a lone boat centred on flat water. Films 02, 04, 05 and 08 open on a near-static high aerial. Six of the eight films (01, 02, 04, 05, 07, 08) end on an aerial "pullback", and in four of them it is a 5–6 s shot that is too short to land. FIX: vary the closing grammar (crane-down, slow push to silhouette, fade on a detail). Make the closing shot at least 7 s by borrowing from the preceding shot.
- **Near-static "moves".** Many shots travel less than 5 % of the subject distance (01/1, 02/1, 07/1, 07/6, 08/1, 08/3, 03/6), so they read as still frames. FIX: add a parallax check in `build_shot_cameras` that warns when |Δcam| / distance-to-target is below 0.08 for shots of 6 s or longer.
- **Bezier on multi-key target swings** produces incoherent mid-shot frames (04/3, 05/3) and rocket-fast centre sections (07/7). FIX: in `Shot`/`ease_keys`, add an option for eased ends with linear middles (`AUTO_CLAMPED` handles, or 'EASE_IN_OUT' per segment). Have the review pack always include the 50 % still, as it does now, and treat it as a gate.
- **Centre-framing everywhere.** The hero is almost always on the vertical centre line, and subject sizes repeat across adjacent shots. Encourage thirds placement and alternating scales (wide → medium → close) between cuts.
- **Uniform shot lengths.** Every shot runs 8–10 s, which gives a metronomic rhythm regardless of content. Vary 4–12 s by content: short for details and transitions, long for reveals.
- **Frame-edge crops of the hero at shot ends** (05/5–7, 06/7, 07/5, 08/5, 08/7, 01/3). FIX: a helper that projects the hero's bounding box with `world_to_camera_view` at the first, middle and last frame, and warns when it is outside 0.05–0.95 of the frame.
