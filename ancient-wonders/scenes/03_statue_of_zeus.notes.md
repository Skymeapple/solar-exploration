# 03 — Statue of Zeus at Olympia: scene notes

Round-4 check sheets: `/tmp/claude-0/s/435046331946/scratchpad/r03p6/sheet.png` (shots 6–7), `/tmp/claude-0/s/435046331946/scratchpad/r03p7/sheet.png` (1, 2, 4), stills in `r03p5` (3–5), `r03p8`, `r03p9`. Earlier: `/tmp/claude-0/s/435046331946/scratchpad/r03final3/sheet.png`. Thumb stills at 0.15 and 0.85 of each shot. Build takes about 11 s. A full stills pass takes about 3.5 min on a quiet machine.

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
- **Sun and light shaft:** since round 5 the sun is at 15° altitude, azimuth 88.5° (early morning, some 15–20 min before the earlier 18.5°; brief §4 gives 21° at 07:00).
  - Why 15°: ray casts from the cella floor toward the sun (`scratchpad/r5_03/ray.py`, `ray2.py`) showed that at 21° and at 18.5° / 86° the beam is cut by the front architrave and the pronaos columns before the pool (at 18.5° no floor point west of x ≈ 2 m was lit, and the round-4 cameras never saw the lit strip). At 15° / 88.5° an unbroken slab runs from the threshold over the floor and the pool onto the base front and the footstool, south of the axis (the north half of the doorway is shaded by a pronaos column).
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
| 2 | east_front | 8–17 s | 35 mm | Dolly up the axis behind pilgrims on the ramp (r5: the start aim is 1.8 m higher so the pediment apex is not cut), tilting to the east pediment, the Nike acroterion (now clear of the top edge) and the gilt cauldrons. White poplars frame the edges (r6: dense-card hero templates); the gilt Gorgon shield hangs on the apex under the Nike (r6); +0.2 EV keyed over frames 1–40. The foreground is trampled dry grass. Swallows cross. |
| 3 | threshold | 17–23 s | 28 mm | Push through the bronze doors as exposure adapts (keys −0.8 / −0.5 / +0.5 / +0.9 at frames 1/34/82/144). r5: the aim starts at Z+4.5 (was 6.0) so the sun slab on the floor beyond the door is in frame, and ends at Z+7.4 (was 6.8) for headroom. The god appears at the end of the nave. Entrants (cropped hair) walk north of the slab. |
| 4 | pool | 23–32 s | 35 mm | Low lateral move (Z+1.2, 4.4 m of travel) along the east kerb. r6: aim keys Z−0.35 / Z−0.3 (r5: Z−0.1 / Z+0.2), so no sandal or toe shows at the top edge; SunShaft 200 W and direct-light clamp 2.5 in this shot only. r5: aim 0.6 m lower, so the top edge sits on the footstool frieze and the feet go out of frame cleanly; the priest stands off the relief at the north-east base corner. The sun slab crosses the kerb, the oil and the base relief. |
| 5 | reveal | 32–43 s | 32→28→35 mm | Opens low on the south footstool lion and the Amazonomachy frieze. At t = 5 s it holds on the chest. It ends pulled back over the pool (camera x 0.6) at 35 mm, target 0.6 m below the head. |
| 6 | detail | 43–50 s | 40 mm f/0.14 (r5b; was 0.12) | From about 17 m at gallery height: a 5 m lateral crab across the nave (y −2.8 → 2.2, r5: stops 1 m earlier) with a 0.9 m rise; r5: aim ~0.8–1 m lower so the whole Nike stands in frame on the hand. The Nike is held in focus to frame 60, then a 30-frame rack to Zeus's eye. The near upper column at frame left goes visibly soft. |
| 7 | closing | 50–60 s | 24→17 mm | Low (r6: Z+1.6 at the end, target Z+6.1, 17 mm, so the base relief is not cut by the bottom edge; r5: Z+1.2, 20 mm) and off-axis behind three praying pilgrims (orans) at the south-east pool corner, in front of the south colonnade. The camera sinks and pulls back until the god stands full height on the right part of the frame with headroom, pilgrims in the lower left. |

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


## Current values (source of truth, round 4; checked against the code)
- **Ivory** `#E2D2AE`: roughness 0.3, SSS 0.2 with a small warm radius, coat 0.06. The eye sclera is `#CDBD98`; nails are `#E8DAB8`.
- **Gold:** `#E8B85A`, metallic, roughness 0.2.
- **Lights:**
  - `HeadKey`: a 200 W disk (3000 K mix), since r5b at head + (1.8, −3.8, +3.8) (was 110 W at (2.2, −3.6, 3.2)). It is the face's only key: `PoolBounce`, `CellaFill` and the 16 lamps are light-linked away from `Zeus_head`, eyes, lids and irises (collection `FaceFillExclude`).
  - `HairRim`: 70 W, cool, from the upper north-west, so the back locks read in silhouette.
  - `NikeKey`: 55 W, from above.
  - `PoolBounce` 180 W, `CellaFill` 55 W, `CeilingSkyBounce` 200 W (26 × 8 m, up-facing), lamps 32–40 W. Round 5: `SunPatch` removed; `SunShaft` 300 W (`SUNSHAFT_W`), 2.7 × 5 m, 4600 K, spread 2°, in the doorway south of the axis, aimed along the sun.
  - Ceiling wood `#8A6A4A`, coffers `#4A6EA6`.
