# 08 — Walls of Babylon & Ishtar Gate (c. 575 BCE): scene notes

Scene: `scenes/08_walls_of_babylon.py`. Brief: `research/08_walls_of_babylon.md`.
Final thumb contact sheet: `/tmp/claude-0/s/435046331946/scratchpad/r08final/sheet.png`
(stills at 15 % and 85 % of each shot).

## Key decisions
- **Local frame and site rotation.** Everything is authored in a local frame: the gate passage is on x = 0, local +Y is the gate's facing, and the Nemetti-Enlil line is at y = 0. A root empty (`SiteRoot`) then rotates the whole site so the gate faces **NNE (bearing 20°)**, and the shot keys go through `T()`. Why: with the sun at az 97° / el 25° (≈ 08:00 in early April; my own calculation gives az ≈ 102° at 32.5° N), a facade facing due north receives *no* direct sun at all. The brief asks for light raking across the north facade, and that is physically impossible for a facade facing exactly north. A 20° skew gives a grazing ~13° incidence on the facade, and the gate still "faces north". This is a deliberate deviation; set `ROT_DEG = 0` to restore true north (the facade then sits entirely in skylight).
- **Lions are on the walled street *north* of (outside) the gate**, per the brief §2/§10 (lions belong to the Processional Way, dragons and aurochs to the gate). The task text said "down the Processional Way between lion reliefs toward the ziggurat". That is not possible here, because the lion stretch lies north of the gate and the ziggurat is south of it. So the hero sequence runs: approach between the lions → gate → through the passage → the street inside the city aimed at Etemenanki 960 m south (shot 6).
- **Walls:** Nemetti-Enlil is 3.7 m thick and 11 m high, with 15 m towers. The military road is 7.2 m. Imgur-Enlil is 6.5 m thick and 14 m high, with 18 m towers. Towers come every 20 m, and the two walls' towers are offset. All walls carry stepped merlons (`W.merlons`, 1.2 m high, 0.92 m pitch). Walls are instanced 20 m bays in mud brick; the river front is baked brick. There is a 50 m moat with a baked-brick quay wall. The outer east-bank wall triangle is only a distant silhouette.
- **Gates:** the forward gate is 30 m wide (towers 14.6 m + merlons ≈ 16 m; central block 12.8 + 1.2 = 14 m). Its arch is 4.5 m wide with a 10 m crown, cut with a boolean. The main gate is 44 m wide and 22.8–24 m high (≈ 25 m with merlons), with a 5 m × 12.5 m arch. A glazed court lies between the two gates. Both gates use deep-blue glazed brick (`#1F4FA0`, roughness 0.15, coat 0.4). The material has 8.8 × 34 cm courses with dark joints, per-brick tone jitter, and turquoise (`#2F6FB0`) patches.
- **Reliefs:** these are skin-modifier quadrupeds (lion, aurochs, mušḫuššu, plus an unflattened horse for the chariot). Each is flattened to ~0.42 depth, then given a flattened crown so it reads as moulded-brick relief. Brick courses run across the animals, which snap to brick courses. Gate registers alternate yellow aurochs and white dragons, all walking toward the passage: about 36 on the forward gate and about 130 on the main gate (≈ 170 visible; the brief says ~150). There are 120 lions on the street walls (60 per side, 2.3 m long), plus 12 in the forecourt. They alternate white with a yellow mane and yellow with a red-orange mane, all striding south toward the gate. Rosette bands (8-petal, white with yellow centres) with white border lines run along the plinth and upper edge. A white archivolt frames the forward arch. The mušḫuššu has a snake head, a single horn, a forked tongue, lion forelegs, raptor hind legs and a curled scorpion tail.
- **Forecourt:** a 30 m-wide forecourt between the gate and the 20 m street lets the full 30 m forward facade stand free. Without it, the street walls hid the outer towers. Its layout is approximate.
- **Doors:** cedar leaves with bronze bands and pivot posts stand open against the passage walls for the festival.
- **City:** a dense grid of courtyard houses (8 templates, 3 plaster tones, roof parapets and roof rooms). The Southern Palace (SW of the gate) has room suites around five open courts. There is a small Ninmah temple. The street inside the city is 20 m wide with limestone slabs (1.05 m, bitumen joints) and red breccia kerbs. **Etemenanki:** 91.5 m base with stages 33/18/6/6/6/6 m, a blue-glazed shrine (total ≈ 90 m), buttresses, a southern triple stair and a temenos wall. **Esagila** is a courtyard temple to the south. There is a bridge on piers over the Euphrates, ~380 m west.
- **Atmosphere:** `W.sky(25°, 97°, 4700 K)` with fog dist 2600 m and warm-grey `#D9CDB4`. The brief's 0.002–0.004 /m haze erased the city entirely in the aerials, so the haze is thinner.
- **Life:** about 6,000 date palms in groves (dense north of the moat and along the river), Phragmites reeds on the river and moat banks, tamarisks, barley plots, pigeons, and egrets over the river. No live lions or aurochs appear.
- **People:** the Akitu procession walks north out of the gate at 0.7 m/s, in this order:
  - soldiers: pointed bronze helmets, 2.5 m spears, round wicker or bronze shields, quivers, knee tunics
  - standard-bearers
  - musicians: frame drums, lyres, double pipes
  - shaven priests in white linen
  - gilded statue of Marduk on a palanquin with a red canopy and blue horned crown, carried by 8 priests
  - the king in a tall white cylindrical tiara, fringe-shawled robe and beard
  - elites in polos caps, then soldiers

  The crowds lining the streets are bearded men in ankle-length robes with shawls and women with headbands, in the brief's dyes. Guards man the battlements. A two-wheeled 6-spoke chariot with two horses (no saddles or stirrups) stands on the military road with patrolling guards. Nothing Greek, Persian or Roman appears.

