# Pass 5 review: Flora and fauna (archaeobotany and zooarchaeology)

Reviewer brief: are the plants and animals authentic for c. 575 BCE, late October, at golden hour? I checked species, morphology and scale, planting logic, seasonality, and animal behaviour.

Materials checked:
- `review/pass5/hanging_gardens_pass5.mp4`: the contact sheets for s5a and s5.
- Raw 1920×804 frames:
  - shot0 f0024 (1.0 s);
  - shot3 f0168 (34.0 s);
  - shot4 f0060 (39.5 s), compared side by side with pass-4 shot4 f0060;
  - shot5 f0036 (43.0 s) and f0084 (45.0 s).
- The diff `54985b4..HEAD` of `src/lib/{fauna,vegetation,textures}.js`, and `tools/audio.py` (donkey bray).
- Diagnostic stills: 10 views on port 8265 at 1600×670, in `/tmp/claude-0/s/256094680244/scratchpad/rev5_florafauna/out/`. The views are defined in `.../rev5_florafauna/views.json` and use the same names as in pass 4.
- Crops: `/tmp/claude-0/s/256094680244/scratchpad/rev5_florafauna/crops/`.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Pass 5 | Verdict |
|---|---|---|---|---|---|---|
| (a) Species selection and placement | 7 | 8 | 8.5 | 9 | **9** | No change to the species list, and none was needed. The garden lists suit a Neo-Babylonian palace garden: date, pomegranate, quince, fig, olive, vine, cypress, cedar, pine, tamarisk and poplar. Tier 0 is balanced. The s5a grove (37.5–42 s) shows the "mountain" conifers, the date palm against the sun, and pomegranates either side of the arbour. It stays at 9, not 10, because the countryside cores are skeletal at LOD 2 (not on screen) and the cedar still cannot be told apart from the pine (M1, deferred). |
| (b) Botanical form and seasonal state | 4 | 6.5 | 7.5 | 8 | **8.5** | **Vine stocks:** they are now separate slender trunks beside the posts, not a ribbon carved into them (shot5 f0036; `U2_stock`). They are still smooth and pale (NF11r). **Grapes:** the bunches are now round-berried tapering clusters that read as grapes at film scale (shot5 f0036, top left and top right; `G_grapes`). **Backlit pomegranates:** they no longer glow scarlet in s5a. The side-by-side crop of pass-4 and pass-5 f0060 shows crimson beads where there was orange glow. **Palm trunks:** at s4 film distance they are still smooth poles (shot3 f0168, `s4_trunks.jpg`). This is deferred, so it costs only half a point. |
| (c) Fauna selection, behaviour and form | 4 | 6 | 7 | 7.5 | **8** | **Sparrows:** they now have a bill, bib, wing, wing-bar, legs and a cocked tail, and they read as small passerines (`sparrow_close.jpg`, `sparrow2.jpg`). Under the s5 key they are still uniformly orange-tan. **Hoopoe:** it has legs now, but they are **stilts**: about 8.5 cm of bare leg against a real tarsus of about 2.3 cm. In the hero frame it reads as a wader or sandpiper (shot5 f0036 at x≈420, y≈690; f0084; `H_hoopoe`). This is the one new form error. **Swallows:** they cross the s5a sky gap at 38.4–42 s (f0060 at x≈1165, y≈30 and x≈925, y≈85), and their behaviour (hawking at dusk) is right. **Donkey bray:** now in the score at 31.25 s. |
| (d) Anachronisms and errors | 7 | 8 | 8.5 | 9 | **9** | Nothing anachronistic has been added. The only misreads are of form: the stilt-legged hoopoe, and the donkey's ear "horns" (`M2_donkey`, off screen). The grapes still hanging in late October are fine: the main vintage is Aug–Sep, but late cultivars and bunches left to raisin on the vine are plausible, and the yellowing leaves agree with the season. |
| (e) Visual believability of vegetation and wildlife | 5 | 6.5 | 7.5 | 8 | **8.5** | **s1 mud bar:** now buff silt, hue **44°** and RGB 99/83/43 (pass 4: 51°, 77/72/43; shot0 f0024 at x 700–880, y 580–700). This is fixed. **s5a contre-jour:** it no longer has the "Christmas-light" fruit. **Cypress alphaTest 0.4:** the edge speckle on the s5a cypresses is only marginally reduced (`s5a_cyp_pass4/pass5.jpg`). This is a renderer issue, noted only. **Reeds:** the shaded reed panicles are still grey-violet in `D_barplants`. They read buff in the film at 0–2 s, so this is minor. |

