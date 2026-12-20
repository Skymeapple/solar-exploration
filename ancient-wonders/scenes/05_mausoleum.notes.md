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

## Shot list (60 s, r6)
Names and times are unchanged since r3 (8/9/8/11/7/9/8 s), so `out/shots/05.json` was not re-dumped. Motion and crop figures come from `lib/motion_check.py` (r6 run). `SUBJECTS` lists the whole tomb (euthynteria to the quadriga) for shots 2, 3 and 5, the four horses plus the chariot for shot 6, and (r6) the pyramid roof, plinth, horses and chariot for shot 7, which now ends on the top of the monument. No shot is flagged STATIC, CROP or HEAD.

| # | Name | Time | Lens | Description |
|---|---|---|---|---|
| 1 | harbour | 0–8 s | 50 mm | Aerial from the SSW over the harbour, pushing in toward the theatre-shaped city: camera (−420,−1450,150) → (−175,−580,72). The target starts at z 140 and eases to (0,0,80), so the ridge and a sky band are in frame from the first frame. A gull flock crosses close to the camera. r6: fog 12000 m / maxf 0.5 (was 5000 / 0.65) and exposure −0.3. move 17 %. |
| 2 | avenue | 8–17 s | 38 mm | r6: street level on the avenue east of the precinct, (209,−61) → (199,−64), 1.7 m above the ground, aim az 281° → 288°. The precinct's south wall is a receding diagonal on the left of the tomb, and the propylon porch stands to its right; the tomb is the largest object in frame. A man in chiton and himation and a woman in a sleeved dress, mantle and head-mantle walk WSW 4–6 m ahead; six avenue walkers are 12–22 m ahead; the goat herd with its herder is on the avenue 15–24 m ahead (left). Exposure −0.35, fog 9000 m / maxf 0.5. move 12.6 %, subj 10.1 %. |
| 3 | propylon | 17–25 s | 24 → 20 mm, shift_y 0.18 | Starts outside the propylon at (PRE_X1+9, PROP_Y) with the tomb framed in the doorway, moves through into the court and ends at (62,−47.5,1.7). A rising-front lens (shift_y 0.18) keeps the camera nearly level and leaves headroom over the quadriga. Exposure −1.0. move 30 %, pan 28°. |
| 4 | frieze | 25–36 s | 85 → 74 → 60 mm, f/5.6 | 80 % samples, one diffuse/glossy bounce. The Amazonomachy in the lower half, a dolly east, then a crane up (camera z 17.6 → 20.0) to the portrait statues between the columns. r6: the middle key is 74 mm with the aim 0.35 m higher, so the nearest statue's head is no longer cut by the top of frame at 5.5 s. |
| 5 | orbit | 36–43 s | 24 mm | Orbit SSE → SW (−55° → −125°) at 95 m radius, camera z 15–17. r6: the target is 19 m to the camera's right of the tomb axis (`_orb_t`, `OR_OFF`), so the tomb rides the left third and the city opens on the right. Swallows circle the tomb. Exposure −0.3. move 92 %, pan 70°. |
| 6 | quadriga | 43–52 s | 50→70 mm | A rise on the line of the sun, camera z 32 → 37.5, end target z 43. A soft area fill (QuadFill, 2.5 kW, shot 6 only, invisible to camera) lifts the backlit horses. Exposure −2.3, sky_bg 0.06. The group is turned −1.0 rad so this camera sees the team in three-quarter view. r6: re-proportioned horses (see below). |
| 7 | sunset | 52–60 s | 28 → 42 mm | r6: a rising push-in, not a lateral truck (04 ends on a lateral golden-hour move). The camera climbs from 9 m above the WSW slope, (−128,−76), to (−50,−31,18), closing from ~150 m to ~59 m and tilting up from the tomb's middle (z 21) to z 41, so the frame ends on the pteron, the pyramid and the sunlit quadriga against the eastern dusk sky. move 32.6 %, subj 13.4 %, scale 3.95. |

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

