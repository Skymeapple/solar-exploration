# nature review — round r3

Method: I looked at all eight r3 contact sheets and opened the full-size stills wherever flora or fauna matter, with crops enlarged ×3–5 (01 s2/s3, 02 s1/s2/s5/s6, 03 s1/s2, 04 s1/s2, 05 s1/s2/s5/s7, 06 s1/s3/s4/s6/s7, 07 s1/s2/s4, 08 s1/s2/s5/s7). I read each scene's r3-equivalent notes section and checked the claims against the scene source and `lib/wonders.py`. `git log` shows that `lib/wonders.py` has had no flora or fauna change since r2: the `pine` tuft radius is still `R*0.1–0.17`, there is still no `make_sheep`/`make_goat`, and there is no flock-size check. Each r2 item below is marked FIXED, PARTLY or NOT from what is on screen.

## 01 Great Pyramid — score 7/10
r2 status: acacia crown **PARTLY** (the left acacias are more open and layered). Donkeys **FIXED**: in `shot03_0144` three laden donkeys with long ears and panniers walk end-on on the camera side at about 20 px. Papyrus and reeds **PARTLY**. Grove floor **PARTLY**. Egret comment and kites **FIXED**.
- [major] `shot02_0020`, centre-right: the two `Sycomore%d` trees are still smooth, dark, flat mushroom caps on two long bare boles. This is the most "fake" tree in the film. The source is unchanged (`crown_flat=0.55, card_density=0.5`, bole not shortened). FIX: `card_density` 1.2, `disp` 0.5, `crown_flat` 0.75. Branch from about 2.5 m (scale the trunk segment to `H*0.25`). Add 3 horizontal scaffold limbs reaching 0.8·R so sky shows under the crown.
- [minor] `shot02_0120`: the papyrus clumps at the harbour edge still read as pale grey-white stick bundles against the hazy water, with umbels too small to see. The material `#5E7A30` is right, so the cause is translucency, fog lift and thin culms. FIX: leaf translucency ≤0.1 for `Papyrus`; culm width ×1.6; umbel `rays` 60→120 with the umbel radius ×1.5; n 40→70 per clump; plant 4–6 more clumps in the dark foreground band (y < 300 px) where they read against sand, not water.
- [minor] `shot02_0020`: the grove floor is still clean, pale dune sand. The 1500 herbs are spread as single halfa tufts. There is no silt tint. FIX: a grey-brown silt mask (`#8A7A5E`, about 60 % coverage, 8 m noise) under `grove_floor`. Use `cluster_sigma` about 3 m so the herbs form patches rather than a sprinkle.

## 02 Hanging Gardens — score 6.5/10
r2 status: walk-side crowns **PARTLY**. Vine leaves **PARTLY**. Palm bands and in-city palms **FIXED** (`shot01_0177`: scattered palms in the city, green irrigated hinterland). Quay reeds **NOT** visible. Egret pass **FIXED** for legibility (`shot02_0084`, a 9-bird file mid-frame). Doves and storks in shots 3 and 7 **NOT** legible.
- [major] `shot05_0120`: the pomegranate (left of centre, behind the courtier) is now a column of stacked identical green balls, like cloud-pruned topiary. The big crown centre-top is still one closed sphere. The fig at the far left is right (open, lobed, branches visible), so the fig recipe works. FIX: build the pomegranate like the fig, with 3–5 stems from the ground, 6–9 small separated lobes (r 0.35–0.5 m) staggered in height ±0.6 m with jittered radii, and lobes covering at most about 55 % of the crown silhouette. Apply the same lobe split to the centre broadleaf (`kind='broadleaf'`, `lobes≥5`).
- [minor] `shot06_0011`: the hero vine leaves read as rounded, oak-like or ivy-like shapes. The teeth are not visible at this size, and the leaves have no palmate 5-lobed outline with deep sinuses or cordate base. No tendril or cluster is in the sharp zone in any of the three stills. FIX: use a deeper lobe cut (sinus depth 0.35 of the radius) and make the teeth 2× larger on the hero spray. Put a tendril and a flower cluster within 5 cm of the focus plane at frame 11.
- [minor] `shot02_0014–0155`: there is still no green fringe at the foot of the quay. The only green is a 20-px patch beside the shaduf. FIX: run the n 180 reed clumps along the visible wall foot from x 450 to 720 px (the riverbank under the walls), at 1–2 m spacing.
- [minor] In `shot02_0084` the egrets render grey-brown against the sky. *Egretta garzetta* is white. FIX: raise albedo to `#F2F0EA` and add a small emission (0.1) so they stay white when backlit.

