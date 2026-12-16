# 03 — Statue of Zeus at Olympia: scene notes

Final check sheet: `/tmp/claude-0/s/435046331946/scratchpad/r03final3/sheet.png`. Thumb stills at 0.15 and 0.85 of each shot. Build takes about 11 s. A full stills pass takes about 3.5 min on a quiet machine.

## Decisions
- **Origin and levels:** the origin is the temple centre. Altis ground is z=0 and the stylobate top is z=1.5 (3-step krepis). There is an east ramp.
- **Temple dimensions:** stylobate 64.12 × 27.68 m.
  - Columns: 6×13 at 10.43 m. Each has 20 sharp-arris flutes, slight entasis, annulets, echinus and abacus, in stucco over limestone.
  - Entablature: 4 m. Triglyphs are blue-black with red regulae. Mutules are blue, with a red/blue egg-and-dart band on the cornice. The geison soffit is blue.
  - Pediments: 15° pitch with a blue tympanum ground. They hold 15 marble groups each.
    - East: Zeus at the centre, flanked by standing figures, two quadrigas, kneeling and seated figures, and reclining river gods.
    - West: Apollo at the centre, with fighting Lapiths, centaurs, kneeling figures and reclining figures.
  - Roof: marble tiles and cover tiles. Lion-head spouts run along the sima.
  - Acroteria: gilt Nike acroteria at the apexes and gilt tripod-cauldrons at the corners. The Spartan gold shield hangs under the east acroterion.
  - Ends: distyle in antis pronaos and opisthodomos. The bronze doors are 4.7 × 9 m and stand open inward.
- **Cella:** interior 28.7 × 13.3 m.
  - Two-storey Doric colonnades of 7 per side, with a gallery and rail.
  - Flat coffered ceiling: transverse beams over blue coffers with gold stars.
  - Walls have a red dado below cream stucco.
