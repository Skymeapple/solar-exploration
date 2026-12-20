# light review — round r6

Method: I looked at all eight r6 contact sheets, and at full size at 02 s4/s7, 03 s6, 04 s3/s7 (with a 4× crop of the fire), 06 s7, 07 s5/s7 and 08 s4. On all 159 stills I measured mean luma, p5/p95, crushed (<8) and clipped (≥250) fractions, top-third crush and mean RGB. I also sampled the shade, column, wall and fire pixels. This round I simulated the final grade as well: `post.py grade()` up to the bloom, with each film's `text.json` lift, gain, saturation, contrast and per-shot exposure / `shadow_tint`. I ran it on every still and compared the graded result with the raw one. I checked each r5 item against the stills and the source or notes (`GroveFill`, gallery cards and floor, `PoolKerbMarble` and the direct clamp, `CellaFill`, `W.flame_mat` in 04/07, 07 shot-2 fog, `QuayFill`, `ROAD_FILL_W`). Nothing was edited or rendered.

**The most important finding is in the grade, not in the renders (see Cross-cutting).** `smooth_curve()` is a linear stretch around the pivot followed by `np.clip`. At contrast 1.14–1.18, every input under 14–17/255 becomes pure black, and every input over 234–238/255 becomes pure white. On the stills this turns modest preview crush into large areas of pure black: 07 s7 goes from 8.8 % to 28.7 %, 06 s1 from 6.7 % to 15.2 %, 03 s4 from 6.4 % to 11.3 %, 01 s1/s2 from 3.8 % to 9.0 %, and 08 s2 from 1.1 % to 8.7 %. Exposure trims cannot fix this. In 06 s1, +0.5 EV still leaves 9.8 % black.

## 01 Great Pyramid — score 8/10
r5 status: shot-2 crush **FIXED** in the render (3.8 / 3.2 %, against the < 4 % target; `GroveFill` with the −0.45 EV hold). Shot-6 cool shadow **PARTLY**: the `silhouette` `shadow_tint` [−0.02, 0, 0.07] exists, but the graded umbra at 0309 is 32/31/28, still warm-neutral with B < R, because the film's gain B 0.93 and saturation 1.12 cancel it.
- [major, via grade] Shots 1–2: the boat hull, the grove crowns and their floor shade go to 8–9 % pure black in the graded frame (raw 2.4–3.8 %). FIX: the toolkit curve fix below (with it, 1.2 %).
- [minor] Shot 6: set `silhouette.shadow_tint` to [−0.04, 0, 0.14] (pivot 0.45). Simulated umbra: 29/31/40, which is cool with B > R, while the sunlit sand keeps its warmth. That gives the contre-jour its warm/cool split.

## 02 Hanging Gardens — score 8/10
r5 status: shot-4 lightbox **FIXED**. Luma is 112, p5 66, p95 205 (p95/p5 3.1). The arch-shaped sun patches carry the space, and the bays visibly darken between the openings. Crown strip **FIXED**: it was the soil slab poking through the vault, a real catch. Soft sun patches **FIXED**: the arch patch on the right wall at 0108 is now crisp (0.5° sun).
- [minor] Shot 4: the gallery is a single hue (frame B/R 0.36). The arch-side wall in shade (≈75) is the same orange as the sun patches, so no skylight note comes through the openings. FIX: grade shot `gallery`: `shadow_tint` [−0.02, 0, 0.06], `shadow_pivot` 0.45.
- [minor] Shot 7 dusk: the foreground roof blocks face the camera with the sun behind the garden, so they are lit by the pink/blue sky. Yet they grade to 72/38/11, a saturated brown with almost no blue. FIX: `dusk`: `shadow_tint` [−0.04, 0, 0.14], pivot 0.5 (simulated 66/38/32). Graded black here is 5–6.7 %, which the curve fix reduces.

