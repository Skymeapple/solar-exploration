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
- **Flora.** Plane trees, Lombardy-type poplars, cypress, olive and tamarisk, plus common reed. None of the brief's anachronisms appear.
- **Fauna.** Fallow deer with a stag (their heads lift in shot 2), egrets, circling storks, a garlanded sacrificial bull, and a few honeybees (too small to read at thumb size).
- **People.**
  - About 34 animated walkers in coloured chitons and himatia; most women are veiled.
  - The procession follows the sacred way, passes the altar court, climbs the steps and enters the pronaos. Heading keys are added at every corner, because `W.walk` only orients a figure along the first segment.
  - The Megabyzos (purple-red robe, polos, gilded staff) and Melissai in white with gold fillets stand at the altar.
  - Static crowds stand at the altar, on the steps and in the pronaos. Two kosmeteirai stand before the statue.
- **Per-shot setup callbacks** set the day or dusk sun and fog, the exposure, the sekos lights, and the camera lens shift.
  - Shots 4 and 5 use a level camera with an animated `shift_y` instead of tilting the camera, so the columns stay perfectly vertical.

## Shot list (60 s total)
| # | Time | Name | Description |
|---|---|---|---|
| 1 | 0–9 s | lagoon | Aerial from SW over the lagoon edge, descending toward the temple. The river, pools and Ayasoluk hill are behind it. 35→40 mm. |
| 2 | 9–17 s | reeds | Reed bed and pool in the foreground, fallow deer lifting their heads. Rack focus (85 mm, f/2.8) from the reeds to the sunlit west facade. |
| 3 | 17–26 s | altar | Starts behind the worshippers at the altar fire (Megabyzos, Melissai), then cranes up and over to the facade with the procession on the 13 steps. 28 mm. |
| 4 | 26–34 s | drums | Lateral dolly on the steps along the sculpted pedestals and drums of the west front. 40 mm, f/5.6, lens shift, raking golden light. |
| 5 | 34–44 s | forest | Walking into the forest of columns between the double front rows. A level 20→18 mm camera with lens shift rising from 0.12 to 0.6 reveals the volute capitals and the cedar ceiling; verticals stay true. |
| 6 | 44–52 s | sekos | Dolly from the pronaos through the great bronze door into the open court, ending on the dark-wood Artemis Ephesia in her naiskos. A sun shaft falls through the door. 32→50 mm. |
| 7 | 52–60 s | dusk | Wide pull-back at dusk with the facade glowing and the altar fire lit, Ayasoluk behind. 24→50 mm. |

## Known weaknesses
- Columns lean slightly in perspective in shots 2, 3 and 7. These are tilted conventional shots and that convergence is natural; only shots 4 and 5 use lens shift.
- The light shafts in shot 6 are faked, not volumetric. A volume box exists but is disabled because it rendered blotchy at thumb samples. The court is lit by a hidden area fill (sky and bounce through the hypaethral opening) plus a warm grazing area light on the upper east wall. The real sun shaft through the door is visible.
- The relief figures are simplified lofted forms. Their faces and hands have no modelled detail, and every figure stands.
- Corner capitals do not have the diagonal corner-volute arrangement; every capital is a normal two-faced capital, rotated per row.
- Trees are the toolkit's generic lollipop forms, and the reed beds look uniform from the air.
- The deer and the bull are skin-modifier blobs that read only at a distance.
- People slide slightly on the steps: the walk is linear in z, with no per-step foot placement.
- The temenos ground is a single flat box and looks flat in the high aerial and dusk shots.
- There is no lens flare in shot 5.
- No toolkit bugs required changes in `lib/`. `W.walk` orienting figures only along the first segment is worked around locally with `walk_turning()`.
