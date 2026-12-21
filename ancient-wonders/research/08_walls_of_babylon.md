# 08 — The Walls of Babylon & the Ishtar Gate (Nebuchadnezzar II, c. 575 BCE)

## 1. Dating & state depicted
- **Depict c. 575 BCE**: Ishtar Gate's final (third) building phase completed, with moulded *glazed-relief* bricks. Earlier phases (unglazed relief, then flat glaze) lay buried as the street level was raised (Koldewey 1899–1917; Marzahn, *The Ishtar Gate*, 1995).
- Season: the **Akitu New Year festival** (month Nisannu, late March–April). That gives us the procession.
- **Why it is in the series:** Antipater of Sidon (*Greek Anthology* 9.58, c. 140 BCE) lists "the wall of lofty Babylon on which is a road for chariots" as a wonder. The Lighthouse came later (the Hellenistic/Roman lists), so the series has eight.

## 2. Geometry (metres; archaeological values over textual ones)
**Herodotus is exaggerating, so do not model his figures.** Herodotus 1.178–181 gives a circuit of 480 stades (~85 km), walls 50 royal cubits thick (~26 m) and 200 high (~105 m), plus 100 bronze gates. Ctesias (Diodorus 2.7) gives 360 stades, 250 towers and six chariots abreast. Strabo 16.1.5 gives 385 stades, 32 ft thick, 50 cubits high and towers of 60 cubits. Strabo's height of ~25 m comes closest to plausible.

| Element | Recommended value |
|---|---|
| **Inner city** | Near-rectangle ~2.6 × 1.5 km (~4 km², circuit ~8 km), split by the Euphrates (most of it on the east bank) |
| **Imgur-Enlil** (main inner wall) | Mud brick, **6.5 m** thick, wall ~12–15 m high, towers ~18–20 m high, projecting ~1.5 m, **every ~18–20 m** |
| **Military road** between walls | **7.2 m** |
| **Nemetti-Enlil** (outer inner wall) | **3.7 m** thick, ~10–12 m high, towers between Imgur-Enlil's, at the same spacing |
| **Quay wall + moat** | Baked brick in bitumen, 3.3 m thick; water-filled moat ~**50 m** wide (40–80 m in the literature) |
| **Outer wall** (east bank) | Triangle ~**18 km** circuit, three parallel walls (7 m mud brick + ~12 m rubble core + 7.8 m baked brick, ~27 m total), towers every ~50 m, its own moat. Keep it to a distant silhouette |
| **Ishtar Gate: forward gate** | The one rebuilt in the Pergamon Museum (Andrae, 1930): **~14 m high, ~30 m wide** including towers. Arch ~**4.5 m** wide, ~**10 m** to the crown |
| **Ishtar Gate: main (rear) gate** | Never rebuilt (in storage). Estimated **~23–28 m; use 25 m**. Same passage axis, set ~20 m behind the forward gate, with the gate chambers between |
| **Crenellations** | Three-step "Mesopotamian" stepped merlons, ~1.2 m high, ~0.9 m pitch, on all towers and curtains |
| **Processional Way** (Aj-ibur-šabû) | Paved width ~**20 m** (limestone slabs ~1.05 m square, red-veined breccia kerbs). The glazed stretch north of the gate is ~**200 m** long between thick walls ~**12–15 m** high; the full route to Esagila is ~**900 m** |
| **Orientation** | The gate **faces north**, the street runs **N→S**, and the Southern Palace sits just SW of the gate |
| **Euphrates** | Flows N→S ~**350 m west** of the gate, ~120 m wide, with Nabopolassar's/Nebuchadnezzar's bridge on stone piers |
| **Etemenanki** | **91.5 m square base** (Esagila Tablet), height ~91 m, 7 stages plus a blue-glazed shrine. ~**900 m due S** of the gate, so it must be visible at the end of the street axis |
| **Esagila** (Marduk temple) | ~86 × 79 m low courtyard temple, immediately S of Etemenanki, near the river |

