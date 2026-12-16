# people review — round r2

Basis: I read the r2 toolkit (`make_person`, `_POSE_ARMS`/`_HOLD_ARMS`, `hold`, `walk`; lib/wonders.py L2457–3091), every scene's figure code and "r2 changes" notes, all eight r2 contact sheets and the close stills cited below. A notes claim counts as verified only where a still or the source confirms it.

## 01 Great Pyramid — score 6/10
r1 status: haulers pulling, leaning and gripping the rope: FIXED (shot 3/0144). Sledge, water-pourer and crew in frame: FIXED. Lector priest with long kilt, sash and shaven head: FIXED (shot 5/0016). Knee flex: FIXED. Cropped or shaven labourers: FIXED.
- [major] Shot 3: the hauled royal statue is the centrepiece at 45 mm, but `build_statue` builds the torso and arms as bevelled `_hexa` slabs. It reads as a cardboard box with a nemes on top. Old Kingdom royal statues (Khafre, the Menkaure triads) have broad rounded shoulders, modelled pectorals and a narrow waist. FIX: replace the torso `_hexa` (3.66–5.32) with a lofted or `_tube` torso plus pectoral and deltoid ellipsoids. Round the arms (`_tube`, not `_hexa`). Paint the nemes stripes.
- [minor] Shot 4: the `Quarryman` templates are "swinging mauls" with empty hands raised (`pose='raised'`, no prop), so they read as cheering. FIX: `W.hold(pounder, qp, pose='raised')` with a dolerite ball or a wooden mallet.
- [minor] Shot 3/0144, left foreground: the 4-vertex nose cone (depth 0.04·s) reads as a beak in profile at this size. FIX: set depth to 0.025·s and blend it into the face with a small ellipsoid.
- [minor] Shot 5: the officials' `long_kilt` reaches the ankle (hem 0.22·s). Old Kingdom officials wore a calf-length kilt, often with a projecting front panel; ankle length is a New Kingdom fashion. FIX: raise the hem to about 0.4·s for this film.

## 02 Hanging Gardens — score 6/10
r1 status: lady's veil: FIXED (the code cuts the face opening; the stills show her only from behind). Shaduf men: PARTLY. Punt poles held: FIXED (shot 3/0026). Gardeners' tools: FIXED for the static gardeners only. Courtier's shawl: PARTLY.
- [major] Shot 2/0155: the `ShadufMan` operators raise both arms, but the rope and bucket hang over the water about 1.5 m outboard of their hands, so they mime at nothing. A shaduf man hauls the rope down from the river edge. FIX: put `operator()` at the ledge edge under the pole tip (x ≈ RIVER_WALL_X−4.95, at the y of the pole tip). Tie the rope's lower end to `hand_socket` with a Stretch-To constraint, as 07 does for its lead ropes.
- [major] Shot 5/0020: the toolkit `babylonian` shawl is a 0.2 m band (z 1.33→1.13), so on the courtier and the lady it still reads as a sash or bandolier. Neo-Babylonian and Assyrian shawls are broad fringed wraps wound round the body from the armpit to the knees. See cross-cutting item 3.
- [minor] Shot 5/0120: the walking gardener, the only labourer seen close up, has no tool, because `hoe_t` is built after the walkers. FIX: build the hoe template first and `hold(..., pose='shoulder')` it.
- [minor] Shot 5/0120: from behind, `curled_babylonian` reads as a straight Egyptian bob, because the 7 nape curls sit inside the back mass. FIX: push the curls out by 0.02·s, enlarge them to r 0.035·s and add a second row.
- [minor] Shot 5/0020: from behind, the lady's head-shawl is a stiff bell with a horizontal hem at the shoulders. FIX: extend the back panel to mid-back with fold wobble.

## 03 Statue of Zeus — score 6/10
r1 status: face: PARTLY. Torso anatomy: FIXED. Forearm and Nike readability: FIXED. Nike modelling: FIXED (shot 6/0155: peplos, wings, wreath). Toes: not visible in the stills (claimed). West pediment: NOT changed.
- [major] Shots 6 and 7: Zeus's flesh reads as gilt metal, not ivory. `Ivory` is #B39878 under warm lamp light, so face and chest match the gold himation and the chryselephantine contrast is lost. From below (7/0199) the face also reads as a gold mask with a dark gaping mouth. FIX: ivory #E4D4B4, roughness 0.3, sss 0.2. Lift the moustache so the lip line reads closed from the shot-7 angle.
- [major] Shots 4 and 7: the base relief ("birth of Aphrodite") is 13 identical gold `figure()` mannequins squashed to 0.35 depth, and they read as a row of bottles. Pausanias 5.11.8 lists a composition framed by Helios in his chariot and Selene on horseback, with Eros receiving Aphrodite and Peitho crowning her. FIX: rebuild it with 04's `plane_relief` height field: a central rising Aphrodite, varied standing gods, and the chariot and horse at the ends.
- [major] Shot 7/0018: the foreground "praying" pilgrims raise one stiff arm straight overhead (`pose='raised'`), which reads as hailing a cab. Greek prayer is both arms raised forward with palms out, as on the Berlin "Praying Boy" and in vase painting. FIX: see cross-cutting item 1 (an `orans` pose).
- [minor] Shot 7/0018: up close, `greek_short` hair is a cluster of large separate balls, like grapes. See cross-cutting item 2.
- [minor] Shot 4: the phaidryntes' oil jug stands on the floor. FIX: `hold(jug, ph, pose='carry')`.

