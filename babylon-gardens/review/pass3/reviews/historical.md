# Pass 3: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist of Babylon under Nebuchadnezzar II. This re-checks my pass-2 review (`review/pass2/reviews/historical.md`) against the pass-3 build (commits `756f84b`, `b90e981`).

**Material reviewed**
- `review/pass3/hanging_gardens_pass3.mp4` contact sheets s1–s6, the 0.5 s stills, and raw frames. Crops of `pass3/shot4/f0180` (royal party) and `pass3/shot2/f0120` (shaduf chain) are in `/tmp/claude-0/s/256094680244/scratchpad/rev3_historical/king_crop.jpg` and `shaduf_crop.jpg`.
- Source: `src/lib/layout.js`, `architecture.js` (`buildGardens`, `buildPalace`, `buildWalls`, `buildWaterStair`, `buildNorthPalace`, `buildCity`), `water.js`, `planting.js`, `textures.js`, `src/main.js`, `tools/compose.py`.
- Diagnostic stills on port 8261, in `/tmp/claude-0/s/256094680244/scratchpad/rev3_historical/out/` and `out2/`:
  - Used: `plan_overview`, `north_palace`, `south_flank`, `waterstair_river`, `gallery_close`, `out2/north_flank`, `out2/feeder_north`.
  - Missed their subjects and not used: `feeder_wall`, `royals_c`.

Evidence tags as before: [V] verified in render or code, [K] standard scholarly knowledge, [E] my estimate.

**Overall.** Five of my six pass-2 priorities were acted on, and four are fully fixed:
- the south closure;
- the stone socle and lintels;
- the Northern Palace inside an outer wall;
- the silty river;
- the glazed lodging frames.

