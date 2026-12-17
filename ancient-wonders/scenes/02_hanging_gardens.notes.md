# 02 — Hanging Gardens of Babylon (c. 580 BCE): scene notes

## r4 changes (round-4 revision, per reviews/r3 and the coordinator's priorities)
- **Shot-5 crowns.** Pomegranates use the toolkit's open `crown='lobed'` (7–9 lobes, multistem): separate leaf masses on visible stems with sky gaps. Fig template 2 (the closed sphere at the centre-top of 5/0120, found by ray probe) now uses `crown='lobed'`, 6 lobes, `leaf_shape='lobed'`. Figs 0 and 1 keep the r3 recipe, which the nature reviewer approved.
- **Date-palm trunks** (all garden and avenue palms): a local trunk builder, `fine_palm()` / `_palm_trunk_fine()`, swaps in for the toolkit trunk during template creation only.
  - Diameter is about 0.44 → 0.32 m (0.5 → 0.37 m for the tall palms), against 0.64 m before.
  - Leaf-base rings are twice as dense with half the relief, so the edge reads as texture, not saw-teeth.
  - lib/ is untouched.
- **People.**
  - The scene's own nape-curl ring is removed; the toolkit's two overlapping curl rows are used instead. In 5/0177 the courtier's hair reads as a curled mass, not a bead collar.
  - Every figure is built with `hands='open'`. The elite 'arm_forward' fist became 'point'.
  - Walkers use `arm_deg=17`, and the toolkit's long-robe stride cap applies: no legs show through the robes in shot 5.
  - The lady's back veil tapers to ×0.8 at the waist, its hem dips 5 cm at the centre in a curve, and it has 3 fold ridges.
  - The walking gardener moved to the E edge of the path (visible in 5/0177), with the hoe rotation set to `rot=(1.1,0,0)`.
  - The nearest river-shaduf operator stands on the camera side of the spout trough.
- **Gallery (shot 4).**
  - A second set of 6500 K cards (`ArchSkyB`, 140 W each) on the inner side of each bay faces W onto the arch wall.
  - `ArchSky` is now 300 W and the exposure is +0.4 EV (from +1.0).
  - The arch-side wall measures 170/112/52 at 0108 (r3: 166/93/1), with the warm sun patches kept. The brick colour is not desaturated: the reviewer's #B98A5E is no less saturated than the scene brick, so the cool fill does the job.
- **Etemenanki**: the triple stair copied from film 08. The central flight is 9 m wide and projects 60 m, climbing to z 51 at the stage-2 face; two lateral flights at x ±30 project 40 m to z 33. All are built from 0.5 m step slabs with visible risers. In 1/0018 the central and W flights read.
- **Cameras** (motion_check: move% / pan).
  - Shot 1 is now 9 s and ends at 50 mm, 150 m nearer, aimed at (−60, 0, 20). The garden block fills about a quarter of the frame width (1/0199). Motion check: 13.2 % / 15°, zoom 2.1×.
  - Shot 2: a 7 m truck (RW−12 → RW−5) with a 4° pan. Motion check: 7.8 % / 4.0°.
  - Shot 5: trimmed to 8 s. The camera starts about 3.5 m behind the group and travels 3.4 m (about 50 % of their 6.8 m), arcing 1.85 m E with a 5° pan, so they walk away from it. Motion check: 8.8 % / 5.2°; SUBJECTS (upper bodies) report no crop beyond 10 %.
  - Shot 7: 8.5 s, ends 8 m nearer, and the view is panned 3° right. The clipped sun wedge at the left edge is gone (0.0 % >250 at 0188). Motion check: 4.7 % / 4.2°.
  - Shot 6 is a deliberate locked-off rack focus (motion_check flags it STATIC: the move is the focus pull).
  - Shots 3 and 4 are unchanged: 28.2 % / 24.9° and 18.4 % / 13.1°.
