# nature review, round r1

Scope: I read all eight films 01..08. I reviewed film 03 last, from `/tmp/claude-0/s/435046331946/scratchpad/r03final4/sheet.png` and its stills, because `reviews/r1/03/` is empty. I made no edits, ran no renders and used no git.

## 01 Great Pyramid, score 5/10
- [major] Shot 2 (`shot02_0020`, hero grove): the dom palm crowns read as flat "parasol" starbursts on a single fork. *Hyphaene thebaica* forks again and again (2 to 4 orders). Each head is a dense, rounded crown of 20 to 30 stiff fan leaves on petioles about 1 m long, held at varied pitch, often with a skirt of dead fans. FIX: in `make_palm(kind='dom')`, recurse the fork to depth 2 or 3. Use 18 to 25 fans per crown with blade radius 0.9 to 1.3 m and petioles about 0.9 m. Set pitch to `up ∈ [-0.3, 1.0]` and add 4 to 6 dead brown fans that hang down.
- [major] Shot 2: the sycomore figs are faceted low-poly boulders, the largest object in frame. *Ficus sycomorus* has a short, massive trunk that branches low into a dense, smooth, spreading dome. FIX: see toolkit item 1. Also set `trunk_r ≈ 0.7`, `base_h ≈ 0.3·height` and `crown_flat 0.55`.
- [major] Fauna is effectively invisible. The kites circle 80 to 200 m up, and the ibis line in shot 1 is about 350 m from the camera, so both are sub-pixel. There are no ground animals at all. In the Old Kingdom the donkey was the standard pack animal, and long-horned cattle and waterfowl belong on the late-inundation flood. FIX: put the ibis/egret line within 60 to 120 m of the shot-1 camera and add a raft of ducks or geese on the flood. Add 2 or 3 laden donkeys near the shot-3 haulers and cattle on the harbour dike in shot 2.
- [minor] Ibis speed: 300 m in 240 frames is 30 m/s, about twice a real ibis's 11 to 14 m/s. Ibis colour is also all white, while the sacred ibis has a black head, neck and wing tips. FIX: use `p1 = p0 + (−20, 140, 4)` and give the bird a second material (see toolkit item 4).
- [minor] The grove floor is clean dune sand. In October an inundation mound would carry silt and tufts of halfa grass. FIX: scatter short grass tufts (see toolkit item 5).

## 02 Hanging Gardens, score 6/10
- [major] Shot 6 (rack-focus hero, `shot06_0014`): the "grape" leaves are sharp, star-pointed, maple-like cards. *Vitis vinifera* leaves are rounded and cordate, 3 to 5 lobed, with toothed margins and a deep sinus at the petiole. In mid-April the shoots are young and pale, with tendrils and small flower clusters. FIX: in `leafify(lobed=True)`, build a rounded 5-lobe outline (sinus depth about 0.3 r) with small serrations. Add curled tendril tubes and 4 cm green inflorescence clusters to `VineCanopy`.
- [major] Shot 5 (avenue): the crowns are faceted blobs with sparse cards. Each pomegranate is a lollipop on one straight, thick trunk. *Punica granatum* is a multi-stemmed shrub or small tree with fine twigs and small, narrow, glossy leaves. The fig should branch low and carry large palmate leaves. FIX: for `T_['pom']`, grow 3 to 5 stems from the base with `trunk_r ≈ 0.06`, and use leaf cards of about 0.05 m with `elong 0.35` at about 2× density. For `T_['fig']`, use `lobed=True` with a card size of about 0.2 m.
- [major] Shots 1 and 7: in mid-April the hinterland reads as bare tan desert dotted with stick palms. Babylon's plain held irrigated barley, green-gold and ripening in April, and dense, intercropped date gardens lining the canals and the river. FIX: add field patches of green and gold to the ground material along the canals. Group palms into dense groves about 6 to 8 m apart along the waterways instead of using a uniform `fast_scatter`.
- [minor] Shot 2: the far bank shows widely spaced umbrella trees like savanna. A Euphrates riverbank forest of *Populus euphratica* and tamarisk is dense and continuous with a reed fringe, and no reeds are visible at the foot of the quay. FIX: halve the spacing in `bankline` and place reeds along the waterline in frame.
- [minor] The "mountain pine" is built with `kind='acacia'`, giving a *Pinus pinea* umbrella. Pines of the Zagros and Assyrian region would be *P. brutia* or *P. halepensis*, which have open, irregular crowns. See toolkit item 2.
- [minor] The storks are all white, but the white stork has black flight feathers. The egrets fly at 24 m/s, so halve their path length.

