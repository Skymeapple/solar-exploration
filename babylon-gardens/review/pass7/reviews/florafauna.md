# Pass 7 review: Flora and fauna (archaeobotany and zooarchaeology)

Brief: are the plants and animals authentic for c. 575 BCE, late October, at golden hour? Species, morphology and scale, planting logic, seasonality, behaviour.

Material checked:
- `git show e21d30d`. The only flora/fauna change in pass 7 is the sparrow plumage in `src/lib/fauna.js` `makeBirds()`: mantle `[0.85,0.72,0.6]`, belly `[1.3,1.32,1.36]`, crown `[0.7,0.78,0.95]`, wings pulled in to `sx*0.03`. `vegetation.js` and `textures.js` are unchanged.
- Contact sheets `review/pass7/sheets/s5_summit.jpg` and `s6_farewell.jpg`.
- Raw frames: pass-7 shot5 f0036 (43.0 s), compared side by side with the pass-6 f0036 crop. Crops are in `/tmp/claude-0/s/256094680244/scratchpad/rev7_florafauna/crops/`.
- Diagnostic stills on port 8265 at 1600x670: `S_sparrow`, `S2_sparrow_film`, `H_hoopoe`, `U2_stock`, `G_grapes`, `D_barplants`, `F43` and `F45`. They are in `/tmp/claude-0/s/256094680244/scratchpad/rev7_florafauna/out/`.
- `tools/audio.py` bird section (l.1091–1225). The score is new in this cut.

## 1. Scores

| Criterion | P1 | P5 | P6 | **P7** | Justification |
|---|---|---|---|---|---|
| (a) Species selection and placement | 7 | 9 | 9 | **9** | No change. The list of species is right for a Neo-Babylonian royal garden. The cedar still cannot be told from the pine (M1, deferred). |
| (b) Botanical form and seasonal state | 4 | 8.5 | 8.5 | **8.5** | Nothing changed in the vegetation code. The vine stocks are still smooth, S-curved poles with no planting pit (`U2_stock`, 42–48 s). The grapes are still mauve, and some bunches hang outboard of the leaf fringe (`U2_stock`, top centre). |
| (c) Fauna selection, behaviour and form | 4 | 8 | 8.5 | **8.5** | The sparrow change is in the code but cannot be seen at delivery scale. The pass-6 and pass-7 crops of f0036 are almost identical: the sparrows at x≈185, y≈660 and x≈175, y≈730 are still uniform warm brown, and neither the grey crown nor the pale belly separates. In close-up (`S_sparrow`) the wing boxes are tucked in a little, but they are still rectangular slabs with square ends. The hoopoe is unchanged and good. |
| (d) Anachronisms and errors | 7 | 9 | 9.5 | **9.5** | No anachronisms. The audio roster is correct for Mesopotamia: house sparrow, laughing dove, grey heron, little egret, hoopoe and barn swallow. One soft seasonality point is the hoopoe song in October (NF24, polish). |
| (e) Visual believability of vegetation and wildlife | 5 | 8.5 | 8.5 | **8.5** | No change. The shaded reed panicles are still grey-violet (`D_barplants`), but they read buff in the film. The conifer alpha speckle comes from the renderer and is deferred. |

**Overall: about 8.9 / 10, unchanged.**

**MUST-FIX: none.** The film is deliverable from a flora/fauna standpoint. Everything below is polish.