- **Plants and birds.**
  - Hero vine spray: a palmate 5-lobed outline with sinuses cut 0.35 R and teeth 2× larger. Two tendril-and-cluster sets sit exactly 2.6 m from the lens, on the frame-11 focus plane.
  - Quay reeds: a continuous fringe of n-180 clumps every 1.6 m along the ledge foot from y −90 northward (visible in 2/0014–0155).
  - Egrets: their own white material (#F2F0EA, emission 0.4); they read white against the sky in 2/0084.
  - Shot 5: card shrubs and crowns within 3 m of the camera path are culled. In the current layout this removes none, because the nearest are 3.1 m away.
- **Shaduf counterweights**: a smooth-shaded, subdivided, flattened clay lump (z 0.76 of x), not a 10-sided lathe.
- **Retimed shots** (sum 60 s; out/shots/02.json re-dumped): plain 0/9, quay 9/7, reveal 16/13, gallery 29/9, terrace 38/8, rack 46/5.5, dusk 51.5/8.5.

## r3 changes (round-3 revision, per reviews/r2; superseded where r4 says otherwise)
- **Timing bug fixed.** Shots render in shot-local time (frame 1 = shot start). The r2 walkers and birds were keyed in global frames, so they had walked off or flown past before shots 2 and 5 began. Walkers are now keyed from frame −23 (1 s before the cut) and all flocks use `start=1`.
- **Light.**
  - Shot 5 (terrace): `WalkFill` raised to 1500 W (8×40 m, 14 m up, sky-blue #BFD0E8). A second camera-invisible fill, `WalkFillLow` (900 W, 9×3 m, 2.6 m up, N of the camera, facing S), lifts the crown undersides. The exposure is +1.5 EV, and `leaf_ao` darkening is halved for this shot only (a per-shot MULTIPLY on the leaf_ao attribute).
    - Preview histogram: under 6 % of pixels below 16 (5.1 / 4.7 / 5.8 % at 0020 / 0120 / 0221), down from 42–65 % in r2.
  - Shot 4 (gallery): the `ArchSky` 6500 K area lights are now 400 W each (from 45 W). Mean RGB is about 199/149/93 (blue at 47 % of red, up from 26 %). The floor beside the warm sun patches now reads neutral-cool.
  - Shot 1: the far-fog ramp uses `far=(3500, 9000)`.
  - Shot 7: river roughness 0.03 for a sun glint. The river shows as glints beyond the gardens in the first seconds, then the crane-down hides it behind the terraces; the shot is carried by the silhouette against the haze.
- **Shaduf operators are on the ropes.** Each operator has a Stretch-To rope from each hand socket to a `Grip` empty on the pole (the film-07 rope technique), so hand and pole stay connected through the swing.
  - River shadufs: the operator stands on the ledge under the pole's long arm. The grip is at 0.4·L. The bucket rope is 1.09 m, and the ledge is 1.2 m above the water.
  - Relays: the operators stand within about 0.35 m of the pole line, with the grip at 0.6·L. Relay A is yawed −12° so its rope and bucket face the gallery camera.
- **Cameras.**
  - Shot 1: the end lens is 35 mm, aimed at the garden block (target (0, 0, 15)).
  - Shot 2: the camera is at RW−6, aiming at RW−32.
  - Shot 4: a passing water-carrier with a jar, and three oil-lamp niches (soot-stained back, sill, lamp, 6 W 2000 K point light). The end frame is 0.6 m further into the arch.
  - Shot 5: the camera ends at y 9.0, keeping pace about 6 m behind the walkers. The gardener walks on the W edge of the path so he is not hidden. The east avenue row is set back to 4.0 m from the walk axis.
  - Shot 7: the end camera is at z 22, aimed at z 24.
- **Plants.**
  - Vine leaves: cordate outline with serrated margins (about 5 teeth per lobe on drapes; about 11 on the shot-6 hero spray). Tendrils and flower clusters are added inside the rack-focus plane.
  - Pomegranate: `core_ao` 0, flatter crown. Fig: clumped broadleaf crowns with lobed 0.2 m cards.
  - Quay reeds: dense clumps (n 180).
  - A date-palm band 74–110 m from the river centre on both banks, wherever the river runs outside the city walls. In-city palm and poplar scatter raised to 1600.
- **Birds**: the egret file crosses the quay shot mid-frame, within about 40 m.
- **People** (implemented in the scene file, not the toolkit):
  - Courtiers and ladies get a broad fringed spiral wrap from the armpit to the upper thigh, replacing the toolkit's narrow band.
  - Courtiers get two rows of enlarged nape curls.
  - The lady's head-shawl gets a back panel to mid-back with folds.
  - The walking gardener carries a hoe on his shoulder.
- **Palace**: stepped double buttresses and recessed niche slots on the N, S and W façades (Koldewey).

## r2 changes (round-2 revision, per reviews/r1 and REVISION_BRIEF; superseded where r3 says otherwise)
- **Water lifting: shaduf relay (director's decision).** The chain-of-pots, the shaft, the windlass houses and the oil lamp are gone. The pot garland is Hellenistic and as anachronistic as the screw.
  - Three river shadufs on the quay ledge fill a brick cistern. The cistern now sits at y −107..−93, clear of the towers at −110 and −90.
  - A culvert and a bitumen channel run across the riverside strip to a basin at the foot of the gardens.
  - Each of the 5 W faces has a two-stage relay, placed on the arcade pier nearest y −16:
    - Shaduf A stands on the strip below and lifts into a basin on a brick landing (2.6 m high, with steps) built against the pier.
    - Shaduf B stands on the landing and lifts over the parapet. A bitumen chute leads into a basin on the terrace above.
    - A channel along each strip feeds the next relay. The top one feeds the W parapet channel and the header tank.
  - Every pole swings in its own rhythm. **Ropes and buckets hang plumb**: they hang from a pole-tip empty that counter-rotates against the pivot.
  - Each shaduf has an operator with both arms raised, pulling in time with the pole (sine on the shoulders). In r3 he is tied to the pole by ropes; see above.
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
  - Shot-5 walkers: the r2 timing was keyed in global frames (a bug, fixed in r3).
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
  - Gallery: 6500 K area lights in the W arches (not visible to the camera) for cool skylight, at +1.0 EV (r3: 400 W each).
  - Garden walk: see r3 (1500 W + 900 W fills, +1.5 EV).
  - Rack: −0.3 EV.
- **Cinema** (8 / 7 / 13 / 9 / 10 / 5.5 / 7.5 s):
  - The opening travels about 480 m and descends from 170 to 105 m (r3: ending on the garden block at 35 mm).
  - The quay shot aims further out over the river (r3: camera at RW−6, target RW−32).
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

## Shot list (60 s, 1440 frames; r4 timings)
| # | Name | Start | Dur | Lens | Content |
|---|---|---|---|---|---|
| 1 | plain | 0 | 9 | 24→50 | High aerial from the SE, descending 170→95 m: Etemenanki with its triple stair passes on the left, ending at 50 mm with the garden block a quarter of the frame, the river and the western quarter beyond (title card) |
| 2 | quay | 9 | 7 | 35 | Truck and track N over the water beside the quay: river shadufs worked from the ledge filling the cistern, a reed fringe along the ledge foot, boats, white egrets crossing mid-shot |
| 3 | reveal | 16 | 13 | 28 | **Hero** crane from water level over the river wall: the 5 planted, draped tiers rise into frame in raking light, with the relay of shadufs climbing the W faces (Quote 1) |
| 4 | gallery | 29 | 9 | 21 | Dolly N along the tier-0 W gallery (warm arch-shaped sun patches, cool skylight on both walls, oil-lamp niches, a passing water-carrier), turning into an arch mouth to look out at the tier-0 relay (Caption 2) |
| 5 | terrace | 38 | 8 | 35 | Top-terrace walk at chest height: a courtier, a lady and a gardener with a hoe walk S and away from a camera that arcs E behind them; open-crowned pomegranates and figs, slim palms (Caption 1) |
| 6 | rack | 46 | 5.5 | 85 | f/2 rack focus from palmate young vine leaves (tendrils, flower clusters) to Etemenanki in the haze (deliberate locked-off hold) |
| 7 | dusk | 51.5 | 8.5 | 35 | Contre-jour crane down from the SE over the palace to z 21 so the terrace silhouette breaks into the sunset haze; the western quarter beyond (Caption 3, fade) |

## Known weaknesses
- The shadufs swing on sine curves and no water is actually transferred. The operators are tied to the pole grip by stretch ropes, so the rope length varies with the swing (on the relays it is 0.6–2.3 m between hands and grip); the arms are not IK-driven.
- The reveal is front- and side-lit, not backlit: with a western sun this is unavoidable from the river side. The closing shot provides the backlit view.
- Foliage: toolkit crowns with cards. Mid-distance broadleaf crowns still read as soft clumps, and palms dominate the skyline.
- The west-bank and city houses are random boxes. Palace and temple interiors are massing only.
- The brick courses are below thumb resolution.
- Galleries end in solid corner blocks. Soil depth is implied.
- Build time is 72–104 s, depending on CPU load from other agents, with a peak RAM of about 3.4 GB in r4 preview runs (under the 6 GB cap). Under the r4 shared-CPU load the build took 210–240 s. BUILDSTEP lines in the log give per-section times.
  - The bmesh accumulators now start a new chunk every 400 boxes: bmesh ops slow down as one bmesh grows, and this took the houses from 30 s to 2 s.
- The opening shot now flies over the city to make the gardens legible, so the barley fields show only as a distant green-gold band on the west bank. They are clearer in earlier test angles.
- The broad wrap and the lady's back veil are built in the scene file on top of the toolkit figure (the nape curls are now the toolkit's).
- Shot 5: the near fig on the left edge (east avenue row, about 3.1 m from the end camera position) still shows flat card facets. The cypresses and some shrubs (right of frame) still read as clumped balls.
- Shot 5: the gardener's hoe still stands fairly upright above his shoulder rather than lying at 35°.
- Shot 5: the walkers walk away from the camera, so no faces are seen in the film's only close figures.
- Shot 6: the palmate outline and teeth read clearly in 6/0011; the tendrils on the focus plane are thin at preview size.
- The relay is small in the hero reveal. It reads clearly in the gallery shot's closing view and at final resolution, but not at thumb size.
