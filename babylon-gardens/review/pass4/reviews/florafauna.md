# Pass 4 review: Flora and fauna (archaeobotany and zooarchaeology)

Reviewer brief: are the plants and animals authentic for c. 575 BCE, late October, at golden hour? I checked species choice, morphology and scale, planting logic, animal behaviour and motion.

Materials checked:
- `review/pass4/hanging_gardens_pass4.mp4`: all seven contact sheets, the 0.5 s stills, and the full-resolution raw frames in `scratchpad/pass4/shot*`. Raw frames used: shot0 f0024 (1.0 s), shot1 f0012 (9.0 s), shot3 f0168 (34.0 s), shot4 f0012/48/60/84/108 (37.5–42 s), shot5 f0012/36/60/120/150 (42.0–48.25 s).
- The diff `486939b..HEAD` of `src/lib/{vegetation,fauna,planting,textures}.js` and `src/camera.js`.
- `src/lib/architecture.js` l.214–220, for the arbour post dimensions.

Diagnostic stills are in `/tmp/claude-0/s/256094680244/scratchpad/rev4_florafauna/out/`: 21 views, port 8265, 1600×670, defined in `views.json` in the folder above. The pass-3 letters are kept (B, D, F, H, I, J2, L2, L3, M2, O, U, V, W) so the passes can be compared directly. New views: `S_sparrow`, `U2_stock`, `F2_trunk_close`, `R5a_film39`, `Z_film53`. Full-resolution crops of film frames are in `.../rev4_florafauna/crops/`.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Verdict |
|---|---|---|---|---|---|
| (a) Species selection and placement | 7 | 8 | 8.5 | **9** | Tier 0 is rebalanced: pomegranate 0.48, quince 0.18, fig 0.15, olive 0.14. Silvery olive now shows in the s4 foreground (`J2_quince_close`, `W_tier1_mid`). The pomegranate standards stand in brick-kerbed tree pits rather than terracotta tubs, which is better attested and matches the bed kerbs. The new s5a reverse shot (37.5–42 s) finally shows the summit's "mountain" grove in the film: the cypress pair, cedar and pine, a broadleaf oak at the right, a date palm against the sun, and pomegranates either side of the arbour. Countryside orchard cores now exist (7,000 palms on an 8 m grid). They are not visible in any shot, though, and at LOD 2 they are skeletal (see NF14). |
| (b) Botanical form and seasonal state | 4 | 6.5 | 7.5 | **8** | The arbour canopy is now full and autumnal from the walk (`U_arbour_under`) and against the sun (s5a). Fruit loads are believable: pomegranate n 2 at r 15, quince n 2 with a downy bloom. The palms vary in height and lean (s4 31–37 s). Remaining problems: the new vine stocks are half buried in the posts and read as a carved spiral ribbon (NF11); grape bunches are faceted "dice" hanging bare below the beams (NF12); pomegranate fruit **glows** when backlit in s5a (NF10); and the palm trunks are still smooth poles at film distance, because the diamond boot lattice only resolves within about 10 m (`F2_trunk_close` compared with shot3 f0168). |
| (c) Fauna selection, behaviour and form | 4 | 6 | 7 | **7.5** | The s5 doves are fixed. They now read as doves, grey-mauve and head-up with coral legs (shot5 f0036, right). The hoopoe's zebra barring and crest read at film scale (42–48 s, bottom left). The weakest animals are now the **house sparrows**: two tan two-sphere "peanuts" next to the hoopoe, in frame through the whole of s5 (NF9). The hoopoe has no legs and lies on its belly like an orange egg. The pelicans are still bath toys up close, but they are specks in the film. There is still no donkey bray. |
| (d) Anachronisms and errors | 7 | 8 | 8.5 | **9** | No anachronistic species has been added. The quince is olive-ochre and downy and no longer reads as citrus. Olive is now a visible minor tree, which is correct for Neo-Babylonian garden lists. The only residual "error" reads are form misreads: the sparrow peanuts, and a donkey whose ears read as two dark horns in `M2_donkey` (not visible in the film). |
| (e) Visual believability of vegetation and wildlife | 5 | 6.5 | 7.5 | **8** | The s5a contre-jour grove under the Berossus caption is the best botanical image in the film. The s4 palm grove is now irregular and natural. s5 is framed by fruiting pomegranates and a leafy vine. Weak points: the backlit fruit glows; the s5a crowns are grainy with alpha dither (a renderer limitation, noted only); the s1 mud bar is warmer but still olive-khaki (hue 51°, was 74°); and shaded reed panicles are still slate-violet (`D_barplants`). |

