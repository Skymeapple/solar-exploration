# cinema review — round r4

Method: I read all eight r4 contact sheets (frames at 8/50/92 % of each shot) and opened full-size stills where framing, crop or motion mattered: 01/3 (0144), 02/4 (0199), 02/7 (0188), 03/4 (0108), 03/6 (0014 against 0155), 04/5 (0243), 05/2 (0108), 05/7 (0177), 06/1 (0096), 08/4 (0221) and 08/7 (0199). I checked each r3 item against the stills and the `W.Shot(...)` keys in `scenes/NN_*.py`, not the notes alone. I read `lib/motion_check.py` but did not run it. Where its figures are quoted, they come from the builders' notes. Where those figures disagree with what the stills show, I judged by the stills. A shot whose three stills are near-identical I treat as reading static, whatever travel is keyed.

## 01 Great Pyramid — score 7.5/10
r3 status: shot 1 FIXED (the barge's stern moves from about 25 % to 49 % of the frame width and the bow exits right; the pyramid holds the left third). Shot 3 PARTLY (see below). Shot 2 end FIXED (the valley temple is clear of the bottom edge). Shot 4 end FIXED (the pyramid is left of centre and the queens' pyramids are whole).
- [minor] Shot 3 (0024/0144/0265): the three stills are almost the same frame. A 5.4 % move over 12 s reads as locked off, and only the haulers move. The statue is a dark back-three-quarter silhouette at about 27 % of the frame width and 35 % of its height. Its face never shows. Empty sky fills about 45 % of the upper left. The pyramid's right base corner and a sliver of a second pyramid are cut by the right edge (0144). FIX: move C3a 5 m toward `KingStatue` and drop it 0.8 m. Make `C3b = C3a + lt3*8` so the statue slides about 15 % across the pyramid face. Pan the end aim about 6 m left so the pyramid's right corner clears the edge by 3 % or more. Cut the shot to 10 s and give the 2 s to shot 6.
- [minor] Shot 6 end (0265): a symmetrical centred pyramid with a centred shadow is the most generic frame in the film. The walkers are 6 px figures. FIX: end target 25 m right of the apex, so the pyramid sits on the left 40 % and the shadow runs out to the right. Move the walkers 30 m nearer the camera.

## 02 Hanging Gardens — score 8/10
r3 status: shot 5 FIXED (the group walks away from a slower camera and the path opens ahead. Faces still never show, but the move now reads). Shot 1 FIXED (the garden block is about a quarter of the frame width at 0199). Shot 2 FIXED (the 7 m truck slides the shaduf against the wall).
- [minor] Shot 7 end (0188): the lower 40 % of the frame is a flat, featureless foreground roof slab. The garden silhouette, the closing image, is pushed into a band from 25 % to 60 % of the height. FIX: raise the camera 6 m and lower the end target 3 m, so the parapet line sits at about 80 % of the height. Alternatively put two figures with a lamp on the roof at 12–15 m to give the dead foreground depth.
- [minor] Shot 4 end (0199): the right 30 % is a plain brick wall at 1 m. FIX: end the camera 1.5 m further out of the doorway (−x) and pan 6° left. That keeps the vine as a right-edge frame but shows the relay and stair as the subject.
- [minor] Shot 6 is centred and locked for 5.5 s. That is acceptable for a rack, but put the ziggurat on the left third (pan 5° right) so the vine owns the right side and the two planes do not stack in the centre.

## 03 Statue of Zeus — score 7.5/10
r3 status: shot 6 FIXED (a real lateral move, the Nike slides off the chest, and the focus change is visible at full size). Shot 7 PARTLY (the low off-axis view behind the orans pilgrims is a real closing frame with headroom, but the statue is still framed by converging colonnades, close in kind to the end of shot 3). Shot 5 end FIXED (the face reads under the coffers). Shot 3 trim FIXED (6 s).
- [minor] Shot 4 (0018/0108/0199): the top edge cuts through the god's shins and feet, an amputation crop held for 9 s with almost no camera change. A standing priest also covers the right end of the base relief. FIX: drop the aim by about 0.6 m so the top edge sits on the footstool's upper moulding and the feet go out of frame cleanly. Alternatively widen to 24 mm and keep the feet whole. Move the priest 1.5 m right, off the relief, and add a 2 m lateral truck so the pool reflection slides.
- [minor] Shot 6 end (0155): the Nike, the subject of the rack, is cut at the waist by the bottom edge, and a blurred column fills the right 25 %. FIX: end the rise 0.6 m lower (or aim +0.5 m higher) so the Nike's base clears the frame, and stop the lateral travel 1 m earlier.
- [minor] Opening: still a descending aerial over the sanctuary, the same grammar as 02, 05 and 08 (see cross-cutting).