## 3. Materials, colours & surface finish
- **The blue is glazed baked brick, not lapis lazuli.** The inscription's "blue stone" (*uqnû*) is a metaphor. The glaze varies from turquoise to deep cobalt-blue, so add a ±8 % per-brick hue jitter.
- Bricks are ~**33 × 33 × 8 cm**, set with **bitumen** mortar (joints ~1 cm).
- **Gate:** alternating horizontal registers of **mušḫuššu dragons** and **aurochs (bulls)** in moulded relief, ~**1.0–1.2 m** tall, all walking toward the passage. There are ~**13 registers** spanning all phases and **~575 animals in total**, of which only ~150 were glazed and visible at ground level c. 575 BCE. Bands of rosettes run along the plinth and edges.
- **Processional Way:** **120 lions** (60 per side) in glazed relief, each ~**1.05 m tall × 2.3 m long**, striding toward the gate (south), over rosette friezes. They alternate white-bodied with yellow manes and yellow-bodied with red-orange manes. Some manes now look green from glaze decay, so do **not** render them green.

| Surface | sRGB hex | Roughness |
|---|---|---|
| Glazed ground, deep blue | `#1F4FA0` | 0.12–0.20, specular 0.5, clearcoat 0.4 |
| Glazed ground, turquoise variant | `#2F86B8` | same |
| Bulls / dragons, yellow-tan | `#D8A43E` | 0.18 |
| Dragon / lion white | `#EDE6D2` | 0.15 |
| Lion mane, red-orange | `#C2502A` | 0.18 |
| Rosette petals / centres | `#F1EBDC` / `#E2B23A` | 0.15 |
| Black border lines | `#1C1A1E` | 0.2 |
| Unglazed baked brick | `#B68A5C` | 0.85 |
| Mud brick (walls, plaster) | `#B79D78` | 0.95 |
| Bitumen | `#1A1612` | 0.4 |
| Cedar gate leaves | `#7A4A2A` with bronze bands/studs `#8C6A3A` (metallic 1.0, roughness 0.35) | 0.6 |

Most of the circuit is plain mud brick or baked brick. **Only the gate and the Processional Way are glazed.**

## 4. Landscape & environment
- Flat alluvial plain at ~34 m above sea level with no hills in view. Show the Euphrates, canals, and date-palm groves outside the walls.
- Dusty haze: volumetric density ~0.002–0.004 /m, warm-grey `#D9CDB4`.
- Location: Babylon at **32.54° N, 44.42° E**. At the equinox, solar noon elevation is 57.5°.
- **Recommended light: about 08:00 local at Akitu (early April).** Sun azimuth ~95–100°, elevation ~25°. This rakes light across the north façade from the east and makes the glaze relief and specular highlights pop. Avoid noon, which flattens everything.
- Sky: `#9EC3E0` at the zenith, fading to a pale dusty horizon `#E6DCC8`.

