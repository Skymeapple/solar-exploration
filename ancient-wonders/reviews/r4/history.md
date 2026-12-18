# history review — round r4

**Method.** I went through all eight r4 contact sheets. I checked full-size stills and 3–4× crops of every hero subject: the 01 sledge, quarry and casing; the 02 Etemenanki; the 03 head and reliefs; the 04 drums; the 05 portraits; the 06 head and ruin; the 07 dedication; and the 08 mušḫuššu and wall-top road. I compared each notes "r4 changes" section with the scene source: the 01 queens' pyramids, mortuary temple and camera azimuths, the Etemenanki stair code in 02 and 08, and the 03 galleries. I re-read every line in `post/text.json` against the cited translations and `research/onscreen_text_verified.md`. Each r3 item is marked FIXED, PARTLY or NOT, based on what the stills show.

## 01 Great Pyramid — score 8.5/10
r3: quarry → **FIXED** (4/0020: half-cut block grids across the whole floor, men on block tops and at channel crossings, a part-cut face). Pourer → **FIXED** (3/0144 crop: a man on the front of the sledge with a tilted jar and a thin stream). The geometry is sound: the mortuary temple, the three queens' pyramids east of the pyramid in a N–S row, the boat pits and the causeway to the valley temple are correct, and the shot-6 camera at azimuth 71° correctly puts the queens left of the pyramid.
- [minor] Shot 5 (0016–0177): the north face is a seamless, untextured plane from 20 m away. Khufu's Tura casing (the surviving base courses on the north side) shows clear horizontal course joints about 1.0–1.5 m apart and staggered vertical joints. It also sits on a visibly separate pavement course. FIX: in the `casing` material, add a course mask in world Z, with joints every 1.25 m (narrowing to 0.9 m above z 60), 4 mm wide and about 6 % darker. Add vertical joints staggered per course at a 1.6–2.6 m pitch.
- [minor] Shot 3 (0144/0265): the time-caller claps while standing on the ground beside the sledge. In the Djehutihotep scene, the rhythm man stands *on the statue's knees*, facing the haulers. FIX: parent him to the sledge at the statue's lap (on top of the knees, about z +1.5 above the throne seat), facing down the track.

## 02 Hanging Gardens — score 9/10
r3: triple stair → **PARTLY**. All three flights now exist, with risers in 02 (1/0018 crop), and the central flight climbs to stage 2 at z 51, which is correct. But both lateral flights are built *perpendicular* to the south face, as three parallel ramps (`for xo, L_, top, y_end in ((0,…),(−30,…),(30,…))`, y from `zy−45.75−L` to the face). In Wetzel–Weissbach and Schmid, as at Ur, the two side flights run *along* the south face and meet the central stair's landing at the top of stage 1.
- [minor] Shot 1: FIX in 02 (line ~1255) and 08 (line ~1564). Build each lateral flight against the face: its foot at x = zx ± 45, y = zy − 45.75 − 4.5, climbing toward x = zx ± 4.5 (run about 40 m, rise 33 m), with its outer side on a 9 m-wide buttress wall. Film 08 still uses a solid wedge for the stairs. Use the same 0.5 m step slabs as 02, or better, use one shared `etemenanki()` (see the cross-cutting section).

## 03 Statue of Zeus — score 8/10
r3: head → **FIXED** (6/0155 crop). The beard is now a full, rounded mass of distinct locks, as wide as the face, that spreads onto the chest. The hair has volume at the temples, and the wreath sits in it. This is now coin-compatible. Base and footstool relief → **PARTLY**. The base (4/0108) now has groups of 2–3 with Helios's chariot at the left and Selene on horseback at the right, which is the correct sequence (Paus. 5.11.8). The footstool now shows duels, but each duel is a mirror-symmetric X of two identical lunging figures, so the band reads as a repeated ornament, not a battle. Inlays → **NOT**. Pediment → **NOT** (2/0108: 8 standing, frontal blanks between two horse teams).
- [minor] Shot 4 (0108): the footstool duels are mirror copies. FIX in `fighter_field`: make the Greek always lunge right and the Amazon recoil or parry (rear leg bent, shield raised high). Give the Amazon a pelta silhouette distinct from the round aspis, and put one mounted Amazon and the fallen Amazon in different slots from the central Theseus.
- [minor] Shots 5 and 6: the inlays are still multicoloured six-petal rosettes. Pausanias 5.11.1 says "figures of animals and the flowers of the lily". FIX as in r3: use a three-lobed lily mask (one upright petal and two reflexed petals) in white or gold glass, with about 20 % small animal silhouettes.
- [minor] Shot 2: the pediment is unchanged. FIX: use `plane_relief` at 0.35 m depth. Make the corner figures (Kladeos and Alpheios) recline, and give Oinomaos, Pelops, Hippodameia and Sterope three-quarter turns.
- [minor] Shot 6: the eyes are small dark dots set high in a flat ivory oval, which reads as a doll. Fifth-century heads have heavy upper lids and a deep-set gaze. FIX: enlarge the eye opening about 1.4×, drop it 0.02 head-heights, and add a 0.01 lid ridge.

## 04 Temple of Artemis — score 9/10
r3: subtitle → **FIXED** ("4th–3rd century BCE"). Drum Hermes and seated figure → **NOT** (optional;). The architecture, the west orientation, the pediment openings (as on the coins), the U-shaped altar court and the open sekos with the naiskos all hold.
- [minor] Shot 4 (0072): the drum figures are still single standing figures in a row. Optional: use the BM 1206 composition (`('hermes',0.9)` first) on the hero drum nearest the camera, so the most-studied drum in the corpus is recognisable.

