# nature review — round r4

Method: I looked at all eight r4 contact sheets and opened full-size stills, with crops enlarged ×2–3, wherever flora or fauna matter: 01 s1/s2; 02 s1/s2/s3/s5/s6; 03 s1/s2; 04 s1/s2; 05 s1/s2/s5; 06 s1/s2/s4/s7; 07 s1/s2/s4; 08 s1/s2/s5/s7. I checked each claim in the r4 notes against the scene source and `lib/wonders.py`. The toolkit has moved this round. It now has `crown='lobed'` (`_LOBE_PROFILE`, l.1633), `far_lod`/`lod_scale`, and `make_sheep`, `make_goat` and `make_flock`. That clears most of the r3 cross-cutting items. The lobed crown has brought in a new problem of its own, though: it renders as cloud-pruned topiary (see cross-cutting item 1). Each r3 item is marked FIXED, PARTLY or NOT from what is on screen.

## 01 Great Pyramid — score 7.5/10
r3 status: sycomore **FIXED**: `shot02_0020` shows a broad, spreading tree with visible scaffold limbs. Papyrus **PARTLY**: the material is fixed in source, but no clump reads in `shot02_0120`, and no foreground clumps were added. Grove floor **NOT**: the notes skip it.
- [minor] `shot02_0020`: the grove floor is still clean pale dune sand with evenly sprinkled halfa tufts, under a dense irrigated grove. FIX: a local `GroveFloor` material on the ground mesh, used inside the grove polygon only, so the plateau material stays shared. Mix in `#8A7A5E` silt at 60 % through an 8 m noise, and add a fallen-leaf/litter tint `#6E6444` under each crown (radius 1.2·R).
- [minor] `shot01_0096/0177`, far bank at right (x 830–900 px): the `far_lod` sycomores read as smooth, glossy green spheres. They look like bushes in a park, not trees. FIX: in these far templates, raise the crown noise displacement (`disp` 0.6, scale 0.25·R), use `crown_flat` 0.6 for the umbrella shape, and darken the leaf to `#3E4A26` with roughness 0.8.
- [minor] `shot01_0096`: the ibis flock reads as mid-grey birds with dark heads. *Threskiornis aethiopicus* is white with a black head, neck and wing-tips. FIX: ibis body albedo `#EEEDE6` (emission 0.1 as for the 02 egrets), black only on the head, neck and outer 15 % of each wing.

## 02 Hanging Gardens — score 6.5/10
r3 status: pomegranate and centre crown **PARTLY**: they are now lobed, but the lobes render as separate topiary balls. Vine leaves **PARTLY**: there is a new error, below. Quay reeds **PARTLY**: in `shot02` they are one red-brown clump at the quay corner, while `shot03_0026` shows a good band. Egret colour **FIXED**.
- [major] `shot05_0016–0177`: the terrace reads as a Japanese niwaki garden. The pomegranates and the centre fig are 6–9 smooth green spheres on bare forked stems, and right of the path the trees are stacked dark-green balls. This is the toolkit lobe problem (cross-cutting item 1). Separately, the left foreground tree has flat facet-like leaf cards 15–25 cm across that read as low-poly polygons, and the low shrubs at lower left are smooth blue-green cushions that look like mossy boulders. FIX:
  - Fig and pomegranate crowns: apply the cross-cutting lobe fix.
  - Foreground tree: leaf cards ≤ 8 cm (`size` × 0.4, `density` × 4) with a 0.15 rad random tilt.
  - Cushion shrubs: replace with `multistem` card shrubs (`cards=True`, 0.6–1.0 m tall), or at least displace them (strength 0.15, scale 0.2 m) and add a leaf-card skin.
