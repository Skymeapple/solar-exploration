# Review, pass 1: human figures (dress, society, character art and animation)

Reviewer role: historian of Ancient Near Eastern dress and society, and character artist.
Sources used: `review/pass1/sheets/s3_shadufs.jpg`, `s4_cascades.jpg`, `s5_summit.jpg`; frames `t37.75`, `t44.25`, `t47.75`; video grabs at 26.25 s and 37.75 s; and 10 diagnostic close-ups I rendered from the current build with `tools/preview.js`. All evidence images are in `review/pass1/work_figures/`:

| file | what it shows |
|---|---|
| `crop_47.75.jpg`, `s5_37.jpg` | the royal party as it appears in the film (s5) |
| `s3_26.jpg` | a shaduf operator as he appears in the film (s3) |
| `v1_party_front.jpg` | the royal party at t=42 from the front, eye level |
| `v2_party_side.jpg` | the party from the side: gait, parasol, guard |
| `v3_king_head.jpg`, `v4_queen_head.jpg` | king and queen heads, close |
| `v5_guard_priest.jpg` | guard and priest |
| `v6_feet.jpg` | feet and hems during the walk |
| `v7_shaduf.jpg` | shaduf operator at t=22 |
| `v8_gardener.jpg` | gardener in the `tend` pose |
| `v9_woman.jpg` | woman with a jar on the promenade |
| `v10_parasol_top.jpg` | the parasol's coverage, seen from above |

(The diagnostics were rendered on port 8177 from a copy of preview.js, because port 8124 was busy.)

## Scores

| | criterion | score |
|---|---|---|
| a | costume accuracy by social role | **4 / 10** |
| b | hair, beards, grooming | **5 / 10** |
| c | props, activities, social plausibility | **4 / 10** |
| d | anatomy, proportions, silhouette, faces and hands | **4 / 10** |
| e | animation believability | **3 / 10** |
| f | anachronism and cultural correctness | **5 / 10** |
| | **overall** | **4 / 10** |

At film distance, s5 reads as a row of painted wooden peg dolls in a stage line-up. The broad palette and the long robe vs short tunic split are right. Several elements, though, read straight away as the wrong culture: Ottoman fezzes on the courtiers, Egyptian-looking white kilts on the labourers, and a Southeast-Asian-style parasol. Some construction bugs are also visible: the veil is buried inside the head, the parasol pole is planted in the ground, and the shaduf men do not touch their ropes.

---

## What is right (keep)

- **Long vs short garment by rank.** Elites wear ankle-length robes and workers wear knee-length tunics or kilts. This matches the dossier (§6) and the Nabonidus and Marduk-apla-iddina imagery.
- **Palette.** King in madder red with indigo trim; courtiers in ochre and undyed cream; priest in white linen; woman in red with blue. These are attested dye colours, and there is no purple-and-gold "Hollywood" overload (`s5_37.jpg`).
- **Hem fringe.** `clothTexture` puts the trim band and tick marks at the hem (canvas bottom, so v≈0 after flipY). The banded hems are visible in `v1` and `v5`. This is the right idea.
- **King's cap avoids the Assyrian spike.** It is a rounded-topped tall cap with a gold fillet, not the Assyrian *polos* with a knob and not a Persian crenellated *kidaris* (`v1`, `v3`).
- **Male hair bunched at the nape and full rectangular beards** follow Assyrian and Babylonian convention (`v5`, the bun is visible). Labourers have shorter beards (0.12 vs 0.20 m), which is correct social coding.
- **Heights and head ratio.** Men are about 1.71 m and women about 0.94 of that. The head is about 1/7.5 of body height.
- **Skin tones** fall in the olive to medium-brown range, and hair is near-black.
- **Activities.** Shaduf workers on the water stair, gardeners with hoes, basket porters with a hand raised to steady the load, a woman with a water jar, a donkey with panniers and its driver, and coracle boatmen. This is a well-chosen, attested working population.
- **The queen in a royal garden** is defensible: the Ashurbanipal "garden party" relief, BM 124920, shows exactly this.

---

## Issues