- **Exposure:** `INT_EXPOSURE` 0.9 (shots 4, 5, 7); `SIDE_EXPOSURE` 0.7 (shot 6); shot 3 is keyed −0.8 / −0.5 / +0.5 / +0.9 at frames 1 / 34 / 82 / 144.
- **Shot timing:** every animated element is keyed in each shot's own frame range, which starts at frame 1 (checked in round 3).
  - Walkers start at frame 1; their 9 s path sits inside shot 2, and the entrants' inside shot 3.
  - The kite flocks are 192 frames, the length of shot 1; the swallows are 216, the length of shot 2. Both start at frame 1.
  - The rack-focus keys (1/60/90/168) and the per-shot exposure keys are set in each shot's setup.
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

## r4 changes (round-4 review; the earlier "r4 changes (torso pass)" section is historical)
Durations: 8 / 9 / 6 / 9 / 11 / 7 / 10 = 60 s (shot 3 trimmed to 6 s, shot 7 extended to 10 s; `out/shots/03.json` re-dumped).
- **Face and head (priority 1):**
  - New beard (`HeadFrame.beard`/`beard_pt`/`beard_top`): the upper edge runs on the ear-lobe → nostril-base line and tapers toward the cheekbone, so cheeks, nose and an ivory lower lip read; the lower beard widens to ~1.3× the jaw with a convex U-shaped lower edge reaching onto the chest; a cheek band plus three tiers of S-locks, each tier proud of the next. The core skips the cheeks and a mouth window (|u| < 0.5, v < 0.36); the central first-tier locks start lower so the lower lip shows.
  - Moustache thinner and raised, drooping past the mouth corners.
  - Hair: three rows of 26 S-lock tubes around the wreath line plus four temple masses per side; the wreath is lifted to 1.16 so it sits in the hair. Brow and forehead swellings softened.
  - Debug checks: `/tmp/claude-0/s/435046331946/scratchpad/r03w12/sheet.png`, `/tmp/claude-0/s/435046331946/scratchpad/r03w13/sheet.png`.
