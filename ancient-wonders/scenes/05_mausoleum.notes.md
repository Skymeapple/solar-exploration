# 05 — Mausoleum at Halicarnassus: scene notes

Scene: `scenes/05_mausoleum.py`. It depicts c. 345 BCE, using Jeppesen's reconstruction as set out in `research/05_mausoleum.md`.

## Key decisions
- **Coordinates.** The origin is the Mausoleum centre at precinct-pavement level. +Y is north. Sea level is at z = −25 m, so the tomb stands about 25 m above the harbour, about 290 m inland from the shore, on the theatre-shaped slope.
- **Monument stack** (z in metres):
  - **Foundation and crepis:** 38.4 × 32.5 m tuff euthynteria with 3 marble steps.
  - **Podium:** three courses with statue ledges at 3.2 / 9.0 / 14.8 m. Each setback is 0.95 m, and every course has a very slight taper.
    - Lower ledge: life-size hunt with riders on horses, hunters and a boar.
    - Middle ledge: heroic (2.4 m) battle of Greeks against Persians/Carians.
    - Top ledge: colossal (2.75–3.2 m) dynasts in chiton or chiton-plus-mantle, in 5 stances (orator, contrapposto, greeting, sceptre, veiled woman), with varied heights and rotations.
  - **Statue finish:** marble flesh, with muted painted drapery (ochre, madder red, blue, green, or undyed). Carved vertical folds run down the long garments.
  - **Friezes:**
    - Centauromachy: on the base course at z 1.35–2.25.
    - Amazonomachy: at the podium crown at z 18.2–19.1, directly under the pteron, on a deep Egyptian-blue ground. The figures are rounded solids standing 2–12 cm proud of the ground, in an even 2.4 m rhythm of groups: duels, mounted Amazons, fallen warriors.
    - Chariot frieze: at the top of the cella wall.
  - **Pteron:** 36 Ionic columns at 9 × 11, with 3.0 m axial spacing. Each column is 10.7 m tall with 24 flutes, a square plinth with Asiatic base, volutes, gilt volute eyes and an abacus. Above them: an architrave of 3 fasciae, dentils, cornice, and a red sima with lion-head spouts. The pteron ceiling is painted blue. A solid cella stands inside, and one ~3 m portrait statue on a pedestal fills each of the 36 intercolumniations.
  - **Roof:** a 24-step pyramid (`rect_pyramid` with steps = 24, 0.29 m risers, about 7 m in all). Crouching lions line the roof-base terrace, alternately facing along the edge with their heads turned outward.
  - **Quadriga:**
    - Built on a 7.6 × 7.3 m plinth. Group top is about 45 m.
    - Four horses at 1.5× life size, built with `W.skeleton_statue`. The outer trace horses rear and the yoke horses step forward with one foreleg raised. They have gilt collars and bridles.
    - The chariot has bronze spoked wheels and gilt reins.
    - Two figures stand in the chariot. The coordinator asked for "Mausolus and Artemisia per tradition". The brief warns that this identification is disproven, so they are modelled as a generic charioteer and a draped woman, and the notes and captions should present the names only as tradition.
    - The group faces ESE, toward the propylon and the harbour. This keeps the four horses legible as a staggered row in the backlit shot 6.
- **Precinct:** 242 × 105 m paved terrace. The green-tuff wall follows the terrain and acts as a retaining wall on the downhill (south) side. The east propylon has Ionic porches, a pediment and a 13-step stair down to a forecourt on the avenue. A small altar stands west of the tomb.
- **City (Vitruvius):**
  - The crescent harbour opens south, with moles at the mouth. Quays line the shore and the agora with its stoa sits by the harbour.
  - The E–W praecinctio avenue runs just below the precinct.
  - About 3,600 courtyard and two-storey houses (tiled hip roofs, a few flat roofs) with doors and windows sit on a Hippodamian grid.
  - The temple of Ares is on the hill to the north.
  - The palace is on the Zephyrion promontory to the SE, about 0.8 km away, with the "secret" harbour east of it. Salmakis spring and the Aphrodite temple are on the western horn.
  - Kos is a long mountainous island 15–25 km to the S–SW.
