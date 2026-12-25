# Pass 1 review: Flora and fauna (archaeobotany and zooarchaeology)

Reviewer brief: authenticity of plants and animals in the 60 s Hanging Gardens film (c. 575 BCE, late October, golden hour).
Materials checked: `review/pass1/hanging_gardens_pass1.mp4` (contact sheets and 0.5 s stills), `research/dossier.md` §4, §5 and §9, `src/lib/vegetation.js`, `src/lib/textures.js`, `src/main.js` (Planting and Life), `src/lib/life.js`, `src/lib/layout.js` and `tools/audio.py`.
Diagnostic close-ups I rendered are in `review/pass1/work_florafauna/` (`v1`–`v10`, `d1`–`d5`; view definitions are in `views.json` and `views2.json`).

## Scores

| Criterion | Score | One-line verdict |
|---|---|---|
| (a) Species selection and placement | **7 / 10** | The species list is sound and attested, and there are no anachronistic species. Proportions are off: palms dominate the "mountain" tiers, the hero summit is mostly lawn, and the countryside is a poplar avenue. |
| (b) Botanical form and seasonal state | **4 / 10** | The date bunches read as coconuts. The cedar has bare stick-branches poking out. The cypress shows its solid lathe core. The reeds look like cattails. Every species is the same summer green. |
| (c) Fauna selection, behaviour and form | **4 / 10** | The choice of animals is right, but almost none can be seen. All five wading birds sit inside the quay masonry, the egret flock is never in frame, the doves are specks, and the donkey is a stick toy. |
| (d) Anachronisms and errors | **7 / 10** | No citrus, weeping willow, peacocks, buffalo or chickens. Remaining problems: a mown-lawn ground, a coconut read on the palms, a stone-pine (Mediterranean) silhouette, ivy-like wall drapes and a collared-dove call. |
| (e) Visual believability of vegetation and wildlife | **5 / 10** | The terraces look lush and full from mid-distance (s4 is attractive). Up close, trees of one species are identical "lollipops", greens are monotone, the summit is empty, wind is weak and has no direction, and the wildlife is effectively absent. |

**Overall: about 5.5 / 10.** The research choices are good, but the execution does not yet show them. Most fixes are parameter-level and cheap.

---

## What is right (keep)

- **The species palette matches the textual evidence.** It has date palm, pomegranate, fig, quince, cypress, cedar, pine, tamarisk, Euphrates poplar, willow, reeds and vines. This lines up with the Ashurnasirpal II Banquet Stele list and Sennacherib's prisms (dossier §4.1).
- **Terrace zoning is logical and tells a story.** The lower tiers are a Babylonian orchard (pomegranate, quince, fig). The middle tiers carry date palms. The summit is "mountain" planting (cypress, cedar, pine), which fits Berossus' "to resemble the mountains of Media" (`main.js` l.134–138).
- **No forbidden species.** There is no citrus, banana, eucalyptus or New World plant. The willow is a `sphere` crown, so not *Salix babylonica* weeping. There are no tulip or rose beds. The code has no peacock, water buffalo, chicken, camel train or loose lion.
- **The seasonal intent is correct.** The code comments call for ripe dates, a pomegranate and quince fruit load, and reed plumes. Quince fruit is golden (`#c9a227`), which is right for late October. Coracles carrying **dates** and jars (`life.js` l.230) are an excellent touch for the harvest season.
- **The date palm generator is structurally good.** It has a phyllotactic frond spiral (golden angle 2.39996), age-dependent droop, a leaf-base diamond texture, three variants and a far LOD. Its 11–15 m height and roughly 0.5 m trunk are correct for *Phoenix dactylifera*.
- **The faunal choices are well researched.** Doves over the summit, egrets and a heron on the river, a donkey with panniers on the promenade, and swifts or swallows at dusk all fit. Egret flap rate (3.4 Hz) and egrets gliding in lines toward a roost at dusk are realistic behaviours.
- **The water buffalo was correctly left out.** It is anachronistic for 575 BCE. Water buffalo appear only as exotic Indus imports on Akkadian seals (c. 2300 BCE), then vanish from the record. The marsh buffalo population is generally attributed to introductions from the Sasanian or early Islamic period (the Zutt). **Do not add it.**

