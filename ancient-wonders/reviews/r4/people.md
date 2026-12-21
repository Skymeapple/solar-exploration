# people review — round r4

**Method.** I looked at all eight r4 contact sheets and at 2–4× enlarged crops of the full-size stills wherever figures matter (cited below as shot/frame). I checked every r3 item against the stills and against the source: the scene files, plus `lib/wonders.py` (`make_person`, `_POSE_ARMS`/`_POSE_HANDS` L3432ff, `_hem_hooks` L3544, `walk` L3593). I used the r4 notes only to find where to look. The toolkit work this round is substantial. Hem hooks, the long-robe stride cap, arm swing, `orans`/`point`/`adore_bab`, open hands and the finer `greek_short` curls are all in lib and work in the stills. Legs no longer show through robes anywhere. What now limits every film is **figure anatomy at close range**: the `make_person` body is still a mannequin, and a few hero figures (the Colossus torso, Zeus's face, the Mausoleum dynasts) still read as wrong.

## 01 Great Pyramid — score 7/10
r3 status: strike pose: PARTLY (legs now show and the arms animate, but see below). Pounder template: PARTLY. Water-carriers: FIXED (3/0144: jar on the shoulder, others turned to the haulers).
- [major] Shot 4/0020, the central floor group (x≈330–460, y≈270–370): the 20–25° lean is applied as a root rotation about the feet (L988–996: `qp.rotation_euler = (lean,0,0)`), so the whole figure tilts like a plank. The pounder's rear leg sticks out into the air behind him, and the lit man in front leans backward with one foot sunk below the block top, as if he were falling off the block. Several other strikers hold the mallet behind the head at full horizontal reach, which reads as a hammer-thrower and not as a mason. FIX: (1) keep the root upright and apply the lean to the torso/waist pivot only (see cross-cutting item 2). Set the front knee to 0.3 rad and the rear leg 0.25 rad back, with both feet on the block top. (2) Top-of-swing mallet arm: shoulder x −2.3 with elbow −1.3, so the mallet head sits above and just behind the head, not out at arm's length behind it.
- [major] Shot 5/0016 → 0177 (the closest people in the film, at about 1/4 frame height): the four figures are artist's mannequins. The shoulders are a flat horizontal bar, the arms are thin dark sticks hanging with a visible gap from the torso, there are no hands, and the head is a smooth pin on a stalk neck (cross-cutting item 1). The official's white sash and broad collar are good.
- [minor] Shot 3/0144, right foreground: the overseer (about 1/3 frame height) stands bolt upright with both arms dead straight. FIX: `hand_on_hip` or hold a short staff (`hold(staff,'front')`), with yaw toward the haulers.

## 02 Hanging Gardens — score 7/10
r3 status: legs through skirts: FIXED. Nape curls: FIXED (5/0177 reads as a curled mass). Arm swing: FIXED (toolkit). Hoe: NOT effective. Back panel: NOT. Shaduf operator legibility: PARTLY (2/0155 shows a jar-carrier at the wall, not a legible operator).
- [major] Shot 5/0016–0177: the lady still reads as a red bottle. The head-shawl is an opaque rounded hood, and the back panel is a rectangular box with vertical sides and a straight hem, ending at the waist. FIX (from r3, not done): taper the panel to ×0.8 at the waist, drop the hem centre 0.05·s in a curve, add 3 vertical fold ridges (wob 0.05), and let the panel's lower edge flare 0.02·s outward. Also put a 0.015·s rolled edge round the face opening, so the hood has a front.
- [minor] Shot 5/0177: the gardener's hoe is still a vertical pole with the blade at the top (x≈410). `rot=(1.1,0,0)` tilts it toward the camera, which is directly behind him, so the tilt is invisible. FIX: `rot=(1.1, 0.7, 0)`, so the shaft crosses the shoulder diagonally in screen space with the blade low behind the opposite shoulder.

## 03 Statue of Zeus — score 7/10
r3 status: beard line: FIXED (6/0084: ivory cheeks, beard below the nostrils, lip shows). Entrants' hair: FIXED (3/0012 cropped). Base relief: PARTLY. Orans angle: FIXED (7/0120).
- [major] Shot 6/0084 (the climax close-up): the eyes are two small black dots with no lids, no brow ridge and no tear-duct line. The face reads as a doll or a ventriloquist's dummy. Chryselephantine eyes were inlaid: a pale stone sclera, a coloured iris and bronze lash plates. FIX: almond eye openings 0.11 × 0.045 of the head height, with upper lids 0.012·head proud, a brow ridge overhanging 0.02, an iris disc of #4A3A28 at 45 % of the opening width with a sclera ring of #CDBD98 around it, and a thin bronze lash line.
- [major] Shot 7/0020–0221 (defocused foreground, but about 40 % of the frame): the praying pilgrims are boxes. The chiton is a rectangular block with the arms coming out of its sides like a robot. The cropped hair is a smooth brown bowl that ends in a level rim above the ears. FIX: cross-cutting item 1 for the shoulders. For `cropped`: lower the nape edge by 0.04·s at the back, taper it to the ears, add a 0.004·s bump noise, and add a 0.01·s sideburn so the hairline is not a hat brim.
- [minor] Shot 4/0108: on the base relief, the gods are still mostly frontal pairs and triples of identical columns. The upper Amazonomachy row is five copies of the same symmetrical "X" duel, so it reads as a stencilled ornament. FIX: make at least 3 different duel groups (lunge vs. kneel, a mounted Amazon, a fallen figure; the code exists in 05's `POSES`), mirror alternate panels, and turn 4 of the gods to ¾ profile.

## 04 Temple of Artemis — score 7/10
r3 status: `raised` fists: FIXED (orans/greet). `greek_short` hair: FIXED (toolkit). Himation drape: NOT (the notes say so). Piper close: PARTLY (not identifiable at preview size in 3/0020).
- [major] Shot 3/0020, foreground: the himatia are still flat tan trapezoid boards hanging off one shoulder (left figure x≈30; centre x≈260). This was the r3 minor; it is now the most visible flaw among the closest figures. FIX (toolkit `cloth2`): see cross-cutting item 3.
- [minor] Shot 3/0020: the three veiled women at the front (x≈120, 340, 410) have faces that are a black slot under the white shawl, so they read as hooded monks. FIX: pull the shawl's front edge back 0.03·s and widen the face opening by 0.02·s. Add a 0.01·s rolled edge so the face catches light.

## 05 Mausoleum — score 7/10
r3 status: dynast forearm and mantle: PARTLY. Kyrbasia: FIXED in source (`kyrbasia()` L1718, felt colours). Dyes: FIXED (6/9 undyed). Leg slit: FIXED (toolkit hooks).
- [major] Shot 4/0132–0243: the dynasts' sling roll and the new front folds are straight, constant-radius white rods, a diagonal and 4–5 verticals. They read as pipes laid over a smooth sheet, not as cloth. The forearm is thicker now but still cylindrical. FIX: give each fold tube a varying radius (0.6–1.4× along its length) and a 0.02·s sideways S-wobble. Sink the tubes 50 % into the sheet and add a matching shadow groove beside each (a negative displacement strip 0.01·s deep). Let the sling roll bulge round the forearm (radius 1.5× there) so the hand is half-buried.
- [minor] Shot 4/0132: the veiled woman's face is a flat white disc with no features at the 85 mm framing. FIX: model a nose ridge and brow (as on the male dynasts) and add a 0.01·s shadow recess under the veil edge.

## 06 Colossus of Rhodes — score 6/10
r3 status: pilgrim clones: FIXED (4/0022–0132: mixed templates, children, staffs, groups, facing pairs). Obliques and pelvis: PARTLY.
- [major] Shots 2/0084–0155 and 6/0020: the torso reads as female and segmented. The pectorals are round, separate mounds with a dark under-shadow, like breasts. Below them the rectus is a vertical row of 3 round buttons, and the deltoids are separate balls. This is the first full view of the hero subject. FIX: flatten the pectorals into one broad plate (depth −40 %) whose lower edge rises toward the armpit (the 03 Zeus recipe in the r4 notes). Replace the button rows with a shallow 3×2 grid of rectangular blocks (depth 0.006 of the height) inside a continuous linea alba groove. Blend the deltoids into the trapezius with a remesh pass.
- [minor] Shot 5/0177 (85 mm): the face is wide and flat and the mouth droops, so it reads as a sulky mask. The saluting hand is a flat paddle. FIX: narrow the lower face 6 %, deepen the eye sockets 0.004·H, and lift the mouth corners slightly (the Rhodes Helios head has parted lips with level corners). Split the fingers on the saluting hand (4 tubes, gaps 0.15 of the finger width).

## 07 Lighthouse of Alexandria — score 7/10
r3 status: keeper bundle: FIXED (4/0199, the bundle rests on the shoulder, hand underneath). Zeus Soter: PARTLY (3/0199: the cloak hangs from the left shoulder, but in silhouette the legs are still nearly parallel and the cloak is a flat slab).
- [minor] Shot 4/0199: the near keeper (about 1/3 frame height) walks with his free arm dead straight at his side. The toolkit swing is suppressed because his other arm is posed by `hold()`. FIX: in `walk()`, still apply arm_deg × 0.7 to the free arm when only one arm is held.
- [minor] Shot 3/0199, 5/0155: Soter's cloak is a constant-thickness board. FIX: taper it to 50 % width at the hem, add 3 vertical fold ridges, and move the free foot a further 0.06 m out to the side so the leg separation reads in silhouette.

## 08 Walls of Babylon — score 7/10
r3 status: adoration pose: FIXED in source (`adore_bab` ×3, L1768–1771; too small to read in 6/0199). Dark faces: PARTLY (hair #2E2018 done; the front views in 3/0199 are mostly from behind, so I cannot verify). Crowd thinning: FIXED (6/0199 left bank breaks up).
- [major] Shot 6/0018 (three soldiers at about 60 % frame height) and 3/0199 foreground: the conical bronze helmet (`_helm`, L1129: base at 1.575·s, r 0.105·s) is swallowed by the `curled_babylonian` hair mass. Only a small dark spike shows on top of a big black hair ball, which reads as an onion dome and not a helmet. FIX: pass `headgear='helmet'` to `make_person`, so the toolkit trims the hair to its single nape row. Then set the cone at base z 1.60·s with r 0.118·s and height 0.21·s, colour #8C6A3A, metallic 1, roughness 0.35, and add a 0.012·s rim band at the brow.
- [minor] Shot 6/0018: the quiver is a 0.65 m untextured brown rod straight down the spine, so it reads as a plank. FIX: tilt it 20° across the back (top over the right shoulder), and add 6 fletched arrow ends (0.01 × 0.06 m) sticking 0.1 m out of the top, with a leather colour #6A4A2E and a strap from the shoulder to the hip.

## Cross-cutting issues (toolkit-level)
r3 status: 1 hem clipping: FIXED. 2 gesture library: FIXED (`orans`, `point`, `adore_bab`, open hands; `raised` is now an open palm). 3 `greek_short`: FIXED. 4 arm swing: FIXED (but see 07). 5 `lead()`/contrapposto in lib: NOT.
1. **[major] `make_person` body is a mannequin at close range** (01 5/0016, 03 7/0120, 07 4/0199, 08 6/0018, 02 5/0177). The shoulders are a level bar, the arms are constant-radius sticks with a gap to the torso, the neck is a stalk, and the head is a smooth egg with no ears or jaw. FIX: (a) slope the trapezius from the neck base (z 1.47·s) to the acromion (z 1.40·s). (b) Put a deltoid ellipsoid (0.06, 0.055, 0.075)·s at each shoulder pivot, overlapping the torso by 30 %. (c) Taper the upper arm 0.045→0.034·s, give the forearm a swell 0.04·s → wrist 0.025·s, and add a calf swell of 0.05·s. (d) Neck r 0.048·s. Add ears (0.012 × 0.03·s ellipsoids) and a jaw angle (scale the head's lower third ×1.08 in x). Visible everywhere a figure is above about 15 % of the frame height.
2. **[major] No waist pivot: leaning tilts the whole stiff figure about the feet** (01 shot 4; also used by the haulers and rowers). FIX: add a `waist` empty at 1.0·s that parents torso, arms and head, and make `lean_deg` rotate it instead of the root. Use `stance=` to set the knees.
3. **[major] `cloth2` himation is still a flat board** (04 3/0020, 06 4/0132, 07 Soter). FIX: give it a rolled upper edge (tube r 0.018·s from the left shoulder diagonally to the right hip), drape it over the left forearm with a 0.1·s overhang, add 4 fold ridges with randomised radius, and a hem that dips 0.04·s at the centre.
4. **Contrapposto / `lead()` are still per-scene.** Move them into lib and use a weight shift on 30 % of static crowd figures (currently every static figure stands on two straight legs).

## Scores
| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7 | 7 |
| 02 Hanging Gardens | 6 | 7 |
| 03 Statue of Zeus | 6 | 7 |
| 04 Temple of Artemis | 7 | 7 |
| 05 Mausoleum | 6 | 7 |
| 06 Colossus of Rhodes | 6 | 6 |
| 07 Lighthouse | 7 | 7 |
| 08 Walls of Babylon | 7 | 7 |
| **Mean** | 6.5 | 6.875 |