**Overall: about 8.7 / 10, up from 8.4.** All three pass-4 must-fixes were acted on, and all three now show in the film. The one regression is the new hoopoe legs, which are three to four times too long and sit in the s5 hero frame for 6 s. They are a two-line fix.

**MUST-FIX: one.** NF18, the hoopoe's stilt legs. It is cheap, it was introduced in pass 5, and it is in frame from 42 to 48 s. Everything else below is polish.

---

## 2. Status of pass-4 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| NF9 | Sparrows read as tan peanuts | **Mostly fixed** | The bird is rebuilt with vertex colours and has a bill, bib, cheeks, wings with bars, legs and a tilted body. In `S_sparrow` and `H_hoopoe` (background) it reads unmistakably as a small passerine. Two things remain. First, the whole bird renders as one orange-tan under the warm s5 key, so the grey crown and grey underparts cannot be seen (shot5 f0036 at x≈185, y≈660 and 730). Second, the wing slabs (0.012 m boxes) stand proud of the body like saddle-bags in close-up. Neither shows at film scale. In the film the foreshortened bird at y≈730 is still a small blob, but it reads as a bird. |
| NF10 | Backlit fruit glow (s5a) | **Fixed** | `fruitKeep()` is applied both to the `transmit()` term and to the `foliage()` back-light term. In pass-4 and pass-5 f0060 side by side, the fruit has gone from glowing orange-scarlet to crimson beads. Mean red-pixel RGB in the arbour-flank region: 156/90/45 in pass 4, 132/73/37 in pass 5. Ideally the fruit would be darker still, garnet, but it no longer reads as emissive. |
| NF11 | Vine stock buried in post, reads as ribbon | **Partly fixed** | The stock is now a separate sinuous trunk outboard of each post, rooted in the paving, with a root flare and half a turn onto the beam. It is no longer a barber-pole ribbon. Remaining problems (see NF11r): it renders **pale, smooth tan** (shot5 f0036, x≈250 and x≈490; `s5_stockL.jpg`), and the S-curved, out-flaring foot reads like a liana or aerial root rather than an old, gnarled, shaggy *Vitis* trunk. |
| NF12 | Grape bunches are faceted dice, hanging bare | **Mostly fixed** | They are now 30 icosphere berries in a tapering cone, matte (roughness 0.7), with widened fringes. They read as grape bunches in the film (shot5 f0036 at x≈500, y≈20; x≈580, y≈140; x≈1280, y≈140; x≈1500, y≈25). The colour renders mauve-pink rather than blue-black. That is acceptable for a red cultivar. Several bunches still hang on the outer edge of the fringe rather than inside it (`s5_grapeR.jpg`). |
| NF13 | Hoopoe legless, body glows | **Regressed in form, fixed in colour intent** | The legs were added, but as `CylinderGeometry(0.005,0.005,0.09)` with the body *lifted* 0.025. That leaves about 8.5 cm of bare leg under a body 12 cm deep, so the bird stands like a sandpiper (`H_hoopoe`; `s5_hoopoe_45s.jpg`). The buff was changed to 0x725446 at roughness 1.0, but it still renders salmon-orange under the s5 key. See NF18. |
| NF6 (rem.) | Palm trunks are poles at s4 distance | **Partly fixed (deferred)** | Boots are now 5×10 per tile, with wider gaps and `normalScale` 2.5. At about 8 m (`F2_trunk_close`) the trunks show a fibrous texture, but it reads as *vertical* fibre striation, not horizontal boot rings. At s4 film distance (shot3 f0168) the trunks are still smooth brown poles. This is listed as deferred, so it is not scored hard. |
| NF8 | Mud bar olive-khaki; violet reeds | **Bar fixed; reeds not fixed** | The bar's hue went from 51° to 44°, buff silt. The shaded panicles are still grey-violet in `D_barplants`. |
| NF14 | Countryside hard edges, skeletal LOD 2 | **Not fixed** | Not on screen. Polish only. |
| NF15 | s5a has no bird life | **Fixed** | Three swallows on one-shot Bézier swoops. They read as birds against the sky at 39.5 s (f0060, top right). Through the haze and bloom they render mid-grey rather than near-black, which is acceptable. |
| NF16 | Alpha-dither speckle on backlit conifers | **Marginal** | With cypress `alphaTest` at 0.4 the speckle is about the same (`s5a_cyp_pass5.jpg`). This is a renderer limitation. |
| NF17 | Donkey's ears read as horns | **Not fixed** | Off screen. Noted only. |
| m11 | Donkey bray | **Fixed** | `donkey_bray()` in `tools/audio.py` l.1279, at 31.25 s, panned −0.3, −26 dB pre-master. |
| m10 | No mean Shamal bend | **Not fixed** | Minor. |
| M1 | Cedar silhouette | **Not fixed (deferred)** | — |