## 04 Temple of Artemis — score 7/10
r1 status: relief hair, nude Hermes and Thanatos, hands: FIXED (shot 4/0133; the fused high relief is now strong). Elbows: FIXED. Megabyzos tiara: FIXED. Aulos players: built (source), but not legible in the stills.
- [major] Shot 3/0020: the white bull is "led" by two `BullLeader`s who hold nothing (`hold(None, pose='front')`), so the victim walks in unled. Sacrificial processions (Parthenon frieze, North slab XL) show the victim held by a rope or the horns. FIX: run a halter rope from each leader's hand socket to the bull's horn base (the Stretch-To method from 07).
- [minor] The aulos players hold their pipes in the `front` pose. From the source, the hand sits at about 1.15·s, so the 0.42 m pipes end near the chest, not at the lips. FIX: add a `mouth` hold pose (see cross-cutting item 4).
- [minor] Shot 4/0133: the pedestal reliefs repeat the same frontal draped standing type three times per face. FIX: mix the kinds (Hermes striding, a seated figure) as on the drums.
- [minor] Shot 3: `exomis` appears in `worshipper()` for festival worshippers. It was the labourer's working garment. FIX: limit it to attendants and porters.
- [minor] Shot 3: the crowd's hair reads as balls (cross-cutting item 2), and saturated blue and red mantles dominate (cross-cutting item 5).

## 05 Mausoleum — score 6/10
r1 status: mantle slab: FIXED in the toolkit. Statue poses: PARTLY (greet at −1.9, long hair, veils and elbows are done). Charioteer: PARTLY. Greek helmets: FIXED (crest ridge, L815).
- [major] Shot 4/0132: the `dynast_m` statues (L1077) get no `mantle`, so the Mausolos type stands in a bare chiton. BM 1000 is defined by its enveloping himation. Now that the toolkit wraps correctly, the r1 "remove the board" fix has removed the garment instead. FIX: pass `mantle=DRAPE[(i+2)%6]` for `dynast_m`, and for the non-veiled `dynast_f`.
- [major] Shot 4: every portrait statue stands with feet together, hips level and arms against the body, like a kouros. Late Classical portrait statues have a clear weight leg and a free leg. FIX: in `statue_person`, set `legR.x ≈ +0.1`, `kneeR.x ≈ −0.3` and `legL.x ≈ −0.05`. Tilt the root about 3° in Y, and turn the head 10° toward the free side.
- [minor] Shot 3/0096: the mourners are identical full-length dark tubes with bell-shaped head-shawls, and they read as monastic habits. Greek mourning dress was a dark himation drawn over the head. FIX: give them `cloth2` in a dark colour, with the head-shawl only on some of them.
- [minor] Shot 6/0199: the charioteer is still a featureless ball head at horse-neck height. FIX: add `hair_style='long'` and a fillet, and raise him 0.15 m.
- [minor] Shot 4: the 2–3 frieze panel variants repeat at an obvious regular rhythm. FIX: mirror alternate instances and add 2 more variants.

