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
- **Cult statue.** A naiskos with four small Ionic columns stands at the east end of the court. It holds Artemis Ephesia (about 2 m), carved in dark wood. Her attributes:
  - a mural crown (polos ringed with crenellated towers) and a gilded disc nimbus;
  - forearms extended, with wool fillets hanging from the hands;
  - four rows of amber ovoid pendants on the chest;
  - a gilded pectoral;
  - a sheath-like ependytes with framed gold panels of animal protomes and bees;
  - two small gilded deer, one on each side.
- **Altar.** A U-shaped court 25 × 40 m, open to the west. The colonnade is made of the temple column scaled to 0.24. The altar table stands on a 6-step base with a fire (emissive cones plus a point light).
- **Landscape.**
  - Flat Cayster marsh with pools and reed beds, and a meandering river channel to the north.
  - The lagoon coast lies about 1.4–1.9 km west.
  - Ayasoluk hill (100 m, 0.5 km NE) carries a small settlement, with no castle and no basilica.
  - Mount Pion (155 m) lies about 1.3 km SW, and the Koressos ridge (about 360 m) lies further south.
  - The Lysimachan city occupies the saddle, with houses, a stoa and a city wall.
  - Distant ranges close the view to the north and east.
- **Flora.** Oriental plane, white poplar, cypress, olive, tamarisk, pine, stone pine and maquis, plus common reed with plumes (r2). None of the brief's anachronisms appear.
- **Fauna.** Tame sacred fallow deer (a buck and does) grazing about 100 m from the altar, egrets, circling storks, a garlanded sacrificial bull, and a few honeybees (too small to read at thumb size).
- **People.**
  - About 34 animated walkers in coloured chitons and himatia; most women wear head shawls.
  - The procession follows the sacred way, passes the altar court, climbs the steps and enters the pronaos. The toolkit `walk(turn=True)` turns them at the corners.
  - The Megabyzos (purple-red robe, Persian tiara, gilded staff) and Melissai in white with gold fillets stand at the altar.
  - Static crowds stand at the altar, on the steps and in the pronaos. Two kosmeteirai stand before the statue.
- **Per-shot setup callbacks** set the day or dusk sun and fog, the exposure, the sekos lights, and the camera lens shift.
  - Shots 4 and 5 use a level camera with an animated `shift_y` instead of tilting the camera, so the columns stay perfectly vertical.

## Shot list (60 s total: 8 / 7 / 10 / 6 / 11 / 9 / 9)
| # | Time | Name | Description |
|---|---|---|---|
| 1 | 0–8 s | lagoon | Starts 4 m over the open Kaystros lagoon, past a raft of mallards and a reed bed, with a skein of egrets crossing. Rises to 58 m toward the distant temple, Ayasoluk behind. 40 mm constant. |
| 2 | 8–15 s | reeds | Reed bed (green culms, strap leaves, purple plumes) by the hero pool, egrets wading, tame sacred fallow deer grazing ~55–60 m out. Rack focus (85 mm, f/2.8) from the reeds to the sunlit west facade, which sits in a clear lane between the stems. |
| 3 | 15–25 s | altar | Behind the crowd at the altar: the white bull with gilded horns and garland is led in, with two aulos players ahead of it, toward the Megabyzos and Melissai at the fire. Cranes up; the target settles on the facade by t=6.5 s. 28 mm. |
| 4 | 25–31 s | drums | Slow lateral dolly along the sculpted pedestals and drums of the west front. 40 mm, f/5.6, lens shift 0.24, raking golden light. |
| 5 | 31–42 s | forest | Walking into the forest of columns between the double front rows. A level 20→18 mm camera with lens shift rising from 0.12 to 0.55 reveals the volute capitals and the cedar ceiling. |
| 6 | 42–51 s | sekos | Dolly from the pronaos through the great bronze door (opened ~85°) into the daylit hypaethral court, ending at x=-6 on Artemis Ephesia in her naiskos. 40 mm constant. |
| 7 | 51–60 s | dusk | Closing crane DOWN (not a pull-back) over the altar court at dusk: from 44 m high to 10 m, the altar fire entering the foreground before the glowing facade. 35 mm constant. |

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
  - Worshippers wear Greek short hair and sandals. Women get head shawls; men wear himation, chiton or exomis, some with petasos or pilos.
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
  - Altar and lamp fires use the film-07 lathe-tongue material: 4D-noise cut-out with a #8A2406 → #F26A16 → #FFA848 gradient and animated flicker. Strength is 2.6 by day and 1.3 at dusk.
  - The altar point light is now 5000 W by day and 4000 W at dusk.
  - The sekos uses exposure 0.3, a 220 W StatueKey, and a warm reflector card that is invisible to the camera and seen only in glossy, for the gold. The door leaves are opened to ~85° for a broader sun shaft.
- **Fog.** Retuned for sky-matched fog. Day: dist 7000, maxf 0.6, start 400. Lagoon aerial: dist 8000, maxf 0.62, start 700. Dusk: dist 5000, maxf 0.75.
- **Cinema.**
  - Shot lengths now vary, and the closing shot is a 9 s crane-down rather than a pull-back.
  - Shot 1 starts low over the water with birds.
  - In shot 2 the camera moved 0.4 m and the reed lane was widened.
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
