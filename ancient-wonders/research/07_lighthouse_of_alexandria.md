# 07 — The Pharos (Lighthouse) of Alexandria, c. 280–247 BCE

Production brief for a 60 s procedural Blender Cycles reconstruction. Numbers are best estimates. **[C]** marks a point scholars dispute.

## 1. Dating & state depicted
- Probably begun under Ptolemy I Soter (c. 297 BCE) and finished/dedicated under Ptolemy II Philadelphus, c. 283–279 BCE (Eusebius/Suda date it to c. 283). Architect (or donor) **Sostratus of Cnidus**, son of Dexiphanes (Strabo 17.1.6; Pliny NH 36.83; Lucian *Hist. conscr.* 62). Pliny gives the cost as 800 talents.
- **Depict:** the new Ptolemaic building, c. 270–250 BCE. Crisp white stone, bronze statue on top, Greek dedication on the seaward face. Do NOT show the later Islamic mosque on top, the 956/1303 CE earthquake damage, or Qaitbay's fort (1477 CE), which now stands on the site.

## 2. Geometry (scene units = metres)
Main sources are Ibn al-Shaykh (c. 1165; he measured in cubits, converted at ~0.5 m) and Thiersch, *Pharos* (1909). Total heights in the literature run 100–140 m **[C]**. Use **~117 m** to the top of the statue.

| Element | Plan | Size | Height (z range) |
|---|---|---|---|
| Podium/platform | square | 60 × 60 m (Thiersch court ~180 m; scaled down) | 0–7 m |
| Tier 1 (main shaft) | square, sides face the cardinal points | base 30 m side, tapering to 26.5 m (batter ~2°) | 7–64 m (57 m) |
| Cornice/parapet 1 | square | 28 m, 1.5 m overhang | 64–66 m |
| Tier 2 | octagonal | 18 m across the flats, slight taper to 16.5 m | 66–94 m (28 m) |
| Tier 3 (lantern) | cylinder, 8 columns, open sides | 9 m dia | 94–104 m (10 m) |
| Conical/domed cap | — | 9 → 3 m | 104–109 m |
| Statue (bronze) | standing figure | ~7 m tall (± 1 m plinth) | 109–117 m |

- **Windows:** narrow slit windows (0.6 × 1.4 m) up all four faces of Tier 1 in roughly 8–10 levels. Ibn al-Shaykh counts dozens of chambers around the shaft. The faces should read as mostly blank.
- **Ramp:** Arabic accounts describe a spiral **internal** ramp, wide enough for pack animals carrying fuel, around a central light-well. Outside, show a raised entrance ~7 m up, reached by an inclined ramp/causeway ~100 m long on arches. This follows Ibn Jubayr (1183) and Ibn al-Shaykh.
- **Corner Tritons [C]:** four bronze Tritons blowing conch shells on the Tier‑1 corner acroteria, ~3 m tall. They appear on Roman Alexandrian coins (Domitian–Commodus) and in Thiersch's reconstruction.
- **Top statue [C]:** **Zeus Soter** (Zeus the Saviour) is the best-supported reading: the "Saviour Gods" dedication, and coins that show a standing male figure holding a spear/sceptre. Alternatives proposed are Poseidon (trident), Helios, or Ptolemy I/II. Use a standing nude/draped male, right arm raised holding a spear or sceptre, without an obvious trident. Empereur raised colossal Ptolemy and queen-as-Isis statues from the sea nearby; one option is to place them at the base.
- **Site:** the eastern tip of Pharos island, a rocky headland ~600 m east of the Heptastadion. The **Heptastadion** mole is 7 stadia (~1,250 m) long and ~200 m wide, running roughly N–S between the city and the island. It has two arched channels and divides the **Great (Eastern) Harbour** to the east from Eunostos ("Happy Return") harbour to the west.
- **Skyline (relative to the tower, which faces NE out to sea):** ~1.5 km to the SE across the harbour lies **Cape Lochias** with the **Royal Quarter** (palaces, 2-storey peristyle buildings, 10–15 m) and the islet of Antirhodos. To the S are the city walls and low houses (8–12 m), with the Sema/Mouseion behind. To the SW, ~3 km away on a low hill, stands the Serapeum (columned temple, ~25 m). The tower is ~5× taller than anything else in the city. The ground is flat at 0–10 m above sea level. The street grid is Hippodamian, oriented ~NE–SW.