## 06 Colossus of Rhodes — score 6/10
r1 status: petasos: FIXED (shot 4/0022). Hand: FIXED (shot 5/0072, palm down above the brow and clear of the rays). Biceps, olecranon and heroic-nude anatomy: FIXED. Drapery support: PARTLY.
- [major] Shot 4/0022 (the scale shot, with the only close people): the onlookers' response to the statue is the toolkit `raised` pose, a single arm straight up with a fist, which reads as a modern salute or protest. Pointing or a raised open palm (adoratio) would be right. FIX: use cross-cutting item 1, and keep `raised` only for hailing.
- [minor] Shots 2 and 4/0243: the contrapposto is too faint, so the legs read as parallel posts and the hips as level. Even with the feet close (the notes' engineering choice), a pupil of Lysippos would show a clear hip tilt and a relaxed knee. FIX: pelvis tilt 4–5°, relaxed knee 6–8 cm forward.
- [minor] Shot 4/0243: the rectus abdominis is cut into an even grid of about 8 blocks, a modern bodybuilder look. FIX: 3 tendinous rows with a soft lower belly and a stronger iliac crest.
- [minor] Shot 5: the pouty parted lips and narrow chin make the face read effeminate against the broad Helios heads on Rhodian coins. FIX: widen the jaw 8% and close the lips.
- [minor] Shots 2 and 4: the drapery support is still a straight fluted pipe to the ground. FIX: break the hem, flare the bottom and vary fold depth.

## 07 Lighthouse of Alexandria — score 7/10
r1 status: firewood held on the shoulder and lead ropes to the donkeys: FIXED (shot 4/0243). Exomis with the right shoulder bare: FIXED. Knees: FIXED. Headgear: FIXED.
- [major] Shot 3/0108: at terrace level the corner Tritons read as hooks or question marks. Torso, arms and conch are illegible at `make_triton(..., 1.85)`. FIX: scale them to about 3 m, thicken the torso and give it a head with hair mass, raise both arms clearly to the conch, and coil the tail outward so the silhouette separates.
- [minor] Shot 4: the background figures in the scrub stand scattered at random, facing nowhere and doing nothing. FIX: group them into 2–3 clusters with activity (a fisherman with a basket, two men talking with `greet`).
- [minor] Shot 4: all four keepers share the dark dome hair. FIX: mix `cropped`, `greek_short` and `shaved` (for the Egyptians).

## 08 Walls of Babylon — score 6/10
r1 status: crowd bands 2–4 deep with jitter, yaw and children: FIXED (shot 3/0199), though still PARTLY wall-like in shot 6/0199. `babylonian` dress: FIXED. Spears and shields held: FIXED. Elite fillets and the king's tiara: FIXED (source). Marduk statue: built, but never legible in the stills. Women's head-shawls: FIXED.
- [major] Shots 3, 4 and 6: every spectator wears the elite fringed robe and shawl in strong red, blue or saffron dyes. A whole city then looks like a court. Fringed shawls and strong dyes marked rank; most people wore plain undyed wool or linen tunics and robes. FIX: in `figure()`, add a `commoner` role (plain `robe` or `tunic` in cream, buff or brown, no shawl or fringe) for about 50% of the crowd templates.
- [minor] Shot 6/0199: the crowd still forms an even wall over about 150 m. FIX: increase gap probability and band-depth variance with distance from the gate.
- [minor] The piper holds double pipes in one hand in the `front` pose, at chest height. FIX: a `mouth` pose, with one pipe per hand splayed in a V.
- [minor] The toolkit `helmet` with an added bronze point still reads as a round bowl. Neo-Babylonian and Assyrian infantry helmets are conical. FIX: a `helmet_conical` headgear (a cone from r 0.105·s to 0.02·s, 0.2·s tall).

## Cross-cutting issues (toolkit-level, affect several films)
1. **Gesture vocabulary**: the `raised` pose (one straight arm with a closed mitten) stands in for prayer (03, 04), acclamation (06, 08) and work (01). Add an `orans` pose (both shoulders x ≈ −2.0, elbows −0.6, open flat hands with palms out), a `point` pose, and an open-palm `adoratio` pose. The mitten also needs an `open` variant (a flattened ellipsoid rotated with the palm forward).
2. **`greek_short` hair**: the curls are separate spheres of r 0.024·s, which read as grapes or an afro in close-ups (03 shot 7, 04 shot 3). FIX: r 0.015·s, twice as many curls, centres sunk 0.01·s into the dome, and the hair bump raised to 0.5.
3. **`babylonian` shawl**: it is too narrow (0.2 m band). Wind it as a broad spiral from z 1.35 to 0.75 with 1.5 turns, with the fringe along its lower edge (02, 08).
4. **Holding wind instruments**: no hold pose brings the hand to the mouth (04, 08). FIX: add `_HOLD_ARMS['mouth'] = ((-0.75, -0.15, 0), (-2.0, 0, 0))` so the hand socket lands at about 1.5·s in front of the chin.
5. **Dye saturation**: the crowds in 03, 04, 06 and 08 are mostly saturated red, blue or saffron. Ancient everyday dress was mostly undyed white, cream or brown, with dyed borders or a single dyed mantle for the wealthy. FIX: weight the colour lists about 65% undyed and desaturate the dyes by about 25%.
6. **Leading animals**: 07's Stretch-To lead rope works. Move it into lib as `W.lead(person, animal_head)` and use it for 04's bull and 01's donkey.
7. **Stance**: all static and baked figures and portrait statues stand with their weight even. Add `stance='contrapposto'` to `make_person`/`set_pose` (hip tilt, relaxed knee, head turn) for crowds (some fraction) and for statues (05, 06).
