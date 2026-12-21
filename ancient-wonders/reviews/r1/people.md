# people review: round r1

Basis: I read the toolkit `make_person` / `walk` / `bake_person` (lib/wonders.py ~L1096-1331) and every scene's figure code and notes. I viewed all contact sheets plus close stills. For film 03, reviews/r1/03 had no stills_sheet.jpg, so I used /tmp/claude-0/s/435046331946/scratchpad/r03final4/sheet.png and its per-shot PNGs.

## 01 Great Pyramid: score 4/10
- [major] Shot 3 (haulers): the haulers do not haul. Their arms hang at their sides and they walk upright. The ropes run at hip level between the pairs, and no hand touches them. The Djehutihotep colossus scene and Old Kingdom tomb reliefs show haulers leaning forward with the rope gripped in front or carried over the shoulder. FIX: in the hauler loop, set `armL/armR.rotation_euler.x ≈ -0.9` after `walk()` and remove the arm sine (`arm_deg=0`). Tilt each root forward about 12°. Raise the rope endpoints in the `Rope%d` tube from z 0.5/1.0 to hand height (about 1.0 m), so the rope passes through the hands.
- [major] Shot 3: the activity that defines the scene is out of frame. The sledge, the block and the `WaterPourer` never appear, so 16 men just walk beside poles. FIX: shift the shot-3 camera target toward `sled_root`, or move the gang 6 m closer to the sledge, so the water-pourer at the runners is visible. Give the water-pourer a jar prop held in front at chest height.
- [major] Shot 5: `Priest0` is built with `garment='sheath'` on a male figure (`female=False`), which puts an Egyptian woman's strap dress on an official. A lector priest (kheri-heb) wears a long kilt with a white diagonal sash across the chest, and priests are shaven. FIX: use `garment='long_kilt'`, add a diagonal sash tube (the same construction as 02's `dress_babylonian` shawl), and pass `hair=skin` with no wig.
- [minor] Shot 3: the walk is stiff-legged (legs only rotate at the hip), which shows at this 1:1 scale. See cross-cutting item 2.
- [minor] Every head is the same black dome. Labourers would have close-cropped hair or shaven heads, and officials wigs. FIX: use `hair=skin` for some workers and keep `wig` only for overseers and officials.

## 02 Hanging Gardens: score 5/10
- [major] Shot 5: the lady's veil is a closed opaque ellipsoid over the whole head, face included. It reads as a hooded ghost. Neo-Babylonian women's head-shawls covered the crown and back of the head and fell to the shoulders, leaving the face open. FIX: in `dress_babylonian(veil=...)`, move the first ellipsoid back (y +0.05·s) and cut its front faces (delete verts with y < -0.02·s), or build it as an open shell.
- [major] Shots 2-3: shaduf men stand 1-2 m from the poles they are meant to work. The punters' poles stand free of their hands. FIX: place `ShadufMan%d` under the bucket end with both arms raised (`rotation_euler.x ≈ -2.6`), and parent the rope end to the arm pivot. Parent each punt pole to the boatman's `armR` pivot at the hand (-0.62·s).
- [minor] Gardeners carry no tools (the notes admit this). FIX: add a hoe (stick plus blade) or a basket on the head for some of the `gard` templates.
- [minor] The courtier's shawl reads as a narrow red bandolier, not a wrapped fringed shawl. FIX: widen the tube radius from 0.05 to about 0.09·s and flatten it.

## 03 Statue of Zeus: score 4/10
- [blocker] Shot 6 (detail) is a caricature. The ivory face is a broad flat mask with two dot eyes, a pointed nose and a handlebar moustache, and the beard is a single gold ball. Elean coins of the Hadrianic period, our best evidence for the Pheidian head, show a calm face, long wavy hair falling to the shoulders, and a full beard of layered curling locks. FIX: in the head builder, give the eyes almond shapes with lids and a deeper socket. Build the beard as 3-4 tiers of overlapping lock ellipsoids that flow down onto the chest, and add long locks over the shoulders. Narrow the face width by about 15%.
- [major] Shots 4, 6, 7: the torso and arms are smooth tubes with no anatomy (no pectorals, clavicles or deltoids). Shot 6 shows a mannequin, which is weak next to film 06's Colossus. FIX: reuse 06's muscle-ellipsoid pass (pectorals, deltoids, serratus, biceps, then remesh and smooth) on the Zeus torso.
- [major] Shot 4/0204: from the low angle the right forearm reads as vertical with the palm turned out, an "oath" gesture, and the Nike is lost. FIX: rotate the forearm toward horizontal and forward so the Nike stands clear in front of the chest from the shot-4/5 cameras.
- [major] Shot 6: the Nike on the palm is a white stick mannequin with a tiny head and a fan of gold wing rods. FIX: give it a draped peplos shell, a head with hair mass, and solid feathered wing planes. It is 2 m tall, so it deserves real modelling.
- [minor] Shot 5: the toes are fused blobs. FIX: separate the toes with small ellipsoids and add nail flats.
- [minor] The pediment figures stand stiffly and are identical. This is acceptable for the east pediment, but the west (Lapiths and centaurs) needs action poses. Pilgrims and Hellanodikai are good: almost all men, purple for the judges.

