# 04 Temple of Artemis at Ephesus: scene notes

- Scene: `scenes/04_temple_of_artemis.py`
- Brief: `research/04_temple_of_artemis.md`
- State shown: the Late Classical / Hellenistic rebuild ("Temple E"), complete and in use, c. 300–250 BCE.
- Time of day: early September, about 17:45 solar time. Sun azimuth 262°, elevation 12°, 3700 K. The light falls warmly on the west facade.
- Dusk (shot 7 only): the shot's setup switches to elevation 2.2°, 2500 K, a dimmer sky and rose-violet fog.

## Decisions
- **Orientation and origin.** The origin is the temple centre at marsh level, with +Y north. The facade faces west (-X). The altar court is centred 30 m west of the lowest step, at x = -106.
- **Crepidoma.** 13 steps of 0.20 m (2.6 m total). The lowest step is 127.4 × 73.4 m and the top step is 118 × 58 m. The column ring gives a stylobate of about 115 × 55 m.
- **Columns (127, all instanced).**
  - Outer ring: 8 columns on the west front, 9 on the east rear, 21 on each flank.
  - Second ring: the inner flank rows line up with the second front column.
  - Pronaos: 4 × 4 columns.
  - Opisthodomos: 3 × 3 columns.
  - The total is printed as `COLUMNS 127` at build time.
  - The west front bays are graded (centre bay 9.6 m, then 7.8, 6.9 and 6.5 m). The east rear has 9 equal bays and the flank bays are 5.63 m.
- **Column order.**
  - Column height is 17.65 m: base 1.35 m, shaft 15.3 m, capital 1.0 m.
  - Lower diameter 1.83 m, upper diameter 1.55 m, with slight entasis.
  - 24 flutes with flat fillets; the fillet edges are marked sharp.
  - Asiatic base: square plinth, a spira of two scotiae with double astragals, and a horizontally fluted torus.
- **Ionic capital, built procedurally.**
  - Astragal at the top of the shaft.
  - Echinus with real egg-and-dart geometry (24 eggs), with thin cinnabar darts.
  - Waisted bolsters with a balteus, and a canalis with sagging lower fillets.
  - Volute fronts are log spirals of 3 turns with a concave channel and a raised fillet.
  - Gilded eyes 0.25 m across; volute span about 2.6 m.
  - Two-step abacus whose lower band is painted red.
- **Columnae caelatae.** The 36 westernmost columns are sculpted: the two front rows plus the first flank and pronaos bays.
  - Each has a 1.82 m lowest drum carrying a ring of 7 life-size draped figures. The figures are custom lofted relief geometry: chiton with deep folds, a diagonal himation, arms in varied poses. They stand about 0.15 m proud of a pale-blue painted ground.
  - The 8 columns of the outer west row also stand on 1.8 m square pedestals, with three figures in relief on each face. Their shafts are shortened so that every capital sits at the same height.
  - Polychromy stays muted: pale drapery, faint flesh tone, dusty rose and grey-blue mantles.
- **Entablature.**
  - Three-fascia architrave with a painted blue and red crowning moulding.
  - Dentil band all round. There is no frieze.
  - Geison with a blue fillet.
  - Flank sima with a painted band and lion-head spouts every 1.5 m (marble heads with gilded manes).
- **Pediments.**
  - 14° pitch, with a recessed Egyptian-blue tympanum.
  - Three openings (centre 3.4 × 4 m, sides 2 × 2.3 m), shown as dark recesses with marble frames.
  - Raking geison and sima with a red stripe.
  - Gilded palmette acroteria at the apex and corners.
  - The apex is about 28.5 m above the stylobate.
- **Roof and interior.**
  - The roof is corrugated marble pan-and-cover tiles.
  - The sekos is hypaethral: the roof has an opening over the open court, following the brief's recommendation.
  - The peristyle has a cedar-beam ceiling over blue-painted panels.
  - The great door is 6.4 × 13 m with bronze leaves standing open.
- **Cult statue.** A naiskos with four small Ionic columns stands at the east end of the court. It holds Artemis Ephesia, carved in dark wood: a 2.1 m model scaled 1.4 to about 2.9 m (r3), the size of the Roman marble copies. Her attributes:
  - a mural crown (polos ringed with crenellated towers) and a gilded disc nimbus;
  - forearms extended, with wool fillets hanging from the hands;
  - four rows of amber ovoid pendants on the chest;
  - a gilded pectoral;
  - a sheath-like ependytes with framed gold panels of animal protomes and bees;
  - two small gilded deer, one on each side.
- **Altar.** A U-shaped court 25 × 40 m, open to the west. The colonnade is made of the temple column scaled to (0.36, 0.36, 0.24), about 1:9 (r3). The altar table stands on a 6-step base with a fire (r6: the toolkit `W.flame_mat` / `W.flame_tongues`, a soft-tipped orange body with a core that blooms, plus two point lights).
- **Landscape.**
  - Flat Cayster marsh with pools and reed beds, and a meandering river channel to the north.
  - The lagoon coast lies about 1.4–1.9 km west.
  - Ayasoluk hill (100 m, 0.5 km NE) carries a small settlement, with no castle and no basilica.
  - Mount Pion (155 m) lies about 1.3 km SW, and the Koressos ridge (about 360 m) lies further south.
  - The Lysimachan city occupies the saddle, with houses, a stoa and a city wall.
  - Distant ranges close the view to the north and east.
- **Flora.** Oriental plane, white poplar, cypress, olive, tamarisk, pine, stone pine and maquis, plus common reed with plumes (r2; r6: toolkit frond panicles on the tallest culms only) and willow clumps on the pool margins (r5/r6). None of the brief's anachronisms appear.
- **Fauna.** Tame sacred fallow deer (a buck and does) grazing about 100 m from the altar, egrets, a late pair of storks circling high, a garlanded sacrificial bull, a grazing flock of sheep and goats with a herder (r4), and a few honeybees (too small to read at thumb size).
- **People.**
  - About 34 animated walkers in chitons and himatia, about 65 % undyed wool and linen, the rest in muted madder, woad, weld and walnut dyes; most women wear head shawls.
  - The procession follows the sacred way, passes the altar court, climbs the steps and enters the pronaos. The toolkit `walk(turn=True)` turns them at the corners.
  - The Megabyzos (purple-red robe, Persian tiara, gilded staff) and Melissai in white with gold fillets stand at the altar.
  - Static crowds stand at the altar, on the steps and in the pronaos. Two kosmeteirai stand before the statue.