- [major] `shot06_0011`: the hero vine leaves now have circular-saw teeth: 10–12 identical, regular teeth on a rounded, clover-like 4-lobed outline. They read as a toy or a clover, not as *Vitis*. FIX:
  - Make the leaf outline 5-lobed and wider than long (w/l 1.1), with a deep open petiolar sinus at the base and a middle lobe longest.
  - Use 3–5 irregular teeth per lobe, each 0.04 R deep and randomised ±40 % in size.
  - Add a pale-green underside (`#A3B07A`) and a vein bump.
  - Put the tendril in silhouette against the sky, not inside the leaf mass.
- [minor] `shot02_0014–0155`: the quay reeds are a single dark maroon block. Phragmites in leaf is green with purple-brown panicles on top. FIX: lower the plume share to the top 15 % of the height, give the culm/leaf `#6C7A3A`, and spread n 180 clumps along the visible quay foot at 1.6 m spacing (as already done for shot 3).
- [minor] `shot01_0108/0199`: the hinterland palms stand as isolated sticks at about 40 m spacing, so they read as a sparse savanna rather than date groves. FIX: plant them in blocks at 7–8 m spacing (180 × 60 m), with the grove-floor disc from film 08.

## 03 Statue of Zeus — score 6.5/10
r3 status: planes **PARTLY**: they are lobed with mottled bark, but they still read as domes. Elis hills and fields **PARTLY**: tonal field blocks and scattered oaks are visible now. White poplar silver **NOT**: there is no visible silvering in `shot02`. Altis sheep **NOT**: there is no flock in source.
- [major] `shot02_0018/0108`: the framing planes (left and right edges) are now clusters of 5–7 smooth balls with leaf cards pasted on their skins. There is no ragged edge and no sky between the lobes, and they read as clipped topiary beside the facade. FIX: the cross-cutting lobe fix. On these two hero trees also add 30 % stray "outlier" card sprays up to 0.25·R outside each lobe, and lift the lowest lobe to ≥ 0.45·H so the scaffold limbs show.
- [major] `shot01_0177`, foreground left and right: the vineyard blocks are a perfect lattice of dark dots on bare sand. It looks like a pegboard or a sheet of rivets. Greek vines in summer are low green goblet bushes. FIX: draw vineyards as 0.9 m green blobs (`#55602E`) at 1.8 × 1.8 m with ±0.3 m jitter, plus 5 % gaps. Or instance a 0.8 m `multistem` card bush at that spacing within 400 m of the camera. Separately, the Elis hills are still a sand-dune colour: lower the ground base from sand to straw `#B9A46A` everywhere outside the fields, so the maquis mask has a base to read against.
- [minor] `shot01`: no sacrificial animals. FIX: `make_flock` (10 sheep, 0 goats) with a herder in the Altis south-east corner near the Great Altar, about 4–6 px each in shot 1.
- [minor] White poplars: FIX as in r3, with an underside `#D8DCD0` and a 20 % back-facing card flip.

## 04 Temple of Artemis — score 7/10
r3 status: delta lollipops **PARTLY**: the tamarisk thickets exist (grey-green mid-ground clumps in `shot01_0177`), but the foreground planes and poplars are now lobe-balls on tall white poles. Pion **PARTLY**: it is now dotted with pines, with tan grass still between them. Deer coat **FIXED**. Reed plumes **PARTLY**: the colour changed, the geometry did not. Flock **NEW and good** (`shot02_0155`, right edge).
- [major] `shot01_0096/0177`, foreground: the planes and white poplars are 4–6 round ball clusters on long, straight, pale, bare trunks forking at 60 % of their height. They look like a planted ornamental avenue, and the right mid-ground still reads as an evenly spaced orchard. FIX:
  - Apply the cross-cutting lobe fix.
  - Lower the branch point for planes to 0.3·H.
  - Use `cluster_sigma` 18 for planes and poplars, and add 20 % multistem willow (*Salix*, `#7E8A5A`) clumps along the water margins to break up the regular spacing.