## 05 Mausoleum — score 9/10
r3: portrait identity → **NOT** (4/0132 crop). The dynasts have fillets and mantles, but the male figures are beardless and the faces are blank. The BM "Mausolus" type is the only portrait a specialist will look for.
- [minor] Shot 4: FIX as in r3. On the 2–3 central male statues of the visible side, add a full short beard and long hair swept back to the nape, falling to the shoulders, with a heavy brow. Leave the women as they are (the sakkos and the veiled woman are good).

## 06 Colossus of Rhodes — score 7.5/10
r3: head → **PARTLY** (5/0096 full size). The face is wider and the chin softer, and the lips part. But at 85 mm it still reads as a stern mask: small, narrow eyes, a flat-sided nose plane, and no fullness under the cheekbones. The "anastole" reads as a tangle of short spikes. The hair is a flat-topped, nest-like cap that ends above the ears. The rays are short triangular thorns (about 0.3 head-heights) and do not read as the long blades of the Rhodian tetradrachm. Weathering → **PARTLY** (7/0096 crop). The fallen head is still a yellow-ochre gold, against a green body.
- [major] Shot 5: FIX the rays first. Lengthen them to 0.6–0.7 head-heights beyond the mane, use 9–11 rays round the front 220° only, and set the base width to 0.07 with a slight taper. The tetradrachm Helios wears a few long, broad rays (or none on the head type). Short thorns read as Liberty or as a crown of spikes. Hair: let the mane hang below the ears to the jaw line and the nape (+0.25 head-heights), with 6–8 thick locks at each side. Merge the four forelock tubes into two broad locks that rise from the parting and roll outward. Eyes: widen the eye opening 1.3× and lower it 0.015.
- [minor] Shot 7: the fallen head must share the body's state. FIX: force `BronzeWeathered` with the body's patina values on `RuinHead` *and its hair and ray objects*. The yellow ring is probably the hair mesh keeping a separate material slot.

## 07 Pharos — score 9/10
r3: Pliny comma → **resolved**. The builder sourced the comma to the Bostock & Riley text, and I accept it.
- [minor] Shot 3 (0018): a window slit (at about 59 % of the frame width, row 320) pierces the ruled dedication panel, between the end of line 1 (ΚΝΙΔΙΟΣ) and line 2 (ΤΩΝ). A royal dedicatory band would not be cut by a window. FIX: skip windows on that face whose centre z falls within the panel band ±0.6 m, or move the panel 1.5 m down to the clear course below.

## 08 Walls of Babylon — score 8.5/10
r3: mušḫuššu → **PARTLY** (5/0014). The legs are shorter, the S-neck carries the head about 1.5 body-depths above the back, the scales read, the forepaws have claw tips and the hind feet have three toes. What remains is the stance. All four legs are vertical, parallel posts, set out square like a table. The near and far legs are separated, with no overlap. The back is a straight, level tube. The Pergamon mušḫuššu *strides*: the near foreleg is advanced, the far hind leg is back, the far legs are partly hidden behind the near ones, the back dips slightly behind the shoulders and the haunch rises. The ochre hind talons still read as flat duck feet at preview size. Wall-top chariot road → **FIXED** (2/0199: a team on the wall walk). Shared Etemenanki → see 02.
- [minor] Shot 5 (also 4/0221 at gate scale): FIX in `DRAGON_SPEC`. Advance the near foreleg 0.12 body-lengths and the far hind leg back 0.1, and put the far legs 3 cm lower in relief and 40 % hidden behind the near legs. Sag the back line 0.03 behind the shoulder. Make the hind-toe claws 30 % longer, hooked down over the ground line, with the toe colour changed from flat ochre to the cream scale glaze, leaving only the claw tips ochre.
- [minor] `text.json` shot 6: "Herodotus gives walls 200 royal cubits, about 100 m, high…" repeats the Herodotus 1.178 quote it follows. FIX (accurate and informative): "Excavated by Koldewey, 1899–1917; the gate's front now stands in Berlin's Pergamon Museum."

## Cross-cutting issues (toolkit-level)
- **One Etemenanki.** 02 (stepped flights) and 08 (wedges) still use separate copies, and both build the lateral stairs perpendicular to the face. Put the stages, the shrine and the stairs, with lateral flights running along the face, into `lib/wonders.py` as `etemenanki(collection, origin)`, and call it from both films.
- **Hero-head reference check (06, and 03's eyes).** As in r3: render the head at 0°, 45° and 90° under flat light, next to a silhouette of the Rhodian tetradrachm Helios (or, for 03, the Elean coin), before marking the item fixed. 03 shows that the method works.
- **Relief composition.** The overlap and turn controls now work on the 03 base. Reuse the same asymmetric duel template (attacker and recoiling defender) for every Amazonomachy in the set (03 footstool, 05 frieze), so no duel is a mirror image.
- **Quotations.** All the on-screen text is now consistent with the cited translations, and none has an error I can find. Before burn-in, check the remaining BEST-KNOWLEDGE entries against print once more.

| Film | r2 | r3 | r4 |
|---|---|---|---|
| 01 Great Pyramid | 7 | 8 | 8.5 |
| 02 Hanging Gardens | 8 | 9 | 9 |
| 03 Statue of Zeus | 7 | 7 | 8 |
| 04 Temple of Artemis | 8 | 9 | 9 |
| 05 Mausoleum | 8 | 9 | 9 |
| 06 Colossus of Rhodes | 7 | 7 | 7.5 |
| 07 Pharos | 8 | 9 | 9 |
| 08 Walls of Babylon | 7 | 8 | 8.5 |
| **Mean** | 7.5 | 8.25 | 8.56 |
