# cinema review — round r3

Method: For every film I read the r3 contact sheet (frames at 8/50/92 % of each shot) and opened the full-size stills wherever framing or crop mattered (01/3, 03/5, 03/7, 04/6, 05/3, 05/7, 06/4, 08/4, 08/7). I checked each r2 item against the stills and against the `W.Shot(...)` keys in `scenes/NN_*.py`, and did not rely on the notes. When the three stills of a shot are near-identical, I treat the shot as reading static on screen, whatever the keyed travel.

## 01 Great Pyramid — score 7/10
r2 status: shot 1 NOT fixed (the barge is still locked in frame). Shot 3 PARTLY (the statue no longer overlaps the pyramid, but there are new problems). Shot 4 FIXED (the quarry crane-out is a good move). Shot 5 FIXED (priests stay in frame, the arris is at about 37 %). Shot 6 FIXED (12 s, walkers readable, the sun goes behind the apex).
- [major] Shot 1 (0016/0096/0177): the barge's stern sits at x≈300→310→265 px, so it does not overtake, contrary to the notes. `C1b` trucks `B_SPEED*3` **and** the orbit angle swings 156→164°, and together these cancel the barge's 13.6 m of travel. Its bow is also cut by the right edge at 0177. FIX: hold the camera near `cam_from(B0, 152, 56, 5.5)` for both keys, and freeze the aim (`A1b = A1a`). At 50 mm and about 50 m, the 13.6 m of travel then crosses about 35 % of the frame. Start the barge so its bow enters frame right at t≈1 s.
- [major] Shot 3 (0024–0265): the statue is the shot's subject, but it sits at about 87 % of the frame width, about 12 % of the frame height, seen from the back, with the sledge cut by the right and bottom edges. The three stills are almost identical (2.5 m of push at 18 mm reads as nothing). FIX: move the camera to `S3 - hd3*12 + lt3*17 + (0,0,2.4)`. Use 28 mm and aim so the statue sits at about 68 % and the pyramid at about 25 %. Lengthen the push to about 6 m (`C3b = S3 - hd3*6 + lt3*15`).
- [minor] Shot 2 end (0221): the valley temple is cut by the bottom edge. FIX: raise the end target to z≈58, or pull `C` back 15 m.
- [minor] Shot 4 end (0221): the pyramid is dead centre and the queens' pyramid is clipped by the right edge. FIX: shift the end target about 35 m east so the pyramid sits on the left third and the queens clear the frame.

## 02 Hanging Gardens — score 7.5/10
r2 status: shot 5 PARTLY (the walkers stay in frame). Shot 1 PARTLY. Shot 2 FIXED. Shot 4 FIXED (water-carrier, lamp niches, and the end steps out to the relay). Shot 7 FIXED (the terrace silhouette breaks the haze).
- [major] Shot 5 (0020/0120/0221): the camera now matches the walkers' pace exactly, so for 10 s it shows the same three backs in the same place. It is a frozen frame, and the walkers never show a face. FIX: stop matching their speed. Start about 3 m behind the group and let them walk away (camera y travel ≈ 40 % of theirs), or arc 25° to their east side so the faces turn in profile in the last third. Trim the shot to 8 s.
- [minor] Shot 1 end (0177): the gardens are still a dark patch about 4 % of the frame wide. The aerial shows the city, not the wonder. FIX: end at 50 mm, target `(-60, 0, 20)`, with the camera 150 m nearer the palace.
- [minor] Shot 2: the three stills are nearly identical (a 7 s hold). Acceptable, but a 4 m truck along the quay would let the shaduf slide against the far wall.

