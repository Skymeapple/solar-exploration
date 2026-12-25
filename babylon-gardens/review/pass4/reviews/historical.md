# Pass 4: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist of Babylon under Nebuchadnezzar II. This re-checks my pass-3 review (`review/pass3/reviews/historical.md`) against the pass-4 build (commits `f0d1e15`, `adbdacf`, `043d139`, `bd840bf`).

**Material reviewed**
- `review/pass4/hanging_gardens_pass4.mp4`: all seven contact sheets, including the new s5a reverse shot (37.5–42 s).
- Raw frames at full resolution: `pass4/shot0/f0200` (8.3 s), `shot1/f0180` (16.5 s), `shot2/f0120` (23.5 s), `shot4/f0060` (39.5 s), `shot5/f0060` (44.0 s).
- Crops in `/tmp/claude-0/s/256094680244/scratchpad/rev4_historical/`: `king_crop.jpg` (royal party) and `right_crop.jpg` (tree pits and priest).
- Source diffs for `architecture.js` (`buildWaterStair`, `buildWalls`, `buildPalace`, `buildPavilion`), `layout.js` (`MOAT`, `MOAT2`), `water.js buildMoat`, `planting.js` (tree pits), `people.js` (royal cap), `main.js` (royal party, ground cut-outs) and `compose.py CAPTIONS`.
- Diagnostic stills (port 8261) in `/tmp/claude-0/s/256094680244/scratchpad/rev4_historical/out/`: `plan_overview`, `north_palace`, `moat_east`, `south_flank`, `waterstair_river`, `feeder_north`, `feeder_low`, `north_flank`, `pavilion_door`, `gallery_close`.
- Checked against `research/dossier.md` §§1–3, 7 and 10.

Evidence tags as before: [V] verified in render or code, [K] standard scholarly knowledge, [E] my estimate.

**Overall.** The pass-3 regression is gone. The feeder is now a solid, buttressed, socled brick mass with low culverts at its foot (`feeder_north.jpg`, `feeder_low.jpg`). In s3 (18.5–27.5 s) it no longer reads as a Roman aqueduct. Four further pass-3 items are fixed:
- the moat in front of the inner city, with the outer wall's return;
- the Italianate pots, now brick-kerbed tree pits;
- the royal cap, now rounded and Neo-Babylonian;
- stone in the Berossus shot (fixed in code, though barely visible).

