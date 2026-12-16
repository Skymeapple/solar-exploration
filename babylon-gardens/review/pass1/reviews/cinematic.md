# Hanging Gardens of Babylon: review pass 1, cinematography and editing

Reviewer role: feature-film cinematographer and editor (documentary and epic VFX).
Material: `hanging_gardens_pass1.mp4` (preview 1280x720; the picture is 1280x536 at y=92, measured with cropdetect), 0.5 s stills, per-shot sheets, and my own extractions in `review/pass1/work_cinematic/` (dissolve tiles at 12 fps, an 8 fps tile of the s5 to s6 join, detail crops, and per-frame luminance and difference stats `gray.raw`).
I did not penalise the resolution itself.

## Scores

| | Category | Score |
|---|---|---|
| a | Composition and framing | **5** |
| b | Camera movement | **5** |
| c | Shot selection, pacing and edit | **5** |
| d | Colour grade, tonal range and mood | **5** |
| e | Lens and post | **6** |
| f | Typography and captions | **6** |
| g | Overall cinematic quality vs. BBC/NatGeo reconstruction | **4.5** |

Summary: the bones are right. The arc goes river, city, water-lifting, cascades, summit, reveal. The fonts and caption idea fit the genre, and frame-to-frame motion is clean, with no jitter spikes in any shot. Several things still read as a tech demo rather than broadcast:
- The climax (s5) is the darkest and most static shot.
- The s5 to s6 join double-exposes two near-identical framings and then lurches into a fast pull-back through foliage.
- The end "reveal" has no sky, and the title sits over the busiest detail.
- The grade is flat and low-peak, and exposure jumps a lot between shots.

---

## Measured data (luma 0–255, picture area only)

| Shot | Mean luma | p2 / p98 | Mean frame-to-frame diff (motion energy) |
|---|---|---|---|
| s1 0–9 | 124–132 | 53–70 / 165–170 | 2.9–4.0 |
| s2 9–18.5 | 110–118 | 40–51 / 166 | **1.3–1.6 (very slow)** |
| s3 18.5–27.5 | **75** | 10–15 / 172 | 5.1–5.9 |
| s4 27.5–37.5 | 82–93 | 17 / 155–170 | 4.0–5.3 |
| s5 37.5–48 | **50** | 7–13 / 150 | **0.96–1.1 (near static)** |
| s6 48–60 | 41→92 | 7→44 / 142–163 | **7.9 → 13.6 → 1.9 (lurch then crawl)** |

What the numbers show:
- No shot has peak whites above ~170/255 (67 %). Nothing in the film reaches a true highlight.
- Mean exposure swings 132 → 118 → 75 → 87 → 50 → 90. Dissolves cannot hide that.
- Motion energy jumps from 1.0 to 7.9 across the s5 to s6 dissolve (47.6–48.4 s).

---

## (a) Composition and framing: 5

**s1 Euphrates (0–9): 6.** Low over the water, with good use of the reflection plane. The gardens are centred on the horizon line, which is a solid classical frame.
- *Major, 1.8–6.8 s.* The subtitle "c. 575 BCE · the reign of Nebuchadnezzar II" sits directly on the palm crowns of the top terraces. It is illegible and it crowds the hero (crop: `work_cinematic/s1_title.png`).
- *Minor, 0–2 s.* The flat city wall on frame right occupies about 20 % of frame. It has no detail and no modelling (front-lit), so it reads as a backdrop card.
- *Minor.* Every s1 frame has the sun behind the camera, so the facade is flat-lit with no shape.