## 04 Temple of Artemis — score 8/10
r3 status: shots 4→5 jump cut FIXED (05/0022 looks steeply up at 16 mm against eye level at 04/0133. The end of shot 5, a forest of shafts rising to the Ionic capitals and the coffered ceiling, is one of the series' strongest frames). Shot 1 PARTLY (the temple reads at the end but is still small and centred under a dominant hill). Shot 3 mid FIXED (the stoa roof is now only a bottom-right diagonal). Shot 6 end FIXED.
- [minor] Shot 3 end (0221): the acroterion and pediment apex still touch the top edge. The notes admit this. FIX: end target z 13.5 (from 14.5), or add a +0.05 lens shift_y.
- [minor] Shot 1 end (0177): the temple is about 15 % of the frame width, dead centre, and the hill takes the left 40 %. FIX: end lens 85 mm and offset the target 25 m left of the temple, so the temple sits on the right third with the hill as a counterweight on the left.
- [minor] Shot 7 is still a symmetric crane-down onto a centred facade (see cross-cutting). FIX: change it to a 20 m lateral dolly along the dusk flank at 35 mm, ending with the facade on the left third and the altar fire on the right.

## 05 Mausoleum — score 7.5/10
r3 status: shot 3 FIXED (doorway to the whole tomb with headroom, mild keystone). Shot 5 FIXED (the whole building, podium to quadriga). Shot 3 start FIXED (the doorway frames the tomb). Shot 2 NOT fixed. Shot 1 PARTLY (a thin sky band only in the last third).
- [major] Shot 2 (0018/0108/0199): nine seconds that still read as a still image. The cypress moves from x 155 to 140 px and the tomb from 410 to 380 px, so the claimed 8 m truck is not visible. The grey retaining wall is still the biggest mass in the frame (centre to bottom right, about 25 %). The nearest walkers are about 30 px tall (about 25 m away), not 8–16 m as the notes claim. FIX: at 30 mm, make the truck lateral across the line of sight, 12 m (`(190,−62)→(178,−62)`), and add a foreground element at 3–5 m (the herder or two walkers crossing the frame). Swing the start azimuth 8° left so the retaining wall leaves the right half. Trim to 7 s and give the 2 s to shot 4.
- [minor] Shot 1 (0016/0096): the horizon touches the top edge for two thirds of the shot, and the tomb is about 8 % of the frame width. FIX: start the target at z 140 and ease it to z 80, so the sky band shows from frame 1.
- [minor] Shot 7 end (0177): the quadriga reads against the sky, but the tomb's left edge crowds into the hillside town and an empty paving strip fills the bottom right. FIX: pan 4° right so the tomb sits at 35 % of the width, and lower the end camera 3 m.

## 06 Colossus of Rhodes — score 7.5/10
r3 status: motion FIXED (shot 1 towers slide, shot 2 crane plus zoom, the shot 3 mast crosses the statue, shot 4 a 20° arc, shot 5 an orbit with a push). The slideshow feel is gone. Shot 4 top edge FIXED (the hand clears it). Shot 1 PARTLY (the ship is still on flat water, but the foreground galley adds depth).
- [minor] Shot 1 (0096/0177): the moored `Galley3` enters as a detached black hook (the aphlaston) at the right edge, with its hull barely in frame. For about 2 s it reads as an artefact. The horizon sits at about 52 % of the height, dead centre. FIX: move Galley3 6 m toward the camera and 2 m lower in frame so its hull leads the sternpost in. Raise the aim 1.5° so the horizon sits at about 60 % and the lower water is cut back.
- [minor] Shot 4 (0022–0243): at 15 mm the 33 m statue is only about 40 % of the frame height, and the lower 30 % is empty paving. The "scale" shot undersells the scale. FIX: go to 20 mm, move the camera 12 m nearer the pedestal and 0.5 m lower, and bring one pilgrim group within 6 m of the lens so the size ratio reads.
- [minor] Shot 7 (coda): 5 % move over 8 s at a high angle, with the pedestal cut by the right edge. That is acceptable for an epilogue, but a 6 m crane down would let the fallen head rise against the town and end the film on a motion.

## 07 Lighthouse of Alexandria — score 8/10
r3 status: shot 7 FIXED (sky about 37 %, the beacon near the right third, the Heptastadion lamps a leading line). Shot 1 FIXED (truck plus crane, tower on the right third). Shot 5 opening FIXED (the colonnade reads before the flame).
- [minor] Shot 1 (all stills): the lantern sits about 35 px under the top edge and the smoke plume is cut by the frame for all 9 s. FIX: end the target 8 m lower (or raise the camera 4 m) so the plume clears with about 8 % headroom.
- [minor] Shot 2 (0020–0221): the top 25 % is a flat, uniform mauve band with no horizon, and the Pharos is a small figure in the lower right. Compositionally the frame has no top. FIX: pitch down 4° so the far city meets the top edge (or the haze band is under 10 %), and push the end 15 % nearer the tower so it reaches about 20 % of the frame height.

## 08 Walls of Babylon — score 8/10
r3 status: shot 7 FIXED (the whole gate is on the right-centre, Etemenanki on the upper-left third, and the Processional Way is a diagonal between them, a proper closing). Shot 4 PARTLY (the arch is whole, but crowd heads are cut by the bottom edge and the crenellations are about 10 px from the top). Shot 1 PARTLY (a 20° arc is keyed, but the aim tracks with it, so the stills barely change). Shot 3 PARTLY (the lions clear the heads, but blank wall still fills about 28 % of the top).
- [minor] Shot 4 end (0221): the frame is tight at both edges, with crenellations at the top and a row of half-heads at the bottom. FIX: widen the end lens by about 10 %, or pull back 6 m, so the crowd shows to shoulder level and the crenellations have 5 % headroom.
- [minor] Shot 1: the gate moves 63 px across the frame in 7 s and the city does not visibly rotate. FIX: hold the target fixed at `(-85,-312,92)` for the whole shot, so the arc shows as rotation rather than being cancelled by the re-aim.
- [minor] Shot 3: aim 0.4 m lower again, or go to 50 mm with the camera 1.5 m further off the frieze, so the rosette band sits at about 15 % from the top.

## Cross-cutting issues (toolkit-level)
- **Static and crop guard: DONE.** `lib/motion_check.py` (STATIC and CROP flags, with `SUBJECTS` declared in all eight scenes) is the guard I asked for, and it shows: the slideshow shots of r3 are gone. Two gaps remain. (1) `move` is a median over all visible points, so distant-background shots pass or fail on the background, not the subject: 01/3 passes at 5.4 % but reads static, and 06/3 fails at 2.8 % but reads well. Add a `subj_move` column that measures the on-screen travel of the `SUBJECTS` bbox centre, and flag STATIC when both `move` and `subj_move` are under 5 %. (2) CROP checks only a declared subject. Add a headroom check (subject bbox top under 0.04 of the frame from the top edge), which would catch 04/3, 07/1 and 08/4.
- **Openings: NOT changed.** 02, 03, 05 and 08 still open on a descending city or sanctuary aerial, and 01 and 06 on a ship on flat water. Watched as a series, half the films start the same way. FIX (pick two): open 03 at ground level in the stadium tunnel or on the Alpheios bank. Open 05 at the harbour quay, with the tomb seen over masts at 85 mm.
- **Closings: PARTLY.** 03 (behind the pilgrims), 07 (night arc) and 08 (crane-out) are now distinct. 04 and 05 are both still crane-down-and-in onto a centred or near-centred facade at golden hour. Change 04 as described above.
- **Centre-weighted compositions persist** in about 10 frames (01/6, 02/6, 04/1, 04/7, 05/5, 07/6 and others). Each is defensible alone, but together they flatten the series. Prefer thirds for the held frames.
- **The notes still over-claim** in two places: 05 shot 2 ("walkers 8–16 m ahead", "motion 7 %") and 08 shot 1 (an arc that the co-moving aim cancels).

## Scores
| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7 | 7.5 |
| 02 Hanging Gardens | 7.5 | 8 |
| 03 Statue of Zeus | 6 | 7.5 |
| 04 Temple of Artemis | 7.5 | 8 |
| 05 Mausoleum | 7 | 7.5 |
| 06 Colossus of Rhodes | 7 | 7.5 |
| 07 Pharos | 7.5 | 8 |
| 08 Walls of Babylon | 7.5 | 8 |
