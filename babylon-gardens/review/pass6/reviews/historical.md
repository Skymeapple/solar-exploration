# Pass 6: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist of Babylon under Nebuchadnezzar II. This re-checks my pass-5 review (`review/pass5/reviews/historical.md`) against the pass-6 build. Since that review:
- `88cbbfa` fixes my pass-5 N1.
- `7eb663f` contains lighting, modelling and flora fixes. The changes that matter for this review are:
  - The water-stair niche backs are now `M.brick` instead of `M.gallery`.
  - The feeder footing's bitumen runs across each culvert infill.
  - The `M.throne` glaze has head joints.
  - The grade has a highlight shoulder.
- The captions in `tools/compose.py` are unchanged.

**Material reviewed**
- All seven contact sheets in `review/pass6/sheets/`.
- Raw frames at 1920×804:
  - `pass6/shot0/f0180` and `f0210` (7.5 and 8.75 s)
  - `shot2/f0132` (23.5 s)
  - `shot5/f0060` (44.0 s), `f0110`–`f0167` (46.1–48.5 s)
- Crops in `/tmp/claude-0/s/256094680244/scratchpad/rev6_historical/`: `door060.jpg`, `door150.jpg`, `oval_seq.jpg`, `s1_crop.jpg`, `s1_crop2.jpg`.
- Source diff `69e52ea..HEAD` for `src/`: `architecture.js`, `layout.js`, `planting.js`, `people.js`, `main.js`.

No preview renders were needed. Every finding could be checked in the delivery frames.

Evidence tags: [V] verified in render or code, [K] standard scholarly knowledge, [E] my estimate.

**Overall.** The one open non-deferred item from pass 5 (N1, the sunlit block in the dark chamber) is fixed cleanly. The pass-6 modelling changes all improve the period reading: the water-stair niches now read as blind niches, not doorways, and the bitumen footing is continuous along the feeder. Nothing has regressed historically. What remains is deferred or deliberate, plus two small polish items (paving module, stone on the royal axis).

**MUST-FIX: none.** Historically, this is a releasable final.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Pass 4 | Pass 5 | **Pass 6** | Justification |
|---|---|---|---|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | 8 | 8.5 | 8.5 | 8.5 | **8.5** | Unchanged and sound. The s2 view (10.4–16.9 s) shows a one-sided theatre to the river with sheer flanks, a ~25 m summit and deep soil. In s4 (27.75–29.25 s) the gallery front has a limestone socle and lintels. Still missing: any visible stone-beam roofing of the galleries (Diod. 2.10.5) and a read of the royal lodgings beyond one glazed doorway. |
| (b) Siting and urban context | 6 | 7 | 8 | 8.5 | 8.5 | **8.5** | Unchanged. The Western Outwork siting, double inner wall, Ishtar Gate and Etemenanki are all correct relative to one another (s2, s3, s4, s6). The Northern Palace massing is deferred and the east and west walls are absent, but neither is on screen. In the s6 pull-back (52–60 s) the city grid reads well. Its uniform, flat-roofed courtyard houses are generic but plausible [K]. |
| (c) Neo-Babylonian architectural vocabulary | 6 | 8 | 7.5 | 8.5 | 9 | **9** | **Small gain, same score.** In s3 at 23.5 s (`shot2/f0132`), the water-stair niches now have brick backs in their own shadow. They read as blind recesses in a buttressed brick mass, the correct Babylonian idiom, not as open doors into the stair. The feeder footing now has continuous bitumen. The `M.throne` glazed surround has joints, so it reads as moulded glazed brick and no longer as painted plaster (`door150.jpg`). Not 10: the summit paving is still a uniform small running-bond brick (s5a 38–42 s, s5 42–48 s), with no square *agurru* module and no stone on the royal axis (pass-5 N4, not done). From the river (s1, 5–9 s) the water stair is still a stepped massif (deferred). |
| (d) Water-raising technology | 5 | 6.5 | 6.5 | 6.5 | 6.5 | **6.5** | Unchanged: 11 lifts, operators on each landing, head basin, crown channel and cistern. The shaduf geometry (post pair, beam, ball counterweight, bucket rope) is correct (`shot2/f0132`). The single-chain capacity understatement is deliberate, and I accept the reason (camera and score sync), but an expert will still notice it. |
| (e) On-screen captions: paraphrase and attribution | 7 | 9 | 9 | 9 | 9.5 | **9.5** | Text unchanged and accurate: Diod. 2.10.2 and 2.10.5, Strabo 16.1.5 with the screw/shaduf note, and Berossus *apud* Josephus *C. Ap.* 1.141. The opening line, "c. 575 BCE · the reign of Nebuchadnezzar II", is consistent: it is the date of the final Ishtar Gate phase, inside his reign (604–562). Under the Berossus caption, stone is visible from 42 s on (post bases, plinth, threshold). In s5a (38.6–42 s) the stone is still marginal because the shot is backlit, so (e) stays at 9.5, not 10. The end-title disclaimer is exemplary. |
| (f) Anachronisms and popular-culture errors | 6 | 8 | 8.5 | 9 | 9 | **9.5** | **Up.** The pavilion doorway now opens onto a dark reception chamber with no lit kerb inside (`door060.jpg`, `door150.jpg`; 42–49 s). This is the correct Southern-Palace reading of a throne-room suite. The inward-swinging leaves are still correct. The warm sunlit oval behind the king at 46–48.5 s (`oval_seq.jpg`) is not an object. It is the sunlit base of the wall below the parasol's shadow, a lighting effect with no historical issue. Remaining: the shaven summit priest with a bowl (deferred, low). |