**s2 Establishing (9–18.5): 5.** The diagonal of the river and the wall gives good depth, and the ziggurat on the right third is a nice counterweight.
- *Major, 9–15 s.* A large untextured dark-grey slab crosses the river at lower left: the moat or bridge plane rendered as a flat surface (`work_cinematic/s2_slab.png`). It is the strongest graphic shape in the frame and leads the eye to nothing.
- *Major.* The hero is small, about 15 % of frame width, and sits left of centre at mid-depth. The city carpet and the hard flat horizon band (y≈190/540) dominate. An establishing shot of *the gardens* should make the gardens the brightest and most saturated object, near a third. The ziggurat currently out-competes it.
- *Fix (src/camera.js s2):* fly lower and closer, and end nearer so the shot also motivates the cut into s3:
  `keys: [{pos:[-300,48,-250], target:[-20,14,-20], fov:30}, {pos:[-250,58,-185], target:[-25,14,-25], fov:30}, {pos:[-195,66,-130], target:[-30,15,-30], fov:30}]`.
  Aim the targets at the gardens' centre, not the city centre, and keep the slab out of the lower-left corner or fix its material.

**s3 Shadufs (18.5–27.5): 4.**
- *Major.* The left 35–45 % of the frame is a featureless brick mass in shadow (mean luma 75). The subject, the shaduf chain lifting water tier to tier, is a thin diagonal in the right half. Workers are about 8 % of frame height.
- *Major.* The water troughs or basins render as pure black boxes (the "black slabs" at 19–27 s). They read as holes and are the darkest values in frame.
- *Minor.* A horizontal dotted seam runs across the brick face (y≈228 in t22.75).
- *Fix:* back off the wall and look along the stair diagonal, so the chain of shadufs runs from lower-left to upper-right as a leading line, with sky behind the counterweights. Starting point to iterate:
  `keys: [{pos:[-84,5.5,-88], target:[-62,8,-68], fov:32}, {pos:[-78,10,-90], target:[-56,12,-68], fov:32}, {pos:[-71,14.5,-92], target:[-50,16,-68], fov:32}]`.
  Verify in `renderAt` that the wall no longer fills the left third, and give the trough water surfaces a reflective or sky-lit material (or `stillWater`).

**s4 Cascades (27.5–37.5): 7. The best shot in the film.**
It has layered depth (vine-hung arcade, tree canopies, palms, ziggurat on the right third), raking light on the merlons, and a motivated rise.
- *Minor, 31–35 s.* A blown white glint at the head of the upper cascade (screen ≈ 0.3w, 0.4h) blooms like a lamp (`work_cinematic/s4_hotspot.png`).
- *Minor, 35–37 s.* The palm cluster bunches into a flat dark band across the top centre.

**s5 Summit (37.5–48): 4.** The blue glazed wall and pergola give a strong colour contrast, but the frame is staged like a chess set: a symmetrical, frontal tableau.
- *Critical, the whole shot.* The royal couple are about 13 % of frame height at the start and about 22 % at the end. They stand in deep shade, and mean luma is 50. The bottom third of the frame is an unlit path with nothing on it. The top 20 % is the underside of the pergola beams.
- *Major.* The courtiers stand in a perfect line, which makes the frame stiff.
- *Fix:* use a longer lens from further back at chest height. The longer lens compresses the blue wall behind the couple and fills the frame with them:
  `keys: [{pos:[12.5,26.6,-1.8], target:[31,26.9,0.2], fov:20}, {pos:[14.5,26.6,-1.1], target:[30.5,26.9,0.2], fov:20}, {pos:[16.5,26.6,-0.5], target:[30,26.85,0.2], fov:21}]`.
  Also add a slight lateral arc: z −1.8 → −0.5 while the target stays centred.
  Put the couple in a shaft of sunlight through the pergola slats. Either move them 2–3 m into the light, or rotate the pergola beams so they cast dappled stripes over the path. Then add per-shot exposure (see (d)).

**s6 Farewell (48–60): 4.**
- *Critical, 53–60 s.* The final frame looks down at −16° pitch. The horizon sits at the very top edge, so there is no sky, and the "reveal" ends on a beige plan view. The end title sits over the busiest region, the stair and terraces, at 50.8–59.5 s, which harms both the title and the image (`work_cinematic/s6_54.png`).
- *Major.* The floating blue Ishtar-street wall segment (top left) and the dotted palm plain read as unfinished set.
- *Fix:* raise the final targets so the horizon lands about 22 % down from the top of frame, and leave a band of sky for the title (numbers under (b)).