## 04 Temple of Artemis: score 5/10
- [major] Shot 4 (drums): in `relief_fig`, the hair sphere gets `material_index = 2` (drapery), so every head reads as a bald egg. All 7×N figures are the same draped standing type with tube arms and no hands. BM 1206 shows a nude Hermes with chlamys and petasos, a winged nude Thanatos, and a veiled Alcestis. FIX: give the hair sphere a painted hair material (about #4A3222). Make 1-2 figures per drum nude males: skin torso, a small chlamys, and wings for one. Add hand spheres at the arm-tube ends.
- [major] Same shot: the bent arms fold at right angles across the body and look robotic. FIX: lower the elbow so the angle is about 120° and add a slight forward offset to the forearm.
- [minor] Shot 3: the Megabyzos wears a `polos`. That is the goddess's own crown (Artemis Ephesia), not a priest's. As a eunuch priest with a Persian title, he fits a tall soft Persian tiara better. FIX: custom tall rounded cap with lappets.
- [minor] The aulos players are mentioned in a code comment at L1329 but never built, and the research brief asks for musicians. FIX: add two players with paired pipe props (as in 08's `piper`) ahead of the bull.

## 05 Mausoleum: score 5/10
- [major] Shots 3-4: the `cloth2` mantle is a rigid rotated tube. On the dark-clad mourners in shot 3 and the painted statues in shot 4 it reads as a flat board hanging off one side. See cross-cutting item 1.
- [major] Shot 4 (85 mm): the statue poses are stiff. 'greet' sends a straight arm up like a salute, 'orator' holds a rigid horizontal arm, and there are no hands. The Mausolos statue (BM 1000) has long hair to the neck, a full beard and an enveloping himation. Artemisia-type figures are veiled. FIX: reduce greet to `armR.x ≈ -1.9` and add hands. Give `dynast_m` a long-hair mesh. For the 'veiled' pose, add 04's `add_veil` over the head.
- [minor] Shot 6: the charioteer shows only as a dark painted head peeking over the horses at 1.5× scale. FIX: raise the figure about 0.3 m or bring it forward in the car, and remap hair to tinted marble so it reads in silhouette.
- [minor] Ledge 2 Greeks wear the generic dome `helmet`. FIX: an Attic or Corinthian helmet with a crest ridge makes Greek against Persian legible.

## 06 Colossus of Rhodes: score 5/10
- [major] Shot 4 (scale shot, the only close look at people): the toolkit `petasos` (a 0.22→0.08 cone) reads as an East Asian conical hat. The himation figure is a slab, the arms have no hands, and the hair is a bald dome. A Greek petasos has a low rounded crown and a wide flat or slightly drooping brim. FIX: in lib, build `petasos` as a hemisphere (r 0.1·s, h 0.06·s) plus a brim disc (r 0.2·s, 0.01 thick, rim lowered 0.015).
- [major] Shot 5: the right hand is pressed flat against the brow band, like a modern military salute, and the forearm intersects the crown rays. Shading the eyes means the hand is held a few cm above and in front of the brow, palm down. FIX: in `make_hand_R` placement, move the hand forward about 0.04 and up about 0.02 figure units, pitch the palm down, and trim or rotate the frontmost rays so they clear the hand.
- [minor] The anatomy is good for a procedural model (a 1:8 head and correct muscle groups), but the upper arm balloons and the elbow is undefined in shot 5. The groin is smoothed like a mannequin, against the heroic-nude convention. FIX: shrink the biceps radius 15% and add an olecranon bump. Add stylised genitals and a pubic-hair mass.
- [minor] The drapery support falls as a rigid fluted pipe. FIX: add a looped fold over the forearm.

## 07 Lighthouse of Alexandria: score 5/10
- [major] Shot 4: the keepers' firewood floats above the shoulder while both arms swing free, and nobody leads the donkeys (no halter or lead). FIX: hold `armR` at x ≈ -2.7 so the hand is under the bundle, with no swing. Run a lead-rope tube from `armL` to the donkey head, and drive the donkey from the keeper's path.
- [major] The "exomis" is the toolkit's two-shoulder tunic. The exomis was pinned on the left shoulder, leaving the right shoulder and that side of the chest bare: it is the labourer's identifying garment. FIX: add a `garment='exomis'` whose top rings omit the right shoulder (skin shows), or overlay a skin patch.
- [minor] Shot 4: keepers have stiff knees on the ramp and slide up it. See cross-cutting item 2.
- [minor] The Greek and Egyptian mix in the courtyard is appropriate. Make sure the `petasos` fix also applies here.

## 08 Walls of Babylon: score 5/10
- [major] Shots 3 and 6: the crowds stand in single, evenly spaced lines, all facing the same way, along about 120 m of street. They look like toy soldiers. FIX: place them 2-4 deep in irregular bands with ±0.4 m position jitter and ±40° yaw. Add gaps, children (scale 0.6), and a few figures raising arms (set an arm pivot before baking).
- [major] Shot 4: the king carries a white slab, and the crowd figures carry yellow and red slabs (the `cloth2` mantle). Film 02 already has a correct Neo-Babylonian fringed shawl (`dress_babylonian`) for the same culture and century, so the two films are inconsistent. FIX: move `dress_babylonian` into lib, call it in `figure()` for citizen, king, elite and woman, and drop `cloth2`.
- [major] Shot 4: the soldiers' spears and shields float beside the body (the notes admit this). FIX: parent the spear to the `armR` pivot at the hand, and the shield to the `armL` pivot with the forearm raised.
- [minor] Elites wear Greek `polos` hats. The king's flat-topped cylinder looks Assyrian; the stelae of Nabonidus show a tall cap with a rounded top and a hanging ribbon. FIX: give elites a fillet. For the king's tiara, taper `r2`, add a dome cap and add a ribbon tube at the back.
- [minor] Marduk on the palanquin is a generic gilded mannequin. FIX: a horned tiara (stacked horn rings), a robe studded with rosettes, and a rod and ring in hand. Babylonian women should also have a head-shawl (reuse the corrected 02 veil).

## Cross-cutting issues (toolkit-level, affect several films)
1. **Mantle slab (`cloth2`/`cloak_color`/`himation`)**: the mantle is an upright tube rotated -9° about Y. In 05, 06 and 08 it reads as a board. FIX in `make_person`: build it as a diagonal wrap. It should start over the left shoulder, pass under the right arm (the profile ring's z varies with cos θ, as in 04's relief mantle), wrap the hips and end at the calves, with no object rotation.
2. **No hands, elbows or knees**: limbs are three-node skin tubes, so walkers stride stiff-legged (01 shot 3, 07 shot 4). FIX: add a mitten hand ellipsoid at the arm tip. Split the legs at the knee with a child pivot, and in `walk()` add a knee-flex FNGENERATOR at twice the stride frequency, phase-locked to the swing.
3. **Props are never held**: this affects ropes, poles, spears, bundles and jugs in 01, 02, 07 and 08. FIX: add `W.hold(prop, root, side)` to parent the prop to the arm pivot at the hand position (0, -0.05·s, -0.62·s) and set a holding arm pose.
4. **`walk()` faces only along the first segment**, and the phase offset uses the unseeded `random.random()`, so renders are not reproducible. FIX: move 04's `walk_turning` into lib and use the seeded `rnd`.
5. **Headgear vocabulary**: the `petasos` reads as an Asian conical hat (see 06). `polos` is a goddess's crown but is used for priests and elites in 04 and 08. Add `kausia`, `pilos` and `tiara` options.
6. **Hair is one dome for everyone**: add a `hair_style` parameter (shaved / cropped / long / curled-Babylonian) so Egyptian priests, Greek men and Babylonians differ.
7. **Everyone is barefoot**: for Greek and Babylonian figures outdoors and for soldiers, add optional sandal soles (a dark 1 cm sole plus a strap ring).
8. **Static instances all share the arms-down pose**: give each baked template 2-3 pose variants before baking (arm forward, hand on hip, raised).
