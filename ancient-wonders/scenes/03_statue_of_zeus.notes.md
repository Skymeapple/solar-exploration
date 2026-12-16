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
  - Interior shots use their `setup` to set exposure (+0.6), 2× thumb spp and the per-shot fog.
  - Interior shots also clamp indirect light (1.5), with glossy blur 1.0 so the gold keeps its small lamp highlights.
  - Shot 3 keys exposure from −0.1 up to the interior value, so the eye adapts as it crosses the threshold.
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
| 1 | valley | 0–8 s | 24 mm | Drone descent from 118 m over the Alpheios toward the Altis: Kronos hill pines, olive groves in rows, the temple, the Heraion, treasuries and the Bouleuterion. A black kite crosses at about 50 m. |
| 2 | east_front | 8–17 s | 35 mm | Dolly up the axis behind pilgrims on the ramp, tilting to the east pediment, the Nike acroterion (now clear of the top edge) and the gilt cauldrons. White poplars frame the edges; the foreground is trampled dry grass. Swallows cross. |
| 3 | threshold | 17–24 s | 28 mm | Push through the bronze doors as exposure adapts (−0.8 → −0.6 → +0.2). The god appears at the end of the nave, with the Nike's wings seen from behind. |
| 4 | pool | 24–33 s | 35 mm | Low lateral move (Z+1.2) along the east kerb. The oil fills the lower third and mirrors the base relief, lions and lamps. |
| 5 | reveal | 33–44 s | 32→28 mm | Opens low on the south footstool lion and the Amazonomachy frieze. At t = 5 s it holds on the chest. It ends pulled back over the pool (camera x 0.6) on a heroic low angle, with the target 1 m below the head so the head reads large. |
| 6 | detail | 44–51 s | 40 mm f/0.5 | From about 17 m at gallery height on the north side of the nave, with 2.4 m of lateral travel. The Nike is lower left and in focus; Zeus's head and shoulders are upper right. Rack focus to his face. |
| 7 | closing | 51–60 s | 24→20 mm | Low behind the pilgrims praying in the orans pose at the north-east pool corner. A slow pull-back and tilt-up ends wide, at eye level, with the god towering over his worshippers. This is a different picture from shot 6. |

## Known weaknesses
- **Face:** it now follows the Elean-coin type, but it is still a displaced ellipsoid with a stylised mask-like finish.
  - At 85 mm the inlaid eyes read as staring.
  - The gold beard and hair are voxel-fused lock tubes, so they look somewhat molten and lumpy rather than carved.
- **Body:** the remeshed torso reads as a smooth mannequin, with only soft muscle masses. The arms are thick. Each foot is a skin-modifier tube ending in separate toes; it is readable but not anatomical.
- **Nike:** the body is slim and the face is small and generic. At the 85 mm distance this is fine. In wide shots she reads mainly as gold wings.
- **Footstool lions:** they are better (mane, muzzle, paws), but still small gold forms in the wide shots.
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

## r2 changes (round-2 review) — historical; superseded values are listed under "Current values" below
- **Face (people/history blocker):**
  - New `HeadFrame`: a single displaced head mesh after film 06's method, tuned to the Hadrianic Elean coin type.
  - The face is narrower. It has a straight brow–nose line, a forehead swelling, deep sockets with heavy upper lids, and a calm level mouth.
  - The eyes are inlaid stone in almond openings with iris and pupil, gazing slightly down.
  - Hair is parted, with locks rolling back from a lower hairline, locks over the temples, and long locks falling behind the neck to the shoulders (fused by voxel remesh).
  - The full beard is in five tiers of curling locks over a core mass. The roots are sunk into the jaw (no seam), and the lips are left free under a drooping moustache.
  - The olive wreath has 68 green-enamel lanceolate leaves on a gold band, with ties at the back.
