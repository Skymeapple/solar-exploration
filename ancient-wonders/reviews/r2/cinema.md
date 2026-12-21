# cinema review — round r2

Method: I checked each film's r2 stills (sheet and the 960 px stills) against the `Shot(...)` camera keys in `scenes/NN_*.py`, and checked the "r2 changes" claims in each notes file against both.

## 01 Great Pyramid — score 7/10
r1 status: shot 3 sledge/statue now in frame (FIXED). Shot 1 sail tangent (FIXED), but the shot still reads as static (PARTLY). Shot 4 queens' pyramids now separate (FIXED). Shot 2 mid key and the blob tree (FIXED). The 5→6 jump cut (FIXED).
- [major] Shot 3: the notes say "45 mm, statue on the left third", but the code uses 24 mm and the statue sits at about 58 % of the frame width (0144). Its right shoulder overlaps the pyramid's left slope, so the two hero silhouettes merge. The time-caller is lost against the statue's legs. The camera moves at the sledge's speed, so the composition stays frozen for 12 s. FIX: change `A3a/A3b` from `- lt3*0.6` to about `+ lt3*2.5`, which moves the statue onto the left third and clears the pyramid to the right. Shorten the `C3b` travel by about 3 m so the move becomes a slow push rather than a matched follow.
- [major] Shot 1: `C1a→C1b` tracks the barge at its own speed. The pyramid stays at the same screen x in 0016, 0096 and 0177, and the barge is locked in frame, so the shot is still a still frame. It is also still the "lone boat on flat water" opening shared with 06 and 07. FIX: put `C1b` at `cam_from(B0 + bdir*B_SPEED*3, ...)` so the barge overtakes and crosses the frame, or open on the ibis skein.
- [minor] Shot 4: the pyramid is dead centre for all 7 s, the quarrymen are about 10 px tall, and two figures are cut by the left edge at 0014. FIX: offset the target about 40 m in x so the pyramid sits on the right third, and start nearer a bench face.
- [minor] Shot 5: the priests leave the bottom of frame by 0096. The end frame (0177) is bare geometry with the arris splitting the frame 50/50, so the scale cue is gone. FIX: end the target at z≈30 rather than 40, and shift the target so the arris falls on a third.
- [minor] Shot 6: the walkers are about 6 px dots (0331), and the sun disc touches the apex instead of slipping behind it. At 15 s this single move is a quarter of the film. FIX: move the walkers to fwd≈25 m, set the end target to z≈69.5, and consider 12 s, giving the extra 3 s to shot 4.

## 02 Hanging Gardens — score 7/10
r1 status: rack/dusk ending (FIXED: the dusk shot is a new SE crane-down). Shot 1 (PARTLY: it now descends, but the gardens are still illegible). Shot 5 group on the left third (FIXED at the start, but see below). Shot 2 wall plane (PARTLY).
- [major] Shot 5: the end frame (0221) has no walkers. The group thins at 0120 and is gone by 0221, and the right 55 % of the frame is black canopy. The shot ends on an empty path. FIX: key the camera end y to the group's position at t=10 minus about 6 m, so it moves at their pace. Cull the canopy within 3 m of the camera line on the east side.
- [major] Shot 1: Etemenanki is cut by the lower-left corner at 0016 and has left the frame by 0096. After that there is no focal point, only a uniform carpet of rooftops, and the gardens are a dark speck at 0177. FIX: set the end target to the gardens' block, about `(-60, 0, 25)`, and the end lens to 35 mm, so the green mass lands on a third.
- [minor] Shot 2: the right 30 % of the frame is still the blank wall and ledge. FIX: move the camera to `RW-6` and aim at `RW-32`.
- [minor] Shot 4: 0018 and 0108 are indistinguishable, because the 12 m dolly down a symmetric vault shows nothing passing. At 0199 the right 25 % is a blank pier. FIX: put a lamp niche or a passing figure in the first 5 s, and end 0.6 m further into the arch.
- [minor] Shot 7: the gardens are a low dark mass bottom-centre, and the foreground roofs take up the lower 40 % with no feature. The "glinting river" claimed in the notes barely registers. FIX: set the end camera z to about 22 (from 31) so the terrace silhouette breaks into the sunset haze, and the end target z to 24.

