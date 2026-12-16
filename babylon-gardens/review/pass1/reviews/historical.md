# Pass 1: historical and archaeological review (Neo-Babylonian Babylon)

Reviewer role: Assyriologist and archaeologist (Babylon under Nebuchadnezzar II).
Material reviewed: contact sheets s1 to s6, 0.5 s stills, extra crops in `review/pass1/work_historical/` (`gate.jpg`, `zig.jpg`, `aq.jpg`, `royals.jpg`), `research/dossier.md`, `src/lib/layout.js`, `src/lib/architecture.js`, `src/lib/water.js`, `src/lib/life.js`, `src/main.js`, `src/camera.js`, `tools/compose.py`.
Evidence tags follow the dossier: [V] verified online, [K] standard scholarly knowledge not re-checked in this session, [E] my estimate. I had no web access in this pass, so my own source statements are [K] unless the dossier already marks them [V].

## Scores

| Criterion | Score | One-line verdict |
|---|---|---|
| (a) Fidelity of the garden structure to the classical texts | **6 / 10** | Key numbers are right (4 plethra, 50 cubits, galleries, stairway, river). The massing reads as a three-sided stepped pyramid, not a "theatre", and the garden stands apart from the palace. |
| (b) Siting and urban context | **6 / 10** | A defensible riverside (Western Outwork) siting, double wall, moat, Ishtar Gate, Etemenanki to the Esagila-tablet dimensions, and a west city. Errors: the garden is detached from the palace, the Northern Palace is missing, the Processional Way runs through the Etemenanki temenos, and the bridge is in the wrong place. |
| (c) Neo-Babylonian architectural vocabulary | **6 / 10** | Stepped merlons, towers, pilaster rhythm, glaze kept to the right buildings, limestone and breccia paving: all good. Two Classical intrusions dominate the close shots: Roman-looking round-arched arcades and a free-standing stone colonnade on the summit. |
| (d) Water-raising technology | **5 / 10** | The shaduf tier is the right, attested choice and the caption is honest about it. But one 11-shaduf chain cannot supply ten continuous 3 m waterfalls, the water pours over the gallery (lodging) doorways, and the summit is fed by a Roman-looking aqueduct on 25 m piers. |
| (e) On-screen captions: paraphrase and attribution | **7 / 10** | All four paraphrases are recognisable and the citations are correct. Problems: "stage by stage" is put into Strabo's mouth, the Diodorus line borrows Strabo's "vaults", Berossus loses his "stone", and the end title implies archaeological support that does not exist. |
| (f) Anachronisms and popular-culture errors | **6 / 10** | No peacocks, citrus, golden screws, noria, marble or spiral tower: good discipline. Remaining errors: Egyptian-looking bare-chested labourers in white kilts, a chef's-hat or hedjet-like royal cap, Greek or Achaemenid portico columns, the "ziggurat garden" silhouette, decorative waterfalls, and a clear blue river. |

Overall, the film is a sound, research-led base. It is not yet advisory-board grade. Most fixes are parameter changes in `layout.js`, `life.js` and `water.js`.

---

## What is already right (keep)