- **Per-shot setup callbacks** set the day or dusk sun and fog, the exposure, the sekos lights, and the camera lens shift.
  - Shots 4 and 5 use a level camera with an animated `shift_y` instead of tilting the camera, so the columns stay perfectly vertical.

## Shot list (60 s total: 8 / 7 / 10 / 6 / 11 / 9 / 9)
| # | Time | Name | Description |
|---|---|---|---|
| 1 | 0–8 s | lagoon | Starts 4 m over the open Kaystros lagoon, past a raft of mallards and a reed bed, with a skein of egrets crossing. Rises to 52 m and pushes ~200 m nearer (r4). r5: ends at 85 mm with the aim 75 m left of the temple, so the temple sits on the right third (screen x 0.58–0.69) and Ayasoluk is the counterweight left of centre. 40 → 85 mm. |
| 2 | 8–15 s | reeds | Opens sharp on a green reed clump (purple-brown plumes) 23° left of the temple, then pans right onto the sunlit west facade while racking focus (80 mm since r5, f/2.8; at 85 mm the apex acroterion touched the top edge). Egrets wade in the hero pool, tame fallow deer (three grazing, two heads-up) stand ~55–60 m out, and a sheep-and-goat flock with its herder grazes at the right edge (~120 m). No reed clump reaches into the facade's view cone. The opening is +0.4 EV, easing to 0 by frame 80. |
| 3 | 15–25 s | altar | Behind the crowd at the altar: the white bull with gilded horns, garland and halter is led in on two lead ropes by two attendants, with two aulos players (pipes at the lips) ahead of it, toward the Megabyzos and Melissai at the fire. Cranes up (16 m by t=3 s, 19.5 m by t=6.5 s, clearing the north stoa); the target settles on the facade by t=6.5 s, then (r5) the camera trucks 15 m north and back to (ALTAR_X-15, 38, 20), aim (-60, 0, 16.7), so the apex acroterion ends at 0.91 of the frame height. 28 mm. |
| 4 | 25–31 s | drums | Lateral dolly along the sculpted pedestals and drums of the west front, with a slight push-in, rise and a ~21° pan (r4: the pure parallel dolly measured STATIC). 40 mm, f/5.6, lens shift 0.24, raking golden light. |
| 5 | 31–42 s | forest | r4: walking into the forest of columns between the double front rows, looking UP from the first frame (16 mm, ~18° up), tilting to ~46° so it ends among the capitals and the cedar ceiling, with a pronaos capital right of centre. Deliberately converging verticals; no lens shift. +0.25 EV over the last 80 frames. |
| 6 | 42–51 s | sekos | Dolly from the pronaos through the great bronze door (opened ~85°) into the daylit hypaethral court, ending at x=-9 (target Z0+5.6) on Artemis Ephesia in her naiskos, pediment and podium in frame. r6: the camera drifts 1.3–1.5 m south over the push (y -0.6 → -1.9, aim y 0 → -1.42), so the naiskos settles at screen x ≈ 0.44 with the south lampstands at 0.55 and 0.74. 40 mm constant. |
| 7 | 51–60 s | dusk | r5: lateral dolly (20 m, 35 mm; r6: rising 17 → 23 m, was 14.5 → 13) north-west of the altar court at dusk, from (-184, 50) to (-172, 66), panning 3°. The sunlit west front settles on the left (screen x 0.17–0.55, apex at 0.78), and the altar fire, seen through the court's open west side, slides out from in front of the facade's south corner to the right of centre (x 0.59–0.66). This replaces the crane-down onto a centred facade (05 also closed that way). Exposure 0.6 and sky light 0.108. |

## Known weaknesses
- Columns converge slightly in perspective in shots 2, 3 and 7. These are tilted conventional shots, so the convergence is natural; only shots 4 and 5 use lens shift.
- Relief figures are height fields (one surface per drum or face): there are no undercuts, and arms read as rounded bars. The paint regions follow the 8.5 mm grid, so the hair edges are slightly stepped up close.
- In shot 2 the deer are small and partly hidden by the grass; they read as grazing animals but carry little of the frame.
- People: the procession uses the toolkit walk with knee bend and turns. Feet still do not lock to individual step treads on the crepidoma.
- The temenos ground is a single flat box.

## r2 changes
- **Structure.**
  - Found and fixed the real cause of the dark sekos: the geison, its fillet and the sima were full slabs over the whole temple, which roofed the "open" court. They are now rings with the hypaethral opening cut out. The court is lit by the real sky and sun, and the fake CourtFill and WallSun lights stay off.
  - Altar-court roofs are now solid closed wedges with gable ends that interpenetrate at the corners, so there are no voids.
  - Corner capitals: a two-faced capital crossed with its 90° copy, so volutes face both outer sides.
  - Front bays were re-derived from the brief's ratios, scaled to the 52 m front: 9.64 / 8.07 / 7.17 / 5.94 m.
- **Sculpted drums.**
  - Rewritten relief figures with five kinds: draped, veiled (Alcestis type), Hermes with chlamys and petasos, winged Thanatos with sword, and nude youth.
  - Painted hair caps, mitten hands and elbows bent about 120°.
  - 3 drum compositions arranged in overlapping groups at two depth layers. 3 drum variants and 2 pedestal variants.
  - Painted colours: drapery, warm skin, two mantle colours, dark hair, blue-grey ground.