## (b) Camera movement: 5

What works:
- Per-frame differences inside every shot are flat (max/mean 1.0–1.3). There are no hitches, no jitter and no shadow-cascade popping.
- s1 has good water parallax.
- s3 and s4 are motivated moves: they follow the water up the building.
- The near-linear easing at the internal cuts preserves momentum through dissolves, which is the right idea.

Issues:
1. **Critical, 47.6–50 s: speed lurch at s5 → s6.**
   - s5 moves about 0.4 m/s. s6 starts at about 9.8 m/s: `0.6*u` linear share × 65 m first segment / 4 s.
   - The cause is that `CatmullRomCurve3.getPoint` is segment-uniform, so speed changes at every keyframe. s6's segments are 65 m, then 147 m, then 148 m, so the speed roughly doubles at t≈52.
   - *Fix:* in `cameraForShot` use arc-length sampling: `pc.getPointAt(ec)`, `pc.getTangentAt(ec)`, and the same for `tc`. For s6 use a full ease-in-out, `e = ease(u)` or better a slow-in cubic `u*u*u*(10-15u+6u*u)` (smootherstep). Start s6 *exactly* at s5's last pose, `pos [21.2,26.95,-0.7]`, `target [29,26.6,0]`, fov 33, so the join is a continuous move.
2. **Major, 49.3–50.8 s: the camera backs through tree crowns and palm fronds.** Foliage whips across frame left and right, and the parapet bottom edge enters at 49.75. *Fix:* jib up first, then back. Insert a key that rises almost vertically before travelling:
   `keys: [{pos:[21.2,26.95,-0.7], target:[29,26.6,0], fov:33}, {pos:[16,38,-1.5], target:[27,26,0], fov:34}, {pos:[-55,64,18], target:[12,26,0], fov:36}, {pos:[-200,96,95], target:[10,32,10], fov:38}, {pos:[-300,108,140], target:[15,40,18], fov:38}]`.
   The final target y 40 gives about −10.5° pitch and puts the horizon about 22 % down from the top of frame.
3. **Major, s5 (37.5–48): too static for a climax.** Motion energy is 1.0, the lowest in the film. Shooting it on a longer lens (fix in (a)) makes the slow push read; a 0.5–1° slow roll-free arc would help as well.
4. **Minor, s2 (9–18.5): sluggish.** 1.3 diff for 9.5 s at about 340 m distance means very little parallax. A lower, closer path (see (a)) triples parallax at the same speed.
5. **Minor, s4.** The segment lengths are 12 m then 20 m, so there is a 1.6× speed step at about 32.5 s. Arc-length sampling (point 1) fixes it.

## (c) Shot selection, pacing and edit: 5

What works:
- The arc is classical documentary grammar: approach, establish, process detail (water-lifting), ascend, human moment at the summit, pull-back farewell.
- Captions are placed inside shots, never straddling cuts.
- Screen direction is consistent. Every camera is west of the river, so there are no line crossings.

Issues:
- **Critical, 47.6–48.4 s: the s5 → s6 dissolve blends two almost identical framings that are offset.** The result is a ghosted double image of the procession (see `work_cinematic/s5s6_trans.jpg`, rows 2–3). That reads as an error.
  *Fix:* make this join a hard, invisible cut, or a continuous move. In `tools/compose.py`, make `W` per-cut, e.g. `DISS = [0.375,0.375,0.375,0.375,0.0]`, and use `W = DISS[i]` with a guard for `W == 0`. Combine this with s6 starting at s5's end pose.