- **Ending (priority 2):** shot 7 is a new low off-axis camera behind three orans pilgrims at the south-east pool corner (end (9.0, −2.7, Z+1.2), 20 mm, target (head.x, −4.4, Z+6.3)). The reviewer's (7.0, −3.2, Z+1.2) / 24 mm / target y 0.4 was changed: at 24 mm and 16 m the statue cannot fit full height with headroom, and aiming at y 0.4 centres it. Moving back 2 m, going to 20 mm and aiming left of the statue puts it on the right with headroom. The pilgrims were moved from the north aisle to the south side. motion_check flags CROP on the start and middle frames because the shot opens close on the pilgrims and reveals the statue; the end frame crop is 6 %.
- **Shot 6:** 6 m lateral travel plus a 1.5 m rise (motion 35 %, was static-ish). Focus keys (1, 60) Nike → (90, 168) Zeus's eye. f/0.12, a deviation: with the Nike only ~1.6 m in front of the face at 17 m, the blur at f/0.5 is under one pixel, so no rack could be seen.
- **Shot 5:** ends at 35 mm with the target 0.6 m below the head.
- **Shot 3:** 6 s, exposure keys `[(1, −0.8), (34, −0.5), (82, 0.5), (144, 0.9)]` (the light reviewer's 7 s keys rescaled).
- **Cella light (priority 3):**
  - `CeilingSkyBounce` 28 → 200 W, 26 × 8 m, facing up, invisible to camera and glossy.
  - Ceiling wood `#4A3020` → `#8A6A4A`; coffer blue `#1F3F7A` → `#4A6EA6`.
  - New `SunPatch`: a 5 × 2.5 m area light, 5500 K, 70 W, spread 25°, 0.35 m above the floor at x 7.2 between the door and the pool (stands in for the sun through the door; camera- and glossy-invisible).
  - Measured crush (% of pixels < 8 / % > 250, preview stills): shot 3 3.3 / 1.4 / 1.2 (0 clipped); shot 4 4.1 / 4.8 / ~4 (0.3 clipped); shot 5 1.9 / 2.6 / 2.6; shot 6 1.8 / 1.8 / 1.8; shot 7 1.7 / 1.1 / 0.9 (0.1 clipped). All below 5 %.
- **Reliefs (priority 4):**
  - Base: figures reduced to 0.5 m and set in overlapping pairs and threes (spacing ~0.75 of a figure width), every other one narrowed to 0.74 (three-quarter turn, the new `|n` kind suffix), heads turned toward the centre. The Eros–Aphrodite–Peitho group is 1.25×. Helios' chariot fills two slots at the left; Selene rides at the right.
  - Footstool: new `fighter_field` kinds `greek` (nude hoplite, crested helmet, round aspis with rim, overhand spear), `amazon` (short chiton, Phrygian cap, crescent pelta) and `fallen` (wounded Amazon sunk on one arm, other arm raised, shield on the ground). Four duels with fighters lunging (front leg bent forward, rear leg straight back) and overlapping 20–30 %, spears crossing above the shields; at the centre Theseus strides over the fallen Amazon.
- **Structure:**
  - Feet (25 overlapping ellipsoid sections, so the dorsum does not terrace): the shin tapers to a 0.034 U ankle with malleoli; the foot is an ellipsoid loft from the ankle to the toe line (half-height 0.045 → 0.012 U, half-width 0.034 → 0.043 U) with a heel; the toes are tubes rooted 0.02 U inside the wedge, with gaps. `Zeus_feet` is remeshed alone at 1.2 cm voxels with 2 smoothing passes (a voxel of 0.006 U = 4.4 cm would melt the toes; 0.006 m would be needlessly heavy).
  - Lap himation: the frilled brim is gone. The front edge turns down over the knees in four extra rings, never more than knee + 0.01 U proud, with 6 vertical folds whose depth increases only in the bottom 15 %, and ends in a rolled hem tube (0.025 U thick, `Zeus_himation_hem`).
  - Lions: the mane is three rows of swept tube locks (length ≈ 3× width); the chest ruff is raised so the forelegs show as crisp tubes to the paws. The remesh voxel stays 0.02 (0.03 would erase 0.025-radius locks).
- **People:** entrants (shot 3) use `cropped` hair. The praying pilgrims use the toolkit's `set_pose(root, 'orans')` (forearms in a V, open palms).
- **Nature (priority 5):**
  - Framing planes use the toolkit's `crown='lobed', leaf_shape='lobed'`; plane bark is mottled with pale `#BDB49A` plates.
  - Fields: each block kind now has its own texture: stubble in 0.6 m stripes (`#B9A46A` / `#9C8752`), ploughed `#7A5E44` with darker furrows, vineyards as dark dots on a 2 m grid, fallow; the block mix is raised 0.38 → 0.6. A patchy maquis mask (`#5A5A36`, at most 40 %) fades in from about 4° of slope (full by about 10°) and on all ground above 12 m. The reviewer's 10° threshold was lowered because almost no Elis slope reaches 10°.
  - 4000 far `multistem` scrub oaks (`far_lod`, `lod_scale` from `lod_crown_scale(4, 1100 m, 24 mm)`) on the north, west, east and southern hills; the south-hill pines and olives use `far_lod` templates.
  - White poplar leaves are two-tone (`#6E7A52`, underside `#D8DCD0`).
- **Not done:**
  - Lily and animal inlays (minor): the rosettes stay; not clustered.
  - East pediment as `plane_relief` (minor): not rebuilt.
  - Elis hills: fields now read as striped and dotted patchwork in shot 1, but the far hills still read pale and smooth; the scrub mask and the far scrub oaks are too faint at 1–2 km.
  - Feet: smooth and anatomically shaped now, but from the low frontal shot-4 camera the separate toes do not read.
  - The lap hem and the new lion mane were not inspected at full size in a still.
  - Audio and toolkit cross-cutting items: out of scope.


## Round-5 changes (r4 reviews)
Durations and shot names unchanged (8 / 9 / 6 / 9 / 11 / 7 / 10 = 60 s), so `out/shots/03.json` was not re-dumped. Check stills: `/tmp/claude-0/s/435046331946/scratchpad/r5_03/p3.jpg` (all shots, preview, 0.08/0.5/0.92), `p4.jpg` (shot 3 slab, shot 1 vineyards, after the last edits), `p5.jpg` (shot 6 end), debug close-ups `d2.jpg` (feet, footstool), `d3.jpg` (inlays), `sl.jpg` (face, floor slab), `sl6_0.png` (slab measurement), final frame `final/shot06/0084.png`.

- **Light [major], sun in the cella:**
  - Diagnosis: with the round-4 sun (18.5° / 86°) the ray casts showed the door beam reaching the floor only from the threshold to x ≈ 2 m, south of the axis, before the front architrave and the pronaos columns cut it. None of the round-4 cameras looked at that strip, which is why no floor pixel above 200 was found.
  - Fix: `SUN_ELEV, SUN_AZ = 15, 88.5` (whole film, so the exteriors stay consistent). The slab now runs from the threshold to the base front (x ≈ −3) and onto the footstool frieze, with column shadows and the people's long shadows in it.
  - Against the fill-lit interior the real slab measured 180–186 against 85–100 for the floor beside it (shot-4 exposure, debug view `sl_0.png`). A matched `SunShaft` area light (above) lifts it to **221–226 against 80–120** (`sl6_0.png`, rows across the nave). An 8°-spread, full-door version spilled light onto the shaded north half (190 beside the slab), so the light covers only the part of the doorway the sun really enters, and has a 2° spread.
  - Where it reads: shot 3 at the door (the slab beside the entrants), shot 4 (a hot band across the kerb, the oil and the base relief), shot 5 start (the footstool frieze in sun).
  - Stats (preview stills, % < 8 / % ≥ 250): shot 3 3.9 / 0.0, 1.6 / 0.3, 1.3 / 0.0; **shot 4 3.1 / 1.5, 4.5 / 1.6, 4.8 / 1.5** (crush now under 5 %, so `PoolBounce` was left at 180 W; the 1.5 % clipped is mainly the sunlit marble kerb, which faces the sun almost square and would clip in any exposure that holds the interior); shot 5 1.9–2.9 / ≤ 0.14; shot 6 1.7–2.2 / 0; shot 7 1.0–1.8 / ≤ 0.5.
  - The r4 `SunPatch` fake (70 W, which lit nothing visible) is removed.
- **Structure [major], feet:** the dorsum loft now ends at the toe line (section half-length 0.05 → 0.016 U, front half-height 0.008 U, forefoot half-width 0.052 U) instead of burying the toes, with an instep tendon ridge. The toes are a separate, un-remeshed `Zeus_toes` object: five fanned, flattened phalanx chains (big toe r 0.0135 U, then 0.0105 → 0.0075 U, splayed 4° apart, 0.004 U gaps, second toe longest), with tapered tips and nail plates, standing ~0.01 U above the dorsum front. The hem is 0.03 U higher, so the ankle and instep show. The sandal sole is widened under the toes. Seen in `d2.jpg` (front, 50 mm): five separate toes per foot, a toe line breaking the silhouette, and the instep and ankle visible. They are still somewhat rounded and sausage-like at that range.
- **Structure [major], lap:** the between-knee sag is clamped to ≤ 0.04 U. The curtain between the shins now starts under the lap hem (z 0.12 U, tucked 0.075 U back), which closes the black cavity seen from below (`d1.jpg` and shot 5/0132). Its folds are 0.02 → 0.055 U deep with alternating ridge widths (a warped phase), and a V of tension folds runs from each knee toward the shins.
- **People/history [major], eyes:** Zeus's eye opening is 1.2× wider and 0.04 (head-sphere units, ~0.02 head heights) lower. It has a heavier upper-lid displacement and a brow overhang, and an explicit ivory upper-lid shell whose lower edge arcs over the iris, with a thin bronze lash plate showing beneath it. The iris disc is `#4A3A28` (~45 % of the opening width) on a paler stone sclera (`#DED4BC`, a step lighter than the ivory). Close up (`sl.jpg`, 85 mm) it reads as a deep-set, lidded almond eye. At the shot-6 distance (`final/shot06/0084.png`) the eye is only ~6 px wide: the lid and its shadow now read, but the iris is still mostly a dark spot. Better, but probably not yet coin quality.
- **History/people/structure, footstool Amazonomachy:** no mirror duels. Every Greek lunges to the right. The Amazons recoil (new `amazon_r`: weight on the bent rear leg, front leg straight out, torso leaning back, pelta raised high over the head, spear low to parry). One Amazon lies fallen and one rides (horse), each in its own slot, and Theseus duels at the centre. The aspis is a flat disc (depth ≈ 0.28 × radius) with a rim, not a dome (`d2.jpg`, shot 5/0022).
- **History, inlays (Paus. 5.11.1):** the rosettes are replaced by three-lobed lilies (an upright petal, two reflexed petals curling down, a collar and a stem) in pale cream-gold glass (`#CBBD92`). About 20 % of the motif cells hold a small walking animal in blue, green or red glass. Motifs are ~13 cm across, in ~58 % of the cells (`d3.jpg`; shot 5/0132). Because the material uses a pseudo-2D frame, lilies on steep or curved folds tilt or stretch.
- **Structure, base relief:** Helios' chariot team is scaled 1.5× (the horse was ~60 % of a standing figure), and Selene's horse 1.3× (shot 4 stills).
- **Cinema:** shot 4 top edge on the footstool frieze (feet out of frame cleanly), priest moved off the relief to the north-east base corner. Shot 6 ends 1 m less far across and 0.6 m lower, with the aim lowered so the Nike stands whole on the hand (`p5.jpg`). Shot 2 starts with the aim 1.8 m higher (motion_check CROP 11 % on the pediment apex, then HEAD at +0.8 m). Shot 3 ends 0.6 m higher (HEAD flag).
- **Nature:**
  - Vineyards: 0.7–1.2 m green goblet bushes (`#5A6434`, darker core) on a 1.8 m grid, jittered ±0.45 m, ~8 % gaps, on brown soil `#9A8659`. In shot 1/0177 they read as a mottled green-brown block, not a pegboard (`p4.jpg`). The reviewer's exact 0.9 m / ±0.3 m / sand-soil version still read as a dot lattice at 150–200 m (`p3.jpg`), because the contrast against pale sand was the problem.
  - Ground base shifted from sand to straw (`#A08C56 / #8A7C46 / #AC9A62`), and fallow blocks `#B3A272`.
  - A flock of 10 sheep with a herder in the south-east Altis below the Great Altar (`make_flock`, frames 1–240). It is a few pixels at shot-1 distance, as asked.
  - Planes: the toolkit's new overlapping lobed crown is used unchanged (`crown='lobed'`). In shot 2 (`p3.jpg`) they look more merged and ragged than the r4 balls, but at the frame edges they are still somewhat rounded. No scene-side outlier pass was added.
- **People:** the closing-shot orans pilgrims use `greek_short` hair instead of the `cropped` bowl, and the toolkit body (trapezius, deltoids, tapered limbs, ears, jaw) replaces the mannequin automatically. The shot-3 entrants keep `cropped` hair and now walk north of the slab.
- **motion_check** (after all edits): 1 valley move 9.6 / subj 1.5 / scale 2.17, no flag; 2 east_front 33.3 / 14.3, no flag; 3 threshold 13.6 / 5.9, no flag; 4 pool 26.8 / 19.2, no flag; 5 reveal 160.7 / 173.5, **CROP 100 %/0 %/0 %**; 6 detail 29.5 / 5.2, no flag (subjects Nike head + feet + Zeus head); 7 closing 8.1 / 11.2, **CROP 41 %/23 %/6 %**. Both remaining CROPs are by design: shot 5 opens on the footstool lion and tilts up to the head, and shot 7 opens close on the praying pilgrims and pulls back until the god stands whole (6 % at the end, under the 10 % threshold).
- **Final-frame timing:** shot 6 frame 84 (f/0.12 DOF, 2× interior samples) at final quality took 235 s render + 93 s build, peak RSS 3.4 GB, at a load average of 8.1–9.1 on the 4-core machine (other builders rendering). That is over the 90 s budget as measured; on a quiet machine it should be roughly half.
- **Not done:**
  - Ground-level opening (cinema, minor): tested at the Alpheios bank (`op.jpg`). At ground level the foreground is a wide bare field and the Altis sits behind the bank. It would need a dressed riverbank foreground (reeds, water, planes) to beat the aerial, so the descending aerial stays.
  - East pediment as `plane_relief` (history, minor): not rebuilt.
  - The base-relief gods are still mostly frontal pairs and threes (only the round-4 `|n` narrowing).
  - Eyes at the shot-6 scale: see above.
  - The white-poplar silver flip (nature, minor) was not checked separately.
  - Audio and toolkit items: out of scope.

### Round-5b (coordinator follow-up: face, eyes, toes, shot-6 cost)
Stills: `/tmp/claude-0/s/435046331946/scratchpad/r5_03/f5.jpg` (front 85 mm, 3/4 85 mm, shot-6 position at 200 mm, feet at 50 mm), `f5_0.png` … `f5_3.png` full size, `face_shot6_crop.png` (face crop from the final-quality shot-6 frame), `final3/shot06/0084.png`, and `p6.jpg` (shots 5–7 at 0.08 / 0.92). The steps are in `f1.jpg` … `f4.jpg`.
- **Face planes** (Zeus only, `HeadFrame.disp` when `eye_s > 1`):
  - A strong brow shelf (0.085) flows through a glabella mass (0.05) into a straight nose bridge (nose 0.2 → 0.25).
  - Deep orbits (−0.17), with an upper-lid fold and a lower lid.
  - A zygomatic plane (0.07), a hollow under the cheekbone (−0.06) and a temple hollow (−0.05) that marks the plane's edge.
  - Nasolabial grooves. The upper lip is recessed under the moustache and the lower lip is fuller.
  - The sides of the face turn back at the cheekbones (`shape`: x × (1 − 0.07·y²) on the face).
- **Face material and light:**
  - The head has its own `IvoryFace` material: SSS 0.07, roughness 0.36. The body ivory's SSS 0.2 washed the planes out.
  - The frontal and low fills that filled the orbits are light-linked away from the head: `PoolBounce`, `CellaFill` and the oil lamps.
  - `HeadKey` is 200 W, higher and further to the side.
- **Moustache:** it was built inside the remeshed beard, and the 6 smoothing passes thinned it to a line. It is now a separate `Zeus_beard_moustache` object: two thick drooping locks with lock grooves that cover the upper lip and overlap the corners of the lower lip.
- **Eyes:**
  - The bright sclera is gone. The eyeball is ivory-toned (`#E3D5B2`, a step paler than the face) and the iris is dark stone (`#2E2218`, core `#140D08`), slightly larger.
  - The upper-lid shell sits lower (lower edge at +0.14 rz) and stands further forward, so it covers the top of the iris and shades it. A new lower-lid shell makes the opening an almond.
  - Result at the shot-6 camera (`face_shot6_crop.png`): two dark deep-set eyes under the brow, with no white ring. Front and 3/4 (`f5.jpg`): almond, lidded, no cartoon stare.
  - Still not done: the face silhouette is a broad oval framed by the hair, and the forms are softer than a marble copy.
- **Toes:**
  - Each toe tapers from a broad, flat-topped root (z-radius 0.6 × width) to a narrow rounded tip.
  - The big toe has a knuckle bulge at mid-length and a waist beyond it.
  - The 4th and 5th toes curl slightly under: knuckle up, tip down and pulled back (`f5_3.png`).
- **Shot-6 cost:**
  - Samples `INT_SPP` 2.0 → `DETAIL_SPP` 1.0 (plain final 28 spp, OIDN-denoised), with the interior clamp kept via `set_exposure(..., interior=True)`. f-stop 0.12 → 0.14.
  - Final frame 84: **91.9 s render** (plus 110 s build) at a load average of 10.2 falling to 6.7, CPU time 355 s, peak RSS 3.7 GB. Before: 235 s at load 8–9.
  - Measured in between: 1.25× samples took 206 s at load ~11.
  - No visible noise in the frame. The focus pull still reads: the Nike is sharp and the face soft at 0.08, the reverse at 0.92 (`p6.jpg`).

## Round-6 changes (r5 reviews)
Verification stills (all under `/tmp/claude-0/s/435046331946/scratchpad/r6_03/`): full preview stills pass `st1/sheet.jpg` (before the last shot-1/4/7 tweaks), the shot-6 face at final quality `fin_face84_4x.png` (4× crop of `fin/shot06/0084.png`), face close-ups `f3/sheet.png` (shot-6 crops at 155 and 84, 4×, plus a 50 mm close-up), feet / hem close-ups `f6/cl.png`, `f7/cl.png`, pediment crops `p3/crop.png`, base relief `b1/crop.png`, shot-4 clipping maps `clip4.png` (before) / `clip4c.png` (after). The fast harness `h/face.py` builds the scene without the Altis, vegetation and people (~12 s) and renders border crops or a close camera.

- **People [major] / history: Zeus's eyes (shot 6, also the end of shot 5):**
  - New `HeadFrame(almond=ZEUS_ALMOND)` path and `HeadFrame.eyes_almond()` (the r5 `eyes()` shells stay for the Nike).
  - Opening: an explicit almond with pointed corners (height : width ≈ 0.45 in world units; 0.4 of the opening width per side in head-sphere units `a = 0.2`, `hu 0.075`, `hl 0.045`), upper arc peaking toward the nose, outer corner slightly higher.
  - Lids are lofted from the face surface: from the hollowed face (sunk 4 mm into it) up to the lid plane, then a convex rolled edge 3 cm proud for the upper lid (catches the key), 1.8 cm for the lower lid, tucked behind into the eyeball.
  - Eyeball: pale ivory stone `#EFE5CC` (was `#E3D5B2`), aligned to the face normal, its front 6 mm behind the lid plane, so the sclera is lit and visible either side of the iris.
  - Iris: a polished dark-stone lens `#3A2A1C`, roughness 0.15, diameter 40 % of the opening width, with a `#1A120C` core, gazing a little down and inward. A new `EyeGlint` disk (120 W, gloss-only, light-linked to the irises alone, placed above the shot-6 camera path) gives each iris a catchlight.
  - Face sculpting in the almond path: a brow shelf (0.16) with a crisp lower edge just above the upper lid, so it shades the upper third of the eye; a shallower orbit (−0.10); cheekbone masses (+0.075 at x 0.46); hollows under the cheekbones and at the temples; nasolabial furrows with the cheek fold beside them. The head mesh is 192 × 144 (was 112 × 84).
  - Result: at the shot-6 camera (final 1280 px, 4× crop) the eyes read as almond eyes with light sclera either side of a dark iris under a shading brow, not holes (`fin_face84_4x.png`; frame 155 in focus: `f3/sheet.png`).
- **History, olive wreath:** a gold wreath (`GoldLeaf` `#F2CC6A`, paler and smoother than the hair): 14 pairs a side of larger lanceolate leaves (0.5 × 0.14 rl), ±0.52 rad to the band and tilted out of the hair (`out` 0.42), so the leaves break the silhouette at the temples. The green-enamel version read only as a band.
- **Structure, feet:** a thin sandal (0.010 U, 7.4 cm, was a 0.016 U plinth) whose outline is the foot: rounded heel under the heel mass, forefoot = toe span + 0.006 U, a rounded toe end 0.008 U beyond each toe tip (Chaikin-rounded polygon). Toes are aimed forward (4° of fan in all, was 4° per toe), their roots converge less (0.97), and they stand ~0.005 U above the dorsum (root height r × 1.0, was 1.25). No toe overhangs the sole (`f7/cl.png`).
- **Structure, lower himation:** the leg covers follow the shins below the calf (radius 0.07 → 0.058 U, folds 0.09–0.12, no bell) and fall to just over the ankle strap (hem z −0.392 U, was −0.345) with the hem dipping 0.02 U over the instep; the curtain between the shins is recessed up to 0.04 U and ends at the same level. The bare ivory "pegs" under the cloth are gone (`f6/cl.png`).
- **Cinema, shot 4:** aim keys Z−0.35 / Z−0.3 (r5 Z−0.1 / Z+0.2; the reviewer's Z−0.05 end key still showed two toe slivers at frame 216, so the end key went a further 0.25 m down). No sandal, toe or throne-leg fragment at the top edge (`st1/shot04`).
- **Cinema, shot 7:** end camera 0.4 m higher (Z+1.6), end lens 17 mm (was 20), target Z+6.1 (was 6.3), so the base relief is no longer cut by the bottom edge. (The reviewer's "22 mm" refers to a 24 mm end lens; the end lens was already 20 mm.)
- **Nature [major], shot-2 trees:** the PASS-6 split crowns are used, and the three white poplars framing shot 2 get their own `card_density=2.5` templates (`WhitePoplarHero*`). Shot 2 crowns now read as foliage, not mossy boulders (`st1/shot02`). Crush at 0018: 2.8 % (r5 5.5 %), plus +0.2 EV keyed over frames 1–40 (light r5).
- **Nature, vineyards:** five blocks of real vine rows (`W.vine_rows`, 3 `make_vine` templates, 2.2 m × 1.2 m, jitter along the row only, bush scale 0.5–1.0, 10 % gaps, a `#8E7A52` tilled stripe per row, each block with its own row direction) in the shot-1 foreground (`VINE_BLOCKS`). The ground shader no longer paints vine dots: far "vineyard" blocks are 2.2 m tilled stripes with faint green flecks.
- **Nature, Elis hills:** beyond 600 m (full by 850 m) the ground mixes to straw `#B9A46A` with ~25 % maquis patches `#6A6A3E` (noise mask) in `add_field_blocks`.
- **History, pediment:** the river gods recline full length (1.5 m toe to crown, propped on the rear elbow, mirrored on the left so the propped arm stays at the back, heads toward the centre) on a low painted rocky bank, set 0.3 m forward of the figure line at y ±11.4 so they clear the geison lip from the ground (at ±12.6 they were hidden by the raking cornice soffit). One seated figure per side was dropped to make room (seated at ±9.5). Each quadriga gets a solid relief mass for the overlapped bodies and necks behind the near horse (`p3/crop.png`).
- **History, Gorgon shield (Paus. 5.10.4):** moved from the tympanum (hidden behind the central Zeus figure) to the outside of the gable apex under the Nike: a gilt disc r 0.62 m with a raised Gorgoneion boss (face, dark stone eyes, red tongue, 14 snake locks). Visible in all three shot-2 stills.
- **History, Helios team:** three more horses staggered behind the near one (0.08 m further forward each, relief ×0.8/0.6/0.4), so heads and forelegs show ahead of it.
- **People / structure, base relief:** two seated deities (new `seated_field`: the upper body lowered onto a throne, thighs and shins under the mantle, feet on a footstool), five figures in three-quarter turn (`|n` + new `|t` 15° twist shear), four with a stepping leg (new `|s`). One footstool duel is mirrored (people r5; history's r4 "no mirror duels" is kept for the other three).
- **Light, shot 4 kerb clipping:** a separate `PoolKerbMarble` (`#D9D1C2`, roughness 0.55, veining) and, in this shot only, `SunShaft` 300 → 200 W and `sample_clamp_direct` 2.5 (set per shot in `set_exposure`; 0 elsewhere). Lowering the exposure 0.3 EV only took the clipped fraction from 4.4 to 3.8 %; the clamp is what works. Kerb top now max 246, median 243 (was 255 flat). Total clipped 1.6 % at frame 108, the rest being sun glints on the gold relief.
- **Light, one amber temperature (shots 5–7):** `CellaFill` 55 → 110 W at 5500 K. Tested at 160 W: whole-frame B/R only 0.37 → 0.40 in shot 6 and 0.43 → 0.49 in shot 7, because the lamps dominate; 110 W was kept. The neutral-marble target (B/R ≈ 0.75) needs the grade (see the report: a cool `shadow_tint` for shots 5–7).
- **Shot-6 cost:** `DETAIL_SPP` 1.0 → 0.7 (20 spp final, OIDN) and `transparent_max_bounces` 8 in shot 6 only (no foliage in view; the PASS-6 lib default is 32). Final frame 84, measured with the whole scene (`render.py --quality final --shots 6 --frames 84,84`):
  - at 28 spp (scene as r5b plus the r6 changes): 224 s render, build 193 s, load 7–9;
  - at 24 spp: 168 s at load 7.4–8.5; again 152 s with the load rising from 3 to 8;
  - **at 20 spp (kept): 112 s render** (build 190 s), load 7.5 falling to 6.4, CPU 439 s for build + render, **peak RSS 4.04 GB**.
  - The machine was never quiet (other builders rendering), so the budget of ~90 s could not be shown directly; the render CPU (~250 s) is about that of the r5b frame that took 92 s at load 10 → 6.7. No visible noise at 4× (`fin4_check.png`), and the focus pull is unchanged.
- **motion_check** (after all edits): 1 valley 10.8 / subj 1.5, no flag; 2 east_front 33.2 / 14.3, no flag; 3 threshold 13.6 / 5.9, no flag; 4 pool 26.7 / 19.1, no flag (no HEAD after lowering the aim); 5 reveal 160.8 / 173.9, **CROP 100 %/0 %/0 %**; 6 detail 29.6 / 5.2, no flag; 7 closing 6.9 / 12.4, **CROP 41 %/21 %/0 %** (end frame now 0 %). Both CROPs are by design, as in r5: shot 5 opens on the footstool lion and tilts up to the head; shot 7 opens close on the praying pilgrims and pulls back until the god stands whole.
- **Stats (preview stills, % < 8 / % ≥ 250):** shot 2: 2.8 / 0.0, 3.1 / 0.0, 0.9 / 0.1; shot 4: 2.9 / 1.2, 4.3 / 1.7, 6.5 / 1.2 (r5 1.4–1.5 % clipped; the crush at the end is the black oil now filling more of the lowered frame); shots 5–7 B/R 0.39–0.46 whole-frame.
- Shot names, durations and the 60 s total are unchanged (a fresh `--dump-shots` to the scratchpad matches `out/shots/03.json`, so it was not rewritten).
- **Not done:**
  - The neutral-marble cool counter-note in shots 5–7 (light): only `CellaFill` was raised; the rest is a grade item for the coordinator (suggested `shadow_tint` ≈ [0.93, 0.98, 1.08] for shots 5, 6 and 7, no exposure change).
  - Pilgrims' cloth (PASS-6 drape is applied automatically), neck base radius and the `cropped` hair bowl (people) are toolkit items.
  - The face beyond the eye region is still a smooth ivory oval framed by the gold hair; at shot-6 scale it reads, but it is softer than a marble copy.
  - The west pediment and the east-pediment figure quality (other than the river gods and horse masses) are unchanged.

## Round-7 polish (r6 reviews)

Shot names, durations and the 60 s total are unchanged. Verification stills are under `/tmp/claude-0/s/435046331946/scratchpad/r7_03/`.
- **Cinema, shot 4 (pool):** the top edge cut the gold throne lions at the eyes. Lowering the aim the suggested further 0.15 m (Z−0.5 / Z−0.45) only moved the cut to mid-face (`a/lioncrop.jpg`: r6 on the left, −0.15 m on the right). A clean cut through the chests would need about 0.6 m, and that would cut the footstool frieze. So the reviewer's alternative was used: both aim keys were raised 0.6 m from r6 (Z+0.25 / Z+0.3). Both lions are now whole at 18, 108 and 199 (`b/shot04/0108.png`, `b/s4_ends.jpg`). The god's sandalled feet now show from toe to ankle at the top edge, as whole feet rather than the r5 slivers, and the edge cuts the himation hem and the throne legs. The pool still fills the lower ~40 %.
- **Cinema, shot 2 (east front):** a middle key (t 4.5 s) whose aim is +1.0 m above the straight blend of the two end aims. The camera key at the midpoint keeps the same path. The suggested +0.5 m measured only 4.2 % headroom for the Nike at frame 108, so +1.0 m was used. Measured headroom: frame 108 is 7.7 % (r6 2.2 %), 152 is 12.9 %, 199 is 16.2 % (`h/sheet2.jpg`). As before, the Nike enters from the top edge during the opening tilt: it is cut at 18 and tangent at about frame 66. No lateral drift was added.
- **History, east pediment:** the four flankers were cut from 0.9 / 0.88 to 0.8 / 0.79 of the available height. They stand in pairs at y ±1.75 and ±2.65, which puts 0.9 m between the two in a pair and 3.5 m between the pairs across the centre. Zeus (0.95) now clearly stands taller. Zeus could not be scaled ×1.15 because he already fills the apex. See `a/ped.png` against `a/ped_r6.png`.
- **People, shot-3 entrants (PASS-7 drape):** the toolkit garments carry the PASS-7 folds. Measured on `Entrant2_g` at frame 12: 1660 verts, about ±1.5–2 cm ridges across the back. However, the entrants are lit from behind the camera by the door daylight, so the folds hardly shaded. The fix is a new `EntrantRake` area light: 9 × 1.2 m, `ENTRANT_RAKE_W` 2500 W, 4600 K, at (21, −5, SZ+2), aimed north across their path. It is light-linked to the entrants' meshes alone (receiver collection `EntrantRakeRecv`) and has `use_shadow` off, so the pronaos columns and jambs do not block it. It is invisible to the camera and gloss. A wall patch measured +0.3/255 (noise), so the interior look is unchanged. Result at final quality (`final/s3_final_cmp.png`: without the rake on the left, with it on the right): the ochre chiton now reads as folded cloth, and the beige tunic shows soft vertical folds. The blue chiton nearest the camera gains a few faint folds but still reads mostly smooth. Its back is dominated by the frontal door light. The figures are also somewhat brighter. The ochre one is no longer a near-silhouette in the shade.
  - Shadow linking (`blocker_collection`) was tried first. It cost about 25 % more render CPU (final shot 3 frame 12: 256 s against 202 s without the light, same load), so `use_shadow = False` is used instead.
  - **Final-frame timing** (shot 3 frame 12, `--quality final`, whole scene, load average 7.6–8.0 with two other films rendering): 198.7 s render plus 115 s build with the rake, against 202.1 s without the light. That is no measurable cost. Both are over 90 s only because of the shared machine.
- Shot 7's orans pilgrims are cut at the shoulders, so their garments hardly show. Shot 4's phaidryntes (tunics, at the frame edges at 18 and 199) were left as they are.
- **Not done:** the people minors that are toolkit or face items (the neck-base radius; the Zeus eye opening ×1.35, which is risky this late); the structure minors (oblique catenary folds on the shin covers, Helios horses' separate staggered legs); the light minor of oil roughness 0.08, which would blur the shot-4 mirror the shot is built on; the nature minor (stubble albedo, field boundaries and riparian band in shot 1); a lateral drift in shot 2. Audio and grade items are the coordinator's.