- [minor] `shot02_0014/0084/0155`: the foreground reed panicles are still opaque pink-brown "flags", with whole leaf-shaped cards per plume. FIX (toolkit `make_reeds`): build each panicle from 10–14 hair-thin alpha fronds, 25–35 cm long and drooping to one side. Alternatively, keep the card with an alpha feather texture, alpha ≤ 0.6, colour `#7A5E58`.
- [minor] `shot01_0016`: the reed bed is uniformly salmon-pink over its full depth. FIX: reduce the plume share so 60 % of the visible mass is green leaf `#6C7A3A`.

## 05 Mausoleum — score 7/10
r3 status: hill poles **FIXED** (`far_lod` crowns read as evergreen blobs in `shot01_0177`). City ground **PARTLY** (sparse tufts, still bright sand). Livestock **FIXED**: in `shot02_0108` a mixed goat herd with a herder grazes the verge, a believable size and placement.
- [major] `shot05_0014/0084`, slope behind the tomb at 150–300 m: the city and garden trees are smooth, glossy green "eggs" and cushions, some as tall as a house, with no leaf texture. `far_lod` templates are being used at mid distance. The same smooth grey-green boulders appear beside the cypress in `shot02_0108` (left). FIX: switch to the far LOD only beyond 450 m of the shot camera (as film 01 does). Within that, use card templates (`crown='lobed'` olive, `card_density` 1.0). Give the `far_lod` crown a noise displacement of 0.3·R so it is never a clean ellipsoid.
- [minor] `shot01_0177`: the hill trees are evenly spaced single balls on thin stems, at an almost constant density of about one per 40 m. FIX: `cluster_sigma` 25 m, and let 30 % of them be 2–4-tree clumps.
- [minor] `shot01_0177/shot07`: the open ground inside the walls is still bright sand. FIX: the r3 trampled-earth tint `#A08A68` at 70 % inside the city polygon.

## 06 Colossus of Rhodes — score 6.5/10
r3 status: hero pines **PARTLY**: the tufts are larger (`tuft_scale` 1.7), but in `shot04_0243` the right-edge tree is still separate dark pom-poms on long bare twigs. Coda trees **NOT**: in `shot07_0096` all four are niwaki with pads on twig skeletons, and one is lit yellow-olive. Gull spacing **FIXED**. Gull underwing **PARTLY**: in `shot01_0096` the underwings are still dark against the dawn sky.
- [major] `shot04_0132/0243`, `shot07_0016–0177`: the *Pinus brutia* in the temenos and the coda still look cloud-pruned. FIX (toolkit `pine`): tuft radius `R*uniform(0.22, 0.32)`, 2–3 overlapping tufts per branch tip, and branch length ≤ 0.55·R so the tufts merge into an irregular flat-topped canopy. Use a single crown leaf `#4F5E34` for all coda trees.
- [minor] `shot02_0014–0155`: the acropolis "pines" are evenly spaced round grey-green balls on a lattice, like an olive orchard. Stone and brutia pines have flat or irregular crowns. FIX: `crown_flat` 0.5 on the far pine templates, ±40 % size jitter, `cluster_sigma` 15.
- [minor] `shot01_0096`: the gulls' underwings are dark. FIX: underwing albedo `#E6E6E2`, with a 0.15 emission or a backlight-translucency of 0.3, so they stay white against the dawn sky.

## 07 Lighthouse of Alexandria — score 7.5/10
r3 status: halfa **FIXED** (`shot04_0108`: low grey-green tufts). City parks **NOT** visible (the notes admit the parks are occluded at the aerial angle).
- [minor] `shot02_0020–0221`: the city is still one uniform white grain with no green. The Lochias palace grove reads, but nothing else does. FIX: put 12–20 tall palms per park (they rise above the 2–3-storey houses) and 3–4 sycomores with 10 m crowns, so the parks read by height rather than by ground tint. Also line the Canopic Way with a row of palms every 12 m.
- [minor] `shot04_0018–0199`: the far skyline palms stand in a regular row on the rooftops. FIX: jitter their x positions ±15 m and drop 40 % of them.

