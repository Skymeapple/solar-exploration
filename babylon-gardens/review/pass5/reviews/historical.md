# Pass 5: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist of Babylon under Nebuchadnezzar II. This re-checks my pass-4 review (`review/pass4/reviews/historical.md`, commit `3c23755`) against the pass-5 build. The relevant commits since that review:
- `13c6b53`: pavilion door leaves swing inward; stone post bases and a wall plinth.
- `f366c46`: blind culverts on the feeder; deeper water-stair niches; stone-cheeked drain; wet-brick chute strips; moat capped at the walls (`MOAT2.x1` 14000 → 1500, with end walls).
- `adc5c32`, `10c9dfc`: figures and flora (no historical regressions found).

**Material reviewed**
- `review/pass5/hanging_gardens_pass5.mp4`: all seven contact sheets.
- Raw frames at 1920×804:
  - `pass5/shot0/f0180` (7.5 s)
  - `shot2/f0132` (23.5 s)
  - `shot4/f0072` (40.0 s)
  - `shot5/f0060` (44.0 s) and `shot5/f0150` (47.75 s)
- Crops in `/tmp/claude-0/s/256094680244/scratchpad/rev5_historical/`: `s1_crop.jpg`, `s3_full.jpg`, `s5a_floor.jpg`, `door_crop.jpg`, `king.jpg`.
- Diagnostic stills (port 8261) in `.../rev5_historical/out/`: `plan_overview`, `moat_east`, `waterstair_river`, `feeder_low`, `feeder_north`, `pavilion_door`, `south_flank`. Also in `out2/`: `door_in`, `door_top`.
- Source: `architecture.js` (`buildPavilion`, `buildWaterStair`, `buildWalls`), `layout.js`, `water.js buildCascades`, `main.js`, `planting.js` keep-outs, and `compose.py CAPTIONS`.

Evidence tags: [V] verified in render or code, [K] standard scholarly knowledge, [E] my estimate.

**Overall.** Every pass-4 polish item that was not explicitly deferred has been fixed, and fixed well:
- **Stone under the Berossus caption.** Limestone post bases are under every arbour post. A 0.45 m limestone plinth runs along the pavilion wall, and the threshold is now visible. All of this is clearly in frame from 42 to 49 s.
- **Doors.** The pavilion door leaves now open *inward* into the chamber.
- **Feeder culverts.** They are now blind relieving arches with brick infill, so the feeder reads as a solid Babylonian mass.

The remaining gaps are the deliberate or deferred ones: the single shaduf chain, the Northern Palace massing, the water stair seen from the river, and the summit priest. One small new staging glitch is visible through the pavilion doorway (N1 below).