---

## Issues (ordered by severity)

### CRITICAL

**C1. All wading birds are buried inside the quay masonry and never appear.** (Whole film; intended for s1 0–9 s and s2.)
- Evidence: in `main.js` the waders sit at x = −84.5 to −88 and y = `RIVER.level − 0.2`. The east quay box spans x −88…−82 (north of z −112) and x −85…−82 (south). The west wader at x −229 is inside the west quay (x −232…−229). Diagnostic `d6`-equivalent `v6_waders.jpg` (camera 11 m from the egrets) shows only brick wall and reeds.
- Fix: late October is the Euphrates' **lowest water**, so exposed mud and sand bars are seasonally exact. Add a low mudbar and put the birds on it, inside the s1 frame:
  ```js
  // main.js, before wadingBirds
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 0.4, 24).scale(9, 1, 40).translate(-205, L.RIVER.level - 0.12, 175), new THREE.MeshStandardMaterial({ color: 0x6b5a40, roughness: 1 }));
  bar.receiveShadow = true; scene.add(bar);
  const yb = L.RIVER.level + 0.08;
  // egrets & heron on the bar edge (in s1 frame: camera (-186,3,255) -> (-80,6,70))
  [{x:-199,z:190,ry:2},{x:-201,z:176,ry:4},{x:-197,z:165,ry:1,heron:true},{x:-203,z:150,ry:5},{x:-198,z:205,ry:3}].map(s=>({...s,y:yb}))
  ```
  Also plant `reedSpots` and 3–4 `tamarisk` on the bar's west half. Re-check with a still at t = 3, 6 and 8.5.

**C2. The date bunches read as coconuts.** (s4 29–37 s; s6 49.5–52 s, palms close to camera; diagnostics `v3`, `d3`, `v8`.)
- Evidence: `buildPalm` makes 5 bunches, each one `SphereGeometry(0.2).scale(1,1.7,1)`, i.e. a smooth 0.4 × 0.7 m dark-brown (`0x5e3416`) ball tucked against the crown. Together with the smooth trunk this is the silhouette of *Cocos nucifera*, which would be a glaring anachronism to any specialist.
- Fix (`vegetation.js`, `buildPalm`):
  - Use 8–10 bunches per palm, and leave 0–3 on some instances, since late-October palms are partly harvested.
  - Each bunch is an orange-yellow fruit stalk (`0xc98a2b`) plus a hanging cluster. The stalk is a `branchCyl`, 0.04 m thick, that arcs out about 0.7 m from between the frond bases and then droops about 0.8 m.
  - The cluster is 0.5–0.8 m long and about 0.3 m wide. Build it from 60–100 tiny ellipsoids (r 0.018, scale 1,1.6,1) scattered in an inverted-cone volume, or from one cone with a canvas "pebbled dates" texture and alpha.
  - Colour: a mix of amber-brown `0x9a5a1e`, reddish-brown `0x6e3014` and a few khalal yellow `0xc8962e` (use vertex colour per bunch). Hang the bunches *below* the lowest green fronds (top.y − 0.6 … −1.4), not tight against the crown.

### MAJOR

**M1. The cedar shows bare radial stick-branches.** (s6 51–53 s; diagnostics `d2`, `d5`.)
- Evidence: `buildSpecies` adds 5 generic scaffold branches **plus** 20 tier branches reaching the full radius `s.R*(1-l*0.17)`. The cards sit only in thin bands (`|y-ly|<0.05`), so brown cylinders stick out of the foliage in a pinwheel.
- Fix:
  - Use `nb = (s.shape==='spindle'||s.shape==='tiered') ? 0 : 5`.
  - Tier branches go to `0.8*lr*s.R`, and use 6 per tier instead of 4.
  - Raise cedar `cards` 420 → 750 and use `card` 2.0.
  - For `tiered`, give the cards horizontal plates: in `cardCluster`, set `ax=(r-0.5,0,r-0.5)` and `bx = cross(ax, up)`, so the normal points up. Plates are the diagnostic character of *Cedrus libani*.
  - Darker blue-green needle colour `[44,66,58]`.