**Overall: about 8.4 / 10, up from 7.8.** Nearly every pass-3 finding is addressed in code, and most of the fixes show in the film. What remains is small-object polish on the summit walk. For a candidate final, I would treat only NF9 (sparrows), NF10 (fruit glow) and NF11 (vine stock) as **must-fix**: they are cheap, and they sit in the two hero shots (s5a and s5) for their full 10.5 s. Everything else is polish.

---

## 2. Status of pass-3 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| NF1 | The s5 arbour reads as bare timber; no vine stems | **Mostly fixed** | Inner fringes at z0+0.3 / z1−0.3 (p 0.7, len 0.5–1.2) now read below the beams. The canopy is dense and autumnal from below (`U_arbour_under`) and glows against the sun in s5a (shot4 f0060, top). Two parts are still weak. **Stocks:** they were added, but the helix radius of 0.125 m sits inside the 0.22 m square post (corner radius 0.155), so the tube is half buried and reads as a flat brown ribbon spiralling round the post, the same tone as the timber (shot5 f0036, posts at x≈40 and x≈300; `U2_stock`). See NF11. **Bunches:** they still hang visibly bare under the beams (shot5 f0036 at x≈565,160 / 1270,180 / 1490,60). The fringe cards are narrow (w 0.42–0.72), and only 35% of fringes get a bunch, but where one does, it is not inside leaves. See NF12. |
| NF2 | s5 doves read as tan gourds or slugs | **Fixed** | Greyer palette (0x7a6a64 / 0x60666f), head-up pecking (`0.55k² − 0.05`), coral legs, and the body raised 0.105. In shot5 f0036 (bottom centre and right) and `H2_dove` they read unmistakably as doves walking. The neck patch (0.014 box) cannot be seen at film scale, which does not matter. |
| NF3 | The hoopoe body glows; sparse barring | **Mostly fixed** | Five bars wrap over the back and the tail has a white band. The bill is decurved in two segments. The crest reads. In the film (42–48 s, bottom left) it is the most recognisable bird in the film. Remaining: the buff 0x8c6650 still renders as a saturated orange egg under the s5 key (exposure 1.28), and the bird has **no legs**, so its belly lies on the paving (`H_hoopoe`). See NF13. |
| NF4 | Quince reads as small oranges; dominates tier 0 | **Fixed** | `#a88420`, n 2, `fuzz` overlay. Tier-0 quince is 0.18, fig 0.15, olive 0.14. No citrus read in s4 (27.5–37.5 s) or in `J2`/`W`. |
| NF5 | Pomegranates over-fruited | **Fixed** | n 2, r 15, split 0.25. The crowns now carry a few dozen large fruit (`s5_pomeg_left.jpg` crop). The split wedges are too small to read at film scale, which is acceptable. |
| NF6 | s4 palms uniform; trunks are poles | **Partly fixed** | Lean `tl` 0.16, scale 0.6–1.25 and tier ranges 0.55–1.0 give real variety in height and lean. The s4 grove (31–37 s) now has the crossing, leaning trunks of a real date grove. That half is fixed. The diamond boot lattice and the darker lower 40% are in, and they read in `F2_trunk_close` at about 8 m. At s4 film distance (20–60 m), though, the trunks are still smooth tan-brown cylinders (shot3 f0168 crop `s4_trunks.jpg`), because the 8 × 16 lattice mips away to a flat average. See fix 5 in §4. |
| NF7 | Pelican primaries float | **Partly fixed** | The dashes are now embedded at x ±0.22, and there is a reddish hook. From behind (`B_pelicans`) they still read as a black "eyes and mouth" pair on a white bath-toy body. Specks in the film (s1 1–6 s), so low priority. |
| NF8 | s1 mud bar reads slate; reeds go violet in shade | **Partly fixed** | Warmer albedo plus emissive 0x1c1208. The bar's film hue moved from 74° (green-grey, pass 3 shot0 f0024) to **51° (olive-khaki)**, RGB about 84/79/48. It is no longer slate, but it is not yet buff silt (about 35–40°). The reed warm floor helps in sun. In `D_barplants` the shaded panicles are still grey-violet. In the film at 0–2 s the reed beds read buff-brown, which is good. |
| NF9 | Countryside groves sparse | **Fixed in code; not in film** | 8 m jittered grid, about 7,000 palms with shrubs at 12%. `L2_countryside` shows dense grove blocks. Problems: the blocks have hard straight edges from the mask threshold; the LOD-2 palms are 9-frond "starfish on poles"; and there are no field strips or canals between blocks. None of this appears in any shot (s2 and s6 show only city), so it is polish only. |
| N7/M6 | Tamarisk pink plumes | **Partly fixed** | Bloom card 1.0, frac 0.6, `[236,170,190]`. The plumes are still not legible in the film at 0–4 s: the foreground tamarisk reads grey-green (shot0 f0024, left). That is acceptable, because late October is the end of the second flush. |
| M1 | Cedar form legible | **Not fixed** (deferred) | `I_d2_summit_above` and s6 52–58 s: the cedar still cannot be told apart from pine and juniper. The core lift 0.05 → 0.075 helps a little. The grove-region luminance at 52.25 s is RGB 66/58/31 (pass 3: 52/44/23). |
| m2 | Palm trunk smooth | **Partly fixed** | See NF6. |
| m10 | Wind (Shamal bend) | **Not fixed** | No mean directional bend. Minor. |
| m11 | Donkey bray | **Not fixed** | Still no bray in `tools/audio.py`. |
| m12 | Cheap extra fauna | **Not fixed** | Optional. s5a in particular has no bird life at all (see NF15). |

