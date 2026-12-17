# 05 — Mausoleum at Halicarnassus: scene notes

Scene: `scenes/05_mausoleum.py`. It depicts c. 345 BCE, using Jeppesen's reconstruction as set out in `research/05_mausoleum.md`.

## Key decisions
- **Coordinates.** The origin is the Mausoleum centre at precinct-pavement level. +Y is north. Sea level is at z = −25 m, so the tomb stands about 25 m above the harbour, about 290 m inland from the shore, on the theatre-shaped slope.
- **Monument stack** (z in metres):
  - **Foundation and crepis:** 38.4 × 32.5 m tuff euthynteria with 3 marble steps.
  - **Podium:** three courses with statue ledges at 3.2 / 9.0 / 14.8 m. Each setback is 0.95 m, and every course has a very slight taper.
    - Lower ledge: life-size hunt with riders on horses, hunters and a boar.
    - Middle ledge: heroic (2.4 m) battle of Greeks against Persians/Carians.
    - Top ledge: colossal (2.75–3.2 m) dynasts (2.6–2.95 m on ledge 3) in chiton plus mantle, in 4 quiet stances (hand at the breast, arms lowered, sceptre, veiled woman), all in contrapposto, with varied heights and rotations.
  - **Statue finish:** plain marble faces and flesh; drapery is veined marble with a faint (20 %) wash of ochre, madder red, blue or green and a thin painted hem border; hair faintly tinted. Carved vertical folds run down the long garments.
  - **Friezes:**
    - Centauromachy: on the base course at z 1.35–2.25.
    - Amazonomachy: at the podium crown at z 18.2–19.1, directly under the pteron, on a deep Egyptian-blue ground. The figures are rounded solids standing 2–12 cm proud of the ground, in an even 2.4 m rhythm of groups: duels, mounted Amazons, fallen warriors.
    - Chariot frieze: at the top of the cella wall.
  - **Pteron:** 36 Ionic columns at 9 × 11, with 3.0 m axial spacing. Each column is 10.7 m tall with 24 flutes, a square plinth with Asiatic base, volutes, gilt volute eyes and an abacus. Above them: an architrave of 3 fasciae, dentils, cornice, and a red sima with lion-head spouts. The pteron ceiling is painted blue. A solid cella stands inside, and one ~3 m portrait statue on a pedestal fills each of the 36 intercolumniations.
  - **Roof:** a 24-step pyramid (`rect_pyramid` with steps = 24, 0.29 m risers, about 7 m in all). Crouching lions line the roof-base terrace, alternately facing along the edge with their heads turned outward.
  - **Quadriga:**
    - Built on a 7.6 × 7.3 m plinth. Group top is about 45 m.
    - Four horses at 1.5× life size, built with `W.skeleton_statue`, standing abreast; one horse lifts a foreleg. Bronze bridles (r2; see r3 for the leg anatomy).
    - The chariot has bronze spoked wheels and bronze reins.
    - Two figures stand in the chariot. The coordinator asked for "Mausolus and Artemisia per tradition". The brief warns that this identification is disproven, so they are modelled as a generic charioteer and a draped woman, and the notes and captions should present the names only as tradition.
    - The group faces ESE, toward the propylon and the harbour. This keeps the four horses legible as a staggered row in the backlit shot 6.
- **Precinct:** 242 × 105 m paved terrace. The green-tuff wall follows the terrain and acts as a retaining wall on the downhill (south) side. The east propylon has Ionic porches, a pediment and a 13-step stair down to a forecourt on the avenue. A small altar stands west of the tomb.
- **City (Vitruvius):**
  - The crescent harbour opens south, with moles at the mouth. Quays line the shore and the agora with its stoa sits by the harbour.
  - The E–W praecinctio avenue runs just below the precinct.
  - About 3,600 courtyard and two-storey houses (tiled hip roofs, a few flat roofs) with doors and windows sit on a Hippodamian grid.
  - The temple of Ares is on the hill to the north.
  - The palace is on the Zephyrion promontory to the SE, about 0.8 km away, with the "secret" harbour east of it. Salmakis spring and the Aphrodite temple are on the western horn.
  - Kos is a long mountainous island 15–25 km to the S–SW.