- **Marble.** Subtle diagonal wave-texture veining (kept faint on the walls), sss 0.08 for warm translucency, dirt in the crevices. Mouldings keep their red and blue paint.
- **People (new toolkit).**
  - Worshippers wear Greek short hair and sandals. Women get head shawls; men wear himation, chiton or exomis, some with petasos or pilos. (r3: exomis now for attendants only.)
  - The Megabyzos wears a Persian tiara (not a polos) and carries a gold staff via `hold`.
  - Melissai wear fillets.
  - The procession uses `walk(knee=True, turn=True)`, and the local `walk_turning` was removed.
  - Offering bearers carry hydriai on the shoulder and kanoun baskets in front via `hold`.
  - Two aulos players with paired pipes (one per hand) walk ahead of the bull.
  - Twelve posed static crowd templates (greet, raised, hand_on_hip, arm_forward).
  - The step crowd was moved to the north half so it no longer blocks shots 4 and 5.
  - People, props, animals and birds are all built before the column and vegetation instancing (`build_life`).
- **Animals.**
  - The bull is now `make_cattle(coat='white')` with short horns that are gilded, plus a garland on the neck, walked in with `walk_quadruped`.
  - Deer are `make_deer` (a palmate-antlered buck and does) with `graze`. They are tame sacred deer, ~100 m from the altar.
  - The gilded deer statuettes by the cult image also use `make_deer`.
- **Birds.** A mallard raft and a crossing egret skein in shot 1, egrets wading in the hero pool, circling storks and egrets over the marsh, and a duck skein at dusk.
- **Nature.**
  - Lombardy poplars were removed. They are replaced by white poplar (*P. alba*, silver undersides) and oriental planes.
  - Reed beds are `make_reeds` with leaves and plumes (n 380, r 7.5) in a clustered scatter along the water's edge.
  - Tamarisk thickets (kind 'tamarisk') and riparian poplar and plane belts sit on the damp ground.
  - The hills carry clustered pine and stone pine, multistem maquis and olive groves in rows.
  - Grass and herb ground cover is placed near the shot-2 and altar-court cameras.
  - The sanctuary is excluded from all scatters, and no grove trees stand within 45 m of the dusk crane path.
- **Light.**
  - Altar and lamp fires use the film-07 lathe-tongue material: 4D-noise cut-out with a #8A2406 → #F26A16 → #FFA848 gradient and animated flicker. Strength is 2.6 by day and 1.3 at dusk. (r3: lamps are now unlit; the altar fire is retuned, see r3.)
  - The altar point light is now 5000 W by day and 4000 W at dusk.
  - The sekos uses exposure 0.3, a 220 W StatueKey, and a warm reflector card that is invisible to the camera and seen only in glossy, for the gold. The door leaves are opened to ~85° for a broader sun shaft. (r3: 320 W frontal-high, card 10.)
- **Fog.** Retuned for sky-matched fog. Day: dist 7000, maxf 0.6, start 400. Lagoon aerial: dist 8000, maxf 0.62, start 700. Dusk: dist 5000, maxf 0.75.
- **Cinema.**
  - Shot lengths now vary, and the closing shot is a 9 s crane-down rather than a pull-back.
  - Shot 1 starts low over the water with birds.
  - In shot 2 the camera moved 0.4 m and the reed lane was widened. (r3: now 1.2 m plus a cone cull, see r3.)
  - Shot 3 has a t=6.5 s key on the facade.
  - Shot 4 has a slower dolly (11 m in 6 s).
  - Shot 5 ends with shift 0.55 and a lowered end target.
  - Shot 6 holds 40 mm and ends at x=-6.

### r2, second pass (relief rebuild)
- **Drums.** Rebuilt as fused high relief. Each drum is one 8.5 mm grid on the drum surface (about 117k vertices), displaced outward by a height field.
  - Six figures 1.6–1.65 m tall fill the 1.69 m field: a composition after BM 1206 with Hermes and kerykeion, veiled Alcestis, winged Thanatos with sword, and draped attendants.
  - Figures stand up to about 0.15 m proud of a 0.79 m ground radius. A blurred skirt fillets them into the ground, so there is no gap.
  - Long chitons have deep V-grooved vertical folds. Himatia have diagonal tension folds that sag into catenaries, a rolled upper edge and a painted hem border.
  - Faces have brow, nose, chin and eye-socket planes; heads are in profile or three-quarter view.
  - Paint: the figures are the drum marble. Mantles are tinted faded red, blue or ochre, hair is reddish-brown, the ground is a faint blue-grey, and the borders are faded red. Every paint material carries the same marble veining and translucency.
- **Pedestals.** Same technique in lower relief (0.65 depth): three 1.18 m figures per face.
- **West tympanum.**
  - Moulded horizontal and raking frame with a painted strip.
  - An aedicula round the central opening: pilasters with gilded capitals, an entablature and a small pediment.
  - High-relief draped figures between the openings, built with the same `plane_relief`.
- **Shot 7.** The end key moved back and up, to (-170, 26, 12) looking at (-60, 0, 15.5), so the altar fire sits clearly inside the frame below the facade.

### Render cost (r2, third pass)
- **The real cause was the fog node group.** It mixes an Emission shader into every material, so Cycles treated every fogged mesh as a mesh light. That put millions of triangles into the light tree (rebuilt every frame as "Computing tree", 12–17 s) and wasted light samples at every shading point. All materials except the flames, embers and reflector card now have `emission_sampling = 'NONE'`. The fog is unchanged, because its emission is gated to camera and glossy rays.
- Marble subsurface uses Burley instead of random walk.
- The sekos `Haze` volume is removed. It cost about 75 CPU-s per frame and was practically invisible.
- Day and dusk setups use 1 glossy bounce and 6 transparent bounces.
- Result: shot 4 went from 390 to about 200 CPU-s per frame, about 50 s on 4 free cores, with a pixel-identical look (mean absolute difference 1.8/255). Peak RSS is 2.7 GB.