---

## 3. New findings

**NF18. MUST-FIX (cheap, a pass-5 regression): the hoopoe stands on stilts.** It is in frame for all of s5, 42–48 s, at the bottom left (shot5 f0036 at x≈420, y≈690; f0084 at x≈380, y≈700; `H_hoopoe`).
- *Upupa epops* has short legs. The visible tarsus is about 2–2.5 cm, and on the ground the bird looks low-slung, almost crouched, while it probes. Here the legs run y 0 to 0.09, and the belly (body centre 0.145, half-height 0.06) clears the ground by 8.5 cm, which is the proportion of a wader.
- Fix in `fauna.js`, hoopoe block:
  - `for (const o of hp.children) o.position.y += 0.025` → `-= 0.03`. The body centre goes to 0.09 and the belly to about 0.03.
  - Legs: `CylinderGeometry(0.005, 0.005, 0.035, 4)` at `y 0.0175`, with `rotation.x 0.25` so they angle forward.
  - Head: `0.18 + 0.025` → `0.18 - 0.03`.
- Colour (optional): the body still renders as salmon. Use buff 0x6a5446 so it lands on the pinkish-cinnamon of a real hoopoe under the 1.28 s5 exposure.

**NF11r. POLISH: the vine stocks are pale, smooth "lianas".** (shot5 f0036, `s5_stockL.jpg`, `U2_stock`.)
- An old trained vine has a dark grey-brown trunk with bark that peels in long longitudinal strips, and a stiff, knotty, slightly twisted habit. It rises from a small planting pit; it does not snake across paving.
- Fixes in `vegetation.js`:
  - `stockMat`: base `[104,92,78]` → `[74,64,54]`, and `triplanar(mm, 3.0, 1.6)` → `(6.0, 1.0)` with an anisotropic vertical stretch, if available, so the grain runs along the stem.
  - Stock radius: raise the longitudinal ridge term `0.09*sin(v*6.28*3 …)` to `0.16*sin(v*6.28*7 …)` for shaggy strips.
  - Reduce the foot S-curve: the `smoothstepJS(0,0.2,u)` lean-in from `zc+0.33` → `zc+0.2`.
  - Add a 0.35 m square soil pit with a single brick kerb at each stock foot. A vine needs a root run, and the pit matches the pomegranate tree pits.