**M2. The cypress lathe core shows through as a smooth pale-green column.** (s6 49–51 s at left of frame; s4 skyline; diagnostics `v3`, `v8`, still `t49.25`.)
- Evidence: in `t49.25.jpg` the cypresses on the left show pale, smooth "ghost" columns. The core material gets `transl: 0.2` sun-forward-scatter, which lights it up against the low sun.
- Fix: core radius factor 0.62 → 0.45, colour `(0.05,0.08,0.045)`, `transl: 0`, `roughness: 1`. Raise cypress `cards` 360 → 520 and `card` 1.1 → 1.3. *Cupressus sempervirens* should read as a near-black-green, slightly ragged flame, never smooth.

**M3. The hero summit shot (s5, 37.5–48 s) is mostly a mown lawn, under the caption "every kind of tree…".**
- Evidence: stills `t40.25` and `t49.25` show a striped green lawn, two small pomegranates and one cypress at frame edge. The exclusion test in `main.js` l.138, `(zz > 0 && zz < 22 && x > 13)`, removes **all** summit trees for z 0–22, because the summit spans x 14.2–32. The ground (`gardenGroundTexture`) is a dense green grass stipple. The dossier §4.3 itself lists "lawns of mown grass" as an anachronism.
- Fix:
  1. Narrow the exclusion to the pavilion's real footprint, then plant cedar, pine and juniper at z ±9…±14, x 16–31. That puts the mountain trees in the s5 sightline (camera x 17→21, looking east).
  2. In `gardenGroundTexture`, raise the skip threshold to `n < 0.55 && r() < 0.8` and alpha to 0.3–0.5. Earth should dominate, with green only as patchy groundcover.
  3. Lay out rectangular bed/basin outlines: herb beds of `herb` at 0.8 m pitch inside low earth ridges, and myrtle or box hedges using `shrub` with a darker tint `[0.7,0.8,0.7]` along the walk.
  4. Optionally add potted plants (terracotta jars with a `shrub` at s 0.4) flanking the walk.

**M4. Euphrates poplar is rendered as a dense, dark, oak-like broadleaf in straight avenue rows.** (s2 9–18 s foreground right; s6 wides; diagnostics `v5`, `v9`.)
- Evidence: `poplar` has a hue of `[98,118,78]`, 380 cards of 1.5 m and a 4.5 m clear single trunk. Placement in `main.js` l.159–160 is one tree every 9–10 m along a line.
- *Populus euphratica* is grey-green and glaucous, open and irregular, often multi-stemmed or leaning. Its willow-like and rhomboid leaves turn **golden-yellow in late Oct–Nov**, which would be a beautiful and accurate golden-hour accent.
- Fix:
  - Hue `[132,142,112]` and `cards` 240.
  - In `plant()`, tint about 30% of poplar instances `(1.3,1.12,0.55)` (yellowing) and 10% `(1.45,1.2,0.4)` (fully gold).
  - Placement: clusters of 3–7 with ±6 m jitter, not a line. Add `tamarisk` and low `shrub` (licorice or camelthorn scrub, tint `[0.9,0.95,0.7]`) between them to form the riparian *tugai* thicket.

**M5. The reeds read as cattails (*Typha*) and as isolated clumps at the foot of a brick quay.** (s2; s1 has none in frame; diagnostics `v5`, `v6`.)
- Evidence: `reedTexture` draws each plume as a solid 4 × 13 px ellipse, which is the cylindrical *Typha* spike. The clumps are 3 m cards spaced 3.2 m, half of them inside the quay (x −86…−92 vs quay to −88), and they rise straight out of deep water against a vertical wall.
- Fix:
  - Draw the *Phragmites* panicle as 8–14 fine curved strokes fanning from the culm tip, 25–35 px long and drooping to one side. Use silver-buff to purplish-brown `rgba(185,160,140,0.75)` with lighter tips.
  - Late October culms are straw-yellow on top and still green-grey lower down. Leaves are yellowing, so mix stroke colour 50/50 between `(150,140,85)` and `(110,125,70)`.
  - Planting: dense continuous beds of 2–3 instances per 1.2 m, only on natural banks (the C1 mudbar, the moat banks, and north of the city where the quay should end). Do not plant against the city quay.

