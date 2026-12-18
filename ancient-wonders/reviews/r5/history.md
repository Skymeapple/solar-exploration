# history review — round r5

**Method.** I went through all eight r5 contact sheets and looked at full-size stills with 2–4× crops of every hero subject: the 01 casing and time-caller, the 02 Etemenanki (1/0018), the 03 footstool, base, inlays, head and pediment, the 04 drums, the 05 dynasts (4/0132, 4/0243), the 06 head (5/0096, 5/0177) and coda, the 07 dedication, and the 08 mušḫuššu and gate animals. I checked each notes "Round-5 changes" claim against the source: `etemenanki()` in `lib/wonders.py`, `_mausolus_head`/`_brow`/`_carve_face` in 05, and `DRAGON_SPEC`/`BULL_SPEC` in 08. I re-read every `post/text.json` line against the cited translations. Each r4 item is marked FIXED, PARTLY or NOT, based on what the stills show.

## 01 Great Pyramid — score 9/10
r4: casing courses → **FIXED** (5/0096: horizontal joints and staggered verticals read on both faces, with a separate pavement course). Time-caller → **FIXED** (3/0120: he stands on the statue's knees, facing the crew, arms raised to clap). Captions are correct: 146.6 m, Herodotus 2.124 (Macaulay), Pliny 36.16 (Bostock & Riley), Tura casing.
- No history issues remain that a viewer would notice. Nitpick: shot 1 shows casing blocks being ferried to a pyramid that is already finished and cased. If anyone asks, the caption at shot 6 covers it. No change needed.

## 02 Hanging Gardens — score 9/10
r4: lateral flights → **FIXED**. `etemenanki()` now builds both lateral flights along the south face, from x = ±45 m to the stage-1 terrace, as 0.5 m slabs. The central flight climbs to z 51. In 1/0018 the lateral flight reads as a diagonal against the face, beside the projecting central stair. The stage proportions (33/18/4×6 m and a 15 m shrine) match the Esagila tablet in 6/0066. From the gardens the stairless north face is seen, which is correct for a palace north of the tower.
- [minor] `text.json` title sub: "Babylon, as Greek writers describe · c. 580 BCE" is ungrammatical, because the verb has no object, and it is on screen for 6.5 s. FIX: "Babylon, as Greek writers described it · c. 580 BCE".

## 03 Statue of Zeus — score 8.5/10
r4: footstool duels → **FIXED** (4/0108: every Greek lunges right, the Amazons recoil under a raised pelta, and one Amazon is fallen and one mounted, each in her own slot). Inlays → **FIXED** (5/0132: cream lilies with small coloured animals, which matches Paus. 5.11.1). Eyes → **PARTLY**. Pediment → **NOT**, but I am narrowing this item. On reflection, the frontal, static centre group is *correct* for the Olympia east pediment, and my r4 request for three-quarter turns was wrong. What remains is the corners and the figure quality.
- [minor] Shot 6 (0084/0155, crop): the eyes now read as two dark holes in a flat ivory face, which looks like a mask. Chryselephantine and bronze eyes were *inlaid*: a pale stone or ivory sclera with a coloured iris, which gives a living gaze, not an empty socket. FIX: keep the ivory eyeball (#E3D5B2) visible on both sides of the iris. Reduce the iris to 40 % of the opening width and set it to #3A2A1C, roughness 0.15, so it carries a catchlight from `HeadKey`. Lift the upper-lid shell 0.01 rz so the iris is not fully shaded.
- [minor] Shot 6: the olive wreath (Paus. 5.11.1, quoted on screen in shot 3) reads only as a gold band in the hair. FIX: add 24–30 gold leaf cards (0.06 head-heights long, lanceolate, set at 30° to the band, in pairs) along the wreath ring, so the leaves break the hair silhouette at the temples.
- [minor] Shot 2 (0199 crop): the river gods Alpheios and Kladeos sit as small crouching lumps in the corners. They must *recline* full length along the raking cornice, heads toward the centre. The horse teams are rows of stick legs. FIX: replace the corner figures with reclining figures (body 1.6 m long, propped on the elbow). Give each team a solid relief mass for the four overlapped horse bodies, with only the near pair of legs free.
- [minor] Shot 2: Pausanias 5.10.4 says a golden shield with a Gorgon hangs under the Nike acroterion. It is missing (0199 crop). FIX: add a gilt disc, r 0.6 m, with a raised Gorgoneion boss, on the apex block under the Nike.
- [minor] Shot 4: Helios's chariot on the base shows one horse. Paus. 5.11.8 implies a team. FIX: stagger 3 more heads and forelegs behind the near horse, offset 0.08 m forward and 0.03 m back in relief.

## 04 Temple of Artemis — score 9/10
r4: hero drum → **FIXED** (4/0072: `ColBhermes` faces the camera with the Hermes, Alcestis and Thanatos composition). The architecture, the pediment openings, the sekos, the naiskos, the altar court and all the captions hold. Pliny 36.95 gives 127 columns, 60 ft high and 36 of them caelatae, one by Scopas. Antipater 9.58 (Paton) is correct.
- No history issues remain.

## 05 Mausoleum — score 8/10
r4: Mausolus portrait → **NOT, and it introduces a regression** that an ordinary viewer will notice.
- [major] Shot 4 (0132, 0243; crop 4/0132 x 370–860): every male dynast now has a tan lower face with no features and a **white band across the eyes**, so the figures look blindfolded or masked. The cause is in `_mausolus_head`. The two cheek ellipsoids (y −0.045, r 0.03/0.036/0.05 at z 1.535) and the chin mass (y −0.068, 0.05/0.035/0.05 at z 1.5) stand *in front of* the face. They cover the nose, mouth and cheeks in `hair_tint` (#A38B72, tan). Only the marble strip between the beard top (z ≈ 1.585) and the hair roll (z 1.65) is left, and `_brow` adds a white bar on it (z 1.626, half-height 0.016). FIX:
  - Make the beard a *jaw-line* beard. Move the cheek masses to y −0.015, z 1.50, r (0.028, 0.03, 0.04). Move the chin mass to y −0.07, z 1.47, r (0.035, 0.025, 0.035). Thin the moustache to r (0.026, 0.008, 0.006) at z 1.555. The nose, lips and upper cheeks (z 1.53–1.60) must stay marble.
  - Darken the painted hair and beard tint to a red-brown (#6E4A32) so it reads as paint on marble, not as skin.
  - Make the brow ridge flush: h 0.008 at y −0.074, in the marble material.
  - Verify on a 4× crop of 4/0132: there must be two visible eye sockets, a nose and a mouth above a beard.
- Captions are correct: Vitruvius 2.8.11 (Morgan), Paus. 8.16.4, Pliny 36.30–31 (36 columns, 24 steps, four sculptors). The rendered pteron is 9 × 11 = 36 columns.

## 06 Colossus of Rhodes — score 7.5/10
r4: rays → **PARTLY**. Ten long front-only blades, as specified, but see below. Hair → **NOT**: a new problem replaces the old one. Eyes → **PARTLY**. Coda head → **PARTLY**.
- [major] Shot 5 (0096, 0177; crop 5/0177): the mane locks are free-hanging round tubes, each ending in a bulbous outward curl. They hang separately round the face and read as **snakes**: the head looks like a Medusa. The two anastole locks read as a pair of horns or a claw over the brow. The Rhodian tetradrachm Helios has a *massed*, wind-blown mane of flame-like locks that lie on one another. FIX in `make_hair`:
  - Lay each mane ribbon on the cap (≤ 0.015 proud) and overlap its neighbours by 40 %.
  - Remove the end curls. End each lock in a flat tapered tip that flicks *outward and up*.
  - Raise the mane's outer silhouette 0.03 at the temples so it flares like flames.
  - Merge the two anastole locks into one mass 0.09 wide, grooved with 3–4 lock lines, that rises 0.04 off the parting and falls to each side.
- [major] Shot 5: the face is still a square, flat-planed mask: a wide jaw, a straight horizontal mouth, small eyes and a sideways gaze. Rhodian Helios is a full, fleshy Lysippan oval with parted lips and an upward, inspired gaze. FIX:
  - Taper the jaw 10 % from cheekbone to chin.
  - Round the cheeks (+0.01 at the cheekbone and below it).
  - Turn the irises up 0.004 and toward the camera side of the salute.
  - Tilt the head back 6° and turn it 8° toward the raised hand.
  - Check it against a tetradrachm silhouette at 0°, 45° and 90°. This is the r3/r4 cross-cutting check, and it has still not been done.
- [minor] Shot 5: the rays rise almost vertically from a cone tilted back 25°, so in three-quarter view they form a crest or a Liberty crown. On the coins the rays radiate round the head like a halo. FIX: tilt the cone axis back 45°, so the front rays lean forward and out. Narrow the root from 0.060 to 0.045.
- [minor] Shot 7 (0096 crop): the fallen head is still lime-yellow wherever the coda sun strikes it, against a teal body in shade. FIX: light-link the coda sun off `RuinTorso`'s head region, or push the patina's sunlit hue cooler: crust #3F7A70, `patina_min` 0.8.
- Captions: AP 6.171 (Paton), Pliny 34.41 (56 years; "few men can clasp the thumb") and the Demetrius funding are correct.

## 07 Pharos — score 9/10
r4: window through the dedication → **FIXED** (3/0018: the panel is clear and the nearest slit sits below the lower rule). The text ΣΩΣΤΡΑΤΟΣ ΔΕΞΙΦΑΝΟΥΣ ΚΝΙΔΙΟΣ / ΘΕΟΙΣ ΣΩΤΗΡΣΙΝ ΥΠΕΡ ΤΩΝ ΠΛΩΙΖΟΜΕΝΩΝ matches Lucian. Captions are correct: Strabo 17.1.6, Josephus BJ 4.613 (300 stadia), Pliny 36.83, and the *phare*/*faro* etymology.
- No history issues remain.

## 08 Walls of Babylon — score 9/10
r4: mušḫuššu stance → **FIXED** (5/0014: inverted-V stride, overlapping far legs, a sagging back with the haunch raised, hooked cream talons with ochre claws, one swept horn, spiral crest locks and a forked tongue). Etemenanki → **FIXED** (shared `etemenanki()`, merlons on the north side only). Shot-6 caption → **FIXED** ("Excavated by Koldewey, 1899–1917; the gate's front now stands in Berlin's Pergamon Museum").
- [minor] Shot 4 (0120, 0221): at gate scale the mušḫuššu are all-cream, long-necked silhouettes that read as goats or llamas. The Pergamon gate dragons carry yellow-ochre accents: horn, crest and claws. FIX: at gate-relief scale, raise the horn width to 1.5× and colour the horn and crest ochre (#C89A3C). Thicken the neck 1.3× so the serpent head reads.
- [minor] Shot-6 caption: "the gate's front now stands" slightly overstates what survives, because it is a reconstruction from excavated and new bricks. FIX (optional): "…; its front gate, rebuilt from the excavated bricks, stands in Berlin's Pergamon Museum." (≤ 90 characters with the first clause shortened to "Excavated by Koldewey 1899–1917".)

## Cross-cutting issues (toolkit-level)
- **Painted features on marble statues (05, and any film that uses `make_person` for statues).** Portrait add-ons must sit *behind* the face surface. Check every new head mass against the toolkit face with a ray-cast offset, as 06's `_chest_relief` does. A beard in front of the face is the blindfold bug in 05.
- **Hero-head reference check (06; also 03's eyes).** Requested since r3 and still not done for 06. Render the head at 0°, 45° and 90° under flat light next to a silhouette of the Rhodian tetradrachm Helios (and, for 03, the Elean coin) before marking it fixed. Free-hanging tube locks fail this check at once.
- **Inlaid eyes.** For 03 (ivory) and any bronze hero head, use a light sclera with a coloured iris and a catchlight, as on the Riace bronzes. A uniform dark socket reads as empty.
- **Quotations.** All 40 on-screen lines are consistent with the cited translations, and I found no errors. Only the 02 subtitle's grammar needs a fix before burn-in.

| Film | r2 | r3 | r4 | r5 |
|---|---|---|---|---|
| 01 Great Pyramid | 7 | 8 | 8.5 | 9 |
| 02 Hanging Gardens | 8 | 9 | 9 | 9 |
| 03 Statue of Zeus | 7 | 7 | 8 | 8.5 |
| 04 Temple of Artemis | 8 | 9 | 9 | 9 |
| 05 Mausoleum | 8 | 9 | 9 | 8 |
| 06 Colossus of Rhodes | 7 | 7 | 7.5 | 7.5 |
| 07 Pharos | 8 | 9 | 9 | 9 |
| 08 Walls of Babylon | 7 | 8 | 8.5 | 9 |
| **Mean** | 7.5 | 8.25 | 8.56 | 8.63 |