## r3 changes (round-2 reviews)
Every item below was checked in preview stills (paths in the r3 report).
- **The bull is led (people, priority 1).**
  - A rope halter (noseband ring) is parented to the bull's head.
  - The two `BullLeader`s are now attendants in the exomis. Each walks slightly ahead of the head, 0.85 m to its side, with the inner hand in the `front` pose.
  - A lead rope runs from each hand socket to a ring on the halter, using the film-07 Stretch-To method: a unit tube parented to `hand_socket`, with a STRETCH_TO constraint to an empty on `Bull_head`.
  - Measured at local frames 1, 120 and 239, the rope is 0.64–0.65 m, from hand height 1.29 m down to the ring at 1.12–1.15 m.
- **Altar fire (light, priority 2).**
  - `flame_mat` has two new parameters. `alpha_gain` makes the tongue opaque out to the dark-red #8A2406 rim, so the silhouette holds. `col_span` spreads the red → #F26A16 → #FFA848 gradient over the whole tongue instead of a flat interior.
  - The fire is now 9 outer tongues and 3 core tongues. Outer tongues use strength 1.8, alpha gain 2.4. The core (`FlameCore`) uses strength 4.0, alpha gain 1.8. Dusk values are 1.2 and 2.6.
  - I tested this in a side-by-side test against sunlit marble. The old 2.6 with the narrow ramp read as pale peach under AgX. Raising the strength made it paler; the saturated orange came from spreading the gradient.
- **Shot 2 stems (cinema, priority 3).**
  - The camera offset across the reed lane is now `HERO_SIDE` = 1.2 m.
  - Hero reed clumps whose 2.4 m footprint reaches into an 8° cone around the facade axis are culled.
  - Because that left nothing sharp at the start, the shot now opens on a deliberate clump 23° to the left, 6.5 m away. It then pans right onto the facade while racking focus. The view angle eases smoothly and the focus distance grows geometrically; the target keys are generated every 0.7 s.
- **Shot 6 statue (cinema/light, priority 4).**
  - The statue is enlarged 1.4×, to about 2.9 m on its 1.1 m base. This matches the size of the Roman copies; the 2 m doll read as a toy in an 18 m court.
  - The camera ends at x=-5, looking at Z0+6.0, so the whole naiskos with its pediment fills most of the frame height (x=0.5 clipped the pediment).
  - `GoldReflector` emission is now 10 (was 4). StatueKey is 320 W, moved frontal-high to (sx0-2.4, -0.4, base+3.6).
  - The four lampstands are now **unlit** bronze stands (history): no flames and no lamp lights.
- **Drums and pedestals (history/people).**
  - Drum figures now form three overlapping pairs (centre spacing 0.46 m, about 25 % overlap). The second figure of each pair is carved behind the first, at 0.72 of the relief depth.
  - Figures with |facing| ≥ 0.9 get a body narrowed to 0.74 (three-quarter turn). That gives 2–3 per drum.
  - Thanatos' wings are large high-relief masses (0.21 × 0.58, depth 0.118, feathered) rising behind the shoulders.
  - Each pedestal face is now a group: a frontal nude Hermes or winged Thanatos at the centre, flanked by two draped figures turned three-quarter toward him, overlapping him from behind.
  - There is still no seated type.
- **People.**
  - Aulos players hold the pipes at the lips. The arm uses a local `MOUTH_ARM` pose applied with the toolkit's `_arm_pose`, and each pipe runs from the mouth through the fingering hand, so the pair splays into a V.
  - The exomis is only worn by the bull attendants; lay men wear the himation or chiton.
  - Crowd colours are about 65 % undyed; the dyed ones are muted.
