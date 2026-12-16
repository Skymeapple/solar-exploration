# Pass 7: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist of Babylon under Nebuchadnezzar II. This re-checks my pass-6 review (`review/pass6/reviews/historical.md`) against the pass-7 film (`review/pass7/hanging_gardens_pass7.mp4`).

**What pass 7 changed that matters historically** (`e21d30d`, `dfdaf1d`):
- The pavilion roof structure was rebuilt (`architecture.js buildPavilion`). The front and middle rows now have column pairs at z ±6, cedar girders run along z on all three rows, and palm-log rafters run front to back, so each span is about 6.75 m.
- The summit paving got a warm tint (`M.paving.color` 1.06/1.0/0.94).
- The throne glaze roughness went from 0.28 to 0.4.
- The wet strips behind the falls are now darkened brick.
- The end title has a darkened band behind the sub-lines (`compose.py overlay`).
- The caption texts are unchanged (`compose.py CAPTIONS`, l.58–62).

**Material reviewed**
- All seven contact sheets in `review/pass7/sheets/`.
- Raw frames at 1920×804:
  - `pass7/shot5/f0060` (44.0 s)
  - `shot4/f0072` (40.0 s)
  - `shot6/f0066` (50.25 s) and `f0090` (51.25 s)
- A full-resolution still from the mp4 at 56.75 s.
- Crops in `/tmp/claude-0/s/256094680244/scratchpad/rev7_historical/`: `title.jpg`, `s6_66.jpg`, `s6_90c.jpg`.
- The source diff `2bdf8a9..HEAD`.

No preview renders were needed.

Evidence tags: [V] verified in render or code, [K] standard scholarly knowledge, [E] my estimate.

**MUST-FIX: none.** Historically, this is a releasable final. Every pass-7 change is neutral or positive. The pavilion's new framing removes the one structural implausibility (a 24 m clear timber span) that an archaeologist of Mesopotamian building would have noticed. The end-title disclaimer is now fully legible at delivery resolution.

## 1. Scores

| Criterion | P1 | P2 | P3 | P4 | P5 | P6 | **P7** | Justification |
|---|---|---|---|---|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | 8 | 8.5 | 8.5 | 8.5 | 8.5 | **8.5** | Unchanged. The s2 view (10.4–16.9 s) shows a one-sided theatre to the river. In s4 (27.75–29.25 s) the gallery fronts have a limestone socle and lintels. Still missing: the stone-beam roofing of the galleries (Diod. 2.10.5) is not visible, and the royal lodgings read only through the glazed doorway. |
| (b) Siting and urban context | 6 | 7 | 8 | 8.5 | 8.5 | 8.5 | **8.5** | Unchanged. The Western Outwork siting, double inner wall, Ishtar Gate and Etemenanki are correct (s2, s4, s6). In the s6 pull-back (52–60 s) the city reads as flat-roofed courtyard blocks in an orthogonal plan, consistent with Merkes [K]. The Northern Palace is deferred; the east and west walls are never on screen. |
| (c) Neo-Babylonian architectural vocabulary | 6 | 8 | 7.5 | 8.5 | 9 | 9 | **9** | **Small gain, same score.** The pavilion is now a credible Mesopotamian timber roof (s6, 50–51.5 s, `s6_66.jpg`, `s6_90c.jpg`): palm posts on stone bases, cedar girders, closely spaced palm-log rafters with their ends showing at the fascia, and a flat reed-and-clay roof. This matches Nebuchadnezzar's own building texts, which repeatedly boast of cedar beams from Lebanon for palace roofs (e.g. Wadi Brisa; the *Steinplatten* inscriptions) [K], and the kiosk in BM 124939 [K]. It is held below 10 by the summit paving, which is still a small running-bond brick in every summit shot (38–49 s; the pass-7 tint changes only the colour): there is no square *agurru* module and no stone on the royal axis (pass-5 N4). From the river (s1, 5–9 s) the water stair is still a stepped massif (deferred). |
| (d) Water-raising technology | 5 | 6.5 | 6.5 | 6.5 | 6.5 | 6.5 | **6.5** | Unchanged. There are 11 lifts with operators, a head basin, crown channel and cistern, and the shaduf geometry is correct. The single chain understates capacity. That is deliberate, and I accept the camera and score-sync reasoning, but an expert will notice it. |
| (e) On-screen captions: paraphrase and attribution | 7 | 9 | 9 | 9 | 9.5 | 9.5 | **9.5** | The four captions are unchanged and accurate: Diod. 2.10.2 and 2.10.5, Strabo 16.1.5 with the screw/shaduf note, and Berossus *apud* Josephus *C. Ap.* 1.141. The opening date line, "c. 575 BCE · the reign of Nebuchadnezzar II", is consistent. **Improved:** at 54–59 s the end-title disclaimer ("A reconstruction after the classical sources. / No trace of the garden has yet been found at Babylon, and its site is still debated.") is now crisp on a darkened band (`title.jpg`, 56.75 s). In pass 6 it partly sank into the horizon haze. Not 10: under the Berossus caption, stone is still marginal in s5a (38.6–42 s). The shot is backlit, and only the post bases (lower left and right, `shot4/f0072`) read as stone. |
| (f) Anachronisms and popular-culture errors | 6 | 8 | 8.5 | 9 | 9 | 9.5 | **9.5** | No new anachronisms. The pavilion has lost its implausible 24 m clear span. The pergola's squared posts on limestone blocks (s5, 42–48 s) are acceptable for dressed cedar or poplar. The only thing left is the deferred shaven summit priest with a bowl (low). |

