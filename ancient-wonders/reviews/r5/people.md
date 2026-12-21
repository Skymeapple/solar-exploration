# people review — round r5

**Method.** I looked at all eight r5 contact sheets and at 2–6× enlarged crops of the full-size stills wherever figures matter (cited as shot/frame). I checked every r4 item against the stills and against the source: `lib/wonders.py` (`set_lean`/`set_stance` L3288–3321, `HAIRLINE_Z` L3324 and the hair trim at L3504ff, the r5 body at L3395ff, `_jaw_and_neck` L3215, the deltoid, forearm and calf at L3801–3843, helmet L3350, `walk` L4096) and the scene files. I used the notes only to find where to look. The new toolkit features work. The waist pivot gives real forward bends with planted legs (01 3/0120, 4/0020). The trapezius slope, deltoid caps and ears read (03 7/0120). The hairline trim takes the hair off the faces (04 3/0020). The conical helmet reads as a helmet (08 6/0018). What now limits the films is cloth (tubes and boards), the faces of the two hero statues, and one new defect on the 05 dynasts.

## 01 Great Pyramid — score 7/10
r4 status: quarrymen lean/mallet: FIXED (4/0020: they bend at the waist, feet stay on the blocks, the mallet head is above the head). Shot-5 mannequins: PARTLY. Overseer: PARTLY (he holds a staff but stands rigid).
- [major] Shot 5/0016–0177: the four walkers are still the closest people in the film (about 1/3 frame height), and they still read as mannequins. The deltoid caps sit like shoulder pads with the arm hanging straight below, so there is a lit gap from armpit to wrist on both sides. The arms are uniform dark rods with no elbow break. The kilt is a straight cylinder with no hip or buttock mass. FIX: (a) in `make_person`, rotate both shoulder pivots +0.06 rad inward (y) and bend the elbows to −0.12 rad when the figure is idle or walking, so the hands sit at the thigh; (b) add a gluteal/hip ellipsoid (0.11, 0.09, 0.1)·s at z 0.92·s under every kilt/skirt, so the cloth follows a pelvis; (c) give the kilt 4 front pleat ridges (the shendyt has a pleated front panel) at 0.004·s.
- [minor] Shot 3/0120, right (x≈1150 in the 2× crop): the overseer stands bolt upright with both arms straight and the staff hanging vertically from a straight arm. FIX: `set_stance(o,'stride')`, staff hand forward (`hold(staff,'front')`, elbow −0.9), with the staff foot 0.3 m ahead of him and his head yawed 20° toward the haulers.
- [minor] Shot 4/0020, bottom right (x≈700, y≈380) and right edge (x≈880): the live strikers caught at mid-swing hold the mallet straight out sideways at shoulder height, so the arc reads as a horizontal sweep. FIX: key the stroke in the sagittal plane only (shoulder y = 0, x from −2.3 to −1.2), and keep the elbow ≥ −0.4 at impact so the mallet comes down in front of the chest.

## 02 Hanging Gardens — score 7/10
r4 status: lady's back panel: PARTLY (it now follows the shoulders and tapers, but the folds don't read). Hoe: FIXED (5/0177).
- [major] Shot 5/0016 (the man and the lady at 2/3 frame height): the courtier's garments are boxes. The short sleeves are rectangular blocks with square ends standing out from the shoulder, and the two fringed shawl wraps are flat horizontal bands with vertical cut edges standing off the body. They read as cardboard layers, not as a wrapped Assyrian fringed shawl. FIX: build the wraps as a spiral, with each band rising 0.12·s across the back from the right hip to the left shoulder (the Neo-Assyrian diagonal), offset only 0.01·s from the robe, with a 0.008·s rolled upper edge. Sleeves: taper 0.07→0.055·s with a rounded hem, angled 15° down from the shoulder line.
- [minor] Shot 5/0016: the lady's white shawl panel is still a smooth, evenly lit slab. The 3 fold ridges in the notes don't show in this light. FIX: raise the ridge depth to 0.012·s, add 2 more, and let the panel's lower 20 % swing ±0.02 rad with her walk.