- **Major: the rhythm is uniform.** Shot lengths are 9 / 9.5 / 9 / 10 / 10.5 / 12 and every join is the same 0.75 s dissolve. That is metronomic.
  *Fix:* trim s1 to 8 s and s2 to 8.5 s, which tightens the opening. Give s4 11 s, since it is the best footage. Make s3 → s4 a 1.0 s dissolve. Make s1 → s2 a straight cut on the rise: it is a big scale jump and plays stronger as a cut.
- **Major: the climax has the least energy and the least light** (s5, see (a)/(d)). The emotional peak should be the visually richest frame of the film.
- **Minor.** All four captions run back-to-back from 10.4 s to 46.6 s, with only about 2 s between them. Consider dropping one (caption 3 is the longest and most technical) to give the images air.

## (d) Colour grade, tonal range and mood: 5

What works:
- The warm sandstone palette is consistent.
- Highlights get a gentle warm push.
- The blue glazed brick in s5 is a beautiful complementary accent.
- Fog gives the city some atmospheric falloff in s2.

Issues:
- **Major: low peak white and a flat curve.** p98 never exceeds about 170/255. Skies are pale cyan-grey with mauve clouds, which reads as a hazy afternoon, not golden hour. s1 and s2 have milky, lifted blacks (p2 about 40–70).
  *Fix:*
  - `renderer.toneMappingExposure` 0.55 → 0.68.
  - In the grade shader, after the saturation line, add an S-curve: `vec3 sc = col*col*(3.0-2.0*col); col = mix(col, sc, 0.3);`.
  - Reduce the teal shadow push from `0.35` to `0.18`, because cool shadows fight the golden mood.
  - Raise the highlight warmth from `*0.6` to `*0.75`.
  - Lower the sun: in `sunAt`, `9.5 - t*0.085` → `6.5 - t*0.06`. That gives warmer and longer shadows and a sky gradient toward amber.
  - Raise `su.mieCoefficient` 0.009 → 0.014 for a glowing horizon.
- **Major: exposure is inconsistent between shots** (132 / 118 / 75 / 87 / 50 / 90).
  *Fix:* add `exposure` to each SHOT entry and, in `render()`, set `renderer.toneMappingExposure = 0.68*(view.exposure??1)`. Suggested values: s1 0.95, s2 1.0, s3 1.25, s4 1.1, s5 1.5, s6 1.0. Pass `exposure` through in `cameraForShot`'s return.
  Also raise `hemi` fill 0.12 → 0.28, so shadows hold colour instead of crushing to p2≈7.
- **Major: no shot faces the sun.** The sun is at azimuth 247° (WSW) and every camera looks E or SE, so everything is front-lit or side-lit. There is no contre-jour, rim light or sun in frame anywhere, which is the signature of golden-hour documentary work.
  *Fix (option):* make the s6 farewell look west into the sunset. Swing the pull-back to the east of the building, e.g. a final pos `[260,95,-40]` with target `[0,30,0]`, so the gardens silhouette against a sun-flared sky. Alternatively shoot s1 from the east bank looking west, so the water glitters.

## (e) Lens and post: 6

What works:
- The s3 DOF is tasteful: background palms and the river fall off softly while the worker stays sharp.
- Chromatic aberration (0.0012 at the edges) is subtle and in keeping with an anamorphic lens.
- The vignette (0.28) is appropriate for 2.39:1.
- The grain is invisible at preview bitrate, which is fine.

Issues:
- **Major, s5 (37.5–48 s): foreground foliage shows dithered, sparkly alpha** (left tree, `work_cinematic/s5_crop.png`). This is likely alpha-tested leaves through BokehPass. It looks noisy rather than out of focus.
  *Fix:* raise the s5 focus or aperture so the foreground tree is either clearly soft (`maxblur 0.008`) or out of frame (the longer-lens recompose in (a) removes it). Consider alphaToCoverage on leaf materials.
