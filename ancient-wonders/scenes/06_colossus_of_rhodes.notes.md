# 06 Colossus of Rhodes: scene notes

Scene: `scenes/06_colossus_of_rhodes.py`. Final check sheet (thumb, stills at 0.15/0.85):
`/tmp/claude-0/s/435046331946/scratchpad/r06_final/sheet.png`. Build takes about 40 s when the machine is idle and about 90 s under load.

## Key decisions
- **Site.** Origin is the pedestal centre on a level terrace at z = 32 m, in the Helios temenos of the upper town. The terrace has stoas on its W and S sides, an altar, a propylon, cypresses and olives. Mandraki is about 450–600 m to the NE, below the statue. The statue is NOT on a mole and does not straddle anything.
- **Statue (the hero).** It is 33 m to the crown and stands on a white marble pedestal. The plan changed from the brief's 12 m to **15 m** on coordinator review; the brief allows 6–18 m. The pedestal has stepped krepis, plinth, mouldings, a 10 × 10 m die and a cornice.
  - **Body.** Built with `W.skeleton_statue`: a dense skin graph for pelvis, abdomen, ribs, chest, clavicles, shoulders, arms, wrists, neck, thighs, knees, calves, heels, balls and toes. Muscle masses are added as ellipsoids aligned to the limb segments (pecs, deltoids, trapezius, lats, serratus, obliques, inguinal ridge, rectus abdominis, glutes, quads, vastus, hamstrings, calves, biceps, triceps, brachioradialis, sternocleidomastoid). Everything is fused by voxel remesh plus light smoothing, so there are no seams.
  - **Head.** A separate, dense sculpted ellipsoid: straight "Greek" nose continuing the forehead, deep-set eyes, level mouth, strong chin, square jaw. Hair (r2): Rhodian-coin anastole, see "r2 changes". The right hand has separate fingers and a thumb.
  - **Pose and crown.** Legs close together with light contrapposto. The right hand shades the eyes. The himation lies over the left forearm and falls in |sin| pipe folds to the plinth as the third support. The crown (r5): a fillet buried in the hair, with 10 long broad rays (0.65 head-heights) over the front 220° only.
- **Bronze.** A custom material: #C08A4E to #E2B27A, metallic 1.0, roughness 0.25. It adds AO-driven dark recesses, faint plate seams on a 1.5 m grid, and very faint verdigris streaks in recesses only. The green was requested on review; the brief calls green an anachronism on a new statue, so it is kept very subtle. The ruin uses a darker, greener version.
- **Light.** June sunrise at azimuth 60°.
  - Shot 1 is pre-dawn (sun at −1.2°).
  - Shot 2 uses a hidden far-ridge occluder: camera-invisible, it casts shadow only, standing in for the Carian mountains. The sun is animated from 1.0° to 1.29°, so first light catches the crown and body while the town stays in blue shadow.
  - Shots 3–6 are at 3.5–6°.
  - Shot 7 is dusk with the sun at azimuth 295°.
- **Town.**
  - Houses: Hippodamian grid rotated about 18° (NNE), about 50 × 100 m blocks with avenues and open plots. Instanced courtyard, hip-roofed and flat houses in limestone or whitewash with terracotta roofs.
  - Walls and harbours: a landward wall with towers. Mandraki and the Great Harbour have moles with towers, quays and ship sheds.
  - Acropolis on Monte Smith: Doric temples of Apollo Pythios and Athena, a stadium and an odeion.
- **Ships.** `W.make_boat` hulls are extended in the scene's `make_ship`:
  - Galleys get a bronze ram and a curled aphlaston; merchantmen get a swan-neck sternpost.
  - All have a mast and yard with fore- and backstays and braces.
  - Under way, the square linen sail is braced to the wind and carries vertical brailing lines. In harbour the sail is furled on the yard. There are no lateen rigs.
  - Fleet: trihemioliai and merchantmen at sea, plus 9 galleys and 3 merchantmen in the harbours.
- **Coda (ruin, c. 226 BCE).** This is the brief's option of the statue broken at the knees.
  - The lower legs stay on the pedestal with torn rims. The thin-walled shell (solidify modifier) shows stone-drum cores inside and iron bars, some sticking out bent.
  - The body lies face-down where it fell forward, broken again at the waist. The torso has rolled about 2 m away, and both breaks expose the cores and bars. Core blocks lie spilled on the paving.
- **Water.** The open sea is #1B5F6A with rippled bump and roughness 0.15. The harbour basins have their own finer-chop, blue-green water planes.

## r2 changes
Final r2 sheet (thumb, stills at 0.1/0.5/0.9): `/tmp/claude-0/s/435046331946/scratchpad/r06_r2final/sheet.png`. The build takes about 40 s and the full stills render exits rc=0. Peak RSS is about 3.2 GB. `out/shots/06.json` was regenerated.