- **Plan and height.** The footprint is 120 × 120 m (`TIERS[0]`: x −60..60, z ±60), matching Diodorus and Strabo's 4 plethra. The top terrace is at 25 m (Diodorus' 50 cubits) and roughly level with the Imgur-Enlil tower tops (23 m plus merlons). Five 5 m tiers is a reasonable inference; no source gives a tier count.
- **Galleries under the terraces.** Diodorus' *syringes* and Strabo's vaults are read as vaulted galleries opening on the terrace faces (`arcadeShape`), with 3 m openings, close to Diodorus' 10 ft passages.
- **Stairway on the river front.** Strabo 16.1.5 says the ascent is by a stairway. The 8 m central stair is good (visible 28–37 s and 50–52 s).
- **Riverside siting.** The Wiseman/Reade Western Outwork hypothesis is the most defensible Babylon-based choice: Strabo's "on the bank of the river", with the palace to the east.
- **Euphrates ~150 m wide.** Strabo's "a stadium" and the bridge evidence are respected. The quay is baked brick, and the city continues on the west bank with its own quay wall (10–18 s).
- **Double wall.** Imgur-Enlil (7 m) and Nimit-Enlil (4 m) are correctly named inner and outer, with towers every 20 m, a road between them, and a moat beyond. Thicknesses agree with Koldewey (~6.5 m and ~3.7 m) [K].
- **Ishtar Gate.** Built as a double gate (inner and forward) with aurochs and mušḫuššu glaze, ~400 m from the garden. It is not misused as the garden entrance. The Processional Way north of the gate has lion walls and limestone paving with red breccia edging. The breccia is a nice, correct detail [K].
- **Etemenanki.** Stage widths 91/78/60/51/42/33 m with heights 33/18/6/6/6/6 m plus a ~15 m summit temple follow the Esagila tablet exactly (~90 m total). It is square and stepped, not Bruegel's spiral. It has a blue-glazed top shrine, a south stair and a ~400 m temenos. It sits ~850 m away and is softened by haze (10–18 s, 30–37 s).
- **Glaze kept in its place.** Glaze appears only on the Ishtar Gate, the Processional Way, the throne-room facade and the ziggurat shrine. The city is buff brick and mud, not a "gleaming golden city" (dossier error 9 avoided).
- **Stepped (three-step) merlons** on walls, towers, palace and terrace parapets. The palace has towers every ~16 m with intermediate pilasters.
- **Shaduf as the visible lifting device**, with a clay counterweight, twin uprights and a bucket on a rope (18.5–27.5 s). The caption says openly that this substitutes for Strabo's device.
- **Fauna and boats.** Bitumen-coated round coracles (quffa) and a donkey with panniers. No camels, peacocks or roaming lions.
- **Planting zonation.** Cypress, cedar and pine on the summit ("mountain"), date palms and fruit trees on the middle tiers, a vine pergola (cf. Ashurbanipal's "Garden Party", BM 124920), reeds, poplar and tamarisk on the banks. No citrus, roses or lawns.

---

## Issues

Each issue gives severity, timestamps, the problem, the evidence, and a fix.

### A. Garden structure (criterion a)

**A1. MAJOR: the garden reads as a free-standing, three-sided stepped pyramid ("mini-ziggurat"), not a theatre-like hillside against the palace.** Timestamps: 0–9 s, 10–18 s, 53–60 s (worst at 57.75 s, where it rhymes with Etemenanki in the same frame).
- **Problem.** `TIERS` steps back on the west (18 m per tier) and on both the north and south (`zh: 60 - 5*i`), so each terrace is a nested rectangle. The east face is a sheer 25 m wall that does not touch the palace (garden `xe = 60`; palace west wall face at `x0 - th/2 = 67`).
- **Evidence.** Diodorus 2.10.2 compares the whole to a *theatre*: one face rising tier above tier, seen from the front [K]. Berossus (in Josephus, *C. Ap.* 1.141) puts the terraces *in* the palace [K]. Curtius 5.1.32 puts them "on the citadel" [V for phrasing]. Dossier §10, popular error #1: avoid a free-standing ziggurat or pyramid.
- **Fix** (`src/lib/layout.js`, `TIERS`):
  - Use `zh: 60` (constant) so the north and south flanks become sheer side walls whose tops step down in profile, like the wings of a theatre cavea.
  - Use `xe: 63` (constant) and set `PALACE.x0 = 66`, so the garden's back wall *is* the palace's west wall.
  - Keep `xw: -60 + 18*i`. The top platform becomes ~51 × 120 m.
  - Consequences in `architecture.js buildGardens`:
    - Drop the N/S paving strips (`box(nx.xw, …, -nx.zh-2.5 …)`), which would float outside.
    - Keep merlons only on the outer edges.
    - Add a doorway (arched, rebated jambs) in the east wall at summit level, so the king plausibly arrives from the palace.
  - Consequences in `main.js`: delete the "narrow N/S strips" planting loop, and restrict N/S vines to the top tier.
  - Consequences in `camera.js`: s4 keys at z ≈ −47..−51 would now lie inside the garden. Move them west of the west face (x < −60) or onto the north flank at z ≈ −66, and coordinate with the cinematography reviewer.

**A2. MINOR: soil is only 0.35 m deep under 10–15 m trees.** Visible as low soil against the parapet, 28–37 s.
- **Evidence.** Diodorus: "earth piled to a depth sufficient for the roots of the largest trees". Strabo: hollow piers filled with earth for the largest trees. Curtius: earth "piled deep" [K].
- **Fix** (`buildGardens`): make `soil` boxes `t.y1 … t.y1 + 1.0` and raise `PARAPET` to ~1.6, so the parapet visibly retains a deep bed. Optionally add 4 × 4 m brick "pier" planters 1.2 m high under the largest cypresses and cedars on tier 4 (Strabo's hollow piers).

**A3. MINOR: no stone at all.** Berossus has *analēmmata lithina* (stone terraces), Diodorus has stone roof beams 16 × 4 ft, and Curtius and Philo have stone pillars [K/V]. Koldewey's identification rested on the rare hewn stone [K].
- **Fix.** Give the gallery openings pale limestone lintels or thresholds, or give the lowest tier's west face a limestone socle course (reuse the Processional-Way paving material `0xcfc3ad`, 1 m high). Stone should be a sparing accent; Babylon had little of it.

**A4. MINOR: the galleries show only dark voids.** Diodorus: the galleries held "royal lodgings (*diaitai basilikai*) of every description" [K].
- **Fix.** Frame 2–3 openings per tier near the stair with blue-glazed door surrounds (`M.glaze`; a 0.5 m frame box), and close the others with a recessed rear wall at 2 m depth, so they read as rooms, not tunnels.

### B. Siting and urban context (criterion b)

**B1. MAJOR: the Processional Way runs straight through the Etemenanki temenos.**
- **Problem.** In `buildWalls`, `proc-paving` runs at x = 370–390 from z −420 to 1200. In `layout.js`, `ETEMENANKI = {x:330, z:850}` with a ±200 m temenos (x 130–530, z 650–1050), so the road crosses the sacred enclosure and its wall. The ziggurat is visible in s2 and s4; the road is faint but present.
- **Evidence** (Koldewey's plan) [K]: the Processional Way ran south along the *east* side of the Etemenanki enclosure. It turned *west* between Etemenanki and Esagila and reached the Euphrates bridge.
- **Fix** (`layout.js`):
  - `ETEMENANKI.x ≈ PROC.x − PROC.half − 6 − 200` (≈ 165 with `PROC.x = 380`). This also brings the temenos closer to the river, which is correct.
  - Set `ESAGILA = {x: ~110, z: ~1160}`.
  - Set `BRIDGE_Z ≈ 1075`, between the temenos south wall (1050) and Esagila.
  - In `buildWalls`, end the N–S paving at z ≈ 1075 and add an E–W paved strip from `PROC.x` to `RIVER.xEast` at `BRIDGE_Z`.
  - Update `reserved` in `main.js` to match.

**B2. MAJOR: the Northern Palace (Nebuchadnezzar's "Hauptburg") is missing. Open moat, palm groves and countryside occupy its site.** Timestamps: 9–14 s foreground (the camera flies in from the NW over exactly this ground), 55–60 s top left.
- **Evidence** [K]: Nebuchadnezzar built the Northern Palace north of the Southern Palace, across the Imgur-Enlil line. It lay between the river and the Processional Way, whose western lion wall was in effect its flank. The area north of the Ishtar Gate lay within the later fortified zone, not open orchards. Berossus' "new palace beside his father's" may well refer to this complex, so its absence weakens the "garden in the palace" argument.
- **Fix** (`architecture.js`). Add `buildNorthPalace(M)`, reusing the `buildPalace` routine with a box of roughly x −75..(PROC.x − 18), z −330..−140: baked-brick enceinte, towers every 16 m, 3–4 courts, merlons. Restrict `buildMoat` and the north-of-moat `palmFar` loop to x > PROC.x + 20, or move the moat north of the new block. The Northern Palace's exact relation to the moat is uncertain, so keep it plausible rather than precise, and keep palms off this area.

**B3. MAJOR: the garden is detached from the palace, with an open esplanade and promenade around it.** Timestamps: 10–18 s, 55–60 s. This is the same root cause as A1.
- **Problem.** On the Wiseman/Reade model the garden sits on the Western Outwork, a massive bastion built *against* the palace's west side and out into the river. Here the garden is a pavilion in a plaza, with a 22 m palm promenade between it and an unwalled quay.
- **Fix.** The A1 changes close the east gap. Also consider replacing the promenade (`prom` box in `main.js` at x −71) with a battered baked-brick bastion face from the quay, with bitumen courses at the waterline. Then add a low towered river wall flanking the garden north and south. Currently `buildWalls` starts the riverside wall only at z = 150, south of the garden.

**B4. MINOR: Southern Palace proportions.** `PALACE` measures 260 (E–W) × 265 m (N–S), a near-square. Koldewey's Südburg is ~322 × 190 m, elongated E–W [K, dossier].
- **Fix.** Use `PALACE = {x0: 66, x1: 388, z0: -95, z1: 95}`, then `GATE.x = PROC.x ≈ 410`, which keeps the gate at the palace's NE corner. Rescale the court list in `buildPalace` (`courts`, ranges z0+3..z0+40 and z1−70..z1−3; the latter becomes z1−55).

**B5. MINOR: the bridge piers are the wrong shape and orientation.**
- **Problem.** `buildBridge` uses 9 m (across-stream) × 6 m (along-stream) rectangles at z = 760.
- **Evidence** [K]: Koldewey's piers are ~21 × 9 m, elongated *along* the flow, boat-shaped with pointed ends, ~9 m apart, with a timber deck (Herodotus 1.186).
- **Fix.** Make the piers 9 m across × 21 m along z, add pointed caps (two rotated boxes, or an `ExtrudeGeometry` lozenge), use 18 m centres, and move them to the new `BRIDGE_Z` (B1).

**B6. MINOR: garden height versus the city wall.** Diodorus says the top was level with the battlements of the city wall. Imgur-Enlil's curtain crest is ~19.3 m; the garden parapet and merlons reach ~27 m.
- **Fix.** Use `WALL_N.h = 22` and `towerH = 26`. The true height is unknown, so this choice is free. Alternatively, accept ~25 m and match only the towers. Low priority.

**B7. MINOR: omissions in context.**
- The E-mah (temple of Ninmah, built by Nebuchadnezzar) stood just inside and SE of the Ishtar Gate, opposite the palace [K]. Add a ~50 × 35 m mud-brick block with buttressed facade at ≈ (GATE.x + 40, −60).
- The inner wall should also close the west city on the north (`buildWalls` runs it only east of the river).
- Houses are solid boxes up to 12 m with no courtyards. Cap the height at ~8 m and punch a central court in a share of blocks via two U-shaped boxes.

### C. Architectural vocabulary (criterion c)

**C1. MAJOR: the terrace faces are continuous round-arched arcades with thin 1.2 m walls.** They read Roman (aqueduct or arena) rather than Babylonian. Timestamps: 0–9 s, 27.5–37.5 s (e.g. 29.75 s, 34.75 s), 50–52 s.
- **Evidence.** Neo-Babylonian builders used true arches and barrel vaults (gates, drains, substructures), but facades were massive walls articulated by buttresses and recesses with few openings. Doorways usually had rebated (stepped) jambs [K]. Diodorus gives the walls as 22 ft (~6.5 m) thick with 10 ft passages, i.e. deep tunnel-like openings, not a light arcade.
- **Fix** (`architecture.js`):
  - In `arcadeShape`: raise `spacing` from 7 to ~12–14, add one or two set-back rebates around each opening (a second hole path is not possible, so add thin frame boxes 0.3 m proud), and add vertical buttress strips (0.6 m wide, 0.25 m proud, every 3.5 m) between openings, as on the palace.
  - In `buildGardens`: raise wall depth `D` from 1.2 to ≥ 3 so the reveals read deep. Darken the gallery interior further.

**C2. MAJOR: the summit pavilion is a free-standing stone colonnade with square plinths and a flat entablature.** At 37.5–49 s it reads as a Greek or Achaemenid portico (Persepolis) in front of a glazed wall.
- **Problem.** `buildPavilion` uses `M.paving` (pale limestone look) for 10 columns.
- **Evidence.** Dossier §3: no free-standing stone columns in Neo-Babylonian palaces; the throne-room "columns" are a glaze motif. Philo's and Curtius' stone pillars carry the garden, not a portico [K/V]. A timber garden kiosk is defensible from Ashurbanipal's relief BM 124939 (pavilion on the hill) [V].
- **Fix.** Make the columns `M.timber` or `M.cedar`, dark brown, with a palm-trunk texture (diamond leaf-base banding as on the palms, or reuse the palm trunk material from `vegetation.js`). Thin them to 0.22–0.25 m radius, drop the square plinths or make them low bitumen-black stone bases, and halve their number. Better still, cover the royal walk with the existing vine pergola (Garden Party arbour) and make the "pavilion" a brick-walled kiosk with a rebated doorway and a glazed door surround.

**C3. MINOR: the summit aqueduct stands on 25 m slender brick piers every 6 m** (`buildWaterStair`: `aq` piers). Seen at 10–18 s and 55–60 s, it reads as a Roman aqueduct or a colonnade (crop `work_historical/aq.jpg`).
- **Fix.** After A1, run the top channel along the crown of the (now continuous) north flank wall as a bitumen-lined brick channel. Remove the pier array; at most, keep the short span from the water-stair head to the wall as a solid brick ramp.

**C4. MINOR: bitumen is nearly invisible.** It appears only on the basins.
- **Evidence.** Baked brick laid in bitumen below flood level, on quays and on the Outwork [K].
- **Fix.** Add a 0.4–0.8 m black (`M.bitumen`) band at the quay waterline and the garden plinth. Rills already have bitumen edges; good.

**C5. MINOR: the glazed panel behind the royal party** (`pav-back`, throne texture) reads as a flat blue field with thin white verticals. The throne-room composition has palmette "trees" with double volutes over a lion frieze, framed by rosette bands [K].
- **Fix.** In `T.glazedTextures({rows:['palmette','lion']})`, enlarge the palmette motif and add rosette borders top and bottom, or use the plain blue-glazed door surround and keep the throne motif for the throne room.

### D. Water-raising (criterion d)

**D1. MAJOR: decorative waterfalls.** Ten continuous sheets 3.2 m wide (`water.js buildCascades`, two per tier at `CASCADE_Z ±24`) pour over the parapets, *across the gallery doorways*, and drain back to the river. Timestamps: 27.5–37.5 s (28.25 s, 29.75 s, 34.75 s), 50–52 s.
- **Evidence and logic.**
  - Diodorus' whole waterproofing system (reeds, bitumen, brick, lead) exists to keep water *out* of the galleries that held royal lodgings. Water sheeting across their mouths contradicts the caption on screen at that moment.
  - Every litre was lifted 27 m by hand, so returning it to the river as spectacle is implausible.
  - Dossier popular error #2.
- **Fix** (`water.js`):
  - Narrow each fall to 0.5–0.7 m (`PlaneGeometry(0.6, h…)`), reduce opacity to ~0.6, and route it down a bitumen-lined stepped chute set into the stair balustrades (z = ±(STAIR_W/2 + 1)) rather than over arch openings.
  - Alternatively, use projecting spouts (short box 0.3 × 0.3 × 0.8 m) dropping into a basin on the tier below.
  - Remove the "ground pool … draining to the river" channel, or make it a small overflow.
  - Keep the summit and terrace rills, which are fine and attested in kind.

**D2. MAJOR (plausibility): one 11-shaduf chain cannot water the garden.** Timestamps: 18.5–27.5 s; the whole film shows a single chain (`WATERSTAIR.stages = 11`).
- **Estimate** [E]. A shaduf delivers roughly 2–3 m³/h over a 2–3 m lift. A series chain is limited by one machine, so ~25–30 m³ per working day reach the top. 1.4 ha of orchard at 5 mm/day (October) needs ~70 m³/day; at 10 mm (summer), ~140 m³. That means 3–5 parallel chains, i.e. ~35–55 shadufs and their crews.
- This labour is exactly the "those appointed for this purpose" of Strabo 16.1.5 [K], and it would be visually impressive.
- **Fix** (`layout.js` / `main.js`). Make `WATERSTAIR.z` an array, e.g. `[-67, -76, -85]`, and loop the `buildWaterStair` and shaduf/operator creation over it. Check clearance from `WALL_N` at −108.5. Alternatively, add a mirrored chain on the south flank (z = +67). Stagger the phase offsets (`period`/`off` already random per seed).

**D3. MINOR: placement relative to the stair.** Strabo puts the lifting devices *alongside the stairs* to the upper terraces [V for screws and stairs]. In the film the chain is on the north flank, away from the main west stair.
- **Fix** (optional). After A1, run the chain up the north flank next to a secondary stair; add a narrow 2 m stair parallel to the water stair (reuse the stair loop in `buildGardens`). The image then literally matches Strabo's "stairway, and alongside it the devices".

**D4. MINOR: the basins read as solid black boxes** (`basins` = `M.bitumen` rims, with water planes at `b.y + 0.02`). At 22.25 s no water is visible in them.
- **Fix.** Lower the water plane to just below the rim (`b.y − 0.05`) and give the inner rim a 10 cm wet dark band. Add a short spill sheet from the bucket into the basin (the `spill` mesh exists; make it visible for longer, `tilt > 0.15`).

**D5. Note (no change needed).** Diodorus says the machines were hidden: "no one outside could see". Showing the shadufs openly is defensible and honestly captioned. If time allows, a dark doorway on the top tier with a rope and bucket-pole disappearing inside would acknowledge Diodorus too.

### E. Captions (criterion e), `tools/compose.py` `CAPTIONS`

**E1. MAJOR: caption 2 (19.4–26.8 s): "Water was drawn up from the Euphrates, stage by stage, to the highest terrace." Source line: "after Strabo, Geography 16.1.5".**
- **Problem.** Strabo says the water was conducted up continually *by screws (kochliai) alongside the stairway*, worked by men assigned to it [K; screws and stairs V]. "Stage by stage" is the film's shaduf conceit attributed to Strabo. The source line's disclaimer helps, but it is set in 19 px small caps that few will read.
- **Fix:**
  > Text: "Men set to the task raised water from the Euphrates, beside the stairway, to the top of the garden."
  > Source: "after Strabo, Geography 16.1.5 · Strabo speaks of screws; shown here is the shaduf, used in Mesopotamia since the 3rd millennium BCE"

**E2. MINOR: caption 3 (28.8–36.6 s): "Beneath the soil: reeds laid in bitumen, baked brick bonded with gypsum, and sheets of lead to keep the damp from the vaults." Source: Diodorus 2.10.**
- **What is right.** The order of materials, gypsum (*gypsos*) and lead are correct [V].
- **Problems.**
  - Diodorus roofs his galleries with *stone beams*, not vaults. "Vaults" is Strabo's word, so the caption conflates the two.
  - Diodorus specifies *two courses* of brick.
  - Nothing on screen illustrates the layers; the shot shows waterfalls (see D1).
- **Fix.**
  > "Over the galleries: reeds laid in bitumen, two courses of baked brick set in gypsum, then a covering of lead, so that damp could not seep below."

  Ideally add a 3–4 s cutaway: a section slab at a terrace edge showing black (bitumen and reed), buff (brick), grey (lead, `0x6e7378`) and brown (soil, 1–1.5 m).

**E3. MINOR: caption 4 (38.8–46.6 s): "He planted high terraces with every kind of tree, to resemble the mountains of his queen's homeland." Source: Berossus, quoted by Josephus, *Against Apion* 1.141.**
- **What is right.** The citation is correct (Niese 1.141 = old 1.19).
- **Problems.**
  - It drops "stone" (*analēmmata lithina*) and "in the palace", the two details that matter most for the reconstruction.
  - The text says "wife brought up in Media", not "queen's homeland". That is acceptable, but Media should be named because it is the one geographic fact.
- **Fix.**
  > "Within his palace he raised lofty stone terraces, made to look like mountains and planted with every kind of tree, for his wife, raised in Media."

**E4. MAJOR: end title (50.2–59.7 s): "A reconstruction from the classical sources and the archaeology of the city".**
- **Problem.** No archaeological remains of the garden have been identified at Babylon. Koldewey's Vaulted Building is now read as storerooms (Weidner's Jehoiachin ration tablets) [V/K], and Dalley argues for Nineveh [V]. The wording implies the garden was excavated.
- **Fix.** Keep the title and change the subtitle to:
  > "A reconstruction after the classical sources. No trace of the garden has yet been found at Babylon, and its site is still debated."

  Shorter alternative: "… the archaeology of the city. The garden itself has never been found."

**E5. MINOR: caption 1 (10.4–16.9 s): "The approach sloped like a hillside, the terraces rising one above another like a theatre."** This is a good paraphrase of Diodorus 2.10.2 [K]. However, the image under it (10–17 s) is the three-sided pyramid, which a theatre is not (see A1). After A1 it will fit well. Optionally cite "2.10.2" for precision.

**E6. Note.** Diodorus and Curtius ascribe the garden to "a Syrian king" and a Persian concubine or wife. Only Berossus names Nebuchadnezzar. The opening title "the reign of Nebuchadnezzar II" therefore rests on Berossus alone. That is fine because caption 4 cites him, but no caption should attribute Nebuchadnezzar to Diodorus.

### F. Anachronisms and popular-culture errors (criterion f)

**F1. MAJOR: labourers look Egyptian.** They are bare-chested, with dark skin, a white knee kilt and a white headband. Timestamps: 18.5–27.5 s (every shaduf operator), the parasol bearer at 37.5–49 s (crop `work_historical/royals.jpg`), the coracle boatmen, the porters.
- **Problem.** In `life.js makePerson`, type `labourer` uses the `skin` material for torso and arms, plus `kiltProfile()`.
- **Evidence.** Dossier §6: Mesopotamian workers wear a short-sleeved, belted, knee-length tunic in undyed wool or linen, as on Assyrian reliefs of labour gangs [K]. Dossier popular error #5 lists Egyptian costume.
- **Fix.** For `labourer`, use `robeMat` for the torso and for the upper arms, like `gardener`, with undyed colours (cream, beige, light brown, already in the palette). Keep at most one or two stripped figures in the heaviest work, if any. Make the parasol bearer `type: 'courtier'`, long robe, beardless: a eunuch attendant (*ša rēši*), as in Assyrian royal parasol scenes [K]. Put the parasol *over the king*: move the bearer 0.6 m behind the king rather than in the middle of the group.

**F2. MINOR→MAJOR: the king's cap is a tall white straight cylinder with a domed top and gold band.** At 37.5–49 s it reads as a chef's toque or the Egyptian white crown (crop `royals.jpg`).
- **Evidence.** Neo-Babylonian royal headgear (Nabonidus stele BM 90837; Marduk-apla-iddina kudurru) is a tall, slightly tapering cap with a rounded top and a diadem whose ribbons hang down the back [K].
- **Fix** (`life.js`, king headgear):
  - `CylinderGeometry(0.085, 0.112, 0.26, 14)`, i.e. a visible taper.
  - Colour the cap with the robe or a dark patterned cloth (e.g. `0x7a2a22` with gold rosette dots via `T.clothTexture`) rather than `0xe8e2d0`.
  - Add two ribbon boxes (0.03 × 0.35 × 0.005) hanging from the band at the back.

**F3. MINOR: guards wear ankle-length red robes.** The type is `courtier` with `prop: 'spear'`. Guards should wear knee-length tunics, a conical helmet or headband, and carry a shield (dossier §6).
- **Fix.** Add a `guard` type that uses the gardener short-robe profile, a cone helmet `ConeGeometry(0.11, 0.2, 10)` in bronze (`0x8a6a3a`, metalness 0.6), and a small round wicker shield disc.

**F4. MINOR: the river is clear, blue and sea-like** (0–9 s, 10–18 s, 55–60 s). The Euphrates is silty olive-brown or grey-green (dossier §9, RGB (95,105,80)).
- **Fix.** Tint the river shader's deep or base colour toward (95,105,80) and reduce reflectivity. Coordinate with the lighting and look reviewer.

**F5. MINOR: priest on the summit.** A white-robed priest in the king's private garden walk is unnecessary.
- **Fix.** Make him a scribe or attendant (cream robe, headband), or a musician (harp or lyre), as the dossier suggests for the royal lodge.

**F6. Note: the overall "ziggurat garden" silhouette** (A1) and the **waterfalls** (D1) are the two remaining popular-culture tropes. They are listed above as A1 and D1 and are not double-counted.

---

## Top fixes in priority order

1. **Re-mass the garden as a one-sided "theatre" built against the palace** (A1, B3). `layout.js TIERS`: `zh: 60`, `xe: 63`, `PALACE.x0 = 66`. Make matching clean-ups in `buildGardens` and `main.js`, re-key the s4 camera, add an east doorway at summit level, and replace the promenade with a bastion face plus a river wall.
2. **Replace the ten 3.2 m waterfalls with narrow chutes or spouts away from the gallery doors, and multiply the shaduf chains to 3** (D1, D2, C3). Changes go in `water.js buildCascades`, `layout.js WATERSTAIR.z` as an array, and `buildWaterStair`. Remove the pier aqueduct and run the channel on the north flank wall.
3. **De-Egyptianise and correct the costume** (F1, F2, F3). In `life.js`: labourers in short-sleeved tunics, the parasol bearer as a long-robed beardless attendant holding the parasol over the king, a tapered coloured royal cap with back ribbons, and guards in knee tunics with helmets.
4. **Remove the Classical intrusions** (C1, C2). In `arcadeShape` and `buildGardens`: fewer, deeper, rebated openings between buttress strips (wall `D` ≥ 3 m, `spacing` 12–14). In `buildPavilion`: timber palm-trunk posts, or a brick kiosk with a vine arbour, instead of the pale stone colonnade.
5. **Correct the caption wording** (E1–E4) in `compose.py CAPTIONS` and the end title, using the texts given above. The most important changes are the end-title disclaimer and removing "stage by stage" from Strabo.
6. **Fix the city plan** (B1, B2, B5, B4). Move Etemenanki west so the Processional Way runs along its east side and turns west to the bridge between Etemenanki and Esagila (`BRIDGE_Z ≈ 1075`). Make the bridge piers 21 m along-stream and boat-shaped. Add the Northern Palace north of Imgur-Enlil between the river and the Processional Way. Give the Southern Palace ~322 × 190 m proportions.

Lower priority: deeper soil and pier planters (A2), stone accents (A3), lodging door surrounds (A4), bitumen bands (C4), the throne-glaze motif (C5), basin water (D4), river colour (F4), the E-mah (B7), and wall height (B6).
