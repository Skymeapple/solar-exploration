# structure review — round r4

**Method.** I looked at all eight r4 contact sheets and opened full-size stills, with 2–4× crops, wherever geometry mattered: 01 s1/s3/s4/s5, 02 s2/s4/s5, 03 s4/s5/s6, 04 s3, 05 s4/s6, 06 s1/s3/s5/s7, 07 s1/s3, 08 s4/s5/s6. I checked every r3 item against both the stills and the scene source, not against the notes alone. Numbers quoted below come from the code: `make_ship`/`W.hull` in 06, `horse_statue` in 05, the Zeus feet and hem in 03, and `make_triton` placement in 07. I did not render.

## 01 Great Pyramid — score 8/10
r3 status:
- Buried quarrymen: FIXED. In 4/0020 they stand in 0.7 m channels or on 0.55 m block tops, with legs visible.
- Throne contact: FIXED (the back slab touches the torso in 3/0144).
- Plinth lashing: FIXED. The ropes are in front of the throne.
- [minor] **Shot 4, 0020: the half-cut blocks read as identical freestanding boxes set on a flat floor, not as stone still bound to bedrock.**
  - What is wrong: they are all the same size, with razor edges and no trench marks. The channel floors are the same flat plane as the open floor.
  - FIX:
    - Vary the block size ±12 %.
    - Bevel the top edges by 3 cm.
    - Sink the channel floors 0.1 m below the surrounding floor, with a rough displaced bottom (noise 0.05 m).
    - Leave 2–3 blocks with only two sides channelled.
- [minor] **Shot 1, 0096: the sweep oars amidships appear to come out of the hull planking below the gunwale.** FIX: start each oar loom 0.1 m above the gunwale line, at a thole block (0.15 m cube), so it pivots over the rail.

## 02 Hanging Gardens — score 8/10
r3 status:
- Saw-toothed palm trunks: FIXED (5/0096: smooth 0.32–0.44 m trunks with fine leaf-base texture).
- Shaduf counterweights: FIXED (2/0155: smooth clay lumps).
- Card shrubs and faceted crowns: PARTLY.
- [minor] **Shot 5, all stills: the near-left crown (x 0–130 in 0096) is still built from large flat triangle cards.** The cypresses and shrubs on the right still read as stacked smooth balls. The ground-cover masses (x 40–330, y 310–400) are pillow-shaped blobs with no leaf breakup.
  - FIX:
    - Cull or replace with `crown='lobed'` every crown within 4 m (not 3 m) of the shot-5 path. The near fig is 3.1 m away, so the r4 cull caught nothing.
    - Displace the ground-cover blobs (noise scale 0.15, strength 0.08) and scatter 30 % leaf cards over them.

## 03 Statue of Zeus — score 6/10
r3 status:
- Feet: PARTLY.
- Lap himation: PARTLY.
- Base relief: PARTLY.
- Lion mane: PARTLY (locks now, but the head is still lumpy).
- Gold beard: FIXED (6/0084: ivory cheeks show between the eye and the beard).
- [major] **Shot 4, 0018–0199 (top of frame, 9 s): the feet still read as ivory bells on a gold block.**
  - What is wrong: the camera looks straight at the toe ends. What shows is a smooth flaring dome over the sandal with tiny dot-like toes. The dorsum, the toe separation and the big toe do not read, and the shin above is a short egg between the hem folds.
  - FIX:
    - Make the toes read from the front: big toe radius 0.016 U, other toes 0.011 → 0.008 U, standing 0.006 U proud of the wedge's front face.
    - Splay the toes 4° apart and set them 0.004 U apart.
    - Drop the wedge's front half-height to 0.008 U, so a toe line breaks the silhouette.
    - Raise the hem 0.03 U at the shins, so the ankle and the instep (≥ 0.05 U of ivory) are visible.