## 2. Status of pass-6 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| NF11r | Vine stocks are smooth "lianas" | **Not fixed** | `vegetation.js` is untouched. `U2_stock` and 42–48 s show the same smooth bent poles, still with no pit. |
| NF19 rem. | Sparrow plumage (belly, mantle, crown, wings) | **Partly fixed** (code done; not visible on screen) | All the suggested values were applied. At 43 s and 45 s the birds are about 40 px and still read as one tan-brown body. The s5 key and the 1.28 exposure flatten the change. In close-up the wings are still box slabs. |
| NF12 rem. | Grapes outboard of the fringe; mauve colour | **Not fixed** | `U2_stock`: mauve bunches hang below the beams, clear of the leaves. |
| NF8 | Shaded reed panicles look violet | **Not fixed** | `D_barplants` is unchanged. In the film they still read buff at 0–2 s. |
| NF21 / NF6 | Palm boots; palms look like poles at s4 | **Not fixed (deferred)** | — |
| NF22 | Hoopoe crest is a flat slab | **Not fixed** | `S2_sparrow_film` and `H_hoopoe`: the folded crest is still a rust-coloured block with no black tips. It cannot be seen at film scale. |
| NF23 | Sparrows near the procession | **OK, no action** | — |
| M1, NF14, NF16, NF17, m10 | Deferred items | **Deferred** | — |

## 3. New findings

**NF24. POLISH: the hoopoe song is out of season.** `audio.py` l.1213 has the hoopoe sing "oop-oop-oop" at 42.8, 45.9 and 49.0 s.
- *Upupa epops* sings mainly from February to July, as territorial song. In late October it is largely silent; at most it gives a harsh "schaar" alarm or a soft croak.
- It also sings from a perch, not while probing the ground as the on-screen bird is.
- Fix: keep one call at most and make it the dry rasp. In `hoopoe()`, replace the call with a 0.25 s band-passed noise burst at 1.5–4 kHz, or drop the calls at 45.9 and 49.0 s.
- An expert birder would notice this. Most viewers would not.

**NF25. NOTE: the sparrow plumage change is invisible at film scale, so the fix needs a different lever.**
- At about 40 px, plumage is read through the contrast between body parts, not through tints of a few percent.
- To get a sparrow read, raise the contrast:
  - black bib `[0.08,0.07,0.07]`, about 1.5x larger: `BoxGeometry(0.034,0.036,0.014)`;
  - pale cheek `[1.6,1.58,1.55]`;
  - mantle streaks: two dark `[0.35,0.25,0.18]` boxes on the back.
- Also round off the wing slabs. Replace the wing `BoxGeometry(0.012,0.03,0.07)` with a flattened `SphereGeometry(1,6,4).scale(0.008,0.016,0.038)`.

**Season check (unchanged and still correct).** Ripe dates, ripe and split pomegranates, late grapes, yellowing poplar, fig and vine leaves, and swallows on autumn passage all fit late October. The laughing dove, grey heron and little egret calls are plausible all year round.

## 4. Top 6 prioritised fixes (all polish)

1. **NF11r, vine stock form** (in frame for all of 42–48 s). In `vegetation.js`:
   - add a ridge term to the stock radius, `0.16*sin(v*6.28*7)`;
   - set the `stockMat` triplanar scale to `(6.0, 1.0)`;
   - reduce the foot offset from `zc+0.33` to `zc+0.2`;
   - add a 0.35 m kerbed soil pit at each foot.
2. **NF25, sparrow legibility.** In `fauna.js` `makeBirds()`: a bigger, blacker bib `[0.08,0.07,0.07]`, cheek `[1.6,1.58,1.55]`, two dark mantle streaks, and ellipsoid wings in place of the boxes.
3. **NF12, grapes.** Move the bunches inboard to `z ± 0.11`, inside the leaf fringe, and recolour half of them blue-black `0x2e2438`.
4. **NF24, hoopoe audio.** In `tools/audio.py` l.1213, cut the calls to one at 42.8 s, or replace the song with a short harsh "schaar" for the season.
5. **NF8, reed shade.** Reed panicle colour `[205,175,128]` plus emissive `0x140c04` (s1, 0–2 s).
6. **NF22, hoopoe crest tips.** Add a small black box at the end of each crest element. This only shows in close-up.

Deferred and acceptable: cedar silhouette (M1), palm boots and poles (NF21/NF6), countryside LOD (NF14), conifer alpha speckle (NF16), donkey's ears (NF17), Shamal bend (m10).
