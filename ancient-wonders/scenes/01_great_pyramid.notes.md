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
| 1 | flood | 0 | 8 | 50 | Low over the flood. The Tura stone barge rows downstream (NW, with the current), its mast and sail struck and stowed on a crutch, 8 oars and rowers working. The camera trucks ~35 m with the barge. Pyramid on the left third of the horizon; an ibis skein crosses close; Egyptian geese raft in the foreground. |
| 2 | harbour | 8 | 10 | 50→40 | Crane up through the date/doum-palm grove on the harbour mound, holding the palm layer (mid key at 4.5 s), to reveal the valley temple, the causeway on its embankment, and the pyramid. Cattle graze on the mound. |
| 3 | haulers | 18 | 12 | 24 | **Hero action** (r2 second pass: low front three-quarter, see below): a red-granite striding royal statue (white crown) on a sledge, hauled east toward the mortuary temple by 36 men on 4 ropes. They lean into the ropes with hold pose 'pull'. A man walks ahead of the runners pouring water from a jar onto the sand, and a time-caller stands on the sledge with his arm raised. An overseer with a staff walks in the near ground; laden donkeys and a keeper walk behind. The camera tracks the sledge. The whole pyramid stands ~870 m behind. |
| 4 | orbit | 30 | 7 | 22 | Starts on the first bench inside the terraced quarry among quarrymen cutting blocks, then cranes up and back out of the pit. The pyramid rises behind the quarry's north rim; the queens' pyramids stand to the right. |
| 5 | slope | 37 | 8 | 20 | Low and close at the NW corner, on the arris diagonal. The shadowed north face and the sunlit west face split the frame. Officials and a lector priest (long kilt, diagonal white sash, shaven head, papyrus roll) walk away from the camera toward the corner, then a slow tilt climbs the arris. |
| 6 | silhouette | 45 | 15 | 30→36 | **Closing**: a slow push and crane-down from the ENE, straight down-sun, into the pyramid's shadowed east face. The pyramid's long shadow runs toward the camera. At the end the sun slips behind the pyramidion. Two officials, a keeper and a donkey walk toward the temple in the foreground. |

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
- **Rhythm**: 8 / 10 / 12 / 7 / 8 / 15 s. The film closes on a 15 s push into the silhouette, not a pull-back.

## r2 second pass (coordinator notes)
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

## Known weaknesses
- The statue's face is only blocked in (brow, nose, lips, beard); there are no eyes or ears. At the shot-3 distance it reads as a mass, not a portrait.
- The statue travels away from the pyramid (WSW), chosen for the camera angle; its destination is off-screen.
- Rowers' arms are a static 'pull' pose; the body sway and the oar share one phase, but the hands do not track the handle exactly.
- The pour stream is a thin static tube; there is no particle water.
- The workers' town and Wall of the Crow are modelled but appear in no shot. The terraced quarry now carries the "working plateau" reading in shot 4.