## 03 Statue of Zeus, score 5/10
- [major] Shot 2 (hero east facade): the facade is framed by faceted low-poly plane crowns, which is the largest flaw in the shot. FIX: see toolkit item 1.
- [major] The white poplar is built as a columnar `kind='poplar'` lozenge. *Populus alba* is broad and irregular, and its white-felted leaf undersides shimmer. It matters here because it was the sacred tree of the Altis: Pausanias 5.14.2 says only white-poplar wood was used to burn sacrifices to Zeus. FIX: use `kind='broadleaf'` with `crown_flat 0.8`, and set `poplar_l` var_color to a silver like `#C8CEC0` with higher translucency.
- [major] The Aleppo pines on Kronos hill (shot 1) are dark, rounded broadleaf blobs, as the notes admit. *P. halepensis* has an open, irregular, often flat-topped crown with light-green needle tufts and visible branches. FIX: use a new `kind='pine'` (toolkit item 2).
- [minor] Valley olives are scattered at random instead of in grove rows. The Alpheios and Kladeos riparian strip, with oleanders and reeds, should read greener against the August-parched plain. FIX: plant olives on a jittered grid in field blocks and give the riverbanks a denser, greener band.
- [minor] The kite and swallows are not legible in any still. FIX: bring the kite into the shot-1 frame at 40 to 60 m.

## 04 Temple of Artemis, score 5/10
- [major] Shot 2 (`shot02_0177`): the fallow deer read as long-necked, stick-legged antelopes or llamas. The stag's antlers are thin spikes, and the does' 13 cm tube ears read as horns. A fallow buck (*Dama dama*) has palmate antlers, which are clean of velvet by early September. Its summer coat is chestnut with white spots, with a white rump and a black-edged tail, and the neck is shorter and the body deeper. FIX: in `deer()`, shorten the neck (`hj` z 0.22→0.15), thicken the legs (0.06/0.04), and build a flattened palm antler about 0.25 m wide with a brow tine. Use broad leaf-shaped ears, add Voronoi spots to `FallowCoat`, and add a white rump patch.
- [major] The "Lombardy-type poplars" are an anachronism. *Populus nigra* 'Italica' is a cultivar that spread from 18th-century Lombardy. Here these trees dominate the plain's silhouette as yellow lozenges in shots 1 and 7. FIX: replace them with broad-crowned *P. alba* or *P. nigra* and oriental planes, and leave the columnar accents to the cypress.
- [major] Shot 1: trees stand as evenly spaced singletons, like a park. The Cayster delta would show dense reed beds, tamarisk thickets and riparian belts that follow the water. FIX: switch to a clustered scatter (toolkit item 3) along `wet_edge`, and use reed beds with `radius` 6 to 10 and `n` about 400.
- [minor] Shot 2 foreground reeds are bare straw blades. *Phragmites* in September has green culms with alternating strap leaves and brownish-purple plumes. FIX: see toolkit item 7.
- [minor] Deer grazing about 30 m from a crowded sacrifice is unlikely behaviour. FIX: move the herd 80 to 120 m out into the marsh, or justify them as tame sacred deer.
- [minor] The hills are bare grass. They need maquis and pine.

## 05 Mausoleum, score 6/10
- [major] Shot 2 (`shot02_0018`): the nearest plant is a faceted grey-green blob sitting on a roof or parapet. FIX: add `avoid_fn` against house footprints for town greenery, and apply toolkit item 1.
- [major] Shots 1, 2 and 5: the hills read as bare sand with evenly spaced lollipop trees. The notes promise "dense maquis" and terraced olive groves. Carian slopes would carry a patchy dark-green carpet of kermes oak, lentisk and phrygana, with olives in terrace rows. FIX: give the ground material dark maquis patches, raise `maq` density about 10× in clusters, and plant olives in rows along the contours.
- [minor] The stone-pine silhouettes work. The "BrutiaPine" is a broadleaf blob (toolkit item 2).
- [minor] The gulls and swallows are invisible at thumb size. Bring a few into shots 1 and 5.

## 06 Colossus of Rhodes, score 5/10
- [major] The hills in shots 3, 5 and 6 are bare tan with sparse dots. Rhodes was known for *Pinus brutia* forest, a source of ship timber. The current density is about 130 candidate trees per km². FIX: raise the density 5 to 10× on Monte Smith and the hinterland, clustered, using the pine kind.
- [minor] The city has almost no greenery. Hellenistic houses had courtyard gardens. FIX: raise the in-city keep rate from 0.05 to about 0.2, using olive, fig and cypress.
- [minor] Shot 7: the temenos olives glow lime-yellow at dusk because of translucency 0.3 under backlight. FIX: use 0.15 and a greyer olive colour.
- [minor] The gulls are uniform white. The yellow-legged gull has a grey mantle and black wing tips (toolkit item 4).