## 03 Statue of Zeus — score 6/10
r2 status: shot 7 repeating shot 6 FIXED in letter, but shot 7 now repeats shot 3. Shot 5 PARTLY (the god now fills the frame height at 0243; good). Shot 5 intermediate beat FIXED (lion and frieze open, chest hold). Shot 6 NOT fixed (static). Shot 2 FIXED (the Nike clears the top edge).
- [major] Shot 7 end (0199) is almost the same image as shot 3 end (0155). Both are axial, centred, eye-level views of the statue between converging colonnades from the east. The film closes on its own threshold shot. The head also touches the top edge, and the praying pilgrims are cut by the bottom-right corner. FIX: as asked in r2, go wide and low *behind* the worshippers, off axis: camera `(7.0, -3.2, Z+1.2)`, 24 mm, target `(head.x, 0.4, head.z-2.5)`. Three pilgrims silhouetted in the lower-left third, with the statue on the right third and full height with headroom.
- [major] Shot 6 (0014/0084/0155): the three stills are identical. With 2.4 m of lateral travel at 17 m and 40 mm there is no parallax, and no rack shows at preview. Seven seconds of a still image right before a static closing. FIX: 6 m of lateral travel (`y 0.7 → 6.7`) and a slight rise (+1.5 m), so the Nike slides across the head. Make the rack the event: hold focus on the Nike to frame 60, then rack over 30 frames.
- [minor] Shot 5 end (0243): the face is in shadow and about 12 % of the frame height, under a keystoned ceiling. FIX: end the lens at 35 mm, with the end target `head.z-0.6`.
- [minor] Shot 3 (0014): two dark blank jambs take about 45 % of the frame. That is fine as a door wipe, but trim to 6 s.

## 04 Temple of Artemis — score 7.5/10
r2 status: shot 2 FIXED (a clean clump → pan → rack onto the facade; the best transition in the series). Shot 6 FIXED (the naiskos and statue read; the statue is about 30 % of the frame height). Shot 7 FIXED (the stoa roof is clear, the fire is in frame). Shot 3 PARTLY. Shot 1 PARTLY. Shot 5 NOT fixed.
- [major] Shots 4→5: 04/0133 and 05/0022 are the same picture (sculpted drums and white shafts in raking light, at eye level). The cut reads as a jump cut, and the end of shot 5 (0243) is still a blank central shaft with the volutes pushed to the upper left. FIX: open shot 5 looking *up* (target z `Z0+14`, 16 mm) from the start, and end with a capital and volute on the right third: end target `(-20, -6.5, Z0+17)`.
- [minor] Shot 1 (0177): even at 70 mm the temple is a 40 px block, and the hill dominates. FIX: aim the end target at the temple, `(-40, 0, 10)` (it is now at 6), with the camera 200 m nearer.
- [minor] Shot 3 mid (0120): the stoa roof still takes the lower 30 % of the frame. FIX: at the t=3 key, put the camera at z 16.
- [minor] Shot 6 end: the pediment apex touches the top edge and the naiskos base is cut. FIX: end target `Z0+5.6`.

## 05 Mausoleum — score 7/10
r2 status: shot 7 FIXED (the whole building is on the left third, the quadriga is against the sky; a proper closing). Shots 1→2 FIXED (the cut to street level is a real change of scale). Shot 3 NOT fixed. Shot 5 NOT fixed. Shot 6 PARTLY. Shot 1 NOT fixed.
- [major] Shot 3 end (0177): the pyramid roof and the quadriga are still cut off by the top edge, and the frame is strongly keystoned. The end key `(50, -46, 1.7)`, 24 mm, aiming at z 21 does not fit a 45 m building at about 70 m. FIX: end camera `(60, -70, 1.7)`, target z 24, 24 mm, with lens shift_y +0.15 instead of tilt.
- [major] Shot 5 (all three stills): the podium is cut at the bottom and the quadriga sits near the top edge. The 7 s orbit centres a building it never shows whole. FIX: radius 75 m (from about 60), target z 26.
- [minor] Shot 2 (0018–0199): nine seconds that read static, and the grey retaining wall takes about 25 % of the lower right. FIX: put the walkers nearer (8–15 m) and truck 8 m laterally rather than forward.
- [minor] Shot 3 start (0016): a blank pier fills the centre-right 35 %. Move `PRE_X1+6.5 → +9`.
- [minor] Shot 1: still no sky band. Raise the end target to z 120.

## 06 Colossus of Rhodes — score 7/10
r2 status: shot 4 FIXED (low 15 mm hero frame; the pedestal, statue and pilgrims share the frame). Shot 7 FIXED (35 mm on the ruin, the pedestal at the edge). Shot 3 FIXED (the 210 mm deck-level shot through the rigging is the best new image in r3). Shot 2 FIXED (7 s). Shot 6 NOT changed.
- [major] Motion: in shots 1, 2, 3 and 5 the three stills are near-identical, and shot 4 changes little over 14 s. Of 60 s, about 42 s read locked off. Several holds would be fine, but this many makes the film a slideshow. FIX: shot 1, truck 20 m sideways (`x 438→420`) so the towers slide against the ship. Shot 3, a 12 m boat drift (`c3 + (-12, 8, 0.4)`) so the mast crosses the statue. Shot 4, trim to 11 s and widen the arc (`local_dir(-38,…) → (-18,…)`).
- [minor] Shot 4 (0028): the raised hand touches the top edge. FIX: start target `ZS+17.5`.
- [minor] Shot 1: it is still a ship on flat water (see cross-cutting).