## 5. Flora & fauna
- **Flora:** date palm (*Phoenix dactylifera*) 10–20 m tall, *Phragmites* reeds and tamarisk along the river, plus small irrigated barley plots.
- **Fauna:** the lion (Asiatic lion, which really lived there) and the aurochs (real, already rare) appear as glazed images. The **mušḫuššu** (Marduk's serpent-dragon) is **mythic**. Live animals in the scene could be donkeys, oxen, sheep, goats, egrets and pigeons.
- **Anachronisms to avoid:** camels in the city (rare), domestic cats as props, horseshoes, stirrups, saddles, iron-banded wagons, citrus trees, maize, cacti, Islamic arches or domes, Roman columns, and paper.

## 6. Human figures
- **Citizens:** ankle-length wool tunics with fringed shawl wraps and belts. Undyed cream `#E8DCC0`, madder red `#9A3B2E`, indigo-blue `#3A4E7A` and ochre `#B98A3E`. Men are bearded with shoulder-length hair; women are veiled or wear headbands. Sandals or barefoot.
- **Soldiers:** pointed bronze or iron helmets, scale armour for the elite, round wicker or bronze shields, spears ~2.5 m, composite bows, quivers. Show **two-wheeled chariots** with 6- or 8-spoke wheels and two horses. Base this on Neo-Assyrian/Neo-Babylonian analogues; Babylonian military iconography is scarce.
- **Akitu procession:** priests in white linen, many shaven-headed, lead the statue of Marduk on a palanquin or wagon from Esagila north through the Ishtar Gate to the Akitu house. Show musicians, standard-bearers and the king in a tall cylindrical tiara.
- **Avoid:** Greek or Persian dress (Persia takes over only in 539 BCE), horned "Viking" helmets, Hollywood bare-chested slaves, and the Hebrew-exile cliché imagery.

## 7. Audio & music
- **Instruments:** 7–9-string lyre (*sammû*) and harp, reed pipes and double pipes (*embūbu*, *malīlu*), frame drums (*adapu*), the large kettle drum (*lilissu*) for temple processions, bronze cymbals and clappers, and the sistrum. All can be synthesised: plucked Karplus-Strong for strings, a filtered-noise/formant reed, and membrane drums with pitch drops.
- **Tuning:** CBS 10996 names the seven-string tunings, and UET VII 126 gives the retuning cycle through 7 heptatonic modes (*išartum*, *kitmum*, *embūbum*, *pītum*, *nīd qablim*, *nīš GABA.RI*, *qablītum*). Implement these as rotations of a **diatonic scale tuned in pure 3:2 fifths** (Pythagorean). Use the Hurrian hymn h.6 (Ugarit, c. 1400 BCE; Kilmer/West readings) as a melodic-contour reference.
- **Character:** a slow processional 4-beat pulse around 72 bpm on the *lilissu*, with drone pipes and lyre ostinato, swelling to a martial climax at the gate.
- **Ambience:** crowd murmur, wind, river lapping, birds (sparrows, egrets), hooves and wheels on stone paving.

## 8. On-screen text
- **Title card:** *THE WALLS OF BABYLON — c. 575 BCE*
- **Quotes:**
  1. "I have set eyes on the wall of lofty Babylon on which is a road for chariots…" (Antipater of Sidon, *Greek Anthology* 9.58, tr. W. R. Paton, 1917)
  2. "Wild bulls and ferocious dragons I placed in the gateways… that mankind might gaze on them in wonder." (Nebuchadnezzar II, Ishtar Gate inscription; adapted from the Pergamon Museum translation, so **use as a paraphrase** and clear its copyright status)
  3. "It surpasses in splendour any city of which we have knowledge." (Herodotus 1.178, tr. A. D. Godley, 1920)
- **Captions:**
  - "Glazed brick, not lapis: every blue tile was fired in a kiln." (11 words)
  - "One hundred twenty lions lined the Processional Way to the Ishtar Gate." (12 words)
  - "Herodotus claimed walls 100 metres high; archaeology suggests nearer 15." (10 words)

## 9. Storyboard (60 s, 24 fps)
1. **0–8 s:** Dawn aerial establishing shot. A 24 mm lens at 400 m altitude, slow push south over the palm groves and moat. The double walls, the Euphrates and Etemenanki in haze. Title card.
2. **8–18 s:** Low crane along the double wall. 35 mm, dolly at 2 m/s down the 7.2 m military road, towers ticking past every 20 m. Antipater quote.
3. **18–28 s:** Processional Way, ground level. 50 mm tracking shot behind the procession; lions slide by at the frame edges, raking sun from the east. Lions caption.
4. **28–38 s:** The Ishtar Gate reveal. 28 mm, slow tilt-up from paving to the stepped merlons with the 25 m main gate rising behind; the music hits its climax. Nebuchadnezzar quote.
5. **38–46 s:** Macro of the glaze. 85–100 mm, shallow DOF (f/2.8), on a dragon's head and the blue glaze specular highlights. Glaze caption.
6. **46–54 s:** Through the arch. 35 mm push through the passage shadow into the sunlit city, framing Etemenanki on the axis 900 m south.
7. **54–60 s:** High pull-back. 24 mm, rising to 600 m, golden haze; Herodotus quote and the exaggeration caption. Fade out.

Lighting: Nishita sky, sun lamp of strength 4–5 at the angles in §4, warm `#FFE8C8`. Volumetric haze, and AO for the brick relief.

## 10. Common misconceptions a historian would catch
- Showing the walls at Herodotus' ~100 m height, with 100 bronze gates or an 85 km circuit.
- Calling the blue "lapis lazuli" tiles, or glazing the **whole** wall instead of just the gate and street.
- Treating the Pergamon gate as the whole gate. It is only the **smaller forward gate**, with modern infill bricks.
- Lions on the gate (they belong on the street) and dragons on the street.
- Placing the Hanging Gardens visibly next to the gate (unlocated and disputed), or building the ziggurat as a pyramid or a Bruegel-style spiral "Tower of Babel".
- Persian, Greek or biblical-epic costume, stirrups, saddles, or iron horseshoes.
- Calling the mušḫuššu a "unicorn" or "griffin". It has a snake head, a forked tongue, lion forelegs, eagle hind talons and a scorpion tail.
- Getting the gate's facing wrong: it faces **north**, and the Processional Way runs north–south.
