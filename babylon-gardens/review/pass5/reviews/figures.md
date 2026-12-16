# Review, pass 5: human figures (dress, society, character art and animation)

Reviewer role: historian of Ancient Near Eastern dress and daily life, and character-animation supervisor.

**Evidence.** All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev5_figures/`.
- Film crops from the full-resolution raw frames (`pass5/shot*/f####.jpg`), in `crops/`:
  - `s5_42.5.png`, `s5_44.5_kq.png` (2x, king and queen), `s5_44.5_feet.png` (2x, hems and paving), `s5_47.5.png` (shot5 f0024, f0072, f0144)
  - `s5a_full_38.5.jpg`, `s5a_full_39.5.jpg`, `s5a_full_41.0.jpg` (shot4 f0036, f0060, f0096)
  - `s3_20.0.png`, `s3_22.5.png` (2x; shot2 f0048, f0108)
  - `montage.jpg`: b07, b08, b10, b11, b17, b18, b19, b20
- 31 diagnostic stills on port 8266 at 1600x670 (`out/`, views in `views.json`). b01–b20 repeat the pass-3/pass-4 camera set, so the passes compare like for like. New: b21 (lotus, front, t 45), b22/b23 (op 3 at 21.6 and 24.0), b24 (river operator at 21.5), b25 (hems and contact shadows, t 45), and six film-camera stills (`f_*`).
- The operator-contact probe (`probe.js`), re-run on all 11 shadufs.
- The people.js diff between the pass-4 review commit (0888e1a) and HEAD (`diff.txt`).

## 1. Scores

| | criterion | pass 1 | pass 2 | pass 3 | pass 4 | **pass 5** |
|---|---|---|---|---|---|---|
| a | costume accuracy by social role | 4 | 7.5 | 8.5 | 9 | **9** |
| b | hair, beards, grooming | 5 | 6 | 7 | 7.5 | **8** |
| c | props, activities, social plausibility | 4 | 6 | 8 | 8.5 | **9** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | 5.5 | 6.5 | 7 | **7.5** |
| e | animation believability | 3 | 6 | 7.5 | 8 | **8.5** |
| f | anachronism and cultural correctness | 5 | 7.5 | 8.5 | 9 | **9** |
| | **overall** | **4** | **6.5** | **7.5** | **8** | **8.5** |

**Justification**

**(a) 9.**
- The parasol flap is gone (`flap.visible = false`). The domed, gold-crowned canopy with its red tasselled valance now reads as a correct Assyrian-Babylonian royal parasol in every s5 frame (`crops/s5_42.5`, `s5_47.5`) and against the sun in s5a (`crops/s5a_full_41.0`). The "lampshade with a sign" is gone.
- The attendant's mantle now stops at the thigh (hem y 0.8), with trim strips down both edges. From behind in s5a (`s5a_full_41.0`, `b09`) it reads as a brown wool mantle over a white robe, no longer as a knee-length cone. It is still a rather stiff bell from directly behind (`b09`), and the 4.5 cm edge strips are too narrow to register at film scale. Polish only.
- Why not 10: the costumes are still smooth lathe cones with no drape, folds or fringe weight at the hem. This is within the stylisation budget.

**(b) 8.**
- The lower lip now shows. In `b02` a red 1 cm strip sits between the raised moustache (y 0.078) and the beard (top 0.054). This is the Nabonidus-stele mouth, and the "balaclava" is finally gone at close range.
- At film scale (`crops/s5_44.5_kq`) the king's face reads as eyes, nose, moustache and beard, with no muzzle.
- What remains:
  - The moustache is still a flat bar. In 3/4 view (`b03`) it projects from the face like a horizontal tab, with the curl-end spheres hanging off it.
  - The beardless chin seam is still visible (see (d)).

**(c) 9.**
- **The lotus now reads on film.** `crops/s5_44.5_kq` and `s5_47.5` show a white five-petal blossom on a green stem, held at the queen's breast. The queen at last has her prop (Ashurbanipal garden relief).
- It is now held slightly *too high*, though. The blossom sits at chin and throat level, in front of the lower face from the near-eye-level s5 camera (`b21`, `crops/s5_47.5`). At a glance it can read as a white bib or goatee under her chin (N25).
- The operators' ready pose now shows (`b13`, `b14`, `b22`): hands at chest height in front of the body while the bucket swings. That reads as "waiting for the rope", not "statue".
- The priest still stands alone with his bowl. This is deferred and accepted.