**MUST-FIX: none.** Historically, this is a releasable candidate.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Pass 4 | **Pass 5** | Justification |
|---|---|---|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | 8 | 8.5 | 8.5 | **8.5** | Unchanged and sound. The one-sided theatre to the river (s2, 10.4–16.9 s) has sheer flanks, a summit at ~25 m (Diodorus' 50 cubits), deep soil, and a limestone socle and lintels on the gallery front (s4, 27.75–29.25 s). There is still no visible stone-beam roofing of the galleries (Diod. 2.10.5) and no lodging read beyond a glazed doorway. Those are the only gaps to a 9+. |
| (b) Siting and urban context | 6 | 7 | 8 | 8.5 | **8.5** | The Western Outwork siting, double inner wall, Ishtar Gate and Etemenanki are in correct relative positions (s2 9–18 s; s3 shows Etemenanki at the right edge throughout). The moat is now capped at x 1500 with brick end walls, so it ends where the modelled inner walls end. That is coherent, and ~1.6 km east of the river matches the real east-bank width of the inner city [K]. Unchanged: the Northern Palace is a featureless ring (deferred), and the east and west city walls are absent (`plan_overview.jpg`, `moat_east.jpg`). Neither is ever on screen. |
| (c) Neo-Babylonian architectural vocabulary | 6 | 8 | 7.5 | 8.5 | **9** | **Up.** Feeder culverts are filled 0.5 m back as blind relieving arches, and the bitumen footing stops at each opening (`feeder_low.jpg`). In s3 (23.5 s) the wall is a solid buttressed mass with no aqueduct read. Water-stair niches are deeper with dark backs (`shot2/f0132`). Limestone post bases (0.5×0.5×0.25 m), a 0.45 m limestone wall plinth and a stone threshold give the pavilion a proper stone-footed palace vocabulary (`pavilion_door.jpg`; 44 s). Not 10: the s1 water stair still reads as a stepped massif at a glance, and the summit paving is uniform small brick, with no larger *agurru* slabs and no bitumen joints at walk edges. |
| (d) Water-raising technology | 5 | 6.5 | 6.5 | 6.5 | **6.5** | Correct staging: 11 lifts of 2.68 m, operators, head basin, crown channel and cistern, with the chutes now showing wet brick behind the falls (s4). The capacity gap of a single series chain remains (deliberate, §2). That is a defensible simplification, but an expert will still notice it. |
| (e) On-screen captions: paraphrase and attribution | 7 | 9 | 9 | 9 | **9.5** | **Up.** The text is unchanged and accurate. The Diodorus 2.10.2 and 2.10.5, Strabo 16.1.5 (with the honest screw/shaduf note) and Berossus *apud* Josephus *C. Ap.* 1.141 citations are all correct. Berossus' "stone terraces" now has visible limestone under it: post bases at both frame edges and the wall plinth behind the party, 42–48 s (`door_crop.jpg`). In s5a (38.6–42 s) the stone is still only a small base at mid-frame. The end-title disclaimer ("No trace of the garden has yet been found…") is exemplary. |
| (f) Anachronisms and popular-culture errors | 6 | 8 | 8.5 | 9 | **9** | Door leaves now open inward, the correct Mesopotamian practice of pivot-in-socket doors (`door_in.jpg`, 44 s). The royal cap, the tree pits, the queen's linen veil and lotus, and the angular harp are all sound. The king's red robe with gold rosette dots and the fringed baldric are good Neo-Babylonian/Assyrian court dress (`king.jpg`). Remaining: the shaven summit priest with bowl (deferred, low). The new item is the sunlit brick block inside the "dark chamber" (N1). |

## 2. Status of pass-4 findings

| ID | Finding | Status | Evidence / note |
|---|---|---|---|
| N1 (pass 4) | Water stair reads as a second ziggurat from the river | **Not fixed (deferred in pass 5)** | `waterstair_river.jpg`; `s1_crop.jpg` (7.5 s). At full resolution, with the shaduf beams and operators now readable along the flights, it reads more as a working stair against the wall than as a temple tower. The deferral is acceptable. Downgraded from LOW–MEDIUM to LOW. |
| N2 (pass 4) | No stone visible under the Berossus caption | **Fixed** | `13c6b53`, `buildPavilion`: `postBases` 0.5×0.5×0.25 m `M.limestone` under every arbour post; plinth `box(wx0−0.16, y, …, wx0, y+0.45, …)`. Clear in every s5 frame, 42–48 s. In s5a, one or two bases show at 40 s (`s5a_floor.jpg`); acceptable. |
| N3 (pass 4) | Pavilion door leaves swing outward; floor gap | **Fixed** | Leaves pivot on the inner face (`wx1 + 0.06`) and swing into the chamber. The dark floor now runs `y − 0.05` to `y + 0.005` from `wx0 − 0.3`, and the exterior brick strip at the floor line is gone (`pavilion_door.jpg`, `door_in.jpg`). See new N1 for an unrelated intrusion. |
| N4 / N5 / N6 (pass 4) | Culvert arches, s5a reverse, s2 north context | Still correct | The culverts are now blind arches, which is even safer. |
| F5 | Summit priest | **Not fixed (deferred)** | `main.js` l.204, `type: 'priest'`. Low. |
| D2 | Single shaduf chain | **Not fixed (deliberate)** | Judgement unchanged (below). |
| pass-3 N3 | Northern Palace massing | **Not fixed (deferred)** | It appears only in haze at the left of s2, 9–12 s. Acceptable. |
| B6 | Garden higher than the city wall | Accepted | Unchanged. |
| B7 / N9 | Unwalled west and east city; no E-mah | Not fixed | Never on screen (`plan_overview.jpg`). With `MOAT2` now ending at x 1500, the absent east wall at x 1500 is the obvious next step if anyone builds a high plan view. |

**Judgement on D2 (single chain), unchanged.** The camera and score-sync reasons hold. Strabo's "men set to the task" does not preclude other lifts off-camera. A single 11-man series chain delivering tens of m³ a day to 27 m [E] is a known understatement, which keeps (d) at 6.5. It is not a must-fix.

**Judgement on the south-flank solution.** Still acceptable (`south_flank.jpg`): the service range with socle and buttress strips reads as an outwork building on the river.

## 3. New findings

**N1 (LOW; visible 42–49 s): a sunlit brick block inside the "dark chamber".**
- Through the open pavilion doorway, a lit brick block ~2.4 m wide and ~0.9 m high stands at the back of the chamber (`door_crop.jpg`, `king.jpg` at 47.75 s; `door_in.jpg` from inside). It reads as a sill or window to the outside, which undoes the shadowed inner room the code intends.
- Cause [V]: `planting.js` l.20 keeps beds and kerbs out only to `L.PAVILION.x1 + 2` (x 48). The chamber's dark box runs to `wx1 + 2.4` (x 49.9). A summit bed kerb or tree pit east of the pavilion crosses the chamber volume (`door_top.jpg`), and it is lit because the dark box does not shadow it.
- Fix: in `planting.js`, widen the keep-out to `[L.PAVILION.x0 − 0.5, L.PAVILION.z0 − 0.5, L.PAVILION.x1 + 4.5, L.PAVILION.z1 + 0.5]`, or at least x ≤ 50.5 for |z| ≤ 3.5. Re-render s5 only.
- Historically, a Neo-Babylonian palace doorway should open onto a dark reception room, as in the Southern Palace suites. A sunlit low wall through it reads as a gateway to a courtyard.

**N2 (NOTE, correct): moat cap.** With `MOAT2.x1 = 1500` and brick end walls at both ends, the inner-city moat ends where the walls end. This is better than the previous 14 km run, which was absurd in plan. No change needed.

**N3 (NOTE, correct): wet-brick strips and stone-cheeked drain.** Dark wet brick behind each chute (s4, 28–31 s) and the limestone cheeks on the quay drain are plausible Babylonian water-management detail. The bitumen-lined rills and stone outfall agree with excavated Babylonian drainage [K].

**N4 (POLISH): summit paving.** The summit walk is uniform small brick in a running bond (`s5a_floor.jpg`, 38–42 s). Nebuchadnezzar's courts and the Processional Way used large square baked bricks (~33 cm *agurru*) set in bitumen, with limestone or breccia slabs on the ceremonial axis [K].
- Fix: in the summit paving material or `M.paving`, set the brick module to square 0.33 m tiles.
- Optionally, add a 2.4 m limestone runner along the royal axis (|z| < 1.2, x 17–47) in `buildPavilion`. It would add stone to s5a, where Berossus' caption starts.

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** All of the following are polish, in order of on-screen value.

1. **Clear the pavilion chamber (new N1).** In `planting.js`, set the keep-out to `L.PAVILION.x1 + 4.5`, so that no lit kerb shows through the doorway at 42–49 s. Cheap, and it restores the dark reception room.
2. **Stone runner on the royal axis (N4).** In `buildPavilion`, add a limestone strip `box(17, y, −1.2, 46.4, y + 0.03, 1.2)` in `M.limestone`, or square 0.33 m brick paving. This puts stone in s5a (38.6–42 s) under the Berossus caption.
3. **Recast the summit priest (F5, deferred).** In `main.js` l.204, change `type: 'priest'` to `'eunuch'` with `prop: 'bowl'`, making him a cup-bearer as in the Garden Party relief (BM 124920).
4. **De-ziggurat the water stair from the river (pass-4 N1, deferred).** In `buildWaterStair`, add a battered revetment flush with the quay on the river face of stages 1–4, and a 1.2 m merlon parapet along the workers'-stair kerb (`ya + 0.9 + 1.2`). Visible in s1, 5–9 s.
5. **Twin shadufs (D2), only if s3 is ever re-staged.** Add `WATERSTAIR.twinDz: +3.2`, with the platforms widened 3.2 m south and the partners phase-locked so the score sync holds.
6. **City closure in plan (B7), only if a high plan shot is added.** In `buildWalls`, add the inner walls' east return at x 1500 from z −112 south to z 2200 (towers every 20 m), and a west-bank wall at x ≈ −1010. Never seen in the current cut.
