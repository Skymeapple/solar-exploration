# Pass 2: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist (Babylon under Nebuchadnezzar II). This is a re-check against my pass-1 review (`review/pass1/reviews/historical.md`).

**Material reviewed**
- Pass-2 contact sheets s1–s6, the 0.5 s stills, and raw shot frames (crops of `shot2/f0108`, `shot2/f0200`).
- `src/lib/layout.js`, `architecture.js`, `water.js`, `people.js`, `planting.js`, `textures.js` (vine texture), `src/main.js`, `src/camera.js`, `tools/compose.py`.
- 14 diagnostic stills on port 8161, in `/tmp/claude-0/s/256094680244/scratchpad/rev2_historical/out/`:
  - `plan_overview`, `north_palace`, `zig_bridge`, `north_flank`, `garden_palace_east`
  - `gallery_close`, `summit_over`, `royals_a`, `royals_b`
  - `shaduf_low`, `shaduf_side`, `quay_s1`
  - `royals_close` and `labourer_close` missed their subjects and were not used.

Evidence tags as in pass 1: [V] verified, [K] standard scholarly knowledge, [E] my estimate.

Overall, this is a large improvement. Every top-6 item from pass 1 was addressed except multiplying the shaduf chains. The garden now reads as Diodorus' theatre, built against the palace. The Classical intrusions are gone, the costume is Mesopotamian, and the captions are accurate. What remains is plausibility of the water supply, a few urban-context loose ends, and the near-total absence of the "stone" that the Berossus caption now names on screen.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Justification |
|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | **8** | One-sided theatre (`zh: 60`, `xe: 63`) against the palace, with sheer buttressed flanks whose tops step down. It reads exactly as Diodorus 2.10.2 at 10.4–16.9 s, under that caption. Raised beds hold 1 m of soil. Galleries are deep (D = 3 m) with rear rooms. Missing: any visible stone (Berossus, Diodorus' stone beams), and any sign that the galleries are lodgings. |
| (b) Siting and urban context | 6 | **7** | Fixed: the Processional Way runs along the east side of the Etemenanki temenos and turns west between Etemenanki and Esagila to a bridge with boat-shaped piers. The Southern Palace is 322 × 190 m, and the garden abuts it. Not fixed: the Northern Palace is built but sited outside the moat, 200 m from the river, in open desert. There are open esplanades S and N of the garden, no E-mah, and the west city is unwalled. |
| (c) Neo-Babylonian architectural vocabulary | 6 | **8** | Massive walls, rebated (stepped) frames, buttress strips every 3 m, bitumen plinth bands, a timber kiosk on bitumen-black bases with a reed roof, a plain glazed door surround, and a solid brick feeder wall. The round-headed openings remain, but inside rebated rectangular frames in deep walls they are defensible (Neo-Babylonian vaulting) [K]. |
| (d) Water-raising technology | 5 | **6.5** | Fixed: waterfalls replaced by 0.8 m chutes on solid piers between openings, falling into kerbed basins and rills. A workers' stair runs beside the chain (Strabo's "alongside the stairway"), and the pier aqueduct is gone. Not fixed: there is still a single 11-shaduf chain, which cannot water 1.4 ha [E]. |
| (e) On-screen captions: paraphrase and attribution | 7 | **9** | All five wording fixes adopted verbatim. Section numbers are right: Diodorus 2.10.2 and 2.10.5, Strabo 16.1.5, Josephus *C. Ap.* 1.141. The end-title disclaimer is honest. Only remaining tension: "lofty stone terraces" (38.8–46.6 s) sits over an all-brick garden. |
| (f) Anachronisms and popular-culture errors | 6 | **8** | Labourers wear undyed knee tunics. The king has a tapered cap with lappets. The parasol is held over the king by a beardless long-robed attendant (*ša rēši*). Guards have knee tunics, conical helmets and round shields. There are no waterfalls, no ziggurat-garden and no swans or peacocks. Remaining: the river is still slate-blue rather than silty, and red grape leaves on the parapet trails read as red flowers. |

## 2. Status of pass-1 findings