## Round-5 changes (r4 reviews)
Verification stills are in `/tmp/claude-0/s/435046331946/scratchpad/r5_05/` (`final/` is the full 3-stills-per-shot preview pass). Test renders are kept alongside them.

**Cinema**
- **Shot 2 [major].** The shot is rebuilt as a street-level truck with real foreground. The camera is on the south verge at 1.7 m and moves 12 m west, looking NW. The goat herd was moved to (168,−79), so its nearest animals are 3–6 m from the lens. A second, smaller herd was added at (146,−72). Two new walkers (`AveCross0/1`) cross the lower frame 4–6 m away and leave it on the left.
  - **Retaining wall.** The tomb is now on the left third. The wall reads as a long, low band at mid-distance instead of a block filling the centre to bottom right. The reviewer's path, (190,−62) → (178,−62), runs straight down into the 4.6 m deep forecourt at the foot of the east stair (hz −4.1 at x 178). That pit made the camera sink below the herd, which then appeared to float (test `s2a`).
  - **What the move actually is.** The path runs about 28° off the line of sight to the tomb, so it is a crab-dolly, not a pure lateral truck. The tomb itself moves only 5.6 % (motion_check subj), and the travel the viewer reads comes from the herd and the walkers.
- **Shot 1 [minor].** The start target is at z 140, easing to 80, so a sky band shows from frame 1.
- **Shot 7 / closing [minor + cross-cutting].** The close is no longer a crane-down. It is now a lateral truck at 11–14 m with the aim fixed, and the tomb ends on the left third (34 % at frame 177).
- **Shot 3.** motion_check flagged HEAD at the last frame. The end camera moved 2.5 m back and the shift went from 0.16 to 0.18, which cleared the flag.
- **Opening.** A harbour-quay opening (tomb seen over masts, 50–85 mm, camera on the water at (−24…−40, −412)) was built and rendered as a test (`s1q`, `s1r`, `s1s`, `s1t`) and rejected, for three reasons:
  - From the water the hillside behind the tomb rises to the top of the frame, so the tomb never stands against the sky. It reads as one more white building in a wall of houses.
  - Merchantmen moored with `sail=False` have no mast in the toolkit. Scene-built furled rigs read as sticks at 30–60 m.
  - The establishing view of the theatre-shaped city and the harbour would be lost.

  The aerial opening is kept, with the sky-band fix above.

**Structure**
- **Quadriga horses [major]** (`horse_statue`):
  - Masses added:
    - shoulder / upper-arm ellipsoids (0.30, 0.13, 0.17) at (0.42, ±0.19, 1.10), rotated −25° about Y;
    - sloping scapula masses (0.13, 0.12, 0.30) at (0.38, ±0.17, 1.33), rotated −29°;
    - hindquarter ellipsoids (0.34, 0.16, 0.30) at (−0.55, ±0.12, 1.05).
  - Legs: the forearm root is r 0.14, tapering to 0.08 at the knee. The second thigh is r 0.17 to the stifle, and the gaskin is r 0.11.
  - Neck and head: the neck-mid joint is at (0.82, 0, 1.78) and the poll at (1.0, 0, 1.98). The head runs through (1.1, 1.9) and (1.24, 1.74) to the muzzle at (1.36, 1.6), so it is carried at about 45°. Neck radii are thicker (0.30 / 0.19).
  - The reviewer's shoulder ellipsoid at y ±0.15 sat inside the barrel (barrel half-width at z 1.1 is about 0.29), so it was moved out to ±0.19.
  - The joined horse gets one voxel remesh (0.022·scale) and a smoothing pass, applied, so the masses fuse into one skin instead of reading as lumps (test `horse_ab.jpg`).
  - The team stands truly abreast: equal x, about 0.55 m between barrels, and only ±1.3° fan.
  - The group is rotated −1.0 rad (was −0.62) so the shot-6 camera on the sun line sees the horses in three-quarter view, not head-on, as the cross-cutting "profile-read check" asks. Bridle rings and reins were moved to the new heads.
  - Comparison: `h6cmp.jpg` (r4 above, r5 head-on below) and `b6b_crop.png` (final three-quarter view).
