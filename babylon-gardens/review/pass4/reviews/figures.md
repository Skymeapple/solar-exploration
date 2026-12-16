# Review, pass 4: human figures (dress, society, character art and animation)

Reviewer role: historian of Ancient Near Eastern dress and daily life, and character-animation supervisor.

**Evidence.** All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev4_figures/`.
- Film crops from the full-resolution raw frames, enlarged 1.5–2x:
  - `crops/s5_42.5.png`, `crops/s5_44.5.png` and `crops/s5_47.5.png` (shot5 f0024, f0072, f0144)
  - `crops/s5a_38.5.png` and `crops/s5a_41.0.png` (shot4 f0036, f0096)
  - `crops/s3_48.png` and `crops/s3_108.png` (t = 20.0 and 22.5)
  - `crops/s5_walk_strip.png`: the king over 1 s (44.0–45.0)
- 20 diagnostic stills on port 8266 (`out/b01..b20`, views in `views.json`). They repeat the pass-3 camera set so the two passes compare like for like.
- The operator-contact probe re-run on all 11 shadufs (`probe.js`).
- The source diff for people.js and main.js between d9afada and HEAD (`diff.txt`).

## 1. Scores

| | criterion | pass 1 | pass 2 | pass 3 | **pass 4** |
|---|---|---|---|---|---|
| a | costume accuracy by social role | 4 | 7.5 | 8.5 | **9** |
| b | hair, beards, grooming | 5 | 6 | 7 | **7.5** |
| c | props, activities, social plausibility | 4 | 6 | 8 | **8.5** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | 5.5 | 6.5 | **7** |
| e | animation believability | 3 | 6 | 7.5 | **8** |
| f | anachronism and cultural correctness | 5 | 7.5 | 8.5 | **9** |
| | **overall** | **4** | **6.5** | **7.5** | **8** |

**Justification**

**(a) 9.** The blonde-hair misreading is gone.
- The queen's veil is now bleached linen with a madder trim strip on both face edges, and dark hair shows at the brow and temples (`b04`, `crops/s5_47.5`).
- The attendant's veil is undyed brown wool.
- The king's cap is a darker madder (0x6a1e1a), and the red column of cap, flap and pole is gone.
- Remaining issues:
  - The new parasol flap, now in canopy cloth, hangs as a flat **tan rectangle beside and behind the king's head**. It reads as a hanging panel or lantern box in every s5 frame (`crops/s5_44.5`, `s5_47.5`) and in s5a against the sun (`crops/s5a_38.5`, `s5a_41.0`). See N18.
  - From behind in s5a, the attendant's knee-length brown mantle is a featureless conical sack (`crops/s5a_41.0`, `b09`). This is polish.

**(b) 7.5.**
- What improved:
  - The beard now starts lower, the sideburns stop at the cheekbone, and the cheeks show skin.
  - The curl texture uses filled spirals.
  - The face no longer reads as a balaclava at film scale (`crops/s5_47.5`: the king's eyes, cheeks and moustache read separately).
- Problems at close range:
  - **The lower lip is still not visible** (`b02`, `b03`). It spans y 0.0585–0.0655 at z ≤ 0.106. The beard block's bowed front reaches z ≈ 0.106 at its top (0.058), and the moustache (y 0.065–0.079, front at z 0.1155) and its curled ends (y 0.066) overhang the lip. From any camera at or above eye level the lip is hidden.
  - The moustache reads as a flat black bar.
  - The cone nose renders as a dark triangular tip on every face (`b02`, `b04`), which reads like a muzzle. See N19.

**(c) 8.5.**
- What is new:
  - The queen carries a lotus.
  - The whisk is alive.
  - Harp and lyre plucking now follow the score onsets (`build/music_cues.json` exists and is loaded).
  - Operators turn toward their pour (`b13`, `b14`).
- Problems:
  - **The lotus is invisible at film scale.** It is held out at shoulder height beside the body, its pale petals sit against the pale veil, and it is about 0.07 m across (`b05` shows it; `crops/s5_44.5` and `s5_47.5` do not). See N20.
  - The operators' "ready" arm pose does not appear: arms hang straight during the pour (`b13` at 22.5, `b14` at 23.2). See N21.
  - The priest still stands alone with his bowl.

**(d) 7.**
- What improved: the tapered feet and low heel caps are gone from the clog read (`b11`), and the jaw sphere no longer blotches the mouth.
- Problems:
  - A jagged "W" seam now shows on the chin of beardless faces (`b04`: queen and attendant). The 12×8-segment jaw sphere intersects the skull.
  - The arms are still cylinder tubes with mitten hands, but folded and gesturing arms hide this better.

**(e) 8.**
- What works:
  - The women walk with the left forearm folded at the waist and a slight sway, and the queen's right hand is raised.
  - Cour2 points.
  - The whisk flicks at 0.6 Hz and its 16 strands sway.
  - The plucking is onset-driven, a 10–14 cm motion that reads (the harpist in `crops/s5_42.5`).
- Problems:
  - The walk itself is still stiff from the front: the hem barely moves and the trunk shows almost no weight shift (`crops/s5_walk_strip.png`). With the camera dead ahead this is forgivable.
  - The operators' idle pour window (N21).

**(f) 9.** Nothing anachronistic remains in dress, props or roles. These details are now right:
- the veiled married women
- beardless *ša rēši* attendants carrying the parasol and whisk
- a bearded harpist with a fillet
- a beardless lyrist
- guards with pointed helmets and round wicker shields
- the queen with a flower, after the Ashurbanipal garden relief

The flap panel (N18) is the only element that looks un-Assyrian.

---

## 2. Status of pass-3 findings

| # | finding | status | evidence and notes |
|---|---|---|---|
| N11 | Veils read as long blonde hair | **Fixed** | Queen veil 0xe3dccb with a 0x8e2a20 trim band on both face edges (people.js ~279–281), attendant 0x8a6e52, larger dark fringe plus temple hair. `b04`, `crops/s5_47.5`: the veil reads unmistakably as cloth over dark hair. |
| N12 | Red column of flap, pole and cap | **Fixed, with a new side-effect** | The flap is 0.36 × 0.45 in canopy cloth tilted 0.18, `parasolOffset` 0.75 with the bearer moved to z -1.7, and the cap is 0x6a1e1a. The column is gone. Geometry check: the canopy centre is about 0.2 m to the king's right, so he *is* under it, and the film crop agrees (about 0.25 m). But the flap now reads as a hanging tan panel (N18). |
| N13 | Beard covers the mouth (balaclava) | **Partly fixed** | Beard `top` 0.058, sideburns 0.09 tall, narrower moustache with curled ends, filled curl spirals: all done. At film scale the face now reads. But the lower lip (y 0.062, z 0.101) sits inside the beard front and under the moustache, so no lip shows in `b02` or `b03`. |
| N14 | Dead arms, rigid whisk | **Fixed (lotus not legible on film)** | Female left forearm folded at the waist with sway, male elite swing 0.2 and elbow -0.35, lotus prop, 16 animated whisk strands with a flick (people.js 496–506). The lotus shows only in diagnostics (N20). |
| N15 | Operators turn their backs on the pour | **Partly fixed** | Yaw and head now blend toward the bucket out of reach (`b13`, `b14`: op 3 faces the bucket side, not the river). The ready arm pose (shoulder -0.6, elbow -0.9) never appears, and arms hang straight (N21). The river stand moved 0.10 m, not 0.25, and river contact is unchanged at **0.57**. Stair contacts: 0.76 / 0.73 / 0.76 / 0.78 / 0.78 / 0.65 / 0.70 / 0.76 / 0.78 / 0.73 (shaduf 6 improved from 0.62). |
| N16 | Operator steps read as plinths in s3 | **Partly fixed (code only)** | A fourth tread was added and the treads widen 0.8 m west (people.js 672–676). From the s3 camera the treads are end-on or hidden, and each operator still stands on a dark block (`crops/s3_108`). |
| N17 | Jaw blotch, box feet, clog heels | **Fixed, with residue** | Jaw scaled (0.92, 0.75, 0.9) at z 0.025, front of the foot tapered, heel cap 0.03. Residue: a jagged chin seam on beardless faces (N22). |

---

## 3. New findings

### N18. MODERATE (cheap; visible in every s5a and s5 frame): the parasol flap reads as a hanging panel or box
**Evidence:**
- `crops/s5_44.5` and `crops/s5_47.5`: a flat tan rectangle about 0.45 m tall hangs under the canopy rim, beside and behind the king's head at 1.9–2.4 m.
- `crops/s5a_38.5` and `s5a_41.0`: against the sun, canopy plus flap form a "lampshade with a sign under it".

On the reliefs the flap is a short curtain at the back edge of the parasol, seen mainly in profile.

**Fix (people.js, parasol branch, ~line 392):** either option works.
- Option A, the cheapest and safest: `flap.visible = false`. The domed canopy with its tassel valance is already a correct Assyrian parasol without it.
- Option B: keep the flap but make it trail. Use `PlaneGeometry(0.34, 0.26).translate(0, -0.13, 0)` with `flap.rotation.x = 0.55`, so it reads as a curtain lip and not as a vertical panel. It also gets the 0x8e2a20 trim of the valance.

### N19. MINOR: the cone nose renders as a dark tip on every face
**Evidence:** `b02` (king) and `b04` (queen, attendant). `ConeGeometry(0.019, 0.055, 6)` is rotated π/2 + 0.35. Its 6 facets are lit edge-on, so the underside shades almost black and reads as a muzzle.

**Fix (people.js ~215):** replace it with `new THREE.SphereGeometry(0.018, 10, 8)`, `nose.scale.set(0.8, 1.15, 1.25)`, `nose.position.set(0, 0.088, 0.1)`. That gives a soft, slightly beaked Mesopotamian nose with no black facet.

### N20. MODERATE (cheap): the queen's lotus cannot be seen on film
**Evidence:** In `b05` the lotus is held out beside her right shoulder, the stem passes behind the forearm, and the cream petals sit against the cream veil. In `crops/s5_44.5` and `s5_47.5` it is not visible at all. The one prop added to give the queen an identity does not read.

**Fix (people.js `opts.prop === 'flower'`, ~157–163 and 503):**
- Set `hold.R = new V3(-0.06, 1.3, 0.3)`, so the flower is raised in front of the chest and seen against the blue robe.
- Set `flower.scale.setScalar(1.6)`.
- Petal colour 0xf4ecd8. Add a 5-cone corolla instead of 3, with a faint pink edge (0xe8b8a8).
- Tilt the flower toward the camera axis: direction `new V3(0.05, 1, 0.35)`.

### N21. MINOR: the operators' ready pose never shows, so arms hang during the pour
**Evidence:** In `b13` (22.5) and `b14` (23.2), op 3 faces the bucket with both arms straight down at his sides. The pose was set (shoulder -0.6, elbow -0.9, people.js ~776), but `solveArm(..., wArm)` with `wArm ≥ 0.35` then pulls the arm toward the out-of-reach bucket, which lies below and outward. At film scale (`crops/s3_108`, lowest operator) he reads as a statue for about 25 % of every cycle.

**Fix (`operateShaduf`):** when `C.def > 0.15`, aim the IK at an explicit chest-height ready point.
```js
const ready = (sx) => rig.worldToUpper(rig.g.localToWorld(new V3(sx, 1.18, 0.3)));
if (w < 0.3) { solveArm(rig.aR, ready(-0.14), POLE_R, 1); solveArm(rig.aL, ready(0.14), POLE_L, 1); }
else { /* existing grip solve */ }
```
(Blend the two with `smooth(0.15, 0.3, w)` to avoid a pop.) River operator: move the stand to `qx - 2.9`, the full 0.25 m from pass 3, or extend the dip point 0.15 m toward the quay.

### N22. LOW: jagged chin seam on beardless faces
**Evidence:** `b04` shows a "W" seam on the chin of the queen and the attendant. **Fix:** `SphereGeometry(0.07, 20, 14)` for the jaw (people.js ~214), or lower the jaw to `position.y = 0.04`, so the intersection falls under the chin.

### N23. LOW: the lower lip stays buried (residue of N13)
**Fix (people.js ~244–249):**
- Lip: `BoxGeometry(0.032, 0.009, 0.012)` at `(0, 0.064, 0.108)`.
- Moustache: raise to y 0.078, and move the curled-end spheres to y 0.07.
- Beard top: 0.054.

The result is a 1 cm red strip between moustache and beard, as on the Nabonidus stele.

### N24. LOW (polish): silhouettes from behind in s5a
- The attendant's brown mantle reads as a sack (`crops/s5a_41.0`). Raise its hem for `type === 'woman'`: the first `mp` point goes from y 0.55 to 0.8. Add a vertical fringe strip down the back edge in the trim colour.
- The king's gold diadem blows out to a yellow-white band in `crops/s5_47.5`. Set `gold` roughness to 0.45 and metalness to 0.75 (people.js ~253).

### Checked and found fine
- The canopy really does cover the king, offset about 0.2 m to his right.
- The bearer is clear of the king from the front camera.
- The harp is a vertical angular harp with tassels.
- The jar-carrier and guards on the promenade (`b19`), and the hoeing gardener (`b18`, the beard now clear of the cheek) are fine.
- Scale against the pergola and doors is fine, and the depth and density of the s5 group are good.
- The s5a reverse shot works as staging: the party walks into the sun past flanking guards and musicians.

---

## 4. Top-6 prioritised fixes

**Must-fix before final (cheap, visible on film):**
1. **N18, parasol flap.** `flap.visible = false`, or a 0.34 × 0.26 trailing curtain tilted 0.55 rad. It currently reads as a hanging panel in every frame of s5a and s5.
2. **N20, make the lotus readable.** `hold.R = (-0.06, 1.3, 0.3)` in front of the chest, scale 1.6, 5 petals in 0xf4ecd8 with a pink edge, tilted toward the camera.

**Polish:**

3. **N21, ready pose during the pour.** IK the hands to chest height (±0.14, 1.18, 0.3 local) when `w < 0.3`, blended with `smooth(0.15, 0.3, w)`. River stand at `qx - 2.9`.
4. **N19 and N23, faces.** Replace the cone nose with a scaled sphere. Lip strip at (0, 0.064, 0.108), moustache at y 0.078, beard top 0.054.
5. **N22, chin seam.** Jaw sphere at 20×14 segments.
6. **N24, s5a silhouettes and diadem glare.** Raise the attendant's mantle hem to 0.8 with a back fringe. Gold roughness 0.45. (N16, stair treads seen from the s3 camera, stays with the architecture reviewer.)

Verdict: the figures are now historically sound and at final quality for a 60 s documentary at this render budget. Items 1–2 take about 15 minutes and should go in. Everything else is polish.
