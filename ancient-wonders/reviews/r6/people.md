# people review — round r6

**Method.** I looked at all eight r6 contact sheets and at 2–4× crops of the full-size stills wherever figures matter (cited as shot/frame). I checked every r5 item against the stills and the source: `lib/wonders.py` (`set_stance`/'rest' L3810–3921, `_drape_rings` L3950ff with `DRAPE_DEPTH = (0.006, 0.014)`, `_mantle_end_bm`, `make_person(stance='auto', drape=True)`), and the scene files (02 `rebuild_sleeves` L838, 02 cistern jar L1295, 06 torso L560ff, 08 `_open_nape`). I used the notes only to find where to look. Both new toolkit features are present. **Drape:** curved, scalloped hems with folds at the hem read on long chitons and robes when the light grazes them (04 3/0020 rear youth; 08 6/0199 women). The `_mantle_end` over the left shoulder reads on the 05 walkers and the 06 crowd (4/0022). The vertical ridges do not read on any near figure in flat or back light: 1–2.4 cm of relief is too shallow. **Contrapposto:** the 'rest' stance is applied, but at preview size it shows almost nowhere. Long garments hide the free knee, and a 0.8 cm hip drop is below one pixel. Only the scene-built contrapposto on the 05 dynasts reads. This round fixed the r5 face problems (Zeus's eyes, the 05 "blindfold", the 06 "Medusa" hair). What still separates these films from documentary quality is cloth on the nearest figures and a few stiff poses.

## 01 Great Pyramid — score 8/10
r5 status: shot-5 mannequins: FIXED as to the major (5/0016: hip and gluteal mass under the kilt, elbows broken, hands at the kilt side, no lit armpit gap; a chest carrier adds variety). Overseer / keeper: FIXED (3/0120: stick held forward in a bent arm). Sagittal mallet stroke: NOT (held back by the coordinator).
- [minor] Shot 4/0020, bottom centre (x≈300, y≈330 in the full still) and right edge (x≈850, y≈330): strikers still hold the mallet straight out sideways at shoulder height. It reads as sweeping, not pounding. FIX (unchanged): key the stroke in the sagittal plane (shoulder y = 0, x −2.3 → −1.2 rad, elbow ≥ −0.4 at impact).
- [minor] Shot 5/0016–0177: the legs below the kilt are uniform dark rods (no calf belly, no knee), with tiny feet. FIX: calf radius 0.052 → 0.060·s at 0.35·s, ankle 0.032·s, foot length 0.15·s on walkers; the r5 calf mass is too slight to show against the shaded sand.

## 02 Hanging Gardens — score 7/10
r5 status: courtier's wraps: FIXED (5/0016: a spiral rising to the left shoulder, close to the robe, fringed). Sleeves: PARTLY. Lady's back panel: FIXED (5 ridges read as pleated linen).
- [major] Shot 5/0016–0177 (courtier, 2/3 frame height, back view): the sleeves still read as **square shoulder pads**. The top ring of `rebuild_sleeves` is open and level at z −0.005·s, so a flat horizontal shoulder line with hard corners stands 2 cm outside the arm on both sides. The thin bare arm then hangs straight from inside it. FIX: start the sleeve 0.03·s lower and blend it into the robe with a shoulder cap: an extra top ring at r 0.045·s that follows the trapezius slope (z falling 0.025·s from neck to shoulder point). Top radius 0.060 → 0.052·s. Pose the arms with the idle default (elbow −0.15 rad, shoulder in 0.06 rad), so the sleeve hangs on the arm instead of framing it.
- [minor] Shot 5/0177, left (the gardener) and 4/0108 (the jar carrier, 1/2 frame height): the short tunics are plain tubes with no drape, the free arm is a straight rod, and the calves are sticks. FIX: give `garment='tunic'` the `_drape_rings` treatment (it is not in the drape list), with depth 0.012–0.02·s; idle-arm default as above.
- [minor] Shot 2/0155 (right, `CisternMan`): the jar sits in front of the head, so the figure reads as **pot-headed**. FIX: `W.hold(jar, p2, 'L', pose='shoulder', offset=(-0.14, 0.04, 0.06))`, or turn the man 180° so the jar is on the far shoulder and his profile shows.
- [minor] Shot 5/0177: the lady's red skirt is a smooth cone. Not one of the drape ridges shows in the back light. See cross-cutting 1.

## 03 Statue of Zeus — score 7/10
r5 status: Zeus eyes: FIXED (6/0084: almond openings, a dark iris against lit sclera, a brow that shades the upper lid; no longer sockets). Pilgrims' cloth: NOT (as seen). Neck base: NOT. God row: FIXED (4/0108: two seated, ¾ turns, stepping legs). Cropped hair: PARTLY (7/0120 the pilgrims have curls; 3/0012 the front man is still a smooth bowl).
- [major] Shot 3/0012 (the three pilgrims walking in, up to 40 % of the frame, back view): the chitons are slabs. The blue one is a rectangle with square shoulders and no fold, and the ochre one is the same. The arms are straight sticks hanging clear of the body. These are the nearest people in the film's interior and they read as shop mannequins. FIX: cross-cutting 1 (deeper ridges); shoulder seams sloped (the chiton top ring follows the trapezius, −0.03·s at the shoulder point); `garment='chiton'` given 2 kolpos folds over the belt (a 0.015·s overhang lip); idle-arm default (cross-cutting 3).
- [minor] Shot 7/0120: the necks are still wide cones, nearly as wide as the head from behind. FIX: neck base r 0.052 → 0.044·s and neck top r 0.040·s; let the trapezius carry the transition.
- [minor] Shot 6/0084: the eyes are about half the natural width (each about 11 % of face width; it should be about 20 %), which gives a small, beady stare. FIX: scale the `ZEUS_ALMOND` opening ×1.35 in width and ×1.2 in height about each eye centre, and keep the iris at 40 % of the new width.

## 04 Temple of Artemis — score 7/10
r5 status: himatia: PARTLY (the toolkit drape is applied and the mantle end lies over the left shoulder, but 3/0020 still shows tan boards). Beards: FIXED (`shape_beard`: they follow the jaw, no muzzle). Bull youths' hair: FIXED (wreaths break the bowl).
- [major] Shot 3/0020, left group (x≈20–140 and 240–300, 1/4–1/3 frame height): the himatia are still flat tan trapezoids from neck to shins, with straight edges and no shadowed folds. It is the same read as r5, because the 1–2.4 cm ridges do not survive the soft front light. FIX: cross-cutting 1. For this shot also add a 0.03·s catenary swag across the front, from the left shoulder to the right hip, as a separate rolled edge (`roll_top` 0.008·s on the overfold), so every mantle has one strong diagonal shadow.
- [minor] Shot 3/0020: the veiled women (x≈130, 330, 740) have pale flat faces with two dark dots and no nose shadow, so they read as masks at this size. FIX: nose +0.006·s forward and a darker skin tint (the veil's shadow should fall on the brow: veil front edge 0.01·s further forward).

## 05 Mausoleum — score 8/10
r5 status: dynast "blindfold": FIXED (4/0132, 0243: no band; eyes, brow and a dark beard read). Shot-2 walkers: FIXED (2/0108: chiton plus himation with the end over the left shoulder; the woman has a mantle and covered forearms). Contrapposto: FIXED (scene build; the free knee and the hip tilt read on 4/0132 left and right).
- [minor] Shot 2/0199, x≈430: a mid-ground figure still wears the toolkit `head_shawl` bell, with a hard rim at the shoulders and orange arms coming out under it. FIX: give that figure the same mantle as the near woman, or drop `head_shawl` from the random headgear pool in this scene.
- [minor] Shot 4/0132–0243: the dynasts' faces are unpainted white ovals between brown hair and beard. Against the painted hair they read as masks. FIX: a pale flesh glaze on the face (`#E8D2B8`, mixed 40 % over the marble), consistent with the painted irises and hair.
- [minor] Shot 3/0096: nearly every woman in the crowd wears a black or dark-brown full mantle over the head, so the crowd reads as modern mourning dress. FIX: draw at most 25 % dark mantles; use madder red, saffron, undyed and blue for the rest.

## 06 Colossus of Rhodes — score 8/10
r5 status: "Medusa" hair: FIXED (5/0096–0177: one sculpted mass of flame-like locks, no tubes, no lock ends facing the camera). Face: PARTLY (the jaw tapers and the lips are fuller, but it is still broad and square). Rectus and locked legs: PARTLY (6/0020: still reads as a 3 × 2 cuirass grid with a deep central groove; the legs read straight and parallel).
- [minor] Shot 5/0177 (the hero close-up): the face is still a wide block with a heavy square jaw, small eyes and a neck almost as wide as the face. It reads as a doll more than an idealised Hellenistic head. FIX: narrow the face 6 % below the cheekbones (as in r5); eye opening ×1.2; neck radius −10 % at the jaw line, with a sternocleidomastoid groove.
- [minor] Shot 6/0020, 2/0155: the linea alba is the darkest line on the torso and the rows are square-edged. FIX: halve the linea depth, round the block corners (falloff 0.6 → 1.0), and increase the left-knee bend to 0.2 rad with a 4° hip tilt so the contrapposto reads at 1/2 frame height.

## 07 Lighthouse of Alexandria — score 8/10
r5 status: Triton: FIXED (3/0108: a human torso with a waist, the tail curling below, the conch raised to the lips; reads as a merman). Keeper arm: FIXED (4/0018 to 0199: the rope arm is bent and changes phase).
- [minor] Shot 4/0199: the other keeper arm (the far one, not holding the rope or a bundle) hangs dead straight. FIX: idle-arm default (cross-cutting 3).

## 08 Walls of Babylon — score 8/10
r5 status: quiver side: FIXED (6/0018: the top is over the right shoulder, the strap is correct). Helmet size: FIXED (3/0199: helmets read as head-sized). Nape ring: NOT (as seen).
- [minor] Shot 6/0018: under each helmet there is still a solid black band as wide as the neck. The shrunken curls of `_open_nape` read as one collar at this distance. FIX: remove the upper curl row too, and show a 0.02·s strip of skin between the helmet rim and a short hair fringe 0.01·s deep, tinted `#2A1E16` (not black).
- [minor] Shot 3/0199 (soldiers at 1/3–1/2 frame height): shields are held out at arm's length, edge-on to the body like carried plates. FIX: in `hold(shield, …)` bring the shield to the forearm (offset 0.08·s outboard of the forearm, face turned 70° toward the front), with the elbow at −1.2 rad, so it covers the left flank.
- [minor] Shot 6/0018: the three guards stand about 0.3 m from the wall, facing it. FIX: turn them 180° (facing the gate passage) or rotate them 90° in profile, and stand them 1.2 m off the wall.

## Cross-cutting issues (toolkit-level)
r5 status: 1 garments as tubes and boards: PARTLY (hems, swags and mantle ends now read; vertical folds do not). 2 weight shift: PARTLY (the 'rest' stance is in lib and applied to about 50 % of idle figures, but it does not read, see below). 3 idle arms: NOT in lib (01 `walker_fix` and 07 are scene workarounds).
1. **[major] Drape relief too shallow to read** (02 5/0177, 03 3/0012, 04 3/0020). `DRAPE_DEPTH = (0.006, 0.014)·s` is 1–2.4 cm. Real wool and linen folds are 3–6 cm deep, and in Cycles soft light anything under about 3 cm vanishes at mid-shot. FIX: `DRAPE_DEPTH = (0.016, 0.032)`, `DRAPE_RIDGES = (5, 7)`, fold width `uniform(0.08, 0.13)` (narrower, so ridges cast shadow), and the trough coefficient 0.35 → 0.6. Add a cavity darken to the cloth material (an AO node, distance 0.05 m, multiplying base colour 0.75–1.0). Apply drape to `tunic`, `short chiton` and `exomis` too (top-to-belt depth ×0.4). Check on 03 3/0012 and 04 3/0020.
2. **[minor] 'rest' contrapposto too subtle.** REST_HIP_DROP 0.008·s and a knee of 0.15–0.25 rad cannot be seen under long garments or at preview size. FIX: REST_HIP_DROP 0.008 → 0.018·s; REST_SHOULDER 0.04 → 0.06 rad; REST_KNEE (0.22, 0.32); and, for long garments, push the hem forward over the free knee (offset the drape field +0.012·s at the free-knee angle from t = 0.5 down) so the bent knee shows through the cloth, as on every Greek statue.
3. **[minor] Idle arms still straight by default.** Move 01's `walker_fix` into `make_person`/`walk` as the default for every free arm: shoulder in 0.06 rad, elbow −0.15 to −0.25 rad (seeded), palm in.

## Scores
| Film | r5 | r6 | Status | Must fix before render |
|---|---|---|---|---|
| 01 Great Pyramid | 7 | 8 | READY | — |
| 02 Hanging Gardens | 7 | 7 | NOT READY | courtier's box sleeves (5/0016–0177) |
| 03 Statue of Zeus | 7 | 7 | NOT READY | pilgrims' slab chitons (3/0012), via cross-cutting 1 |
| 04 Temple of Artemis | 7 | 7 | NOT READY | himation boards (3/0020), via cross-cutting 1 |
| 05 Mausoleum | 6 | 8 | READY | — |
| 06 Colossus of Rhodes | 7 | 8 | READY | — |
| 07 Lighthouse | 7 | 8 | READY | — |
| 08 Walls of Babylon | 7 | 8 | READY | — |
| **Mean** | 6.875 | 7.625 | | |