- **Mantle hem [minor].** Before baking, the dynasts' `_mantle` mesh gets a curved hem (dips 0.045·s at the front centre, ±0.03·s swags) and its solidify goes to 0.025·s with a rim. The sling folds now run diagonally (see People).

**People**
- **Dynast folds [major].** Every carved fold (9 on the long garment, 5 below the himation roll) is now a 7-point tube:
  - its radius swells and thins between 0.6× and 1.4× along its length;
  - it has a 0.02·s sideways S-wobble;
  - it is sunk half its radius into the cloth;
  - it has a thin companion ridge beside it, so a shadow groove runs along the fold.

  A real negative-displacement strip is not possible on separate tube objects, so the companion ridge stands in for the groove. The himation roll is subdivided with a ±25 % swell. Where it crosses the hand at the breast (`chest`, `scepter` poses) it passes through the hand position at 1.5× radius, so the hand is half buried.
- **Faces (root cause found).** The toolkit's hair dome (`dome()`, r 0.098·s round (0, 0.014, 1.632)·s) is larger than the head on every side. Its front surface coincides with the face at z 1.58·s, so the eyes and forehead of every marble figure were inside the hair cap. That is why the r4 faces read as blank, painted discs. The scene now cuts the hair away in front of the face below a hairline at z 1.665·s (`_carve_face`) on dynasts and charioteers.
  - This affects every `make_person` figure in all films. It is reported here for the coordinator, since lib/ is not mine.
- **Veiled woman [minor].** With the face carved free she has a white face under the veil, the toolkit nose and a scene brow ridge. The 0.01·s shadow recess under the veil edge was not modelled.

**History**
- **Mausolus portrait type [minor].** Every `dynast_m` gets (`_mausolus_head`):
  - a full short beard (cheek and jaw masses round the toolkit chin beard, plus a moustache);
  - a heavy brow ridge;
  - hair swept back: a roll over the forehead and a fuller mass falling to the nape.

  Hair and beard use the painted hair tint. The women are unchanged apart from the face carve and brow. See `c4crop.png`, the shot-4 middle frame.

**Light**
- **Shot 5 [minor].** The orbit is reversed (SSE → SW) instead of ending 20–25° earlier. Ending earlier on the old path (tested at +10° and −16°, `b5`, `b5b`) still looks into the sun: at −16° the south face measured 133 and the east face 109 against a sky of 242.
  - On the reversed path the end frame (`c5b/0155.png`) measures 182 on the lit west face and 156 on the south face, against a sky of 185 and paving of 152, with no clipped pixels. The hero is now the brightest large object.
- **Shot 6 sun disc.** With the toolkit's aureole compensation, the radial profile round the sun at frame 18 falls smoothly: 248 / 241 / 232 / 227 / 216 at r = 0 / 8 / 16 / 30 / 60 px. In r4 it was 254 / 221 / 202 / 196 / 189. No scene change was needed.

**Nature**
- **Mid-distance trees [major].** Inside `NEAR_R` = 450 m of the tomb, the city scatter, groves and hill scatter use full card templates instead of `far_lod` crowns:
  - a new `OliveMid` (lobed crown, `card_density` 1.0);
  - the full fig, cypress, brutia and stone pines;
  - card-leaf maquis patches (`MaquisNear`). These replace the smooth grey-green boulders by the avenue.

  Every `far_lod` template crown gets a two-octave noise displacement of 0.3·R along its normals (`_rough_far_crown`), so no crown is a clean ellipsoid.