## 2. Status of pass-6 findings

| ID | Finding | Status | Evidence / note |
|---|---|---|---|
| Pass-6 fix 1 / pass-5 N4a | Stone runner on the royal axis | **Not fixed** | `buildPavilion` has no runner. The s5 paving (44.0 s, `shot5/f0060`) is brick to the threshold. Polish. |
| Pass-6 fix 2 / pass-5 N4b | Square *agurru* summit paving | **Not fixed** (colour only) | `e21d30d` only tints `M.paving` (1.06, 1.0, 0.94). The texture and bond are unchanged. Polish. |
| Pass-6 fix 3 / F5 | Recast the summit priest as a cup-bearer | Not fixed (deferred) | Low. |
| Pass-6 fix 4 / pass-4 N1 | Water stair reads as a ziggurat from the river | Not fixed (deferred) | Low. The shaduf beams and operators already argue against the reading at full resolution. |
| Pass-6 fix 5 | Stone soffit beams in the galleries | Not fixed | s4 27.75–29.5 s. Polish. It is the only lever left on (a). |
| Pass-6 fix 6 / D2, B7 | Twin shadufs; east city wall | Not fixed (deliberate / off-screen) | Judgement unchanged. |
| Pass-6 N1 | Blind niches on the water stair | Still correct | s3 19–27 s. |
| Pass-6 N2 | Continuous bitumen footing on the feeder | Still correct | |
| Pass-6 N3 | The priest's metal bowl | Unchanged | No action needed. |
| Pass-6 N4 | s6 city texture | Still correct | 52–60 s. |
| Pass-5 N3 | Wet-brick strips behind the falls | **Improved** | `e21d30d` uses darkened, glossier brick with visible courses (s4 28–37 s). They read as wet masonry, not paint. |

## 3. New findings

**N1 (NOTE, positive): a credible pavilion roof structure.** The new framing in `buildPavilion` (l.178–190) has column pairs at z ±6, three cedar girders along z, and palm-log rafters at 0.9 m centres spanning about 6.75 m. These are realistic spans for Mesopotamian roofing timber:
- Palm logs span about 4–6 m.
- Imported cedar spans more, which is exactly why kings boasted of it [K].

In s6 (50.25–51.25 s) the rafter ends make a convincing log-end fascia under a flat earthen roof. Keeping the 12 m central bay clear in front of the doorway is a sensible reception-axis arrangement. No action.

**N2 (POLISH, very low): roof drainage.** Neo-Babylonian flat mud roofs had a slight fall to fired-clay or bitumen-lined spouts [K]. A pair of short spouts (0.15 × 0.15 × 0.6 m, `M.bitumen` or terracotta) on the front fascia at z ±9 would finish the roof. It is visible only in s6 at 50–51.5 s and is not needed.

**N3 (POLISH, very low): palm posts.** The pavilion posts are smooth cylinders (`CylinderGeometry(0.22, 0.26, ph, 10, 6)`). Palm-trunk posts in the reliefs show the leaf-base scale pattern. At s6 distance this cannot be seen, so no action is needed for this cut.

**N4 (NOTE): throne glaze roughness 0.4.** At 42–49 s the glazed doorway surround now has a softer, more vitreous-but-worn sheen. Weathered Babylonian glazed brick (Ishtar Gate, Processional Way) is semi-matt today but was glossier when new. Either value is defensible. No historical issue.

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** All six are polish, in order of on-screen value.

1. **Stone runner on the royal axis (pass-5 N4a).** In `architecture.js buildPavilion`, add `box(17, y + 0.0, −1.2, L.PAVILION.x0 − 0.2, y + 0.03, 1.2)` in `M.limestone`, where `y = TIERS[4].y1 + L.WALK`. This puts readable stone under the Berossus caption in s5a (38.6–42 s), the last weakness in (e), and gives the procession a ceremonial axis.
2. **Square *agurru* summit paving (pass-5 N4b).** In `makeMaterials`, add `M.pavingSummit = triplanar(new MeshStandardMaterial({ map: T.brickTextures({ base: [180,150,108], joint: [40,34,30], seed: 15, weather: 0.4 }).map, roughness: 0.95 }), 1/0.33)` with a 0.33 × 0.33 m stack-bond module and dark bitumen-coloured joints. Apply it to the tier-4 walk only. It is visible 38–49 s and would lift (c) toward 9.5.
3. **Stone soffit beams in the galleries (Diod. 2.10.5).** Behind the open gallery doorways in s4 (27.75–29.5 s), add 2–3 `M.limestone` beams (0.5 × 0.4 m section, 1.2 m pitch, 0.3 m inside each lintel). This would lift (a) toward 9.
4. **Recast the summit priest (F5, deferred).** In `main.js`, change `type: 'priest'` to `'eunuch'` with `prop: 'bowl'`, making him a cup-bearer as in BM 124920.
5. **De-ziggurat the water stair from the river (pass-4 N1, deferred).** In `buildWaterStair`, add a battered revetment flush with the quay on stages 1–4 and a 1.2 m merlon parapet on the workers'-stair kerb. Visible in s1, 5–9 s.
6. **Pavilion roof spouts (N2).** Add two terracotta spouts on the front fascia at z ±9 in `buildPavilion` (s6, 50–51.5 s). Very low.

The twin shaduf chain (D2) and the east city wall (B7) stay out of scope unless s3 is re-staged or a plan view is added.