**M6. The tamarisk "bloom" tint turns the whole crown dull mauve-brown, so it looks dead.** (s4 30–35 s, tier 1; diagnostic `v2`.)
- Evidence: `col.setRGB(1.25,0.95,1.05)` multiplies the needle colour `[110,120,98]` to a uniform grey-brown.
- Autumn flowering is defensible for *Tamarix aphylla* (athel, late summer–autumn) and for late flushes of *T. ramosissima*, but it shows as **pale pink to whitish panicles at the twig tips** over glaucous grey-green feathery foliage.
- Fix: base needle colour `[122,140,126]` and density 1100. Remove the whole-crown tint. Instead add a second card set per bloom instance: 40 cards of 0.6 m at the crown periphery, using `needleCardTexture({col:[232,182,196], density:500, len:4})`, on about 40% of instances. Make the crown more wispy: `upBias` 0.1 and `hang: 1` for half the cards, giving drooping sprays.

**M7. All vegetation is a single summer green. There is no late-October seasonal signal apart from fruit.** (All garden shots, especially s4 27.5–37.5 s.)
- Evidence: the hues of pomegranate, fig, quince, poplar and willow all fall within ±15 of `[75,110,50]`, and per-instance variation is brightness only (`v = 0.82+0.3r`).
- Irrigated gardens stay green in late October, but by then fig, pomegranate, quince and grapevine leaves start to yellow, and the Euphrates poplar turns gold.
- Fix: add `autumn: [fraction, [r,g,b]]` to `SPECIES` and apply it in `plant()`:
  - fig `[0.25,[1.3,1.15,0.6]]`
  - pomegranate `[0.3,[1.35,1.2,0.5]]`
  - quince `[0.2,[1.3,1.1,0.55]]`
  - willow `[0.15,[1.2,1.15,0.7]]`
  - vines `[0.35,[1.4,1.0,0.45]]` (vines also redden)
  
  Also spread the base hues so species separate at distance: fig brighter `[88,128,52]`, pomegranate glossy yellow-green `[92,120,42]`, quince grey-green `[96,118,74]`.

**M8. The fauna is effectively invisible in the cut.** (s1 0–9 s, s5 37.5–48 s, s6.)
- Evidence: the egret flock path (`life.js` l.175) spreads 9 birds over 900 m of river. None are readable in the s1 stills or in a dedicated still (`d4`). The 46 doves orbit at 36–46 m altitude on a 30–52 m radius and are specks in `v8` and absent in s5. Swifts orbit at 40–65 m.
- Fix:
  - **Egrets:** for s1, script a loose line or V of 7 egrets crossing frame. Path x −210→−120 and z 200→110 over t 1.5–8, at 6–10 m above water, flap 2.8 Hz with glides, necks retracted and legs trailing (already modelled).
  - **Doves:** split the flock. About 15 doves *perched* on the pavilion cornice, parapet merlons and the walk near the s5 camera (x 20–30, |z| 2–6), with occasional head-bob or short hop. About 20 circle tighter over the summit (R 12–25, y 30–36), so they cross the s5 and s6 frames. Make about 30% pinkish-brown laughing doves (`0xb59a86`) and the rest rock-dove grey.
  - **Swifts:** see m4.

### MINOR

**m1. The palm frond is dark, fern- or cycad-like, flat and too finely combed.** (s4, s6; `v8`, `d3`.) Date palm pinnae are stiff, glaucous grey-green, folded into a V along the rachis, and spiny near the base.
- Fix, `palmFrondTexture`:
  - Pinna step 4.2 → 6.5 px and lineWidth 2.1 → 3.0.
  - Colour `rgb(118,134,104)*sh`.
  - Pinnae angle steeper (`len*0.9` rise).
  - For `t < 0.15`, draw short 6 px spines.
- Fix, `buildPalm`: fold `w*0.28` → `w*0.45` to get the V cross-section.
- Remove the dry hanging fronds (`age>0.86`) on garden palms, since a royal gardener prunes. Keep them on `lod:1` countryside palms.