| ID | Finding | Status | Notes / evidence |
|---|---|---|---|
| A1 | Free-standing three-sided "mini-ziggurat" | **Fixed** | `TIERS` `zh: 60`, `xe: 63`. East wall `box(61.5…PALACE.x0)`. The theatre reads clearly at 12.25 s and 57.25 s and in `north_flank.jpg`. |
| A2 | Soil only 0.35 m | **Fixed** | `SOIL_TOP 0.95` over the slab, in raised kerbed beds (`bedRects`). |
| A3 | No stone | **Partly fixed** | Only small stone chute lips (`stone-lips`, 0xb8a487) and the bitumen-black kiosk bases. No socle, lintels or thresholds. Now more important because of the Berossus caption (see N6). |
| A4 | Galleries are dark voids | **Partly fixed** | Rebated frames and a lit rear room (`gallery_close.jpg`) now read as rooms. No glazed or lodging surrounds. |
| B1 | Processional Way through the Etemenanki temenos | **Fixed** | `ETEMENANKI.x 165`, `ESAGILA (110,1160)`, `BRIDGE_Z 1075`, E–W paving to the river (`zig_bridge.jpg`). |
| B2 | Northern Palace missing | **Partly fixed** | `buildNorthPalace` exists, but `NPALACE x0 120, z1 −200` puts it north of the open moat (z −195..−150), 200 m from the river, unwalled and in desert with scattered palms (`north_palace.jpg`). See N1. |
| B3 | Garden detached; esplanade and promenade | **Partly fixed** | The garden now abuts the palace. The 22 m quay promenade remains (acceptable), but the river city wall still starts only at z = 150. The garden's south flank faces an empty plaza (57.25 s right half). See N4. |
| B4 | Southern Palace proportions | **Fixed** | `PALACE 66..388 × −95..95`; throne room south of the central court. |
| B5 | Bridge piers | **Fixed** | Lozenge piers 9 × 21 m along the flow, 18 m centres, timber deck. |
| B6 | Garden height vs city wall | **Not fixed** | `WALL_N.h 18`, `towerH 23`; garden parapet at 26.5 m. Low priority. |
| B7 | E-mah, west-city wall, courtyard houses | **Partly fixed** | Near houses now have courts (`ringGeo`). No E-mah. The west city sprawls unwalled to x −1400 (`plan_overview.jpg`). |
| C1 | Roman arcades, thin walls | **Fixed** | `D = 3`, `spacing 12`, two-step rebates, buttress strips (`gallery_close.jpg`, 28.25 s). |
| C2 | Stone portico on the summit | **Fixed** | Palm-post kiosk with reed roof, plus a vine arbour on the royal walk (Garden Party relief). |
| C3 | Pier aqueduct | **Fixed** | Solid buttressed feeder wall with a bitumen channel to the summit cistern. |
| C4 | Bitumen invisible | **Fixed** | Plinth bands on every tier and flank; bitumen courses on the water-stair platforms. |
| C5 | Throne glaze motif misused | **Fixed** | Plain blue glazed door surround on the kiosk wall. |
| D1 | Decorative waterfalls over the doorways | **Fixed** | `buildCascades`: 0.8 m chutes at `CASCADE_Z ±21` on solid piers (openings avoid them, `avoidR 2.6`), into basins and rills. The quay outfall is an overflow, which is acceptable. |
| D2 | One shaduf chain cannot water the garden | **Not fixed** | `WATERSTAIR` is still a single chain of `stages: 11`. |
| D3 | Lifting devices beside the stair | **Fixed** | A workers' stair (`fl`) runs alongside the chain, and the caption now says "beside the stairway". |
| D4 | Basin water invisible | **Fixed (code)** | Water plane sits 8 cm below the rim. The basins are not legible in the film at s3 framing, which is a camera matter. |
| D5 | Diodorus' hidden machinery | Note | Unchanged and acceptable, given the caption's source note. |
| E1 | "Stage by stage" attributed to Strabo | **Fixed** | Text and the "screws / older shaduf" source note adopted. |
| E2 | Diodorus caption borrowed Strabo's "vaults" | **Fixed** | "two courses … gypsum … lead … could not seep below", cited 2.10.5. The section cutaway was not made, which is optional. |
| E3 | Berossus caption lost "stone" and "palace" | **Fixed** | Adopted verbatim. |
| E4 | End title implied archaeology | **Fixed** | "A reconstruction after the classical sources. No trace of the garden has yet been found at Babylon, and its site is still debated." Its placement over the city is a known issue. |
| E5 | Caption 1 vs pyramid image | **Fixed** | The image now matches the caption, cited 2.10.2. |
| F1 | Egyptian-looking labourers | **Fixed** | Cream and buff knee tunics, belts, headbands (crops of `shot2/f0108`, `f0200`). |
| F2 | Chef's-hat crown | **Fixed** | Tapered patterned red cap, gold diadem, back lappets (`royals_a.jpg`, `royals_b.jpg`). |
| F3 | Guards in long robes | **Fixed** | Knee tunic, conical helmet, wicker shield, spear. |
| F4 | Clear blue river | **Partly fixed** | The shader has a "silty body colour", but the reflection term dominates. It is still slate-blue at 4.25 s and 12.25 s. |
| F5 | Priest on the summit | **Not fixed (mitigated)** | Recast as a shaven priest with an offering bowl. Defensible as a libation attendant, but a musician or attendant would be safer. Low priority. |
| F6 | Ziggurat-garden silhouette, waterfalls | **Fixed** | Resolved through A1 and D1. |