## 03 Statue of Zeus — score 7/10
r4 status: Zeus eyes: PARTLY. Orans pilgrims: PARTLY (shoulders and hair are better, the cloth is not). Base relief: PARTLY (the Amazonomachy is now varied; the gods are not).
- [major] Shot 6/0084 (the climax close-up): the eyes are still two round black holes in a flat ivory plane. They read as a skull's sockets or a mask. The lids and lash plate in the notes are not visible at this framing: the brow overhang casts no shadow and the eyes have no upper lid edge catching light. The cheeks, nose and mouth are one flat plane, so the face is a board between gold hair and beard. FIX: make the eye opening almond-shaped (corners pointed, 1.0 : 0.4); bring the iris disc forward so it sits 0.002 head-heights behind the lid plane, not deep in a hole; give the upper lid a 0.008-head-height convex roll that catches the key light; push the brow ridge forward 0.025 so it shades the upper third of the eye; add cheekbone masses (±0.012 at 0.3 face width) and nasolabial furrows. Check at the shot-6 camera with the real light.
- [minor] Shot 7/0120 (about 40 % of the frame): the pilgrims' chitons are still boxes. The sleeve is a rounded cap on a vertical slab, with no folds, and the necks are wide cones that make the heads look small. FIX: cross-cutting item 2 (cloth folds); neck base r 0.052·s → 0.046·s.
- [minor] Shot 4/0108: on the god row, 6 of the 8 groups are still frontal pairs or triples of identical columns, and every Greek in the Amazonomachy lunges the same way. FIX: turn 4 gods to ¾ profile, seat 2 of them (Pheidias' base showed the birth of Aphrodite with seated deities), and mirror one Greek duel.
- [minor] Shot 3/0012: the `cropped` hair is still a smooth bowl with a level rim (lib L3447: `dome(0.95, 0.01)`, unchanged). FIX as in r4: lower the nape 0.04·s, add bump noise and sideburns.

## 04 Temple of Artemis — score 7/10
r4 status: himatia: PARTLY (rolled edge and uneven hem added; still flat tan boards from behind, with no drape over the forearm). Veiled women's faces: FIXED (3/0020: skin shows in the opening).
- [major] Shot 3/0020, left figure (x≈40) and centre (x≈260): the himatia are still trapezoid boards with straight sides, hanging from one shoulder to the shins. FIX: cross-cutting item 2.
- [minor] Shot 3/0020, the bull youths (x≈560, 650): the `cropped` bowl hair (as in 03). Several bearded men have a round dark ball at the chin that reads as a muzzle. FIX: shape the beard to follow the jaw, 0.025·s deep with a pointed lower edge, and blend it into the sideburns.

## 05 Mausoleum — score 6/10
r4 status: dynast folds: FIXED (4/0132: varied tubes, the roll buries the hand). Veiled woman's face: FIXED (nose and brow, shadow under the veil).
- [major, new] Shot 4/0132–0243: every male dynast and the charioteer have a white horizontal band across the face at eye level. On the tinted face and under the brown hair it reads as a **blindfold**. The likely cause is `_brow()` (scene L818: a `mats['statue']` ellipsoid 0.055 × 0.016·s at z 1.626·s, which is the eye line), drawn in unpainted marble over a tinted face. FIX: build `_brow` with the face's skin material, raise it to 1.645·s, flatten its y-radius to 0.008·s and sink it 60 % into the head. Check that the `fillet` ring (lib L3554, hz+0.04·s) is not also crossing the forehead.
- [major] Shot 2/0018–0108 (the two walkers at about 1/2 frame height): they are tubes. The woman's head shawl is a bell with a hard horizontal cut at the shoulders and bare orange arms coming out under it; the man wears a sleeveless sack with no himation. A 4th-century Halicarnassian man would wear a himation over a chiton, and a woman would wear a himation drawn over the head. FIX: give him `cloth2` (himation) and her a head-mantle that runs down into the body mantle (no cut), with forearms covered to the wrist.
- [minor] Shot 4/0132: the dynasts all have the same frontal, square stance. FIX: weight on the right leg, left knee forward 0.15 rad and hip tilt 3° on half of them (Mausolus BM 1000 stands in contrapposto).

## 06 Colossus of Rhodes — score 7/10
r4 status: torso: FIXED as to the female read (2/0155: one pectoral plate, linea alba, flatter flanks). Face and hand: PARTLY (lids and level mouth, fingers split; see below).
- [major] Shot 5/0096–0177 (85 mm): the hair is a mass of round tubes of constant radius with blunt rounded ends, coiling over the brow and the ears. It reads as **snakes, a Medusa**, not as Helios' locks. FIX: replace the tubes with flattened S-shaped lock ribbons (width 2.5× thickness) that taper to a point, swept up and back from the forehead (anastole), with 2–3 levels of overlap; no lock end facing the camera.
- [minor] Shot 5/0177: the face is still a wide flat block. The eyes are small and set level with no cheek modelling, so it looks more like a doll than an ideal Hellenistic head. FIX: narrow the face 6 % below the cheekbones; add cheekbone masses and a deeper orbit (0.004·H) at the outer corners; make the lips 15 % fuller.
- [minor] Shot 2/0155 and 6/0020: the rectus is now 4 rows of deep square tiles down to the navel, like a cuirass, and both legs are locked straight and parallel. FIX: 3 rows only, half the groove depth, top row partly under the pectoral plate; give the left leg a 0.1 rad knee bend and the hips a 3° tilt.

## 07 Lighthouse of Alexandria — score 7/10
r4 status: Soter cloak: FIXED (3/0199: tapered, hangs from the shoulder, legs apart). Keeper free arm: PARTLY (in-scene ±0.12 rad swing is too small to read; 4/0199 the arm still looks straight).
- [minor] Shot 3/0108 (centre, about 1/5 frame height): the Triton is a stack of round lumps with a blob head. It reads as a frog or seahorse more than a man-fish. FIX: a human torso (pectoral plate, waist taper to 0.6× chest) on the fish tail, with the head turned to ¾ so a face profile shows against the sky, and the conch raised to the lips with both hands.
- [minor] Shot 4/0199: raise the keeper's swing to ±0.3 rad with the elbow at −0.35, so it reads at preview size.

## 08 Walls of Babylon — score 7/10
r4 status: helmet: FIXED (6/0018 and 3/0199 read as pointed bronze helmets). Quiver: FIXED (tilted, fletched, strapped), but see below.
- [minor] Shot 6/0018: the soldiers face away from the camera, and the quiver top is over their **left** shoulder (screen left). A right-handed archer draws over the right shoulder. FIX: negate the quiver's tilt (−20° → +20° about y) and move the strap to the left shoulder.
- [minor] Shot 6/0018: the trimmed nape curls form a solid black ring round the neck under the helmet, like a neck brace. FIX: break the nape rows into separate curls with 0.006·s gaps and lift the lower row 0.02·s so skin shows below it.
- [minor] Shot 3/0199: the helmets in the moving column are about 1.3× head width and read as large bells. FIX: radius 0.118 → 0.108·s for marching figures.

## Cross-cutting issues (toolkit-level)
r4 status: 1 mannequin body: PARTLY (trapezius, deltoids, tapered limbs, ears, jaw all in lib and visible; hips and arm pose still missing, see 01). 2 waist pivot: FIXED. 3 `cloth2` himation: NOT in lib (only scene work in 04 and 07). 4 contrapposto/`lead()` in lib: NOT.
1. **[major] Garments are single-surface tubes and boards** (01 5/0016, 02 5/0016, 03 7/0120, 04 3/0020, 05 2/0018, 06 7/0177). This is now the biggest gap to documentary quality. FIX in lib: (a) port 04's `drape_mantle()` and 07's `_zeus_himation` into `cloth2` for every figure; (b) give every long garment 4–6 vertical fold ridges with randomised depth 0.006–0.014·s and 2 diagonal folds pulled toward the belt; (c) curve the hem ±0.02·s.
2. **[major] No weight shift anywhere.** Every standing figure and statue in all eight films stands square on two locked legs. FIX: `set_stance(root,'rest', side)` = weight leg straight, free knee 0.15 rad forward, waist pivot roll 3°, shoulders counter-roll −2°; apply it to 40 % of static figures and to all statues (05 dynasts, 06 Colossus, 04 reliefs).
3. **[minor] Idle arms hang dead straight.** FIX: the default idle pose is elbow −0.12 rad, shoulder inward 0.06 rad, hand turned palm-in.

## Scores
| Film | r4 | r5 |
|---|---|---|
| 01 Great Pyramid | 7 | 7 |
| 02 Hanging Gardens | 7 | 7 |
| 03 Statue of Zeus | 7 | 7 |
| 04 Temple of Artemis | 7 | 7 |
| 05 Mausoleum | 7 | 6 |
| 06 Colossus of Rhodes | 6 | 7 |
| 07 Lighthouse | 7 | 7 |
| 08 Walls of Babylon | 7 | 7 |
| **Mean** | 6.875 | 6.875 |