**m2. The palm trunk reads as a smooth brown pole.** (`d3`.) Add a normal map from the leaf-base pattern (`palmTrunkTexture` → height → normal). Lighten the base to grey-brown `#857057` and remove the top flare (`(t-0.93)*6`). Add a 0.8 m "boot" collar of cut leaf bases under the crown: a ring of 24 short wedge cards, colour `0x7a6448`.

**m3. The pine is a stone-pine (*Pinus pinea*) umbrella on a 7 m bare trunk.** That is a Mediterranean cultivated silhouette. The plausible import from the Zagros or Kurdistan is *Pinus brutia* or *P. halepensis*: an irregular, open, conical-to-rounded crown with a lighter yellow-green colour. Fix: `pine: { shape:'irregular', R:3.2, H:6.5, trunk:3.5, cards:260, card:1.4, tex:{type:'needle', col:[78,100,58], len:11, density:900} }`.

**m4. Swifts at dusk in late October.** The Common Swift (*Apus apus*) has left Iraq by September. Only Little Swift (*Apus affinis*, resident; dark with a white rump) and late Pallid Swifts fit. Barn swallows on autumn passage are abundant in late October. Fix: rename to `swallow` or `little swift`, add a white rump band (second small instanced box, `0xe8e2d6`), lower the orbit to y 15–35, and move it to the river and promenade, where hawking over water is what people would see.

**m5. The wading birds are mis-specified.** Yellow bill, black legs and about 1.1 m standing height is a **great egret** (winter-plumage). That is fine, since it is common in Iraq in winter, but the code and dossier say *little egret*. For little egret: bill black, feet yellow, `scale 0.6`.
- The heron is scaled 1.35, which makes it about 1.5 m tall. A grey heron stands about 0.9–1.0 m, so use `k = 1.0`, longer legs and neck.
- Heron plumage is not plain grey: white head and neck, black eye-stripe to the crest, grey back, yellow dagger bill.
- Add an occasional **strike and swallow** animation (neck extend 0.3 s), not just neck raising.

**m6. The donkey is a toy.** (`d1`; visible tiny in s4 around 28–33 s.)
- Problems: thin stick legs with no hooves, no tail, mane or muzzle, and a short tube body.
- Fix:
  - Legs: thicker cylinders r 0.07→0.045 with a dark hoof box.
  - Add a tail (thin cylinder with a dark tuft), a short upright dark mane (thin box on the neck) and a pale muzzle (`0xcfc4b0` box on the head front).
  - Colour grey-dun `0x8a7f72` with a **dark dorsal stripe and shoulder cross**. This is the Nubian and Somali wild-ass pattern of the ancient domestic ass, and an authentic, cheap detail.
  - Fix the loop teleport (z wraps at t ≈ 40 s, out of frame now, but fragile).

**m7. The trailing parapet vines read as ivy (*Hedera*).** (s4, `v10`.) Ivy is not a southern Mesopotamian garden plant. The textually attested climber is **grapevine**, with palmate 3–5-lobed leaves and some autumn red and yellow in late October. The most authentic wall-trailer in Iraq is the **caper (*Capparis spinosa*)**, which hangs out of old brick walls with round blue-green leaves.
- Fix (`vineTexture`): use two variants, grape (lobed leaves `lobed:true`, colour mix with 35% yellow and red, occasional purple-black clusters at 6% rather than 2%) and caper (round 5 px leaves, `[96,128,100]`).
- The pergola grapes currently use generic `shrub` cards. Give them a grape-leaf texture and a few hanging bunches.

**m8. Fruit is undersized and looks like cherries.** (`v1`, `v2`.) The fruit radius is 7 px on a 256 px card of 1.05 m, about 5.7 cm. Ripe pomegranates and quinces are 8–12 cm. Fix: pomegranate `fruit:{n:4, r:11, col:'#9c2a1a', hi:'#e07a50'}` (leathery red with a yellowish blush). Quince `fruit:{n:5, r:11, col:'#cfa92c', hi:'#f4e48c'}`, drawn as pear-shaped ellipses (`ellipse(x,y,r*0.85,r*1.1)`).