### 1. CRITICAL: the queen's (and the woman's) veil is buried inside the head and reads as a yellow collar (37.5–48 s)
**Evidence:** `v4_queen_head.jpg` shows bare black hair with a diadem, a gold cone tip poking through the crown, and a stiff yellow "ruff" at the shoulders. The same yellow collar is visible in the film in `crop_47.75.jpg` and `s5_37.jpg`.
**Cause:** `ConeGeometry(0.2, 0.55)` at y=-0.02 has a radius of only about 0.056 at skull-centre height (y=0.1), while the skull radius is about 0.095. The head therefore pokes through, and only the flared base shows below the chin.
**Why it matters historically:** a respectable married woman, and above all a queen, should appear with her head covered (dossier §6, MAL §40). As built, the only royal woman in the film is bareheaded.
**Fix (life.js, female branch):** replace the cone with a lathe hood that is open at the face.
```js
const vp = [[0.24,-0.34],[0.2,-0.2],[0.15,-0.06],[0.128,0.04],[0.128,0.12],[0.112,0.19],[0.07,0.235],[0.0,0.248]].map(([r,y])=>new THREE.Vector2(r,y));
const veil = new THREE.Mesh(new THREE.LatheGeometry(vp, 18, Math.PI*0.33, Math.PI*1.34), veilMat); // gap centred on +z = face
veil.position.set(0, 0.0, -0.01); head.add(veil);
```
For the queen, put the diadem on top of the veil: torus radius 0.132, y=0.16. Optionally add 6–8 small gold rosette discs around it. Give `veilMat` a fringe texture (`clothTexture(veil, trim)`).

### 2. MAJOR: courtiers', guards' and the priest's caps are fezzes (37.5–48 s)
**Evidence:** `v1`, `v5` and `s5_37.jpg` show red and blue flat-topped truncated cones, 12 cm tall. This is the Ottoman tarboosh silhouette, a 19th-century CE association, and at film distance it is the most "wrong" thing on the summit. The priest's white 16 cm flat-topped cylinder reads as a chef's hat.
**Fix:**
- **Courtiers:** use a fillet with hair visible (`TorusGeometry(0.108,0.012,5,16)` at y=0.14 in the trim colour), as the dossier says ("headband/fillet"). Alternatively use a low rounded skull-cap (`SphereGeometry(0.112,12,6,0,2π,0,π*0.42)` at y=0.11).
- **Priest:** make him shaven-headed and beardless (*gallābu*/purification priest; hide `hr`, `nape` and `bd`, and show the skull in skin colour). Alternatively give him a plain tall cap with a domed top: cylinder 0.085/0.1 × 0.18 plus a hemisphere, the same construction as the king's cap but undecorated.
- **Priest feet:** set them barefoot in skin colour.

### 3. MAJOR: the parasol is planted in the ground, not held, and does not shade the king (37.5–48 s)
**Evidence:** `v1` shows the bearer's hands raised near his shoulders, clear of the pole. The pole runs from about −0.3 m (below the floor) to 2.3 m: the stick centre is at y=1.0 with length 2.6. `v2` shows the pole touching the pavement. `v10` (top view) shows the canopy over the bearer, about 1 m behind the king, who stands in full sun.
**Social error:** the bearer is a bare-chested, bearded *labourer* in a white kilt standing beside the king in court. In Assyrian reliefs (Ashurnasirpal II, Sennacherib, Ashurbanipal) the royal parasol is carried by a **beardless eunuch (*ša rēši*) in a long fringed robe**, directly behind the king. The canopy is a small dome with a knob finial and a **long cloth flap hanging behind**. The current wide, flat cone with a red valance reads as Southeast Asian.
**Fix:**
- In main.js make the bearer `type:'courtier', beardless:true` (new opt: skip `bd`), robe 0xe2d6bb, trim 0x9c2a22.
- Attach the parasol to the hands: parent `prop` to `aR.el` at the hand (y=-0.29), and set the pose so both hands meet at chest height on the pole. Use `aR.sh.rotation.x=-0.7, aR.el.rotation.x=-1.2`, `aL` the same with `sh.rotation.z=0.25`. Then counter-rotate the stick so it stays vertical in world space: `stick.rotation.x = -(sh+el)`, or compute it in the update.
- Tilt the pole forward about 15° so the canopy sits over the king: canopy centre at local z≈+1.0 m from the bearer.
- Reduce the canopy to `ConeGeometry(0.55, 0.22)` and add a hemispherical crown plus a finial sphere of radius 0.04.
- Add a rear flap: a `PlaneGeometry(0.7, 0.6)` hanging from the back edge, in red with a fringe texture.
- Move the bearer path to x = king + 0.9 (35.6 → 34.9) and to z = −0.75, matching the king.

