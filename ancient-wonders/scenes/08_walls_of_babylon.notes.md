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

## Round-5 changes (r4 reviews)
This round's mušḫuššu entry supersedes the anatomy in "r5 animal pass" and "Round-4 changes"; the material and joint notes there still hold. Verification stills: `/tmp/claude-0/s/435046331946/scratchpad/r5_08/` (`dr/` relief harness, `p1/` preview of all shots, `f1/` final-quality shots 3/5/6, `p2/` preview of shots 3–5 after the last tweaks).
- **Mušḫuššu rebuilt from the Pergamon panels (`DRAGON_SPEC`; nature/structure majors, history minor).** I iterated it in a relief-only harness (`r5_08/dragon.py`, ~40 s a render) before putting it back in the scene.
  - Body: a deep chest (r 0.19) narrowing through the barrel to tucked loins (r 0.10) and a smaller haunch (0.125). The back sags slightly behind the shoulder, and the haunch rises again.
  - Neck: a serpent neck that leaves the chest broad (0.13) and rises steeply in a shallow S with little taper (0.08 under the head). The head is carried about 0.45 body-lengths above the back.
  - Head: a long, flat serpent head (0.38 long, 0.16 deep at the skull), held level, with a blunt rounded snout (no taper to a point). A jaw groove (1.4 cm deep) and a dark incised mouth line run from the snout to below the eye. The mouth line is a new `lines` entry in the relief spec that uses the pupil's dark `line` attribute. The tongue is a thin forked ochre tongue (r 5–7 mm, 0.2 of the head length).
  - Horn: one long, straight horn from the back of the skull, swept back about 60° from vertical, with its tip curling up and forward. It is cream, not ochre.
  - Crest: four spiral locks (`_spiral`) sit on the back contour of the upper neck, shrinking downward, in the cream glaze.
  - Stride: on each side the near and far legs form an inverted V. The near foreleg is advanced (its paw sits ~0.12 body-lengths ahead of the far one, which stands under the shoulder), and the far hind leg is set back ~0.1 body-lengths behind the near one. The far legs are at 0.68 relief height and overlap the near legs at the shoulder and haunch.
  - Forelegs: feline, with a heavy upper arm angled back to a marked elbow point and a forearm angled forward to a slim wrist. The paw is broad (pad r 0.06, about 1.5× the wrist width) with three toe lobes and ochre claw tips.
  - Hind legs: eagle legs with a muscled thigh, knee, hock and scaled tarsus. `_talons` now returns cream, scaled toes plus long hooked ochre claws (about 30 % longer) that curl down over the ground line, and a raised hind toe. Ochre is used only on the tongue and the claws.
  - Tail: rises from the rump and curls forward at the top into the sting.