## 3. New findings

**N1 (MEDIUM): the Northern Palace is sited outside the defences.** It stands north of the open moat, with its west wall at x = 120, i.e. 200 m from the river, alone in open ground (`north_palace.jpg`, `plan_overview.jpg`; glimpsed top-left at 55–58 s).
- Evidence [K]: Koldewey's Hauptburg lies immediately north of the Imgur-Enlil/Nimit-Enlil line, between the river and the Processional Way. It was enclosed by Nebuchadnezzar's northern outworks, not left beyond a moat. Its western side faced the river.
- Fix (`layout.js`):
  - Set `NPALACE = {x0: -70, x1: 388, z0: -330, z1: -140}`.
  - In `buildMoat`, start the moat at `x0 = L.PROC.x + 20`, so it runs only east of the Processional Way, or move `MOAT` to `{z0: -400, z1: -355}`.
  - Add an outer wall line at z ≈ −345 from `RIVER.xEast` to `PROC.x − 16`. Reuse the `WALL_N2` loop in `buildWalls` with a second `{z: -345, thick: 4, h: 12, towerH: 15}`.
  - Update the `NP` rect in `planting.js` to match.

**N2 (LOW–MEDIUM): the water stair is a 27 m stepped massif on the open quay.**
- Problem: at 0–9 s (clearest at 4.25 s), between the garden and Imgur-Enlil, it reads as a second stepped monument. It is also maximally visible, while Diodorus stresses that the machinery could not be seen from outside.
- Fix (`buildWaterStair`): give the river-facing (west) end of platforms 1–3 a battered face continuous with the quay wall, with a bitumen course at `y 0..0.6`, so the lower stair reads as part of the river bastion. Add a 1.2 m merlon-topped parapet along the north edge of the workers' stair (`z = W.z − 5.55`), which frames rather than hides the shadufs from the s3 camera.

**N3 (= D2, MAJOR): single chain.** This is unchanged and is now the largest remaining plausibility gap. A chain in series is limited by one machine, about 25–30 m³ per day to the top. The garden needs about 70–140 m³ per day [E]. See fix 1.

**N4 (MEDIUM): open ground around the garden's south flank.**
- Problem: `reserved` rect `[-82,-260,70,160]` keeps the strip z 60–150 empty, and the riverside city wall starts at z 150. At 57.25 s the garden's south flank faces a bare plaza, so on that side it still reads as a pavilion in a square rather than a bastion of the palace (Western Outwork model).
- Fix:
  - In `buildWalls`, change the riverside wall range to `[[62, 2400]]`. This gives a towered river wall flush against the garden's south flank.
  - In `main.js`, shrink `reserved[0]` to `[-82,-260,70,62]`.
  - Add a palace service range (`M.mud`, h 9–11 m, merlons) on x −70..60, z 64..92, abutting the palace SW corner.

**N5 (LOW): red grape leaves read as red flowers.** The trailing parapet vines at 28.25 s and in close-up (`gallery_close.jpg`) carry bright red-orange leaf dots. They read as a flowering creeper (bougainvillea-like, a New-World plant).
- Fix (`textures.js vineTexture`, `leafCol`): change the third branch from `rgb(128,58,38)` to a dull `rgb(110,82,50)`, or drop its share from 8% to 3%.