---

## 3. New findings

**NF9. MUST-FIX (cheap): the house sparrows read as tan peanuts.** In s5, 42–48 s, they sit in frame at the bottom left beside the hoopoe (shot5 f0036 at x≈185, y≈660 and y≈730; crop `s5_hoopoe_sparrow.jpg`; `S_sparrow`).
- In `fauna.js`, `/* house sparrows */`, the bird is a body ellipsoid with a sphere set directly on top (head at y 0.1, z 0.06), a plank tail, and no wings, bill or markings, all in one flat tan. From the s5 lens, which is nearly level, it reads as a two-ball snowman, gourd or peanut.
- Fix:
  - Move the head forward and down: `translate(0, 0.085, 0.075)`, radius 0.03.
  - Tilt the body nose-up 0.25 rad, so the tail is cocked.
  - Add a conical bill: `ConeGeometry(0.012, 0.025, 4)`, `rotateX(π/2)`, at `(0, 0.082, 0.11)`, colour 0x3a3430.
  - Switch to vertex colours, as `birdGeo` does, so each part gets its own tint:
    - grey crown: a `[0.55,0.55,0.58]` cap box on top of the head;
    - black bib: a box `(0.03, 0.025, 0.01)` at the throat, `[0.12,0.1,0.1]`;
    - pale cheeks: `[0.85,0.82,0.75]`;
    - folded wings: two boxes `(0.012, 0.03, 0.07)` at x ±0.035, y 0.07, colour 0x5a3e26, each with a single buff wing-bar stripe.
  - Change the instance colours `0x6a4c32 / 0x7a5a3e` to a greyer `0x7a6a5a / 0x6e5a48`, so the warm key does not push them orange.
  - If time is short, a much cheaper fix is to move the three `onWalk` spots outboard to |z| ≥ 5.5 (out of the lens). Sparrows are not essential to the shot, and the hoopoe and doves carry it.