- **Flora:** olive (city gardens and terraced groves), Italian cypress (including rows inside the precinct), stone pine (umbrella form), Turkish pine, fig, pomegranate in house gardens, tamarisk and oleander on the shore, oleander at the Salmakis spring, dense maquis on dry golden hills, and dry grass/herb tufts on the verges. No palms, agave or citrus.
- **People:** Carians and Greeks in chiton and himation using the brief's dye palette. There are veiled women, mourners in dark garments near the west altar, and Persian-influenced dress (sleeved kandys-like robe, soft cap, purple and woad). Walkers move through the precinct and along the avenue, with static crowds in the agora, on the stair and in the court. Gulls fly over the harbour and swallows around the tomb.
- **Light:** sun at 22° elevation, azimuth 260°, 4500 K, shared by sky and sun lamp. Each shot's `setup()` re-applies the light and sets a per-shot exposure: shot 3 −1.0 (into the sun) and shot 6 −0.9 (silhouette).
  - Shot 7 is a deliberate **time-compressed epilogue at sunset**: sun at 2.5° elevation, azimuth 266°, 2900 K, warm haze. The real September sunset azimuth is about 276°. The value was nudged so the sun, the sea horizon and the tomb share the frame.
- **Build performance.** Build is about 25–30 s. Statues, people and joined templates are created before the thousands of instances, because every `bake_person`/`join` evaluates the depsgraph. City and flora sampling is vectorised with numpy. Peak memory is about 2.6 GB.

## Shot list (60 s, r4)
Names and times are unchanged since r3. Motion and crop figures come from `lib/motion_check.py`. `SUBJECTS` lists the whole tomb (euthynteria to the quadriga) for shots 2, 3, 5 and 7, and the four horses plus the chariot for shot 6. No shot is flagged STATIC or CROP.

| # | Name | Time | Lens | Description |
|---|---|---|---|---|
| 1 | harbour | 0–8 s | 50 mm | Aerial from the SSW over the harbour, pushing in toward the theatre-shaped city: camera (−420,−1450,150) → (−175,−580,72), target rising to (0,0,80), so the end frame has a thin sky band over the ridge. A gull flock crosses close to the camera. Fog 5000 m, maxf 0.65. Motion 22 %. |
| 2 | avenue | 8–17 s | 30 mm | Street level on the praecinctio avenue east of the precinct, looking west (az 279° → 284°). The camera trucks 8 m sideways, (190,−62) → (189,−70), rising from 1.7 to 2.6 m above the ground. Walkers are 8–16 m ahead, a goat herd with a herder is on the verge at left, and the tomb rises over the precinct wall on the right third. Exposure −0.35 and fog 9000 m / maxf 0.5. Motion 7 %, pan 5°. |
| 3 | propylon | 17–25 s | 24 → 20 mm, shift_y 0.16 | Starts outside the propylon at (PRE_X1+9, PROP_Y) with the tomb framed in the doorway, moves through into the court and ends at (60,−46,1.7). A rising-front lens (shift_y 0.16) replaces the tilt-up, with the camera nearly level, so the end frame holds the whole tomb, crepis to quadriga. Exposure −1.0. Motion 30 %, pan 28°. |
| 4 | frieze | 25–36 s | 85→60 mm, f/5.6 | Camera unchanged (render cost: 80 % samples, one diffuse/glossy bounce): the Amazonomachy in the lower half, a dolly east, then a crane up (camera z 17.6 → 20.0) to the portrait statues between the columns. |
| 5 | orbit | 36–43 s | 24 mm | Orbit S→E at 95 m radius, camera z 15–17, target z 20. The whole tomb stays in frame throughout. The move ends 15° further round than in r3 (at 32.8°), so the east face turns toward shade. Swallows circle the tomb. Exposure −0.3. |
| 6 | quadriga | 43–52 s | 50→70 mm | Rise on the line of the sun, camera 2 m higher than r3 (z 32 → 37.5), so the hooves clear the plinth edge. End target z 43. A soft area fill (QuadFill, 2.5 kW, shot 6 only, invisible to camera) lifts the backlit horses. Exposure −2.3. |
| 7 | sunset | 52–60 s | 28 mm | Unchanged: an epilogue at sunset, a crane down and in from the WSW hillside, (−170,−148,62) → (−86,−76,10). The whole tomb sits left of centre and the quadriga stands against the dusk sky. |

