# 06 Colossus of Rhodes: scene notes

Scene: `scenes/06_colossus_of_rhodes.py`. Final check sheet (thumb, stills at 0.15/0.85):
`/tmp/claude-0/s/435046331946/scratchpad/r06_final/sheet.png`. Build takes about 40 s when the machine is idle and about 90 s under load.

## Key decisions
- **Site.** Origin is the pedestal centre on a level terrace at z = 32 m, in the Helios temenos of the upper town. The terrace has stoas on its W and S sides, an altar, a propylon, cypresses and olives. Mandraki is about 450–600 m to the NE, below the statue. The statue is NOT on a mole and does not straddle anything.
- **Statue (the hero).** It is 33 m to the crown and stands on a white marble pedestal. The plan changed from the brief's 12 m to **15 m** on coordinator review; the brief allows 6–18 m. The pedestal has stepped krepis, plinth, mouldings, a 10 × 10 m die and a cornice.
  - **Body.** Built with `W.skeleton_statue`: a dense skin graph for pelvis, abdomen, ribs, chest, clavicles, shoulders, arms, wrists, neck, thighs, knees, calves, heels, balls and toes. Muscle masses are added as ellipsoids aligned to the limb segments (pecs, deltoids, trapezius, lats, serratus, obliques, inguinal ridge, rectus abdominis, glutes, quads, vastus, hamstrings, calves, biceps, triceps, brachioradialis, sternocleidomastoid). Everything is fused by voxel remesh plus light smoothing, so there are no seams.
  - **Head.** A separate, dense sculpted ellipsoid: straight "Greek" nose continuing the forehead, deep-set eyes, level mouth, strong chin, square jaw. Hair is centre-parted with wavy locks lofted as tubes over a scalp cap and fused. The right hand has separate fingers and a thumb.
  - **Pose and crown.** Legs close together with light contrapposto. The right hand shades the eyes. The himation lies over the left forearm and falls in |sin| pipe folds to the plinth as the third support. The crown is a fillet with 9 rays over 150°, reduced to 0.52 × head height on review (the brief says 0.8).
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

## Shot list (60 s)
| # | Name | Time | Lens | Content |
|---|------|------|------|---------|
| 1 | predawn | 0–8 s | 24 mm | Low dolly over the waves NE of the town. A trihemiolia under brailed square sail crosses the dawn glow; merchantmen beyond; Carian coast on the horizon. |
| 2 | sunrise | 8–17 s | 85 mm | Across Mandraki: the sun's first ray slides down the crown and statue while the town stays in shadow. |
| 3 | harbour | 17–27 s | 60 mm | Crane rising over the Mandraki mole and tower. Galleys, merchantmen and ship sheds; the terraced town; the statue on its white base above. |
| 4 | scale | 27–37 s | 18 mm | Worm's-eye: people at the plinth, tilting up past the toes and drapery to the shading hand. |
| 5 | crown | 37–46 s | 135 mm | A 40° orbit around the crowned head against the sky. |
| 6 | reveal | 46–55 s | 35 mm | Pull-back and rise from the statue over the temenos, the gridded town and Monte Smith. |
| 7 | coda | 55–60 s | 22 mm | Dusk, after the earthquake: lower legs on the pedestal, the hollow body broken on the paving. |

## Known weaknesses
- At thumb resolution the face still reads somewhat mask-like. Seen from the side, the rays look like thin fins.
- Houses are plain boxes with no doors, windows or courtyard detail, and the town is uniform and very dense in the wide shots. Monte Smith reads as a low ridge.
- Ships are adequate at mid distance but have simplified hulls, no crew and static oars.
- Shot 3 opens on a fairly plain mole wall, and the near water still reflects strongly at grazing angles, as physics says it should.
- The fallen body is placed by hand. A few interior iron bars may pass through the shell near the rims. The ruin's people are the same pilgrims as in the main scene, which is plausible: Pliny says people came to see it.
- Plate seams barely show at thumb resolution.
- The pedestal height (15 m) and crown-ray length (0.52 head) depart from the brief's suggested values (12 m, 0.8 head) on coordinator review. The verdigris streaks also come from review, against the brief's note.
- Toolkit: no bugs found; all helpers are local (`seg_ell`, `make_ship`, `mat_bronze`, `make_ruin`).
