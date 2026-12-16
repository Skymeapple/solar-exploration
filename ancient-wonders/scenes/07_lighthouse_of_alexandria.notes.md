# 07 — Pharos of Alexandria: scene notes

Final contact sheet: `/tmp/claude-0/s/435046331946/scratchpad/r07final/sheet.png` (thumb, stills at 15 % / 85 % of each shot).

## Key decisions
- **Coordinates:** origin = tower axis at the podium foot; island rock G = 2 m above sea; +Y north. The faces of tier 1 point to the cardinal directions, per the brief's table. Total height is 117 m: podium 0–7, tier 1 7–64, cornice and terrace 64–66, octagon 66–94, lantern 94–104, cap 104–109, granite plinth, then a 7 m bronze Zeus Soter facing NE out to sea.
- **Tier 1:** `battered_box` 30 → 26.5 m, coursed limestone #E9E1CF (courses mat, joint depth 0.3). Sparse slit windows (0.5 × 1.4 m) with granite lintels on 8 levels. Red/blue painted cornice band. Greek dedication in a framed band on the seaward (north) face: ΣΩΣΤΡΑΤΟΣ ΔΕΞΙΦΑΝΟΥ ΚΝΙΔΙΟΣ / ΘΕΟΙΣ ΣΩΤΗΡΣΙΝ ΥΠΕΡ ΤΩΝ ΠΛΩΙΖΟΜΕΝΩΝ (font object). Four bronze Tritons (~3 m, fish tail, conch raised to the lips) on corner acroteria.
- **Upper tiers:** octagon 18 → 16.5 m with windows. Lantern of 8 fluted red-granite columns on a 9 m stylobate. Conical cap 9 → 3 m.
- **Fire, no beam:** open wood fire on a granite hearth with charred logs. Lathe flame tongues use an emission gradient #9A2A08 → #FF8A2A → #FFB45A, cut by animated 4D noise. A 1900 K point light sits at the core; weak spill lights sit just outside the colonnade. Four narrow 1900 K spots light only the statue from below (justified as glow escaping round the cap). There are 12 small embers on cycling paths, and a thin volume smoke plume drifts ESE on the Etesian wind (visible by day). There is no lens, mirror, beam or sweep.
- **Fire animation:** `set_fire()`, called from each shot's `setup`, keys emission, light energy and flame scale every 2 frames. It uses an ignition envelope (shot 5: 0 → full over frames 14–95) times a 2.3/3.7/5.9/7.6 Hz flicker. Flames are hidden in day shots.
- **Lighting per shot (via `W.Shot(setup=...)`):** `W.set_sun`, sky strength, exposure, fog, harbour-lamp emission and a compositor Fog-Glow glare are set per shot. Below about -3° the physical sky is black, so a custom twilight gradient (horizon/mid/zenith plus an afterglow lobe toward the sunset azimuth of 296°) is blended into the world for blue hour and night.
- **Site:**
  - Tower on the eastern tip of Pharos island inside a 140 m walled courtyard (corner towers, merlons, west gate).
  - Ramp ~104 m on arches from the west to a raised entrance at +12 m with a granite door frame and an oil lamp.
  - Heptastadion 600 m west: 200 m wide, ~1.4 km, quays, two bridged channels.
  - Great Harbour with merchantmen and galleys at anchor and on the Heptastadion quay.
  - Cape Lochias ~1.5 km SE: peristyle palaces with tiled roofs, lawns, palms and a seaward portico. Antirhodos islet palace.
  - Quay front with warehouses. City of ~17k houses on a rotated Hippodamian grid with neighbourhood tones, a colonnaded Canopic Way and cross street, gardens with palms, Brucheion public buildings, a harbour temple, and the Serapeum on its hill ~3 km SW.
  - Island village and the Isis Pharia temple.