## 03 Statue of Zeus — score 6/10
r2 status: plane topiary **NOT** (the notes defer it to the toolkit). Kladeos band **FIXED** (`shot01_0096`: a broad clustered band). Valley planes replaced by valonia oak **FIXED** in source. White poplars **PARTLY** (pale boles show at the right of `shot02_0018`, but no silver foliage). Altis ground **FIXED** (straw, dry clumps). Field blocks **PARTLY**.
- [major] `shot02_0018/0108`: the planes that frame the facade are still closed domes with star cards on the skin. They are the largest natural object in the film's hero shot. FIX: same as 02. Split each crown into 5–7 lobes with sky gaps between them and expose 2–3 pale mottled scaffold limbs (`#BDB49A` patches on the bark).
- [major] `shot01_0016–0177`: outside the Altis, the Elis hills are still smooth, bare sand dunes. The new field blocks are flat colour rectangles with no furrow, stubble or vine-row texture, so they read as paint on sand. FIX: give the fields a 0.6 m stripe texture (stubble `#B9A46A`/`#9C8752`, ploughed `#7A5E44`), and vine rows as 2 m-spaced dark dot lines. Add a maquis/oak-scrub mask (`#5A5A36`, 40 %) on slopes over 10°, and 2–4k far `multistem` oaks on the hills.
- [minor] The white poplars show no silver. FIX: use a two-tone card for `WhitePoplar` (upper `#6E7A52`, underside `#D8DCD0`) with a little leaf flip, so backlit crowns flicker silver.

## 04 Temple of Artemis — score 6.5/10
r2 status: meadow tint **FIXED**. Reed belts **FIXED**: they read as continuous red-brown margins in `shot01_0177`. Green reeds **FIXED**. Storks **FIXED** (2, high). Pion/Koressos maquis **PARTLY**: the far hills are darker, but Pion behind the temple is still a bare tan cone with sparse lollipops.
- [major] `shot01_0177`: every tree on the delta is the same lollipop, a round crown on a tall straight bare stem, evenly spaced in lines. The 2400 tamarisks at sigma 30 are not visible as tamarisk: no low, feathery, grey-green thicket appears anywhere. The scene reads as a planted orchard of one species. FIX: in `damp`, make tamarisk multistem shrubs, 3–4 m tall and 4 m spread, `#8A9886` (the film-07 template), at least 60 % of the delta instances. Vary the plane/poplar heights ±35 %. Use `cluster_sigma` 12 so thickets form, rather than isolated stems.
- [minor] `shot01_0096/0177`: Pion is bare tan grass above the houses. FIX: extend the maquis mask and the `MaquisFar` scatter onto Pion (the hill polygon is missing from `hills`), with the same density as Koressos.
- [minor] `shot02_0155`: the six fallow does are a saturated orange (`#C0602A`-ish). Summer fallow is rufous-fawn with white spots. FIX: coat `#A8683A` with saturation −20 % and a white spot pattern on the flanks; graze 3, keep 3 with heads up.
- [minor] `shot02_0014/0084`: the foreground *Phragmites* panicles read as dark brown tattered flags. FIX: make the plume cards feathery (8–12 thin fronds, alpha) and lighten them to `#8A6A5A` with translucency 0.3 so they glow against the sun.

## 05 Mausoleum — score 6.5/10
r2 status: leafless skeletons **PARTLY**: city trees now read evergreen (`shot05_0014`, round green crowns), but the far hill trees in `shot01_0177` and `shot02_0108` are still stick trees and bare poles. Hill maquis mask **FIXED** (`shot01_0177`: olive-grey patches). Rooftop blobs **FIXED**. Herbs **FIXED** (avenue verges). Livestock **NOT**.
- [major] `shot02_0108`, right hillside, and `shot05_0014` ridge: the hill flora is still a field of bare grey poles and T-shaped lollipops: thin stems with a tiny flat disc, sometimes no crown at all. The far cypresses read as poles because they are too thin. FIX: give the far cypress radius ≥0.8 m and a `#2F3A24` crown with no trunk visible. Draw the far stone pines with a crown radius ≥2.2× the stem height above the ground, and hide anything that is only a stem (`cards=False` with a full core for all hill samples, including `PineFar`).
- [minor] `shot01_0177`, `shot07_0096`: the open ground between houses inside the walls is bright clean sand. FIX: a trampled-earth tint (`#A08A68`) plus 20–30 % sparse dry-herb mask inside the city polygon.
- [minor] There are no goats or sheep on the Carian slopes (see cross-cutting).

## 06 Colossus of Rhodes — score 6.5/10
r2 status: hero pines **NOT** (the toolkit radius is unchanged; `shot04_0309`, right edge, is still a wiry bonsai with pom-poms). Lower slopes **FIXED** (`shot06_0221`: muted maquis down to the city). Dawn gulls **FIXED** (`shot01_0177`, large and crossing).
- [major] `shot04_0168/0309` and `shot07_0096`: the temenos pines and the coda trees are cloud-pruned "niwaki": separate pom-poms on long bare twigs. One coda tree has a yellow crown. FIX (toolkit, `lib/wonders.py` l.1654): `rad = R*uniform(0.18, 0.28)`, card density 5, shrink 0.8. In the coda, replace the yellow card material with the same `#4F5E34` pine green.
- [minor] `shot01_0177`: the six gulls fly in a rigid line at the same height and spacing, and their underwings read nearly black. Yellow-legged gull underwings are white with black tips. FIX: ±4 m height jitter and ±25 % spacing jitter. Make the underwing albedo `#E6E6E2` with a black tip on the outer 18 %.