- **Nature.**
  - The meadow is tinted September buff and olive (#8C8650 / #6A6C3C / #A4966A); the wet margins stay green.
  - The hill ground has a dark maquis mask (#3A4226, 0.9): patchy noise (0.36–0.5 of a 67 m noise), fading in from 8 m to 30 m.
  - Reeds are green: `Reed` #6C7A3A, with the purple-brown plumes kept.
  - Reed-bed belts: 2500 instances along `wet_edge` in 160 clusters.
  - Tamarisk: 2400 at sigma 30. Poplar and plane belts: 1400 at sigma 32.
  - Hills: 16 000 card-less far instances (MaquisFar multistem and PineFar stone pine, plus cypress) replace the 2600 card trees. Card-less Aleppo 'pine' was tried; it reads as a bare skeleton at distance.
  - Storks: 2, circling at 120 m (r 50).
  - The build now has about 27 400 objects and takes about 136 s. Peak RSS is 1.5 GB for the build and 3.4 GB in a preview render.
  - A final-quality shot-2 frame (0151) renders in 61.5 s wall at load ~3, the same as r2 (58–64 s).
- **Structure.**
  - A 0.6 m marble fascia now closes the hypaethral opening. It runs along both long sides, and along both short sides following the 14° slope. The tile sheets no longer end knife-edged.
  - The altar-court columns are thickened, as listed above.
- **Cinema and light.**
  - Shot 1 ends at 70 mm.
  - Shot 3 reaches z 12 by its t=3 key, and its opening target moved toward the bull.
  - Shot 5 ends about 3.4° higher, the same as raising the end target 2 m, but done with lens shift (0.55 → 0.58) and a level end target (Z0+1.7), so the columns stay vertical.
  - Shot 7 ends at z 16 with the target at z 13.5. Dusk exposure is +0.3 EV (0.45).
- **Shot-local animation check.** Every shot renders local frames 1..dur×24, and every animation starts at frame 1:
  - The bull, leaders and pipers arrive at about frame 226, inside shot 3's 240 frames.
  - The procession walkers have more than 22 m of route left (more than 26 s), so they move through every shot.
  - The egret V in shot 1 lasts 192 frames, and the dusk duck V in shot 7 lasts 216 frames.
  - Bees last 216 frames.
  - Grazing deer and circling flocks run to frame 1440 or later.
  - The flame flicker is cyclic.
  - The shift keys for shots 4 and 5 use local frames.
- **Not done here:**
  - The subtitle date lives in `post/make_text.py` / `post/text.json` (outside this scene).
  - Hair balls are a toolkit issue.
  - A `mouth` entry in `_HOLD_ARMS` would let other films reuse the aulos pose.

## r4 changes (round-3 reviews)
Verified in preview stills (paths in the r4 report); exposure was measured numerically (mean and % of pixels below 8).
- **Nature.**
  - Planes and white poplars use the toolkit's open lobed crown (`crown='lobed'`; planes also `leaf_shape='lobed'`) instead of one round mass. They are scattered at 0.65–1.35× scale (±35 % height).
  - Tamarisk is now the film-07 shrub: `kind='tamarisk'`, 3.6 m tall, about 4–4.6 m spread, crown_flat 0.95, leaf #8A9886, in three variants.
  - Tamarisk and planes/poplars now scatter over the whole low delta floor (`delta`: WL+0.35 < z < 2.5); the old `damp` band was too narrow to show. Tamarisk: 3000 at cluster sigma 12. Planes/poplars: 1600 at sigma 32. Tamarisk is 65 % of the delta trees.
  - Far hill cover uses `far_lod=True` (solid irregular crown masses) instead of `cards=False`.
  - Pion now has its own 5000-instance maquis/stone-pine scatter (`pion`), since the area-weighted hill scatter left it nearly bare.
  - Fallow deer coat #A8754F (#A8683A desaturated 20 %; the toolkit draws the white spots). Deer 1, 2 and 4 graze; the buck and doe 3 stand heads-up.
  - Reed plumes are lighter, #8A6A5A with translucency 0.3. The feathery multi-frond plume geometry would be a `make_reeds` change and is not done.
  - A flock (`make_flock`: 14 fat-tailed sheep and 5 goats) with a herder in an exomis and petasos grazes on the meadow about 120 m from the shot-2 camera. It is visible but small at the right edge of the shot-2 end frame.
- **People.**
  - The static crowd templates no longer use the one-armed `raised` pose. Two of the twelve use `orans`, and the second kosmeteira uses `orans` too.
  - Procession walkers use `arm_deg=17`.
  - Piper 1 now walks on the camera side, about 11 m from the shot-3 camera; the pipes at the lips show in 3/0020.
- **Light.**
  - `flame_mat(hot_base=8)` on the outer altar tongues mixes a #FFE2A0 emission (strength 8; 5 at dusk) into the lowest ~25 % of each tongue. This replaces a separate inner hot-tongue set, which was hidden inside the opaque outer tongues.
  - In 3/0020 the fire now has a few hundred pixels at 250+ in its brightest channel.
  - Exposure is now keyed per shot (`exposure_anim`; every setup clears earlier keys):
    - Shot 2: +0.4 EV over frames 1–40, easing to 0 by frame 80. 2/0014 measured 1.7 % below 8 (r3: 13.6 %).
    - Shot 5: +0.25 EV over frames 184–264.
  - Dusk (shot 7): sky light raised 20 % (0.09 → 0.108) and exposure 0.45 → 0.6.
- **Cinema** (`lib/motion_check.py` run on all shots; numbers in the r4 report).
  - Shot 1 ends 200 m nearer with the target on the temple at z 10.
  - Shot 3: the camera is at z 16 by t=3 and at (ALTAR_X-13, 23, 19.5) by t=6.5, so the north stoa roof drops to the bottom edge. The end target is raised to z 14.5 so the pediment is not cut.
  - Shot 4 adds a push-in, rise and ~21° pan (the parallel dolly measured STATIC: 1.6 % move).
  - Shot 5 looks up from the start at 16 mm (see the shot list).
  - Shot 6 ends at x=-9, target Z0+5.6.
  - `SUBJECTS` declares the statue and its base for the sekos shot (0 % cropped).
  - motion_check (move % / pan °): 1 lagoon 4.2 / 2.3 with 1.75× zoom; 2 reeds 97.7 / 23.2; 3 altar 6.7 / 5.8; 4 drums 45.1 / 21.3; 5 forest 27.1 / 30.1; 6 sekos 5.2 / 2.6; 7 dusk 14.8 / 12.6. No STATIC or CROP flags.
  - The shot-3 end frame (0221) still has the pediment apex touching the top edge.
- **Structure.** Every altar-court post has a 0.86 m square, 0.12 m abacus under the architrave and a 0.1 m plinth (`AltarPostSlabs`).
- **Cost.** The build is about 2× slower than r3 under the current load (~400–500 s at load 5–10). Peak RSS in a preview render is 4.1 GB (r3: 3.4 GB).
- **Not done:**
  - Drum Hermes with a petasos and kerykeion, and a seated figure (optional history polish).
  - Himation roll and drape (toolkit `cloth2`).
  - Hair curls (toolkit).
  - Feathery reed plumes (toolkit `make_reeds`).
  - The subtitle date (post).

## Round-5 changes (r4 reviews)
Verified in preview stills under `/tmp/claude-0/s/435046331946/scratchpad/r5_04/` (`c/` full set, `d/` shots 1, 2 and 4 after the last fixes, `ft2/` the isolated fire and people test). Luma = Rec.709 on the 8-bit PNG; crush = % of pixels < 8, clip = % >= 250. Shot names and the 60 s timing are unchanged (no new shot JSON).
- **Light.**
  - Altar fire (3/0020): new `flame_mat`. One ragged "heat" field, `1 - 1.15·h + 0.9·(noise - 0.5)` (h = height in the tongue, 4D noise for flicker), drives everything:
    - colour: dark red tip, then orange, then yellow-white;
    - alpha: smoothstep 0.1 → 0.24, so tips and noise valleys fade to nothing instead of ending in a cone edge;
    - a second emission, strength 20 (r4: 8; 12 at dusk), takes over where heat > ~0.7. That is the lowest ~35 % of each tongue, broken up by the noise rather than a hard band.
  - The tongues are new geometry: curved, tapering, oval and twisting, 20 × 14 vertices with 0.05 m vertex noise, smooth shading and a subsurf (render level 2), instead of 12-sided lathe cones.
  - Measured in the fire box of 3/0020: r4 had 0 px at luma >= 245 (max 236). r5 has 431 px >= 245, max 255, so the fire base is now the brightest thing in the sunlit court (court wall ~145).
  - A 150 W, 2000 K point light now sits at the flame base (z 3.3), inside the tongues, in addition to the existing 5000 W / 1900 K fire light at z 4.2. I did not measure its lift on the robes separately.
  - Shot 5 end (0243): a camera- and glossy-invisible 3500 K area light, 20 × 6 m, facing up under the west pteron. It fades in over local frames 184–264, with the same keys as the exposure ramp. The reviewer's 300 W only moved the top-band crush from 4.95 % to 4.30 %, so it is 1500 W. Top 15 % band: p5 8 → 14.5, crush 4.95 → 2.57 %; whole frame crush 2.87 → 1.12 %. 5/0022 and 5/0132 are unchanged (light off).
- **Cinema** (motion_check table in the r5 report).
  - Shot 1 ends at 85 mm with the aim 75 m left of the temple. The temple's screen x is 0.58–0.69 (right third), with Ayasoluk left of centre. The reviewer's 25 m offset would only have moved it about 5 % of the frame.
  - Shot 3 end: the suggested "target z 13.5" tilts the camera down and pushes the apex further out. Tested, and the apex still touched the edge. The last key is now 15 m further back and 2 m higher at (ALTAR_X-15, 38, 20), aim (-60, 0, 16.7). Measured apex-acroterion top at the last frame: 0.91 of the frame height (3/0221 shows clear sky above the palmette).
  - Shot 2 had the same fault: the apex acroterion touched the top edge in 2/0155. It now uses 80 mm (from 85) and the end aim z 17.4 (from 14.5).
  - Shot 7 is no longer a crane-down. It is a 20 m lateral dolly north-west of the altar court at 35 mm, camera 14.5 → 13 m, panning 3°. The fire slides out from in front of the facade's south corner to the right of centre (screen x 0.59–0.66) while the sunlit west front settles on the left (x 0.17–0.55, apex at 0.78). The grove clearance (45 m) follows the new path. Luma mean 109, crush 0.8 %.
  - `SUBJECTS` now covers lagoon, sekos and dusk. They use render-hidden proxy boxes of the west front (`WFApex`, `WFCornerN/S`), because the real pediment meshes' bounding boxes are 6 m-deep prisms that overstate the apex in oblique views. `reeds` and `altar` are reveals that open off the temple, so whole-shot subjects would flag CROP at the start. Their end-frame headroom was checked per frame with `r5_04/check.py` (motion_check plus a per-frame proxy bbox).
- **Nature.**
  - Planes: the toolkit fixes the broadleaf fork at 0.45 H. `lower_fork()` builds each template 1/0.85 tall, scales the trunk below the fork and drops the crown by 0.15 H, so the limbs fork at 0.3 H at the same final height. White poplars go from 0.3 H to 0.2 H.
  - Plane/poplar groves: cluster sigma 32 → 18 m.
  - New: 400 multistem lobed willows (#7E8A5A, 6.5–7.7 m) in sigma-10 clumps on the wet margins.
  - Shot 1 end: the foreground crowns now read as merged masses. Some mid-ground white poplars still show a pale bare trunk under the crown, but fewer than in r4.
  - Reeds: the plume is #7A5E58 at 0.6 alpha (the material is mixed with transparency). Only one of the four bed templates flowers. Toolkit quirk: `make_reeds` ignores `plume=False` when a `plume_mat` is passed, so the leaf-only beds get `plume_mat=None`. Shot-1 bed (1/0016, lower third): mean G-R went from -20 (r4) to -6, and 'green' pixels (G >= R-4) from 23 % to 43 %. Most of the visible mass is now leaf, with plume patches. The foreground panicles in shot 2 are now translucent rather than opaque flags. They are still single cards, not fronds (toolkit).
  - Lagoon and reed shots at water level (1/0016, 2/0014): no fog wall or horizon step with the new near-ground clamp.
- **People.**
  - Himation (scene-side, `drape_mantle()`, applied in `worshipper()` to every figure with a mantle before baking or walking):
    - the mantle mesh is subdivided;
    - 7 fold ridges of random width and depth, slanting from the shoulder and deepening toward the hem;
    - a 0.018·s rolled upper edge from the left shoulder diagonally under the right arm;
    - a wavy hem that dips 0.04·s at the centre front.
    In 3/0020 the closest mantles now show a rolled edge and an uneven hem. At preview size they are still broad smooth panels from behind, and the drape over the forearm is not done.
  - Head shawls (`open_shawl()`): the face opening is widened (cos φ > 0.5 instead of 0.62) and raised 0.02·s, the front edge is pulled back 0.03·s, and a 0.01·s rolled hem runs round the opening. In 3/0020 the veiled women's faces read as skin, not a black slot.
  - No figure in 04 leans, so the new waist pivot changes nothing here. The new toolkit body (trapezius, deltoids) shows on the shot-3 crowd without problems.
- **History.** The hero ground-level drum of the shot-4 dolly is now `ColBhermes`, on the second front row at y = -4.82, right of centre at mid-dolly and about 15 m away. It carries the BM 1206 composition (Hermes with petasos and kerykeion, then Alcestis and Thanatos), with the drum turned on its axis so Hermes faces the mid-dolly camera. The hero column first tried was the outer-row pedestal column, but its drum is cut by the top edge at mid-dolly.
- **Not done:**
  - Himation over the left forearm (toolkit `cloth2`).
  - Feathery multi-frond reed panicles (toolkit `make_reeds`).
  - The seated drum figure.
- **motion_check (r5)** (move % / pan °; subj % / scale where `SUBJECTS` are declared): 1 lagoon 13.6 / 4.0, 2.12× zoom, subj 13.8 / 2.94; 2 reeds 92.4 / 23.3; 3 altar 9.1 / 7.5; 4 drums 45.1 / 21.3; 5 forest 27.1 / 30.1; 6 sekos 5.2 / 2.6, subj 3.2 / 1.79; 7 dusk 5.2 / 3.1, subj 13.4 / 1.08. No STATIC, CROP or HEAD flags (crop 0 %/0 %/0 % on 1, 6 and 7). Last-frame apex top (proxy bbox, from the top as 1.0): shot 2 0.943, shot 3 0.933, shot 7 0.803.
- **Cost.** Build 220–233 s at load 3–7 (r4: 400–500 s). One final-quality frame of shot 2 (the heaviest in preview) takes 177 s with the build excluded, while the 1-min load rose from 3.2 to 6.8. That is over the 90 s budget. r3 measured 61.5 s at load ~3 for the same shot. The shot-2 preview time is unchanged from before the r5 changes (151–175 s for 3 frames across runs), so this is mostly machine load. The 0.6-alpha reed plumes do add transparent hops in this shot. Peak RSS 4.41 GB.
- **Seen, not fixed:** the stone pine behind the north stoa in shot 2 reads as stacked flat green pads at 80 mm (toolkit `stone_pine`).

## Round-6 changes (r5 reviews)
Verified in preview stills under `/tmp/claude-0/s/435046331946/scratchpad/r6_04/`: `a/` is all 7 shots at 0.08 / 0.5 / 0.92, `b/` is shots 2, 3 and 7 after the later fixes, `c/` is shot 7 at its final height, and `ft2`/`ft3`/`ftd_*` are the isolated fire and people rig (`firetest.py`). Luma is Rec.709 on the 8-bit PNG; crush = % of pixels < 8. Shot names and the 60 s timing are unchanged, so there is no new shot JSON. The toolkit is pass 6.
- **Toolkit drape (required).** Every 04 himation is now built by the pass-6 toolkit (`drape=True`): catenary folds, a flared scalloped hem, a rolled upper edge and `<name>_mantle_end` over the left shoulder, tagged `tk_drape`. The r5 scene drape (x9 subdivision, 0.2–0.34 relative ridges, a rolled-edge tube and a wavy hem) no longer runs on those mantles; it duplicated the toolkit's edge and hem and pushed peak RSS to 4.75 GB. All of it was removed. Without it, the toolkit mantle from behind still read as a flat panel at 3–15 m (rig `ft1/faceW`). `drape_mantle()` now makes one light pass on the toolkit mesh, with no subdivision and no new vertices (796 verts before and after): 6 broad vertical ridges with troughs on the back half and one at the front, 0.13–0.19 of the radius (max displacement 2.8 cm), deepening toward the hem. Peak RSS of a final shot-2 frame went from 4.35 to 3.90 GB; this also includes the shot-2 hiding below.
- **Light / structure: altar fire.** The scene `flame_mat` / `add_flames` are replaced by the toolkit's `W.flame_mat('Flame', 1.2)` on `W.flame_tongues(...)` (9 tongues), plus a core of 3 tongues in `W.flame_mat('FlameCore', 2.0, core_strength=40)`. The tips are #FF8A30 and fade alpha 1 → 0.45 → 0 over the top of each tongue, a Layer Weight edge fade softens the silhouettes, and the core is at 30–40 (blooms). The per-shot setters map to `m['emit_node']` / `m['hot_node']`: by day 1.2 / 30 and core 2.0 / 40. At dusk the values are 0.9 / 20 and core 1.4 / 26. Against sunlit marble at dusk I tested 0.9, 1.6 and 2.4 (`ftd_*`): higher body strength only washed the tongues toward white under AgX. Measured in the 3/0020 fire box: saturated dark red-orange pixels (R > 200, G < 110) went from 389 (r5) to 8, and 1531 px are ≥ 245 (the white core). The flames now read as soft orange with no cut-paper blades (`crop_fire_3_0020.png`). The volume-emission core suggested by structure was not added, because the toolkit core already blooms.
- **Light: shot 5.** The pteron bounce now starts at local frame 100 (0 → 600 W by 140 → 1500 W at 264), and the +0.25 EV exposure ramp starts at 100 too. Top-third crush at 5/0132 went from 5.48 % (r5) to 3.20 %, and whole-frame crush from 2.21 % to 1.38 %. 5/0022 is unchanged (0.87 %).
- **Cinema: shot 7 end.** At camera z 16 (the reviewer's +3 m) the court roof still crossed the facade's column bases (`a/shot07/0199`), and at 21 m the north wing's roof still touched the pedestals (`b/shot07/0199`). The dolly now rises 17 → 23 m (r5: 14.5 → 13) with the targets unchanged, so the facade and the fire hold their place in frame. It is still a lateral golden-hour move. At 23 m the court roof sits clearly below the facade's pedestals, with the stylobate steps visible between them (`c/shot07/0199`, `crop7_end_c.png`). The fire stays right of centre (x ≈ 0.62), and the apex acroterion top is at ~0.89 of the frame height (r5: 0.80).
- **Cinema: shot 6.** A 1.3–1.5 m lateral drift to the south (end camera y -0.4 → -1.9, end aim y 0 → -1.42). The naiskos settles at screen x ≈ 0.44 with the south lampstands at 0.55 and 0.74 (`a/shot06/0199`), so the end is no longer a centred, symmetric push.
- **Nature.**
  - Reeds: the toolkit's frond panicles (10–14 drooping alpha fronds, only on culms in the top 20 % of the height range). The scene plume material, `alpha_mix` and the `plume_mat=None` workaround are removed. One of the four bed templates and the hero clumps flower. In 2/0014 the panicles hang from the culm tops of the hero clump; none float through the bed.
  - Plane / white-poplar groves use `W.scatter_clustered` (420 clumps of radius 3.5–6 m, min 3.2 m apart, gaps ≥ 14 m, 12 % singles) instead of the Gaussian cluster scatter. White-poplar bark is #8C8A80 (was #A8A294).
  - Pool margins in the shot-1 end view: a 1.5–3 m ring round every pool in the end frustum. It is broken over ~30 % of the perimeter by a noise mask and holds 201 leaf-only `MarginReed` clumps (2.5 m) and ~700 `RushTuft` sedge/tuft clusters. 18 willow clumps of 2–4 trees stand 3–9 m from the water. The hero pool and the whole shot-2 view cone are excluded (the first run planted margin reeds in front of the shot-2 camera, `perf1/base`). In 1/0177 both pools now have reed edges and willow clumps beside them, and the trees stand in clumps.
- **People.**
  - Beards: `shape_beard()` reshapes the toolkit's chin ball in place. It halves the depth in front of the chin, cuts the top into a V so the mouth stays clear while the sides rise along the jaw, and narrows the lower edge to a point (`ft3/beard*.png`). My first version (projection onto a jaw ellipsoid) covered the face to the nose (`ft2/beard.png`) and was replaced.
  - The two bull attendants wear green wreaths (`fillet`, #5E7A34). This fits a sacrifice and breaks the bowl outline of their short hair.
- **Render cost (shot 2).** One cold final frame (2/0084, build excluded) measured 218.9 s at load 7.5–8.5 before any change (r5: 177 s at load 3–6.8). The frame is mostly defocused reed stems at f/2.8, which never meet the adaptive threshold and run to the sample cap. Process CPU time is a more reliable measure than wall time on this shared box (`perf2`–`perf4`). The fixed per-frame cost is ~84 CPU-s (1 spp), and each sample costs ~12.9 CPU-s at final size.
  - `reeds_setup()` caps samples at 0.5× the preset (final 28 → 14; preview 12 → 8). After denoising, 12 and 28 spp are visually the same in the reeds (`cmp_28_12.png`); 12 vs 18 measured MAD 1.8/255.
  - `reeds_setup()` hides the 24 871 vegetation and house instances that are more than 75° off the middle of the pan and more than 250 m away. Nearer trees stay, because the low west sun is behind this camera and they cast long shadows into the view. `cost()` shows them again, and the means of 2/0014, 0084 and 0155 are unchanged (73.9 / 107.2 / 180.4 vs 74.0 / 107.1 / 180.5).
  - Results: the r5 configuration (28 spp, nothing hidden) took 371 CPU-s; 18 spp with hiding took 281–308 CPU-s, and 12 spp took 210 CPU-s. The setting kept is **14 spp with hiding**: a cold final frame of 2/0084 took **97.0 s wall at load 5.3** (241 CPU-s, ~60 s of CPU per core), and a second frame in the same process took 116 s at load 5.2–7.5 (222 CPU-s). Peak RSS 4.21 GB. That is about 35–40 % less CPU than r5. On free cores it should come in under the 90 s budget. On this shared box it is at the budget only when the load is around 5. Raising the adaptive threshold to 0.05 saved nothing, and 1 diffuse bounce saved nothing.
- **motion_check (r6)** (move % / pan °; subj % / scale where `SUBJECTS` are declared): 1 lagoon 14.3 / 4.0, 2.12× zoom, subj 13.8 / 2.94; 2 reeds 92.5 / 23.3; 3 altar 9.3 / 7.5; 4 drums 45.1 / 21.3; 5 forest 27.1 / 30.1; 6 sekos 5.3 / 2.6, subj 6.0 / 1.80; 7 dusk 8.5 / 5.3, subj 13.3 / 1.10. Crop is 0 % on 1, 6 and 7. There are no STATIC, CROP or HEAD flags.
- **Not done:**
  - The stone pines behind the north stoa and on Ayasoluk (far-LOD `PineFar`) still read as flat green pads at 80 mm. This is toolkit item 4 and was not in pass 6.
  - From the front at preview size (3/0020), the himatia read better (flared scalloped hem, the end over the shoulder, folds), but they are still fairly panel-like.
  - No volume core in the fire (not needed).
  - The temporal stability of 14 spp in shot 2 was checked on single frames only, not on a rendered sequence.

## Round-7 polish (r6 reviews, toolkit pass 7)
- Light, shot 7 dusk fire (r6: flat white bar): the dusk setter now sets the flame body / hot core to 1.2 / 5
  (Flame) and 1.8 / 7 (FlameCore), re-tints the ramp 'tips' stop of both fire materials #FF8A30 -> #FF7A20
  (S['flame_tips']; day() restores #FF8A30 and AltarFireBase 150 W) and raises AltarFireBase 150 -> 800 W.
  Tested at 7/0108 (preview) against the review's 8 / 2.2 / 600 W and an in-between 6 / 1.5: the chosen set
  has the fewest clipped pixels in the fire crop (27 vs 47 for 8 / 2.2; r6 had a 32-px white slab),
  shaped orange tongues over a white-yellow base and the warmest altar top. Checked at final quality, 7/0084.
- People: the pass-7 toolkit folds already end the "slab" read at 3/0020. The scene drape_mantle() ridges
  were compared with and without (same build): kept, because the toolkit-only mantles read paler and softer
  at 10-15 m while the extra broad troughs give every mantle 3-4 clear shadow lines; no artefacts seen.
- Nature: the far-hill stone pines (PineFar, 5.8k of the 16k hill mix and 1.25k of the 5k Pion mix) now go
  through W.scatter_clustered (min_dist 7, cluster_r 10-22, ~7 per grove, 12 % singles, open gaps); maquis
  and cypress keep the old scatter with unchanged counts. Total instances unchanged. Verified 1/0177, 2/0155.
- Nature, deer: coat #A8754F -> #9A6436; four of five graze (only the buck stands heads-up). Verified 2/0155.
- Cinema, shot 7 end: camera and target end 2 m further east (DUSK_C1 / DUSK_T1 x + 2), so the stoa corner
  sits right of the knot of figures on the temple steps (7/0199).
- Not done: the people review's front catenary swag and veiled-women face changes; the hero-clump panicle
  height rule (nature); lighting the court stoa's dark doorway (the notch at x ~0.40 in 7/0199 remains).
- Cost: shot 7 final frame 84 took 87.2 s on the shared box (load 4-8); build ~200 s.
