# 06 Colossus of Rhodes: scene notes

Scene: `scenes/06_colossus_of_rhodes.py`. Final check sheet (thumb, stills at 0.15/0.85):
`/tmp/claude-0/s/435046331946/scratchpad/r06_final/sheet.png`. Build takes about 40 s when the machine is idle and about 90 s under load.

## Key decisions
- **Site.** Origin is the pedestal centre on a level terrace at z = 32 m, in the Helios temenos of the upper town. The terrace has stoas on its W and S sides, an altar, a propylon, cypresses and olives. Mandraki is about 450–600 m to the NE, below the statue. The statue is NOT on a mole and does not straddle anything.
- **Statue (the hero).** It is 33 m to the crown and stands on a white marble pedestal. The plan changed from the brief's 12 m to **15 m** on coordinator review; the brief allows 6–18 m. The pedestal has stepped krepis, plinth, mouldings, a 10 × 10 m die and a cornice.
  - **Body.** Built with `W.skeleton_statue`: a dense skin graph for pelvis, abdomen, ribs, chest, clavicles, shoulders, arms, wrists, neck, thighs, knees, calves, heels, balls and toes. Muscle masses are added as ellipsoids aligned to the limb segments (pecs, deltoids, trapezius, lats, serratus, obliques, inguinal ridge, rectus abdominis, glutes, quads, vastus, hamstrings, calves, biceps, triceps, brachioradialis, sternocleidomastoid). Everything is fused by voxel remesh plus light smoothing, so there are no seams.
  - **Head.** A separate, dense sculpted ellipsoid: straight "Greek" nose continuing the forehead, deep-set eyes, level mouth, strong chin, square jaw. Hair (r2): Rhodian-coin anastole, see "r2 changes". The right hand has separate fingers and a thumb.
  - **Pose and crown.** Legs close together with light contrapposto. The right hand shades the eyes. The himation lies over the left forearm and falls in |sin| pipe folds to the plinth as the third support. The crown (r2): a fillet buried in anastole hair, with 13 rays all round (360°) of about 0.47 head height.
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

## Shot list (60 s, r2)
| # | Name | Time | Lens | Content |
|---|------|------|------|---------|
| 1 | predawn | 0–8 s | 30 mm | From inside Mandraki, between the two mole towers: a trihemiolia rows out (sail furled) toward the dawn glow over Caria; gulls cross near the lens. |
| 2 | sunrise | 8–18 s | 150→165 mm | Across Mandraki: first light on the statue, which sits on the right third; the town below stays in the Carian mountains' shadow. |
| 3 | harbour | 18–25 s | 120 mm | From high on the St Nicholas mole: the statue large above the rooftops of the terraced town, on the left third. |
| 4 | scale | 25–36 s | 15 mm | Low among the pilgrims at the krepis, then crane up and back until the statue fills the frame. |
| 5 | crown | 36–42 s | 85 mm | Three-quarter orbit from the statue's right, slightly below: the face, the anastole, the sunburst rays, the hand shading the eyes. |
| 6 | reveal | 42–52 s | 35 mm | Pull-back and rise over the temenos, the gridded town and Monte Smith. |
| 7 | coda | 52–60 s | 24 mm | Dusk, after c. 226 BCE: a slow crane DOWN onto the fallen body, with the stumps on the pedestal behind (not a pull-back). |

## Known weaknesses
- At thumb resolution the face still reads somewhat mask-like. From the front, a ring of rays inevitably recalls the Statue of Liberty, and the anastole is partly hidden behind the shading hand in shot 5. From the front, the raised forearm can still read a little like a salute.
- The coda's last frames crop the fallen head slightly at the bottom edge. Shot 3's statue is small in frame: it is a context shot.
- Houses are plain boxes with no doors, windows or courtyard detail, and the town is uniform and very dense in the wide shots. Monte Smith reads as a low ridge.
- Ships are adequate at mid distance but have simplified hulls, no crew and static oars.
- Shot 3 opens on a fairly plain mole wall, and the near water still reflects strongly at grazing angles, as physics says it should.
- The fallen body is placed by hand. A few interior iron bars may pass through the shell near the rims. The ruin's people are the same pilgrims as in the main scene, which is plausible: Pliny says people came to see it.
- Plate seams barely show at thumb resolution.
- The pedestal height (15 m) and crown-ray length (0.52 head) depart from the brief's suggested values (12 m, 0.8 head) on coordinator review. In r2 the verdigris was removed from the standing statue, as the director decided.
- Toolkit: no bugs found; all helpers are local (`seg_ell`, `make_ship`, `mat_bronze`, `make_ruin`).