- **Upper-storey compromise:** the gallery colonnade is 5.4 m tall, not the brief's ≈4 m. This lets the beam soffit sit at +12.85 m, so the head top (+12.4 m) is 0.45 m below the beams. That honours Strabo's remark and the 13.5–14 m ceiling.
- **Sun and light shaft:** the sun is at 18.5° altitude, azimuth 86° (about 06:50 solar time; the storyboard's 18°, brief §4 gives 21° at 07:00).
  - Why 18.5° and not 21°: at 21° the front architrave soffit lets the shaft reach only about 4.8 m into the cella, short of the pool. At 18.5° the beam, broken by the front and pronaos columns, lands on the south half of the oil pool.
  - Reflection from the oil: the light reflected up off the oil is faked with a warm area light aimed along the mirror direction, because Cycles reflective caustics are off.
  - Other lights: 16 oil lamps on bronze lampstands (1850 K, flickering via noise modifiers), placed on the base, beside the pool, in the aisles and in the galleries. There is also a dim cool fill from the door.
- **Statue group (K = 7.4 × human scale):**
  - **Base:** 6.65 × 9.93 × 1.1 m dark stone. It has gold bands and a gold relief row on the front (birth of Aphrodite).
  - **Footstool:** gold top, relief band and two gold lions. Its depth is 2.0 m, not 1.2 m, so it can take the drawn-back left foot.
  - **Throne:**
    - Frame: turned ebony legs with gold rings, 4 dancing Nikes on each leg, and gold crossbars carrying fighting figures.
    - Panainos screens: dark blue facing the door, painted on the sides.
    - Armrests rest on sphinx supports, with Theban youths below.
    - Back: a tall ivory panel in a gold frame, with red and blue glass gems. Three Graces and three Horai stand on the top rail.
  - **Zeus:**
    - Construction: a `W.skeleton_statue` skin skeleton, with ellipsoid musculature for the pectorals, six-pack, obliques, clavicles, deltoids and biceps.
    - Seat height is 4.5 m above the base and the head top is at +12.4 m.
    - Pose: right forearm forward, palm up, holding the ivory and gold winged Nike (2 m) with a red taenia and a wreath. Left hand raised on a 10 m gold sceptre with enamel bands, topped by a gold eagle.
    - Head: proportioned at about 1/8 of standing height, with gold hair, beard, moustache and long locks. Eyes are inlaid dark stone. He wears an olive wreath of gold sprays and green glass leaves.
    - Himation, built as real geometry:
      - fold-ridged tubes over each leg, falling to the ankles;
      - a lap sheet with tension folds;
      - a curtain hanging between the shins in deep vertical folds to the footstool;
      - a fall beside the left thigh;
      - a waist roll;
      - a band over the left shoulder and down the back.
    - The right chest, shoulder and arm are bare ivory.
    - Himation material: hammered gold with sparse blue, green and white glass/enamel inlays (Voronoi spots) standing in for the lilies and animals.
    - Ivory material: SSS with faint plate seams.
  - **Pool:** 6.2 × 6 m with a Parian marble kerb, black stone floor and an olive-oil film (IOR 1.47, near-mirror, slow ripple bump).
- **Altis:**
  - Buildings and monuments: the Heraion (6×16, mudbrick cella, terracotta roof, disc acroterion), the Pelopion mound with a pentagonal wall, and the ash altar with a lathe cone, embers and a volumetric smoke plume. There are 9 treasuries on the terrace below Kronos hill, a low precinct wall, the Bouleuterion, and Pheidias' workshop west of the temple. 34 bronze votives stand on bases.
  - Landscape: stadium embankments lie to the east. The Kronos hill is pine-clad. The Alpheios and Kladeos channels carry water.
  - Vegetation:
    - Plane trees and white poplars in the Altis and along the streams.
    - Wild olives, including the kallistephanos group by the opisthodomos.
    - Aleppo pine and cypress on Kronos hill, oleanders and reeds at the water, and olive groves in the valley.
  - Excluded as later: the Paionios Nike, the Philippeion and the other post-430 BCE buildings.
- **People:**
  - Mostly men, in chitons and himatia in undyed, madder, saffron, woad and brown, with some petasoi and fillets.
  - There is a Hellanodikes in purple, and priests in white with wreaths.
  - Outside: ramp walkers and crowds at the altar and forecourt.
  - Inside: entrants silhouetted in the door, a priest by the base for scale, two phaidryntai tending the oil (one with a jug), and awed pilgrims in the aisles.
- **Birds:** a black kite and swallows.
- **Rendering:**
  - Interior shots use their `setup` to set exposure (+1.2) and 2× thumb spp.
  - Interior shots also clamp indirect light (1.5) and blur glossy (2.0). This removed the denoiser blotches caused by lamp-on-gold fireflies.
  - Shot 3 keys exposure from 0.3 up to the interior value, so the eye adapts as it crosses the threshold.
  - Exterior exposure is −0.25.
  - Round-2 grade: lamps use a desaturated 2100 K tint (60 % blackbody plus 40 % white). The door fill is neutral 5600 K daylight. A faint blue `CeilingSkyBounce` area light (22 × 6 m) sits under the beams. A hidden 5200 K `HeadKey` disk light lights the face from high on the door side. All of these fills are invisible to the camera.
  - Shot 6 runs 0.55 EV below the other interior shots because the ivory is close to the lens there.
- **Face and arms (round 2):**
  - The head is a single sculpted ivory mesh: a UV sphere displaced by a function for brow ridges, eye sockets, glabella, a straight Greek nose with nostril wings, cheekbones, and upper and lower lips. It replaces the separate ellipsoids.
  - The eyes are inlaid: glass sclera with dark stone irises, set into the sockets.
  - The beard is lighter, more reflective gold and starts below the lower lip, so the lips show under the moustache. A hairline of curls and a crown cap sit under the olive wreath. The head carriage is upright.
  - Arms have biceps, triceps, an olecranon at the elbow, extensor and flexor forearm masses, and a wrist.
  - The right hand is palm up with four curled fingers and a thumb (the Nike stands on it). The left hand is a fist wrapped round the sceptre.

## Shot list (60 s)
| # | Name | Start–end | Lens | Content |
|---|---|---|---|---|
| 1 | valley | 0–9 s | 24 mm | Drone descent from 118 m over the Alpheios bank toward the Altis: Kronos hill, the temple, the Heraion, the treasuries and the Bouleuterion |
| 2 | east_front | 9–18 s | 35 mm | Dolly up the axis behind pilgrims on the ramp, tilting up to the east pediment, the Nike acroterion and the gold shield |
| 3 | threshold | 18–26 s | 28 mm | Push from the pronaos through the bronze doors as exposure adapts; the god appears at the end of the nave, with entrants and the sun shaft |
| 4 | pool | 26–36 s | 35 mm | Low over the kerb: the oil mirrors the gilded base relief and the lamps (phaidryntes beside it); then crane and tilt to the lap and torso |
| 5 | reveal | 36–46 s | 18 mm | Eye height at the pool corner: tilt from the footstool, gold sandals and toes (priest for scale) up the drapery, ending on a centred heroic low angle on the axis with the face visible |
| 6 | detail | 46–54 s | 50 mm, f/5.6 | Slow lateral dolly from the south gallery: head and upper torso in three-quarter view, Nike on the right palm in the foreground, eagle sceptre at right |
| 7 | pullback | 54–60 s | 30 mm | Reverse dolly to the door; the statue fills the cella between the two-storey colonnades |

## Known weaknesses
- **Face:** ivory, and the features are readable, but it is stylised rather than Pheidian. The face is long, the nose is strong, and the beard is a cluster of ellipsoids rather than carved locks. In shot 6 the Nike (2 m) and the eagle are still crude.
- **Torso and arms:** the torso is a smooth skin-modifier form. The pectorals were sunk almost flush to stop them reading as breasts, so the chest has little definition. The arm muscles are added ellipsoids. The fingers are tubes, readable at mid distance but not at close range.
- **Missing decoration:**
  - The Pelops/Oinomaos and Lapith/Centaur pediment figures are generic skin figures with muted painted drapery.
  - The 12 Herakles metopes inside the porches are not modelled.
  - The throne reliefs (Niobids, Amazons) are suggested only by small gold figures.
  - The enamel lilies and animals are spots in the material, not shaped inlays.
- **Light:** the pool bounce light is a fake area light, and no dust or volume in the sun shaft (tried, then dropped for noise and cost). The interior is warmer and brighter than a strictly physical lamp-lit cella would be. This keeps the statue readable.
- **Vegetation and ground:** trees use the toolkit's low-poly crowns and look faceted in shot 2's foreground. The "Aleppo pine" is a dark broadleaf crown. The ground is a fairly uniform dry ochre.
- **Pool shot:** the oil reflects mainly the base and lamps. The gold lap appears directly as the camera cranes up, not in reflection; a reflection of the upper statue would need a much higher camera.
- **Toolkit (not changed):**
  - `W.mat(..., dirt=..., courses=...)` uses object-local Z, so a scene-local `mat_zband` using world position was written for the wall dado.
  - Boxes built with `W.box` are centred, so stucco "dirt" is only approximate on them.