- [major] **Shot 5, 0132/0243: from below, the lap himation is still a stiff, smooth gold tablecloth.**
  - What is wrong: the knees are two domes, and the hammock sag between them opens a black cavity (0132, x 480–560, y 230–280). The front fall is a flat sheet with only shallow ridges.
  - FIX:
    - Fill the cavity: clamp the between-knee sag to ≤ 0.04 K below the knee-crown line, and close the underside with a back-facing cloth panel.
    - Increase the fall-fold depth to 0.04–0.07 K, with alternating ridge widths (0.05/0.09 K).
    - Add 2 diagonal tension folds from each knee toward the shins.
- [minor] **Shot 4, 0108: base relief.** The figures are now grouped and overlapping (improved), but they are all still frontal columns. The Helios chariot horse is about 60 % of a standing figure's height, so the animal is under-scaled. FIX: scale the chariot group 1.6× to span two slots, and turn every other figure three-quarter (narrow to 0.74).
- [minor] **Shot 5, 0022: the footstool Amazonomachy panels show one mirrored pair repeated, with the shield as a protruding sphere.** FIX: flatten the shields to discs (depth 0.3 × radius), break the mirror symmetry by offsetting one figure 0.1 panel-widths, and alternate two compositions.

## 04 Temple of Artemis — score 9/10
r3 status: altar-court posts FIXED (3/0120: round shafts with base and abacus, no longer balusters).
- [minor] **Shot 3, 0020: the altar fire is built from hard-edged orange prisms that read as crystals.** FIX: replace it with 5–7 curved, tapering tongue meshes (subsurf 2, smooth shading), add a noise displacement of 0.05 m, and use an emission gradient fading to alpha at the tips.

## 05 Mausoleum — score 7/10
r3 status:
- Horses: PARTLY. The jowl and withers are added, and the hooves now clear the plinth (6/0199), which is good.
- Mantles: PARTLY. The roll and folds are added; the curved hem and solidify are not done.
- [major] **Shot 6, 0108/0199: the quadriga horses still read as chess knights or toys.**
  - What is wrong with the legs: they are uniform stilts. The forearm is radius 0.11 at z 1.0, but the chest underside is at z 0.93, so the leg plugs into the barrel with no shoulder or elbow mass. The hind thigh is r 0.2 falling straight to a 0.085 gaskin, so there is no hindquarter.
  - What is wrong with the head and neck: the neck rises nearly vertically (0.6,1.52 → 0.9,2.0), and the head hangs plumb, like a seahorse.
  - FIX:
    - Add a shoulder/upper-arm ellipsoid (0.30, 0.13, 0.20) at (0.40, ±0.15, 1.10), rotated −25° about Y.
    - Forearm root r 0.14 → 0.08 at the knee.
    - Hindquarter ellipsoid (0.34, 0.16, 0.30) at (−0.55, ±0.12, 1.05).
    - Second thigh: r 0.17 to the stifle, gaskin r 0.11.
    - Move the neck-mid joint to (0.82, 0, 1.78) and the poll to (1.0, 0, 1.98), and put the muzzle at (1.32, 0, 1.62), so the head sits at about 45°.
    - Arrange the team abreast: equal x, y spacing 0.55 m.
- [minor] **Shot 4, 0132: the mantles still end in straight horizontal hems and board-flat panels.** FIX (r3, still open): a curved hem (±0.06 m), a 0.025 m solidify with a rounded rim, and diagonal folds 0.02 m deep.

## 06 Colossus of Rhodes — score 7/10
r3 status:
- Hair cap over a flat face: NOT fixed (5/0096: a nest on a mask with a hard crease, and a ball deltoid).
- Ruin thighs: FIXED (tears and armature in 7/0177).
- Galley mast in the town (shot 3): NOT fixed, deliberately. The houses were removed and the mast still rises from the roofs; the stated reason is accepted, but it still reads as odd.
- [major] **Shot 1, 0096–0177 (new in r4, because the near galley now enters frame right): the aphlaston floats.**
  - What is wrong: in `make_ship`, the stern ornament starts at (−L/2, 0, top + 1.0), which is 2.47 m above the waterline for L = 30. But `W.hull` with `ends='ram'` puts the stern gunwale at about z −0.08 (rise 0.45 + d 0.63 − 1.155).
  - So the curl hangs about 2.5 m over empty water, detached from the hull (crop at x 700–720, y 240–290). The merchant `cheniskos` has the same fault: its base is at top + 0.6 ≈ 1.58 m against a stern gunwale at about 0.
  - FIX:
    - Root both posts inside the hull: first tube point at (−L·0.44, 0, top − 0.6), second at (−L·0.50, 0, top + 0.2), then the curl.
    - Or raise the stern with `ends='upswept'`-style rise for t < 0.15 on galleys.
    - Assert that the post's lowest vertex is within 0.1 m of the hull mesh.