- **Minor, 31–35 s: bloom hotspot on the cascade head** (`work_cinematic/s4_hotspot.png`). Clamp the cascade material's emissive or specular, or raise the bloom threshold 0.92 → 0.97.
- **Minor.** Bloom is effectively unused elsewhere because nothing reaches threshold. After the exposure lift, check that the sky near the sun blooms gently and that the water specular sparkles in s1.
- **Minor.** DOF focus is always `distanceTo(target)`. In s5 that is the couple, which is correct; just make sure it tracks them as they walk (target x 31 → 29 already approximates this).

## (f) Typography and captions: 6

What works:
- The Cinzel / Cormorant pairing has the right classical-epigraphic register.
- Tracked caps, soft shadow and cream colour are tasteful.
- Captions sit in the lower letterbox band and never sit on picture.
- Source attribution in small caps is an excellent documentary touch.
- Fades (0.7 s) and on-screen durations (6.5–7.8 s, about 13–15 characters/s) are readable.

Issues:
- **Major, 1.8–6.8 s: the opening subtitle overlaps the garden canopy.** *Fix:* in `compose.py`, `OH*0.255` → `OH*0.205` and the subtitle offset `150*S` → `132*S`. Optionally also raise the s1 targets by about 5 m in y, which tilts up and adds sky above the hero.
- **Major, 50.2–59.7 s: the end title is placed over the busiest part of the image** and fades in while the camera is still rushing through foliage (50.2–52.5). *Fix:* start it at `53.2` (`smooth((t-53.2)/1.4)`), and move it into the sky band that the recomposed s6 end frame creates (`OH*0.38` → `OH*0.24`). Keep the 0.6 shadow, or add a 25 % darkening gradient behind it.
- **Minor.** Caption 3 (28.8 s) is about 115 characters on one line and spans about 83 % of the frame width, which is too wide for one eye-sweep. Break it into two lines, or shorten it to "Beneath the soil: reeds in bitumen, baked brick in gypsum, and sheets of lead against the damp." The caption 2 source line is also very long; move "shaduf, used since the 3rd millennium BCE" into a separate on-picture label or drop it.
- **Minor.** The source line is 19 px at 1080, faint (178,160,128) and tracked, which is borderline on a TV. Use 23–24 px and (190,172,140).

## (g) Overall: 4.5

Against a BBC or National Geographic reconstruction:
- The edit structure and typographic taste are already at broadcast level.
- The lighting, exposure continuity and two key compositions (summit and end reveal) are not.
- Artefacts the eye lands on (the black slab in s2, black troughs in s3, ghost dissolve, foliage fly-through) would not pass a broadcast QC.

## Top fixes, in priority order

1. **Rebuild the s5 → s6 join** (`camera.js` s6 keys plus arc-length `getPointAt`, smootherstep easing; `compose.py` per-cut dissolve, 0 at cut 5). This removes the ghost double image, the speed lurch and the foliage collision.
2. **Recompose the s6 ending for sky:** final target y about 40, giving a horizon about 22 % down from the top. Put the end title in the sky at `OH*0.24`, starting at 53.2 s. Optionally reverse it to look west into the sun.
3. **Grade and exposure:** exposure 0.68 plus per-shot `exposure` (s3 1.25, s5 1.5), S-curve 0.3, hemi 0.28, teal 0.35 → 0.18, sun 6.5°, mie 0.014.
4. **Recompose s5 as the climax:** fov 20 from further back at chest height, the couple in a sunlit or dappled patch, a slight lateral arc, and the noisy foreground tree removed.
5. **Fix s3 composition and the black troughs:** back off the wall and shoot along the shaduf diagonal; give the trough water a reflective material.
6. **Typography:** move the opening title to `OH*0.205` to clear the canopy; split or shorten caption 3; make the source line 23–24 px. Also remove or retexture the dark moat or bridge slab in s2 and clamp the s4 cascade glint.

What works and should be preserved: s4 in its entirety, the s1 water reflections, the s3 DOF and motivated rise, the story arc, the classical type system, the letterbox caption band, and clean motion with zero jitter inside shots.
