# 02 — Hanging Gardens of Babylon (c. 580 BCE): scene notes

## r2 changes (round-2 revision, per reviews/r1 and REVISION_BRIEF)
- **Water lifting: shaduf relay (director's decision).** The chain-of-pots, the shaft, the windlass houses and the oil lamp are gone. The pot garland is Hellenistic and as anachronistic as the screw.
  - Three river shadufs on the quay ledge fill a brick cistern. The cistern now sits at y −107..−93, clear of the towers at −110 and −90.
  - A culvert and a bitumen channel run across the riverside strip to a basin at the foot of the gardens.
  - Each of the 5 W faces has a two-stage relay, placed on the arcade pier nearest y −16:
    - Shaduf A stands on the strip below and lifts into a basin on a brick landing (2.6 m high, with steps) built against the pier.
    - Shaduf B stands on the landing and lifts over the parapet. A bitumen chute leads into a basin on the terrace above.
    - A channel along each strip feeds the next relay. The top one feeds the W parapet channel and the header tank.
  - Every pole swings in its own rhythm. **Ropes and buckets hang plumb**: they hang from a pole-tip empty that counter-rotates against the pivot.
  - Each shaduf has an operator under the bucket end, both arms raised on the rope, pulling in time with the pole (sine on the shoulders).
- **West-bank city (consistent with 08).** The western quarter of the inner city now stands across the Euphrates:
  - a towered, crenellated quay wall at x −236;
  - the Imgur-Enlil continued west along y 222, with a W wall at x −1050 and a S wall;
  - about 1700 houses (denser near the river) and four temple blocks;
  - a bridge of 9 boat-shaped stone piers with a timber deck, 46 m S of Etemenanki's centre.
- **Merlons**: stepped merlons now crown every river-wall tower and the new city towers (instanced rings). Etemenanki's blue shrine has merlons on all 4 sides.
- **Planting (the hero)**: all templates are now toolkit species, with several templates per species (different seeds, heights and crowns). Instances get random yaw and anisotropic scale, so neighbouring crowns never repeat.
  - Pomegranate: multi-stemmed (trunk_r 0.06), fine 6 cm leaves, red-orange flower, 4 templates.
  - Fig: low-branching, large palmate (lobed) 20 cm cards, 3 templates.
  - Tamarisk: feathery sprays with pink spring plumes, 3 templates.
  - Cypress ×4, juniper ×2, Aleppo-type pine ×3 (the old acacia umbrella is gone). These are the "imported mountain" trees, concentrated on the top terrace.
  - Oleander (pink/white) and myrtle shrubs.
  - Date palms ×8: flowering spathes (April), offshoots, some with dead-frond skirts.
  - Herbs and flowers as beds (one kind per ~5 m): coriander/caper white, thyme/sage purple, fennel/chamomile yellow, anemone red, leeks blue-green.
  - Vine curtains now hang over the W faces roughly twice as densely. They have rounded cordate lobed leaves; the vine canopy and the rack spray carry tendrils and green inflorescences.
  - Tree density on the strips is up about 35%. Fewer trees are forced to palms near the back faces.
- **Landscape**:
  - Green and ripening-gold barley fields with fallow plots between the canals, on the west bank beyond the wall and south and north of the city (the opening shot's foreground).
  - Dense date groves line the canals and the river, with fbm clumps elsewhere.
  - A continuous Euphrates bank forest (poplar, tamarisk, willow; spacing halved) and a reed fringe outside the walls.
  - Reed clumps at the foot of the quay in the quay shot.
- **People** (toolkit garments):
  - Courtiers wear `garment='babylonian'` (long fringed robe, wrapped fringed shawl, belt), curled_babylonian hair and square beard, a fillet and sandals.
  - Ladies wear a babylonian robe and an open head-shawl with the face visible; the closed veil is gone.
  - Gardeners carry hoes on the shoulder or in front, a basket on the head, or a jar.
  - Porters carry sacks and jars on the shoulder.
  - Punting poles and quffa paddles are held in the boatmen's hands (`hold`).
  - Elite static figures greet, put a hand on the hip or gesture.
  - The custom bandolier shawl is removed.
  - Shot-5 walkers start walking 1 s before the shot and keep walking to the end of the film. Before, they had stopped by then and moved their legs on the spot.
- **Birds** (toolkit species):
  - egrets in file 40–70 m ahead of the quay camera, at the correct speed;
  - an ibis skein through the reveal;
  - white storks with black flight feathers soaring over the river;
  - doves wheeling over the gardens;
  - swallows down the walk in shot 5;
  - a duck raft at the quay.
- **Light and fog**: each shot's setup sets the fog with the new sky-matched fog.
  - Day: dist 4800, maxf 0.68, start 150. Opening: dist 4000, maxf 0.7.
  - Dusk: dist 3000, colour #9E7E70, strength 0.45, which removes the fog wall.
  - Gallery: 6500 K area lights in the W arches (not visible to the camera) for cool skylight, at +1.0 EV.
  - Garden walk: +1.1 EV, leaf translucency 0.5, plus a hidden sky-coloured area fill over the walk.
  - Rack: −0.3 EV.
- **Cinema** (8 / 7 / 13 / 9 / 10 / 5.5 / 7.5 s):
  - The opening travels 330 m (2.3× before) and descends from 170 to 110 m, aimed between the ziggurat and the palace.
  - The quay shot aims further out over the river.
  - The reveal ends a little closer, on the relay side.
  - The gallery dollies N and turns into an arch to look out at the tier-0 relay.
  - The terrace camera moves 0.95 m W of the walk axis, so the group sits on the left third. Facing S, east is screen-left, so the reviewer's `WALK_X+1.1` would have put the group on the right.
  - The rack is 5.5 s.
  - **New closing shot (7.5 s)**: a contre-jour crane down from the SE, over the palace, toward the stepped garden mass. The mass is set against the sunset haze, the glinting river and the western quarter. It is a new direction, not a pull-back.
    - A first try from the palace roof looking due W into the sun gave only black palm silhouettes, so it was dropped.
- Build order was changed so that figures with held props and birds are created before the ~25k scattered instances. Every `view_layer.update()` in `hold()` had been costing about 1.5 s.

## Key decisions
- **Site**: Babylon, on the W/NW riverfront of the Southern Palace (Reade's reading). The origin is the garden centre.
  - The Euphrates flows N→S about 40 m west, behind a crenellated, towered river wall (top +6 m), with a quay ledge at river level.
  - The inner city straddles the river; its western quarter lies across the water.
- **Garden mass**: 120 × 120 m footprint with 5 tiers, each rising 4.6 m (top terrace soil at 23 m).
  - Each tier sets back 11 m on the river (W) side and 8 m on the N and S flanks.
  - The result is a 3-sided stepped mass against the palace wall at x = +60 m.
- **Terrace faces**: every face of every tier is a real arcade.
  - Round-arched openings 3 m wide on a 9.9 m rhythm, in a 1.6 m outer wall.
  - Behind the arcade runs a 3.1 m gallery under a shallow segmental brick vault.
  - On top: cornice, parapet, coping and modelled soil.
- **Materials**: plain baked brick #C4A06A with dark bitumen joints. Glazed brick appears only on the Ishtar Gate, the processional way, the throne-room facade and the ziggurat shrine.
- **Water**:
  - The shaduf relay (above) is the only lifting device. It is attested in Neo-Babylonian and Assyrian art (Sennacherib reliefs).
  - Small cascades fall down the W faces of tiers 1–4 into basins (display water returning).
  - Rill along the top-terrace walk. No Archimedes screw, no chain-of-pots.
- **Surroundings**:
  - Southern Palace: buttressed crenellated walls, room blocks, throne room.
  - Inner double wall at y 222 and the Ishtar Gate with the processional way.
  - Etemenanki 900 m S, built to the Esagila Tablet stages; temenos and Esagila.
  - About 4100 houses on the east bank and about 1700 in the western quarter.
- **Light**: sun at 12° elevation, azimuth 280°, 3700 K, dusty aerosol sky. The dusk shot uses 5° and 2900 K.

## Shot list (60 s, 1440 frames)
| # | Name | Start | Dur | Lens | Content |
|---|---|---|---|---|---|
| 1 | plain | 0 | 8 | 24 | High aerial from the SE, descending 170→110 m over 330 m: Etemenanki passes on the left, aimed between it and the palace at the gardens block; river and western quarter beyond (title card) |
| 2 | quay | 8 | 7 | 35 | Walking-pace track N along the quay ledge: river shadufs filling the cistern, porters, boats, egrets flying ahead over the water |
| 3 | reveal | 15 | 13 | 28 | **Hero** crane from water level over the river wall: the 5 planted, draped tiers rise into frame in raking light, with the relay of shadufs climbing the W faces (Quote 1) |
| 4 | gallery | 28 | 9 | 21 | Dolly N along the tier-0 W gallery (arch-shaped sun patches, cool skylight), turning into an arch mouth to look out at the tier-0 relay (Caption 2) |
| 5 | terrace | 37 | 10 | 35 | Top-terrace walk at chest height: a courtier, a lady and a gardener walking S on the left third; the brick-paved, rill-lined avenue recedes on the right (Caption 1) |
| 6 | rack | 47 | 5.5 | 85 | f/2 rack focus from young vine leaves (tendrils, flower clusters) to Etemenanki in the haze |
| 7 | dusk | 52.5 | 7.5 | 35 | Contre-jour crane down from the SE over the palace toward the stepped garden mass, set against the sunset haze, the river and the western quarter (Caption 3, fade) |

## Known weaknesses
- The shadufs swing on sine curves. No water is actually transferred, and the operators' arm motion is approximate, not contact-exact.
- The reveal is front- and side-lit, not backlit: with a western sun this is unavoidable from the river side. The closing shot provides the backlit view.
- Foliage: toolkit crowns with cards. Mid-distance broadleaf crowns still read as soft clumps, and palms dominate the skyline.
- The west-bank and city houses are random boxes. Palace and temple interiors are massing only.
- The brick courses are below thumb resolution.
- Galleries end in solid corner blocks. Soil depth is implied.
- Build time is 72–97 s, depending on CPU load from other agents, with a peak RAM of about 4.7 GB. BUILDSTEP lines in the log give per-section times.
  - The bmesh accumulators now start a new chunk every 400 boxes: bmesh ops slow down as one bmesh grows, and this took the houses from 30 s to 2 s.
- The opening shot now flies over the city to make the gardens legible, so the barley fields show only as a distant green-gold band on the west bank. They are clearer in earlier test angles.
- The toolkit head-shawl reads as a pale hood from behind, and the toolkit Babylonian shawl is still a fairly narrow diagonal band.
- Near-camera crowns in the walk shot (shot 5) are lush, but the cards on the crown cores still show some faceting in deep shade.
- The relay is small in the hero reveal. It reads clearly in the gallery shot's closing view and at final resolution, but not at thumb size.