**Director's decisions**
- **Bronze.** The standing statue is polished warm bronze with `green_amt=0` and lighter recesses (#6A4426). Verdigris appears only on `BronzeWeathered`, the ruin's material in the coda. The crown rays have their own material at roughness 0.30 so their edges no longer clip.
- **Crown, Rhodian coin type.** The new `make_hair` is a dense sphere mapped onto `hair_lift()`.
  - The locks flow away from a parting point at the middle of the hairline. In front they spring up and part (the anastole). Over the temples they sweep back across the ears, and from the crown they fall to the nape.
  - The locks overlap like shingles, each ending in a raised tip. The mass stands well clear of the skull, and the hairline is lowered so the hair covers the ears and frames the face.
  - The fillet is buried in the hair. Thirteen diamond-section rays rise from the hair all round the head (360°), leaning outward and upward.

**Fixes from the reviews**
- **Hand (history, people, structure).** The hand is held flat, palm down, in front of the brow and a little above it, so it no longer rests on the fillet. The thumb and finger tube ends are capped.
- **Anatomy (people).**
  - Biceps and triceps are about 15% smaller, and both elbows have an olecranon bump.
  - Stylised genitals and a pubic-hair mass were added, following the heroic-nude convention.
  - Looped folds of the himation hang over the left forearm.
- **Ruin (structure, cinema).** The fallen thighs are moved to 13 m (z = ZS + 1.5), clear of the krepis, and the spilled blocks start at 11.5 m. The altar moved off the fall line, which removes the white box from the coda.
- **Shots (cinema).**
  - Lengths now vary: 8/10/7/11/6/10/8 s.
  - Shot 1 is no longer a lone boat centred on flat water. It is framed by the towers, with the ship on the right third.
  - Shot 2 is at 150 mm with the statue on the right third. Shot 3 has the statue on the left third with galleys in front.
  - Shot 4 is re-blocked as the scale shot, starting among the pilgrims and ending with the statue filling the frame.
  - The coda is 8 s and closes on a crane down.
- **Light and fog (light).**
  - Fog is re-tuned to the new model: daytime `dist` 6500, `maxf` 0.6, far 6–20 km.
  - Shot 2's fog is strength 0.35, #6E6E88, `sky_mix` 0.3, so the shadowed town no longer glows.
  - Shot 1's exposure is now +0.5. Shot 4 is at 0 EV, and the marble albedo is #E6DCCB.
- **Nature.**
  - Pines use the new `pine` kind (*Pinus brutia*, far templates without cards): about 4,400 clustered on the hills, plus a clustered wood of about 1,500 on Monte Smith that excludes the temple terraces. Two hero pines with cards stand in the temenos.
  - Courtyard trees (fig, olive or cypress) grow in about a fifth of the courtyard houses, and the open plots have more trees.
  - Olives use translucency 0.15 and a greyer colour.
  - Herb and grass ground cover is scattered in the grove beds and along the N and E temenos walls.
  - Shrubs use the `multistem` kind.
- **Birds.** Yellow-legged gulls come from `flock('gull')`: a circling flock at the statue's head, another over Mandraki, and a loose group crossing close to the shot-1 camera.
- **People.** The figures use the new `make_person`:
  - Citizens wear chiton and himation with `greek_short` hair, some bearded.
  - Women wear a mantle and an open `head_shawl`.
  - Travellers wear the new petasos or a kausia, and labourers wear the exomis with a pilos and cropped hair.
  - Everyone has sandals and hands. Poses include pointing or raising an arm toward the statue, and the pilgrims are grouped and face it.
  - Six walkers use `walk(knee=True, turn=True)` on three-point paths.
- **Ships (structure).** Galleys have a higher gunwale, raised bulwark strakes and outrigger boxes.
- **Build order.** Ships, people and birds are now built before the town and vegetation, because their joins and bakes re-evaluate the depsgraph and become slow (about 70 s extra) once about 15k instances exist. The timing prints are left in `build()`.

### r2 second pass (coordinator notes)
- **Face.** Re-sculpted on a 160×120 sphere (`_head_point`/`_head_disp`): a fuller oval and a heavy brow ridge, with deep orbits and upper and lower lids. The nose is strong and straight, continuous with the brow, and the lips are full and slightly parted. The chin is rounded and the cheeks soft.
- **Inlaid eyes.** White-stone eyeballs with dark irises glancing slightly up, and copper-red lips on their own material slot.
- **Rays.** Now 13 short (about 0.45 of head height), broad flat blades in the radial–vertical plane, tilted only about 23–29°, so they read as a sunburst. They are set into the fillet in the hair.
- **Hand.** Raised higher and further forward, palm down. The olecranon bumps are smaller.
- **Shot 5.** An 85 mm three-quarter orbit from the statue's right, slightly below eye level: the face profile reads and the hand sits clear above the eyes. Final-quality close-ups: `/tmp/claude-0/s/435046331946/scratchpad/r06_r2b_final5/shot05/`.
- **Bronze.** Golden-brown polished bronze (#D0A26C → #E2BA88, no longer copper-orange). Broad roughness noise gives 0.18–0.35. The plate seams are a bump, and the recesses are a little darker.
- **Town.** There are now 24 house templates with eight wall finishes: coursed limestone, ochre wash, whitewash, unpainted coursed stone and pale plaster. Heights run 4–8.6 m, so some houses are two-storey.
  - Doors and window slits are added on the outer walls.
  - Gables get ridge tiles, and two roof-tile colours alternate.
- **Harbour towers.** Crenellations on all four sides, a string course and arrow slits.
- **Shot 3.** Now 120 mm from 24 m up on the mole, so the statue stands large above the rooftops. The moored ships are no longer in frame.
- **Coda.** The end key is reframed (22 mm), so the fallen head is no longer cropped.
- **Check sheet.** `/tmp/claude-0/s/435046331946/scratchpad/r06_r2b/sheet.png`. Peak RSS is about 3.4 GB and the render exits rc=0.

## r3 changes (round-2 reviews)
- **Face (history, people).** The head is wider (`HEAD_R` x 0.081 → 0.086), with full cheeks, a stronger jaw and a broad chin. The lips are closed with less pout.
- **Hair.** `hair_lift` now builds a lobed anastole crest that rises off the forehead, with a central parting dip. Thick, tousled relief runs over the mane instead of a tight cap.
- **Rays.** Shortened to about 0.3 head-height (L 0.068), as broad flat triangular blades (w0 0.046, th 0.004).
- **Neck (structure).** Neck radii are about 25% larger, and a trapezius mass runs up onto the neck.
- **Body (people).**
  - Contrapposto: the left hip is lower (leg top z 0.900 vs 0.932), and the relaxed left knee is pushed forward.
  - The iliac crest and glutes follow the tilt.
  - The abdominals are 3 shallow tendinous rows over a soft lower belly; the even 8-block grid is gone.
- **Drapery (people).** The himation fall's fold depth varies round the circumference. In the bottom 0.1 model units the hem flares (ridges kick out) and lifts off the plinth in an uneven scalloped edge.
- **Oars (structure).** Galleys no longer use `make_boat`'s oars. Custom oars leave the outrigger at y = ±(beam·0.47 + 0.4), z = top + 0.05, each with ±8° individual stagger and a blade.
- **Ruin (history, light, structure).**
  - Noisy elliptical tears are cut into the fallen torso's back and one thigh (`_tear`). Inside them, `_cavity_fill` places ballast stones and an iron armature of bars and hoops (Pliny NH 34.41).
  - The stump cores now sit below the bronze rim, so the shell reads as the outer skin up to the break.
  - `BronzeWeathered` is lighter (#8A6A48 / #A27C54) with roughness 0.45. A new `patina` input in `mat_bronze` adds a broad verdigris crust (#6FA58E): blotchy, heaviest on upward-facing surfaces, with metallic falling to 0.15 where the crust is.
  - A soft warm area light (`RuinRimLight`, 16 m, 5000 W) is on in the coda only. It is light-linked to the bronze ruin pieces (`RuinRimReceivers`), so it leaves no pool on the paving.
- **People (people).** The `raised` pose is replaced by `greet` (an open palm toward the statue). Cloth colours are now mostly undyed: 6 of 9 entries are white, cream or brown wool and linen, and 3 are muted dyes.
- **Shot 4 (cinema).** Now 14 s.
  - The camera stays low and back on the terrace, 52–58 m from the axis, at ZS+1.8 → ZS+3.4, on a 15 mm lens with a slow arc.
  - The statue sits right of centre, and the crown is in frame for the whole shot.
  - 14 new pilgrims in two groups stand in the left foreground, 8–20 m from the lens.
- **Shot 2 (cinema).** Trimmed to 7 s. The sun-elevation animation is re-keyed to 7·24 frames.
- **Shot 3 (cinema).** Replaced by a deck-level shot from a boat in Mandraki (z 2.4 m, 210 mm). The statue stands large on the left third above a band of rooftops, behind the mast, yard and rigging of a moored galley.
- **Shot 7 (cinema).** 35 mm, aimed at the fallen body (`ruin_c`). It cranes down from ZS+18 to ZS+8, with the pedestal and stumps at the right edge.
- **Shot 1 (light, nature).**
  - Exposure 0.5 → 0.1: mean luma 149 → about 128 in the preview stills.
  - The `GullDawn` flock (6 birds, 6 m/s) crosses the frame 15–35 m from the lens, right to left.
- **Vegetation (nature).**
  - Hero pines: crown_r 6, 26 clumps, card density 1.8 and up to 14k cards.
  - The hinterland pines now come down to 12 m elevation (was 25 m), and 300 extra maquis/pine clusters sit on the lower slopes.
  - I did not change the toolkit's pine tuft radius: that needs `lib/wonders.py`.
- **Frame ranges.** Every shot renders local frames from 1. The statue and harbour gull circles now run `total_frames=360` (shot 4 is 336 frames), and the ships are keyed 1→361. The walkers already loop per shot.
- **Follow-up pass (paving, fill, gold).**
  - The temenos paving is a new `mat_paving`: warm mid-tone limestone flags (#BCAC90 / #A8977A, 1.4 × 0.9 m running bond), dark joints with a bump, broad dirt patches and fine grime. The old flat #D9CFBC is gone.
  - Paving crop means in the preview stills, before → after:
    - shot 4 foreground 125 → 99;
    - shot 7 lower half 76 → 49;
    - shot 6 foreground 165 → 137.
  - The statue bronze's roughness variation is widened to rough −0.09 … +0.14.
  - Stills: `/tmp/claude-0/s/435046331946/scratchpad/r06_r3q/s{4,6,7}/`.
- **Not changed here.** The audio items (paeonic metre at the cuts, the coda rumble, keleustes filtering) live in `audio/score.py`, which is not this scene's file.
- **Verification.** Preview stills: `/tmp/claude-0/s/435046331946/scratchpad/r06_r3p/s{1..7}/` and `/tmp/claude-0/s/435046331946/scratchpad/r06_r3p7/` (the final coda light). Peak RSS is about 3.4 GB.

## r4 changes (round-3 reviews)
- **Motion (cinema major).** Every shot now has a move. `lib/motion_check.py` reports move/pan/zoom of 21.4 %/1.8°/1.00 for shot 1, 7.5 %/0.9°/1.33 for shot 2, 2.8 %/1.1°/1.14 for shot 3, 26.4 %/20.2° for shot 4, 0 %/28.7° for shot 5, 28.8 %/16.4° for shot 6 and 5.4 %/8.0° for shot 7. None is flagged STATIC. In shot 3 the median is low because almost every point is 700 m away; the rigging moves about a third of the frame width in the stills.
  - **Shot 1:** a 22 m truck to the right. The mole towers slide left against the trihemiolia, and a moored galley (Galley3) slides into the right foreground. This deviates from the review's leftward truck, which put the ship behind the right tower.
  - **Shot 2:** a 10 m crane up with a zoom drift from 135 to 180 mm.
  - **Shot 3:** a 14 m boat drift with a zoom drift from 200 to 228 mm. The statue emerges from behind a moored galley's mast, yard and rigging.
  - **Shot 4:** trimmed to 11 s, with a 20° arc (local_dir −38 → −18) and the start target at ZS+19 (the review suggested ZS+17.5; at ZS+19 the hand clears the top edge).
  - **Shot 5:** 8 s, a 30° orbit with a push-in from 60 to 45 m.
- **Shot 3 sightline.** Houses whose roofs would rise into shot 3's sightline to the statue's knees are left out (`blocks_shot3` in the town loop). This deviates from the structure review's "move the galley 15 m nearer / tilt 2° down": at 210 mm and deck level the hull cannot be in frame with the statue. A 150 mm test put the frame into a wall of houses.
- **Head (history major).**
  - Mid-face is about 12 % wider (`_head_point`), with fuller cheeks.
  - The chin protrusion is cut 30 % (0.100 → 0.070) and the chin is broader.
  - The lips are parted by a lip-line groove about 0.004 wide, and the eye sockets are deeper (−0.105 → −0.125).
- **Hair.**
  - The smooth crest is lower (0.62 → 0.40). In its place, 4 thick forelock tubes spring from the parting, rise about 0.2 head-heights, and fall outward and back onto the mane: the anastole.
  - The side and back volume is fuller. The mane still stops at the head sphere; it does not reach the shoulders.
- **Rays.** Flat prisms 0.004 thick, 0.05 wide at the base, with 0.0675 (0.3 head-heights) visible beyond the mane. Each is rooted 0.018 inside the mane. The blade plane is tangent to the head's silhouette, so the faces look outward. In shot 5 the rays on the far side read as flat triangles; on the near side they are seen edge-on.
- **Pilgrims in shot 4 (people major).**
  - 8 dedicated templates: chiton and mantle, exomis with pilos, two women with head-shawls, a child at 0.65 scale, an old man with a staff, a man in a petasos, and a man in a kausia.
  - Poses: the toolkit's pass-2 `point`, open-hand `greet` and `raised` (adoratio), plus `arms_down`, `arm_forward` and `hand_on_hip`.
  - They stand in 3 groups of 3–5 with ±0.6 rad yaw jitter, and two pairs face each other.
  - 2 walkers cross the foreground.
- **Coda.**
  - Every fallen piece has material index 0, so the head, lips and crown get `BronzeWeathered`.
  - The patina crust covers more: blotch 0.26–0.52, sides at least 0.55 of the top amount.
  - Tear centres are corrected for the `OFF` shift. There is a second tear in the right thigh, and the body tear is centred over the cavity fill.
  - The end lens is 30 mm, and the aim moves to the centre of the fallen body.
  - In the stills the head's sunlit side still shows bronze between the green blotches.
- **Anatomy (people minor).**
  - The pelvis tilts further: the left leg top is at z 0.885 and the iliac crest is higher.
  - The serratus and external oblique are one smooth flank mass (the stacked bulges are gone).
- **Vegetation.**
  - The hero pines use the toolkit `tuft_scale=1.7`, capped at max_cards 12000.
  - The far pines use `far_lod=True, lod_scale=1.3` instead of `cards=False`.
  - The olive leaf is a little darker, with translucency 0.15 → 0.10, so the coda olives no longer glow yellow against the low sun.
- **Tried and removed.** A cool #8FA2C8 overhead fill for the coda shade (light minor) gave no measurable blue shift (the paving measured 71/66/64), so I removed it.
- **Verification stills** (preview, positions 0.08/0.5/0.92): `/tmp/claude-0/s/435046331946/scratchpad/` `r06_r4r/s1`, `r06_r4p/s2`, `r06_r4t/s3`, `r06_r4t/s4`, `r06_r4q/s5`, `r06_r4u/s6`, `r06_r4s/s7`. Peak RSS is under 3.5 GB.
- **Not done.**
  - Gull spacing and underwing: toolkit flock and gull model.
  - Hairline voxel-remesh blend (structure minor).

## Round-5 changes (r4 reviews)
Verification: preview stills of every shot at 0.08/0.5/0.92 in `/tmp/claude-0/s/435046331946/scratchpad/r5_06/final/` (sheet `/tmp/claude-0/s/435046331946/scratchpad/r5_06/final_sheet.jpg`;
shot 1 re-rendered after the exposure change). Statue test renders (flat-ish light, 0/45/90 deg and torso views) in
`/tmp/claude-0/s/435046331946/scratchpad/r5_06/h0.jpg` (r4 head, before), `/tmp/claude-0/s/435046331946/scratchpad/r5_06/h2.jpg`, `/tmp/claude-0/s/435046331946/scratchpad/r5_06/b1.jpg` (after); torso before/after `/tmp/claude-0/s/435046331946/scratchpad/r5_06/t0/`, `/tmp/claude-0/s/435046331946/scratchpad/r5_06/t3.jpg`.
Shot names and lengths are unchanged (8/7/8/11/8/10/8 s), so `out/shots/06.json` was not re-dumped.

**Structure**
- [major] Floating aphlaston / cheniskos: `make_ship` now evaluates the `W.hull` surface (`hull_w`, `hull_gw`). Both
  sternposts start 0.9 m (galley) / 0.8 m (merchant) under the gunwale inside the hull's run at x = -0.40 L, pass the
  stern end at gunwale height, then curl. The galley aphlaston is a fan of three curved timbers ~3.5 m tall that spread
  as they rise (r4: one tube starting 2.5 m above the stern gunwale). The bow stem also starts inside the hull.
  Checked from the new shot-1 camera on the quay, where four moored galleys are 10-40 m away (crop
  `/tmp/claude-0/s/435046331946/scratchpad/r5_06/crop1.png`): the posts grow out of the hulls.
- [minor] Hull sliver / freeboard: r4's straight bulwark boxes stood clear of the tapering hull at both ends. They are
  replaced by lofted strakes that follow the hull planform and sheer (gunwale -0.3 to +0.62 m, 0.15 m thick). The
  wale band follows the strake, and the outrigger sits on brackets on it. The strake top stands ~1.55 m above the water amidships (r4 gunwale: 0.95 m).
  Moored galleys carry `oars_out=False` (oars shipped).
- [minor] Hairline / deltoid: the hair is one voxel-remeshed mass (0.0028, 6 smoothing passes), with locks fused into
  it. The deltoid is no longer a ball standing 2 cm proud: on the lowered arm it is a flatter cap set into the
  shoulder, on the raised arm an ellipsoid along the arm, and a trapezius-to-acromion mass bridges it.

**History**
- [major] Rays: 10 rays over the front 220 deg (an even count, so the anastole shows between the two centre rays).
  They are flat blades 0.004 thick, 0.07 wide at the root tapering to 0.026, and 0.65 head-heights (0.146) beyond
  the mane. Each points radially out of the fillet (elevation 24-38 deg). The ray that would cross the saluting hand
  is leaned back past it rather than dropped. There are no rays behind the ears.
- [major] Hair: the hairline drops to the jaw at the sides and to the nape behind (`_hairline`). The cap is rounder
  and closer (base 1.10, side and back terms only thicken downward), which removes r4's flat-topped beret. 15 thick
  wavy locks (7 + 8 round the back) fall from under the crown over the ears to the jaw line / nape (+0.25
  head-heights) and end in outward curls. The four forelock tubes are merged into two broad locks that rise from the
  parting and roll outward onto the temples.
- [major] Eyes: 0.015 lower (EYE_N z 0.085 -> 0.070). The opening is 1.3x wider (lids, orbit and an elliptical
  eyeball), and the sockets are deeper (-0.125 -> -0.140).
- [minor] Coda head: there is no separate `RuinHead`: the head, hair and rays are part of `RuinTorso`, and every face
  already had `BronzeWeathered`. The gold came from two things: a low-noise patch of the patina mask on the head, and
  the 2600 K sun on an olive-green crust. Fixes: a `patina_min` floor (0.70) in `mat_bronze`; a cooler, darker crust
  (#4F8C80 over #6E5A44); the coda rim light cut to 2600 W, narrowed to 60 deg, de-oranged and aimed at the torso.
  The head now reads green like the body (`/tmp/claude-0/s/435046331946/scratchpad/r5_06/final/shot07/`).

**People**
- [major] Torso: the pec and rectus ellipsoids are gone. r4's pec ellipsoids were yawed forward and stood about 3 cm
  proud, which made two round mounds. The new `_chest_relief` displaces the fused torso surface (measured against the
  body's actual skin by ray-casting). It gives one broad, flat pectoral plate per side, 1 cm proud, with a crisp lower
  border rising 0.02 per 0.1 toward the armpit and a soft upper edge. The rectus is a shallow 3 x 2 grid of
  rounded-rectangular blocks (7.5 mm, ~0.004 H) either side of a continuous linea alba groove, with a sternal furrow.
  The flank and iliac masses are set back (r4: sausages ~1.5-4 cm proud). Torso check `/tmp/claude-0/s/435046331946/scratchpad/r5_06/t3.jpg`, `/tmp/claude-0/s/435046331946/scratchpad/r5_06/b1.jpg`.
- [minor] Face: lower face 6 % narrower, mouth corners level (shallower corner dip, fullness under the corners),
  deeper sockets.
- [minor] Saluting hand: four separate fingers (r 0.0074, centre spacing 0.017, slightly fanned), not a paddle.
- Shot 4 pilgrims: a fourth group stands 5.8-7 m in front of the start camera. It draws from its own random generator,
  so the town layout (and the shot-3 sightline) is unchanged.

**Cinema**
- Opening (coordinator, cinema cross-cutting): shot 1 no longer opens on a ship on open water. It is now on the west
  quay of Mandraki at 2.8-3.2 m eye height, at 28 mm. The camera trucks 14 m along the quay with a 6.5 deg pan,
  among four galleys moored stern-to with oars shipped. Their aphlasta, masts and furled yards stand against the dawn
  glow, two sailors stand at the stern (one passes 6 m from the lens), and the harbour-mouth towers and the
  trihemiolia rowing out are beyond. The gulls are re-placed ~25 m from the lens. The horizon sits at ~60 % of the
  height (aim 4.4 deg up). Exposure 0.1 -> 0.35, because the end frame had 12 % of pixels under luma 8. After the change, shot 1 has luma 130/124/118, crushed (<8) 2.6/4.3/7.4 % (the hull silhouettes) and clipped 0.
- [minor] Shot 4: 12 m nearer (43-45 m from the axis), with the lens kept at 15 mm. **The 20 mm in the review fails**:
  at 20 mm and 41 m, the 2.39:1 frame (15 mm sensor height) cannot hold both the 81 m crown and the ground (still
  `/tmp/claude-0/s/435046331946/scratchpad/r5_06/s2/shot04/`: crown cropped, verticals keystoned, pilgrims below the frame). The fix is 15 mm tilted only
  8 deg, plus a rising front (shift_y 0.185) set in `light(shift=...)`, from a 0.6 -> 2.2 m eye. The statue is now
  ~55 % of the frame height (r4: ~40 %), the crown top is 0.09-0.14 below the frame top, and the verticals barely
  converge. The near group's heads and raised arms rise into the bottom edge at the start.
- [minor] Shot 7: the crane now ends 6 m lower (ZS+8 -> ZS+3.2, aim raised 2.4 m), so the fallen head rises against
  the town and the dusk sky and the film ends on the move.

**Light**
- [minor] Coda cool shade: a 70 m camera-invisible area light (`CodaSkyFill`, #7890C8, 7000 W, 40 m up, coda only).
  The coda's sky_bg is 0.12 -> 0.07, to cut the warm ambient. #7890C8 is bluer than the #8FA2C8 target because the
  paving albedo is warm. Shaded paving (darkest 40 % of the lower-left quarter, 0096) went from 76/70/63 (r4
  method) to 50/48/47: neutral-cool, not yet the 46/50/58 target. A harness test with paving albedo gives 51/57/62,
  so the scene's warm bounce light still neutralises it.

**Nature**
- [major] Pines: the toolkit pass-5 pine (overlapping 0.22-0.32 R tufts, branches <= 0.55 R) applies automatically
  to the hero pines (`tuft_scale` 1.7 is now a mild +14 %). In shot 4 (right edge) they read as a merged, flat-topped
  canopy, not pom-poms.
- [major] Coda trees: the temenos olives are new `OliveGrove` templates (`crown='lobed'`, leaf cards, card_density
  0.9). The figs are `crown='lobed'` with `leaf_shape='lobed'` cards (r4: card-less). The generic olives are lobed
  too. The grove olives and the hero pines share one crown leaf, #4F5E34 (`GroveLeaf`), so no coda tree is lit
  yellow-olive.
- [minor] Acropolis lattice (shot 2): far pine templates `crown_flat=0.5`, Monte Smith scatter scale 0.6-1.4 (+-40 %),
  `cluster_sigma` 28 -> 15.

**Checks**
- motion_check: see the table below. Shot 4 HEAD (crop 4 %/1 %/0 %) is a bounding-box artefact: the bbox's
  near top corners project above the crown. Measured in the stills, the crown top is at 0.090/0.104/0.137 of the
  frame height. Subjects: shot 1 `Trihemiolia1` (the moored galleys are foreground, cropped on purpose), shot 6
  `Colossus`, shot 7 `RuinThighs` (r4 used `RuinTorso`, whose bbox includes the buried arm; no CROP now).
- Final-quality timing: shot 6 (reveal, the heaviest in preview) frame 120 rendered in 69.1 s at load average
  7.5-8.6 (other builders running). The build took 258 s under that load. Peak RSS 2.47 GB.
- Exposure stats (preview): shot 7 luma 66-96, crushed (<8) 1.0-1.3 %, clipped 0; shot 5 clipped (>=250) 1.3-1.9 %
  (polished bronze highlights, unchanged in kind from r4).

**Not done**
- Gull underwing albedo (nature minor): the gull model is in the toolkit `flock()`.
- (r5b: cheekbone and zygomatic planes, brow-to-nose flow, chin pad and deeper eye corners added; better in 3/4.) The face still reads somewhat broad and mask-like from the front at 85 mm. The requested changes (narrower lower face, level
  corners, wider and lower eyes, deeper sockets) are in, but no reference overlay against the tetradrachm was done.
- Coda shade is neutral-cool (50/48/47), not the requested blue 46/50/58.
- Shot 3's mast-in-the-town (structure, accepted in r4) is unchanged.
- The rays, even front-only and long, still recall a radiate crown seen from the front. That is the brief's coin type.

## r5b head pass (coordinator follow-up on the shot-5 close-up)
Only the head, hair and crown changed (`_head_disp`, `make_head` eyes, `hair_lift`, `_ribbon`, `make_hair`,
`crown_parts`). A shot-7 preview still of the committed r5 file and of this one differ only in the fallen head's
region, so the rest of the film is unchanged.
- **Rays.** r5 had flat boards fanned in one plane. Each ray is now a slender pointed blade with a diamond section:
  0.060 wide at the root, a slight shoulder at 18 % of its length, then a taper to a point. It has a central ridge
  0.004 half-thick and sharp edges, and is 0.146 long beyond the fillet. 10 rays sit over the front 220 deg on a cone
  whose axis leans 25 deg back from vertical (half-angle 60 deg). The front rays rise steeply, and the side rays lean
  out and back. The ray that would cross the saluting hand stands steeper (half-angle 32 deg). Each root is sunk
  0.014 into a visible fillet band: a ribbon 0.018 high and 0.007 thick, lying 0.020 over the locks, with no rays
  behind the ears.
- **Locks.** r5 had round tubes on a smooth, helmet-like cap.
  - Every lock is now a ribbon (`_ribbon`) with a flattened, rounded-lens section about 2:1 width to thickness. The
    width varies along the lock, and the path is resampled with Catmull-Rom so the S-curves stay smooth.
  - Crown: 18 locks run along great circles from the parting over the crown and back, S-curved (amplitude
    0.08-0.14 rad). They taper to a point and end in a sideways flick lying on the hair. An outward curl read as a
    snake's head and was dropped.
  - Mane: 17 locks, in two overlapping layers, fall over the ears to the jaw and nape, each ending in a small
    outward curl.
  - Anastole: two thick upswept locks (0.048 wide, 0.026 thick) part at the centre, rise off the brow, and roll
    outward and back onto the temples. The cap's crest swell is lowered (0.22 -> 0.12) so the two locks carry it.
  - The cap's grooves are deeper (relief 0.060 * ridge - 0.026).
  - The locks are a separate shell joined to the remeshed cap with one subdivision level. A voxel remesh of the
    ribbons melted them into dripping, holed sheets (`/tmp/claude-0/s/435046331946/scratchpad/r5_06/hb1c.png`, `/tmp/claude-0/s/435046331946/scratchpad/r5_06/hb3c.png`). Their crossings with the cap
    are now crisp creases that hold dark shadow.
- **Face.**
  - Brow and nose: the brow ridge is softer (0.060 -> 0.048) and flows into the nose bridge (+0.040).
  - Cheeks: added cheekbone (+0.055) and zygomatic (+0.035) planes, with a hollow under the cheekbone (-0.030).
  - Eyes: deeper inner (-0.040) and outer (-0.025) eye corners. The eyeball sits further forward in the socket,
    the iris is larger (0.48 -> 0.56), and the gaze is slightly upward (z 0.20 -> 0.26). At 0.30 the iris hid
    under the lid and the eyes read blank white.
  - Mouth and chin: a fuller lower lip (0.066) and a chin pad (+0.040).
- **Stills.**
  - Harness (`r5_06/stat.py`, ST_MODE=h5): front, 3/4 at the shot-5 mid camera, profile, the shot-5 start/end and a
    25 m close: `/tmp/claude-0/s/435046331946/scratchpad/r5_06/hb4.jpg`, with a 3/4 crop at `/tmp/claude-0/s/435046331946/scratchpad/r5_06/hb4q.png`.
  - Close 22 m set (ST_MODE=hc: front, 3/4, profile, top, back, other 3/4): `/tmp/claude-0/s/435046331946/scratchpad/r5_06/hc3.jpg`.
  - Scene shot 5, preview at 0.08/0.5/0.92: `/tmp/claude-0/s/435046331946/scratchpad/r5_06/s5b.jpg`.
  - Final shot-5 frame 96: `/tmp/claude-0/s/435046331946/scratchpad/r5_06/f5b/shot05/0096.png`.
  - Coda check: `/tmp/claude-0/s/435046331946/scratchpad/r5_06/s7b/shot07/0177.png` (compare with `/tmp/claude-0/s/435046331946/scratchpad/r5_06/s7a/shot07/0177.png`, the committed r5 file).
- **Timing.** Final shot 5 frame 96 renders in 54.6 s, inside the 90 s budget. That was measured with a machine load
  of about 10 on 4 cores; the whole run took 361 s including the build.
- **Not done.**
  - The face is better modelled in 3/4, but from the front it is still broad and somewhat mask-like. No overlay
    against the Rhodes Helios head was done.
  - The mane locks are still fairly regular strands, and their jaw-level curls read as small hooks at 85 mm.
  - The eye whites are large at 25 m.

## Shot list (60 s, r5)
| # | Name | Time | Lens | Content |
|---|------|------|------|---------|
| 1 | predawn | 0–8 s | 28 mm | Pre-dawn on the Mandraki west quay: a 14 m truck among galleys moored stern-to, their aphlasta against the dawn, sailors at the stern; the towers and the trihemiolia beyond; gulls cross. |
| 2 | sunrise | 8–15 s | 135→180 mm | Across Mandraki: a crane up and a zoom drift onto the statue (right third) as first light catches it. |
| 3 | harbour | 15–23 s | 200→228 mm | Deck level: the boat drifts and the statue emerges from behind a galley's rigging, above a band of rooftops. |
| 4 | scale | 23–34 s | 15 mm, shift 0.185 | Low (0.6→2.2 m) on the terrace 43–45 m out, a 20° arc: a pilgrim group close to the lens, the 15 m pedestal and the full statue at ~55 % of the frame height. |
| 5 | crown | 34–42 s | 85 mm | A 30° orbit and push-in to the face: the two upswept anastole locks, ribbon locks and the mane to the jaw, 10 pointed rays on a backward-tilted cone over the front (r5b). |
| 6 | reveal | 42–52 s | 35 mm | Pull-back and rise over the temenos, the gridded town and Monte Smith. |
| 7 | coda | 52–60 s | 32→30 mm | Dusk, after c. 226 BCE: a crane down from ZS+17 to ZS+3.2 onto the fallen, patinated body; the head rises against the town; the pedestal at the right edge. |

## Known weaknesses
- In shot 3 the pedestal is not visible, and no galley hull is in frame; the mast reads against the rooftops. At deck level the town rises between the harbour and the temenos.
- From the front, the fan of long rays still recalls a radiate crown (r5: 10 rays over the front 220 deg only). In shot 5 the lip line still reads slightly dark at preview size.
- In the coda, the leg stumps are only at the right edge of the frame.
- Houses are plain boxes with simple openings, and the town is uniform and very dense in the wide shots.
- Ships have simplified hulls and no crew, and the oars are static.
- The fallen body is placed by hand, and a few iron bars may pass through the shell near the rims.
- The pedestal height (15 m) departs from the brief's 12 m, on coordinator review.
- Toolkit request: a contrapposto stance for `make_person`.
- In shot 4 the pilgrims sit low in the frame: holding the 81 m crown and the ground in one 2.39:1 frame puts the horizon near the bottom edge, so the near group shows from the chest up.
- `motion_check` flags shot 4 HEAD from the statue's bounding box; the crown has 0.09+ headroom in the stills.
