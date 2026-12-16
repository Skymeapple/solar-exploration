# Review, pass 3: human figures (dress, society, character art and animation)

Reviewer role: historian of Ancient Near Eastern dress and daily life, and character-animation supervisor.

**Evidence.** I used the pass-3 sheets `s3_shadufs.jpg` and `s5_summit.jpg`, and raw frames `shot4/f0024` (t=38.0), `f0132` (42.5), `f0180` (44.5) and `f0252` (47.5), plus `shot2` at t = 20.0, 22.5 and 24.5. I rendered 24 diagnostic stills on port 8266 from the current source. I also re-ran the pass-2 numeric probe on all 11 shaduf operators: the distance from each hand to the rope or bucket rim, every 0.25 s from 18.5 to 27.5 s. All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev3_figures/`:

| file | what it shows |
|---|---|
| `crops/s5_252.png`, `crops/s5_24.png`, `crops/s5_180_zoom.png` | the royal party in the film, enlarged 2–3x |
| `crops/s3_20.0.png`, `crops/s3_22.5.png`, `crops/s3_full_22.5.png` | shaduf operators in the film |
| `out/a01_party_front_t44`, `out/a23_party_back_t44` | the party from the front and the back |
| `out/a02_king_head_t44`, `out/a03_king_head34_t44`, `out/a04_queen_head_t44` | faces, beards, eyes, the king's cap, the queen's veil |
| `out/a05_queen_side_t44`, `out/a08_whisk_t44`, `out/a07_lyrist_t44` | the queen in profile, the fly-whisk eunuch, the lyrist and a guard |
| `out/a11_feet_t43` | hems and sandals |
| `out/a12..a14_op3_t20/22.5/24.5`, `out/a15/a16_river_t20/23`, `out/a24_ops_wide_t22` | shaduf operator 3 and the river operator through one cycle |
| `out/a17_hoe_t20`, `out/a20_woman_t5`, `out/a21_driver_t5` | a gardener hoeing, the woman with a jar and a guard, the donkey driver |
| `probe/probe.js` | the operator-contact probe; its output is quoted in the table under pass-2 finding N1 |

(Views a06, a09, a10, a18, a19 and a22 were blocked by posts or foliage. They added nothing.)

## Scores

| | criterion | pass 1 | pass 2 | pass 3 |
|---|---|---|---|---|
| a | costume accuracy by social role | 4 | 7.5 | **8.5** |
| b | hair, beards, grooming | 5 | 6 | **7** |
| c | props, activities, social plausibility | 4 | 6 | **8** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | 5.5 | **6.5** |
| e | animation believability | 3 | 6 | **7.5** |
| f | anachronism and cultural correctness | 5 | 7.5 | **8.5** |
| | **overall** | **4** | **6.5** | **7.5** |

**Justification**
- **(a) 8.5.** Gains since pass 2:
  - The rosettes are now round on every lathe garment: the king's robe, the queen's robe and the cap (`a01`, `a04`, `s5_180_zoom`). The streaking is gone.
  - The king has long sleeves to the wrist.
  - Fringed diagonal shawls are on every male elite.
  - The parasol has a domed canopy with a tassel fringe.
  - The musicians are dressed correctly: a bearded courtier with a fillet plays the harp, and a beardless eunuch in red plays the lyre.

  Points lost:
  - The queen's and the attendant's mantles are ochre-gold (0xc9a050, 0xb89a5c). Where they frame the face they read as **long blonde hair** at film scale (N11).
  - The parasol's red rear flap, the red pole area and the king's tall red cap stack into one red column (N12).
- **(b) 7.** The eyes are fixed: dull almond eyes outlined in kohl, with a flat iris (`a02`, `a04`). They read as Mesopotamian, not as goggles. The beard is now one textured block, so the grille is gone. But it starts at y 0.078, only about 1.5 cm under the nose tip. That blacks out the whole lower face, mouth included. With the full-height sideburn boxes it still reads as a **black balaclava** in close views (`a02`, `a17`) and as a dark muzzle at film scale (N13). At close range the curl arcs read as rows of the letter "c".
- **(c) 8.** These were the biggest wins:
  - The shaduf operators now hold the rope for **73–78 % of the cycle** on the stair shadufs and 57 % on the river shaduf. In pass 2 the figures were 25 % and 0 %.
  - The vertical angular harp and the lyre are present and played.
  - A eunuch carries a fly-whisk.
  - One courtier stops and gestures.
  - The king's staff now reaches the floor and is gripped at the chest.

  Points lost:
  - During swing and pour (u ≈ 0.55–0.77), operators turn their backs on their own bucket (`a13`).
  - The queen walks empty-handed. The Ashurbanipal garden relief, the dossier's own reference, gives the royal women a cup or a flower.
  - The priest still stands alone with his bowl.
- **(d) 6.5.** The faces now read. Still weak:
  - The arms are cylinder pipes and hang straight down on most walkers (`s5_180_zoom`: the king, queen and courtiers all have their arms at their sides).
  - The jaw sphere makes a lighter blotch around the mouth on beardless faces (`a04`).
  - Labourers' bare feet are 20 cm skin boxes, and the guards' heel caps read as clogs (`a07`, `a16`).
- **(e) 7.5.** The party now walks toward the camera for the whole shot, staged over about 5 m of depth. Cour2 decelerates, turns and points. The musicians pluck at 3–4 Hz. The operators haul hand over hand on the return. The walk still has no visible weight shift, the hanging arms barely swing (`swing` 0.14 for elites), and the whisk is rigid (N14).
- **(f) 8.5.** The parasol no longer looks Chinese, and nothing anachronistic remains in dress or props. What still reads wrong culturally is the blonde-looking veil (N11) and, to a lesser degree, the red column (N12).

---

## Status of pass-2 findings

| # | finding | status | evidence and notes |
|---|---|---|---|
| N1 | Shaduf operators idle for most of the cycle; river operator never touches the rope | **Fixed (target met on 10 of 11)** | The probe gives the fraction of samples with both hands within 0.12 m of the rope or rim. Stair shadufs 1–10: 0.76, 0.73, 0.76, 0.76, 0.78, 0.62, 0.70, 0.76, 0.78, 0.73. River shaduf 0: **0.57**, against 0.00 before. Contact is lost only for u ≈ 0.53–0.78, the swing and pour, when the bucket is 1.0–1.6 m beyond reach. That is physically honest. On film (`s3_20.0`) the men lean and grip the rope. Remaining: the river operator's off-rope window is longer (u 0.47–0.80), and nobody watches the pour (N15). Shaduf 6 is at 0.62. |
| N2 | Beards read as a grille | **Mostly fixed** | Single tapered block with `beardTex` curl rows, a curl edge on the king, and no proud ridges (people.js 231–245). New problem: the block starts too high and blacks out the mouth (N13). |
| N3 | Rosettes smeared into streaks | **Fixed** | `even()` resamples the skirt, bodice, mantle and parasol profiles (people.js 111, 191–194, 274). The dots are round in `a01`, `a04` and `s5_180_zoom`. |
| N4 | Parasol reads as Chinese | **Mostly fixed** | Domed 0.46 m canopy 0.37 m high, knob finial, alpha tassel fringe, 0.42 × 0.7 flap. The pole now rises behind the king's right shoulder. New problem: from the front camera the red flap stacks with the red cap into a column (N12). |
| N5 | "Googly" eyes | **Fixed** | Sclera 0xb3a184 flattened, iris z-scale 0.35, kohl upper and lower lids (people.js 216–221). `a02`, `a04`. |
| N6 | Curtain-call line-up; missing musicians and fly-whisk | **Fixed** | Start x is spread from 34.0 to 39.2. Cour2 stops and gestures (main.js 169–180). Harpist and lyrist by the pavilion (main.js 185–187), and a whisk eunuch (cour1). In `f0252` the depth reads well. |
| N7 | Floating sceptre, akimbo hand, short sleeves | **Fixed** | Staff at (0.24, 0, 0.26), hold at 1.12. Forearm sleeve `s2` with the skin hidden (people.js 294–297). |
| N8 | Sandal soles read as planks | **Fixed** | Sole 0.2, colour 0x6a4a30, woman's stride 0.7. Soles barely show in `a11`. |
| N9 | Hip seam gap | **Fixed** | The bodice laps over the skirt from 0.82 with a +5 mm flare. No gap in `a17`. |
| N10 | Coracle oars not held | **Fixed (code)** | `rig.holdOar` is called from fauna.js 326. Not checked on film: the boats are a few pixels tall. |

---

## New findings

### N11. MAJOR (cheap): the queen's and the attendant's veils read as long blonde hair (s5, 40–48 s)
**Evidence:** `s5_180_zoom` (t=44.5) and `crops/s5_252.png` (t=47.5). Both women's faces are framed by a smooth ochre-yellow hood that falls past the shoulders. At film scale it is indistinguishable from long fair hair. `a04` shows why: the hood (0xc9a050 for the queen, 0xb89a5c for the attendant) is lit warm by the low sun and has no edge trim along the face opening. The only hair is a thin dark fringe sliver.

Historically this is a bad misreading. Mesopotamian women are shown dark-haired, and the veil was a mark of a married woman's status (Middle Assyrian Laws A §40).

**Fix:**
- In main.js 163, set the queen's `veil: 0xe3dccb` (bleached linen) with `veilTrim: 0x8e2a20`.
- In main.js 167, set the attendant's `veil: 0x8a6e52` (undyed brown wool).
- In people.js (female branch, around 272–273), add a 2 cm trim band along the hood's face edge: a `LatheGeometry` strip over the same phi range with radius `hp + 0.004`, in `std(opts.veilTrim)`. The cloth then has a visible edge.
- Enlarge the hair fringe `fr`: phiLength π·0.8, thetaLength π·0.26. Dark hair then shows at the temples inside the hood.

### N12. MODERATE: the parasol flap, the pole and the king's cap stack into one red column (s5, whole shot)
**Evidence:** In `s5_180_zoom`, `crops/s5_252.png` and `a01`, the 0.42 × 0.7 red flap (0x7a2a20) hangs directly behind and above the king's 0.3 m red cap (0x7a2a22). Seen from the front camera they merge into a red tower about 1 m tall that seems to grow out of his head.

On the Assyrian reliefs the flap is a side-view device. It falls behind the king's shoulders and is not seen face-on above the crown.

**Fix (people.js, parasol branch):**
- Make the flap `PlaneGeometry(0.36, 0.45)` and colour it like the canopy (0xb88a4a) with the red trim: `garmentTex(0xb88a4a, 0x8e2a20, { q: 0.6 })`.
- Move the flap to `position.set(0, -0.17, -0.45)` with `rotation.x = 0.18` so it falls away from the king.
- In main.js 166, set `parasolOffset: 0.32`. The pole and canopy centre then sit visibly to the king's right and do not sit on his crown line.
- Optionally give the king a cap of a different red from the flap: 0x6a1e1a, a darker madder.

### N13. MODERATE: the beard covers the mouth, giving a balaclava face (all bearded men)
**Evidence:** In `a02` and `a03` (the king) and `a17` (a gardener), the beard block's top is at `top = 0.078`, with the moustache at 0.07 and the nose tip at about 0.085. Everything below the nose is black, the 0.13 m sideburn boxes run up to the temples, and the face reads as masked.

On the Nabonidus stele and the Assyrian palace reliefs, the cheeks above the beard line are bare. The moustache sits over a visible lower lip, and the beard begins under the lip.

**Fix (people.js 231–245):**
- `top = 0.058`.
- Make the moustache `BoxGeometry(0.075, 0.014, 0.025)` at y 0.072 and z 0.103, with its ends curled down: two `SphereGeometry(0.008)` at x ±0.04, y 0.066.
- Keep `mouth` visible: delete `mouth.visible = false`. Move it to y 0.062 as a lower-lip strip, `BoxGeometry(0.03, 0.007, 0.01)`, coloured 0x6a3428.
- Sideburns: `BoxGeometry(0.024, 0.09, 0.08)` at (±0.083, 0.085, 0.02), so the cheek above y 0.13 shows skin.
- In `beardTex`, replace the open arcs with filled spirals: draw `ctx.arc(x, cy, rad, 0, 2π)` filled with 0x3a2a1e, then a 1 px dark dot centre. This stops the "cccc" lettering read at close range.

### N14. MINOR: elites walk with their arms dead at their sides; the whisk is rigid
**Evidence:** `s5_180_zoom` and the sheet from 43.75 to 47.75: the queen, the attendant and cour2 (before he stops) walk with straight, hanging arms. `swing = 0.14` and the elbow stays at -0.22 to -0.32. The whisk's nine strands are stiff cones splayed like a fan of sticks (`a08`).

**Fix:**
- In `walkCycle`, set the female elite pose to: left forearm across the waist, `solveArm(aL, toUpper(new V3(0.02, 1.02, 0.16)), POLE_L)`. Give the queen a flower held up in the right hand: add a `prop: 'flower'` option (stem `CylinderGeometry(0.004, 0.004, 0.25)` plus a 3-cone lotus head in 0xe8d8b0, held at `hold.R = (-0.16, 1.25, 0.25)`). Ashurbanipal's queen holds a flower or cup in the garden relief.
- For male elites, use `swing = 0.2` and bend the elbow to -0.35.
- Whisk: use 16 strands of `CylinderGeometry(0.003, 0.001, 0.32)`. Make their droop a function of t, `rotation.x = 0.4 + 0.12 * sin(2π·0.9·t + k)`, and give the stick a slow side-to-side flick, ±0.25 rad at 0.6 Hz, about the forearm axis.

### N15. MINOR: during swing and pour the operators turn their backs on their bucket
**Evidence:** In `a13` (op 3, t=22.5, u≈0.65) the operator faces the river with his arms down while the bucket empties behind his left shoulder. Every operator does this for about 25 % of the time, and at film scale (`s3_22.5`) the idle ones read as statues.

**Fix (`operateShaduf`, people.js 318–344):**
- When `w < 0.5`, blend the root yaw toward the bucket: `const yB = Math.atan2(bk.x - S.x, bk.z - S.z); rig.g.rotation.y = lerp(rig.g.rotation.y, yB, 0.7 * (1 - w))`.
- Set `rig.head.rotation.y` to clamp the remaining angle to ±0.9.
- Put the arms in a ready pose: `aR.sh.rotation.x = -0.6`, elbow -0.9, so the hands are at chest height ready to catch the returning rope.
- River operator: move the stand 0.25 m toward the dip point (`stand = V3(qx - 2.9, platformY, D.z + 0.3)` in `makeShaduf`) to lift his contact from 0.57 to about 0.7.

### N16. MINOR (shared with architecture): the operators' mud-brick steps read as plinths in s3
**Evidence:** In `crops/s3_22.5.png` and `s3_full_22.5.png`, each operator stands on a 2.1 m block seen end-on. Together with N15 the figures read as statues on pedestals. **Fix:** in the `makeShaduf` stair branch, widen the treads to the west with `x0 = stand.x - 0.8`, and add a fourth low tread at `[-2.8, -2.45, STEP_H / 6]`, so the step outline reads as a stair from the s3 camera.

### N17. LOW: the jaw sphere blotches beardless faces; the feet are boxes
- In `a04`, the jaw sphere (`SphereGeometry(0.07)` at z 0.035) breaks the skull surface and shades as a lighter patch around the mouth. **Fix:** set `jaw.scale = (0.92, 0.75, 0.9)` and `position.z = 0.025`, so it sits inside the skull except at the chin.
- The bare labourer feet (`BoxGeometry(0.08, 0.055, 0.2)`) and the guards' heel caps (0.05 tall) read as clogs in `a07` and `a16`. **Fix:** taper the foot. Scale the front 4 vertices x by 0.8 and y by 0.6, and lower the heel cap to 0.03.

---

## Top-6 prioritised fixes
1. **De-blond the women (N11).** Queen veil 0xe3dccb with red trim, attendant 0x8a6e52, a trim band on the hood edge, and a larger dark hair fringe. Cheap, and visible in every s5 frame from 40 s.
2. **Break up the red column (N12).** Make the parasol flap 0.36 × 0.45 in canopy colour, tilt it back 0.18 rad, and set `parasolOffset` to 0.32.
3. **Uncover the mouth (N13).** Beard `top` 0.058, a visible lower lip, a narrower moustache with curled ends, shorter sideburns, and filled curl spirals in `beardTex`.
4. **Bring the arms to life in s5 (N14).** Female elites fold the left forearm at the waist, and the queen holds a lotus. Male elite `swing` 0.2. The whisk strands sway and the whisk flicks.
5. **Operators watch their pour (N15).** Turn the yaw and head toward the bucket when `w < 0.5`, use a ready arm pose, and move the river stand 0.25 m toward the dip point.
6. **Make the steps read as stairs (N16, with the architecture reviewer), and tidy the jaw and feet (N17).**

Known issues (not re-reviewed): s6 is dark; the end-frame tilt is wrong.