- **Hill trees [minor].** The hill scatter is clumped: sample points are jittered by a 25 m Gaussian, and 30 % of them become clumps of 2–4 trees within about 3.5 m.
- **Town ground [minor].** The trampled-earth tint (#A08A68, now 75 %) and the dry-herb patches follow the city polygon (R < 1300–1450 m round the harbour centre, y × 1.1, the same rule as the houses) instead of a z 15–35 band, so the open ground in the upper town is no longer bright sand.

**Cost (r5).**
- Build: about 118–120 s.
- Preview stills pass (21 frames): 526 s in total.
- Shot 4 final quality, last frame (0264, the heaviest framing): 53.2 s including the per-shot scene sync, at load average 3.3–4.0 on the shared 4 cores. Peak RSS was 3.45 GB.
- The full-card trees inside 450 m and the remeshed horses did not measurably change the build or the shot-4 cost.
- The shot-2 walkers' speed was tuned after the full motion_check run. That changes only the foreground, not the declared subject.

**motion_check (r5)**

| # | shot | move % | pan | zoom | subj % | scale | flags |
|---|---|---|---|---|---|---|---|
| 1 | harbour | 16.2 | 1.4 | 1.00 | – | – | |
| 2 | avenue | 7.4 | 5.0 | 1.00 | 5.6 | 1.07 | crop 0/0/0 |
| 3 | propylon | 29.7 | 28.0 | 0.83 | 2.7 | 1.87 | crop 0/0/0 (HEAD cleared) |
| 4 | frieze | 35.6 | 9.7 | 0.71 | – | – | |
| 5 | orbit | 91.0 | 69.9 | 1.00 | 0.9 | 1.01 | crop 0/0/0 (reversed SSE → SW path) |
| 6 | quadriga | 9.2 | 17.8 | 1.40 | 1.3 | 2.27 | crop 0/0/0 |
| 7 | sunset | 11.3 | 1.5 | 1.00 | 22.5 | 1.04 | crop 0/0/0 |

**Not done**
- A true shadow-groove displacement beside the folds. A companion ridge is used instead.
- The veil-edge shadow recess.
- The quay opening (tested and rejected, see Cinema).
- The tomb in shot 2 moves only 5.6 % of the frame width. A 12 m truck at 190 m cannot move it more, so the foreground carries the motion.

## Round-6 changes (r5 reviews)
Verification stills are in `/tmp/claude-0/s/435046331946/scratchpad/r6_05/`: `verify/` + `verify_sheet.jpg` are the current scene with the committed PASS 6 lib, all 21 stills (assembled from `final2/` shot 4, `final3/` shots 2 and 7, `final4/` shots 1, 3, 5 and 6); `final/` is an earlier full pass, plus the close-up test renders `head_before.png`, `head_e.png`, `head_e_crop.png`, `body_final.png` (dynast heads and bodies from `headtest.py`), `horse_r5.png` / `horse_r6b.png` (side view, old vs new horse) and `h6cmp_r6.png` (shot 6 end, r5 above / r6 below, 3x crop).

**History / People: dynast faces (the "blindfold") [major]**
- Root cause, measured by ray-casting the toolkit head (`probe.py`): the face surface is at y −0.07·s at eye level, but the toolkit chin beard is a ball whose front is at y −0.093·s (2.3 cm proud of the lips), the r5 cheek masses stood 6 cm proud of the cheeks, and the r5 brow sat on the eye line. Only a white strip at the eyes stayed visible between the tan beard and the hair.
- New `_Face` helper ray-casts `<name>_torso`, so every add-on sits on the face:
  - `_beard_shell`: the toolkit beard object is deleted; the head surface itself is copied where a Mausolus beard grows (chin and jaw below z 1.532·s, cheeks only outside |x| 0.03–0.055·s up to z 1.58·s, never the neck or trapezius) and pushed out 7–13 mm with a curl ripple, solidified 8 mm. A thin moustache follows the upper lip; a small marble lower-lip swell gives a mouth line.
  - `_eyes_brow` (dynasts, charioteers, women): a brow ridge in the statue marble, three flattened ellipsoids per side following the forehead at z 1.63–1.64·s and sunk 60 %, and two lidded marble eyeballs with a painted dark iris (#3A281C, r 0.0054·s; painted eyes on marble are historical).
  - `_carve_face` now removes the toolkit hair dome's front walls at every x below z 1.70·s (in r5 they stood 2 cm off the cheeks like a hood) and the long locks below z 1.48·s (they lay on the shoulders like a scarf). `_hair_roll` closes the top with a roll arched from temple to temple; the Mausolus nape mass is smaller.
  - Hair and beard paint is red-brown #6E4A32 (was tan #A38B72).
  - The charioteer's gold fillet floated 3.7 cm in front of the brow at z 1.64·s; it is lifted 0.036·s onto the hair and drawn in.
- Check: 4x crop of shot 4 frame 132 (`f2_s4crop.png`, and `head_e_crop.png` close up): white faces with eyes, nose and a mouth line above a dark jaw-line beard; no band. At preview resolution (960 px) the eyes are 1 px dots; at final 1920 px they are 2–3 px.
- Shot 4 head crop: the middle key is now 74 mm (was 85) with the aim 0.35 m higher, so at frame 132 the nearest statue's head sits ~20 px below the top of frame (it was cut).

**Cinema**
- **Shot 2 [major].** The reviewer's 10° swing alone (285/290, tested: `p1/shot02`) left the wall as a slab from x 0.37 to 0.97. Six camera positions were tested (`ct2_sheet.png`). The chosen path is on the avenue 30 m further east, (209,−61) → (199,−64), at 38 mm, aim 281° → 288°: the precinct's south wall is now a receding diagonal left of the tomb, the propylon porch stands to its right, and the tomb is the dominant object. The blank house that remained at the right edge of frame 18 was turned out with a further 2° at the start. The tomb moves 10.1 % of the frame (subj).
- **Closing [cross-cutting].** Shot 7 is now a rising push-in (camera z 1 → 18 above the slope while closing from ~150 m to ~59 m, 28 → 42 mm, aim z 21 → 41), ending on the pteron top, the pyramid and the sunlit quadriga against the eastern dusk sky. 04 keeps its lateral golden-hour truck.
- **Shot 5 [minor].** The orbit target is 19 m to the camera's right of the tomb axis (`_orb_t`): the tomb is on the left third at the start and end frames; at the middle frame it is at ~0.42 (the reviewer's 6 m moved it only 4 %).
- **Opening** (cross-cutting, 85 mm hold then pull-out): not done, see below.

**Structure**
- **Quadriga horses [major]**, the reviewer's values: barrel spine level at z 1.30 (belly and chest underside ~0.93–0.95), neck radii 0.26/0.16 with the mid joint at (0.88, 1.74), head poll → muzzle 0.65 m (muzzle at (1.46, 1.52), cheek r 0.15, jowl turned −40°), cone ears (r 0.04 → 0.012, 0.14 long), carpal (0.07) and fetlock (0.06–0.065) knobs added as masses fused by the remesh, cannon r 0.042, flared hooves r 0.085 → 0.07, h 0.09. The reviewer's tail (to (−1.15, 0.75)) stuck out like a dog's tail in the side test (`horse_r6a.png`), so it hangs closer: (−0.94, 1.34) → (−1.09, 0.72), r 0.09 → 0.035. Bridle noseband and rein ends moved onto the longer head.
- **Frieze tiling [minor].** The Amazonomachy uses 7 variants of 3.6 m panels (was 4 of 5.4 m) dealt from a shuffled deck that never repeats a panel next to itself (r5's `(7k + k//3) % n` put variant 2 twice in a row), mirrored at random. No per-slot jitter: the panels must join.

**Nature**
- **Goats [major]**: moved back. The near herd is on the avenue at (186,−57), 15–24 m from the lens over the shot (the r4 distance at which they read well); the second herd is at (138,−67).
- **City ground [minor]**: the town tint is stronger (90 %, was 75 %) and darker (#97825F), and the herb patches are wider (~25 %) and dry-grass coloured (#8E8650). The verge and the open upper town are visibly earthier in shots 1 and 2; the ground's sand ripples (toolkit bump) remain.
- **Stone pines (cross-cutting 4)**: toolkit item, not changed in PASS 6; nothing to do in the scene.

**People**
- **Shot 2 walkers [major]**: the man wears a chiton with a cloth2 himation (the PASS 6 draped mantle with the end over the left shoulder); the woman wears a sleeved long dress (forearms covered) with a mantle. The toolkit `head_shawl` is a bell with a hard cut at the shoulders and still read as a hooded tube at 5 m (`f_s2b.png`), so she goes bareheaded. The six nearest avenue walkers now all walk west and keep 1.5–4 m north of the camera line: in one test a walker coming the other way crossed 2 m in front of the lens as a cut-off blue hood (`f_s2b.png`, frame 108).
- **Contrapposto [minor]**: the dynasts already have the scene's contrapposto (weight leg plumb, free knee bent, hip tilt via `contrapposto()`). The PASS 6 automatic 'rest' stance is cancelled for them because the scene poses their legs.

**PASS 6 lib check.** The dynasts' cloth2 now builds the toolkit himation with its `_mantle_end` over the left shoulder; the scene's rolled sling also starts on the left shoulder, so the two agree. The scene fold tubes sit on top of the toolkit ridges, and `_curve_mantle_hem` adds its dip to the toolkit hem. `body_final.png` (all five statue types with the committed lib) shows no interpenetration or doubled edges, so no `tk_drape` skip was needed.

**Light**
- **Shot 1 [minor]**: fog 12000 m / maxf 0.5 and exposure −0.3 (the review asked for far0 x1.6 and −0.2 EV). Luma (mean / p5 / p95) at frames 16 / 96 / 177: 148/95/202, 146/86/201, 141/73/198 (r5: 161–173 with p5 108–138). No crushed or clipped pixels. The p5 ~70 target is reached only at the end of the shot; the rest is left to the grade (see the report).

**motion_check (r6)**

| # | shot | move % | pan | zoom | subj % | scale | flags |
|---|---|---|---|---|---|---|---|
| 1 | harbour | 17.1 | 1.4 | 1.00 | – | – | |
| 2 | avenue | 12.6 | 7.0 | 1.00 | 10.1 | 1.04 | crop 0/0/0 |
| 3 | propylon | 29.7 | 28.0 | 0.83 | 2.7 | 1.87 | crop 0/0/0 |
| 4 | frieze | 31.4 | 9.7 | 0.71 | – | – | |
| 5 | orbit | 91.7 | 69.9 | 1.00 | 1.1 | 1.01 | crop 0/0/0 |
| 6 | quadriga | 9.2 | 17.8 | 1.40 | 1.4 | 2.27 | crop 0/0/0 |
| 7 | sunset | 32.6 | 13.8 | 1.50 | 13.4 | 3.95 | crop 0/0/5 % (no flag: 5 % of the declared roof/quadriga bbox at the last frame, the lowest roof-terrace corners; the quadriga is whole) |

**Cost (r6).** Build 131–148 s (the PASS 6 lib and other builders' load; r5 118–120 s). Full 21-still preview pass 837 s. Shot 4 final quality, last frame (0264): 107.2 s including the per-shot scene sync, at load average 6.9–9.1 on the shared 4 cores (r5: 53 s at load 3.3–4.0, so most of the increase is the load); peak RSS 3.58 GB. The new frieze panels (7 x 3.6 m, cell 0.01) and the beard shells add little.

**Not done**
- The cinema opening change (an 85 mm hold on the tomb from the harbour hill, then a pull-out to the aerial). It needs a new first camera move and was not in the coordinator's priority list; the aerial opening stays.
- Goat near-LOD (hock angles, coat, beards): toolkit work. The herd was moved back to 15–24 m instead.
- A head-mantle drawn over the woman's head that runs on into the body mantle: the toolkit has no such garment. She is bareheaded.
- Per-slot jitter of the frieze groups (the panels must join).
- Shot 1 p5 ~70 over the whole shot (reached only at the end; see the grade request).
- The ground's sand-ripple bump inside the town.

## Round-7 polish

Targeted fixes only; shot names, moves and timings (60 s) unchanged. Previews under `/tmp/claude-0/s/435046331946/scratchpad/r7_05/` (`a/`, `b/`, `c/`).

- **Dynast faces (history/people) [minor]**: new `MarbleFlesh` material on the skin of the portrait statues (dynasts, charioteer, queen). It covers the face, hands, carved brow, eyeballs and lower lip. First tried as #E6D2B8 at 35 % over the statue marble (#E7DBC9), but at 85 mm the face still read as a white mask (`crop_face_r6_vs_r7a.png`). It now uses the full #E6D2B8 with a #D9BFA0 mottle and a less glossy finish (rough 0.42, spec 0.4), and the face reads as a warm glaze against the drapery (`cmp_s4_0132.png`). The hair and beard paint is #7A5238 with saturation x0.8, i.e. #7A5A45. The iris stays #3A281C.
- **Dynast hem band**: the PASS 7 toolkit hems are wider, so the painted hem band sank into them and showed as a row of dots. Its radii are now +0.03·s (0.255/0.21·s). It reads as a continuous band (`c/shot04/0022.png`, `cmp_hem_0132.png`).
- **Crowd headgear (people) [minor]**: `head_shawl` is no longer used by any crowd figure in this scene (no toolkit bell). Mourners draw a dark mantle 25 % of the time; the rest wear madder, weld, woad or undyed. In the shot-3 crowd, one dark mantle is left of about 20 figures (`b/shot03/0096.png`). Mid-ground shot-2 figures: no bells (`a/shot02/0216.png`).
- **Shot 2 start (cinema)**: aim heading 281° -> 278°. The white house has gone from the right edge; only a sliver of roof is left at the top-right corner. The propylon porch now touches the right edge (`a/shot02/0018.png`).
- **Shot 7 end (cinema)**: lens 42 -> 55 mm, end aim z 41 -> 44. The quadriga is about 15 % of the frame width (x 0.42–0.57), with the pyramid steps and the top of the pteron under it against the dusk sky (`b/shot07/0192.png`, `b/shot07/0177.png`).

Not done in r7: the avenue verge albedo (nature). The verge is already inside the town mask, at trampled earth #97825F x0.9, which is darker than the requested #A08A68, so it looks pale because of the sun and exposure, not because of the albedo; no low-risk change was found. Also not done: the umbrella pine over the goats (toolkit stone pine), the horse neck and crest rework and the extra frieze warrior armatures (structure; these are restructuring, not polish), the optional 85 mm opening hold, and the audio `meter=2` (coordinator).

## Known weaknesses
- The statues are articulated toolkit figures, not sculpted. Faces are minimal (a nose wedge and a brow ridge; r5 freed them from the toolkit hair dome), hair and beard are painted masses, and a mantle reads as a slab from some angles. They hold up at mid distance and read as stiff in the 85 mm close-up.
- The frieze figures are carved height fields with simplified anatomy: mannequin-like limbs, profile heads and few drapery folds. They read well at 25–50 m, but the 85 mm shot shows the repeating group rhythm.
- The horses are Skin-modifier forms with added shoulder, scapula and hindquarter masses fused by a voxel remesh (r5). They have no finer musculature (no chest or forearm muscle separation, no veins), and they read best in silhouette or three-quarter view.
- At 1–2 km the terrain reads as uniform dry slopes. The maquis and olive groves are too small to show texture, and there is no field terracing.
- Houses are box primitives with hip roofs, doors and windows. There are no courtyards with interiors, and no streets paved separately. The city wall is a simple curtain with towers and no gates.
- The water is a flat plane with animated bump ripples, so it has no shallows colour and no wakes behind moving ships.
- The theatre is omitted, as the brief allows. Kos is a smooth elongated island shape.
- Toolkit: no bugs needed workarounds. `make_person` gives no control over drapery fold depth, so carved folds are added as extra tubes in the scene file.