### 4. MAJOR: shaduf operators do not operate the shaduf; their pose reads as cheering (18.5–27.5 s)
**Evidence:** `s3_26.jpg`, and in the sheet at 19.25, 20.25, 23.75 and 26.25 s: arms straight overhead, with the rope and bucket 1.5–3 m away. `v7_shaduf.jpg` shows the operator behind a post, with the bucket on the other side of the basin. The operator's yaw is fixed at 0.35 while the beam swings about 90°.
**What the work actually looks like:** the man stands at the edge of the lower basin under the beam tip. He pulls the rope or pole **down hand over hand** to dip the bucket (arms from overhead to chest, knees bending, torso leaning forward). He then lets the counterweight lift it, guides the rope as the beam swings, and tips the bucket into the upper basin.
**Fix (main.js plus life.js):**
- Return `tip` from `makeShaduf.update`.
- Place the operator at the rope's dip position (`lower.x, lower.z`) offset 0.55 m toward the wall, facing the tip: `op.g.rotation.y = atan2(tip.x-op.x, tip.z-op.z)`, updated every frame so he turns with the swing.
- Drive the arms by the hand height: grip point = `tip.y - ropeL*0.3`. Set shoulder angle `a = -atan2(gripY - shoulderY, 0.35)` on both arms and elbow `-0.2`.
- Bend forward (`body.rotation.x` at the hips, see issue 9) only during the dip phase (u < 0.15).
- During the pour (0.6–0.72), raise one arm toward the bucket.

### 5. MAJOR: walk cycle has floating detached sandals, no knees, and the whole group walks in lockstep (37.5–48 s)
**Evidence:** `v6_feet.jpg` shows two dark "shoe" slabs hovering 0.3–0.4 m in front of and behind the hem, tilted about 30°, under the king's robe. For long robes the leg cylinders are hidden but the feet are not, so the feet swing out of the robe on an invisible 0.86 m pendulum. With rigid legs at ±0.5 rad, the foot also rises 0.86·(1−cos 0.5) ≈ 0.11 m at each extreme. The foot is therefore lowest only when vertical, so there is never a planted stance and the feet paddle. In `v2` the same slabs float beside the king.

`walker` uses phase `(t+t0)*speed*4.2` with `t0=0` for the king, queen, both courtiers and the bearer. All five legs are in **perfect phase**, so the walk looks like a drill march. The cadence is 0.67 steps/s, half a natural slow ceremonial pace (about 1.3–1.5 steps/s at 0.5 m/s means a step of about 0.35 m).

**Fix:**
- In `rig.walk` for long robes, limit the leg amplitude to 0.18 rad (a short, dignified step inside a narrow hem). Counter-rotate the foot: `ft.rotation.x = -lL.rotation.x` so the soles stay flat. Lower the pelvis by `0.86*(1-cos(legAngle))` so the stance foot touches the floor.
- Better still, add a knee: split the leg cylinder at y=-0.43, then use `knee = max(0, -sin(phase))*0.6` on the swing leg.
- Raise the phase rate to `speed*9` for long robes. For short tunics use `speed*7.5`, so the stride length (0.86·2·amp) matches the distance per step and there is no skating.
- Give `walker` a `phaseOff` argument and pass a different value per person (king 0, queen 1.3, courtiers 2.1 and 0.6, bearer 0.9).
- Add a 1.2 s ease-in (smoothstep on d) at t=35.5 so they do not start at full speed.
- Add arm swing of ±0.15 rad (not ±0.45) for elites: dignitaries walk with their hands clasped or holding staffs.

### 6. MAJOR: guards are dressed as courtiers (37.5–48 s; promenade 0–18 s)
**Evidence:** `v5` and `v2`. Ankle-length red robe, fez, a spear held diagonally across the body by the elbow, no shield, no helmet, no sword.
**Fix:** add `type:'guard'`:
- **Garment:** short tunic `robeProfile(0.5,0.05)` like the gardener's, in red-brown 0x8a2a20, with a fringed hem, a broad belt, and bare legs with sandals.
- **Helmet:** a pointed conical bronze helmet, `ConeGeometry(0.115,0.24,12)` at y=0.24, colour 0x9a7a48, metalness 0.7, plus a cheek-guard ring.
- **Shield:** a round wicker or bronze shield on the left arm, `CylinderGeometry(0.4,0.4,0.04,16)` rotated to face outward at `aL.el`.
- **Sword:** a short sword on a baldric (thin box at the left hip).
- **Spear:** vertical, butt on the ground: parent it to `body` at (0.28, 1.15, 0.05) and put the hand on it via `aR.sh.rotation.x=-0.35, aR.el.rotation.x=-0.9`.