**NF19. POLISH: the sparrows and the hoopoe are orange under the s5 key.** Every grey component is multiplied into warm tan.
- Sparrow instance colours: `0x7a6a5a / 0x6e5a48` → `0x6a6662 / 0x605a54`.
- Crown vertex colour: `[0.95,0.98,1.08]` → `[0.8,0.86,1.0]`.
- Belly: `[1.2,1.22,1.24]` → `[1.15,1.2,1.3]`.
- This keeps a warm cast, but the grey and brown pattern of a male *Passer* becomes visible.
- Also pull the wing boxes in from `sx*0.035` to `sx*0.03` so they sit flush with the body.

**NF20. NOTE: the backlit pomegranate fruit is crimson, not garnet.** The mask works. If a final touch is wanted, raise the mask to `1.0 - 0.97*smoothstep(0.12, 0.28, …)` and darken the fruit `rim` from `#6a1a10` to `#4a120a` in `SPECIES.pomegranate.tex.fruit`. That gives the dark beads of real contre-jour. Polish only.

**NF21. NOTE: the palm trunk fibre reads vertical.** In `palmTrunkTexture` the four fibre strokes per boot are drawn vertically, so at mid distance the trunk reads as striated, like a coconut palm, rather than ringed with boots. Remove the fibre strokes, or make them diagonal, and darken the lower-edge shadow stop (`rgb(52,40,28)` → `rgb(34,26,18)`) so the *horizontal* boot rings dominate. The s4-distance part is deferred, so this is polish.

### Behaviour and motion
- **Swallows (s5a):** low, fast swoops at golden hour, which is correct hawking behaviour for *Hirundo rustica*. Late October is late in the autumn passage, but birds are still passing through Iraq, and resident red-rumped swallows are also plausible.
- **Doves:** the s5 doves (walking and pecking) are unchanged and credible.
- **Hoopoe:** probing is fine, but the bird needs to sit low (NF18).
- **Sparrows:** the 2.3 s hop cycle is correct.

---

## 4. Top 6 prioritised fixes

**MUST-FIX**

1. **NF18, hoopoe legs.** In `fauna.js`, hoopoe block: change the child lift `+= 0.025` to `-= 0.03`; set the legs to `CylinderGeometry(0.005,0.005,0.035,4)` at y 0.0175 with rotation.x 0.25; set the head y to `0.18 - 0.03`. Check with `H_hoopoe` and `{"at":43}`.

**Polish**

2. **NF11r, vine stock.** In `vegetation.js`: `stockMat` base `[74,64,54]`; longitudinal ridges `0.16*sin(v*6.28*7…)`; foot lean `zc+0.2`; a 0.35 m kerbed soil pit at each foot.
3. **NF19, bird colour under the warm key.** Sparrow instance colours `0x6a6662 / 0x605a54`, crown `[0.8,0.86,1.0]`, wings at `sx*0.03`. Hoopoe buff `0x6a5446`.
4. **NF12 remainder, grapes.** Move each bunch 0.05 m inboard (`z ± 0.11` instead of `± 0.16`) so it hangs inside the widened fringe. Optionally shift half the bunches to blue-black `0x2e2438`, a mixed-cultivar arbour.
5. **NF20, fruit garnet in contre-jour.** Mask `1.0 - 0.97*smoothstep(0.12,0.28,r-g)`; pomegranate fruit `rim` `#4a120a`.
6. **NF21 / NF6, palm boots.** In `palmTrunkTexture`, drop the vertical fibre strokes and set the shadow stop to `rgb(34,26,18)`. The s4-distance part is deferred, so treat it as optional. Then, if time allows, the reed shade floor (NF8): reed panicle colour `[200,170,120]` → `[205,175,128]`, with a warm `emissive 0x140c04` so shaded panicles stop going violet.

Deferred and acceptable: the cedar silhouette (M1), the countryside cores (NF14), the Shamal bend (m10), the pelican form, the donkey's ears (NF17, off screen), and the conifer alpha speckle (NF16, renderer).
