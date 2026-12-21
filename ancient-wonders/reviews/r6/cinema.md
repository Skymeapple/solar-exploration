# cinema review — round r6

Method: I read all eight r6 contact sheets. I opened full-size stills wherever framing, edges or headroom mattered: 01/3 (0221), 01/4 (0120), 01/6 (0309), 02/7 (0188), 03/2 (0108, 0199), 03/4 (0108), 03/7 (0221), 04/7 (0199), 05/2 (0018), 05/7 (0177), 06/4 (0022, 0243), 06/5 (0177), 06/7 (0177), 07/2 (0120), 08/3 (0199), 08/4 (0221) and 08/7 (0199). I checked every r5 item against the stills and the "Round-6 changes" sections of the notes; where the two disagree I went by the stills. I did not run `lib/motion_check.py`; its figures below are the builders' tables. `post/post.py` cuts hard between shots, fades from and to black only at the head and tail, and applies a vignette of 0.22–0.28. None of that changes framing. The per-shot `exposure`/`shadow_tint` entries are a light matter and do not affect my scores.

## 01 Great Pyramid — score 8.5/10
r5 status: shot 6 FIXED. The end frame is no longer symmetric: the pyramid sits right of centre (apex x ≈ 0.55), all three queens are whole on the left (x 0.12–0.38), and the walkers are split at x 0.37 and 0.62 (0309). Shot 3 PARTLY. The camera now has 2 m of lateral travel, but the pyramid still does not move (apex x ≈ 0.63 at all three stills) and the camera's move is only 1.3 %.
- [minor] Shot 3 (0020→0221): 10 s that read as a locked-off frame. Only the crowd and the statue's 5.7 % drift give it life. FIX: take C3b's lateral offset from 7.5 m to 12 m east and add a 1.5° pan that follows the sledge, so the pyramid drifts at least 4 % of the frame width against the statue.
- [minor] Shot 6 end (0309): the third queen's right slope meets the main pyramid's left base corner at x 0.37, so the two masses merge. FIX: open the end lens from 25 to 24 mm and raise the end camera 1 m. That drops the horizon slightly and leaves a sliver of sky between them. If it does not, accept the overlap as a depth cue.

## 02 Hanging Gardens — score 8.5/10
r5 status: shot 7 FIXED, and better than the move I proposed. From the wall-walk, the merlon row and its shadow stripes recede as a leading line on the right into the gardens, which stand as a silhouette against the sunset over the middle two thirds (0188). The dead facing slab is gone.
- [minor] Shot 7 end (0188): the lower-left quarter (x 0–0.5, y 0.72–1.0) is still a cluster of plain, untextured parapet and roof boxes, the nearest of them in soft focus. FIX: move the end target 3 m left (x −30 → −33). The receding merlons then take more of the frame and the boxes less. Alternatively, put one lamp-bearer on the wall-walk at x ≈ 0.78, 8 m from the lens.

## 03 Statue of Zeus — score 8.5/10
r5 status: shot 4 PARTLY. The feet, hem and throne legs are gone, but see below. Shot 7 FIXED: the god stands whole at x ≈ 0.6 with the ceiling coffers above him, the orans pilgrims sit lower left, and the base relief is whole (0221).
- [minor] Shot 4 (0018–0199): the top edge now cuts the two gold throne lions at the ears (x 0.27 and 0.80, 0108). This is the same accidental-sliver problem one element further down. FIX: lower both aim keys a further 0.15 m (Z−0.35/Z−0.3 → Z−0.5/Z−0.45), so the edge cuts cleanly through the lions' chests. Alternatively, raise both keys about 0.6 m and show the lions whole.
- [minor] Shot 2 mid (0108): the Nike's wing tips are 8 px (2 %) below the top edge, so they are tangent to the frame. The push is also strictly frontal and centred for its whole length. FIX: lift the middle aim key 0.5 m, or ease the lens 1 mm wider at the middle, so the acroterion keeps at least 6 % headroom throughout. A 0.8 m lateral drift would also stop the push being mirror-symmetric.

## 04 Temple of Artemis — score 9/10
r5 status: shot 7 FIXED. The rising dolly from 17 to 23 m puts the court roof clearly below the stylobate, with the steps visible between them. The fire is at x ≈ 0.62, the acroterion has about 10 % headroom, and the facade and the court now read as two masses (0199). Shot 6 FIXED: the naiskos settles at x ≈ 0.44 with the lampstands at 0.55 and 0.74.
- [minor] Shot 7 end (0199): the court stoa's left end (x 0.38–0.44) sits right over the knot of figures at the temple steps, and its dark doorway at x 0.39 is a hard black notch. FIX: end the dolly 2 m further east, so the stoa corner clears the figures, or light that doorway.