- **Sea:** one `W.ocean` (Ocean modifier) moved per shot to where the camera needs real swell (memory: each Ocean modifier at res 12 cost ~1.2 GB). Calm harbour water plane. A surf/foam mesh on reefs and the rocky tip uses a depth attribute times animated noise. Reef shoals are seaward of the tip.
- **Life:**
  - Keepers in exomis-style tunics carrying firewood and leading donkeys with wood panniers up the ramp.
  - Alexandrians in Greek (himation/chiton, petasos) and Egyptian (kilt, sheath, wig) dress in the courtyard, on the podium terrace, on the Heptastadion and at the ramp foot.
  - Sailors on the hero ship.
  - Gulls round the tower, the ramp and the hero ship.
  - Date palms and tamarisk stand-ins; saltbush and sea-lavender clumps with rubble round the ramp foot.
  - No camels, no lateen sails, no domes.
- **Ships:** the toolkit merchant hull is dressed in-scene with wales, a goose-neck (chenoskiskos) stern ornament, stem post, after-cabin, forestay, shrouds and brails over a seamed, warm square sail.

## Shot list (60 s)
| # | Name | Time | Camera | Light |
|---|---|---|---|---|
| 1 | open_sea | 0–9 s | 2.4 m over the swell NW of the island, 85 mm, slow push. Merchantman in the left third, tower a white needle right of centre | Sun 5°, 3500 K |
| 2 | aerial | 9–19 s | 400 m drone arc ~1.3 km north, 35 mm: tower foreground; Lochias palaces left, harbour, Heptastadion right, city behind | Sun 3.5°, raking from the WNW |
| 3 | tiers | 19–29 s | 24 mm crane up the north face: inscription band → NE-corner Triton at terrace level → lantern and Zeus over the city | Sun 1.5°, 2700 K |
| 4 | ramp | 29–38 s | 50 mm handheld at the ramp foot: keepers with firewood and loaded donkeys climb past camera | Sunset +1.2° below, cool sky fill |
| 5 | ignite | 38–46 s | 35 mm: starts inside the colonnade as the hearth catches, pulls out and up to frame the burning lantern, cap and silhouetted Zeus | Blue hour (sun -4°), fire 0 → full |
| 6 | beacon (hero) | 46–54 s | 135 mm from a ship 3 km north, wave bob. Beacon over the dark sea, merchantman silhouette with stern lamp, city lights on the horizon | Sun -5.5° |
| 7 | pullback | 54–60 s | 28 mm rising pull-back from the lantern to 800 m: harbour lamps, Heptastadion lamp line, city | Night (sun -8°), #0A1024 |

## Known weaknesses
- City greenery and the Canopic Way colonnades read only faintly in the grazing 400 m aerial. The city is still a fairly uniform low mass, which is correct for "low and flat" but not very rich in detail. The flat land beyond the city is featureless (Lake Mareotis is not modelled).
- The donkeys and human figures are simple proxies. Walk cycles are limb swings only; the keepers' bundles are attached to the body, not held by the hands. "Exomis" uses the toolkit's two-shoulder knee-length tunic.
- The fire is emissive meshes with a noise cutout, not a true volumetric flame. The statue uplight is a stylised justification, since the cap would block direct firelight. Point-light noise shows in night shots at thumb quality.
- There is no rotating-beam risk, but the hero beacon is somewhat brighter than physical (fire_gain 5 in shot 6, 2.5 in shot 7) so it reads at 3 km on a thumbnail.
- Only one Ocean-modifier patch exists at a time (memory). Beyond it the sea is a bump-mapped plane, and the patch edge can show in wide aerials as a change in wave texture.
- The tower is shown from the north/west mostly. The east face of the corner acroteria is almost black in shot 3 (shadow side at a 1.5° sun).
- The inscription font is Blender's built-in face (Greek glyphs present), not a lapidary Hellenistic letterform.
- Toolkit notes (no bug fixed in lib): each `W.ocean` at resolution 12 costs ~1.2 GB at render time, so I used one ocean at res 10 and moved it per shot. `make_boat('merchant')` lacks stern ornament and rigging, so these were added in-scene (`dress_merchant`).
