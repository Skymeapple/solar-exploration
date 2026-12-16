# Review, pass 2: human figures (dress, society, character art and animation)

Reviewer role: historian of Ancient Near Eastern dress and society, and character artist.

**Evidence.** I used the pass-2 sheets `s3_shadufs.jpg` and `s5_summit.jpg`, and raw frames `shot4/f0072` (t=40.0) and `f0252` (t=47.5), plus `shot2/f0040..f0190`. I also rendered 30 diagnostic stills on port 8166 from the current source, and ran a numeric probe of the 11 shaduf operators: the hand-to-rope distance every 0.5 s through s3, using `window.__shadufs[k].run(t)` and `op.diag()`. All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev2_figures/`:

| file (under `out/` unless noted) | what it shows |
|---|---|
| `crop_s5_40.0.jpg`, `crop_s5_47.5.jpg` (in the folder root) | the royal party as it appears in the film |
| `f_47.5.jpg`, `f_42.0.jpg`, `f_23.0.jpg`, `f_21.0.jpg` | film cameras at 1920x804 |
| `v01_party_front_t44`, `v19_party_back_t44`, `v02_party_side_t44` | the party from the front, back and side |
| `w01_king_head_t44`, `v04_queen_head_t44`, `w11_queen_full_t44` | heads and faces, the queen's robe |
| `v05_parasol_top_t44`, `v07_bearer_t44` | parasol coverage; the bearer and a courtier at 3/4 view |
| `v06_feet_t43` | feet and hems while walking |
| `v08_guard_t30`, `v09_priest_t30`, `v17_woman_guard_t5`, `v18_driver_t5` | guard, priest, woman with jar, donkey driver |
| `w03..w06_shaduf_t20/21.5/23/24.5` | shaduf operator 3 through one cycle |
| `w07/w08_hoe`, `w10_weed_t20`, `w09_porter_t10` | gardeners and a basket porter |
| `probe/probe.js` (in the folder root) | the operator-rope probe script; its output is quoted in N1 |

## Scores

| | criterion | pass 1 | pass 2 |
|---|---|---|---|
| a | costume accuracy by social role | 4 | **7.5** |
| b | hair, beards, grooming | 5 | **6** |
| c | props, activities, social plausibility | 4 | **6** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | **5.5** |
| e | animation believability | 3 | **6** |
| f | anachronism and cultural correctness | 5 | **7.5** |
| | **overall** | **4** | **6.5** |

**Justification**
- **(a) 7.5.** Every role now has the right garment type:
  - the king has a rosette-patterned crimson robe, two fringed blue shawls, a tall rounded cap with a gold band and lappets, and a sceptre;
  - the queen wears a veil and mantle with a rosette diadem;
  - courtiers wear a fillet, not a fez;
  - the guards wear a short tunic and carry a conical helmet, a wicker shield, a sword and a spear;
  - the labourers wear belted beige knee tunics and go barefoot;
  - the priest is shaven, in white linen and barefoot;
  - the parasol bearer is a beardless, robed *ša rēši*.

  Points lost: the parasol silhouette (N4), the rosettes smeared into vertical streaks on every lower robe (N3), the king's elbow-length sleeves (the dossier specifies long sleeves), and no fringed shawl on the women.
- **(b) 6.** Hair at the nape, fillets, a shaven priest and beardless eunuchs and women are all right. The beards, though, read as a barred grille or muzzle at 3/4 and profile views (N2), and the eyes are cartoon "googly" eyes (N5).
- **(c) 6.** The parasol is now held over the king, the staff, shield and sword are present, and the jar is carried on the head with a steadying hand. The hoe has a blade, and the gardeners hoe, weed and prune. The minus points:
  - the shaduf operators hold the rope for only about 25 % of each cycle, and the river operator never does (N1);
  - there are still no musicians and no fly-whisk;
  - the priest stands alone with his bowl.
- **(d) 5.5.** There are knees and IK legs, a hip pivot, varied body scale and width, and better hands. Still weak: the eyes, the beards, straight pipe-like arms, and a hip seam gap when the gardeners bend (N9).
- **(e) 6.** The walk is now driven by distance, with planted IK feet, a knee, per-person phase offsets and a 1.2 s ease-in. In `v06` the soles are flat on the pavement. Gardener frequencies are staggered. Against this: the operators stand idle for about 75 % of the shaduf cycle, and s5 is static (known issue).
- **(f) 7.5.** The fez, the Egyptian *shendyt* labourers and the buried veil are all gone. What still reads as non-Mesopotamian is the flat drum-valanced parasol, which looks Chinese or Southeast Asian (N4).

---

## Status of pass-1 findings

| # | finding | status | notes |
|---|---|---|---|
| 1 | Veil buried in the head | **Fixed** | Open lathe hood plus a mantle (`people.js` 226–241). The queen's diadem with rosettes sits over the veil, and the hair shows at the forehead (`v04`, `w11`). |
| 2 | Fezzes on courtiers, guards and priest | **Fixed** | Courtiers wear a fillet torus. Guards have a bronze cone helmet. The priest is shaven, beardless and barefoot (`v09`). |
| 3 | Parasol planted in the ground, labourer bearer | **Mostly fixed** | Both hands are IK'd to the pole, the canopy is over the king (`v05` top view), the bearer is a beardless robed eunuch, and the rear flap is present. Remaining: the canopy shape (N4), and from the film camera the pole crosses the king's right shoulder and face (`w01`, `f_47.5`). |
| 4 | Shaduf men cheering, not operating | **Partly fixed** | `operateShaduf` faces the rope, leans, crouches and grips with IK. In practice, though, the hands are on the rope only at u≈0.95–0.15, and the river operator never touches it (N1). |
| 5 | Walk: flying sandals, no knees, lockstep | **Fixed** | Two-bone legs; distance-driven `walkCycle`; DUTY 0.6; `phaseOff` per person; `ease`. Minor: dark sandal soles poke 15–20 cm out of the hem fore and aft and read as planks (N8). |
| 6 | Guards dressed as courtiers | **Fixed** | `v08`, `v17`: knee tunic, broad belt with bronze buckle, scabbard, round wicker shield on the left forearm, spear upright in the right hand, conical helmet with cheek pieces. |
| 7 | Labourers look Egyptian | **Fixed** | Belted short-sleeved knee tunics in LAB beiges, bare feet, optional headband (`v18`, `w07`, `w09`). The one-in-three bare-chested variant was not adopted; that is acceptable. |
| 8 | Shawl is a torus (life-ring) | **Fixed** | `wrapBand` gives a flat diagonal band with an alpha fringe; the king has a second hip band (`v01`). |
| 9 | Gardeners lean like planks; hoe has no blade | **Fixed** | `upper` hip pivot, IK legs with knees, a hoe with a blade swung in both hands, three activities, `fq` jitter (`w07`, `w10`). Minor seam gap (N9). |
| 10 | Faces and hands blank | **Partly fixed / new problem** | Eyes, brows, ears, mouth, beard rows and moustache are added, and the hands are scaled. But the eyes read as googly (N5) and the beard as a grille (N2). |
| 11 | King's regalia | **Mostly fixed** | Cap about 0.27 m with a rosette band, gold diadem, lappets, sceptre, rosette robe, fringed cuffs. Remaining: sleeves still end at the elbow; the staff floats 13 cm above the floor and the hand sits akimbo at the hip (N7). |
| 12 | Staging, cast | **Partly fixed** | The king and bearer lead; the queen is 0.6 m behind with a veiled attendant; courtiers behind; guards at attention facing across the axis. Still missing: a reading of depth (N6), the musicians, and the fly-whisk. The priest has a bowl but is still alone on the lawn. |
| 13 | Crowd variety, jar, sandals | **Fixed** | Scale 0.96–1.04 and width jitter; jar on the head with the hand raised (`v17`); sandals with heel caps for the elite; labourers barefoot. |

---

## New findings

### N1. MAJOR: shaduf operators are idle for most of each cycle; the river operator never touches the rope (s3, 18.5–27.5 s)
The probe gives the hand-to-rope distance in metres. Shaduf 3 (`w03`–`w06`):
`t18.5 u.15 0.03 | 19 u.21 0.69 | 20 u.34 2.5 | 21 u.46 4.1 | 22 u.59 5.7 | 23 u.72 5.7 | 24 u.84 2.5 | 24.5 u.91 0.9 | 25–26 u.97–.10 0.00`.
Every operator shows the same pattern: contact only between u≈0.95 and u≈0.15. Lift, swing, pour and most of the return happen with nobody touching the rope.

Shaduf 0 (river; stand -81.45, 0.3, -66.15) has w = 0 at every sample, with a closest approach of 0.38 m.

On film (`f_23.0`, sheet at 20.75–26.25) the operators read as sentries standing beside the posts with their arms down. In `w03` (t=20) the operator holds his arms out to the sides while the beam works on its own.

**Cause, in `operateShaduf` (people.js 536–566):**
- `grip = tip - g0` is the dip-height grip, so whenever the beam is up it is about 2 m above reach.
- `wR = 1 - smooth(0.52, 0.66, reachD)` then zeroes the weight.
- The "hand over hand on the return" branch (`hh`, u>0.74) is therefore never visible.

**Fix:**
- Grip the rope at a reachable height, not at a fixed offset: `const gy = clamp(S.y + 1.7, s.bucket.y + 0.25, tip.y - 0.2); const k = (tip.y - gy) / Math.max(0.01, tip.y - s.bucket.y); grip = tip.clone().lerp(s.bucket, k);`. This puts the grip on the rope line.
- Hold whenever the rope passes within reach: `wR = 1 - smooth(0.62, 0.8, reachD)`, and raise the `lean` cap from 0.42 to 0.6.
- Let the root step toward the rope: `rig.g.position = S + clamp(horizontal(grip - S) - 0.35, 0, 0.6)` along that direction.
- During the pour (0.6 < u < 0.72), solve the right arm toward `s.bucket` with weight `smooth(0.6, 0.64, u)` and the left hand on the rope.
- Shaduf 0: move the stand to the quay edge, `stand = V3(westX + 0.02, platformY, D.z + 0.35)` in `makeShaduf` (river branch), and/or set `D.x = westX - 0.3`. The rope then hangs about 0.45 m from the shoulder.

Target: the hands are on the rope for at least 70 % of the cycle.

### N2. MAJOR: beards read as a barred grille or muzzle (s5 37.5–48 s; promenade)
**Evidence:** `v07` (ochre courtier, 3/4 view), `v18` (donkey driver, profile), `w01` (king). The stacked row boxes have 7 mm gaps (`h - 0.007`), so skin shows between the rows. The dark ridge strips at z = 0.1 − 0.008k stand proud of the row fronts, and the two side boxes form a frame. The result looks like a cage strapped over the face, not hair.

**Fix (people.js 194–205):**
- Build one block, `BoxGeometry(0.15, L, 0.09)` at `(0, top - L/2, 0.056)`, with a slight taper (scale x 0.9 at the bottom).
- Give it a `beardTex` canvas: near-black 0x1a120c with horizontal rows of small lighter curls (0x3a2a1e), 4–6 rows over L, so the dossier's "ribbed horizontal grooves" come from the texture.
- Make the sideburns 0.03 × 0.13 × 0.1 so they join the hair cap.
- Delete the separate `ridge` meshes.
- For the king, add a squared lower edge of small curl spheres (8 × r 0.012) along the bottom.

### N3. MAJOR (cheap): rosette and fringe textures are smeared vertically on every long robe (s5, the whole shot)
**Evidence:** In `w11` the queen's bodice shows round dots, but below the belt they become long vertical streaks. The king's lower robe in `f_47.5` and `crop_s5_47.5` looks like ikat streaks, not rosettes.

**Cause:** `LatheGeometry` assigns v by point index, not by height. The skirt profile `split(prof, 0.05, 1.06)` has points at y = 0.05, 0.17, 0.75, 0.95, 1.02 and 1.06. So one fifth of the texture covers 0.12 m and another fifth covers 0.58 m.

**Fix:** resample every lathe profile to even height steps before building it:
`const even = (P, n = 12) => Array.from({ length: n + 1 }, (_, i) => { const y = P[0][1] + (P.at(-1)[1] - P[0][1]) * i / n; return [radiusAt(P, y), y]; });`
Use it for `skirt`, `bodice` and the female `mp` mantle. Then re-tune `q` in `garmentTex` to the true aspect: skirt about 0.42 m of girth per repeat over 1.0 m of height, so q ≈ 0.42. Keep the hem band at 10 % of the canvas, which is then about 0.1 m.

### N4. MAJOR: the parasol canopy still reads as Chinese or Southeast Asian (s5)
**Evidence:** `f_47.5` and `crop_s5_47.5`. The canopy is a 1.16 m wide, almost flat cone (`ConeGeometry(0.58, 0.2)`) with a stepped crown and a solid 9 cm vertical drum valance. The silhouette is a pagoda hat. The red rear flap (0.62 × 0.6) hangs behind the king and, from the front camera, reads as a large banner.

On Assyrian reliefs (Ashurnasirpal II, Sennacherib at Lachish, Ashurbanipal) the royal parasol is smaller and steeper, conical to domed, with a knob finial and a **fringe of tassels**, not a band.

**Fix (`opts.prop === 'parasol'`):**
- `can = ConeGeometry(0.46, 0.36, 20, 1, true)`; drop the `crown` hemisphere, or shrink it to r 0.1.
- Replace `val` with a 0.08 m alpha-tested tassel band: reuse `bandTex(red, gold)` on `CylinderGeometry(0.465, 0.47, 0.08, 24, 1, true)` with `alphaTest: 0.5`.
- Make the flap `PlaneGeometry(0.42, 0.7)` and colour it 0x7a2a20.
- **Pole crossing the king:** in main.js set the bearer at `z = -0.95` (not -1.2), with `parasolOffset: 0.2` and `parasolAhead: 0.8`. The pole then rises just behind the king's right shoulder instead of across his face (`w01`).

### N5. MAJOR: "googly" eyes (s5, read at film scale)
**Evidence:** `v04` and `w01` close up: bright white sclera ellipsoids with a black iris sphere standing proud of them. At film size (`f_47.5`, `crop_s5_47.5`) every face shows a white bar across the eyes, like goggles.

Babylonian and Assyrian convention is a large almond eye **outlined in dark**, with the sclera dull.

**Fix (people.js 180–185):**
- Sclera colour 0xd9ccb0 → 0xb3a184; scale (1.7, 0.75, 0.35) → (1.5, 0.62, 0.25).
- Iris r 0.008 → 0.0095, `scale.z = 0.35`, z 0.096 → 0.0915, colour 0x24160e.
- Add a dark upper lid/kohl line, `BoxGeometry(0.052, 0.006, 0.012)` in `hair` colour at (s·0.036, 0.126, 0.093), rotated z = −s·0.08. Optionally add a thinner lower line at y 0.109.

### N6. MODERATE: the party still reads as a curtain-call line-up at film distance (s5, especially 44–48 s)
**Evidence:** In `f_47.5` and the sheet, seven figures stand within a 3.1 m deep band (start x from 34.0 to 37.1), all frontal. The known "too static" problem makes it worse.

**Fix (main.js 149–155):**
- Spread the start x values: king 34.0, bearer 34.7, queen 35.8, attendant 36.6, cour1 38.0, cour2 39.2.
- Have cour2 stop at about t=44 and turn to gesture at a tree: switch from `walker` to `rig.gesture(t)` with yaw toward +z.
- Add the two musicians from the dossier near the pavilion entrance at about (31.5, yTop, ±2.3):
  - a vertical angular harp (a box sound-chest 0.12 × 0.6 × 0.1 plus a 0.5 m arm and 6–8 string lines), held against the chest;
  - a lyre player.

  Both should be in cream and red long robes, with `gesture`-style hand motion at 3–4 Hz. This also motivates the harp in the score.
- Optional: give cour1 a fly-whisk (stick plus a small cone tuft) and make him `type: 'eunuch'`.

### N7. MINOR: king's sceptre floats, and the hand is akimbo
In `makePerson`, `st.position.set(0.29, 0.13, 0.17)` puts the ferrule about 0.11–0.13 m above the floor. `hold.L = (0.29, 1.0, 0.17)` brings the hand to the hip with the elbow out, which reads as hands-on-hips in `f_47.5`.

The Nabonidus stele shows the staff gripped at chest height with the forearm forward. **Fix:** `st.position.set(0.24, 0.0, 0.26)` and `hold.L = new V3(0.24, 1.12, 0.26)`.

While here, give the king long sleeves (dossier §6): for `type === 'king'`, use `sleeveLen` 0.56 so the sleeve runs over the forearm. Attach it to `el` as a second cylinder, `CylinderGeometry(0.046, 0.04, 0.24)`, in `sleeveMat`, and hide the forearm skin mesh.

### N8. MINOR: sandal soles read as planks under long robes
In `v17` and `v06`, the dark 0.225 m soles project 15–20 cm out of the hem fore and aft at each step, so the woman and courtiers look as if they stand on boards. **Fix:**
- Set the woman's walker to `stride: 0.7` (it is 0.95) in main.js 178.
- Lighten `sandal` to 0x6a4a30.
- Shorten the sole to 0.2.

### N9. MINOR: hip seam gap on bending gardeners
In `v13` (hoe, t=20) a brown triangle shows at the right hip when `upper` rotates 0.42–0.62 rad. The bodice starts at 0.88 and the skirt ends at 1.06, so the overlap opens on the back side. **Fix:** extend the skirt to 1.12 and start the bodice at 0.82. Alternatively, add a hip wrap ring (`CylinderGeometry(beltR+0.01, beltR+0.02, 0.14)`) parented to `body`.

### N10. LOW (from code; not seen on film): coracle boatmen do not hold their oars
In `fauna.js` `makeBoats.update`, the oar rotates on its own sine while the arms swing on `sh.rotation.x`, so the hands never meet the oar. The figures are a few pixels tall in s1, so this matters little. **Fix:** parent the oar to `p.aR.el` at the hand, or IK both hands to two points on the oar shaft with `p.solveArm`.

---

## Top-6 prioritised fixes
1. **Make the shaduf men work (N1).** In `operateShaduf`: rope-line grip clamped to reach, relaxed `wR` (0.62–0.8), a step toward the rope, a pour arm, and a moved river stand. Target hands-on-rope at least 70 % of the cycle. This is the film's main human-labour statement (s3).
2. **De-googly the eyes (N5).** Dull the sclera, flatten the iris, add a kohl lid line. This is visible on every s5 face at film scale.
3. **Replace the grille beards with a single textured block (N2).** Use horizontal curl rows in a texture and drop the proud ridge meshes.
4. **Resample lathe profiles to even height steps (N3)** so the rosettes and fringes stop smearing into streaks on the king's and queen's robes. This is about 5 lines in `people.js`.
5. **Reshape the parasol to the Assyrian form (N4).** Steeper 0.46 m cone, tassel fringe in place of the drum valance, smaller flap. Move the bearer to z = −0.95 / `parasolOffset` 0.2 so the pole does not cross the king's face.
6. **Stage depth and the missing cast (N6, N7).** Spread the party over about 5 m, have one courtier stop and gesture, add a harpist and a lyre player by the pavilion, and fix the king's staff grip and his long sleeves.

Known issues (not re-reviewed): the s5 party is too static; s6 is dark; the end-frame tilt is wrong.