**N6 (LOW–MEDIUM): the caption says "stone"; the garden shows none.** At 38.8–46.6 s the Berossus caption ("lofty stone terraces") sits over an entirely brick summit. Only the chute lips are stone.
- Fix (`buildGardens`): add a pale limestone (`0xcfc3ad`, the Processional-Way material) socle course on every tier's west face and on the flanks, `box(t.xw − 0.15, t.y0 + 0.75, −ZH, t.xw, t.y0 + 1.6, ZH)` sitting on the bitumen band. Make the top member of the outer rebate frame over each gallery opening (the `[0.22, 0.45, 4.25]` lintel box) a limestone lintel in a separate stone mesh. This also visualises Diodorus' stone beams and Koldewey's hewn stone.

**N7 (note, correct): opening subtitle "c. 575 BCE · the reign of Nebuchadnezzar II".** It falls within the reign (605–562 BCE) and the Ishtar Gate's final phase. Keep.

**N8 (note, correct): Etemenanki (10–37 s).** Esagila-tablet stages, a south stair system and a temenos with the road along its east side. Good. Esagila is a plain block, but it is never on screen.

**N9 (LOW): the west city is unwalled and extends 1.2 km west** (`plan_overview.jpg`). The inner-city rectangle enclosed both banks [K]. The houses visible on the far bank in s1 and s6 are fine, but they should end at a wall about 700–800 m west of the river.
- Fix (`buildCity`): change `area(-1400, …)` to `area(-1000, …)`, and add an Imgur-Enlil continuation along x ≈ −1010 and along z = −112 west of the river (extend `xs[0]` in `buildWalls` to −1010 for the west-bank run).

## 4. Top-6 prioritised fixes

1. **Multiply the shaduf chains (D2/N3).**
   - `layout.js`: make `WATERSTAIR.zs = [-67, -80]` with the same `x0/dx/dy`.
   - `buildWaterStair`: loop over `zs` and extend the head ramp box to span `min(zs) − 4 … −60`. A third chain is optional: a mirrored south chain at z = +67 feeding a second cistern at `z0 48, z1 58.5`.
   - `main.js`: loop the shaduf and operator creation over all chains, with staggered seeds.
   - Clearance: the second chain's outer kerb at z −85.55 is well clear of `WALL_N` (−108.5). Check the s3 framing with cinematography.
2. **Close the garden into the river front (N4/B3).**
   - Riverside towered wall from z = 62 (`buildWalls` `[[62, 2400]]`).
   - `reserved[0] → [-82,-260,70,62]`.
   - A mud-brick palace service range at x −70..60, z 64..92.
3. **Put stone where the sources and the caption put it (A3/N6).** A limestone socle course (y0 + 0.75..1.6) on all tier faces and flanks, and limestone lintels over the gallery openings (separate mesh, `0xcfc3ad`).
4. **Re-site the Northern Palace inside the defences (N1/B2).**
   - `NPALACE {x0: -70, x1: 388, z0: -330, z1: -140}`.
   - Restrict the moat to x > `PROC.x + 20`, or move it to z −400..−355.
   - Add an outer wall at z −345 from the river to the Processional Way.
5. **Make the Euphrates silty (F4).** In the `water.js` river shader, set `waterColor` to ≈ `vec3(0.37, 0.41, 0.31)` (dossier RGB 95,105,80) and reduce the reflection mix from `fres*0.95 + 0.06` to about `fres*0.7 + 0.04`. Coordinate with the look reviewer.
6. **Make the galleries read as royal lodgings (A4), and tidy the summit cast (F5).**
   - In `buildGardens`, give the openings at `cz = ±12` on tiers 0–2 (nearest the stair, seen at 27.5–37.5 s) a 0.35 m blue-glazed (`M.glaze`) inner frame on the second rebate.
   - Optionally, recast the summit priest (`main.js`, `type: 'priest'`) as a musician or attendant (long cream robe, headband, lyre or fly-whisk).

**Lower priority:**
- N2: bastion face and parapet for the water stair.
- N5: vine leaf colour.
- N9: west-city wall.
- B6: `WALL_N.h 22`, `towerH 26`.
- B7: the E-mah at about (GATE.x + 40, −60).

**Known issues not re-reviewed:** the static s5 party, the dark rise at 50–52 s, and the end title over the city rather than the sky.