- **Flora:** olive (city gardens and terraced groves), Italian cypress (including rows inside the precinct), stone pine (umbrella form), Turkish pine, fig, oleander at the Salmakis spring, and dense maquis on dry golden hills. No palms, agave or citrus.
- **People:** Carians and Greeks in chiton and himation using the brief's dye palette. There are veiled women, mourners in dark garments near the west altar, and Persian-influenced dress (sleeved kandys-like robe, soft cap, purple and woad). Walkers move through the precinct and along the avenue, with static crowds in the agora, on the stair and in the court. Gulls fly over the harbour and swallows around the tomb.
- **Light:** sun at 22° elevation, azimuth 260°, 4500 K, shared by sky and sun lamp. Each shot's `setup()` re-applies the light and sets a per-shot exposure: shot 3 −1.0 (into the sun) and shot 6 −0.9 (silhouette).
  - Shot 7 is a deliberate **time-compressed epilogue at sunset**: sun at 2.5° elevation, azimuth 266°, 2900 K, warm haze. The real September sunset azimuth is about 276°. The value was nudged so the sun, the sea horizon and the tomb share the frame.
- **Build performance.** Build is about 25–30 s. Statues, people and joined templates are created before the thousands of instances, because every `bake_person`/`join` evaluates the depsgraph. City and flora sampling is vectorised with numpy. Peak memory is about 2.6 GB.

## Shot list (60 s)
| # | Name | Time | Lens | Description |
|---|---|---|---|---|
| 1 | harbour | 0–9 s | 35 mm | Aerial from the SSW over the harbour mouth, pushing toward the theatre-shaped city. The tomb gleams mid-slope with the hills and sky above. Ships and galleys in the bay. |
| 2 | crane | 9–18 s | 50 mm | Crane up from among the roofs south of the avenue. The Mausoleum rises above the town in its precinct. |
| 3 | propylon | 18–27 s | 24 mm | From the east propylon floor, between the porch columns, walking into the court past visitors, then tilting up the 45 m mass of the podium. Backlit by the low WSW sun. |
| 4 | frieze | 27–37 s | 85 mm, f/4 | Lateral dolly along the south face. The Amazonomachy (blue ground) sits with the colossal dynasts below it. Focus racks to a portrait statue between the columns. |
| 5 | orbit | 37–46 s | 35 mm | 90° orbit at pteron height from S to E. Columns parallax against the cella and its chariot frieze, with rim light on the fluting. |
| 6 | quadriga | 46–55 s | 50→70 mm | Rise up the 24 steps on the line of the sun (az 80° from the group). The quadriga is silhouetted with the sun just above the horses. |
| 7 | pullback | 55–60 s | 28 mm | High, wide pull-back at sunset (epilogue). The tomb is the crown of the harbour city, with the sun on the sea horizon and Kos to the left. |

## Known weaknesses
- The statues are articulated toolkit figures, not sculpted. Faces are minimal (a nose wedge), hair is a painted cap, and a mantle reads as a slab from some angles. They hold up at mid distance and read as stiff in the 85 mm close-up.
- Frieze figures are tube-and-sphere "relief" solids. They have a convincing rhythm and depth at the distances used, but no real anatomy.
- The horses are Skin-modifier forms. They have proper legs, necks, heads and a mane crest, but no musculature, and are best seen in silhouette.
- At 1–2 km the terrain reads as uniform dry slopes. The maquis and olive groves are too small to show texture, and there is no field terracing.
- Houses are box primitives with hip roofs, doors and windows. There are no courtyards with interiors, no streets paved separately, and no city walls (Mausolus's walls are omitted).
- The water is a flat plane with animated bump ripples, so it has no shallows colour and no wakes behind moving ships.
- The theatre is omitted, as the brief allows. Kos is a smooth elongated island shape.
- Toolkit: no bugs needed workarounds. `make_person` gives no control over drapery fold depth, so carved folds are added as extra tubes in the scene file.