- **Thin-tongue "duck bill" (cause found).** Every gate relief stood 2 cm proud of its wall face (towers at y 6.5 with the reliefs at 6.52; central block 4.0/4.02; main gate −7.5/−7.48 and −9.0/−8.98). That exposed the sloping skirt of the height field, and the skirt carries the nearest group's label. Around the 1 cm tongue this produced an ochre blob about 3.5 cm wide. The reliefs now sit on the wall faces (relief y = wall face, sunk 1.6 cm as designed). In `f1/shot05/0151` the tongue reads as a thin fork. The Processional Way lions got the same fix (see below).
- **Shot 5 framing:** the subject points follow the new anatomy (head at z0 + 1.16, mid z0 + 0.74). A hidden proxy box `MushhushshuHead` around the head, horn and crest is the shot's `SUBJECTS` entry for `motion_check`.
- **Etemenanki (history cross-cutting, coordinator):** the scene's own stage boxes, buttresses, wedge stairs and shrine are replaced by the shared `W.etemenanki(origin=ZIG, mats={'lower': baked, 'upper': mud, 'stair': baked, 'shrine': glaze}, buttresses='base', merlon_sides='N', collection=arch)`. It has the correct triple stair with lateral flights along the south face, built of 0.5 m step slabs. The stages are still named `Etemenanki0..5` (shot-7 `SUBJECTS`).
- **Soldiers (people major and minor):**
  - `make_person(..., headgear='helmet', helmet_style='conical')`. This gives the toolkit's ogival bronze helmet on the hair (base 1.60·s, r 0.118·s, brow rim), with the hair trimmed to its nape curls. The scene's own `_helm` cone is removed. It is checked in `dr/sol1.png` (front and back) and visible in `p1/shot06/0018`.
  - New `quiver()`: a leather quiver (#6A4A2E) tilted 20° across the back, with its top over the right shoulder, a darker rim and base band, six arrow ends with two fletching vanes each standing about 0.1 m proud, and a strap from the right shoulder across the chest to the left hip. Everything is parented to the toolkit waist pivot.
- **Shields (coordinator follow-up):** the dish shield used to hang from the hand of a hanging arm ('carry'), 7 cm out from the side. In the scene it read as a disc floating beside each soldier (seen in `f1/shot03/0194`, and in the harness at `dr/sol1.png`). It is now held on the left forearm in the toolkit's 'front' pose. It is parented to the hand socket with the grip in the hand, and the boss is turned outward about 30° from the side toward the front. Checked from the front, the back and the side in `dr/sol2.png`, and in the scene in `f2/`.
- **Lion reliefs flush (coordinator follow-up):** the Processional Way lions also stood 2 cm proud of the glazed street wall (x ±9.98 against the face at ±10.0). They now sit on the face, like the gate reliefs.
- **Moat reeds (nature minor):** the r4 clumps stood in about 1 m of water at the foot of the quay, so only their tips showed (the "grey twigs"). They now root at the waterline (`WATER_Z − 0.3`) on a silted margin in front of the quay and on the shallow outer bank (1800 clumps). In `p1/shot07/0108` they show as green reed beds along the moat edge.
- **Egrets (nature minor):** the egret flocks get their own plain plumage glaze, `EgretPlumage` #F2F0EA (no noise texture). NOT fixed: one bird in `p1/shot02/0199` still shows a brownish, blotchy far wing. It is the underside of a single-sided wing in shadow at 12 spp, not a material bleed, and it is about 25 px.
- **Glaze, shot 3 (light minor):** coat 0.1 and specular 0.3 alone moved the sunlit wall by only 1–3 levels (97/139/192 at preview). Shot 3's setup therefore also darkens the street-wall glaze's two brick tones to #143A8A / #1A4594 for this shot only. All values return to #1F4FA0 / #2A63AE, specular 0.5 and coat 0.25 in every other shot. Measured at final quality: the top band of the wall is 67/110/173 (`f1/shot03/0022`) and 67/110/171 (`0194`), against the target of about 55/95/175 (r4: 96/136/189).
- **Shot 6 exposure (light minor):** −0.2 EV ramped over frames 156–216. The mean luma at frame 194 (final) is 173 (r4: 183 at 199).
- **Shots (cinema minors; names and durations unchanged, total 60 s):**
  - Shot 1: the look-at target is held at (−85, −312, 92) for the whole arc. The gate now crosses from the left-centre to the right of frame, and the city visibly turns (`p1/shot01`).
  - Shot 3: 50 mm, 1.5 m further off the frieze, panned about 7° toward the wall and aimed 1.1 m (start) and 1.6 m (end) lower. The rosette band sits at about 15–20 % from the top (`f1/shot03`).
  - Shot 4: the end camera is 5 m further back at 26 mm (was 28) and aims at z 11.3. The crenellations have about 9 % headroom (`p1/shot04/0221`).
  - Opening (cinema cross-cutting): I tested a low approach over the palm groves toward the walls as an alternative shot 1 (`p1/shot08`). Its first half runs among close palm trunks, where the toolkit trunks read as faceted zigzags over bare ground with dark grove discs. It would also drop the only view of the double circuit, the Euphrates and the irrigated hinterland, so I kept the aerial and fixed its arc instead.
- **`motion_check` (final scene):** move % for shots 1–7 is 13.6 / 5.2 / 7.6 / 65.9 / 8.3 / 4.6 / 11.4. Shot 6 also zooms 0.80×; shot 5 zooms 1.40× with subj 39.6 %. There are no STATIC or HEAD flags. One CROP remains, on shot 4 (`ForwardGate` 100 % / 33 % / 0 % outside). This is the designed reveal: the shot opens under the east tower on the glinting flank, and the gate block enters during the pull-back. At the end it is wholly in frame, with about 9 % headroom above the crenellations (`p2/shot04/0240`). The shot-5 HEAD flag from the first check was cleared by aiming the start 4 cm higher (horn-tip headroom about 7 % at `p2/shot05/0084`).
- **Final-frame timing:** shot 5 (the heaviest shot: 2× spp, DOF) took 193 s for frame 151 at final quality. Shots 3 and 6 took 171 s and 131 s for their second frames. All three ran with load average 8–10 on the 4-core machine (other builders rendering), so the timings are about 2–2.5× what an idle machine would give. Peak RSS during the render was 3.5 GB. The build takes 12–12.5 min.
- **Not done (not mine):** the audio items (`audio/`); the shot-6 caption in `post/text.json`, which repeats the Herodotus quote. Proposed replacement: "Excavated by Koldewey, 1899–1917; the gate's front now stands in Berlin's Pergamon Museum."

## Round-6 changes (r5 reviews)
Verification output: `/tmp/claude-0/s/435046331946/scratchpad/r6_08/` — `rel/` relief harness (`relief.py`: mušḫuššu and aurochs on a wall, full / head / 40 m "gate distance" views), `p1/` preview stills plus the motion_check run (`p1.log`), `f1/`, `f2/`, `f3/` final-quality frames (`f2.log` holds the timings), `base_final/` the r5 scene at final quality (timing baseline). Driver: `drv.py` (one build, then a list of shot:frame jobs; `N:f:old:spp` renders a frame with the r5 settings: no culling, the given spp).

### Final-frame time and build time (coordinator priority 1)
- **Per-shot `final_spp`** (`setup_for(..., final_spp=)`, final quality only; preview and thumb keep `spp_mul`): shot 3 lions 28 (was 70), shot 4 gate_reveal 24 (70), shot 5 glaze_macro 24 (56), shot 6 through_arch 28 (84), shot 7 closing_crane 28 (42); shots 1 and 2 keep 28. Same-process A/B at the same load (`f2/shot04_old` vs `f2/shot04`, `f2/shot03_old` vs `f2/shot03`): MAD 2.3/255 for both, means within 0.3, high-frequency noise unchanged, no visible difference in 2x crops (`rel/ab4.png`, `rel/ab3.png`). OIDN carries the glaze and paving at these counts.
- **Off-camera culling** (`cull()`, `CULL` dict; shots 3–6): static meshes of Vegetation, Houses, People (baked crowd instances) and Architecture are sorted once into 80 m grid-cell child collections (31.6k objects in 3.1k cells); per shot every cell whose bounding sphere stays outside the camera frustum (widened 10–15°) along the whole move and is more than 60–80 m from the camera path gets `hide_render` (2.07k of 3.1k cells hidden for shot 5, 2.40k shot 3, 1.51k shot 4, 1.80k shot 6). Nearer cells stay for shadows and glossy reflections; shot-3 preview frame 199 is unchanged by it (mean 76.0 vs 76.1, floor 79.2 vs 79.0, wall 102.6 vs 102.6). Cells rather than objects because toggling `Object.hide_render` costs ~1 ms per object in a scene this size (the first per-object version spent ~6 min per shot setup).
- **Measured, one final frame each** (1280x536, first frame of a shot, so the BVH build is included; load average in brackets, other builders' renders on the 4-core box):

  | shot / frame | r5 settings | r6 |
  |---|---|---|
  | 5 glaze_macro / 151 | 200 s (load 7.9, `base_final`) | 78 s (3.2) |
  | 3 lions / 22 | 234 s (5.9); 169 s in the same process as r6 (4.2) | 82 s (3.3) |
  | 3 lions / 199 | – | 90 s (3.4) |
  | 4 gate_reveal / 221 | – | 90 s (2.9, `f3.log`) |
  | 6 through_arch / 18 | – | 92 s (3.2, `f3.log`) — heaviest r6 frame |
  | 4 gate_reveal / 120 | 226 s (7.0); 128 s same process (3.8) | 73 s (3.2) |
  | 6 through_arch / 194 | 218 s (7.4) | 66 s (3.3) |
  | 7 closing_crane / 108 | – | 68 s (3.1) |
  | 2 military_road / 18 | – | 86 s (2.8) |
  | 2 military_road / 199 | – | 74 s (2.4) |

  Peak RSS 4.07 GB. At the r5 load (8–10) expect roughly 1.5–2x these.
- **Build time 943 s → 288–292 s** (r5 scene 15.7 min at load 6–8 in `base_final.log`; r6 4.8 min at load 1–2 in `f2.log` / `f3.log`; the intermediate run with only the first fix took 487 s at load 3–7). py-spy showed the people section (~12 min of the r5 build) spending its time in depsgraph evaluations (`apply_modifiers`, `hold()`'s `view_layer.update`) and in `bpy.data.objects.remove` inside `join`/`bake_person`, all of which scale with the ~30k vegetation and house objects already present. Fixes, scene-only: (1) the people section now runs BEFORE the vegetation, with its own random stream (`random.Random(808)`) so the vegetation keeps its r5 placement; (2) while figures are built the Vegetation/Houses layer collections are excluded from the view layer, and while vegetation templates are built Houses/People are excluded. The result is unchanged (the exclusion is undone before the shots). Section timings print as `BUILD08 …`.

### Nature / structure / history: glazed-brick animals
- **Mušḫuššu (`DRAGON_SPEC`, nature major + structure minors + history minor):**
  - Forelegs: upper arm angled back ~24° to an elbow with a protruding elbow-point stub and an elbow fold under the chest; muscled forearm angled forward ~12–20° to a slim wrist (r 0.033–0.035). The near and far forelegs now form an inverted V (far wrist 0.26 body-lengths behind the near one); r5 had two parallel columns.
  - Paws (`_forepaw`): pad r 0.065 vs wrist r 0.036 (1.8x), three toe pads fanning forward on the ground line with creases and three ochre claws. Hind feet keep the raptor talons.
  - Chest depth x1.32 (keel lowered from z 0.455 to 0.37 with the back line kept), belly line rising to tucked loins.
  - Neck: shorter and pitched forward ~20° (`_NECK`), 1.15–1.3x thicker toward the chest; the head (and horn, tongue, eye, mouth line, jaw groove: `_hd()`) moved 0.06 forward and 0.17 down. The head now sits ~0.29 above the withers (≈0.26 body-lengths; r5 ≈0.45).
  - Tail: carried lower (top ≈ head height) and ends in a scorpion sting: a cream bulb (r 0.03) and a hooked ochre barb (5 segments, 0.017 → 0.004) curling down (`rel/c_dfull.png`, `f2/shot05/0151`).
  - Horn and crest locks in the ochre detail glaze (Pergamon panels), horn ~1.8x wider than r5. At gate scale the horn now shows as an ochre stroke (`f1/shot04/0120`, `p1/shot04/0221`).
- **Aurochs (`BULL_SPEC`, nature major):** head carried level (poll at the back line, face sloping ~35°, a longer, narrower muzzle with mouth and jaw creases); neck and shoulder 1.3x deeper; one horn in profile rising from the poll and curving forward, 1.6x longer and thicker; horn, hooves and hair locks in brighter `#3FA08A`/`#46A893` (detail colour of `r_bull`); legs 15 % shorter and 20 % thicker via `_bull_xf()` (z below 0.6 scaled 0.85, body lowered 0.09, leg radii x1.2); the tail tuft hangs to the hock. At 40 m (`rel/a_farz.png`) and in shot 4 the bulls read as horned bovines, not hyenas.

### People
- **Quiver over the right shoulder (people minor, coordinator):** the toolkit figure's right side is −X (front = −Y; the 'L' limbs sit at x < 0, which is why the spear in 'L' is in the right hand). r5 put the quiver top at +X, the left shoulder. It is now mirrored (x −0.035·s, tilt −20° about Y). The strap stays from the right shoulder across the chest to the left hip, which is the side that ties a quiver hung top-right / foot-left (the reviewer's "strap to the left shoulder" would cross the quiver instead). Checked from behind in `p1/shot06/0018` (quiver top over the screen-right = the figure's right shoulder).
- **Nape ring (people minor):** `_open_nape()` drops the lower row of the toolkit's nape curls under the conical helmet and shrinks the upper-row curls to 0.62x about their centres, so they separate and skin shows below them (`p1/shot06/0018`: no black collar).
- **Helmet size (people minor):** the soldiers' conical helmet is narrowed in the scene from r 0.118·s to 0.108·s about its axis (it still covers the trimmed hair, r ≤ 0.105·s).
- **Crowd variety:** 22 baked crowd templates (was 16): added raised and pointing arms, a citizen with the arm forward, a second plain man and woman in undyed wool, an elite in adoration. The toolkit's pass-6 idle 'rest' stance applies to the baked templates automatically.

### Light
- **Shot-2 shade crush (light minor):** two camera- and glossy-invisible 100 x 9 m, 3600 K area panels along the military road (shot 2 only, `ROAD_FILL_W` = 500 W facing the shaded wall, 300 W facing back into the tower shadows on the sunlit wall). Final frame 18: crushed (< 8) 1.17 % (top third 0.08 %), mean 76.0; the shaded wall is lifted to mean 64 on the left 45 % but stays darker than the sunlit side (`f2/shot02/0018`). The remaining crushed pixels are the bitumen-brick foot of the walls in shade. A first try at 6000 W washed the street flat (mean 137, `f1/shot02/0018`). No grade change needed for this shot; if the grade wants a touch more: shadow_tint [0.012, 0.010, 0.008] for shot 2.

### Cinema
- **Shot-4 end, yellow blob bottom right (minor):** it was the first lion relief of the east street wall (white with a yellow mane, 13.5 m from the end camera), not a crowd element. The lion row now starts 3.1 m further north on both walls (lion i = 0 skipped), so it is out of frame (`f3/shot04/0221`).
- **Shot-2 start "1.5 m nearer the centreline" (minor): not changed.** The camera is already on the road's centreline (y −5.3 against the road centre −5.45); the dark left half was the shaded wall, now handled by the fill above.

### Nature minors
- **Moat reeds (shot 7):** a continuous reed bed within 150 m of the gate on both margins: clumps of radius 1.2 m, 140 culms of 2–2.5 m, every 1.2–1.8 m with ~25 % gaps (`MoatBed*`, ~300 instances), on top of the r5 scatter. `f2/shot07/0108` (crop `rel/reeds2.png`) shows a continuous bed along the quay foot.
- **Egret wing:** `EgretPlumage` gets translucency 0.25 and a 0.3 white emission. In `f3/shot02/0199` (crop `rel/egret.png`) the far wing seen from below is now an even light grey, no longer brown and blotchy; it is still darker than the sunlit near wing (a shadowed underside).

### motion_check (r6 scene, `p1.log`)
| # | shot | move% | pan | zoom | subj% | scale | flags |
|---|---|---|---|---|---|---|---|
| 1 | aerial | 13.3 | 19.3 | 1.00 | – | – | |
| 2 | military_road | 5.2 | 3.7 | 1.00 | – | – | |
| 3 | lions | 7.6 | 2.8 | 1.00 | – | – | |
| 4 | gate_reveal | 65.6 | 77.5 | 0.93 | 928 | 0.02 | CROP 100/33/0 % |
| 5 | glaze_macro | 8.2 | 2.1 | 1.40 | 39.8 | 2.18 | |
| 6 | through_arch | 4.6 | 0.5 | 0.80 | 0.5 | 0.84 | |
| 7 | closing_crane | 11.4 | 9.3 | 1.00 | 9.5 | 1.93 | |

The only flag is the designed shot-4 reveal (as in r5: the gate block enters during the pull-back and is wholly in frame at the end). Shot 5 has no HEAD flag with the lowered head (`MushhushshuHead` proxy moved with it).

### Not done
- History minor (shot-6 caption wording) is in `post/text.json` (coordinator).
- Lion reliefs did not get an anatomy pass.
- The 80 m culling margins were checked on shot 3 (identical means); shots 4–6 were checked visually only.
- Shot timings and names are unchanged (no re-dump of the shot list needed).

## Round-7 polish (r6 reviews)
Verification output: `/tmp/claude-0/s/435046331946/scratchpad/r7_08/` — `p1/`, `p2/` preview stills (shots 3, 4, 6), `lion/` relief harness (`lion.py`; `base_*` = r6 spec, `v1_*` = r7), `sold/` single-soldier harness (`sold.py`; `a_*` = curls removed only, `b_*` = final nape), `f1/` + `f1.log` the final-quality timing frame. Backup of the r6 scene: `backup_r6.py`.
- **Cinema minor, shot 3 end (standard at the top edge):** the bearers' standard pole is 0.6 m shorter (disc centre 1.55 m above the hand, was 2.15). In `p1/shot03/0199` the gold disc sits wholly in frame (r6: cut by the top edge at x 0.46).
- **Cinema minor, shot 4 end:** end target 0.3 m lower (gate-local z 11.3 → 11.0), so a little more of the crowd shows along the bottom edge (`p2/shot04/0221`).
- **Light minor, shot 4 frames 1–60 (silver-white glaze):** most of the silver came from the sunlit east flank of the west tower. That flank uses the gate's own glaze (`M['glaze']`, spec 0.5 / coat 0.5), not only the forecourt wall's `glaze_wall`. With only `glaze_wall` keyed (`p1`), the forecourt wall darkened slightly and the tower did not change. Both materials are now keyed for this shot (`setup_for(wall_keys=, gate_keys=)`):
  - Up to frame 60: gate spec 0.15 / coat 0.03, wall spec 0.25 / coat 0.05.
  - Frames 60–100: both ease back to the r6 values (gate 0.5/0.5, wall 0.5/0.25) while the camera swings onto the axis.
  - Other shots clear the keys and set the r6 static values, so they are unchanged.

  Measured at frame 20 against the r6 review still (mean RGB; B−R; share of pixels with all channels > 245):
  - Tower flank: 156/169/191 → 126/148/182; B−R 35 → 56; clipped 9.0 % → 2.4 % (`f1/shot04/0020`, final quality).
  - Forecourt wall: B−R 45 → 62; clipped 0.17 % → 0 %.
  - The intermediate try at 0.3 / 0.1 still left 5.2 % of the flank clipped (`p2/shot04/0020`, preview).

  At frame 20 a band of single-brick glints remains near the tower top. By frame 30 (`f1/shot04/0030`) the flank reads blue with scattered glints. The frames after 100, including the r6 end composition, use the r6 material values.
- **Nature minor, Processional Way lions (`LION_SPEC`):** the tail is an S-curve rising over the hindquarters (from the rump to (−1.05, 0.95)) and ends in a forward-curled tuft at (−0.95, 1.04), where it used to hang. The mane lock amplitude is 0.03 (was 0.009), so the rows of locks show in relief. The jaw is open: the mouth crease is deeper (0.03) and a dark wedge (three `lines` between the lip chains) gives the roar. Harness `lion/v1_sheet.jpg` against `lion/base_sheet.jpg`; in the scene, `p1/shot03/0018`, `0199`. No change to relief depth, head scale or paws (the structure minor), because that would be a re-model.
- **People minor, shot 6 guards:** the three spearmen on each side of the forward gate's mouth stand 1.2 m off the facade (was 0.6 m). They used to face the wall; now they face the gate axis, side-on to the facade and angled ~17° outward toward the approach, so the camera sees them three-quarter front (`p2/shot06/0018`, crop `crop_s6_guards.png`).
- **People minor, nape ring:** in the single-soldier harness the dark collar turned out to be the trimmed back hair mass, which hangs wholly below the helmet rim, not the curls. Removing both curl rows (`sold/a_sheet.png`) changed nothing. `_open_nape()` now also squashes that mass into a fringe 0.015·s deep, tucked under the rim, so skin shows from there down to the tunic (`sold/b_sheet.png`).

- **Final-frame time:** shot 4 at final quality (`f1.log`, load average 6.2–6.4 with two other agents' renders on the box): frame 20 took 79 s, including the shot setup and cull; frame 30 took 61 s. The build took 195 s. The glaze change only alters shader values, so this frame costs no more than in r6 (r6: 73–90 s for shot 4 at load 3).

### Not done
- The 60–100 ease in shot 4 was not checked frame by frame (only frames 20, 30 and 221).
- Structure minors: lion relief depth 0.10–0.12 m with a flat back, a stepped three-row mane, head ×1.25, paws; shot-5 lip, nostril and brow detail. These are re-models, too big for this round.
- Nature minors: mušḫuššu forepaw lobes, gate-scale mušḫuššu tail and neck, egret far-wing speckle.
- People minor: the shield brought to the forearm (it needs a new `hold` pose).
- Audio (cheer, kettle), grade and the shot-6 caption belong to the coordinator (the caption is already shortened in `post/text.json`).

## Shot list (60 s @ 24 fps)
| # | Name | Time | Lens | Move |
|---|------|------|------|------|
| 1 | aerial | 0–7 s | 20 mm | A 20° lateral arc around the city while descending 430 → 330 m, aimed at one fixed point (−85, −312, 92), so the city turns under the camera. Shows the double circuit, moat, lion street, Etemenanki, the Euphrates and the irrigated strips, canals and palm blocks beyond the walls, with a band of sky. |
| 2 | military_road | 7–16 s | 35 mm | Dolly and crane between the walls with a patrol and donkeys. The chariot stands on the outer wall's top road. An egret skein crosses about 20 m ahead as the crane clears the merlons. |
| 3 | lions | 16–25 s | 50 mm | A 22 m dolly at 2.4 m eye level, 16 m off the west lion frieze (sunlit), tilted 2–3° down so the rosette band sits near the top; crowds in front and the procession passing. The gate is off-frame. |
| 4 | gate_reveal | 25–35 s | 28→26 mm | Opens under the east tower on the glinting east flank of the west tower, then pulls back 43 m and swings onto the axis to the full facade (target at z 11.0, r7). |
| 5 | glaze_macro | 35–42 s | 50→70 mm, f/4 | Starts on the whole moulded mušḫuššu (r6 anatomy: elbowed forelegs, broad paws, deep chest, shorter neck, scorpion sting). Slides along the body to end on the serpent head, horn and crest on the right third, lit by sky and warm paving bounce. |
| 6 | through_arch | 42–51 s | 35→28 mm | Through both passages past the open cedar doors, into the street with Etemenanki on axis; −0.2 EV over the last 60 frames. |
| 7 | closing_crane | 51–60 s | 28 mm | Starts low behind the procession and pulls back and up to 55 m north-east of the gate. Ends with the gate's whole north face on the right third and Etemenanki on the left third. |

## Known weaknesses
- **North facade in skylight:** with the gate only 8° off north, the facade gets no direct morning sun. Shot 5 therefore shows soft sky sheen, not sun glints; the glint light was disabled because it made halos.
- **Street geometry at the gate:** the gate-frame paving meets the grid-aligned city street at a small angle just south of the main gate. The Southern Palace's NE corner tucks into the main gate's west tower.
- **Glaze reads lighter at grazing angles:** the glazed walls still read lighter and more cyan there because of the sky reflection. The street walls use a satin glaze (roughness 0.32), which is rougher than the brief's 0.12–0.2, to avoid smeared reflections. r5: shot 3 corrects this with a per-shot setting (darker brick tones, specular 0.3, coat 0.1 on `glaze_wall`); it is a grade for that shot, not a change of the material elsewhere.
- **Passage fill is cheated:** the fill inside the gate passages comes from hidden area lights standing in for bounce light.
- **Relief animals:** all gate animals and the 120 lions are moulded height-field reliefs. The lion manes use a regular lock pattern rather than individually sculpted curls, and the lions did not get the anatomy rework of the r6 pass (r7 added the raised tail, open jaw and deeper locks only). Very thin parts (tongue, claw tips) are still only a few grid cells wide, so their edges are slightly faceted in close-ups.
- **Gate plan is simplified:** the passages are straight barrel-vaulted cuts, without the real gate chambers, and the forward gate's flanking towers are plain blocks. The forecourt layout and the street walls' outer towers are conjectural.
- **Figures:** onlookers are static baked instances; the variety comes from 22 templates (r6). Instruments and standards are rough props.
- **Some animation is static:** the chariot horses do not move (they are parked). The chariot is a hand-built prop; the toolkit has no horse or chariot rig.
- **City detail is coarse:** houses are grid-placed boxes, and the Southern Palace is schematic. The Hanging Gardens are deliberately omitted. The outer wall is only a silhouette.
- **Build time:** r6 ~5 min at low load (was 12–16 min; see Round-6), peak RAM ~4.1 GB while rendering. The main remaining costs are the ~100 rigged figures (~2.7 min) and ~15k palm / 1.4k understorey instances (~1.8 min).
- **Toolkit:** I hit no toolkit bugs. Instances use negative X scale to mirror relief walking direction, which Cycles renders correctly.
