# 01 — The Great Pyramid of Khufu (c. 2560 BCE): scene notes

## Key decisions
- **Moment**: just after completion (year ~27 of Khufu), mid-October, late inundation, 16:30 solar time. The sun is at 15° elevation and 251° azimuth (WSW), with a 3700 K sun.
- **Site**: only Khufu's complex. No Khafre, Menkaure or Sphinx.
  - The complex: cased pyramid with pyramidion, enclosure wall, mortuary temple (basalt floor, granite pillars), boat pits, and the queens' pyramids G1a–c with the cult pyramid G1d.
  - Beyond it: the West and East mastaba fields, the causeway, the valley temple on its quay, the harbour basin, the main quarry (SSE), and the workers' town and Wall of the Crow (far SSE).
- **Flood**: silt-brown inundation water. Palm groves, sycomore figs, acacias, papyrus and reeds stand on the mounds and dikes. Barges and papyrus skiffs are on the water.

## Shot list (60 s)
| # | Name | Start | Dur | Lens | Content |
|---|---|---|---|---|---|
| 1 | flood | 0 | 8 | 50 | Low over the flood. The Tura stone barge rows downstream (NW, with the current), mast and sail struck and stowed on a crutch, 8 oars on thole blocks over the rail, rowers bending at the waist with the stroke. Near-locked camera 45 m off the barge with a fixed aim (a 3 m truck along its course for water parallax): the barge crosses the frame left to right, stern from ~0.25 to ~0.5 of the width, its bow leaving frame right by the end. Pyramid on the left third of the horizon; an ibis skein crosses close; Egyptian geese raft in the foreground. |
| 2 | harbour | 8 | 10 | 50→40 | Crane up through the date/doum-palm grove on the harbour mound (silt-and-litter grove floor), holding the palm layer (mid key at 4.5 s), to reveal the valley temple, the causeway on its embankment, and the pyramid. Cattle graze on the mound; egrets stand on its shore. Exposure −0.45 EV while among the backlit crowns (frames 1–130), easing to −0.75 EV (contre-jour) by frame 200; a camera-invisible front fill (GroveFill) lifts the backlit crowns. At the top of the crane a block of date and doum palms stands on the bank strip at the lower right. |
| 3 | haulers | 18 | 10 | 22 | **Hero action**: a seated red-granite king (Khafre type, 2.75 m) on a sledge, hauled NNW up a prepared track (mud strip with timber sleepers) toward the pyramid by 48 men on 4 ropes, the time-caller standing on the statue's knees clapping the beat (Djehutihotep). Camera on the east side, 2.2 m up, pushing in from 6 m behind / 7.5 m east of the statue to 1 m behind / 7.5 m east (r6: no longer closing laterally) while the sledge drags 4.2 m: the statue (rear three-quarter, left third) grows ~1.12× (motion_check); the crew and ropes run up the track to the pyramid and the whole queens' group on the right. Haulers step and heave on a 2.0 s cycle locked to the score's chant. Pourer on the front of the sledge; overseer with staff and hand on hip, turned to the crew; donkeys, keeper and water-carriers on the camera side; relief gang on the far side. |
| 4 | orbit | 28 | 10 | 24 | Starts on a bench edge inside the quarry, looking down on quarrymen at a grid of half-cut blocks cut into a raised uncut bench whose top is flush with the block tops (0.6–0.7 m channels, sizes ±12 %, bevelled edges, trenched channel floors, empty sockets where blocks were levered out, a few blocks still joined to the bench on two sides); the floor men stand in the channels square to the block they are cutting: bent at the waist with braced legs, mallets swung from above and just behind the head onto copper chisels (the six nearest men swing shoulder and elbow on a 14-frame cycle at staggered phases), dolerite pounders held two-handed. More channel-cut grids at different stages across the floor; a part-cut stepped face; bench faces cut back in ~1.1 m lifts with 0.3 m set-backs. Cranes up and back out of the pit to the pyramid (left of centre at the end) and the queens' pyramids. |
| 5 | slope | 38 | 8 | 20 | Low and close at the NW corner, on the arris diagonal. The shadowed north face and the sunlit west face split the frame; the casing shows its fine course joints (1.25 m courses narrowing to 0.9 m above z 60, staggered vertical joints). Officials and a lector priest (calf-length kilt, diagonal white sash, shaven head, papyrus roll) walk away from the camera toward the corner (arms rolled in with bent elbows, kilts over a hip mass with a pleated shendyt front panel; one attendant carries a wooden chest on his shoulder); a slow tilt ends at z 22 with the arris left of centre (~0.4) and the priests still in frame. |
| 6 | silhouette | 46 | 14 | 30→25 | **Closing**: a slow push and crane-down from the ENE, straight down-sun (800 m/50 m → 500 m/4.5 m), into the pyramid's shadowed east face. The pyramid's long shadow runs toward the camera. At 500 m the apex stands 15.8° up, above the 15° sun, so the sun disc, visible early in the move, is behind the pyramid at the end. The end aim is 40 m left of the apex line (pyramid right of centre, apex x ≈ 0.55; the queens' row whole on the left). Two officials (left, x ≈ 0.35) and a keeper with a laden donkey (right, x ≈ 0.62) walk toward the pyramid in the lower frame, ending ~26–31 m ahead of the camera. |

## r2 changes
- **Director's decision**: the casing block is gone. The haulers now drag a royal statue on a sledge (Djehutihotep model): water is poured before the runners, onto a wet patch on the sand, and a time-caller stands on the sledge. The haulers use `hold(..., pose='pull')`, and each man's gripping hand socket sits exactly on his rope.
- The stone barge goes downstream with its sail struck (mast and furled sail stowed on a crutch), with animated oars and leaning rowers. The other boats follow the same rule: northbound boats row with no sail, southbound boats sail.
- **Shot 3** (cinema, history, structure, people majors):
  - The sledge, statue, water-pourer and crew are all in frame. The camera tracks with them at 45 mm, and the statue sits on the left third.
  - The pyramid is ~870 m away, so it no longer fills the frame.
  - Haulers lean forward 14–19°, with arms forward and ropes at hand height.
  - Laborers have cropped or shaven heads; only the officials wear wigs.
  - The walk uses knee flex, and stride is matched to speed so feet do not slide.
- **Shot 1**: lateral camera travel with the barge for parallax. With no sail there is no tangent with the pyramid, and the barge sits right of centre. The ibis (species model) pass within ~50 m, and geese raft on the flood.
- **Shot 2**: mid crane key at 4.5 s. No sycomores in the crane's opening frame, so no dark blob in the upper third. The new doum palms (recursive forks, fan crowns) and date palms (fruit, skirt, offshoots) are used, plus halfa and grass tufts on the grove floor and cattle on the mound.
- **Causeway**: rebuilt from ~12 segments that follow the ground +1.2 m (monotone descent), so it is no longer buried in the plateau.
- **Queens' pyramids**: y = −52, −110, −168, which leaves gaps of ~10 m. Shot 4 starts further south.
- **Quarry**: a terraced quarry (3 benches, ~13 m deep) south-south-east of the pyramid, with spoil heaps, abandoned blocks and workers. The workers' town and Wall of the Crow are kept from r1.
- **Light**: sun 6.8 against sky 0.075 for deeper shadow sides. Shot exposures are −0.45 to −0.7 EV (−1.1 for the closing contre-jour). A warm white balance (7200 K). Casing course depth and bump are 0.15, so the joints catch the grazing sun. Pyramidion roughness is 0.12. The sun disc is at intensity 1.0 in the closing shot.
- **Fog**: retuned to the new sky-matched fog (dist 5200, maxf 0.62, start 350, far ramp 6–16 km). The midground keeps its contrast; only the valley and the Mokattam haze.
- **Shot 5**: `Priest0` is now a lector priest. He wears a long kilt with a diagonal sash, has a shaven head and carries a papyrus roll; there is no female sheath dress.
- **Rhythm** (r2): 8 / 10 / 12 / 7 / 8 / 15 s. Superseded in r3 by 8 / 10 / 12 / 10 / 8 / 12 s.

## r2 second pass (coordinator notes; statue, haul road and shot-3 camera superseded in r3)
- **Statue**: a new stone mesh built by `build_statue()`, not a figure adapted from the toolkit person.
  - Bevelled tapered blocks plus smooth parts: base block, solid back pillar to the shoulders, left leg striding, arms fused to the torso with clenched fists, belted shendyt kilt with front tab, broad shoulders.
  - Head: nemes (cap, wings, lappets, queue, brow band, uraeus), false beard, face (brow, nose, lips).
  - About 6.5 m tall, about 7 m above the ground on the sledge. Polished red granite (roughness 0.36, fine dark speckle).
  - The gang grows to 48 men on 4 ropes, and the sledge is larger (7 m runners).
- **Shot 3 camera**:
  - Low (1.3–1.45 m), ahead of the crew, about 30° off the rope axis, with a 24 mm lens and a slow lateral dolly with the crew. The ropes converge diagonally toward the statue, the near haulers are large, and the pyramid stands behind and right of the statue. The sun is behind the camera, so the faces are lit.
  - The haul road moves 700 m SW of the pyramid (heading WSW), because that is the only way to keep this angle with the pyramid behind.
  - The crew starts 8 m ahead of the sledge, which opens a gap where the water-pourer (larger jar, half turned toward the camera) and the time-caller on the statue base (both arms raised) can be seen.
  - Thin low dust volumes travel with the runners.
  - Skin tones are drawn from 9 shades, and kilts from 6 whites.
- **Quarry**: an explicit stepped pit, 220 × 130 m. Three 14 m benches, 4.3 m high, with block-jointed fresh faces and a 13 m deep floor. There are half-cut blocks, quarrymen with mauls raised, three sledge gangs, a rubble ramp at the north end, and spoil heaps on the rim. Shot 4 is now filmed from inside it.
- **Shot 5**: low arris diagonal at the NW corner, so the light splits between the two faces; foreground figures; slow tilt.
- **Shot 1**: thicker oars with wet dark blades set at a shallower angle, so the blades break the surface, plus pulsing splash rings. The camera is closer (56→46 m), so the barge is larger.
- **Rowers**: the oar sweep, blade dip, splash and body sway all use one phase-locked sine per oar, and each rower stands at his oar's handle.

## r3 changes (reviews/r2)
- **Statue** (history, people, structure majors): the 6.5 m striding colossus is gone. `build_statue()` now builds a seated king on a block throne (4th-dynasty, Khafre valley-temple type), 2.75 m from plinth to the top of the nemes, roughly 6 t. Plinth, throne with a low back and a sema-tawy panel on each side. Lofted torso (elliptical rings: hips, narrow waist, chest, rounded shoulders) with pectoral and deltoid ellipsoids; tube arms fused to the flanks, right fist and left flat hand on the knees; thigh and shin tubes; a short shendyt and belt. Head with a blended nose, brow, lips, false beard. The nemes is a separate object in the same granite with carved horizontal stripes (`courses`), with lappets, queue and uraeus. The sledge shrinks to match (4.6 m runners). The crew stays 48 men (generous for ~6 t on wet sand).
- **Haul road** (history): the statue, landed at the southern harbour, is dragged NNW (heading ~106°) from (250, −480) up a prepared track toward the pyramid. The track is a 4 m strip of mud plaster with timber sleepers every ~1.5 m, dark and wet behind the sledge, running 255 m to (180, −235), south of the queens' pyramids, where it would turn for the temple. Spoil heaps are kept off it. The east approach was tried, but from the east any view toward the pyramid looks into the WSW sun and onto its shaded east face; from the SSE the sun is ~100° off the lens axis and the south face is lit.
- **Shot 3** (cinema): new camera from behind and to the side (see shot list); the statue no longer overlaps the pyramid, and the slow push replaces the matched follow. The time-caller now stands on the deck at (1.7, 0.45), facing the crew, clear of the statue. The lashing band round throne and shins is centred at x 0.12 with radius 0.76 × 0.53, outside the shins (x ≤ 0.77).
- **Donkeys** (nature): the three laden donkeys and keeper walk on the camera side, 5–12 m ahead of the sledge and outside the outer rope; they are visible in all shot-3 stills. The shot-6 donkey is now 43 m from the end camera.
- **Quarrymen** (people, structure): the templates now hold tools before baking: a wooden mallet raised in the right hand with a copper chisel in the left (two templates), or a dolerite pounder at the shoulder. Each instance faces its block: floor men face the nearest half-cut block, bench men face the cut face of the bench above, the near group faces `QCutNear`.
- **Shot 4** (cinema): 10 s; starts on a bench edge above the block grid with the quarrymen large in frame, then cranes out to the pyramid.
- **Shot 5** (cinema): end target z 22, shifted so the arris sits left of centre; the priests stay in frame to the end.
- **Shot 6** (cinema, audio): 12 s; end camera at 500 m (apex above the sun line); end lens 28 mm with target z 42, so the walkers 38–43 m ahead are in frame (the review's suggested 25 m and target z 69.5 would put them below the frame).
- **Shot 1** (cinema): the barge overtakes and moves across the frame.
- **Shot 2** (light): −0.75 EV.
- **People**: a scene wrapper `person()` flattens the toolkit nose (protrusion ×0.55) and raises the officials' `long_kilt` hem from 0.22·s to 0.40·s (calf length).
- **Nature**: acacia `card_density` 1.0, `disp` 0.6; papyrus #5E7A30; reed plumes buff (#B49A6A); 1500 clustered herbs on the grove floor; the egret comment is corrected; the haul-road kites are removed.
- **Timing**: 8 / 10 / 12 / 10 / 8 / 12 s. Every animation is keyed in shot-local frames from frame 1 and lasts at least its shot (barge 12 s, sledge and haulers 13 s, priests ~10.6 s, shot-6 walkers ~17 s, cattle grazing 300 frames); none is keyed against film time.
- **Not done**: no pyramidion glint is claimed (no frame shows one). No compositor glare: the sun disc relies on the final bloom. No noise on the quarry bench edges and no second channel-cut grid. Sycomore bole height is unchanged. Audio items are handled centrally.

## r4 changes (reviews/r3)
- **Shot 1** (cinema major): the camera is near-locked with a fixed aim (`A1b = A1a + bdir*3`, the camera trucks the same 3 m), so the barge's 13.6 m of travel shows: its stern moves from ~0.25 to ~0.5 of the frame width and the bow leaves frame right. motion_check flags it STATIC (move 0.3 %, measured on the background); the hold is deliberate, and the moving barge is the motion.
- **Shot 3** (cinema major): instead of the reviewer's west-side camera (from there the statue and pyramid are ~65° apart and cannot share a 28 mm frame; at that position the pyramid apex is off the left edge), the camera moves to the east side, where the statue and pyramid are only ~50° apart. The statue is now ~0.2–0.3 of the width and about 40 % of the frame height, in three-quarter profile, with the crew between it and the pyramid. motion_check: move 5.4 %, pan 5°, no crop of `KingStatue` or `Pyramidion`. The statue granite is lighter (#8A4A3C, roughness 0.4) so it reads on the shaded side.
- **Shot 3** (history, people, structure minors):
  - The pourer rides the front of the sledge. The time-caller claps (arm sine, 1 s).
  - The throne back slab now touches the torso (front face at x −0.2).
  - The plinth ropes now sit at x 0.45 and 0.95, in front of the throne. The back rope is at x −0.38.
  - Water-carriers: one carries a shoulder jar and walks in, and two turn to the haulers.
  - Donkeys, keeper and overseer have moved to the camera (east) side.
- **Shot 4** (people and structure majors, history minor):
  - Half-cut blocks are 0.55 m high on a 2.6 × 2.0 m pitch, so the channels are 0.7 m wide.
  - The men stand at the channel crossings or on block tops, so their legs show.
  - Strike pose: mallet arm at −1.9 (top of the swing) or −1.45 (mid-swing) for the baked templates. The chisel hand is set low (elbow −0.6). They lean 20°.
  - The pounder is held two-handed in front, with a 25° lean.
  - The six floor men nearest the camera are live figures. Their mallet arm swings −1.9 ↔ −1.2 on a 14-frame sine at random phases (checked in bpy: e.g. −1.26/−1.68/−1.84/−1.42 at frames 1/4/8/11).
  - Six more channel-cut grids across the floor at mixed stages (0.55 m half-cut, 1.1 m channels only, 20 % extracted). A part-cut stepped face on the south side of the floor.
  - Bench sides are built from ~12 m segments whose cut edge wanders ±0.6 m.
  - A camera-invisible warm area light (60 × 20 m, 2000 W, ~3500 K) on the sunlit east side throws bounce into the floor.
  - The end target is shifted 62 m east, so the pyramid sits left of centre and the queens' pyramids are whole in frame.
- **Nature**:
  - Sycomores use the toolkit's `crown='lobed'` with lobed leaves, `crown_flat` 0.75, `card_density` 1.2 and `disp` 0.5. Acacias also use `crown='lobed'`.
  - Trees beyond 450 m of the shot-2 crane use `far_lod` sycomore and acacia templates. 60 card trees are scattered within 450 m.
  - Papyrus: translucency 0.1, 70 culms, 120 rays. Grove herbs: `cluster_sigma` 3.
  - A goat flock (7 goats, herdsman in a loincloth; no sheep, since the fat-tailed breed is not Old Kingdom) browses on the harbour mound (in the scene; not confirmed visible in the shot-2 stills).
- **Shot 2** (cinema minor): the end camera is pulled back 15 m (and 2 m up), so the valley temple is clear of the bottom edge.
- **Horizon fog** is left to the toolkit clamp (no per-shot fog values in the scene).
- **Walk arm swing**: no non-hauler walker passes a small `arm_deg`. They use the toolkit default (18°). Only the haulers pass 10, and their arms are posed by `hold(pose='pull')`.
- **Not done**:
  - No silt-colour mask on the grove floor (the ground material is shared plateau-wide).
  - No extra papyrus clumps on dry sand (they would be out of habitat).
  - No umbel-size or culm-width control (no toolkit parameter).
  - Shot 2's opening frame still has ~8 % of pixels below 8 (backlit trunks). This was 37 % at one point in this round, with denser near trees.

## Round-5 changes (r4 reviews)
Timing changed (cinema): shot 3 is cut from 12 s to 10 s and shot 6 grows from 12 s to 14 s, so shots 4/5/6 now start at 28/38/46 s. `out/shots/01.json` was re-dumped (8/10/10/10/8/14 s, 60 s). Shot names are unchanged.

**Toolkit migration (people; PASS 5 waist pivot)**
- Rowers (shot 1): `hold(pose='pull', lean_deg=14, stance='brace')`. The root stays upright, and the stroke is a sine on `W.waist(rw).rotation_euler.x`, keyed in a check build at 14 ± 11° (3–25°) on the oar's phase. The r4 root tilt is gone; it would now have doubled the lean.
- Quarrymen (shot 4, people major): `W.set_lean(qp, 20 | 25, stance='brace')` replaces `qp.rotation_euler = (lean, 0, 0)`. The legs stay planted on the channel floor or block top, with the front knee at 0.3 and the rear leg 0.25 back. In the shot-4 still (r5_01/v3/shot04/0020) no leg sticks out into the air and no figure leans back off his block.
- Mallet stroke: the top of the swing is now shoulder −2.3 with the elbow at −1.3, so the mallet head is above and just behind the head. Impact is at −1.2 / −0.4. The six live men swing shoulder and elbow together on the 14-frame sine, keyed at −2.29…−1.21 rad and −1.30…−0.40 rad (QLive0). The baked templates are at the top of the swing (−2.3/−1.3) and at mid-swing (−1.75/−0.85). The quarry-sledge haulers also get `stance='brace'`.

**Cinema**
- Shot 3 now reads as a moving shot (minor). The reviewer's camera was projected first: 5 m nearer and 0.8 m lower, then 8 m across the track. With it, the statue's head leaves the top of the 2.39:1 frame at 24 mm and the statue exits frame right, so it was not used. Instead the camera pushes in at 22 mm, from 6 m behind / 7.5 m east to 1 m behind / 5.5 m east at 2.2 m, while the sledge moves 4.2 m. The statue grows about 1.22× and travels across the static pyramid: motion_check gives subj 5.5 % and scale 1.22 with no flag. The aim now holds the whole queens' group in frame, with its right edge at about 0.94 (r4 cut a pyramid at the right edge). The apex sits about 0.1 under the top edge (r4 had ~45 % empty sky). The statue is still seen from the rear three-quarter: a frame that holds both the face and the pyramid would need the statue and pyramid >74° apart, which no 22–24 mm frame from this road can do.
- SUBJECTS now covers every shot with a hero:
  - flood: the stern rowers' kilts (they stay in frame while the bow leaves it, so the hold no longer reads STATIC: subj 27.8 %)
  - harbour: Pyramidion
  - haulers: KingStatue alone
  - slope: the priests
  - silhouette: Pyramidion and Walker6_0
  - Shot 4 has no single hero (quarrymen at the start, the pyramid at the end) and is judged on move (36.8 %) and pan (25.6°).
- Shot 6 (minor): the end aim is 25 m right of the apex line and the end lens is 27 mm. The pyramid sits slightly left of centre (apex x ≈ 0.46). A larger shift was projected: with the pyramid on the left 40 % (≥ 75 m), two of the four queens' pyramids are cut at the left edge, because the queens overlap the pyramid's left half from this axis. The walkers start 30 m nearer (11–14 m instead of 38–41 m). They end about 26–29 m from the camera, low in frame, at roughly 3× their r4 size. Starting them nearer still would put their feet below the frame from a 4.5 m eye height.

**History**
- Shot 5 casing:
  - The course joints are darker (depth 0.15 → 0.3, width 2.5 cm) and also cut into the bump as a shallow groove, so they catch the grazing sun on the lit face.
  - Courses are 1.25 m and narrow to 0.9 m above z 60 (object-Z remap in `_casing_courses`). Vertical joints are staggered per course at a 2.1 m pitch.
  - The joints now read on both faces in r5_01/v2/shot05/0096.
  - The separate pavement course was already there and is unchanged.
- Shot 3 time-caller: he now stands on the statue's knees (sledge-local (0.6, 0, 1.84), soles 2.24 m above the road), facing down the track to the crew. His claps are keyed on the score's beats: hands meet at shot frames 1, 25, 49, …

**People**
- Overseer (minor): his free hand is on his hip, the staff is planted forward, and he is turned 30° toward the crew.
- Haulers locked to the chant (audio note): the gait cycle is now 2.0 s (48 frames; `lock_pull` sets walk()'s generators to 2π/48 and the knee harmonic to twice that). Steps are 0.42 m, with stride 0.65× the r4 value. A +3° waist heave is added. Phase measured in a check build: the heave peaks (waist 18.8°) at shot frames 1, 49, 97 = film 18.0, 20.0, 22.0 s, i.e. on every second beat of the 60 bpm grid from 8 s. The hip-forward peaks are at frames 11, 59, 107 (0.42 s after each heave), the same for every hauler checked.
- The mannequin body (shot 5, cross-cutting major) is the toolkit's PASS-5 body (trapezius, deltoids, tapered arms, ears, jaw). It is used as is, with no scene change.

**Structure**
- Quarry blocks (minor):
  - Block sizes vary ±12 % and every edge is bevelled 3 cm.
  - The channel floors are trenched 0.1 m below the open floor with a ±0.05 m rough bottom. The floor is now a 0.5 m grid mesh (`QFloorTop`) whose heights come from `qfloor_z()`, which also places the floor men and floor crowd.
  - Three corner blocks are channelled on two sides only and stay joined to the uncut bed (`QBed`).
- Oars (minor): each oar now pivots on a 0.15 m thole block on the gunwale, with the loom 0.22 m above the gunwale line. The loom angle is 0.26 rad so the blades still dip, and the splash rings were moved to the new water line. In r5_01/v2/shot01/0096 the looms pass over the rail.

**Light**
- Toolkit regression, worked around in the scene; this is for the coordinator to lift into lib.
  - With PASS 5, `render_shot()` sets the near-ground ramp once per render call, from the camera at the first frame rendered.
  - That froze the low-camera clamp over the crane shots. In the r5 baseline, shot 2 @0221 and shot 4 @0120/@0221 were washed out. Shot 2 @0221 luma p5 went from 173 to 49 after the fix (mean 202 → 157), and shot 4 @0221 p5 from 118 to 103.
  - `_fog_near_ground_keyed` evaluates the toolkit's own `fog_near_ground` every 4 frames of the shot and keys `fog_far0n/far1n/fog_near_on` on the fog group.
- Shot 2 crowns (minor): exposure is −0.45 EV over frames 1–60 and eases to −0.75 EV by frame 130. The keys are linear, and every other shot clears them. Before the grove-floor change, crushed (<8) at 0020 went from 7.98 % to 5.17 % (p5 4.9 → 7.7), and 0120 from 6.64 % to 5.90 %. With the darker silt floor these are now 6.16 % (p5 6.5) and 6.76 %: still under r4 at 0020, and back to the r4 level at 0120. The leaf cards already had translucency 0.3–0.35, so that half of the review's fix was already in place.
- Shot 3 horizon step, re-measured with the PASS-5 fog: unchanged.
  - New frame, 0120, x=20: sky 217/200/180 → ground 194/164/136 → 184/148/116 over 3 px. The ground 4 px under the horizon is at b/r 0.63, against a target of ≥ 0.8.
  - The r4 frame (0144, x=150) measures the same with the PASS-5 toolkit.
  - Why it does not move: at a 2.2 m eye height, the ground 1–6 px under the horizon is only ~220–430 m away, inside the fog start (350 m). The new clamps (0.4 D, and 0.3× the visible horizon) act from about 1–2 km. `maxf=0.8` changes the fog at 420 m by about 1 %.
  - The only fix that would work is a near-ground haze strong at ~400 m. That would also fog the pyramid's base at 540 m. It is not done; see below.

**Nature**
- Grove floor (minor): `_grove_floor()` adds an elliptical mask round the harbour grove (125 × 105 m, faded over the outer quarter, zero elsewhere) to the shared Plateau material. The mask was checked by rendering it as the base colour (r5_01/dbg3/0020: white over the grove, black on the escarpment). Inside it:
  - silt #5C5446 is mixed in at 60–85 % through an 8 m noise;
  - a dark leaf-litter tint #2E2A1C at 0–85 %, through 1.7 m patches;
  - the specular drops from 0.3 to 0.04 (damp, matted silt).

  Why the specular change was needed: the r4 "pale sand" was mostly the grazing specular sheen of the sand toward the low sun in this contre-jour view. Albedo changes alone barely moved it. With the review's lighter colours (#8A7A5E / #6E6444) the floor patch went from 140/107/68 to 162/127/92 (r5_01/v6), lighter than before. With darker albedo and specular unchanged it only reached 149/115/80 (v8). With the specular drop it reads as dark brown silt: 114/84/51, with mottling (r5_01/v9/shot02/0020, against v3 at the same exposure).
- Far-LOD sycomores and acacias (minor):
  - The leaf is matte (#3E4A26 and #4E5A2C, roughness 0.8, no translucency).
  - The crowns get one subdivision and a 0.25 R cloud displacement of 1.2 m.
  - The sycomore crowns are flattened to an umbrella (×0.6 height, bole lengthened).
  - In r5_01/v2/shot01/0096 they no longer read as glossy, but they are still solid masses.
- Ibis (minor): the toolkit already gives #F1EEE6 plumage with black head, neck and tips. The flock reads grey and brown because it is seen from below against the sun. The white plumage material now has an emission glow. At 0.1 (as on the 02 egrets) there was no visible change in r5_01/v2. At 0.4 the birds read white with dark heads and necks (r5_01/v10/shot01/0096).

**Measured**:
- Preview stills: r5_01/verify. The motion_check table (r5_01/mc.log) has no STATIC, CROP or HEAD flags.
- Final quality, one frame each (4-core machine, other builders running):
  - shot 4 frame 20: 55.2 s render, load average 7.2 → 3.7;
  - shot 2 frame 20: 49.9 s, load average 6.9 → 3.7.
  - Peak RSS is 2.29 GB, including the ~165 s build.

**Not done**
- Shot 3 horizon step (see Light).
- The statue's face does not show in shot 3 (see Cinema).
- Far-LOD crowns are still solid blobs at 800–1300 m. A real fix needs the toolkit's far crown (cross-cutting #3: 0.3 R noise on all `far_lod` crowns, or a card LOD).
- Shot 6 does not put the pyramid on the left 40 %, because doing so cuts the queens.
- The haulers' rope is a static tube: hands rise and fall about ±0.08 m about it with the 3° heave.
- Rowers' hands still do not track the oar handle exactly.

## Round-6 changes (r5 reviews)
No timing or shot-name change; `out/shots/01.json` (8/10/10/10/8/14 s) still matches. Toolkit PASS 6 is used as is (garment drape on the long kilts, `stance='auto'` for idle figures). Verification stills: scratchpad `r6_01/v2` (shots 2–6) and `r6_01/v3` (shots 2 and 4, final state); contact sheet `r6_01/v2_sheet.jpg`.

**Structure (shot 4 quarry)**
- Blocks are no longer loose boxes on a plaza. Every grid is cut into a raised, still-uncut bench (`QBench_*`, bedrock slabs in the block stone) whose top is flush with the block tops. The bench is a 2.8 m frame round each grid footprint, clipped to the pit floor and never laid over another grid's channels or an earlier frame (rectangle subtraction, so no coplanar overlaps). The only openings are the channels: 0.7 m between blocks and 0.65 m round the outer blocks. The low floor is left only where whole grids have already been extracted (where the sledges, crowd and spoil stand).
- One depth per grid (0.55 m half-cut, or 1.1 m deep-channelled for three of the seven grids), not mixed heights.
- Empty sockets: four blocks are levered out (`QSOCKETS`: three in the near grid, one in the second). Each leaves a 2.6 × 2.0 m pit 0.65 m deep in the bench. The other grids keep their random ~20 % gaps.
- The three part-channelled corner blocks are now joined to the bench by filling only their uncut outer channels (`QBed`), flush with the top.
- Quarry walls: every bench face is cut back in three ~1.1 m lifts with 0.3 m (±0.08) set-backs, so the lowest lift stands 0.9 m proud (`QLift*`, ~450 boxes). The y-running faces wander ±0.3 m (it was ±0.6 m), because the deeper offsets left black shaded slots in shot 4. The y-running segments also run 1.6 m past the corners. A noise displacement was not added; the lifts carry the read.
- Floor men are snapped to the channels. Each stands at mid-channel, square to the side face of the block he is cutting. The mallet template was measured: at impact the head is 0.87–0.96 m ahead, 0.68 m up and 0.24 m to the side, so it comes down on the block top 0.4–0.6 m in from the arris. The frozen men are now 60 % at impact (new template `QuarrymanBaked3`) and 40 % at the top of the stroke. The mid-swing "horizontal sweep" template and the pounder are no longer used on the floor. The bench-face men were found to be standing inside the bench (r5 bug). They now stand 0.9 m out from the lowest lift of the segment they face, and the impact head lands on that lift.
- Check (`r6_01/qcheck2.log`), using the evaluated lowest mallet-head vertex against block / bench / lift boxes:
  - the six live strikers at their impact frame: 0.001–0.071 m;
  - all 38 frozen impact men: median 0.026 m, max 0.057 m, none above 0.15 m.
  
  `W.assert_near(mallet, block)` prints TOOL FAR 0.4–0.7 m for the live men. That number is not a real gap: it measures vertex to vertex, the box has vertices only at its corners and bevels, and the head lands mid-face.
- The strikers' poses (round 5) are unchanged. The people minor (sagittal stroke) is not done, at the coordinator's request.

**People**
- Shot 5 walkers (major), together with the shot-6 walkers and the shot-3 donkey keeper, through the new `walker_fix()` after `walk()`. Free arms roll in 0.06 rad and the elbows bend −0.25 rad, so the hands come to the side of the kilt with no lit gap. `walk()` keys only rotation x, so the swing is kept. Arms posed by `hold()` are left alone.
- Kilts (all kilt and long-kilt figures, in `person()` → `_kilt_hips`): the frustum is reshaped over a hip and gluteal mass centred at 0.9·s, +18 % in width and +32 % at the back. It eases out quickly toward the belt (narrow waist) and slowly toward the hem.
- Shendyt front panel (`shendyt_panel`, walkers only): a trapezoid of 11 knife pleats, 0.006·s deep, 4 mm proud of the kilt front, from the belt to 0.55·s. It stops above the knee, so the swinging thigh never meets it.
- These were checked in a standalone walker rig (`r6_01/walk0.jpg` → `walk2.jpg`, back, side and front) and in shot 5 (v2/shot05: arms closed, hips, panel).
- A carrier: the second figure in shot 5 carries a wooden chest on his right shoulder, steadied by the raised hand (v2/shot05/0016–0177).
- The shot-3 figure that "stands bolt upright with a straight arm" at the right of 0120 is the donkey keeper, not the overseer. His stick is now held forward in a bent arm (`hold 'front'`), and his free arm gets `walker_fix`. The overseer itself is unchanged: hand on hip and staff forward, from r5.

**Nature**
- Grove floor (why r5 did not show): the r5 claim was wrong. v9 and the review pack show the same pale floor. A red test albedo inside the mask rendered 203/108/73, against 181/23/0 with the specular at 0. The floor at 3–10° grazing was a Fresnel sheen of the bright sky. Principled v2 keeps the grazing rise for any IOR level above 0, so r5's drop from 0.3 to 0.04 did nothing visible. The grove mask now takes the level to 0.
  - Silt is now #6E604A and litter #4A3C28. The litter noise has a 5 m scale with a hard 0.45–0.55 ramp, giving 2–4 m blotches.
  - The floor patch now measures 57/37/11 (dark brown silt), against ~200/150/110 sand before.
- Litter (`_grove_litter`): 300 fallen dry palm fronds (2–3.2 m, curved, tapering) and 600 leaf-litter cards (#6E5A3A) within 1.2 × 5 m of the harbour-grove palms, as one merged mesh. At the shot-2 distance they read as texture in the floor, not as single objects.
- From the top of the crane (0221), the "trees standing in water" are on the dry bank strip at the escarpment foot (x 775–815). The grove the crane rose through is below the frame. 88 date and doum palms at ~7 m spacing now stand on that strip.

**Light**
- Shot-2 crush: the exposure is held at −0.45 EV to frame 130, easing to −0.75 EV by frame 200. Exposure alone cannot reach the target, because the hazy sky beside the crowns is already at ~245.
- A camera-invisible (and glossy-invisible) 24 × 12 m area fill, `GroveFill` (7 kW, warm), sits behind the crane start and is aimed WSW along the view.
- Crushed (<8): 0020 is 3.85 % (r5 6.2 %, p5 10.1) and 0120 is 3.20 % (r5 6.7 %). 0221 is unchanged at 0 %. Nothing clips.
- Shot 6 shade colour: left to the grade (`shadow_tint`), as instructed.

**Cinema**
- Shot 6 end: the reviewer's fix (end camera 12 m south) was projected first (`r6_01/tools/proj6.py`). It moves the queens' row by less than 0.01 of the width, and it takes the camera 1.4° off the sun line. The upper slope is only ~1.1° wide at the sun's height, so the sun would show beside it.
  - Instead the end aim swings 40 m left of the apex line, and the end lens opens from 27 to 25 mm. Projected: queens' row x 0.10–0.40 (none cut), apex x 0.55, pyramid base 0.32–0.74. The pyramid now sits right of centre with the queens' mass on the left.
  - The walkers are two groups: the officials on the left (end x ≈ 0.35) and the keeper with his donkey on the right (≈ 0.62). This is seen in v2/shot06/0309.
- Shot 3: C3b keeps the camera 7.5 m east (+2 m lateral travel against r5's closing move), so the statue drifts across the static pyramid. motion_check: subj 5.7 %, scale 1.12 (r5: 1.22), no flag.

**Measured**
- motion_check (`r6_01/mc.log`):

| # | shot | dur | move% | pan | zoom | subj% | scale | flags |
|---|---|---|---|---|---|---|---|---|
| 1 | flood | 8 | 0.3 | 0.0 | 1.00 | 27.7 | 1.02 | – |
| 2 | harbour | 10 | 36.1 | 20.5 | 0.80 | 44.8 | 0.66 | – |
| 3 | haulers | 10 | 1.3 | 0.3 | 1.00 | 5.7 | 1.12 | – |
| 4 | orbit | 10 | 36.9 | 25.6 | 1.00 | – | – | – |
| 5 | slope | 8 | 14.3 | 13.3 | 1.00 | 16.7 | 0.57 | – |
| 6 | silhouette | 14 | 3.6 | 5.1 | 0.83 | 5.5 | 1.60 | – |

- Final-frame timing (`r6_01/final.log`; 4-core box shared with other builders, load average 3.3 → 4.5): shot 2 frame 20 took 51.2 s and shot 4 frame 20 took 53.0 s. The whole run (build ~4 min plus both frames) was 349 s, with peak RSS 2.46 GB.

**Not done**
- Strikers' mid-swing arc in the sagittal plane (people minor): kept as fixed in r5, as the coordinator asked.
- Quarry-face noise displacement (0.04 m): only the lifts were added.
- The overseer's head yaw and staff stride (people minor): the figure the review described was the keeper, and he was fixed instead.
- From r5, still open: the shot-3 horizon step (accepted by the light review), no face on the statue in shot 3, solid far-LOD crowns, rowers' hands not tracking the oar.

## Known weaknesses
- The statue's face is only blocked in (brow, nose, lips, beard); there are no eyes or ears. Shot 3 sees it from the rear three-quarter at 7–10 m, where the throne back and nemes read more than the face.
- The haul track ends south of the queens' pyramids; the turn to the temple is implied, not built.
- Rowers' arms are a static 'pull' pose; the waist stroke and the oar share one phase, but the hands do not track the handle exactly.
- The pour stream is a thin static tube; there is no particle water.
- The workers' town and Wall of the Crow are modelled but appear in no shot. The terraced quarry now carries the "working plateau" reading in shot 4.