### 7. MAJOR: labourers read as Egyptian (18.5–27.5 s; boats; parasol bearer)
**Evidence:** `s3_26.jpg` and `v7`. A slim red-brown bare torso, a bright white wrap kilt to the knee, a white headband, and a dark Egyptian-style wig-like hair cap. This is the Egyptian tomb-painting *shendyt* labourer, which the dossier lists as an anachronism to avoid (§"avoid" 5). Babylonian and Assyrian workmen (Sennacherib's building and quarry reliefs, Neo-Babylonian seals) usually wear a **short-sleeved, belted knee tunic** in undyed beige or brown wool. The bare torso is reserved for heavy hauling or water work.
**Fix:**
- Use the gardener build (`robeProfile(0.5,0.05)` plus `robeMat` arms) for most labourers, in beige or brown 0xb9a27a / 0xa08a68, not near-white 0xcdbb98. The latter blooms to white under sun at exposure 0.55.
- At most one shaduf man in three may be bare-chested, and his kilt should be 0xa99470.
- Make labourers' feet skin-coloured (barefoot): `ft` material = skin when `!long`.

### 8. MAJOR: the shawl is a torus and reads as a life-ring (37.5–48 s)
**Evidence:** `v1` and `v10`. A fat round tube floats around the chest of every long-robed figure, the king (blue), the queen (yellow) and the courtiers, standing proud of the body by 4–5 cm. On the Nabonidus stele and the Marduk-apla-iddina kudurru the shawl is a **flat, fringed band wrapped diagonally and spirally** tight around the body, over one shoulder and around the hips.
**Fix:**
- Replace the torus with a flat open cylinder band: `CylinderGeometry(0.207, 0.215, 0.16, 18, 1, true)` with `clothTexture(trim, darker trim)` (fringe on one edge), positioned at y=1.12 and rotated `z=0.45` so it runs from the left shoulder to the right hip. Add a second, narrower band at y=0.82 for the king.
- Scale x by 1.0 and z by 0.92 to match the robe.
- Hang a short fringe tail, a 0.1 × 0.35 plane, at the hip.

### 9. MAJOR: gardeners lean like falling planks (all gardener shots; best seen in `v8`)
**Evidence:** `rig.tend` sets `body.rotation.x = 0.55±0.12`, which rotates the whole figure about the **ankles**. That is a 31° rigid lean with the feet unchanged, which is physically impossible to hold, and the figure appears to sink into the shrubs. The hoe is a bare stick with no blade.
**Fix:**
- Add a hip pivot: create `upper = new THREE.Group()` at y=0.95 holding the torso, arms, head, belt and shawl. Split the gardener tunic lathe at y=0.95 into a skirt (in `body`) and a bodice (in `upper`).
- In `tend`, rotate `upper.rotation.x = 0.6+s*0.15` with knees slightly bent (`lL.rotation.x=0.25`).
- Add the hoe blade: `BoxGeometry(0.16,0.02,0.2)` at the shaft end, perpendicular. Swing it in time with `s`, with both hands on the shaft (`aL` follows `aR`).
- Offset each gardener's frequency (2.2·(0.85+0.3·r())) and vary activities: hoeing, carrying a bucket, kneeling to tie vines, resting.

### 10. MINOR to MAJOR: faces and hands (37.5–48 s, close)
**Evidence:** `v3_king_head.jpg` and `v4`. There are no eyes or brows, and the face is a blank skin sphere with a 5-sided cone nose. The hair cap is a partial sphere whose low tessellation gives a jagged zig-zag hairline. The beard is a smooth black brick with no curls, no moustache and no ribbing. Hands are 8 cm spheres and arms are straight pipes.

In the final 1920 frame the king's head is about 25–30 px tall in the last 3 s of s5, so the eyes do read.

**Fix:**
- **Eyes:** two dark almond discs, `SphereGeometry(0.014,6,4)` scaled (1.6,0.7,0.4) at (±0.035, 0.115, 0.093), plus brow boxes 0.04×0.008 above them. Babylonian art has large almond eyes and heavy joined brows.
- **Hair:** raise `hr` to 16×12 segments and set `thetaLength` to π·0.55, with a fillet hiding the edge.
- **Beard:** a stack of 4 boxes stepping back 0.005, or a `beardTexture` with horizontal curl rows (dossier: "ribbed horizontal grooves"). Add a moustache box 0.09×0.02×0.03 at y=0.06, z=0.095. For the king, extend the beard to 0.24 with a squared base.
- **Hands:** scale to (0.9,1.3,0.6) so they read as hands, not balls.

### 11. MINOR: king's regalia incomplete (37.5–48 s)
- **Cap:** 0.30 m cylinder plus a 0.095 dome makes it about 0.40 m above the fillet. That is too tall: dossier 25–30 cm, and it reads like a chef's toque in `v1`. Use `CylinderGeometry(0.08,0.108,0.22,16)` plus a dome of radius 0.08 (total about 0.29 m).
- **Fillet ribbons:** add two ribbons hanging down the back, 0.035 × 0.45 planes from the band at the back of the head. These are characteristic of the Nabonidus stele.
- **Cap decoration:** optionally add small gold rosette dots on the cap.
- **Staff:** add a long staff or sceptre, 1.7 m, in the left hand (Nabonidus stele). The king's hands are currently empty, which is unregal.
- **Robe:** add a rosette appliqué pattern to the king's robe texture (`clothTexture` option `rosettes:true`: gold 4-px dots on a 16-px grid). Marduk-apla-iddina's robe is densely patterned. At the moment it is a plain red cylinder like the guards' robes, so king and guards are distinguished only by the cap.
- **Sleeves:** the dossier specifies long sleeves; the build has an elbow-length sleeve with bare forearms. Elbow-length sleeves with a fringed cuff are also attested in Assyrian royal dress, so this is acceptable, but add a cuff band.

### 12. MINOR: summit cast and social staging (37.5–48 s)
- **Staging:** the whole party is lined up abreast in one row facing camera (`s5_37.jpg`), like a curtain call. The queen walks shoulder to shoulder with the king, which is a modern convention. Stagger the order: king plus parasol eunuch first; queen 1.5–2 m behind and to the side with 1–2 **female attendants** (veiled, cream and saffron); courtiers behind at varied spacing (one stops to point at a tree using `gesture`).
- **Priest:** a lone priest idling on the lawn has no reason to be there. Either attach him to the party with an incense burner or offering bowl, or replace him with **musicians**: a lyre and harp player, as in the BM 124920 garden scene, which also supports the score (dossier §8).
- **Eunuchs:** add at least one beardless *ša rēši* among the courtiers and give him a **fly-whisk** (a stick plus a small cone tuft) behind the king.
- **Guards' orientation:** the two summit guards face the camera rather than the king's route. Rotate them toward the path axis and have them stand at attention (no idle head-turning; set `head.rotation.y` to 0).

### 13. MINOR: crowd variety and props
- **Bodies:** everyone shares one body: same height (only female × 0.94), same shoulder width, same pose timing. Add `scale` jitter of 0.95–1.05 and belly or shoulder radius jitter of ±0.015 in the lathe profiles. Use `r()` for idle and tend frequencies.
- **Jar:** a water jar carried dangling at the hip by one hand is possible, but carrying it on the shoulder or head is the iconic and more plausible form for a full jar. Use `prop` on the head like the basket, with `aL` raised.
- **Sandals:** every figure wears identical dark-brown boxes. Elites should have sandals with heel caps (thin sole plus heel cap); labourers should be barefoot.
- **s4 (27.5–37.5 s):** figures are 1–3 px and unreadable (sheet). That is acceptable, but the four red promenade guards are the only legible dots, so make sure they get the issue 6 costume.

---

## Priority order for pass 2
1. Fix the veil (issue 1) and replace the fezzes (issue 2). Both are cheap geometry swaps with the biggest gain in perceived accuracy.
2. Make the parasol a hand-held object over the king, carried by a beardless robed eunuch (issue 3).
3. Make the shaduf operators actually work the rope and face the beam (issue 4).
4. Fix the walk: flat planted feet, no flying sandals, a short robed step, per-person phase offsets, ease-in (issue 5).
5. Proper guards and non-Egyptian labourers (issues 6 and 7).
6. Flat diagonal fringed shawl, hip pivot for bending poses, then faces and eyes and the king's staff and ribbons (issues 8–11).