## 03 Statue of Zeus — score 7.5/10
r5 status: kerb clipping **FIXED**. The stills are 0.00 % clipped, and the kerb has texture (the direct clamp of 2.5 is the right tool). Shot-2 crush **FIXED** in the render (2.7–3.0 %; graded 6.6 % before the curve fix). One-temperature amber in shots 5–7 **NOT**, and the grade makes it worse. A marble column at 6/0084 is 197/166/144 raw (B/R 0.73, close to the target). It grades to 224/174/132 (B/R 0.59), because the film gain [1.04, 1, 0.92] and saturation 1.08 warm everything. The weak `shadow_tint` [−0.015, 0, 0.03] only reaches the deepest darks; the column is unchanged and the wall goes from 50 to 33 in B.
- [major] Shots 5–7: the grade pushes the whole cella into copper-orange (gilded beard 91/43/5 graded). The gold loses its yellow and the ivory and marble lose their contrast against it. FIX: add a per-shot `gain` override to `grade()` (one line: `gain = np.array(sg.get('gain', g.get('gain', ...)))`). For `reveal`, `detail` and `closing`, set `gain` [1.0, 1.0, 1.0] and `shadow_tint` [−0.04, 0, 0.09] with `shadow_pivot` 0.9. That brings the columns to about B/R 0.65 and the wall to about 99/63/47, and the lamps and gold stay warm.
- [major, via grade] Shot 4: the black oil and the base shadow go to 8–11 % pure black (0199: 11.3 %). FIX: the curve fix (2.2 % at 0108). Separately, the oil's lower half could reflect the warm kerb: give the oil surface roughness 0.08 so the lamp glints spread.

## 04 Temple of Artemis — score 8.5/10
r5 status: altar fire by day **FIXED**. On the toolkit `flame_mat` the tongues are soft orange with transparent tips; the saturated red cut-outs went from 389 px to 8 (my crop agrees). Shot-5 pteron crush **FIXED** (top third 2.3–3.1 %).
- [minor] Shot 7 dusk @0108: the fire, which the move is designed to reveal, reads as a flat white bar (32 px ≥ 245, all 255/255/24x) with faint peach ghost tongues. It does not read as a flame, and it does not visibly warm the altar top. Under AgX, the dusk core (26) and body (0.9) give white plus near-invisible. FIX: in the shot-7 setter, use core `hot_node` 8 and body `emit_node` 2.2, with ramp tips at #FF7A20. Raise `AltarFireBase` to 600 W (2000 K) so that the altar table and the nearest priests take an orange key against the cool dusk.

## 05 Mausoleum — score 8.5/10
r5 status: shot-1 milkiness **FIXED**. Raw p5 is 95/86/73; the `harbour` grade (−0.15 EV plus a slight cool tint) takes it to about 70–80. Tomb against city now reads at about 2:1. No other light issues: the quadriga silhouette, the sunset push-in and the frieze shade are all sound. Graded black is ≤ 2.1 % everywhere.

## 06 Colossus of Rhodes — score 8/10
r5 status: coda cool shade **PARTLY**. The `coda` tint [−0.03, 0.008, 0.09] takes the shaded paving at 0096 only from 61/60/63 to 58/54/58, which is still neutral. Shot-1 hull crush **PARTLY**: `QuayFill` brought the raw value to 6.7 % at 0177, but the grade turns it into **15.2 % pure black**.
- [major, via grade] Shot 1 (all frames, worst at 0177): the near hulls, the quay edge and the dock figure become solid black shapes. The planking that `QuayFill` recovered is lost. FIX: the curve fix (1.4 %). Exposure does not help (+0.5 EV still gives 9.8 %).
- [minor] Shot 7: set `coda.shadow_tint` to [−0.05, 0, 0.18] (pivot 0.45). Simulated paving shade: 56/53/67, cool, with the stucco and sky unchanged.

## 07 Lighthouse of Alexandria — score 8/10
r5 status: beacon hot core **FIXED**. The fire clips over 14 % of its area (above the 1 % target, but the clipped part is the hearth and the lower centre). The tongues are orange and the dome underside is warmly lit; it reads as fire and will bloom. Shot-2 inverted aerial perspective **FIXED**: the column profile now brightens monotonically, from 143 to 155 with distance.
- [major, via grade] Shot 7 night arc: **28.7 % pure black** after the grade (raw 8.8 %). The lower sea, the tower shaft and the island rock become one black mass, and the wave texture under the city lights disappears. FIX: the curve fix (0.7 %). With it, also set `night_arc.exposure` +0.15 so the sea at the bottom holds about 15–20.
- [minor] Shot 5 @0014: 3.6 % raw crush (10 % graded) in the colonnade shafts against the dusk sky. The curve fix covers it.