**m9. Some attested and recommended species are missing, which weakens "every kind of tree".** Add these (cheap reuses of existing generators):
- **olive**: silver-grey `[118,128,104]`, leaf `[7,1.6]`, `sphere`. Use sparingly, 4–6 on tier 1 or 2.
- **juniper** (*burāšu*): dark `[46,64,52]` needle, `spindle`-ish, R 1.6, H 5, for the summit.
- **oak** (*Quercus aegilops/brantii*, Zagros): `irregular`, leaf `[8,4]` `[84,104,60]`. Use a few on the summit.
- **almond** or **terebinth**: one or two.
- **Herb or vegetable beds** on tier 0, after the Merodach-baladan list (dossier §4.1). Note that the `herb` bushes exist but read as a hedge line, not beds.

**m10. Wind is weak, has no direction, and the palm fronds do not move relative to the trunk.** In `foliage()` the sway is isotropic sin/cos, and fronds and trunk share `amp:0.06`, so the whole palm sways rigidly. Fix: add a mean bend along the Shamal direction, `transformed.xz += vec2(0.55,0.45)*sway*0.6`. Give the frond material `amp 0.18, flutter 0.09` (the frond tips flex, which is the signature motion of a date palm in wind). Raise reed `flutter` to 0.06.

**m11. Audio.**
- `dove_coo` is commented and shaped as a **collared dove** "coo-COO-coo". *Streptopelia decaocto* is a late colonist of Iraq (post-medieval). Use the **laughing dove**'s soft bubbling 5–7-note "oo-ru-ru-oo-oo", or the rock dove's rolling "oo-roo-coo".
- Add a **hoopoe** "oop-oop-oop" (about 380 Hz, 3 notes, 0.4 s period) twice during s5.
- Add a faint distant **donkey bray** during s3 and s4.
- Optionally add a **pied kingfisher** "chirrick" during s1.
- High **common crane** bugling at 52–58 s is optional: cranes pass over Iraq in late October.

**m12. Missing fauna that would add authenticity cheaply (all period-correct).**
1. A **hoopoe** on the summit walk in s5, probing the soil, with crest raised now and then. It is the single best garden bird for this site.
2. **House sparrows** in the summit shrubs (the audio already has them; 6–10 tiny brown birds hopping).
3. A **pied kingfisher** hovering and diving over the water in s1.
4. **2–5 great white or Dalmatian pelicans** on the river in s1 and s2. Autumn arrivals; large, white, unmistakable at distance.
5. A **pygmy cormorant** or two drying wings on a mooring post.
6. **Fish rises** (ring ripples) or a coracle fisherman with a net. *Luciobarbus* or *Arabibarbus* (shabbout) and *Silurus triostegus*; not common carp, which is a later introduction.
7. A **flock of fat-tailed sheep or goats** with a herdsman on the northern plain in s2 and s6 wides.
8. A **saluki-type dog** at the promenade.

Do NOT add water buffalo, peacocks, flamingos in the garden, camels except one at a quay, roaming lions or domestic chickens as a feature (dossier §5).

---

## Top fixes in priority order

1. **C1** Free the wading birds from the quay masonry. Put egrets and a heron on a low-water mudbar with reeds and tamarisk in the s1 frame.
2. **C2** Rebuild the date bunches as pendant clusters on orange stalks, so they no longer read as coconuts. Prune the dry fronds and give the fronds a glaucous V-folded texture (m1).
3. **M3** Plant the s5 summit: fix the over-wide `zz>0&&zz<22&&x>13` exclusion, bring cedar, pine and juniper into the sightline, and replace the lawn with earth, herb beds and hedges.
4. **M1 + M2** Fix the cedar's bare stick-branches (no scaffold branches, horizontal plates) and the visible cypress lathe core (darker, smaller, no translucency).
5. **M8 + m12** Make the fauna visible: a scripted egret line in s1, perched and low-circling doves in s5, and a hoopoe and sparrows on the summit. Optionally add pelicans and a kingfisher on the river.
6. **M5 + M4 + M6 + M7** Make the plants read as the right species and season:
   - *Phragmites* panicles, not cattails, in dense beds on natural banks.
   - Glaucous, open Euphrates poplars with gold autumn leaves.
   - Pink-tipped grey-green tamarisk.
   - A share of yellowing autumn leaves on fig, pomegranate, quince and vine.
