# history review — round r6

**Method.** I went through all eight r6 contact sheets and checked the hero subjects at full size, with 3–4× crops: the Zeus face, wreath, base frieze and east pediment (03: 6/0084, 6/0155, 4/0108, 2/0199), the dynasts (05: 4/0132, 4/0243), the Helios head and coda (06: 5/0096, 5/0177, 7/0096), the gate animals (08: 4/0120, 5/0014), and the Giza context (01: 3/0120, 6/0309). I read each scene's "Round-6 changes" notes against what the stills show. I re-read every line of `post/text.json` (titles, captions, quotes and citations) and the per-shot grade entries. Each r5 item is marked FIXED, PARTLY or NOT according to the stills, not the notes.

## 01 Great Pyramid — score 9/10
r5: no open items. Still correct: three queens' pyramids on the east side, no Khafre or Menkaure (right for c. 2560 BCE), the enclosure wall, causeway and valley temple, and the casing courses. Captions hold: 146.6 m, "tallest for some 3,800 years" (to Lincoln Cathedral, c. 1311), Herodotus 2.124 and Pliny 36.16. The `silhouette` cool `shadow_tint` does not affect the depiction.
- No history issues remain.

## 02 Hanging Gardens — score 9/10
r5: title subtitle grammar → **FIXED** ("Babylon, as Greek writers described it · c. 580 BCE"). The Etemenanki (1/0018, 6/0066) is unchanged and correct. The new shot-4 gallery is a brick-vaulted corridor, which fits Koldewey's "vaulted building" reading.
- No history issues remain. Nitpick only: in 5/0096 the women's long white head-shawls fall to the hip as a straight sheet. Neo-Babylonian women's shawls wrap the shoulders. No change needed.

## 03 Statue of Zeus — score 9/10
r5: eyes → **FIXED**. In 6/0084 (4× crop) there is a pale sclera either side of a dark iris under a shading brow, so the face no longer reads as a mask. Olive wreath → **FIXED**: gold leaves break the hair outline at both temples. River gods → **FIXED** (2/0199): they recline in both corners, heads toward the centre, and the horse teams are solid masses. Gorgon shield → **FIXED**: a gilt disc under the Nike, which follows Paus. 5.10.4. Helios team → **FIXED** (4/0108): several staggered heads at the left end of the base, with Selene on horseback at the right end, as Pausanias orders them. Captions hold: 12 m, the oil pool (Paus. 5.11.10), Strabo 8.3.30, and the Pheidias workshop cup.
- [minor] 2/0199: the central pediment figures are all the same height and evenly spaced in pale mauve. The Olympia east pediment has Zeus noticeably taller than his flankers (Oinomaos and Sterope, Pelops and Hippodameia), who stand in pairs. FIX: scale the central figure ×1.15 in height. Pair the four flanking figures at 0.9 m gaps within a pair and 1.6 m between pairs.

## 04 Temple of Artemis — score 9/10
r5: no open items. Unchanged and correct: the dipteral plan, the sculptured drums and pedestals, the pediment openings, the altar court and the naiskos. Captions are correct (Pliny 36.95, Antipater 9.58, Herostratus 356 BCE, rebuilt raised).
- No history issues remain.

## 05 Mausoleum — score 8.5/10
r5: "blindfold" dynast faces [major] → **FIXED**. In the 3× crops of 4/0132 and 4/0243 the faces are white with eye dots, a nose and a mouth line above a red-brown jaw-line beard, and the band is gone. The women's veils and the charioteer fillet are correct.
- [minor] 4/0132 and 4/0243: the marble face is stark white inside a dark brown frame of hair and beard. That contrast reads as a white mask, not as a painted portrait. Excavated Mausoleum marbles and the contemporary Alexander Sarcophagus show skin with a warm wash, not bare white. FIX: give the dynasts' face and hands a warm skin glaze, #E6D2B8 mixed 35 % over the marble. Lighten the hair and beard paint to #7A5238 with saturation ×0.8. Keep the iris #3A281C.
- Captions hold: Vitruvius 2.8.11, Paus. 8.16.4, Pliny 36.30–31 (36 columns, 24 steps, four sculptors, one per side). The `harbour` exposure of −0.15 does not affect the depiction.

## 06 Colossus of Rhodes — score 8/10
r5 status:
- Snake-like hair [major] → **FIXED**. In 5/0096 and 5/0177 the locks are shingled, overlapping and attached to the mass. There are no free tubes, curls or anastole "horns".
- Square mask face [major] → **PARTLY, now minor**. The jaw tapers, the lips are parted, the head is tilted back and turned toward the hand, and there is a sideways and upward gaze.
- Rays → **PARTLY**.
- Coda colour → **PARTLY**.
- Coin check → done, but against a schematic, not a photograph.