- **Nike (structure blocker, director):**
  - `build_nike` builds a real 2 m figure parented to one root, so nothing floats.
  - She has ivory flesh, a gold peplos with deep folds, bust and knee, an overfold, and gold hair with a knot and a wreath. Her feet and gold soles stand on the palm.
  - Her wings are feathered: a bone, three rows of coverts, secondaries and nine primaries, rooted on the shoulder blades.
  - She turns toward Zeus and lifts a wreath to him; a red taenia hangs from her other hand.
- **Gold sandals (Paus. 5.11.1):** foot-shaped gold soles on the footstool, with instep, toe and ankle straps, a heel strap and a boss. The toes are separate, with nail flats.
- **Anatomy:** added trapezius, lats, serratus and sternomastoids, and fixed the pectorals. The skin body and muscle masses are fused by a voxel remesh plus smoothing. The hands stay crisp (subsurf) with separated fingers.
- **Footstool lions:** a new couchant lion with a mane, muzzle, ears, paws and tail, 1.3 m long, lying beside the footstool.
- **Light:**
  - `INT_EXPOSURE` 1.2 → 0.6. `CellaFill` and `CeilingSkyBounce` halved. `PoolBounce` 900 → 350 W. `HeadKey` 50 W, higher and to the side.
  - `blur_glossy` 1.0 (clamp indirect 1.5).
  - Ivory is now #EADBB8 with SSS 0.15; gold is #E8B85A, roughness 0.2.
  - Himation inlays are larger and denser, tinted blue, green and dark cream; there are no white specks.
- **Cinema:**
  - New shot lengths: 8/9/7/9/11/7/9 s.
  - Shot 4 is now a low lateral move on the reflection.
  - Shot 5's end is pulled back to a 24 mm centred low angle.
  - Shot 6 is an 85 mm rack focus from the Nike to the head, with a keyed focus empty in the shot setup.
  - Shot 7 is a new 9 s diagonal crane closing behind praying pilgrims.
  - Shot 2 ends 1 m lower.
- **Fog:** per-shot `set_fog` in the shot setup. Valley: dist 5000, maxf 0.6. Facade and interior: dist 8000, maxf 0.5. All start at 250–300 m.
- **Nature:**
  - New toolkit tree kinds with leaf cards: white poplar (`white_poplar`, silver undersides), Aleppo pine (`pine`), oleander (`multistem`, pink bloom).
  - Valley olives are planted in rows in field blocks.
  - The riverbank is denser and clustered, with reed beds.
  - Dry-grass and herb ground cover is scattered round the Altis.
  - A kite crosses shot 1 at about 50 m, and swallows cross shot 2.
- **People:** Greek short hair, sandals and pose variants. A pilgrim group prays with raised hands (Greek prayer gesture) in the closing shot. The phaidryntes was moved off the pool-shot path.
- **Not done:** the west pediment poses are unchanged (they already use fight/centaur poses), and there is no relief-composition helper (toolkit request).