- [minor] **Shot 1, 0177: the near galley's hull is a 0.3 m dark sliver at the waterline.** The 1.5 m freeboard the bulwark boxes imply does not show. FIX: drop `h.location.z` for galleys to −depth·0.35, or raise the bulwark strake to 1.4 m high, so the side reads.
- [minor] **Shot 5: hair, face and deltoid (r3 item, open).** FIX as in r3: a 0.004 voxel remesh band along the hairline, and the deltoid fused with 2 smoothing passes.

## 07 Lighthouse of Alexandria — score 8/10
r3 status: thin Tritons FIXED (radii ×1.3; 3/0108: the corner Tritons have real torsos).
- [minor] **Shot 3, 0108: the near-corner Triton, seen exactly in profile, reads as a gold seahorse or S-hook.** FIX: rotate the corner instances by an extra 25° toward the camera side (`face_rot` + 0.44 rad), so the torso and raised arms read in three-quarter view.
- [minor] **Shot 1, 0018: the foreground shore boulders (x 660–960, y 310–400) are smooth low-poly blobs with faceted silhouettes.** FIX: subdivide to level 2, displace them with Voronoi crack noise (scale 0.4, strength 0.15), and bevel the edges.

## 08 Walls of Babylon / Ishtar Gate — score 7/10
r3 status:
- Mušḫuššu: PARTLY. The legs and forearms are now feline and sturdy, the hind talons read, and the brick joints run through the relief in register with the wall courses (good).
- Door leaves: FIXED (6/0018: angled off the wall).
- [major] **Shot 5, 0014–0155 (the hero close-up): the head and pose still read as a cartoon dog with a duck bill.**
  - What is wrong:
    - The head is a straight cone ending in a round orange ball.
    - There is no snake jaw line or gape, and no forked tongue.
    - The single horn stands bolt-upright like an antenna.
    - All four legs are vertical and parallel (no stride).
    - The barrel is a constant-radius sausage from chest to haunch.
  - FIX:
    - Head: a flattened serpent wedge (width 0.6 × height), with a 0.01 m jaw groove from the snout to below the eye.
    - Snout: a blunt cap instead of the ball, and a 0.05 m forked tongue.
    - Horn: swept back 55° from vertical, with its curl tip forward.
    - Stride: set the near foreleg forward 0.12 m and the far hind leg back 0.10 m.
    - Body: taper the loins to 0.8× the chest radius.

## Cross-cutting issues (toolkit-level)
- **Attachment checks are still missing.** Floating posts (06), and the oar loom through the hull (01). Add `W.assert_contact(part, base, tol=0.05)` at build time for ship posts, oars, statue extremities and acroteria.
- **Hero sculpture is still built from loose primitives.** Zeus's feet, the Mausoleum horses, the mušḫuššu head and the Colossus hairline all fail at close range for the same reason: masses do not flow into each other. A shared `W.limb()` loft (root swell → joint → extremity) plus one voxel remesh per figure would fix several films at once.
- **Close-range LOD.** Anything within about 4 m of a camera path (02 crowns, 07 boulders, 01 quarry blocks) needs subdivision, bevel and displacement, not base primitives.
- **Profile-read check for instanced statues.** Several sculptures read only from one side (07 Tritons, 05 horses abreast vs. echelon). Check each hero instance from the actual shot camera and rotate it for a three-quarter read.

| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7 | 8 |
| 02 Hanging Gardens | 7 | 8 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 9 | 9 |
| 05 Mausoleum | 7 | 7 |
| 06 Colossus of Rhodes | 8 | 7 |
| 07 Lighthouse of Alexandria | 8 | 8 |
| 08 Walls of Babylon | 7 | 7 |