**(d) 7.5.**
- **The nose is fixed.** The scaled sphere is a soft, slightly beaked nose with no black underside (`b02`, `b04`).
- **The chin seam is only partly fixed** (N22, still open). With 20x14 segments the jagged "W" is gone, but the jaw-skull intersection still draws a fine **wavy crease right across the lower face at mouth height** on the queen and the attendant (`b04`). This is a normals discontinuity, and no amount of tessellation removes it. At close range it reads as a second, wobbly mouth. It is invisible at film scale (`crops/s5_47.5`), so it is polish.
- The hands are still mittens and the arms tubes (`b05`, `b25`). These are accepted at this budget.
- **Contact shadows (new) are barely perceptible.** See N27. In `crops/s5_44.5_feet` and `b25` the hems still sit on the paving with only a faint darkening. The radius of 0.42 against a hem radius of about 0.3 leaves a 0.1 m ring at 0.35 opacity, over paving that is already in shade.

**(e) 8.5.**
- The ready pose is driven by IK to points at (±0.14, 1.18, 0.3), blended to the grip with `smooth(0.15, 0.45, w)`. Probe and stills show no pop, and the operators no longer go dead for a quarter of each cycle. This is the main animation gain.
- Contact fractions (hands within 0.12 m of rope or bucket):
  - River: **0.54** (pass 4: 0.57). Moving the stand to `qx - 2.9` did not help. The river bucket pours about 4 m away, at the quay-top tank, so the operator lets go for 21.0–21.5 and 27.0–27.5. That is about 45 % of the cycle, now spent in the ready pose (`b24`).
  - Stair operators: 0.76 / 0.73 / 0.76 / 0.76 / 0.78 / 0.65 / 0.70 / 0.76 / 0.78 / 0.73, unchanged. The time out of reach is now covered by the ready pose.
- Unchanged: the royal walk is still stiff from the front, with the hem rigid and little weight shift. This is forgivable with the camera dead ahead.

**(f) 9.** Nothing anachronistic was added, and pass 5 removed nothing correct. These details all hold:
- the veiled married women and the beardless *ša rēši* attendants carrying parasol and whisk
- the bearded harpist and the beardless lyrist
- guards with pointed helmets and wicker shields
- labourers in knee-length tunics with headbands

Why not 10:
- The very regular polka-dot rosette field on every elite garment is a modern simplification of the rosette appliqués.
- The parasol, correct for Assyria, is assumed for Babylon. The dossier accepts that.

---

## 2. Status of pass-4 findings

| # | finding | status | evidence and notes |
|---|---|---|---|
| N18 | The parasol flap reads as a hanging panel | **Fixed** | Option A taken (`flap.visible = false`, people.js ~402). The canopy reads cleanly in s5 (`crops/s5_42.5`, `s5_47.5`) and in s5a against the sun (`s5a_full_41.0`). |
| N20 | The lotus is invisible on film | **Fixed (overshot in height)** | Five-petal corolla with cream-to-pink vertex colours, scale 1.6, `hold.R (-0.05, 1.1, 0.32)`, aim (0.05, 1, 0.5). It reads in `crops/s5_44.5_kq` and `s5_47.5`. But the blossom now sits at chin height in front of the face (N25). |
| N21 | No ready pose during the pour | **Fixed (stair operators); river not improved** | IK ready points plus the `smooth(0.15, 0.45, w)` blend work: `b13`, `b14`, `b22`, `b24`. River contact 0.57 → 0.54. Moving the stand 0.25 m did not help, because the misses come from the 4 m pour reach, not the dip. This is acceptable now that the idle time is spent in a ready pose. |
| N19 | The cone nose reads as a dark muzzle | **Fixed** | Sphere nose (0.018, scaled 0.8/1.15/1.25) at (0, 0.088, 0.1). `b02`, `b04`. |
| N23 | The lower lip is buried | **Fixed** | Lip box 0.032x0.009x0.012 at (0, 0.064, 0.108), moustache at y 0.078, beard top 0.054. A red lip strip shows in `b02`. |
| N22 | Jagged chin seam on beardless faces | **Partly fixed** | The jaggedness is gone, but a smooth wavy crease still runs across the lower face at mouth height (`b04`, queen and attendant). This is a normals discontinuity: see the new fix under N26. |
| N24 | Silhouettes from behind in s5a; diadem glare | **Fixed / partly fixed** | Gold is now roughness 0.45 and metalness 0.75. The king's and queen's diadems read as gold with highlights, not white bands (`b02`, `b04`, `crops/s5_47.5`). The attendant's mantle is shortened with edge trim. It reads as a mantle in s5a, but the 0.045-rad trim strips are too thin to see on film. |
| N16 | The operator steps read as plinths in s3 | **Partly fixed** | Five 1/6-riser treads on the north side. From the s3 camera (`crops/s3_20.0`, `s3_22.5`) the shaded end of each step now shows a **stepped profile**, so it reads as a stepped mud-brick stand rather than a cube. It is still a dark block, darker than the baked brick, with the operator on top. This is acceptable. |

---

## 3. New findings