## 08 Walls of Babylon — score 6.5/10
r3 status: mušḫuššu **PARTLY**. Hinterland fields **FIXED**: `shot01_0155` shows green barley and fallow strips with dark palm blocks. Egret skein **FIXED**: large and legible in `shot02_0199`. Moat reeds **NOT visible**: in `shot07_0108` there are still three leafless grey twig shrubs on a bare bank and no green strip. Flock **present**, as specks on the berm.
- [major] `shot05_0014–0155`: the mušḫuššu still reads as a long-necked dog.
  - What is now right: the scales read, the hind feet are eagle talons, and the tail rises with a curled sting.
  - What is still wrong: the torso is a uniform thin tube, and the forelegs are straight columns ending in blobs. In the Ishtar Gate reliefs the forelegs are lion legs with a visible elbow and a broad paw.
  - The head is a small spatula with an ochre "duck bill". The real head is a long serpent head with a forked tongue.
  - The horn stands vertical with a hook.

  FIX (`DRAGON_SPEC`):
  - Torso: chest depth ×1.35, tapering to ×0.85 at the loins.
  - Forelegs: bend the elbow 15° back, put the forearm swell at 0.14, and make the paw 1.6× the wrist width with three toes.
  - Head: length ×1.4, ochre on a thin forked tongue only (2 strands, 0.25 of the head length).
  - Horn: tilted 30° back, with the curl forward at the tip only.
- [minor] `shot07_0108`: the moat reeds from the notes (1500 clumps) are not in this frame, and the grey twig shrubs remain. FIX: check that `MoatReeds` instances on the outer moat bank seen in shot 7 (the bank at x 120–500 px). Delete the leafless `Shrub*` instances on the moat bank.
- [minor] `shot02_0199`: one egret in the skein has a brown speckled body, like a moth or a texture bleed. FIX: give the egret its own material (`#F2F0EA`) and do not share it with the ibis or kite plumage material.

## Cross-cutting issues (toolkit-level)
1. **The lobed crown reads as topiary** (02, 03, 04, and part of 01). `_LOBE_PROFILE` puts 5–8 spheres of 0.38–0.42·R on a 0.6–0.9 R shell, and each sphere is skinned with cards. The result is clean, separate balls on bare forks, which is niwaki rather than wild growth. FIX:
   - Raise N to 9–14, with lobe radius 0.25–0.35·R and centres at 0.35–0.8 R, so the lobes overlap by about 30 %.
   - Add 2–4 sub-lobes (0.4× radius) on each lobe surface.
   - Scatter 25 % of the cards as outliers up to 0.3·r beyond the lobe skin, and keep 10 % interior cards so the gaps are not empty.
   - Jitter the vertical flattening per lobe (0.55–0.9).

   The 01 sycomore shows the target: ragged, merged masses with limbs visible beneath.
2. **Pine tufts** (06, and the hill trees in 05): still separate pom-poms. Use a tuft radius of 0.22–0.32·R, overlapping tufts per tip, and shorter branches.
3. **LOD distance**: `far_lod` crowns are used at 150–300 m (05), where they read as smooth eggs. Add an `lod_min_dist` guard (450 m) and a 0.3·R noise displacement on all `far_lod` crowns.
4. **Reed panicles** (`make_reeds`): replace the single plume card with 10–14 alpha fronds. This affects 02, 04 and 08.
5. **Flock legibility check** in `flock()` is still missing. Warn when the projected wingspan is under 6 px at mid-shot. This round the skeins happen to read, but by placement only.

## Scores
| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7 | 7.5 |
| 02 Hanging Gardens | 6.5 | 6.5 |
| 03 Statue of Zeus | 6 | 6.5 |
| 04 Temple of Artemis | 6.5 | 7 |
| 05 Mausoleum | 6.5 | 7 |
| 06 Colossus of Rhodes | 6.5 | 6.5 |
| 07 Lighthouse | 7.5 | 7.5 |
| 08 Walls of Babylon | 6 | 6.5 |
| **Mean** | 6.6 | 6.9 |