## r2 changes
- **Quadriga** (director's decision):
  - Four horses stand abreast at QY = ±0.85 / ±2.5 m with small head and foreleg variations. Nothing rears.
  - The gilt collars are gone. The bridle (noseband and browband rings), reins and pole are bronze.
  - Longer horse heads (new muzzle joint). The plinth is enlarged to 8.2 × 8.0 m.
  - The chariot figures moved forward 0.2 m, at scale 1.55.
- **Friezes:**
  - All three friezes (Amazonomachy, Centauromachy, chariot frieze) are now carved height-field relief fused into the ground. Each is one grid mesh per 5.4 m panel, with 2–3 variants instanced round the faces.
  - The primitives (`_ell`, `_rell`, `_cap`, `_folds`, `_blur1`) are copied from scene 04. The figure fields are new: lunging Greek with crested helmet, hoplon and cloak; Amazon with Phrygian cap, pelta and axe; fallen warrior; rearing horse with Amazon rider; centaur with rock; two-horse chariot.
  - Paint is a per-vertex colour attribute (Egyptian-blue ground, red cloaks and crests, brown hair, bronze weapons), anti-aliased and un-premultiplied. This avoids stair-stepped material edges and pale fringes. There is a 2 cm fillet blur and a one-cell silhouette blur.
- **Marble:** warmer and darker (#E4DCCD ashlar #E1D9CA, statues #E8E0D2), with scene-04 style grey veining, colour variation, fine bump, per-block tone and grime. SSS remains only on statues.
- **Statues:**
  - Poses use the elbows via `W._arm_pose`, with the active arm on the mantle-free side; greet is now arm.x −1.9.
  - Dynasts have long hair and sandals. Veiled women wear a head-shawl.
  - The mantle "board" (cloth2) was removed from the dynasts (restored in r3, see below).
  - Hair is painted brown on marble.
  - Greek helmets have a red Attic crest ridge, and spears are bronze.
- **People:**
  - Mourners wear dark chitons with head-shawls instead of wrapped himatia.
  - Garments now also include exomis, Persian tiara, petasos/pilos and sandals.
  - Static crowds use `set_pose` variants.
  - Walkers use `knee=True`.
- **Birds:** `W.flock` gulls near the shot-1 camera path, and swallows circling and flying past the tomb in shot 5. Built before the mass instancing.
- **Nature:**
  - No trees on roofs: house centres are recorded and flora within 10.5 m is rejected.
  - Olive groves are planted in rows along the contours (60 groves).
  - Maquis is about 10× denser: about 6,000 instances of 4 thicket templates, each 7–10 card-less `multistem` shrubs.
  - Tree kinds updated: `pine` (brutia), `stone_pine`, and `multistem` oleander with pink bloom.
  - The ground uses darker maquis patches at a finer scale.
- **History:** Mausolus's city wall, with square towers about 130 m apart, follows the ridge in an arc behind the town.
- **Light:**
  - Per-shot fog retuned for the sky-mix fog (dist 5000–8000, maxf 0.5–0.7).
  - Shot-1 sea is darker and calmer (#0E2A33, rough 0.03, waves 0.6).
  - Shot 6 is a true silhouette.
  - The sky sun-disc intensity is reset to 0.25 in every other shot.
- **Timing:** durations are now 8/9/8/11/7/9/8, and the closing shot is no longer a pull-back.
- **Fixes:** the portrait pedestals were half sunk into the stylobate, so the statues floated 0.22 m above them. Baked statues are now also re-grounded to z = 0.
- **Cost:**
  - Build takes about 35 s, with peak RSS 4.0 GB at final quality.
  - Shot 4, final quality, at 4 cores shared with 2–3 other renders (load 8–11): about 128 s wall per frame, which I estimate at about 55–65 s with the CPU to itself.
  - Shot 6, final quality: 26 s lightly loaded, 40–50 s loaded.

## r2b changes (shot 4 pass)
- **Amazonomachy rebuilt as full-bodied relief.**
  - The relief stands up to about 0.15–0.18 m proud on the 0.9 m band.
  - Figures are 0.8 m tall, so heads, crests and raised weapons reach the top border.
  - Each figure is driven by a joint pose (`POSES`: lunge, stride, recoil, falling, kneel, fallen).
  - Construction:
    - The trunk is broad and twisted toward the viewer, and the limbs are about 1.6× thicker than before.
    - Far limbs are carved lower than near limbs. The front figure of each group stands proud of the back one, so limbs and shields overlap.
    - Greek: nude with pectoral and iliac modelling, Attic helmet with crest, fluttering red chlamys, a big hoplon seen three-quarter, sword or spear.
    - Amazon: girt short chiton with cut V-groove folds, Phrygian cap or red-brown hair streaming back, crescent pelta, sagaris axe.
  - Groups (after BM 1014–1015):
    - Greek lunging at a recoiling Amazon, with shields clashing.
    - Amazon attacking a Greek who falls back.
    - Greek seizing a falling Amazon by the hair.
    - Mounted Amazon on a rearing horse over a fallen Greek.
    - Kneeling Amazon shielding herself from an overhead blow.
    - Greek striding over a fallen Amazon.
  - Group order is shuffled per panel and stretched to fill the panel.
  - There are 4 different 5.4 m panels. Instances are shuffled and every third one is mirrored.
  - Paint: a warm flesh tint at 55%, red-brown hair, red cloaks and crests, bronze weapons. Blue is only on the ground.
- **Portrait statues:** added a carved chin plus painted irises and lips (a brow ridge, cheekbones and painted brows were tried and dropped because they read as a mask). The ledge-3 colossi were reduced to 2.6–2.95 m so their heads stay below the frieze.

- **Shot 4 render cost.** The machine was never quiet: load average stayed at 8–11 on 4 cores the whole time. Final-quality wall time per frame, including the per-shot scene sync on the first frame:
  - start: about 170 s
  - middle: about 160 s
  - end: about 170–177 s

  The bounce limits were already 4 total and 2 diffuse, so the setting the coordinator suggested would not reduce them. Shot 4 now uses 1 diffuse and 1 glossy bounce and a 1.35× adaptive threshold instead. An unloaded per-frame time could not be measured.

## r2c changes (portrait statues and end of shot 4)
- **Faces:** the painted eyes, lips, carved chin and the rest of the face additions are removed, so faces are plain marble. Statue hair paint is faded to #A38B72.
- **Drapery:** dynast and charioteer drapery is now veined statue marble with a 20 % wash of the drape colour, plus a thin painted hem border at 75 %. There are no saturated full-robe colours.
- **Poses:** no raised or waving arms. The portrait types are `chest` (right hand holding the mantle edge at the breast), `down` (both arms lowered, weight on one leg), `veiled` (hand gathering the veil at the breast) and `scepter`.
- **Shot 4 end:** the crane stops at about 60 % of its former rise (camera z 20.0, target z 21.4) and the lens widens to 60 mm. The frieze sits in the lower third, with the statues as a rhythm between the columns.

## r3 changes
- **Quadriga horse legs rebuilt** (`horse_statue`):
  - Forelegs: forearm → knee (carpus, a visible bulge about 0.53 m above the ground at life size) → slim cannon → fetlock ball → sloping pastern → hoof. The knee bends forward only (pose 1 lifts one foreleg with the carpus flexed, hoof tucked back).
  - Hind legs: thigh → stifle (forward) → gaskin sloping back → hock (pointing backward, with a point-of-hock ball) → cannon raked slightly forward → fetlock → pastern → hoof. So the hock bends the opposite way to the knee, as in a real horse.
  - Cannons and pasterns are slimmer than the forearm and gaskin (radius 0.034–0.036 against 0.11/0.085 at life size), so the joints read in silhouette. Hooves are truncated cones joined to the leg mesh. A muzzle joint is added to the head.
- **Dynast statues:**
  - Mantles are back (`cloth2`), in the faded drapery marble, on all dynasts except the veiled woman (whose veil is her mantle).
  - Contrapposto: the left (weight) leg is straight under the body, the right (free) leg is set forward with a bent knee (0.3 rad). After baking, `contrapposto()` shifts the pelvis over the weight leg, tilts the hip and shoulder lines in opposite directions and turns the head 10°.
  - Chest pose re-angled so the hand rests on the breast rather than flaring out.
  - Spears (greek/persian/hunter) are vertical tubes through the hand, not floating.
  - The charioteer wears long hair with a fillet and is raised 0.15 m to stand on the chariot floor.
- **Shots:** shot 2 replaced (crane among roofs → street-level avenue, see shot list), shot 7 re-framed to end on the tomb plus quadriga against the sky, shot 3 end re-aimed, shots 5 and 6 targets adjusted. Durations unchanged (8/9/8/11/7/9/8 = 60 s). Every animated element (walkers, flocks) is keyed in shot-local frames.
- **People:** mourners in dark chitons with dark mantles, head-shawls on about half of the women. Ten extra walkers on the avenue in front of the shot-2 camera.
- **Nature:**
  - Far trees (city and hill samples, olive groves) use card-less templates with a full crown core, so olives and pines read as evergreen at distance instead of twig skeletons. Hill tree count 2500 → 3200, city trees 1500 → 2200.
  - Gardens: about 260 clusters of 3–6 fig, pomegranate (red fruit) and olive trees in the gaps between houses.
  - Harbour edge: about 700 tamarisk and oleander along the shore, 3–15 m inland.
  - Ground: a dark maquis mask (#4A4F32, roughly half coverage in patches of tens of metres, from one fractal noise) fades in on the ground above z 15–35 m, mixed over the ground ramp before the slope-rock blend.
  - The stone pine that blocked the shot-2 camera on the avenue was moved off the axis; the stone pines just outside the precinct use the card-less template.
  - Ground cover: 1,400 dry-grass/halfa/herb tufts on the avenue verges and 900 on the open hillside below the shot-7 camera (`scatter_herbs`).
  - Livestock is still missing: the toolkit has no sheep or goat.
- **Cost (r3):** build about 60 s, which includes the extra tree templates and the herbs. Peak RSS is 3.1 GB for a full preview still pass and 2.8 GB for a final-quality shot-4 frame. One final-quality frame of shot 4 (end) took 56 s at load average 5–6 on 4 cores.

## r4 changes
- **Framing:**
  - Shot 3: the end key is at (60,−46,1.7) rather than the reviewer's (60,−70,1.7). (60,−70) lies outside the precinct's south retaining wall, so the camera path would pass through the wall. Instead the end lens widens to 20 mm and a shift_y of 0.16 is used. The start camera moves to PRE_X1+9 and aims at the tomb through the doorway.
  - Shot 5: the reviewer's 75 m radius with target z 26 still cropped the tomb by about 30 % (motion_check bbox). The orbit is now 95 m at 24 mm with target z 20.
  - Shot 6: the end target is z 43 instead of 44 to keep the horses whole after the 2 m camera rise.
  - Shot 1: the end target is z 80, not the reviewer's 120, because 120 pushed the tomb against the bottom edge.
  - Every shot is checked with `motion_check` and `SUBJECTS`.
- **Quadriga horses:**
  - A jowl ellipsoid (0.17 × 0.09 × 0.13) sits at the cheek and a withers bump (0.3 × 0.15 × 0.2) at (0.28,0,1.55), joined to each horse.
  - Neck-mid and poll radii are reduced to 0.15 and 0.10, so the throat reads narrower than the jaw. The skin chain cannot pinch at a point off the chain, so there is no separate throat pinch at (0.86,0,1.74).
- **Statues:**
  - Dynast forearms are scaled ×1.6 in thickness.
  - Non-veiled dynasts have a himation roll from the left shoulder across the front to the right hip, over the hand at the breast, with 5 soft folds of uneven length below it, all in the faded mantle marble.
  - Non-veiled female dynasts wear a sakkos (hair bag) at the back of the head in place of the fillet.
  - The curved mantle hem and solidify the structure reviewer asked for are not done.
- **People:**
  - Persian visitors wear a local soft kyrbasia (#8A7458 / #6A5446) instead of the toolkit's tall tiara. It has a low crown 0.14·s above the head band, the top flopping 30° forward, cheek flaps to the jaw and a neck flap.
  - About 2/3 of the crowd dye list is now undyed or earth-toned (6 of 9 entries). Saffron is muted to #BE9A56.
  - Walkers use arm_deg 17.
- **Fauna:** `W.make_flock` puts 12 goats (mostly black) and 4 fat-tailed sheep with a herder on the avenue verge in shot 2.
- **Nature:**
  - City and hill scatters use the toolkit's `far_lod` templates (olive, brutia pine, stone pine, tamarisk), scaled with `lod_crown_scale(R, 1000 m, 35 mm)`.
  - Far cypresses are dark (#2F3A24) far_lod flames at least 0.8 m in radius.
  - Fig and pomegranate use `crown='lobed'`, and the fig also has lobed leaf cards.
  - The stone pines just outside the precinct use `tuft_scale=1.7`.
  - Inside the town (shore to z 15–35) the ground is trampled earth (#A08A68), with about 20–25 % small dry-herb patches (#7A7350).
  - The avenue olives within the shot-2 camera path, and one precinct cypress at the shot-5 orbit end, were removed.
- **Light:** shot 2 is at −0.35 EV with lighter fog (mean 180–185 → 162). The shot-6 fill is described above.
- **Cost (r4, 4 cores shared with other builders, load 5–10):**
  - Build: 140–155 s (r3: about 60 s at lower load).
  - Peak RSS: 3.5 GB for a full preview pass, 3.3–3.4 GB for final-quality frames.
  - Shot 4 final, after cutting shot-4 samples to 80 % (in `light(frieze=True)`): 148 s for the first frame (including the scene sync) and 136 s for the next, at load 5.6–6.7.
  - The r3 measurement was 56 s at load 5–6, so shot 4 is now roughly 2× more expensive. An A/B with the Vegetation collection hidden moved the time by only about 10–15 %, so the cause was not isolated.
  - Shot 2 final: 132 s, including the sync, at load about 8.

## Known weaknesses
- The statues are articulated toolkit figures, not sculpted. Faces are minimal (a nose wedge), hair is a painted cap, and a mantle reads as a slab from some angles. They hold up at mid distance and read as stiff in the 85 mm close-up.
- The frieze figures are carved height fields with simplified anatomy: mannequin-like limbs, profile heads and few drapery folds. They read well at 25–50 m, but the 85 mm shot shows the repeating group rhythm.
- The horses are Skin-modifier forms. They have proper legs, necks, heads and a mane crest, but no musculature, and are best seen in silhouette.
- At 1–2 km the terrain reads as uniform dry slopes. The maquis and olive groves are too small to show texture, and there is no field terracing.
- Houses are box primitives with hip roofs, doors and windows. There are no courtyards with interiors, and no streets paved separately. The city wall is a simple curtain with towers and no gates.
- The water is a flat plane with animated bump ripples, so it has no shallows colour and no wakes behind moving ships.
- The theatre is omitted, as the brief allows. Kos is a smooth elongated island shape.
- Toolkit: no bugs needed workarounds. `make_person` gives no control over drapery fold depth, so carved folds are added as extra tubes in the scene file.