## 07 Lighthouse of Alexandria — score 7.5/10
r2 status: shot 1 FIXED (a new shore opening, distinct). Shot 6 FIXED (the mast slides past the tower). Shot 4 FIXED (trimmed). Shot 7 PARTLY (it arcs now, but the sky is not a third of the frame).
- [minor] Shot 7 (0199): the sky is about 18 % of the frame and the lantern sits about 20 px under the top edge. The tower body is dark and cut by the bottom edge. FIX: target z 110 (from 90) and camera z 150.
- [minor] Shot 1: the tower is dead centre and static for 9 s (5 m of travel at about 350 m). FIX: offset the target about 40 m so the tower sits on the right third, and truck 15 m.
- [minor] Shot 5 (0014): the opening is near-black silhouettes for about 2 s. Lift the twilight exposure by +0.5 EV for frames 1–40.

## 08 Walls of Babylon — score 7.5/10
r2 status: shot 7 PARTLY (the gate is back in frame, but it is cut at the bottom and no river is visible). Shot 4 NOT fixed. Shot 5 FIXED (whole dragon → head). Shot 1 PARTLY (there is a sky band, but the shot is static).
- [major] Shot 7 end (0199): the gate sits in the lower third but is cut by the bottom edge through its arch, seen from the rear-top. The upper 40 % of the frame is blank sky, and Etemenanki on the left third has the street axis aimed at it, the same as the end of shot 6. FIX: end camera `G((40, 140, 55))`, aimed at `G((0, 0, 8))` blended 60/40 with Etemenanki, so the gate's whole north face is on the right third and the tower on the left third. 28 mm.
- [minor] Shot 4 end (0221): the arch base and crowd are still cut at the bottom. The 0120 frame is the better ending. Hold the camera from t=7, or end the target at z 11.
- [minor] Shot 1: the 100 m descent at 400 m is invisible across the three stills. Make it a 20° lateral arc.
- [minor] Shot 3: the top 35 % is blank glazed wall above the lions, and the crowd hides most of the lions. Lower the camera to 1.2 m and aim 0.5 m higher.

## Cross-cutting issues (toolkit-level)
- **Openings are still formulaic.** 02, 03, 05 and 08 open on a descending city aerial, and 01 and 06 on a lone ship on flat water. Only 04 (reeds crane) and 07 (shore) are different. FIX: change at least two. For example, 03 could open at ground level on the Alpheios bank or the stadium tunnel, and 05 on a harbour quay with the tomb over the masts.
- **Closings converge on the crane-down**: 02, 04, 05 and 06, plus 01's push-down. Vary one, for example 04 ending on a lateral dolly along the dusk facade.
- **Static shots are now the main weakness.** About 20 of 56 shots show near-identical 8/50/92 % stills: 01/1, 01/3, 02/2, 02/5, 03/6, 05/2, 06/1–3, 06/5, 07/1, 08/1 and others. Add a toolkit guard in `lib/wonders.py`: for each shot, project 3 scene points per key with `world_to_camera_view` and warn when the subject moves less than 5 % of the frame width between the first and last key. The same pass should flag subject bounds outside [0.02, 0.98], which would have caught 01/3, 03/7, 05/3, 05/5 and 08/7. Neither guard exists yet.
- **The notes still over-claim**: 01 shot 1 ("the barge overtakes", it does not), 01 shot 3 ("slow push", it is invisible), 03 shot 6 (rack), and 05 shot 3 ("end re-aimed", still cropped).

## Scores
| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 7 | 7 |
| 02 Hanging Gardens | 7 | 7.5 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 7 | 7.5 |
| 05 Mausoleum | 6 | 7 |
| 06 Colossus of Rhodes | 6 | 7 |
| 07 Pharos | 7 | 7.5 |
| 08 Walls of Babylon | 7 | 7.5 |
