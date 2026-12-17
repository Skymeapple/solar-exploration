# 08 — Walls of Babylon & Ishtar Gate (c. 575 BCE): scene notes

Scene: `scenes/08_walls_of_babylon.py`. Brief: `research/08_walls_of_babylon.md`.
r2 thumb stills: `/tmp/claude-0/s/435046331946/scratchpad/r08r2/t4/sheet.png` (shots 1,3,5,7), `/tmp/claude-0/s/435046331946/scratchpad/r08r2/t5/sheet.png` (shots 2,3,5,6), `/tmp/claude-0/s/435046331946/scratchpad/r08r2/t3/sheet.png` (shots 4–7). Final-quality frames: `/tmp/claude-0/s/435046331946/scratchpad/r08r2/final/`.

## Key decisions
- **Two frames; gate turned 8° off the grid (r2, director's decision).** The city grid (walls, streets, houses, Etemenanki, Esagila, the river) is true N–S in world coordinates. The gate complex and the walled lion street are authored in gate-local coordinates (passage on x = 0, facing +Y) and parented to `GateRoot`, which is turned `GATE_DEG = 8°` clockwise. `TG()` maps gate-local to world coordinates, and `gate_x()` gives the gate-local x of a world point. Inside the city, the street rejoins the grid just south of the main gate. With the sun at az 105° / el 30° (~08:30, Nisannu), the north facade (az ~8°) is in skylight only. The relief edges, the tower east faces and the west lion wall catch the sun.
- **Lions are on the walled street *north* of (outside) the gate**, per the brief §2/§10 (lions belong to the Processional Way, dragons and aurochs to the gate). The task text said "down the Processional Way between lion reliefs toward the ziggurat". That is not possible here, because the lion stretch lies north of the gate and the ziggurat is south of it. So the hero sequence runs: approach between the lions → gate → through the passage → the street inside the city aimed at Etemenanki 960 m south (shot 6).
- **Walls:** Nemetti-Enlil is 3.7 m thick and 11 m high, with 15 m towers. The military road is 7.2 m. Imgur-Enlil is 6.5 m thick and 14 m high, with 18 m towers. Towers come every 20 m, and the two walls' towers are offset. All walls carry stepped merlons (`W.merlons`, 1.2 m high, 0.92 m pitch). Walls are instanced 20 m bays in mud brick; the river front is baked brick. There is a 50 m moat with a baked-brick quay wall. The outer east-bank wall triangle is only a distant silhouette.
- **Gates:** the forward gate is 30 m wide (towers 14.6 m + merlons ≈ 16 m; central block 12.8 + 1.2 = 14 m). Its arch is 4.5 m wide with a 10 m crown, cut with a boolean. The main gate is 44 m wide and 22.8–24 m high (≈ 25 m with merlons), with a 5 m × 12.5 m arch. A glazed court lies between the two gates. Both gates use deep-blue glazed brick (`#1F4FA0`, roughness 0.15, coat 0.4). The material has 8.8 × 34 cm courses with dark joints, per-brick tone jitter, and turquoise (`#2F6FB0`) patches.
- **Reliefs:** these are skin-modifier quadrupeds (lion, aurochs, mušḫuššu, plus an unflattened horse for the chariot). Each is flattened to ~0.42 depth, then given a flattened crown so it reads as moulded-brick relief. Brick courses run across the animals, which snap to brick courses. Gate registers alternate yellow aurochs and white dragons, all walking toward the passage: about 36 on the forward gate and about 130 on the main gate (≈ 170 visible; the brief says ~150). There are 120 lions on the street walls (60 per side, 2.3 m long), plus 12 in the forecourt. They alternate white with a yellow mane and yellow with a red-orange mane, all striding south toward the gate. Rosette bands (8-petal, white with yellow centres) with white border lines run along the plinth and upper edge. A white archivolt frames the forward arch. The mušḫuššu has a snake head, a single horn, a forked tongue, lion forelegs, raptor hind legs and a curled scorpion tail.
- **Forecourt:** a 30 m-wide forecourt between the gate and the 20 m street lets the full 30 m forward facade stand free. Without it, the street walls hid the outer towers. Its layout is approximate.
- **Doors:** cedar leaves with bronze bands and pivot posts stand open against the passage walls for the festival.
- **City:** a dense grid of courtyard houses (8 templates, 3 plaster tones, roof parapets and roof rooms). The Southern Palace (SW of the gate) has room suites around five open courts. There is a small Ninmah temple. The street inside the city is 20 m wide with limestone slabs (1.05 m, bitumen joints) and red breccia kerbs. **Etemenanki:** 91.5 m base with stages 33/18/6/6/6/6 m, a blue-glazed shrine (total ≈ 90 m), buttresses, a southern triple stair and a temenos wall. **Esagila** is a courtyard temple to the south. There is a bridge on piers over the Euphrates, ~380 m west.
- **Atmosphere:** `W.sky(25°, 97°, 4700 K)` with fog dist 2600 m and warm-grey `#D9CDB4`. The brief's 0.002–0.004 /m haze erased the city entirely in the aerials, so the haze is thinner.
- **Life:** about 6,000 date palms in groves (dense north of the moat and along the river), Phragmites reeds on the river and moat banks, tamarisks, barley plots, pigeons, and egrets over the river. No live lions or aurochs appear.
- **People:** the Akitu procession walks north out of the gate at 0.7 m/s, in this order:
  - soldiers: pointed bronze helmets, 2.5 m spears, round wicker or bronze shields, quivers, knee tunics
  - standard-bearers
  - musicians: frame drums, lyres, double pipes
  - shaven priests in white linen
  - gilded statue of Marduk on a palanquin with a red canopy and blue horned crown, carried by 8 priests
  - the king in a tall white cylindrical tiara, fringe-shawled robe and beard
  - elites in polos caps, then soldiers

  The crowds lining the streets are bearded men in ankle-length robes with shawls and women with headbands, in the brief's dyes. Guards man the battlements. A two-wheeled 6-spoke chariot with two horses (no saddles or stirrups) stands on the military road with patrolling guards. Nothing Greek, Persian or Roman appears.

## Revision round 1 (coordinator feedback)
- **Mušḫuššu rebuilt.** It has:
  - a slender body, a long three-segment neck and a snake head
  - a horn crest, a crest spike, an eye and a forked tongue
  - lion forelegs with paws, and eagle legs with three talons each
  - an upright segmented scorpion tail curling forward to the sting

  It is glazed yellow-white (`#EBDDB0`) with a fine moulded scale pattern (Voronoi bump with slightly darker hollows). Like all reliefs, it has a dark glazed contour line: an inflated, very thin copy sits behind it. Brick courses run across the relief.
- **Aurochs:** yellow-brown (`#C8913C`), with blue-green (`#2C8A86`) horns, hooves, tail tuft and dewlap. Registers alternate with the dragons. **Lions appear only on the Processional Way walls**; I removed the 12 forecourt lions next to the gate.
- **New glaze material (`mat_glaze`):** per-brick colour jitter, a per-brick facet tilt (bump) and dark joints. The tilt breaks the mirror-like smeared reflections. The long street walls use a satin variant (roughness 0.32, coat 0.12), because at grazing angles the glossy coat reflected the opposite wall as a smear. That smear was the "blur" seen in shots 3/4; the fog starts at 150 m and there is no DOF in those shots. The gates keep roughness 0.17 and coat 0.35.
- **Military road (shot 2):** stronger mud-brick course and tone variation with a bump. A bitumen-laid baked-brick plinth (1.8 m) and reed-mat layers every 2.6 m. A packed-earth road surface. A marching patrol, townsfolk with a pack donkey, and resting guards, all casting shadows. Wall heights stay as in the brief: Imgur-Enlil 14 m (towers 18 m) and Nemetti-Enlil 11 m (towers 15 m), so the 7.2 m road is a deep canyon.
- **Shot 6:** removed the camera shake. Per-shot sampling via `Shot.setup` (×3 spp, +0.35 EV). Hidden warm area lights stand in for the bounce from the sunlit paving inside both passages. The cedar leaves are lighter, with seven bronze bands and bronze studs on the passage face.
- **Per-shot `setup`:** raises samples for shots 3/4/5/6 (still thumb resolution) and resets exposure/samples for the other shots.

## r2 changes
- **Frames.** The gate axis is rotated 8° from the city grid (it was a 20° whole-site rotation). The relief and wall glazes share one brick grid (`TexCoord.object = GateRoot`), so the relief joints line up with the wall joints.
- **West bank.** A walled west-bank quarter (x −455 … −1050) now has:
  - the Nemetti and Imgur lines on its north, west and south sides
  - a west moat and a baked-brick river quay on the west bank
  - a house grid
  - the bridge, which now links the two banks

  The south wall crosses the river with a water gap. It is visible in shots 1 and 7.
- **Glaze.**
  - Passage faces use their own material (`glaze_pass`: rough 0.36, coat 0.1, per-brick roughness jitter), so they no longer read as chrome.
  - The PassageBounce lights are now `visible_glossy = False`.
  - A specular-only glint light for the macro exists (`GlazeGlint`) but is OFF: at final quality it made visible halos on the bricks. Shot 5 instead gets +0.4 EV.
  - The reliefs are sunk 1.6 cm, with a thinner outline (1.4 cm) and a lower crown cap.
- **Mušḫuššu.** It has:
  - a single cone horn swept back 30°
  - a closed snout and a forked tongue
  - lion forelegs and separate yellow-glazed three-toed talons
  - a tail rising straight up to a small hook and barb
- **Main gate.** There are eight registers up to ~16 m, a rosette band at 17.6 m, then two top registers at 19.2 and 21.15 m. The rows are no longer cut at mid-height by the forward gate's silhouette.
- **People (new toolkit).**
  - Crowds wear the `babylonian` fringed robe and shawl, with curled hair and square beards. Women wear head-shawls. Elites wear fillets (no polos).
  - The king wears `babylonian_king` with a gold staff.
  - Priests are shaven and in white.
  - Soldiers wear helmets with a bronze point. They grip a spear with `hold()` and carry a round dish shield (shallow lathe dish, never a sphere), slung on the forearm with the boss outward.
  - Musicians hold a frame drum, a lyre or double pipes. Standard-bearers carry poles.
  - The palanquin bearers have shoulder poses.
  - Marduk is a gilded statue in a deep-blue robe with 30 gold rosettes. He wears a horned tiara of stacked horn rings and holds the rod and ring.
  - Crowds use 12 baked templates (including raised-arm, greeting and pointing poses) in irregular bands 2–4 deep (`crowd_band`): ±0.4 m jitter, ±40° yaw, clumps and gaps, and ~12 % children at 0.55–0.65 scale.
  - The procession head starts at y = 95. Two toolkit donkeys (panniers and sacks) walk with `walk_quadruped` and are led along the military road.
- **Nature.**
  - Date palms use `season='flower'` (spathes) with offshoots. They are planted in rows 7–7.5 m apart, with a pomegranate (red bloom) and flowering-tamarisk understorey.
  - ~70 green barley and ripening plots lie between the moat and the groves, and are excluded from the palm scatter. The banks are green.
  - Reeds line the moats on both banks.
  - Birds: an egret skein crosses the shot-2 crane, doves circle over the gate, egrets fly along the river, and ibis fly over the west bank.
- **Fog** is set per shot. The aerials (1 and 7) use dist 6000 m / maxf 0.65 / start 200 m; the ground shots use 4200 / 0.6 / 150.
- **Shots** are re-cut to 7/9/9/10/7/9/9 s. The closing shot is a rising crane over the procession and gate that reveals the city, not a pull-back. Lens and target fixes follow the cinema review (see the shot list).

## r3 changes (second pass)
- **Moulded-brick reliefs (`moulded_relief`).** The gate aurochs and mušḫuššu are no longer flattened skin-modifier bodies. Each is built as a height-field relief:
  - **Profile.** Every limb and body segment is a rounded "pillow" with a steep bevelled edge and a domed crown, raised up to about 10 cm. Shoulder and haunch have their own bulges, and a belly line and mouth line are pressed in.
  - **Layering.** The near legs, horn and crest lie on top of the body. The far legs sit lower, at 70 % height.
  - **Brick bond.** The relief is cut into individual moulded bricks: the grid lines fall on the wall's joints, so the grooves (6.5 mm deep, with 4 mm bevels) continue the wall courses. Instances snap to an even course and a vertical joint (`relief(..., snap=True)`).
  - **Glaze shader.** It now picks the along-face coordinate from the true normal, and snaps the across-face coordinate to 0.5 m, so the shader joints on relief and wall coincide exactly.
  - **Contour and glaze runs.** The dark contour glaze line comes from an interpolated `line` attribute, so it is smooth, not stair-stepped, and thinner on the horn and toes. An `edge` attribute drives tiny glaze runs at the edges.
  - **Mušḫuššu proportions** follow the Ishtar Gate panels: a long, low, slender horizontal body; a neck rising about 36° and about one body-depth long; a snake head with a closed mouth and forked tongue; a straight horn with a curled tip and a curled crest behind the head; striding feline forelegs and eagle hind legs with yellow-ochre talons; and a scorpion tail rising and curving forward to a sting.
  - **Colours.** The dragon body is cream glaze (`#EFE3C0`) with scales, and the horn, tongue and talons are yellow-ochre. The aurochs are yellow-brown with blue-green horns, hooves, tail tuft and dewlap hair.
- **13 registers on the main gate and 8 on the forward gate,** at a 1.45 m pitch, alternating aurochs and dragons. The gap at about 18.5 m sits where the forward gate's silhouette crosses the main gate in the reveal. A rosette band runs at 20.6 m.
- **Warm paving bounce.** A large, low, warm (3900 K) area light at ground level in front of the forward gate stands in for light reflected from the sunlit forecourt paving. It is hidden from the camera and from glossy rays. The north facade no longer reads cool grey.
- **Shot 5 redesigned.** It opens at 50 mm on the whole animal, with all four feet in frame, then slides along the body and pushes in to 70 mm, ending with the head and horn on the right third, at f/4. The whole dragon fills about 45–50 % of the frame width, not 60 %, because the 2.39:1 frame is only ~1.6 m tall at that distance. A framing that also showed the blue-green hooves of the aurochs above (0.4 m higher) cut off the dragon's talons, so I chose the whole dragon; the aurochs sliver did not make it in.
- **Shot 2** opens 0.7 EV brighter, ramping back to +0.05 EV by frame 150 as the crane rises into the sun.

## r4 changes (round-3 reviews)
- **Mušḫuššu rebuilt again (`DRAGON_SPEC`):**
  - Body radii are 0.13–0.145, and the relief cap is 12.5 cm.
  - A long, slender serpent neck (0.10 → 0.066) rises in an S at about 45° over about 0.3 body-length, so the snake head is carried about 0.3 m above the back line. Two curls sit behind the head; the horn is straight with a curled tip.
  - Feline forelegs are thicker (0.10 → 0.058) and end in lion paws: an elongated pad with toe creases and pad bumps.
  - The eagle hind legs have heavy thighs and a 0.05 shank, with yellow-ochre talons.
  - The tail rises and curves forward to a scorpion sting.
  - Scale rows are moulded into the height field (`_tex_scales`, 3 × 2.4 cm tiles, 4.5 mm high) on the body, neck, head and tail. They are geometry, not a shader bump; the dragon template uses a finer 6 × 5 mm grid so the scales resolve.
  - Leg contour lines stop where a leg enters the body, so there are no "bubbles" at the shoulder.
- **Processional Way lions** are now moulded glazed-brick reliefs, built with the same `moulded_relief` helper as the gate animals (`LION_SPEC`, cap 10 cm):
  - mane in moulded locks, open jaw and tail tuft
  - two colourways: white body with a yellow mane, and yellow body with a red mane
  - brick joints that continue the street-wall bond (`relief(..., snap=True)` on the ±X faces)
- **Glaze clearcoat.** All gate, relief and rosette glazes have a coat of 0.5 (street walls 0.35; the passages keep their satin 0.1) at coat roughness 0.08. The bump that tilts each brick facet now also drives the coat normal, so sunlit glaze breaks into many small highlights.
- **Commoners.** A new `commoner` / `commoner_w` role wears a plain robe or tunic in undyed wool or linen (cream, buff, brown), with no fringed shawl; women wear an undyed head-shawl. These make up 10 of the 16 crowd templates. Fringed, dyed dress is kept for the better-off and the elite.
- **City-street crowd** thins with distance from the gate (rising gap probability, shallower bands).
- **Pipers** hold one pipe in each hand, splayed in a V up to the mouth. **Soldiers** wear conical bronze helmets (r 0.105 → 0.02, 0.2 tall).
- **Etemenanki and its peribolos** moved 25 m west of the street axis, so in shot 6 the tower sits right of the vanishing point instead of dead centre. I tried 70 m, as the review suggests, but the tower then disappeared behind the Southern Palace's street wall in shot 6, so the street still enters the enclosure's north gate rather than running fully along its east side. Esagila moved south of the peribolos.
- **Paving** is darker (#CFC4B0 / #BFB299) with stronger wear variation.
- **Grove floor.** Each date-palm template carries a dark green-brown grove-floor disc (r 3.7 m), so the gardens read as continuous cover from the air.
- **Ground cover.** Grass and herb tufts grow along the foot of both walls on the military road.
- **Shots:**
  - Shot 1: 20 mm, pitched up about 17°, so the horizon sits below the top edge with a band of sky.
  - Shot 2: opens at +0.9 EV, easing back. The egret skein flies at 11 m/s within about 40 m of the crane.
  - Shot 4: ends with the target at z 13.5.
  - Shot 5: ends on the raised head.
  - Shot 7: ends at gate-local (16, 95, 45), aimed at (−300, −700, 0), with the whole gate in the lower third. The Euphrates still does not enter the frame at the preview check: the west-bank city fills the left edge.
- **Animation ranges.** Every animated element (walkers, palanquin, donkeys, flocks, exposure ramp) is keyed from frame 1 in shot-local time and lasts at least as long as the longest shot (10 s).
- **Not done here (outside the scene file):** the audio notes (cut sync, climax curve, crowd level in `closing_crane`, cue kettle) concern `audio/score.py`, which this builder must not edit.

## r5 animal pass (gate animals after the Pergamon reliefs)
This pass supersedes the earlier notes on the relief contour line, the 6.5 mm joint grooves and the r4 `DRAGON_SPEC` / `BULL_SPEC` anatomy.
- **No black outline.** The dark glazed contour line is gone from every relief (dragons, aurochs, lions). The silhouette is now the modelled edge itself: `_pillow` uses a parabolic shoulder with a finite slope and a 1–1.2 cm bevel (`ew`), so the edge is a rounded swell that casts a soft shadow onto the wall. The `line` attribute now only marks the dark pupil of each eye.
- **Thin mid-tone joints.** The relief glazes draw 3 mm joints (`jw=0.003`, shallow shader groove `jdepth=0.06`) in the same mortar colour as the wall (`MORTAR = #6E6A62`; the blue glazed walls now use it too, still at 11 mm). The geometric joint groove in the height field is removed.
- **One glaze per relief, smooth colour boundaries.** Each relief mesh uses a single material. The detail colour (ochre on the mušḫuššu, blue-green on the aurochs, mane colour on the lions) comes from an interpolated `det` attribute through a smoothstep, so horn, curls, tongue, talons, hooves and hair have smooth edges instead of grid-cell stair-steps. Outside the footprint each vertex takes the label of the nearest group, so there are no cream halos around thin ochre parts.
- **Scales.** `_tex_scales` now builds overlapping rows like roof tiles: each row's rounded lower edge laps over the row below. The mušḫuššu body, neck, head and tail carry 4 × 3.2 cm scales, 8 mm high; the raptor legs carry 2 × 1.6 cm scales. A `scl` attribute (1 at the scale rims) drives an ochre rim glaze (`scale_col=#C8922E`), so the scale rows read as a cream/ochre pattern at preview size.
- **Mušḫuššu anatomy (`DRAGON_SPEC`, sc 0.9, cap 11 cm, 4.5 × 4.2 mm grid):**
  - Lean, muscular body: haunch r 0.15, tucked loins r 0.115, deep chest r 0.165, shoulder r 0.16 (depth about 0.37 of body length), with shoulder, haunch and chest swells.
  - The neck tapers from 0.12 to 0.062 in a smooth S to a flat serpent head held level, closed mouth with a mouth crease, and a forked ochre tongue.
  - One straight ochre horn rises from the crown and curls forward at the tip; two ochre spiral curls sit behind the head.
  - Feline forelegs: upper arm, forearm muscle and elbow swells, slim wrist crease, paw with three toe pads and creases.
  - Raptor hind legs: muscled thigh, knee, hock, scaled shank, spread ochre talons (three forward with hooked claws, one hind toe).
  - The tail is thick at the rump and tapers in an S to an upturned ochre sting.
  - Legs grow out of the body: a leg's own swell fades to 22 % toward its top, so there are no balls at shoulder or haunch.
- **Aurochs (`BULL_SPEC`, sc 0.95, cap 11 cm):** a striding body in yellow-brown glaze (`#C9A35A`), with shoulder hump, brisket, dewlap, haunch and neck swells, and a lowered head with jaw crease, ear and eye. A blue-green horn curves forward. Blue-green wavy hair locks hang from the dewlap and belly, curled locks run along the nape and hump, and there is a blue-green tail tuft and hooves.
- **Shot 5** subject points follow the new head height (head at z0 + 1.10, body mid at z0 + 0.70).

## Round-4 changes (r3 reviews)
This round's mušḫuššu entry supersedes the anatomy listed in "r5 animal pass" above; that section's material and joint notes still hold.
- **Mušḫuššu (`DRAGON_SPEC`, history/structure/nature majors):**
  - Legs shortened by about 20 %, so the legs are about 1.2× the chest depth.
  - Torso radii +15 % (haunch 0.175, loins 0.135, chest 0.19, shoulder 0.185) with a belly curve; the neck base is 0.14.
  - Feline forelegs: 0.13 at the shoulder, a 0.10 forearm swell with a forearm-muscle bump, 0.042 at the wrist (thinner than the reviewer's 0.06, so the taper actually reads), and the forearm angled about 9° back. Each `_forepaw` is a flat-bottomed oval pad set forward of the wrist, with three toe lobes, creases between them and three ochre claw tips standing 1.5 cm proud.
  - `_talons` hind feet: three long, fanned forward toes ending in hooked claws that curl down and back, plus a hind toe raised about 2.5 cm off the ground.
  - The head is 1.4× longer: a flat snake head with a closed mouth line. The tongue is about 4 cm with a 1.5 cm fork, and only the tongue is ochre.
  - The horn sweeps back about 30° from vertical, its tip curling forward. The tail is held lower, rising at about 35°, with the sting curling forward.
  - Shot 5's subject points follow the new head position (z0 + 1.03).
- **Irrigated hinterland (nature major):**
  - `add_irrigation` paints the ground shader out to 3 km from the walls: 40 × 300 m strips (about 50 % green barley around `#7E8A4A`, about 30 % fallow around `#A89A72`, the rest bare alluvium), plus 9 m dark canals every 600 m (N–S) and 800 m (E–W). The city, the river and the gate approach are left unpainted.
  - About 22k far date palms stand in 150 m blocks of three rows each side along the canals, more than 800 m from the gate. `far_palm` is a local far-LOD stand-in, because `make_palm` has no `far_lod`: a thin trunk, a lumpy flattened crown and a grove-floor disc. The palms are placed by vertex instancing, so the build stays fast.
  - The fog is unchanged; I did not add the "20 % fog lift only beyond 3 km".
- **Moat reeds:** a continuous strip of green reed (`#6C7A3A`, `make_reeds` n 120, 1500 clumps) at the moat waterline.
- **Flock:** `make_flock` places 14 sheep, 5 goats and a herder in a tunic on the berm outside the outer wall, east of the gate. They are at most a few pixels in any shot.
- **Egret skein:** passes about 20 m ahead of the shot-2 crane at frames 150–199, over the outer wall right of the gate (visible in `shot02/0199`).
- **Chariot road on the wall:** the chariot and its team stand on the top of the outer (Nemetti-Enlil) wall, between two towers. The wall top carries a beaten-earth road deck in the tower gaps (x 29–189 m). The patrol, donkeys and guards stay on the ground road between the walls. The chariot is small, at the lower right of `shot02/0199`.
- **Cedar doors:** each leaf is swung about 8° off the passage wall about its hinge (it stood within 3 cm of the wall).
- **Glaze:**
  - The street walls (`glaze_wall`) use coat 0.25 and roughness 0.4, so shot 3 reads deeper lapis.
  - Relief glazes use coat 0.6 at coat roughness 0.03.
  - **Sun glint:** shot 4 now opens under the east tower, looking up at the sunlit east flank of the west tower. That puts the sun's mirror direction (due east, 30° down) into the lens, so the per-brick facet tilt makes the bricks flash (`shot04/0020`: 0.6 % of pixels > 250). The glint fades as the camera pulls back onto the axis.
  - On the north facade itself a glint is geometrically impossible: with the sun at azimuth 105°, the facade gets no sun.
- **People:**
  - The three `'raised'` crowd roles now use the toolkit's `adore_bab` (hand at the face, open palm).
  - Walkers swing their arms 16–17° (they were 3–10°).
  - Hair is `#2E2018` and skin tones are about 0.1 lighter.
  - The left bank of the city street doubles its gap probability beyond 60 m and is only 1–2 deep there.
  - Not done: raising the beard top to the mouth corner (beard geometry is toolkit-level).
- **Shots (names and durations unchanged, total 60 s):**
  - Shot 1 is a 20° lateral arc around the city while descending 430 → 330 m.
  - Shot 3 dollies 22 m along the frieze at 2.4 m eye level, aimed slightly down at the lions. The reviewer's 1.2 m camera let the crowd hide the lions (checked in a still), so I did not use it.
  - Shot 4: the glint opening, then a pull-back onto the axis, ending on a target at z 11.
  - Shot 6 widens 35 → 28 mm as it leaves the passage.
  - Shot 7 ends at G(48, 138, 55), pitched 10.5° down: the whole gate is on the right third and Etemenanki on the left. The reviewer's G(40, 140, 55) put the subjects only 20° apart and cut the gate. `SUBJECTS` declares ForwardGate and Etemenanki0 for this shot.
  - `motion_check` (final): no STATIC or CROP flags. Median motion for shots 1–7 is 13.2 / 5.3 / 11.8 / 66.1 / 8.7 / 4.6 / 11.3 % (shot 6 also zooms 0.80×), and shot 7 subject crop is 0 / 0 / 0 %.

## Shot list (60 s @ 24 fps)
| # | Name | Time | Lens | Move |
|---|------|------|------|------|
| 1 | aerial | 0–7 s | 20 mm | A 20° lateral arc around the city while descending 430 → 330 m. Shows the double circuit, moat, lion street, Etemenanki, the Euphrates and the irrigated strips, canals and palm blocks beyond the walls, with a band of sky. |
| 2 | military_road | 7–16 s | 35 mm | Dolly and crane between the walls with a patrol and donkeys. The chariot stands on the outer wall's top road. An egret skein crosses about 20 m ahead as the crane clears the merlons. |
| 3 | lions | 16–25 s | 55 mm | A 22 m dolly at 2.4 m eye level along the west lion frieze (sunlit), with crowds in front and the procession passing. The gate is off-frame. |
| 4 | gate_reveal | 25–35 s | 28 mm | Opens under the east tower on the glinting east flank of the west tower, then pulls back and swings onto the axis to the full facade (target at z 11). |
| 5 | glaze_macro | 35–42 s | 50→70 mm, f/4 | Starts on the whole moulded mušḫuššu. Slides along the body to end on the head and horn on the right third, lit by sky and warm paving bounce. |
| 6 | through_arch | 42–51 s | 35→28 mm | Through both passages past the open cedar doors, into the street with Etemenanki on axis. |
| 7 | closing_crane | 51–60 s | 28 mm | Starts low behind the procession and pulls back and up to 55 m north-east of the gate. Ends with the gate's whole north face on the right third and Etemenanki on the left third. |

## Known weaknesses
- **North facade in skylight:** with the gate only 8° off north, the facade gets no direct morning sun. Shot 5 therefore shows soft sky sheen, not sun glints; the glint light was disabled because it made halos.
- **Street geometry at the gate:** the gate-frame paving meets the grid-aligned city street at a small angle just south of the main gate. The Southern Palace's NE corner tucks into the main gate's west tower.
- **Glaze reads lighter at grazing angles:** the glazed walls still read lighter and more cyan there because of the sky reflection. The street walls use a satin glaze (roughness 0.32), which is rougher than the brief's 0.12–0.2, to avoid smeared reflections.
- **Passage fill is cheated:** the fill inside the gate passages comes from hidden area lights standing in for bounce light.
- **Relief animals:** all gate animals and the 120 lions are moulded height-field reliefs. The lion manes use a regular lock pattern rather than individually sculpted curls, and the lions did not get the anatomy rework of this pass (only the outline and joint changes). Very thin parts (tongue, claw tips) are still only a few grid cells wide, so their edges are slightly faceted in close-ups.
- **Gate plan is simplified:** the passages are straight barrel-vaulted cuts, without the real gate chambers, and the forward gate's flanking towers are plain blocks. The forecourt layout and the street walls' outer towers are conjectural.
- **Figures:** onlookers are static baked instances; the variety comes from 16 templates. Instruments and standards are rough props.
- **Some animation is static:** the chariot horses do not move (they are parked). The chariot is a hand-built prop; the toolkit has no horse or chariot rig.
- **City detail is coarse:** houses are grid-placed boxes, and the Southern Palace is schematic. The Hanging Gardens are deliberately omitted. The outer wall is only a silhouette.
- **Build time:** ~12–13 min on the busy shared machine (round-4 preview check), with peak RAM 3.4 GB. The main costs are ~15k palm instances, ~1.4k understorey trees and ~100 rigged figures.
- **Toolkit:** I hit no toolkit bugs. Instances use negative X scale to mirror relief walking direction, which Cycles renders correctly.