## 2. Status of pass-5 findings

| ID | Finding | Status | Evidence / note |
|---|---|---|---|
| N1 (pass 5) | Sunlit brick block inside the "dark chamber" | **Fixed** | `88cbbfa`: `layout.js bedRects` east bed starts at `PAVILION.x1 + 4.5`, and the `planting.js` keep-out is at `x1 + 4.5`. Through the doorway, 42–49 s, there is only shadow and the inward-swung leaves (`door060.jpg`, `door150.jpg`). |
| N2 (pass 5) | Moat capped at x 1500 | Still correct | No change. |
| N3 (pass 5) | Wet-brick strips; stone-cheeked drain | Still correct, improved | The strips are narrower, start below the lip and use a lighter brick tone (`7eb663f`). They read as damp staining rather than painted stripes (s4, 28–31 s). |
| N4 (pass 5) | Summit paving: no *agurru* module, no stone runner | **Not fixed** | `architecture.js` l.18 `paving` is still the generic `brickTextures`. There is no runner in `buildPavilion`. Polish. |
| Pass-4 N1 | Water stair reads as a ziggurat from the river | Not fixed (deferred) | `s1_crop2.jpg` (8.75 s): at full resolution, the shaduf beams and operators along the flights make it read as a working stair. LOW. |
| F5 | Summit priest | Not fixed (deferred) | `main.js` l.204. LOW. |
| D2 | Single shaduf chain | Not fixed (deliberate) | Judgement unchanged: defensible and not a must-fix. It is what holds (d) at 6.5. |
| Pass-3 N3 | Northern Palace massing | Not fixed (deferred) | Only in haze, s2 9–12 s. |
| B7 / N9 | Unwalled east and west city | Not fixed | Never on screen. |

## 3. New findings

**N1 (NOTE, positive): blind niches on the water stair.** The niche backs are `M.brick` instead of near-black `M.gallery` (`architecture.js` l.513, `ws-niches`). In s3 (19–27 s) the recesses now read as stepped blind niches in a buttressed revetment, a hallmark of Babylonian temple and palace façades [K], not as doorways. This is correct.

**N2 (NOTE, positive): continuous bitumen footing on the feeder.** Bituminous damp-proofing at the base of walls near water is well attested at Babylon, for example on the quay walls and the Arahtu embankment [K]. Running it continuously across the culvert infills is the right detail.

**N3 (POLISH, very low): the summit priest's metal bowl.** In `people.js` the `bowl` uses metalness 0.7. A gold or bronze libation bowl is fine for a priest. If he is ever recast as a cup-bearer (F5), a shallow phiale or a footed cup suits the Assyrian-Babylonian court better than a hemisphere [K]. No action needed for this cut.

**N4 (NOTE): the s6 city texture.** In the s6 pull-back (52–60 s), the uniform house blocks look generic, but they are flat-roofed courtyard houses in orthogonal blocks. That is consistent with the Merkes quarter excavations [K]. No action.

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** All of the following are polish, in order of on-screen value.

1. **Stone runner on the royal axis (pass-5 N4).** In `architecture.js buildPavilion`, add `box(17, yTop + L.WALK, −1.2, L.PAVILION.x0 − 0.2, yTop + L.WALK + 0.03, 1.2)` in `M.limestone`. This puts visible stone under the Berossus caption in s5a (38.6–42 s), which is still its weakest point, and gives the procession route a ceremonial axis.
2. **Square *agurru* summit paving (pass-5 N4).** In `makeMaterials`, give the summit/pavilion paving a separate texture: `T.brickTextures({ base: [180, 150, 108], joint: [40, 34, 30], seed: 15, weather: 0.4 })` with a square 0.33 × 0.33 m module (stack bond, darker bitumen-coloured joints). Apply it to the summit tier only, so lower walks keep theirs. Visible 38–49 s.
3. **Recast the summit priest (F5, deferred).** In `main.js` l.204, change `type: 'priest'` to `'eunuch'` with `prop: 'bowl'`, making him a cup-bearer as in the Garden Party relief (BM 124920).
4. **De-ziggurat the water stair from the river (pass-4 N1, deferred).** In `buildWaterStair`, add a battered revetment flush with the quay on the river face of stages 1–4, and a 1.2 m merlon parapet on the workers'-stair kerb. Visible in s1, 5–9 s.
5. **Hint of stone beams in the galleries (a).** Diod. 2.10.5 roofs the galleries with stone beams 16 ft long. Behind the open gallery doorways in s4 (27.75–29.5 s), add 2–3 limestone soffit beams (`M.limestone`, 0.5 × 0.4 m, at 1.2 m pitch, 0.3 m inside the lintel). This would lift (a) toward 9.
6. **Twin shadufs (D2) and the east city wall (B7), only if s3 is re-staged or a plan view is added.** For the shadufs, add `WATERSTAIR.twinDz: +3.2` with phase-locked partners. For the wall, add the inner walls' east return in `buildWalls` at x 1500. Neither is visible in the current cut.