## 05 Mausoleum — score 8/10
r5 status: shot 2 [major] FIXED. Seen from the avenue, the precinct wall is now a receding diagonal, the propylon porch stands to the right, and the tomb is the dominant object (0018). Shot 5 FIXED: the tomb is on the left third at the start and end frames. Closing rhyme with 04 FIXED: shot 7 is now a rising push-in. Opening NOT changed; it is still a descending aerial.
- [minor] Shot 7 end (0177, and the last frame will be tighter): the climax subject is small and centred. The quadriga is about 8 % of the frame width at x 0.5, above a symmetrical cropped pteron, so the shot reaches its end smaller than shot 6 showed it. FIX: end the lens at 55 mm (from 42) with the end aim at z 44 (from 41), so the quadriga is about 15 % of the width with the pyramid steps under it. Alternatively, offset the end aim 4 m camera-right, so the quadriga sits at x ≈ 0.4 and the dusk sky opens to the right.
- [minor] Shot 2 start (0018): a tall blank white house still fills the right edge (x 0.94–1.0). The notes say a further 2° turned it out, but the still shows it. FIX: start aim 281° → 278°, or hide that house in the shot-2 camera's view by name.
- [minor] Opening (cross-cutting): four of the eight films still open on a descending aerial (02, 03, 05, 08). FIX: as in r5, a 2 s 85 mm hold on the tomb from the harbour hill before the existing pull-out. This is optional before the final render.

## 06 Colossus of Rhodes — score 8.5/10
r5 status: shot 4 FIXED at the start. The near group shows to the waist, the pointing pilgrim (Pil8) is at x ≈ 0.28, the woman points up too, and the crown has 8 % headroom (0022).
- [minor] Shot 4 end (0132→0243): the 20° pan carries the pilgrims out of frame by the middle of the shot. The last 5 s are a centred statue (x 0.56) in about 70 % empty sky, so the scale cue is gone when the cut comes. FIX: cut the pan to about 12°, or move the Pil group about 6 m along the pan direction, so the pointing pilgrim is still at x ≈ 0.15–0.2 in the end frame.
- [minor] Shot 7 end (0177): a flat, sunlit white box house (x 0.09–0.28) is the brightest and highest-contrast area in the frame, and it competes with the dark teal fallen head (x 0.28–0.45). FIX: give that house the town's roof and a warmer wall (#C9B49A), or remove it from the shot-7 view.

## 07 Lighthouse of Alexandria — score 8.5/10
r5 status: shot 2 PARTLY. The two merchantmen are there and their sails face the camera, but at preview they are about 15 px tall (about 20 px final), so they read as specks in a still large dark lower half (0120). Shot 6 FIXED: the tower drifts from x 0.38 to 0.30 with the truck.
- [minor] Shot 2: FIX: bring both merchantmen about 40 % nearer the drone's path, for example starts (520,150) → (600,260) and (330,340) → (420,420), so each is about 35–40 px tall in the final frame and they work as depth markers.

## 08 Walls of Babylon — score 8.5/10
r5 status: shot 4 FIXED (the lion relief that made the yellow blob is out of frame at 0221). Shot 2 start FIXED by light: the left wall is now a readable mid-brown, not a black slab. The camera move I asked for was correctly declined, because the camera is already on the centreline.
- [minor] Shot 3 end (0199): one gold standard disc is cut by the top edge at x 0.46, an accidental tangency in an otherwise strong crowd foreground. FIX: lower that standard 0.6 m, or move its bearer 1 m back so the disc sits fully in frame.
- [minor] Shot 4 end (0221): the crowd now shows only from the head to the knee along the bottom 12 %. It holds, but it is weaker than the r5 frame. FIX: end camera 0.5 m lower, or aim 0.3 m lower.

## Cross-cutting issues (toolkit-level)
- **The EDGE check is NOT done.** `lib/motion_check.py` still has no test for fragments at the frame edge, and every remaining nitpick in this round is one: 03/4's lion ears, 03/2's Nike tips, 08/3's standard, 05/2's house. FIX (after the final render is acceptable): for any object whose screen-space bounding box crosses a frame edge by less than 15 % of its own size at the first or last frame, print `EDGE <name> <edge> <%>`.
- **Centre-weighted holds:** down to 03/2 (a frontal temple, acceptable), 05/7's end and 06/4's end. 08/4 is justified.
- **Openings:** 02, 03, 05 and 08 still all open on a descending aerial. I accept the reasons given for 03 and 08. This is a series-level sameness, not a fault in any one film.
- **The notes over-claim once:** 05 shot 2 ("the blank house… was turned out"); it is still at the right edge of 0018.

## Scores
| Film | r5 | r6 | Status | [major] left |
|---|---|---|---|---|
| 01 Great Pyramid | 8 | 8.5 | READY | none |
| 02 Hanging Gardens | 8 | 8.5 | READY | none |
| 03 Statue of Zeus | 8 | 8.5 | READY | none |
| 04 Temple of Artemis | 8.5 | 9 | READY | none |
| 05 Mausoleum | 7.5 | 8 | READY | none |
| 06 Colossus of Rhodes | 8 | 8.5 | READY | none |
| 07 Pharos | 8.5 | 8.5 | READY | none |
| 08 Walls of Babylon | 8.5 | 8.5 | READY | none |