The vine colour is also fixed. Two things hold the film back from the top band:
- **One regression.** The shaduf feeder wall has become a 20 m open round-arched arcade, a Roman aqueduct in all but name. It stands in s3 (18.5–27.5 s) under the Strabo caption.
- **The single shaduf chain.** This remains the main plausibility gap. It is a deliberate decision, and I judge it below.

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Justification |
|---|---|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | 6 | 8 | **8.5** | The theatre form, sheer flanks and deep soil are unchanged and correct (s2, 10.4–16.9 s). New: a limestone socle course over the bitumen plinth on every tier and flank, limestone lintels over the outer rebate of each gallery opening, and blue-glazed inner frames on the "lodgings" by the stair (`gallery_close.jpg`; film 28.25 s). The Berossus/Diodorus "stone" is now physically present. It is a thin skin, but legible at s4. Not 9+: nothing shows Diodorus' stone *beams* (2.10.5) or the galleries' use as royal lodgings (2.10.6) beyond a glazed frame and a dark interior. |
| (b) Siting and urban context | 6 | 7 | **8** | The Northern Palace now lies north of Nimit-Enlil, inside an outer wall at z −345, between the river and the Processional Way (`north_palace.jpg`). This is the right topology [K]. The south flank is closed by a corner tower, a closing wall and a mud-brick service range (`south_flank.jpg`; 57.25 s right). It now reads as a palace bastion, not a pavilion in a plaza. Left open: the moat now runs only outside the outer wall, so the whole east inner-city front of Nimit-Enlil has no moat. The Northern Palace is a 458 × 190 m empty-courted box. The west city is still unwalled to x −1400 (`plan_overview.jpg`). There is no E-mah. |
| (c) Neo-Babylonian architectural vocabulary | 6 | 8 | **7.5** | Gains: limestone socle and lintels, glazed door frames, rebated openings, bitumen bands. **Regression:** `buildWaterStair` now carries the feeder channel on `arcadeShape(…, {archW: 4.6, archH: 20.5, spacing: 7.5})`, i.e. six open round arches about 20 m tall on slender piers (`out2/feeder_north.jpg`, `out2/north_flank.jpg`; film 18.75–27.25 s, left third). Pass 1 removed exactly this pier-aqueduct form (C3) as Roman/Hellenistic. The only Assyrian precedent, Sennacherib's Jerwan aqueduct, has a solid stone body with a few low corbelled arches over the wadi bed. |
| (d) Water-raising technology | 5 | 6.5 | **6.5** | Shadufs, the workers' stair "beside the stairway" and the chutes into basins remain correct. The river end is fixed (sunk drain and outfall, river bucket clear of the quay). The single chain of 11 is unchanged by decision (see §2 D2). It still cannot plausibly water about 1.4 ha [E]. The feeder arcade adds nothing to the hydraulics and is anachronistic in form. |
| (e) On-screen captions: paraphrase and attribution | 7 | 9 | **9** | All four captions and both titles are verified unchanged and accurate (`compose.py CAPTIONS`). Diodorus 2.10.2 and 2.10.5, Strabo 16.1.5 with the screw/shaduf note, and Josephus *C. Ap.* 1.141 are correctly cited. Stone now exists on the building, but not in the s5 frame where the Berossus caption runs (38.8–46.6 s: the pavilion's brick wall and timber arbour). That mismatch is small. "Over the galleries" for Diodorus' "over the beams" is a fair gloss. |
| (f) Anachronisms and popular-culture errors | 6 | 8 | **8.5** | Fixed: the vine russet is now dull (`textures.js` `rgb(110,82,50)`, 4%). The river is greener-brown in body (`waterColor 0.37,0.41,0.31`, fresnel mix 0.7). New and good: the royal party has a box lyre and a vertical angular harp, both correct first-millennium instruments [K]. There is an Assyrian-type parasol with a rear curtain held by a beardless *ša rēši*, a fly-whisk, and a patterned royal robe with shawl and a tall cap with diadem (`king_crop.jpg`). New, minor: orange flared terracotta pots with rolled rims on the summit walk (s5, 37.5–49 s, both sides) read as an Italianate garden. The shaven priest remains (low). |

## 2. Status of pass-2 findings

| ID | Finding | Status | Evidence / note |
|---|---|---|---|
| A3 / N6 | No stone; caption says "stone" | **Fixed** | `M.limestone` socle `t.y0+0.55/0.75 … t.y0+1.6` on all west faces and flanks, broken at openings, stair and chutes; limestone lintel over the outer rebate (`architecture.js` l.104–116). Clear in `gallery_close.jpg` and at 28.25 s. |
| A4 | Galleries do not read as lodgings | **Partly fixed** | Blue-glazed inner frame on the `|cz|≈12` openings of tiers 0–2 (`royal`, `glz`). Visible at 28.25 s (right opening). The interiors are still empty dark vaults; acceptable. |
| B2 / N1 | Northern Palace outside the defences | **Fixed (with side effect)** | `NPALACE {-70…388, −330…−140}`, `WALL_OUT z −345` with a gate on the Processional Way and the riverside wall run north (`north_palace.jpg`). Side effect: `MOAT {−400,−355}` is now global, so there is no moat in front of Nimit-Enlil east of the Processional Way. Also, the palace is one huge ring wall with two rows of blocks and a 100 m empty court. See N3. |
| B3 / N4 | Open ground at the south flank | **Fixed (alternative accepted)** | Corner tower (14 m) + closing wall (9 m) + service range (`buildPalace`, x −70…60, z 64…92, h 9–11) + 2 m breastwork z 68–150. This is a deliberate decision. **Judgement: acceptable.** The service range's blank river-facing mud-brick faces act as a curtain, and Babylon's river front at the Südburg was in any case formed by the palace's own outworks (the Western Outwork), not a separate towered wall [K]. A 2 m breastwork is lower than one would expect, but it reads as a quay, not as an open city. |
| B6 | Garden higher than the city wall | **Not fixed** | `WALL_N.h 18`, `towerH 23` vs a 26.5 m garden parapet. Low priority; it is actually defensible if the garden is a palace bastion. |
| B7 / N9 | E-mah; unwalled west city | **Not fixed** | `buildCity area(-1400, …)` is unchanged. No west-bank wall. Visible only in `plan_overview`, not in the film (s1/s6 show only the near bank). Low. |
| D2 / N3 | Single shaduf chain | **Not fixed (deliberate)** | **Judgement.** The camera and score reasons are real, and a second chain at z −80 would indeed mask the first in s3. But the plausibility gap stands: one series chain delivers only about 25–30 m³ a day to the top [E]. This can be fixed without touching the s3 composition or the sync. See fix 2: twin shadufs per stage, phase-locked, on the *far* (south) half of each platform; or an off-camera south chain. |
| C3 (pass 1) | Pier aqueduct | **Regressed** | Pass 2 had a solid buttressed feeder wall. Pass 3 has a 20.5 m open round-arch arcade (`buildWaterStair`, "carried on tall arches like an aqueduct"). See N1. |
| F4 | Slate-blue river | **Mostly fixed** | Body colour and fresnel adopted. At 4.25 s the open water still picks up sky blue in the troughs, but the near water and the reflections now read brownish-olive. Good enough. |
| F5 | Priest on the summit | **Not fixed (mitigated)** | Still `type: 'priest'` with a bowl (`main.js` l.190). Musicians were added, which helps the "garden party" reading. Low. |
| N2 | Water stair as a stepped massif on the open quay | **Not fixed** | `waterstair_river.jpg`: a 27 m bare stepped pyramid of brick between Imgur-Enlil and the garden. At 4.25 s it reads as a second ziggurat-like monument. Low–medium. |
| N5 | Red vine leaves read as flowers | **Fixed** | `leafCol` third branch `rgb(110,82,50)` at 4%. |
| N7, N8 | Date subtitle; Etemenanki | Correct, unchanged | Keep. |

## 3. New findings

**N1 (MEDIUM–HIGH, regression): a Roman aqueduct in s3.**
- What: `buildWaterStair` (`architecture.js` l.461–463) builds the feeder wall as `arcadeShape(len, cy−0.3, 0, {archW: 4.6, archH: 20.5, spacing: 7.5})`, 3.6 m thick, standing about 3.6 m off the garden's north flank.
- Where it shows: six open round arches of 4.6 × 20.5 m on 2.9 m piers. They fill the left third of every s3 frame (18.75–27.25 s) and are prominent in `out2/feeder_north.jpg`.
- Why it is wrong: open-arched, multi-storey-height arcades carrying a water channel are a Roman (and late Hellenistic) form. They are the single most recognisable "aqueduct" signifier. Mesopotamian builders vaulted gates, drains and galleries, but a water channel at height was carried on solid mass: Jerwan's stone body has only low corbelled culvert arches; Babylon's water and drain structures were solid bitumen-bedded brick [K]. Under a Strabo caption about men raising water, it actively misleads.
- Fix (`buildWaterStair`, the feeder block):
  - **Option A (preferred).** Restore a solid wall and give it Neo-Babylonian articulation instead of arches:
    - `fw.push(box(fx0, 0, -65.4, fx1, cy - 0.3, -61.8))`;
    - stepped buttress strips every 3 m (`box(x-0.3, 0, -65.65, x+0.3, cy-0.3, -65.4)`);
    - a bitumen plinth `y 0..0.6`;
    - a limestone socle `0.6..1.45`, as on the garden.
  - **Option B (if the modelling team needs to break the mass).** Keep arches only as *low relieving culverts* at ground level, with the upper wall solid: `arcadeShape(len, cy-0.3, 0, {archW: 3.0, archH: 4.2, spacing: 9})`. Optionally use a pointed or corbelled head (Jerwan type).
  - Either way, close the 3.6 m slot to the flank, or fill it with the stair-side ramp, so the feeder reads as a buttress of the garden, not a free-standing structure.

**N2 (LOW–MEDIUM): the moat moved off the inner city.** `MOAT {z0: −400, z1: −355}` and `buildMoat` x from the river to 3000 m mean the moat now runs only north of the outer wall, across open desert. Nimit-Enlil east of the Processional Way stands dry. At Babylon the moat ran directly outside Nimit-Enlil around the inner city [K]. It was only displaced north where Nebuchadnezzar's outworks (Northern Palace, Vorwerk) projected [K].
- Fix (`water.js buildMoat`, `architecture.js buildWalls`):
  - End `WALL_OUT` at `PROC.x + 60`, with a return wall south to Nimit-Enlil: `box(PROC.x+57, 0, −345, PROC.x+63, 15, −132)`.
  - Split the moat into two planes. Plane 1: from the river to `PROC.x − 14`, at z −400…−355 (outside the outer wall, as now). Plane 2: from `PROC.x + 60` to 3000, at z −175…−140, directly outside Nimit-Enlil.
  - This gives the standard "outworks projecting north of the inner wall" plan. It is visible only in `plan_overview`/`north_palace` and at the left edge of s2, so it is low priority.

**N3 (LOW): the Northern Palace is oversized and featureless.** It is 458 × 190 m with a single ring wall and towers every 18 m (`buildNorthPalace`).
- The Hauptburg is roughly 250–300 m E–W [E, from Koldewey's plan]. It was a block of courts with heavy outer walls, not a fortress ring around a parade ground.
- In s2 (9–18.5 s, left foreground) and s6 its plain 100 m court reads as a barracks.
- Fix:
  - Set `NPALACE.x0 = 80` (giving about 310 m), and fill x −70…80 with a Vorwerk-style bastion block (`box(-70, 0, -330, 80, 14, -140)`, mud material, merlons).
  - In `buildNorthPalace`, add three internal cross-walls at x = P.x0 + {80, 160, 240} (`box(x-2, 0, P.z0, x+2, 13, P.z1)`), so it reads as a sequence of courts, as in the Southern Palace.

**N4 (LOW): Italianate terracotta pots on the summit walk.** `planting.js` l.191–199 builds flared `CylinderGeometry(0.45, 0.35, 0.6)` pots in orange `0x845238` with a torus rolled rim. They are in every s5 frame (37.5–49 s) and are the brightest repeated object at the frame edges.
- Problem: rolled-rim flared flowerpots are a Graeco-Roman/modern type. Neo-Assyrian and Achaemenid gardens show trees in ground pits or kerbed beds.
- Fix: replace them with square brick-kerbed tree pits.
  - Use `box(x-0.65, yT, z-0.65, x+0.65, yT+0.35, z+0.65)` in `M.brick`, or buff `0xb89a6e`.
  - Soil top at `yT+0.32`. Drop the torus.
  - If a container is wanted, use a straight-sided, buff, unrimmed jar-tub (`CylinderGeometry(0.42, 0.42, 0.5)`, `0xa88a64`).

**N5 (LOW): no stone in the Berossus shot.** Stone is now on the faces, but s5 (38.8–46.6 s) frames only brick and timber.
- Fix (`architecture.js` pavilion block, l.172–196): make the kiosk post bases and the threshold of the glazed doorway pale limestone. Use the same `M.limestone`, with a threshold `box(doorX-0.3, yT, -2.2, doorX+0.6, yT+0.12, 2.2)`.
- This puts "stone" in frame under the caption at no compositional cost.

**N6 (note, correct): royal party.** A box lyre and a vertical angular harp, both correct for the 7th–6th centuries [K]. There is a parasol with the Assyrian rear curtain held by a beardless attendant, fly-whisk bearers, guards with round shields and conical helmets, and a queen in a patterned robe with diadem. The king's tall red cap with gold band is closer to the Assyrian royal *polos* than to the rounded conical Neo-Babylonian royal cap of the Nebuchadnezzar and Nabonidus stelae. This is acceptable at this distance. If touched, round the crown slightly (top radius about 0.85 × base, domed top).

## 4. Top-6 prioritised fixes

1. **Remove the Roman arcade (N1, regression of C3).** In `architecture.js buildWaterStair`, replace the `arcadeShape(len, cy-0.3, 0, {archW: 4.6, archH: 20.5, spacing: 7.5})` feeder with a solid 3.6 m wall `box(fx0, 0, -65.4, fx1, cy-0.3, -61.8)`, closing the gap to the flank. Add:
   - buttress strips every 3 m;
   - a bitumen plinth 0–0.6 m;
   - a limestone socle 0.6–1.45 m.

   If the mass must be broken, use only low culverts (`archW 3.0, archH 4.2, spacing 9`).
2. **Give the water supply plausible capacity without changing the s3 shot (D2).** Add a second shaduf at every stage, mounted side by side on the same platforms. In `layout.js`, add `WATERSTAIR.twinDz: +3.2`, so twin units sit on the south half of each platform, beyond the first chain from the s3 camera, which looks along the chain from the north-west. Then:
   - Widen each platform and tank 3.2 m to the south in `buildWaterStair`.
   - In `main.js`, create the twin shaduf and operator with the **same phase** as its partner (`seed` offset only for cosmetic variation, `phase = partner.phase`). The score's shaduf-by-shaduf sync is then unchanged.
   - Check with the cinematographer that the twins sit behind the first chain in s3.

   Fallback: a mirrored chain on the south flank at z +67 feeding a second cistern (`z0 48, z1 58.5`). This is never on camera in s3 and is only glimpsed in s1/s2.
3. **Restore the moat in front of the inner wall (N2).**
   - In `water.js buildMoat`, split the plane: river → `PROC.x−14` at z −400…−355, and `PROC.x+60` → 3000 at z −175…−140.
   - In `buildWalls`, end `WALL_OUT` at `PROC.x + 60`, with a return wall south to Nimit-Enlil at z −132.
4. **Put stone in the s5 frame (N5).** Use limestone (`M.limestone`) for the kiosk post bases and the glazed doorway threshold. The Berossus caption then sits over visible stone.
5. **Replace the flowerpots (N4).** In `planting.js` l.191–199, swap the flared orange rolled-rim pots for square brick-kerbed tree pits, 1.3 × 1.3 × 0.35 m, in buff brick, with no torus.
6. **Make the Northern Palace a palace (N3) and tame the water-stair massif (pass-2 N2).**
   - In `layout.js`, set `NPALACE.x0 = 80`, with a Vorwerk bastion block on x −70…80.
   - In `buildNorthPalace`, add three internal cross-walls at `P.x0 + 80/160/240`.
   - In `buildWaterStair`, give the river face of platforms 1–3 a batter continuous with the quay, plus a 1.2 m merlon parapet along the north edge of the workers' stair (z = W.z − 5.55).

**Lower priority:**
- West-bank city wall at x ≈ −1010, and `area(-1000, …)` (B7/N9).
- E-mah at about (GATE.x + 40, −60).
- Recast the summit priest as an attendant (F5).
- Round the royal cap (N6).