### N25. LOW (cheap; visible in s5 44–48): the lotus blossom sits at the queen's chin
**Evidence:** In `b21` (front, t 45) and `crops/s5_47.5`, the blossom is at about y 1.39, directly under her chin and overlapping the lower face from the s5 camera.

Where it comes from: the hand is at y 1.1, and the blossom sits 0.2 × 1.6 = 0.32 m up a stem tilted 0.89 toward vertical, which puts it 0.29 m higher.

On the Ashurbanipal relief, the flower is held up *beside* the face, in profile. Seen frontally, a blossom in front of the chin reads as a white bib.

**Fix (people.js, `opts.prop === 'flower'`):**
- `hold.R = new V3(-0.1, 0.98, 0.3)`
- aim `new V3(0.22, 1, 0.45)` in the update (~line 522)

The blossom then sits at about y 1.27, on the upper chest against the blue robe, offset 0.15 m to her right, clear of the face.

### N26. LOW (close range only): chin crease on beardless faces (residue of N22)
**Evidence:** `b04` (queen, attendant): a wavy line at mouth height where the jaw sphere meets the skull.

**Fix (people.js ~215):** for beardless types, do not add the jaw sphere. Instead, push the skull's own lower-front vertices forward so the chin is one surface:
```js
const sg = new THREE.SphereGeometry(0.105, 24, 18); const sp = sg.attributes.position;
for (let i = 0; i < sp.count; i++) { const y = sp.getY(i), z = sp.getZ(i);
  const k = smooth(0.0, -0.09, y) * smooth(-0.02, 0.09, z); sp.setZ(i, z + 0.024 * k); sp.setY(i, y - 0.014 * k); }
sg.computeVertexNormals(); // skull uses sg; add the jaw only when !beardless
```

### N27. LOW: contact shadows are too faint to ground the summit figures
**Evidence:** `crops/s5_44.5_feet`, `b25`, `b01`: the hems meet the paving with barely any darkening.

**Fix (`addContactShadow`, people.js ~623, and main.js line 233):**
- `radius 0.36`, `opacity 0.6`.
- Gradient stops: 0 → 1, 0.55 → 0.9, 0.8 → 0.35, 1 → 0. This gives a dense core just outside the hem (about 0.3) and a short falloff.
- At the call site, pass a larger radius for the king (0.42) and the parasol bearer.

These are invisible in s5a (backlit, with long cast shadows already grounding the figures) and only matter in s5.

### N28. POLISH: the moustache projects as a tab in 3/4 view
**Evidence:** `b03`.

**Fix (people.js ~250):** give the moustache box a bowed front, as on the beard. Use `BoxGeometry(0.075, 0.014, 0.025, 6, 1, 1)`, and for each vertex set `z -= 0.012 * (x / 0.0375) ** 2`. Set the position z to 0.1 so it hugs the upper lip.

### Checked and found fine
- The ready pose is free of pops across the w blend (`b22` → `b13` → `b14` → `b23`).
- The river operator's feet are on the quay edge (`b24`, `b16`).
- The s3 operators stand on their treads with no float (`crops/s3_20.0`).
- Nothing regressed on the whisk, harp, lyre, guards, hoeing gardener or the jar-carrier (`montage.jpg`).
- The king is still under the canopy.
- The gold now reads as gold, not white, in both s5 and s5a.

---

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** Every pass-4 must-fix (N18 flap, N20 lotus) is resolved, and nothing in the figures would trouble an expert viewer at delivery resolution enough to block final.

**Polish, in order of value per minute:**
1. **N25, lower the lotus.** `hold.R (-0.1, 0.98, 0.3)` and aim (0.22, 1, 0.45), so the blossom sits on the upper chest, not under the chin. About 2 minutes. It is visible in every s5 frame.
2. **N27, stronger contact shadows.** Radius 0.36, opacity 0.6, a denser core, 0.42 for the king. About 5 minutes. Affects s5.
3. **N26, chin crease.** Merge the chin into the skull geometry for beardless faces. About 15 minutes. Close range only.
4. **N24 residue, attendant mantle trim.** Widen the edge strips from `Math.PI * 0.045` to `Math.PI * 0.09` and add a 3 cm hem band in the trim colour, so the back reads as edged cloth in s5a.
5. **N28, curve the moustache** to hug the lip in 3/4 view.
6. **River operator reach (N21 residue).** Optional: let him step 0.6 m toward the tank during u 0.5–0.8, a two-step shuffle, so he keeps a hand on the rope through the pour. That raises contact from 0.54 to about 0.75. Otherwise leave it: the ready pose already covers the gap.

Verdict: the figures are historically sound and at final quality for this render budget. Pass 5 closed both pass-4 must-fixes and four of the five polish items. Items 1 and 2 above are cheap and worth doing if there is another render. Nothing blocks delivery.
