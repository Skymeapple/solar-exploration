# Pass 6 review: Flora and fauna (archaeobotany and zooarchaeology)

Brief: are the plants and animals authentic for c. 575 BCE, late October, at golden hour? Species, morphology and scale, planting logic, seasonality, behaviour.

Material checked:
- Pass-6 contact sheet `review/pass6/sheets/s5_summit.jpg`.
- Raw 1920x804 frames:
  - shot0 f0024 (1.0 s);
  - shot3 f0168 (34.0 s);
  - shot4 f0060 (39.5 s), compared side by side with pass-5 shot4 f0060;
  - shot5 f0036 (43.0 s) and f0084 (45.0 s).
- Diffs of commits `96c5e07` (hoopoe) and `7eb663f` (vine stock, sparrows, pomegranate) in `src/lib/{fauna,vegetation,textures}.js`.
- Diagnostic stills on port 8265 at 1600x670: the 10 pass-5 views plus `F43`, `F45` and `S2_sparrow_film`. Views are in `/tmp/claude-0/s/256094680244/scratchpad/rev6_florafauna/views.json`; output is in `/tmp/claude-0/s/256094680244/scratchpad/rev6_florafauna/out/`; crops are in `/tmp/claude-0/s/256094680244/scratchpad/rev6_florafauna/crops/`.

## 1. Scores

| Criterion | P1 | P2 | P3 | P4 | P5 | **P6** | Justification |
|---|---|---|---|---|---|---|---|
| (a) Species selection and placement | 7 | 8 | 8.5 | 9 | 9 | **9** | No change, and none needed. The orchard and conifer list fits a Neo-Babylonian royal garden. Holding at 9 because the cedar still cannot be told from the pine (M1, deferred). |
| (b) Botanical form and seasonal state | 4 | 6.5 | 7.5 | 8 | 8.5 | **8.5** | **Vine stocks:** now dark grey-brown, a real improvement in tone (`U2_stock`; shot5 f0036 at x≈220 and x≈380). They are still smooth, S-curved "lianas" that snake out across the paving: no shaggy strips, no planting pit. **Pomegranates in contre-jour:** they now read as garnet beads (`pom_cmp.jpg`, s5a 39.5 s). **Grapes:** unchanged. They are mauve, and some hang outboard of the fringe. **Palm trunks at s4:** still poles (deferred). The gains and the remaining items roughly balance. |
| (c) Fauna selection, behaviour and form | 4 | 6 | 7 | 7.5 | 8 | **8.5** | **Hoopoe:** it now squats low on about 3.5 cm legs, belly about 3 cm off the paving, with a decurved bill, crest and zebra wings. It reads as *Upupa epops* rather than a wader (`H_hoopoe`; shot5 f0036 at x≈420, y≈690; f0084 at x≈370, y≈700). The pass-5 regression is gone. **Sparrows:** they still render cinnamon-tan under the s5 key, so the grey crown and grey underparts cannot be seen (f0036 at x≈185, y≈660 and x≈175, y≈730). The wing boxes still stand proud like saddle-bags in close-up (`S_sparrow`). |
| (d) Anachronisms and errors | 7 | 8 | 8.5 | 9 | 9 | **9.5** | No anachronisms. The one form misread on screen (the stilt hoopoe) is fixed. What remains is off screen: the donkey's ear "horns" (NF17). |
| (e) Visual believability of vegetation and wildlife | 5 | 6.5 | 7.5 | 8 | 8.5 | **8.5** | **s5a grove:** fruit no longer emissive. **s1 bar:** unchanged buff silt, hue 43.5°, RGB 99/84/43. **Reeds:** the shaded panicles are still grey-violet (`D_barplants`). They read buff in the film at 0–2 s, so this is minor. **Conifers:** the alpha speckle on backlit conifers is unchanged (renderer). |

**Overall: about 8.9 / 10, up from 8.7.**

**MUST-FIX: none.** Everything below is polish. The film is deliverable from a flora/fauna standpoint.

---

## 2. Status of pass-5 findings

