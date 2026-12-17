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
- **Altar.** A U-shaped court 25 × 40 m, open to the west. The colonnade is made of the temple column scaled to (0.36, 0.36, 0.24), about 1:9 (r3). The altar table stands on a 6-step base with a fire (emissive cones plus a point light).
- **Landscape.**
  - Flat Cayster marsh with pools and reed beds, and a meandering river channel to the north.
  - The lagoon coast lies about 1.4–1.9 km west.
  - Ayasoluk hill (100 m, 0.5 km NE) carries a small settlement, with no castle and no basilica.
  - Mount Pion (155 m) lies about 1.3 km SW, and the Koressos ridge (about 360 m) lies further south.
  - The Lysimachan city occupies the saddle, with houses, a stoa and a city wall.
  - Distant ranges close the view to the north and east.
- **Flora.** Oriental plane, white poplar, cypress, olive, tamarisk, pine, stone pine and maquis, plus common reed with plumes (r2). None of the brief's anachronisms appear.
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
| 1 | 0–8 s | lagoon | Starts 4 m over the open Kaystros lagoon, past a raft of mallards and a reed bed, with a skein of egrets crossing. Rises to 52 m and pushes ~200 m nearer (r4), ending on the temple (target z 10), Ayasoluk behind. 40 → 70 mm. |
| 2 | 8–15 s | reeds | Opens sharp on a green reed clump (purple-brown plumes) 23° left of the temple, then pans right onto the sunlit west facade while racking focus (85 mm, f/2.8). Egrets wade in the hero pool, tame fallow deer (three grazing, two heads-up) stand ~55–60 m out, and a sheep-and-goat flock with its herder grazes at the right edge (~120 m). No reed clump reaches into the facade's view cone. The opening is +0.4 EV, easing to 0 by frame 80. |
| 3 | 15–25 s | altar | Behind the crowd at the altar: the white bull with gilded horns, garland and halter is led in on two lead ropes by two attendants, with two aulos players (pipes at the lips) ahead of it, toward the Megabyzos and Melissai at the fire. Cranes up (16 m by t=3 s, 19.5 m by t=6.5 s, clearing the north stoa); the target settles on the facade by t=6.5 s. 28 mm. |
| 4 | 25–31 s | drums | Lateral dolly along the sculpted pedestals and drums of the west front, with a slight push-in, rise and a ~21° pan (r4: the pure parallel dolly measured STATIC). 40 mm, f/5.6, lens shift 0.24, raking golden light. |
| 5 | 31–42 s | forest | r4: walking into the forest of columns between the double front rows, looking UP from the first frame (16 mm, ~18° up), tilting to ~46° so it ends among the capitals and the cedar ceiling, with a pronaos capital right of centre. Deliberately converging verticals; no lens shift. +0.25 EV over the last 80 frames. |
| 6 | 42–51 s | sekos | Dolly from the pronaos through the great bronze door (opened ~85°) into the daylit hypaethral court, ending at x=-9 (target Z0+5.6) on Artemis Ephesia in her naiskos, pediment and podium in frame. 40 mm constant. |
| 7 | 51–60 s | dusk | Closing crane DOWN (not a pull-back) over the altar court at dusk: from 44 m high to 16 m (target z 13.5), the altar fire entering the foreground before the glowing facade. 35 mm constant. Exposure 0.6 and sky light 0.108 (r4: the plain band now measures a mean of 65–75, up from 56–66). |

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