## 07 Lighthouse of Alexandria, score 6/10
- [major] Shot 4 (`shot04_0108`): the donkeys have featureless tube legs with no hooves or fetlocks and a uniform grey coat. The gait is a diagonal trot, because legs 0 and 3 share a phase. A loaded donkey walks in a four-beat lateral sequence. The Egyptian donkey is grey-dun with a dark dorsal stripe, a shoulder cross, and a pale muzzle and belly. FIX: in `walk_donkey`, set the phase offsets to LH 0, LF π/2, RH π, RF 3π/2. Add hoof cones and a fetlock bulge, and give `DonkeyCoat` a dorsal-stripe and pale-belly mask.
- [minor] The `Lawn` material in the palace gardens is anachronistic, because there was no mown turf in Ptolemaic gardens. FIX: use bare soil beds with palms, vines and tamarisk in a grid.
- [minor] Gulls keep circling in the night pull-back (shot 7), but gulls roost after dark. FIX: hide them in shots 6 and 7.
- [minor] Pharos island and the Mareotis shore are bare. Strabo 17.1.14 describes Mareotic vineyards and papyrus beds. Add palm and tamarisk clumps on the island near the ramp, which is visible in shots 2 and 3.

## 08 Walls of Babylon, score 6/10
- [major] Shot 5 (macro hero mušḫuššu): the horn is an upright, branched, antler-like spike. The jaws gape like a crocodile's, the legs are black boot shapes and the tail loops. The extant Ishtar Gate dragons have a slender snake head with a closed mouth, a forked tongue and a straight horn swept back. They have a long neck, feline forelegs, eagle-taloned hind legs, and an upright tail ending in a sting. FIX: in the relief builder's dragon branch, make the horn a single cone tilted about 30° back. Close the snout, model three-toed talons on the hind feet, and run the tail straight up into a small hook.
- [major] Shots 1 and 2 (`shot01_0096`): the palms stand on bright bare alluvium with no green anywhere. Early April, at Nisannu, is green-gold barley time, and Mesopotamian date gardens were dense and multi-storey with fruit trees and vegetables underneath. The `Barley` material and the reed beds do not read. FIX: give the barley plots larger, readable areas next to the moat and groves, and green the canal and moat banks. Cluster the palms at 6 to 8 m spacing and add a pomegranate or tamarisk understorey.
- [minor] The lion reliefs are good: white with a yellow mane and yellow with a red mane, matching the Berlin panels. The yellow aurochs with blue-green horns and hooves are also right.
- [minor] The pigeons and egrets are not legible. Place a flock crossing the shot 2 crane reveal.

## Cross-cutting issues (toolkit-level, affect several films)
1. **Faceted crowns.** `make_tree` builds its crowns from `create_icosphere(subdivisions=2)` with `smooth=False` and Clouds displacement, so close-ups show faceted, boulder-like crowns (01 s2, 02 s5, 03 s2, 05 s2, 06 s4). FIX: move 02's `leafify` into `wonders.py` and use it by default for the hero trees. Use subdivisions 3, smooth shading and a darker interior colour.
2. **Missing species forms.** Pines are built as `broadleaf` or `acacia`, tamarisk as `olive`, and white poplar as columnar `poplar`. FIX: add these kinds:
   - `pine`: an open, tiered crown of needle tufts with visible branches.
   - `tamarisk`: feathery, drooping, finely textured foliage with pink plumes, for spring films.
   - `multistem`: a shrub form for pomegranate, oleander and maquis.
3. **Uniform scatter.** `scatter()` samples uniformly, which gives evenly spaced "parkland" in films 01, 04, 05, 06 and 08. Real vegetation clusters along water and terraces. FIX: add a clustered mode (parent points with Gaussian offspring) and a row or grid mode for orchards and olive groves.
4. **Generic birds.** `make_bird` gives every species the same dart silhouette, one material and the same 35° flap. Ibises, storks and egrets fly with the neck extended and legs trailing, while herons fly with the neck retracted. FIX: add a second material for wing tips and head, plus neck-length and trailing-leg options. Document cruise speeds (about 10 to 15 m/s for waders and gulls) for the `fly_line` distances.
5. **No ground cover.** Every film has bare sand or earth under its trees. FIX: add a `make_grass` tuft (short `make_reeds` variant) and a herb scatter.
6. **Invisible fauna.** At the chosen distances almost every bird is sub-pixel in every film, so the fauna effectively does not appear on screen. FIX: place at least one flock per film within 30 to 100 m of a camera.
7. **Reeds and papyrus.** `make_reeds` gives each stem only two crossed triangles, with no leaves or plume, and the papyrus umbel is 12 flat rays. FIX: give *Phragmites* 6 to 8 strap leaves and a plume per culm, and give papyrus 60 to 100 drooping umbel rays.
8. **Date palms.** The trunks are smooth, with no leaf-base pattern, no dead-frond skirt and no basal offshoots. For seasonal accuracy, add flowering spathes for the April films (02, 08); 01 is set in October and could carry late fruit clusters.