| ID | Finding | Status | Evidence |
|---|---|---|---|
| NF18 | Hoopoe on stilts (must-fix) | **Fixed** | `fauna.js` l.212–217: body lowered 0.03, legs `CylinderGeometry(0.005,0.005,0.035)` at y 0.0175 with rotation.x 0.25, head at 0.15. The probing animation (l.226) only rotates, so nothing re-lifts the body. In `H_hoopoe` the toes and short tarsus show under a low body. In the film (43 s, 45 s) it is a low-slung, crested, barred bird. The body is still salmon-cinnamon (buff 0x6a5446). That is within the range of a real hoopoe's pinkish-cinnamon under a warm key. |
| NF11r | Vine stocks pale, smooth "lianas" | **Partly fixed** | Tone fixed: `stockMat` base `[74,64,54]`, which renders dark grey-brown. Form not fixed: the triplanar scale is still `(3.0, 1.6)`, there are no longitudinal shaggy ridges, the foot still S-curves out across the paving (`zc+0.33`), and there is no planting pit. At film scale (f0036, f0084) the stocks read as smooth bent poles. |
| NF19 | Sparrows and hoopoe orange under the s5 key | **Partly fixed** | The instance colours `0x6a6662/0x605a54` and crown `[0.8,0.86,1.0]` were applied. In the render the birds are a little less orange but still a uniform warm brown, and the crown does not separate. The belly change `[1.15,1.2,1.3]` and the wing inset to `sx*0.03` were not done (l.176, l.181ff). |
| NF20 | Backlit pomegranate crimson, not garnet | **Fixed** | `fruitKeep` is now `1-0.97*smoothstep(0.12,0.28,…)`, and the rim is `#4a120a`. The pass-5/pass-6 crop at 39.5 s (`pom_cmp.jpg`) shows visibly darker, garnet fruit, and about 25 % fewer bright-red pixels in the flank region (1456 → 1090). |
| NF12 rem. | Grapes outboard of the fringe; mauve colour | **Not fixed** | `s5_tl_36.jpg`: a bunch hangs clear of the leaves at the beam end (f0036 at x≈500, y≈20). Polish. |
| NF21 / NF6 | Palm boots read vertical; poles at s4 | **Not fixed (deferred)** | shot3 f0168 is unchanged. |
| NF8 (reeds) | Shaded panicles violet | **Not fixed** | `D_barplants` is unchanged. |
| NF14, NF16, NF17, m10, M1 | Countryside LOD; conifer speckle; donkey's ears; Shamal bend; cedar silhouette | **Not fixed (deferred or off screen)** | — |

---

## 3. New findings

No new errors. Nothing botanically or zoologically wrong has been introduced in pass 6. Two notes:

**NF22. NOTE: the hoopoe crest reads as a flat slab when it is folded.** In `H_hoopoe` the folded crest is one rust-coloured box behind the head. Real hoopoes carry the crest folded back as a pointed "hammer-head" whose black tips are visible. This is not legible at film scale (about 40 px bird). Optional fix: give the crest feathers black tips with a second, smaller `blk` box at the end of each crest element.

**NF23. NOTE: sparrow behaviour near people.** The three walk sparrows keep hopping within about 1.5 m of the procession, which is plausible for house sparrows in a court. Behaviour is fine; no change needed.

### Season check (unchanged, still correct)
- **Dates:** ripe orange clusters in late October are right; harvest runs August to October.
- **Pomegranates:** ripe, some split, in late October. Right.
- **Grapes:** late bunches left on the vine are plausible.
- **Leaves:** yellowing poplar, fig and vine leaves agree with the season.
- **Swallows:** they hawk at dusk in s5a, which fits the late autumn passage.

---

## 4. Top 6 prioritised fixes (all polish)

1. **NF11r, vine stock form.** In `vegetation.js`:
   - Add a longitudinal ridge term to the stock radius: `0.16*sin(v*6.28*7 + …)`.
   - Set `stockMat` triplanar to `(6.0, 1.0)`.
   - Reduce the foot lean `smoothstepJS(0,0.2,u)` offset from `zc+0.33` to `zc+0.2`, so the stock rises near the post instead of snaking across the paving.
   - Add a 0.35 m kerbed soil pit at each foot.
   This is the most visible remaining flora item: the stocks are in frame for all of 42–48 s.
2. **NF19 remainder, sparrow plumage.** In `fauna.js` l.176: belly `[1.15,1.2,1.3]`, mantle `[0.85,0.72,0.6]`. Pull the wing boxes in to `sx*0.03`. Optionally make the crown `[0.7,0.78,0.95]` so the grey cap survives the 1.28 s5 exposure.
3. **NF12 remainder, grapes.** Move the bunches inboard to `z ± 0.11` so they hang inside the leaf fringe. Recolour half of them blue-black `0x2e2438`.
4. **NF8, reed shade.** Reed panicle colour `[205,175,128]` plus emissive `0x140c04`, so shaded panicles stop going violet (s1, 0–2 s).
5. **NF21, palm boots.** In `palmTrunkTexture`: drop the vertical fibre strokes, and darken the boot shadow stop to `rgb(34,26,18)`. Deferred at s4 distance; helps the s5a/s4 mid-ground.
6. **NF22, hoopoe crest tips.** Add black tips to the crest boxes. This is the cheapest item, and it only shows in close-up.

Deferred and acceptable: the cedar silhouette (M1), countryside LOD (NF14), the conifer alpha speckle (NF16), the donkey's ears (NF17), and the Shamal bend (m10).