## 3. Materials, colours & surface finish
- **Stone:** fine white/cream limestone ashlar. Ancient sources stress how white it looked; Strabo calls it "of white marble", which really means pale stone. Use **granite** for structural lintels and door frames: Aswan red granite blocks were found on the seabed (Empereur, 1994–).
- Arabic writers record lead-sealed joints and lead clamps. Show this only as dark, thin joint lines.

| Surface | sRGB hex | Roughness |
|---|---|---|
| Limestone ashlar (lit) | #E9E1CF | 0.65 |
| Weathered lower courses / salt staining | #C9BEA6 | 0.8 |
| Aswan granite (lintels) | #8E5A4C, speckle #3A2E2A | 0.45 |
| Joint lines | #9A927F | 0.9 |
| Bronze statue/Tritons (new, polished) | #B5813F | 0.3, metallic 1 |
| Painted cornice accents (optional, red/blue Hellenistic) | #8C2F23 / #2F4E7A | 0.7 |
| Harbour water (dusk) | #1F4A5C | 0.05 |

- **Light source [C]:** a fire of wood, resin and possibly oil, on an open hearth in the lantern. Fuel was hauled up the ramp. Model it as a volumetric emission fire ~3 m across, **1800–2000 K** (#FF8A2A core, #FFB45A glow), with flicker noise at 2–8 Hz. Make it a point/area light strong enough to read clearly from 3–5 km, but realistically it would look like a bright star from 50 km, not a searchlight beam. **NO rotating beam, NO lens, NO volumetric "lighthouse sweep."** For daytime, a smoke plume.
- **Mirror story [C]:** a polished bronze/glass "mirror" that reflected the fire or burned ships appears only in late and medieval sources (al-Mas'udi, Arabic legend). Do not feature it. If anything, a dull bronze reflector plate behind the fire is just about defensible.

## 4. Landscape & environment
- The coast is low, flat and sandy-limestone, with rocky shoals and reefs (the reason a lighthouse was needed). Lake Mareotis lies to the S (not visible at low angles). There are no mountains.
- **Sea:** Mediterranean in summer, Beaufort 2–3, 0.5–1 m swell from the NW (Etesian wind). White surf on the reefs around the island, calm water inside the harbour.
- **Sun at 31.2°N, mid-June:** noon altitude ~82°. Sunset azimuth ~298° (WNW), blue hour lasts ~25 min. **Recommended:** golden hour (sun 5° → 0°) through blue hour into early night, sun ~6–8° below the horizon at the end.
- **Sky:** clear and slightly hazy (marine aerosol). Golden #F2B36B near the horizon, zenith #4A6FA5 → blue hour #1C2B4F → night #0A1024. Venus or first stars optional. Thin cirrus at most.

## 5. Flora & fauna
- **Plausible:** date palm (*Phoenix dactylifera*), doum palm sparingly, tamarisk, sycamore fig, papyrus/reeds at the lakeside only, saltbush and sea lavender on the shore, vines in courtyards. Birds: yellow-legged gull, Audouin's gull, little/common tern, cormorants on rocks, egrets. Fish (mullet), donkeys and mules carrying fuel, harbour cats.
- **AVOID:** coconut palms, eucalyptus, prickly pear, agave, bougainvillea, citrus groves (rare in Egypt until later), Washingtonia palms, and camels as common beasts (rare in 3rd‑c. BCE Egypt; donkeys dominate). Also no lateen sails (use square sails), no domes or minarets.

## 6. Human figures
- **Greeks/Macedonians and Hellenised Jews:** chiton (knee-length for workers), himation, chlamys and kausia/petasos hat. Colours: undyed #E6DCC6, madder #9E3B2E, saffron #D9A441, woad #3E5C8A.
- **Egyptians:** white linen kilts (shendyt) and sheath dresses #F1ECDF, shaven heads or wigs.
- **Sailors:** loincloth or exomis, bare-chested. **Keepers:** exomis tunics, hauling bundled wood/amphorae up the ramp on donkeys.
- **Ships:** Hellenistic merchant ships (15–30 m, square sail, steering oars, eye on the bow) and triremes/quadriremes of the royal fleet.
- **Avoid:** Roman togas, legionaries, medieval Arab dress, turbans, armour with Hollywood leather studs, and a Cleopatra VII figure (she lived two centuries later).

## 7. Audio & music
- **Music (procedural):** Greek **aulos** (double reed: two detuned sawtooths with a nasal formant at 1–1.5 kHz, drone plus melody), **kithara** (plucked Karplus-Strong, 7 strings), an Egyptian angular **harp**, **sistrum** (metallic jingle through a noise burst plus bandpass at 4–6 kHz) and frame drum. The **hydraulis** (water organ, Ctesibius of Alexandria, 3rd c. BCE) is a strong, period-correct choice for the beacon reveal: sustained flue-pipe tones (sine plus 2nd/3rd harmonics, slight breathiness). Use a Dorian- or Phrygian-type tetrachord scale, tempo ~70 bpm.
- **Ambience:** surf (pink noise with a 6–10 s swell envelope), NW wind (filtered noise), gulls, creaking rigging and oars, distant harbour voices, and later a fire crackle (random impulses through a low-pass filter) with a roar (brown noise).

## 8. On-screen text
- **Title card:** *"The Pharos of Alexandria — c. 270 BCE"*
- **Quotations:**
  1. "Sostratus of Cnidus, son of Dexiphanes, to the Saviour Gods, on behalf of those who sail." — dedication (Strabo 17.1.6; Lucian, *How to Write History* 62; trans. after H.W. Fowler, 1905)
  2. "…to serve, by the light of its fires at night, as a beacon to ships, to warn them of the shoals and show the entrance to the harbour." — Pliny, *Natural History* 36.18 (36.83), trans. Bostock & Riley (1855), lightly abridged
  3. "…a very great tower… the fire burning on its top is seen at a distance of three hundred furlongs." — Josephus, *Jewish War* 4.10.5 (4.613), trans. Whiston (1737)
- **Captions (≤ 14 words each):**
  - "Roughly 110 metres tall — among the tallest structures on Earth for centuries."
  - "Its fire was visible some 50 km out to sea."
  - "'Pharos' became the word for lighthouse: phare, faro, far."

## 9. Storyboard (60 s, 24 fps)
| # | Time | Shot | Camera / lens | Lighting |
|---|---|---|---|---|
| 1 | 0–9 s | Open sea, merchant ship in the foreground. The tower rises over the horizon as a white needle. Title card. | Low over the water (2 m), slow dolly forward, 85 mm | Golden hour, sun 5°, behind camera-left |
| 2 | 9–19 s | Aerial reveal: island, Heptastadion, Great Harbour, city skyline. | Drone arc at 400 m altitude, 1.5 km out, 35 mm | Warm raking light, long shadows to the ESE |
| 3 | 19–29 s | Tilt up the tiers: square → octagon → cylinder, Tritons, dedication inscription. Quote 1. | Crane up the NE face from 20 m out, 24 mm | Sun touching the horizon, stone glowing #F0C890 |
| 4 | 29–38 s | Keepers drive donkeys up the ramp with wood. Caption 1. | Ground level, handheld drift, 50 mm | Sunset → early blue hour, cool fill light |
| 5 | 38–46 s | Lantern: the fire ignites, embers rise, bronze Zeus lit from below. Hydraulis enters. | Orbit at 105 m, 10 m from the lantern, 35 mm | Blue hour sky vs. 1900 K fire, emission ramping 0 → full |
| 6 | 46–54 s | Ship's view from far out at night: the beacon as a bright star over a dark coast. Quote 3 / caption 2. | Static on deck, 135 mm, slight wave bob | Night, moonless, fire only |
| 7 | 54–60 s | Pull back high and wide: harbour lamps, beacon. Caption 3 ("pharos" → lighthouse). Fade out. | Rising pull-back to 800 m, 28 mm | Deep blue night #0A1024 |

## 10. Common misconceptions a historian would flag
1. **Rotating beam or lens:** neither existed. It was an open fire.
2. **The mirror** that burned ships is a medieval legend **[C]**.
3. **The wrong era:** Cleopatra and Romans, or the mosque on top (medieval).
4. **A slender, single-shaft "modern lighthouse"** shape. The real building was massive and three-tiered, and Tier 1 made up about half the height.
5. **Placing it on the mainland.** It stood on Pharos island, reached by the Heptastadion.
6. **Treating Sostratus as certainly the architect.** He may have been the funder or dedicator **[C]**. Pliny says he was allowed to inscribe his own name, unusual for an architect. The later tale that he hid his name under plaster bearing the king's name comes from Lucian.
7. **Presenting the statue as Poseidon with certainty** **[C]**. Zeus Soter is better supported.
8. **Taposiris Magna's tower** (~50 km W, a scaled-down square–octagon–cylinder tomb tower) is evidence for the three-tier form, but it is not the Pharos itself.