## Shot list (60 s @ 24 fps)
| # | Name | Time | Lens | Move |
|---|------|------|------|------|
| 1 | aerial | 0–8 s | 24 mm | Push south at ~300 m over the palm groves and moat. Shows the double wall, blue gate and lion street, the Euphrates, and Etemenanki in haze. (Title card) |
| 2 | military_road | 8–18 s | 35 mm | Dolly west down the 7.2 m road between the walls (2 m/s), cranes from 3 m up to 17.5 m. Towers tick past, and the crane clears the merlons to reveal the palm groves and the blue gate. (Antipater quote) |
| 3 | lions | 18–28 s | 50 mm | Ground-level approach south along the lion street toward the dazzling gate. The procession comes toward camera, with lions and crowds at the frame edges. (Lions caption) |
| 4 | gate_reveal | 28–38 s | 28 mm | Low in the procession; tilts up from the paving to the merlons, with the 25 m main gate rising behind. (Nebuchadnezzar paraphrase) |
| 5 | glaze_macro | 38–46 s | 70→85 mm, f/2.8 | Push-in on a mušḫuššu head on the west tower, with raking light on the glazed relief and specular blue. (Glaze caption) |
| 6 | through_arch | 46–54 s | 35 mm | Pushes through both arched passages past the open cedar doors into the sunlit city street, with Etemenanki framed on axis 960 m south. |
| 7 | pullback | 54–60 s | 24 mm | Rising pull-back to ~250 m over the gate, palace and city toward the ziggurat in golden haze. (Herodotus quote / exaggeration caption) |

## Known weaknesses
- **Gate orientation:** the 20° skew (see above) is a lighting compromise. A strict reviewer may flag that the gate is not exactly north-facing.
- **Glaze reads lighter than `#1F4FA0`:** the glazed walls read lighter and more cyan in sunlit areas because of the clearcoat sky reflection. At 8 spp, the denoiser smears the big glossy walls in shots 3 and 6.
- **Relief animals are crude at macro distance:** they are smooth skin-modifier forms with no carved scales, mane locks or black outline lines, and the scale bump on the dragon is invisible at thumb resolution. The dragon is cut at the legs in the macro.
- **Gate plan is simplified:** the passages are straight barrel-vaulted cuts, without the real gate chambers, and the forward gate's flanking towers are plain blocks. The forecourt layout and the street walls' outer towers are conjectural.
- **Figures are generic:** they are toolkit figures with no fringes or jewellery. Musicians' instruments are rough props, and spears are held at the side rather than gripped. Onlookers are static baked instances, and crowds are fairly uniform lines.
- **Some animation is static:** the chariot horses do not move (they are parked). The Marduk statue is a generic gilded figure.
- **City detail is coarse:** houses are grid-placed boxes, and the Southern Palace is schematic. The Hanging Gardens are deliberately omitted. The outer wall is only a silhouette.
- **Build time:** ~80–100 s on this shared machine with load ~25, slightly above the 90 s target. The main costs are the ~60 rigged figures and 6k palm instances.
- **Toolkit:** I hit no toolkit bugs. Instances use negative X scale to mirror relief walking direction, which Cycles renders correctly.