**NF10. MUST-FIX: pomegranate (and other) fruit glow when backlit.** In s5a, 37.5–42 s, the pomegranates either side of the arbour have bright scarlet dots on the shadow side (shot4 f0060 at x 620–700 and 1200–1330; crop `s5a_arbour.jpg`). Fruit is opaque and should silhouette dark red-brown in contre-jour.
- Cause: `transmit()` in `vegetation.js` (l.88) adds `diffuseColor * fogSunColor * uTransK * (0.35 + 0.65*back)` to every texel of the leaf card, including the fruit painted into it.
- Fix: in the injected GLSL, mask out the red-dominant texels:
  ```glsl
  float fruitM = smoothstep(0.18, 0.32, diffuseColor.r - diffuseColor.g);
  gl_FragColor.rgb += diffuseColor.rgb * fogSunColor * uTransK * (0.35 + 0.65*back) * (1.0 - 0.9*fruitM);
  ```
  Pomegranate red (#9c2a1a, r−g ≈ 0.45) is masked out. Autumn-yellow leaves (r−g ≈ 0.05–0.15) keep their transmission. Quince (#a88420, r−g ≈ 0.2) is half-masked, which is about right for a thick-skinned fruit.
- Check with `{"at":39.5}`: the fruit should read as dark garnet beads against the glowing leaves.

**NF11. MUST-FIX (visible on every post for all of s5, 42–48 s): the vine stocks are buried in the posts and read as a carved ribbon.** See shot5 f0036 at the left posts (x≈40, x≈300) and the right post (x≈1500); crops `s5_pomeg_left.jpg` and `s5_stock_right.jpg`; `U2_stock`.
- In `pergolaVines`, the helix radius `rr = 0.125` is inside the post's corner radius (half-width 0.11, so 0.155 at the corners, `architecture.js` l.216). The tube (r 0.045 → 0.028) is therefore half inside the timber, and only a flat strip spirals round the post.
- Its colour 0x5e4a38 is also nearly the timber colour, so the stock reads as part of the post.
- A real arbour vine has a single gnarled, shaggy grey-brown trunk that rises beside the post and is tied to it. It is not wound round it like a barber pole.
- Fix in `pergolaVines`, the `stocks` loop:
  - Put the stock centre at the post's outer corner: `x + 0.16`, `z ± 0.16` outward.
  - Rise nearly straight, with a sinuous wobble, `pts = (st.x + 0.16 + 0.035*sin(u*7+ph), st.y0 + u*H, st.z + sgn*(0.16 + 0.03*cos(u*5+ph)))`.
  - Wrap only the top 15% half a turn onto the beam.
  - Radius 0.07 at the foot, tapering to 0.035, with a 0.09 root flare over the lowest 0.15 m.
  - Material: use `barkMat()` with `color 0x8a7a68` (grey-brown, exfoliating), not the flat 0x5e4a38.
- It must still clear the walk: posts are at |z| 2.9, so the stock at |z| 3.06 is outboard. The royal path |z| < 2.5 stays clear.

**NF12. POLISH: the grape bunches are faceted dice on strings, hanging bare.** (shot5 f0036 top; crop `s5_arbour.jpg`.)
- In the `fruit` block of `pergolaVines`: 16 `OctahedronGeometry` berries of 2.2 cm, 0x3a2236.
- Fix:
  - Use `IcosahedronGeometry(1,1)`, 30 berries per bunch, in a conical bunch (rad 0.09 at the shoulder, tapering to 0.02 over 0.25 m).
  - Dusty bloom colours `0x4a3448 / 0x6a5068`, roughness 0.7 (grapes have a matte bloom, not a 0.4 sheen).
  - Make every fringe within 0.2 m of a bunch wider (`w 0.8–1.0`), so each bunch hangs *in* leaves.
  - Raise the bunch probability per fringe from 0.35 to 0.5, and place the bunch at `y − 0.12`, not `−0.22…−0.47`.

**NF13. POLISH: the hoopoe has no legs, and its body still glows.** (`H_hoopoe`; 42–48 s, bottom left.)
- Add two legs, `CylinderGeometry(0.005, 0.005, 0.03, 4)`, colour 0x2a2420, and lift the group 0.025.
- Body `buff` → `0x7a5a48` with roughness 1.0. The s5 exposure of 1.28 is pushing it to orange.
- Optional: make the crest erect for 0.4 s every few seconds (a hoopoe raises its crest on landing or when alarmed, which is a nice beat when the party approaches at about 45 s).

**NF14. POLISH (not on screen): the countryside cores have hard edges and skeletal LOD-2 palms.** (`L2_countryside`, `L3_grove_ground`.)
- In `planting.js`, grove loop: replace the hard `< 1.45` cut with a probabilistic edge, `if (R() > smoothstep(1.2, 1.7, mask)) continue`.
- In `buildPalm`, lod 2: `NF` 9 → 12 and frond width 1.6 → 2.0, so the crowns read as full domes from 300 m and more.
- Add a few `shrub` field-strip rows between blocks.
- Not visible in the film, so do this only if s2 or s6 is ever re-framed.

**NF15. POLISH: s5a (37.5–42 s) has no bird life.** The reverse shot looks into a quiet garden with the sun behind it. Two or three swallows or doves crossing high against the glowing sky would read as dark silhouettes and add life, at no risk.
- Reuse the `swallows` flock in `fauna.js` with one extra loop: centre (20, 33, 0), R 10, y 31–34, timed so that one crosses the frame at about 39 and about 41 s.

**NF16. NOTE (renderer, not flora): alpha-dither grain on the backlit crowns in s5a.** The cypress and cedar edges show salt-and-pepper speckle (crop `s5a_left.jpg`). This is the `alphaToCoverage` dither without real MSAA, magnified by the bloom. It is outside my lane. If a cheap pass is available, `alphaTest 0.3 → 0.45` on the conifer needle cards (`leafMat` for cypress and cedar) would reduce it, at some cost to fill.

**NF17. NOTE: the donkey's ears read as horns** (`M2_donkey`). The ears are thin cones (r 0.045) with dark tips standing up, and they read as two black spikes. Use a flattened cone, `scale(1.6, 1, 0.55)`, r 0.06, set back 0.35 rad. It is not visible in the film, so this is noted only.

### Behaviour and motion
- The doves walk, peck head-up and hop, and the royal party flushes them. The behaviour is credible, and the pecking cadence is no longer a constant head-down.
- The sparrow hop cycle (2.3 s, 8 cm) is right for *Passer*. The hoopoe probing, the egret echelon (s1 0.25–2 s), the wader strikes and the swallows over s4 (34 s, upper sky) are all appropriate.
- The palm sway and the s4 pomegranate flutter look natural at 24 fps.
- There is still no mean wind bend (m10). Polish only.

---

## 4. Top 6 prioritised fixes

**Must-fix for the final** (all cheap, all in hero frames):

1. **NF11, vine stocks.** In `vegetation.js` `pergolaVines` (stocks loop), move the stock to the post's outer corner (`x + 0.16`, `z ± 0.16` outward). Make it rise nearly straight with a ±0.035 wobble and only half a turn onto the beam. Radius 0.07 → 0.035, with a root flare. Use `barkMat()` tinted 0x8a7a68, so it no longer reads as a ribbon carved into the post.
2. **NF9, sparrows.** In `fauna.js` (sparrow block): move the head forward to (0, 0.085, 0.075); add a bill, a black bib, a grey crown and two dark folded wings with buff bars; tilt the body nose-up 0.25; use greyer instance colours 0x7a6a5a / 0x6e5a48. The quick alternative is to move the three `onWalk` spots out to |z| ≥ 5.5.
3. **NF10, backlit fruit glow.** In `vegetation.js` `transmit()`, multiply the transmission term by `(1 − 0.9 * smoothstep(0.18, 0.32, diffuseColor.r − diffuseColor.g))`. Check at `{"at":39.5}`.

**Polish:**

4. **NF13 + NF12, the summit walk.**
   - Hoopoe: legs (r 0.005, 0.03 m, 0x2a2420), lift 0.025, buff 0x7a5a48.
   - Grape bunches: `IcosahedronGeometry(1,1)`, 30 berries in a cone, 0x4a3448 / 0x6a5068 at roughness 0.7, each hanging inside a widened fringe (w 0.8–1.0), with the bunch probability at 0.5.
5. **NF6 remainder, palm trunks at distance.** In `textures.js` `palmTrunkTexture`, go from `NC 8 / NR 16` to `NC 5 / NR 9`, so each boot is about 2× larger and survives the mips. Widen the dark gap from 3 to 5 px and set the base to #241c12. In `palms()`, raise `trunkMat` `normalScale` to 2.5. Target: horizontal "boot" banding that is visible at 30 m in shot3 f0168.
6. **NF8 + NF15 + m11, background life.**
   - Mud bar: silt 0xb09468 → 0xb8986a, and add `envMapIntensity 0.4` with `userData.envExplicit`, to reach a hue of about 40°.
   - s5a: two or three swallows crossing high, at about 39 and 41 s.
   - One distant donkey bray in s4 at about 31 s: −30 dBFS, low-passed at 3 kHz, panned left.

Deferred and acceptable: cedar silhouette (M1), countryside polish (NF14, not on screen), Shamal bend (m10), pelican form (specks in the film), and the tamarisk plumes (season-appropriate as they are).