## 03 Statue of Zeus — score 6/10
r1 status: shot 5 face/heroic angle (PARTLY). Repetition (PARTLY). Shot 6 rack (PARTLY: a keyed rack exists, but the r2 notes' "85 mm" is false: the code uses 32 mm at f/0.14 with 1.4 m of drift, as the later deviation note admits). Shot 4 pool (FIXED). Shot 2 Nike on the top edge (NOT fixed: it still touches at 0199).
- [major] Shot 7 ends (0199) on nearly the same picture as shot 6 (0155): the same side, the Nike on the left, the head upper right, the same low key. The film's last 16 s show one image twice. The mid frame (0108) is a frame-filling dark mantle, which repeats 05/0132. FIX: end shot 7 wide and low behind the praying pilgrims (28 mm, camera z `Z+2.5`, target `head.z-3`), with the god towering over his worshippers. Or move shot 6 to the south aisle.
- [major] Shot 5: at the climax (0243) the god is about 35 % of the frame height and the face about 5 %, while keystoned columns and beams dominate. The reveal lands small. FIX: end camera x 0.6 instead of 1.9, a 28 mm lens, and target `head.z-1.0`.
- [major] Shot 5 has no clean intermediate beat. The start (0022) is clutter: a lampstand diagonal, a cropped lion and a glowing box panel. The middle (0132) is mantle with the face clipped at the top edge. FIX: add a t=5 key that holds the target on the chest, and start on the lion with the lampstand culled.
- [minor] The 3 and 5 end frames are still both axial, centred, low angles between converging colonnades.
- [minor] Shot 6: f/0.14 gives a miniature look, and 0014 is nearly the same as 0155. FIX: 50 mm from about 17 m at f/1.4, with 3 m of lateral travel.
- [minor] Shot 2: FIX: set the end target to `ENT_TOP+0.3`.

## 04 Temple of Artemis — score 7/10
r1 status: shot 3 swing (PARTLY: the end lands, but the midpoint is still roof). Shot 7 zoom and cypress (FIXED: now a 35 mm crane-down). Shot 2 stems (NOT fixed). Shot 6 rush (FIXED). Shot 5 beam (PARTLY).
- [major] Shot 2: after the rack, defocused stems still cross the centre columns and the left pediment (0084, 0155). A 0.4 m shift is too little at 85 mm. FIX: raise `side_` to about 1.2 m, or cull reed stems within 4 m of the camera inside the façade's view cone.
- [major] Shot 6: at the end (0199) the cult statue is about 10 % of the frame height, the naiskos pediment is clipped by the top edge, and half the frame is flat grey wall. The interior arc's destination is too small. FIX: end at 60 mm, or at x≈2, with the target `Z0+3.5`.
- [minor] Shot 7 end: the stoa roof in the foreground slices across the krepis, and the altar fire is half cut by the bottom edge. FIX: end camera z 16, target z 13.5.
- [minor] Shot 3: the midpoint (0120) is still half stoa-roof diagonal. FIX: reach z≈12 by the t=3 key.
- [minor] Shot 1: the temple is about 3 % of the frame for all 8 s. FIX: end the lens at 70 mm.
- [minor] Shot 5: the end frame (0243) is centred on a blank pier, and the promised volute is absent. FIX: raise the end target about 2 m toward a capital.

## 05 Mausoleum — score 6/10
r1 status: shot 5 decapitation (FIXED, but the building is now cropped at the bottom). Shot 7 clipped closing (NOT fixed). Shot 6 sun and base (PARTLY). Shot 1 (PARTLY: 50 mm, but the horizon is still pinned to the top edge). Shot 3 keystone (PARTLY).
- [major] Shot 7: the closing frame (0177) again has the Mausoleum lower left with its podium cut by the bottom edge. The quadriga merges with the houses behind it. This is a "sunset" shot with no sky or sun, and about 75 % of the frame is repeated houses. FIX: set `c7b` z to about 22 and aim at `(0,0,40)`, so the quadriga breaks the skyline against the dusk sky, with the whole building on the left third.
- [major] Shots 1→2: 01/0177 and 02/0108 are almost the same frame (an elevated, frontal, centred tomb over the city at 50 mm), so the cut reads as a jump cut. FIX: start the shot-2 crane at street level with houses and figures as foreground on the left third, or turn shot 1's end key to the harbour side.
- [major] Shot 3 end (0177): a keystoned look-up, with the pteron and roof cut by the top edge. FIX: end camera at `(48,-58,1.7)`.
- [minor] Shot 5: the podium is off the bottom of frame and the quadriga is near the top. FIX: radius about 75 m, or a 28 mm lens.
- [minor] Shot 6: the base is flush with the bottom edge at 0199. FIX: end target z 44.0.
- [minor] Shot 1: no sky band. FIX: end target z 45.

## 06 Colossus of Rhodes — score 6/10
r1 status: shot 4 scale (PARTLY). Coda (PARTLY: the ruin is now in frame, the white box is gone, and it runs 8 s). Monotony (PARTLY: shots 2 and 3 are on thirds, shots 4–6 are still centred). Shot 1 (PARTLY: towers frame it, but it is still a lone ship on flat water).
- [major] Shot 4: 0022 still opens on a blank plinth face. The pilgrims are gone by 0132, which is again a small statue against empty sky. The end (0243) is shot from 20 m up with the statue cut at the ankles, so it reads as an aerial, not a scale shot. The code comment's "pedestal cornice to crown" is not what renders. FIX: keep the camera low and back (`local_dir(-20,45,ZS+4)`, 15 mm) and end the target at about `ZS+18`, so the pilgrims, pedestal and crown share the frame.
- [major] Shot 7: the sunlit white pedestal is the largest and brightest element, and the fallen bronze lies in shadow on the left. A 12 m descent at about 90 m barely changes the frame. FIX: aim at `ruin_c`, push the pedestal to the right edge, end at z≈ZS+8 with a 35 mm lens, and add a low rim light on the body.
- [major] Shot 3: the statue is about 12 % of the frame height, over a frame 70 % filled by blank box houses. It repeats shot 2's information. FIX: lower the camera so the rooftops are a thin band, or replace the shot with a deck-level harbour shot.
- [minor] Shot 2: a 10 s, 150 mm hold with about 6 m of travel at about 500 m. The light change carries it, but trim it to 7 s and give the time to shot 4.
- [minor] Shot 6's end (a small statue left of centre over the town) repeats shot 3's scale.

## 07 Lighthouse of Alexandria — score 7/10
r1 status: shot 7 speed (FIXED: the tower stays readable at about 8 % of frame height). Shot 6 (PARTLY: trimmed to 6 s, but the 2 m drift at about 3 km is invisible). Shot 5 fire crop (FIXED). Shot 4 (FIXED by the reframe).
- [minor] Shot 7: the closing image has the horizon almost on the top edge, with no night sky. It is still a rising pull-back, the same grammar as film 08's ending. FIX: end the target at z≈120 so the sky takes the upper third.
- [minor] Shot 6: 0012, 0072 and 0133 are identical. Either call it a locked-off hold or truck about 25 m so the mast slides against the tower.
- [minor] Shot 4: 11 s with about 0.9 m of camera travel. It is dim, and the ramp walls fill both lower corners. FIX: trim to 9 s.
- [minor] Shot 1: 8 s of near-static 85 mm. The opening is still a lone boat on water (cross-cutting).

## 08 Walls of Babylon — score 7/10
r1 status: shots 3→4 (FIXED). Shot 5 macro (FIXED: the head on the right third leads into the frame). Shot 1 (PARTLY: the 100 m descent is added, but there is still no sky band). Shot 7 (NOT fixed, and now worse).
- [major] Shot 7: the closing crane leaves the gate as a sliver of crenellations on the bottom edge (0199). The film's subject exits, and the final image is generic city plus Etemenanki. It nearly duplicates shot 6's end, with Etemenanki at the vanishing point of the processional axis. No river is visible, despite the comment. FIX: end at `G((16,95,45))` so the whole gate sits in the lower third, aimed at about `(-200,-700,0)` so the river enters at the left.
- [minor] Shot 4 end (0221): the arch base and the crowd are cut by the bottom edge. FIX: end target z 13.5.
- [minor] Shot 5 end: the top 55 % of the frame is blank brick. FIX: end target z at `head-0.25`.
- [minor] Shot 1: the horizon is pinned to the top edge.

## Cross-cutting issues
- **Openings are unchanged in kind.** Films 02, 03, 05 and 08 open on descending high aerials, and films 01, 06 and 07 open on a boat on flat water. Only 04 differs.
- **Closings: FIXED in length** (all are at least 7.5 s) **and mostly in grammar.** Four films now close on a crane-down (01, 02, 04, 06), which is the new formula to watch. Three closings still fail on framing: 05/7, 06/7 and 08/7.
- **Toolkit guards not implemented.** `lib/wonders.py` has no `world_to_camera_view` frame check and no parallax warning, and `ease_keys` is unchanged. End-frame crops persist in 05/3, 05/7, 06/4, 08/4, 08/7, 04/6 and 04/7. Matched-speed follows (01/1, 01/3, 02/5) freeze or lose their subjects.
- **Centre framing persists** in 01/4–6, 04/6–7, 05/2, 05/5–6, 06/4–6 and 08/4, 08/6. Shot lengths now vary (5.5–15 s): FIXED.
- **The notes are not reliable on camera claims.** 01 ("45 mm, statue on the left third": the code is 24 mm and the statue is at 58 %), 03 ("85 mm rack": the code is 32 mm), 06 shot 4 ("pedestal cornice to crown": it renders cut at the ankles) and the 06 shot-3 code comment ("galleys in the foreground": they are gone) all disagree with the stills or the code.