## r3 changes (second pass on the coordinator's notes)
- **Ivory:** #B39878 (warm cream to honey, darker than the coordinator's (0.80, 0.68, 0.50) so it is never brighter than the gold). Roughness 0.35, warm SSS 0.12 with a small radius (6 / 3 / 1.5 mm), coat 0.06.
- **Eyes:** the sclera is cream stone (#A08A6A) close to the ivory value, and the pupil dot is removed. The iris is now a wide warm-brown halo with a raised dark-brown core, which gives a soft edge. Gaze is 0.16 down, toward the worshipper.
- **Light:**
  - `HeadKey` is a low warm side key from the south-gallery lamps (the Nike side): 650 W disk, 2500 K mixed, below and to the side of the face, also visible in glossy so the gold catches it. A small `NikeKey` (90 W) from the same direction picks out the Nike.
  - Do not narrow the key with `spread`: Cycles renormalises the power into the beam, and that blew out the ivory chest.
  - `CeilingSkyBounce` 70 → 28 W and `CellaFill` 110 → 55 W, so the far half of the face falls into shadow. `PoolBounce` 350 → 180 W.
  - New `SIDE_EXPOSURE = -0.2` for shot 6 and for the end of shot 7.
- **Arms:**
  - The right hand now rests on the lap by the knee (offset `RH_D`); the elbow is lower and the forearm masses follow. The Nike stands on that hand, scaled to 2.4 m and turned out toward the worshipper.
  - The left hand holds the eagle sceptre as before. A new himation sleeve wraps the left shoulder and upper arm, with a loose fold hanging under the arm.
  - The shoulder band is wider and thicker, and the lap sheet and leg covers are thicker, so less bare limb shows.
- **Himation inlays:** a dense, small motif (Voronoi scale 5, about 3 cm flowers at about 20 cm spacing) in muted blue, green and cream glass instead of large cyan spots.
- **Footstool:**
  - The lion's mane is now three rows of swept locks plus a chest ruff, fused by voxel remesh.
  - The frieze uses a rougher, darker gold relief so the pool light does not turn it into a light box.
- **Shot 6 composition (deviation from the brief):**
  - The Nike is only about 3 m from Zeus's head and is about the same size (both about 2–2.4 m).
  - At 85–100 mm from 12–16 m the head alone is about 55–70% of frame height, and it cannot be 20–25% of a frame that also holds the Nike. That size needs about 30 mm from about 13 m.
  - From any camera in front of the statue, the Nike (on his right hand, the −Y side) falls to the viewer's left. A Nike-lower-right framing needs a camera south of the Nike looking north, and there is no room for one inside the colonnade. The shot is therefore mirrored: the Nike lower left, Zeus upper right.
  - With the two only about 2 m apart in depth, a visible rack needs a very wide aperture (f/0.14 in Cycles).

## r4 changes (torso pass)
- **Chest:**
  - The pectorals are now broad, thin plates that follow a deeper, wider ribcage (chest joint radii 0.138 × 0.182). A thin shelf under each pectoral gives a crisp lower edge that rises toward the armpit, with no rounded underside or peak.
  - The serratus "finger blobs" are removed.
  - A flat, deep ribcage-front mass fills the old cleavage under the pectorals, and the pectoral plates stand only about 3 cm (world) proud of it.
- **Himation wrap (coin / reconstruction type):** a new `Zeus_himation_wrap` sheet runs from behind the left shoulder diagonally across the lower torso to the right hip. Its upper edge is a thick rolled fold (`Zeus_himation_wraproll`) of varying thickness. It reaches its full height about 45° round to the left, so the left pectoral is covered. The right pectoral and right arm stay bare; the belly and left side are under the gold.
- **Not done:** breaking the hair and beard into distinct S-locks (time).


## Current values (source of truth, round 3; checked against the code)
- **Ivory** `#E2D2AE`: roughness 0.3, SSS 0.2 with a small warm radius, coat 0.06. The eye sclera is `#CDBD98`; nails are `#E8DAB8`.
- **Gold:** `#E8B85A`, metallic, roughness 0.2.
- **Lights:**
  - `HeadKey`: a 110 W disk (3000 K mix) above and to the statue's right-front, at head + (2.2, −3.6, +3.2).
  - `HairRim`: 70 W, cool, from the upper north-west, so the back locks read in silhouette.
  - `NikeKey`: 55 W, from above.
  - `PoolBounce` 180 W, `CellaFill` 55 W, `CeilingSkyBounce` 28 W, lamps 32–40 W.
- **Exposure:** `INT_EXPOSURE` 0.9 (shots 4, 5, 7); `SIDE_EXPOSURE` 0.7 (shot 6); shot 3 is keyed −0.8 → −0.6 → +0.2.
- **Shot timing:** every animated element is keyed in each shot's own frame range, which starts at frame 1 (checked in round 3).
  - Walkers start at frame 1; their 9 s path sits inside shot 2, and the entrants' inside shot 3.
  - The kite flocks are 192 frames, the length of shot 1; the swallows are 216, the length of shot 2. Both start at frame 1.
  - The rack-focus keys (1/36/120/168) and the per-shot exposure keys are set in each shot's setup.
  - The oil-noise drift (W 0→3 over frames 0–1500) and the lamp flicker (noise modifiers) run continuously, so they move in every shot.
  - No element is keyed to whole-film frame numbers.

## r5 changes (round-3 review)
- **Ivory and light (light, history, people):**
  - Ivory is lightened to `#E2D2AE` (SSS 0.2, roughness 0.3).
  - `HeadKey` is moved above and to the side at 110 W, and a `HairRim` light is added.
  - `INT_EXPOSURE` 0.6 → 0.9; `SIDE_EXPOSURE` −0.2 → 0.7.
  - The notes now match the source (see "Current values").
- **Base relief (people, structure):** the 13 bottle-like `figure()` instances are replaced by a height-field relief, with the `plane_relief` method copied from film 04 into this scene. It is extended with a horse field, a Helios chariot (horse, wheel, car, driver) and Selene riding.
  - The composition runs Helios, Zeus, Hera, Hermes, Charis, Eros, a rising Aphrodite (centre, raised and larger), Peitho crowning her, Apollo, Artemis, Athena, Poseidon and Selene.
  - The figures are gold on the dark Eleusinian stone.
- **Footstool:**
  - The front is now an Amazonomachy relief (Paus. 5.11.7): 11 duelling figures, including a mounted Amazon, in gold on ebony.
  - The lions are rebuilt. The body and mane are remeshed with only 2 smoothing passes. The muzzle, nose, brow, chin, ears, 1.5× forepaws with toes, and hind paws are built crisp and joined after the remesh.
- **Lap himation (structure):**
  - The cloth sags between the knees like a hammock, is stretched over the knees, and its front edge follows the knee spheres.
  - U-shaped catenary folds hang from knee to knee, and the front edge is lowered between the knees.
- **Inlays (history, light):** the dots are now rosettes, about 15 cm across: a cream centre, a gold ring and six petals in muted blue, green or red glass, scattered across about 70% of the cells.
- **Head (history, people):**
  - The brow ridge is softened into the forehead.
  - The beard is widened to the full jaw and given an extra lower tier that flows onto the chest.
  - The moustache is lifted, and the beard core covers more of the chin while keeping the lips free.
- **Torso (structure):** the remesh is 7 passes, down from 14. The upper-arm muscle masses taper, and the left sleeve is slimmer.
- **People (people, cross-cutting):**
  - The praying pilgrims use an `orans` pose (both arms raised forward, elbows bent) with cropped hair, not grape curls.
  - The first phaidryntes carries the oil jug, via `W.hold(..., 'carry')`.
  - The crowd palette is now mostly undyed.
- **Cinema:**
  - Shot 2 ends with the Nike acroterion clear of the frame top.
  - Shot 5 starts on the lion with the base lampstands moved out of frame (to (−3.5, ±3.15)), holds on the chest at t = 5 s, and ends at x 0.6, 28 mm, with the target 1 m below the head.
  - Shot 6 is 40 mm f/0.5 from about 17 m, with 2.4 m of travel.
  - Shot 7 ends wide and low (20 mm, eye level) behind the praying pilgrims.
  - Durations are unchanged (8/9/7/9/11/7/9 = 60 s).
- **Nature:**
  - The Kladeos bank is a clustered 60 m band (`mode='cluster'`, sigma 12).
  - Valley planes are replaced by valonia oaks.
  - Three white poplars frame shot 2.
  - 320 dry clumps are scattered near the shot-2 camera.
  - The ground has a straw tint and rectangular field blocks (stubble, ploughed earth, vines, threshing floors).
- **Not done:**
  - A camera-visible sun patch on the floor or oil was not added; the door shaft is unchanged.
  - Audio: `audio/score.py` already has `cue='krotala'` and `reverb_in` for 03; the metre/sync bug is in the audio toolkit.
  - Pediment figures were not rebuilt as reliefs.
  - Plane-tree crowns: topiary at the toolkit level.
  - Kite legibility.
  - An open-palm hand for the `orans` pose (toolkit mitten).