## 08 Walls of Babylon — score 8.5/10
r5 status: shot-2 shade crush **FIXED** in the render (1.1 %; the shaded wall is about 64). Graded, however, it is 8.7 % pure black at the bitumen wall foot.
- [major, via grade] Shot 2 @0018: 8.7 % black graded. FIX: the curve fix (0.3 %).
- [minor] Shot 4 @0020: the grazing east flank and the far wall top read silver-white (0.5 % clipped). The sky sheen swamps the lapis, so the opening of the reveal looks like ice rather than glaze. FIX: in this shot, `glaze_wall` coat 0.1 and specular 0.35 for frames 1–60, as shot 3 already does.

## Cross-cutting issues (toolkit-level)
- **[major] The grade's contrast curve clips both ends (`post/post.py smooth_curve`).** With c = 1.16 and pivot 0.45, inputs below 0.06 map to 0 and inputs above 0.925 map to 1. It has no toe and no shoulder. Every film's darkest 1–9 % of pixels become pure black at final, and the sky and highlights above about 236 become flat white. FIX: replace the body with a curve that keeps 0 → 0 and 1 → 1:
  `y = np.clip(x,0,1); return np.clip(y + (contrast-1)*(y-pivot)*4*y*(1-y), 0, 1)`
  Its slope is about `contrast` at the pivot, 0.72 at black and 0.66 at white, and it is monotonic. Midtones are unchanged: the median moves by at most 6 levels, and only in 07 s7, which has a median of 24. Graded pure-black drops as follows: 07 s7 28.7 → 0.7 %, 06 s1 15.2 → 1.4 %, 03 s4 9.3 → 2.2 %, 01 s2 9.0 → 1.2 %, 08 s2 8.7 → 0.3 %. Make this change before any final render. After it, re-check the per-shot exposure trims; none should need to change.
- **[minor] `shadow_tint` is too weak against the warm global gain.** All three tints shipped this round fail to make the shade measurably cool once gain B 0.90–0.93 and saturation are applied. As a rule of thumb, B needs about +0.14 to +0.18 and R about −0.04 to −0.05. Add the per-shot `gain` override (03 needs it) so that interiors and dusk shots are not forced through the daylight warm gain.
- **The shared flame material works.** 04 by day and 07 now read as real fire. Only the dusk / low-exposure parameter set (04 s7) needs a lower core and a stronger body, as described above.

| Film | r4 | r5 | r6 | Status | [major] to fix before render |
|---|---|---|---|---|---|
| 01 Great Pyramid | 7.5 | 8 | 8 | NOT READY | grade curve (s1–2 black 9 %) |
| 02 Hanging Gardens | 8 | 7.5 | 8 | READY | — |
| 03 Statue of Zeus | 7 | 8 | 7.5 | NOT READY | grade curve (s4); s5–7 copper grade (per-shot gain) |
| 04 Temple of Artemis | 7.5 | 8 | 8.5 | READY | — |
| 05 Mausoleum | 7.5 | 8.5 | 8.5 | READY | — |
| 06 Colossus of Rhodes | 8 | 8 | 8 | NOT READY | grade curve (s1 black 15 %) |
| 07 Lighthouse of Alexandria | 7.5 | 8 | 8 | NOT READY | grade curve (s7 black 29 %) |
| 08 Walls of Babylon | 8 | 8.5 | 8.5 | NOT READY | grade curve (s2 black 9 %) |
| **Mean** | 7.6 | 8.06 | 8.13 | | |

All the NOT READY verdicts except 03's second item are cleared by the single `smooth_curve` change. With that change and the tint values above, 01, 06, 07 and 08 would each score about 0.5 higher.