Two gaps remain, both deliberate: the single shaduf chain, and the Northern Palace massing. Neither is wrong enough to block release. **I find no historical must-fix item in this candidate.** Everything below is polish.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | **Pass 4** | Justification |
|---|---|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | 8 | 8.5 | **8.5** | The theatre form toward the river, the sheer flanks, the summit at ~25–27 m and the deep soil are all correct (s2, 10.4–16.9 s; s1, 8.3 s). Limestone socle, lintels and glazed lodging frames are unchanged (s4, 28.25 s). There is still no visible stone *beam* roofing (Diod. 2.10.5) and no lodging read beyond a glazed frame. Unchanged by design. |
| (b) Siting and urban context | 6 | 7 | 8 | **8.5** | The riverside (Wiseman/Reade Western Outwork) siting is unchanged and correct. **New:** `MOAT2` (x 470…14000, z −175…−140) puts a brick-lined moat directly in front of Nimit-Enlil east of the outer wall's return, and `WALL_OUT` now ends at x 470 with a towered return wall south to the inner walls (`moat_east.jpg`, `plan_overview.jpg`). This is the textbook "outworks projecting north of the inner city" plan [K]. Glazed Processional-Way walls run from the Ishtar Gate to the outer gate, as excavated. Not higher: the Northern Palace is still a 458 × 190 m ring around an empty court (deferred), and the west city is still unwalled. |
| (c) Neo-Babylonian architectural vocabulary | 6 | 8 | 7.5 | **8.5** | **The regression is fixed.** `buildWaterStair` now uses `arcadeShape(len, cy−0.3, 0, {archW 3.0, archH 4.2, spacing 9})`: five low culverts in an otherwise solid 3.6 m wall. It has buttress strips every 3 m, a bitumen footing 0–0.6 m, a limestone band at 4.4–5.1 m and a string course under the merlons. The workers'-stair face has buttresses, a socle and blind niches. The south service range gains a bitumen and limestone socle with buttress strips. All of this is the right vocabulary [K]. The culvert heads are true semicircular arches, not Jerwan-style corbels. That is acceptable: Babylon's drains and gate passages used true arches [K]. |
| (d) Water-raising technology | 5 | 6.5 | 6.5 | **6.5** | Correct and well staged: the shaduf staircase (11 lifts of 2.68 m, matching the dossier's "2–3 m per lift"), the operators, the river bucket clear of the quay, the head tank, the bitumen-lined crown channel and the cistern. The feeder is now hydraulically credible as a solid mass. The single chain is unchanged by decision (§2 D2), so the capacity gap stands. |
| (e) On-screen captions: paraphrase and attribution | 7 | 9 | 9 | **9** | The text is unchanged and accurate (`compose.py CAPTIONS`). The Berossus caption now runs 38.6–47.3 s, across s5a and s5. A limestone threshold now exists (`buildPavilion`, `bases.push(box(wx0−0.3, y, −1.9, wx1+0.2, y+0.1, 1.9))`, `pav-bases` → `M.limestone`). But it is 10 cm high and hidden behind the party in every s5 frame (44.0 s raw frame). s5a shows only timber, brick kerbs and trees. "Stone terraces" therefore still has no visible stone under it. This is minor. |
| (f) Anachronisms and popular-culture errors | 6 | 8 | 8.5 | **9** | Fixed: the flared orange pots are now 1.3 m square buff-brick tree pits with a soil top (`planting.js`, `tree-pits`; clear at 44.0 s, both frame edges, `right_crop.jpg`). The king's cap is now a slightly tapering cylinder (r 0.084/0.11) with a domed top, a gold diadem and lappets. That is the Neo-Babylonian royal cap of the Nabonidus stelae, not the Assyrian *polos* (`king_crop.jpg`). The queen's veil is bleached linen and she holds a lotus, a standard royal garden attribute (cf. BM 124920) [K]. The attendant wears undyed brown wool. Remaining: the shaven summit priest with bowl (`main.js`, `type: 'priest'` at 29.3, 3.75), just visible at the right edge in s5. Low. |

## 2. Status of pass-3 findings

| ID | Finding | Status | Evidence / note |
|---|---|---|---|
| N1 (pass 3) / C3 | Roman open-arched feeder arcade in s3 | **Fixed** | Option B implemented: low culverts 3.0 × 4.2 m every 9 m, with a solid upper wall, buttresses, bitumen and limestone (`feeder_north.jpg`, `feeder_low.jpg`). In s3 (23.5 s, `shot2/f0120`) the left third is solid buttressed brick. Residual: a 1.8 m slot remains between the feeder (z −61.8) and the flank (z −60). It is invisible in all film shots, so ignore it. |
| D2 / N3 | Single shaduf chain | **Not fixed (deliberate)** | See the judgement below. |
| N2 (pass 3) | Moat moved off the inner city | **Fixed** | `layout.js MOAT {x1: 470}` and `MOAT2 {x0 470, z −175…−140}`. In `buildWalls`, the outer-wall return runs at x 470 with towers every 22 m. Brick-lined moat banks and end walls are in `main.js`. Verified in `moat_east.jpg`. |
| N3 (pass 3) | Northern Palace oversized and featureless | **Not fixed (deferred)** | `north_palace.jpg` is unchanged. Its film exposure is small: the left edge of s2 at 9–12 s is in haze, and it is out of frame in s6. Polish. |
| N4 (pass 3) | Italianate terracotta pots | **Fixed** | Brick-kerbed tree pits 1.3 × 1.3 × 0.35 m, `M.brick`, soil inset. Pomegranate standards are lowered to `walkY + 0.3`. |
| N5 (pass 3) | No stone in the Berossus shot | **Partly fixed** | The limestone threshold and `pav-bases` material exist in code, but they are 0.1 m high and hidden behind figures (44.0 s). The arbour posts in the s5/s5a foreground stand directly on the paving, with no stone bases. See new N2. |
| N6 (pass 3) | Royal cap closer to the Assyrian polos | **Fixed** | `people.js` l.255–262: tapering cylinder, domed top, diadem, lappets. |
| B6 | Garden higher than the city wall | Not fixed (accepted) | Defensible for a palace bastion. Curtius' "as high as the walls" is approximate. |
| B7 / N9 | Unwalled west city; no E-mah | Not fixed | Only in `plan_overview.jpg`; never in the film. Polish. |
| F5 | Priest on the summit | Not fixed | Still present; low. |
| pass-2 N2 | Water stair as a bare stepped massif seen from the river | **Not fixed (river face)** | The north face is now articulated, but from the river (`waterstair_river.jpg`; s1 5–9 s, `shot0/f0200`) it is still a smooth stepped pyramid of brick between Imgur-Enlil and the garden. Low–medium. See N1. |

**Judgement on the deliberate single shaduf chain (D2).** The cinematographic reason holds: a second chain at z −80 would mask the first in s3, and the score is synced per shaduf. Historically, a single series chain of 11 men can raise only a few tens of m³ a day to 27 m [E]. That falls short of a ~1.4 ha orchard in the Babylonian summer. Sennacherib's reliefs show *banks* of shadufs [K]. But the film never claims that this chain is the only supply. Strabo's caption speaks of "men set to the task", and an informed viewer can imagine further lifts off-camera on the hidden east/south side. For the final cut, I accept it as a defensible simplification and score it as such (d = 6.5). The twin-shaduf solution from pass 3 (`WATERSTAIR.twinDz +3.2`, phase-locked partners) remains the right fix if a later pass is made. It is not must-fix.

**Judgement on the deferred Northern Palace.** The palace is out of focus and in haze in its only film appearances, so accepting the deferral is reasonable. Its topology (north of Imgur-Enlil, inside the outer wall, between the river and the Processional Way) is correct, and topology is what matters at film scale.

**Judgement on the south-flank solution (2 m quay breastwork).** Still acceptable, as in pass 3. In `south_flank.jpg` the service range with its new socle and buttress strips reads as a palace outwork on the river, which is what the Western Outwork was.

## 3. New findings

**N1 (LOW–MEDIUM; carried from pass 2): the water stair reads as a second ziggurat from the river.**
- Where: s1, 5–9 s, left of the garden (`shot0/f0200`, `waterstair_river.jpg`). The 11-stage stepped platform rises from the quay to 27 m as a smooth brick pyramid.
- Why it matters: a stepped brick mass on the open quay is visually the "ziggurat" type that the dossier (§10, error 1) warns against.
- Fix, in `architecture.js buildWaterStair`, the platform loop:
  - Give the west (river) face of stages 1–4 a continuous battered revetment flush with the quay wall: `g.push(box(W.x0 − 2.3 − 0.6, 0, W.z − 5.55, W.x0 − 2.3, W.y1 + 3*W.dy, W.z + 4))`.
  - Run a 1.2 m stepped-merlon parapet along the north kerb of the workers' stair: `fwMerl.push([xa, W.z − 5.55, xb, W.z − 5.55, ya + 0.9 + 1.2])` per flight.
  - With both, the stair reads as a fortified ramp of the outwork, not a free-standing stepped tower.

**N2 (LOW): no stone visible under the Berossus caption (38.6–47.3 s).** The threshold is too small and hidden.
- Fix, in `buildPavilion`: add a limestone plinth course along the foot of the pavilion's back wall, either side of the door: `bases.push(box(wx0 − 0.25, y, −6, wx0, y + 0.45, −1.9), box(wx0 − 0.25, y, 1.9, wx0, y + 0.45, 6))`.
- In the arbour builder (`architecture.js`, pergola posts), add 0.5 × 0.5 × 0.25 m `M.limestone` bases under each post.
- The front posts frame every s5 and s5a shot, so stone sits in frame at zero compositional cost. Palace column/post bases of stone are attested in Neo-Assyrian and Babylonian palaces [K].

**N3 (LOW, staging detail): pavilion door leaves swing outward.** In `pavilion_door.jpg` and at 44 s, the cedar leaves stand in front of the glazed jambs, swung out onto the walk. Mesopotamian doors pivoted *inward* on stone door sockets, which is why so many inscribed door sockets survive [K]. The code comment says "swung inwards", but the geometry does the opposite.
- Fix: in `buildPavilion`, translate the leaves to `wx1 − 0.35`, the inner face, and keep `rotateY(sg * 70°)` so that they open into the dark chamber.
- In the same view, a strip of exterior brick shows below the dark back box of the chamber, at the floor line. Extend the dark floor/back box down to `y − 0.05`.

**N4 (NOTE, correct): culvert heads.** The feeder culverts are semicircular true arches. Babylon's barrel-vaulted drains, the Vaulted Building and gate passages make this acceptable [K]. No change needed.

**N5 (NOTE, correct): s5a reverse shot.** The party walks west under the arbour toward the summit parapet, with the parasol bearer behind the king and guards with round shields. All of it is consistent with Assyrian garden iconography (BM 124920) and the dossier's figure list. No historical issue.

**N6 (NOTE, correct): north-side context in s2.** At 16.5 s (`shot1/f0180`), the double wall with towers every ~20 m, the Ishtar Gate's blue towers at the far left, and Etemenanki at the right edge are all in correct relative positions (dossier §2.4).

## 4. Top-6 prioritised fixes

No item is must-fix for release. All six are polish, in order of on-screen value.

1. **De-ziggurat the water stair from the river (N1).** In `buildWaterStair`, add a battered river-face revetment on stages 1–4, flush with the quay. Add a 1.2 m merlon parapet along the workers'-stair kerb (`ya + 0.9 + 1.2`). Visible in s1, 5–9 s.
2. **Put stone in the Berossus frames (N2).** Add limestone bases (0.5 × 0.5 × 0.25 m) under the arbour posts, and a 0.45 m limestone plinth along the pavilion back wall. Visible in s5a and s5, 38.6–47.3 s.
3. **Swing the pavilion doors inward and close the floor gap (N3).** In `buildPavilion`, move the leaves to the inner face `wx1 − 0.35`, and extend the dark chamber box to `y − 0.05`. Visible at 42–49 s.
4. **Recast the summit priest (F5).** In `main.js`, change `type: 'priest'` to `type: 'eunuch'` with `prop: 'bowl'`, so it reads as a cup-bearer, as in the garden-party relief.
5. **Twin shadufs, if another render pass happens (D2).** In `layout.js`, add `WATERSTAIR.twinDz: +3.2`. Widen the platforms 3.2 m to the south in `buildWaterStair`. In `main.js`, give each twin the same phase as its partner, so the score sync is untouched.
6. **Northern Palace courts (pass-3 N3), if another pass happens.** Set `NPALACE.x0 = 80`, with a Vorwerk bastion block on x −70…80. Add cross-walls at `P.x0 + 80/160/240` in `buildNorthPalace`.

Lower priority, never on screen: a west-bank city wall at x ≈ −1010; the E-mah at about (GATE.x + 40, −60).