Open issues:
- [minor] 5/0177: the rays rise from the top and back of the crown as a spiky crest. They do not ring the head at the fillet. The Rhodes marble Helios (Rhodes Archaeological Museum) has its ray sockets in a ring round the head at fillet level, and the coins show rays all round the head. FIX: root every ray on the fillet circle at brow level, not on the crown. Use 12–13 rays evenly over the full 360° (the back ones are hidden by the head anyway). Make the front rays 0.7× the length of the side rays, so they do not sit on the brow.
- [minor] 5/0177: the hair reads as stacked, scalloped rows (a "shell cap") that end at the jaw. The coin Helios mane streams past the jaw to the neck. FIX: extend the outer frame of locks 0.06 head-heights below the jaw line at the sides, and lengthen the cheek-row locks ×1.4 with an outward flick.
- [minor] 5/0177: the face still has a squared chin and a flat cheek-to-jaw plane in three-quarter view. FIX: round the chin (corner radius +50 %) and add a further 5 % jaw taper.
- [minor] 7/0096 (crop): the sunlit side of the fallen head and its rays is still olive-lime against a teal body. FIX: in the sunlit area, clamp the patina hue to #3F7A70–#4E8A78 (`patina_min` 0.85), or light-link the coda sun off the head region.
- Captions hold: 70 cubits / 33 m, AP 6.171, Demetrius 304 BCE, Pliny 34.41 (56 years, the thumb).

## 07 Pharos — score 9/10
r5: no open items. Unchanged and correct: three tiers, the tritons, the lantern and the crowning statue, the Heptastadion, and Lucian's dedication. Captions hold: Strabo 17.1.6, Josephus (300 stadia ≈ 55 km), Pliny 36.83, and the *phare*/*faro* etymology.
- No history issues remain.

## 08 Walls of Babylon — score 9/10
r5: gate-scale mušḫuššu → **FIXED / acceptable**. In 4/0120 the ochre horn and crest now show at gate scale, the bulls carry a single blue-green horn, and the two kinds alternate in rows, as on the Pergamon reconstruction. Shot-6 caption → **FIXED** in substance. The macro dragon (5/0014) is correct: feline forelegs, raptor hind talons, scales, horn, forked tongue and scorpion sting. The lion colour schemes (white with a yellow mane, yellow with a red mane) are correct.
- [minor] Shot-6 caption: "Excavated by Koldewey, 1899–1917; its front, rebuilt from the excavated bricks, stands in Berlin's Pergamon Museum." "Its" has no clear referent, because the film's title is the *Walls*. At 114 characters it is also long for 5.5 s. FIX: "Excavated by Koldewey, 1899–1917; the gate's front, rebuilt from its bricks, stands in Berlin." (91 characters). An alternative is to keep "Pergamon Museum" and drop "Excavated by Koldewey" into the line-1 position.

## Cross-cutting issues (toolkit-level)
- **Statue polychromy:** painted features on bare white marble (05) read as masks. Any painted marble statue should get a warm skin wash (about #E6D2B8 at 30–40 %) before features are painted.
- **Reference checks:** 06 was compared against a schematic drawn from the type description, because no photograph could be reached. Before final, do one more silhouette check against the Rhodes marble Helios head: rays socketed round the fillet, hair to the neck.
- **Quotations:** all 40 on-screen lines are consistent with the cited translations and the dates. Only the 08 shot-6 caption still needs a wording fix before burn-in. The per-shot `exposure` and `shadow_tint` grades in `text.json` do not alter any historical colour that matters: the glaze blues, gold and patina are all within tolerance.

| Film | r3 | r4 | r5 | r6 | Status | [major] left |
|---|---|---|---|---|---|---|
| 01 Great Pyramid | 8 | 8.5 | 9 | 9 | READY | none |
| 02 Hanging Gardens | 9 | 9 | 9 | 9 | READY | none |
| 03 Statue of Zeus | 7 | 8 | 8.5 | 9 | READY | none |
| 04 Temple of Artemis | 9 | 9 | 9 | 9 | READY | none |
| 05 Mausoleum | 9 | 9 | 8 | 8.5 | READY | none |
| 06 Colossus of Rhodes | 7 | 7.5 | 7.5 | 8 | READY | none |
| 07 Pharos | 9 | 9 | 9 | 9 | READY | none |
| 08 Walls of Babylon | 8 | 8.5 | 9 | 9 | READY | none |
| **Mean** | 8.25 | 8.56 | 8.63 | 8.81 | | |