## 07 Lighthouse of Alexandria — score 7.5/10
r2 status: tamarisk form and colour **FIXED** (`shot04_0108`: low shrubby clumps). Saltbush colour **FIXED**. Brucheion greenery **PARTLY**: Lochias is darker green in `shot02_0120`, but the city parks and the Paneion grove do not show.
- [minor] `shot02_0020–0221`: from the aerial the city reads as one uniform white grain, with no park at all. FIX: give each park a `#4E5A32` ground tint under the trees (the film-08 grove-floor disc), so the parks read as 50–150 m green blocks, and double the palm density inside them.
- [minor] `shot01_0108`: the shore halfa tufts are tall straw sticks with no leaf mass, and read as dead reeds. FIX: `kind='halfa'` with dry 0.3, a 40 % green fraction (`#7A8050`), and height 0.9 m rather than about 1.5 m.

## 08 Walls of Babylon — score 6/10
r2 status: mušḫuššu **PARTLY**. Grove floor **FIXED** (`shot01_0155`: continuous dark cover). Wall-foot ground cover **FIXED** (`shot02_0018`). Egret skein **NOT** (`shot02_0199`: 3-px specks top right). Moat reeds **NOT**.
- [major] `shot05_0014`: the mušḫuššu now raises its neck, but it still reads as a whippet-giraffe. The body is a thin, uniform tube and the legs are straight sticks. The forelegs end in round blobs, not lion paws. The head is a small duck-billed ochre spatula with a vertical antenna-horn. The tail is an upright dog's tail. FIX in `DRAGON_SPEC`:
  - Torso depth +35 % with a belly curve.
  - Upper forelegs 1.5× thicker, bending at the elbow, ending in broad paws 1.6× the wrist width with 3 toe lobes visible in profile.
  - Head 1.4× longer, as a flat snake head with a closed mouth line; the ochre goes on the tongue only, not the whole snout.
  - Horn angled 30° back from vertical.
  - Tail held lower (rising at 35°) with the sting curling forward.
- [major] `shot01_0014–0155`: beyond the walls the whole hinterland is blank sand to the horizon. Only small rectangles of palm grove by the moat break it. Neo-Babylonian Babylon sat in irrigated barley and date country. FIX: put a field and grove mask on the outer ground within 3 km: strips of green barley (`#7E8A4A`) and fallow (`#A89A72`) in 40 × 300 m strips, palm-grove blocks (the grove-floor disc) along the canals and river, and 20 % fog lift only beyond 3 km.
- [minor] `shot02_0199`: the egret skein is still sub-pixel. FIX: put the path 15–25 m from the crane at frame 150–199, crossing the sky gap right of the gate.
- [minor] `shot07_0108`: the moat banks carry leafless grey twig shrubs and no reeds. FIX: replace them with `make_reeds` (n 120, green `#6C7A3A`) in a continuous strip at the waterline.

## Cross-cutting issues (toolkit-level)
1. **No toolkit flora or fauna change in r3.** Every r2 cross-cutting item that needs `lib/wonders.py` is still open: pine tuft radius (06, 05), lobed open broadleaf crowns (03 planes, 02 pomegranate, 01 sycomore), and livestock. FIX: assign a toolkit owner for this round. These three items cap four films.
2. **Lobed crown generator.** Add a `crown='lobed'` option to `make_tree`: N = 5–8 ellipsoid lobes sampled on a hemisphere shell at 0.6–0.9 R, each with its own card skin, no core between lobes, `core_ao` 0, and visible scaffold limbs to each lobe. The fig in 02 shows this works; generalise it.
3. **Livestock.** `make_sheep` and `make_goat`, derived from `make_deer`/`_quad_legs`: sheep 0.7 m at the withers in fat-tailed cream or brown fleece; goats black or brown with long ears and scimitar horns. Add 1–2 grazing flocks in 01 (cattle only is fine), 03 (Altis sacrificial sheep), 05 (Carian hills), 08 (outside the walls).
4. **Lollipop and pole LOD.** Any far tree whose crown is under about 3 px wide shows only its trunk. FIX: in far templates, scale the crown up by `max(1, 3px / projected_width)` and drop the trunk below 1 px, so distance gives blobs, not poles (05, 04, 03).
5. **Flock legibility check** is still missing (08 egrets). Add the projected-size warning (under 6 px) to `flock()`.

## Scores
| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 6 | 7 |
| 02 Hanging Gardens | 6 | 6.5 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 6 | 6.5 |
| 05 Mausoleum | 5 | 6.5 |
| 06 Colossus of Rhodes | 6 | 6.5 |
| 07 Lighthouse | 7 | 7.5 |
| 08 Walls of Babylon | 6 | 6 |
| **Mean** | 6.0 | 6.6 |
