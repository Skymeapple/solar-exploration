# people — round r3 review

**Method.** I looked at all eight r3 contact sheets, and at enlarged crops of the full-size stills wherever figures matter (cited below as shot/frame). I checked every r2 item against the stills and against the source: the scene files and `lib/wonders.py` (`make_person` L2465ff, `_POSE_ARMS`/`_HOLD_ARMS` L2931ff). I used the r3 notes only as a guide to where to look. Toolkit state: `_HOLD_ARMS['mouth']` is added. `orans`, `lead`, `stance`, an open hand and the `greek_short` and `babylonian` fixes were not made in lib; some films did them locally.

## 01 Great Pyramid — score 7/10
r2 status: seated statue rebuilt: FIXED (3/0144 reads clearly as a 4th-dynasty seated king). Quarrymen hold tools: PARTLY (see below). Nose: FIXED (scene `person()` wrapper). Calf-length official kilt: FIXED (5/0016).
- [major] Shot 4/0020, the shot's opening and the closest view of workers: the mallet men hold a 0.6 m club straight up at full arm's length (`hold(..., pose='raised')`). With their legs hidden in the channels, each reads as a torch or a broom standing in the stone, and all 20+ are frozen at the top of the swing. Egyptian masons (Rekhmire tomb; Saqqara reliefs) strike at shoulder height, crouching or bending over the block, with the chisel hand low on the stone. FIX: (1) a local arm pose `STRIKE = ((-1.9, -0.25, 0), (-1.2, 0, 0))` for the mallet arm, and `lean_deg=20`, and chisel hand `front` with elbow −0.6 so the chisel tip touches the block top. (2) Keep 4–6 un-baked figures within 15 m of the camera and key the mallet-arm pivot x −1.9 ↔ −1.2 on a 14-frame cycle with random phase. (3) Lift the floor men 0.25 m out of the channels, or put them on the block tops, so their legs show.
- [minor] Shot 4: the pounder template is `raised` on the free arm with the ball at the shoulder, a one-armed salute. FIX: two-handed `front` hold at chest height, `lean_deg=25`, ball over the block.
- [minor] Shot 3/0144, foreground left: the three water-carriers stand idle in a line facing the camera, with jars at their feet. FIX: give one a jar on the shoulder (`hold(jar,'shoulder')`) walking toward the sledge, and turn the others 60° toward the haulers.

## 02 Hanging Gardens — score 6/10
r2 status: shaduf operators on the ropes: PARTLY (2/0155: tied by Stretch-To, but the river operators stand behind the frame posts and are mostly hidden; only raised forearms show). Broad fringed wrap: FIXED (5/0120). Gardener's hoe: PARTLY. Nape curls: NOT effective. Lady's back panel: PARTLY.
- [major] Shot 5/0120 (the film's only close figures): the walkers' legs pass straight through their ankle-length skirts. Bare calves stick out of the lady's red robe and the courtier's white robe on each stride. This is the toolkit's rigid `wrap`/`shell` garment combined with full `walk` stride. FIX: see cross-cutting item 1.
- [major] Shot 5/0120: the courtier's two rows of nape curls sit as a detached ring of black balls on the shoulders, which reads as a bead collar. Above them is a featureless dark cylinder. FIX: move the curl rows up to z 1.40–1.44·s and in by 0.015·s, so they overlap the hair mass by 30 %. Flatten each curl to (0.035, 0.02, 0.03)·s, and add a ridge of 0.01·s bumps across the back mass so it reads as hair.
- [minor] Shot 5: the lady's head-shawl back panel is a stiff red box with straight vertical sides and a ruler-straight hem. FIX: taper the panel in at the waist (×0.8), drop the hem 0.05·s at the centre in a curve, and add 3 vertical fold ridges (wob 0.05).
- [minor] Shot 5: all three walkers hold their arms dead straight at their sides with no swing. FIX: key the arm-pivot x at ±0.18 rad in counter-phase to the legs in `walk()` (toolkit).
- [minor] Shot 5/0120: the hoe is held bolt upright, blade at the top, 1 m above the head, so it reads as a signpost. FIX: `rot=(1.1,0,0)` on the shoulder hold, so the shaft lies at about 35° over the shoulder with the blade behind.
- [minor] Shot 2/0155: FIX: move the nearest shaduf's operator 0.6 m toward the camera, clear of the post, so one operator is fully legible.

## 03 Statue of Zeus — score 6/10
r2 status: ivory: FIXED (#E2D2AE; the chest and arms read ivory). Base relief: PARTLY. Orans pilgrims: PARTLY. Grape hair: NOT (fixed only for the pilgrims). Phaidryntes' jug: FIXED (4/0018).
- [major] Shots 6/0084 and 7: the face still reads as a gold mask. The gold beard and moustache start right under the eyes and cover the whole cheek and mouth, so only a strip of ivory forehead and eyes remains. Olympia coins and the Elis heads show ivory cheeks above a beard line at about the nostril level, with lips visible. FIX: lower the beard's upper boundary to the line from the ear lobe to the nostril base. Taper it to 0 at the cheekbone, leave a 4 cm ivory gap under the moustache, and model a lower lip in ivory.
- [major] Shot 3/0084 foreground and 3/0014: the entrants still use toolkit `greek_short`. Out of focus in the foreground, the left head reads as a bowl of brown balls, like a fruit basket. FIX: give the entrants `cropped` hair now, and fix the toolkit (cross-cutting item 3).
- [major] Shot 4/0108: the base relief is now a height field with Helios, Selene and the central Aphrodite, but 11 of its figures are still identical frontal columns at equal spacing, so it still reads as a row of bottles. The Amazonomachy row above shows no fighting: the figures stand upright. FIX: in `figs`, give each god a different stance (½ profile, weight shift, arm out), and overlap neighbours by 20–30 %. For the Amazonomachy, use lunges (front leg 35° forward, rear leg straight back), shields raised, and a fallen figure.
- [minor] Shot 7/0018: the `orans` arms are near vertical, so from behind it reads as "hands up". FIX: shoulder x −1.55 (not about −2.6), elbow −0.5, forearms 25° apart in a V.

## 04 Temple of Artemis — score 7/10
r2 status: bull led by ropes: FIXED (3/0020). Aulos at the lips: FIXED in source (`MOUTH_ARM`), but the pipers are not legible in any still. Pedestal groups: FIXED (4/0133, Thanatos winged and overlaps). Exomis for attendants only: FIXED. Undyed palette: FIXED.
- [major] Shot 3/0020, foreground: three of the eight closest worshippers still raise one straight arm with a fist (`'raised'` in `poses` L897–898, and the Kosmeteira at L917). This is the r2 cross-cutting item 1 complaint. FIX: replace `'raised'` with 03's `orans` (moved to lib) or with `greet`.
- [minor] Shot 3/0020: men's `greek_short` hair still reads as brown cauliflower buns (cross-cutting item 3).
- [minor] Shot 3/0020: the himatia of the foreground figures are flat trapezoid boards hanging from one shoulder, with no roll at the neck or fold at the hip. FIX (toolkit `cloth2`): add a rolled upper edge (tube r 0.018·s), and drape the panel over the left forearm with a 0.1·s overhang.
- [minor] FIX: put one piper inside 12 m of the shot-3 camera so the r3 aulos work actually shows.

## 05 Mausoleum — score 6/10
r2 status: dynast mantles: FIXED (4/0132). Contrapposto: PARTLY (legs are hidden by the chiton; the hip shift is barely readable). Mourners: FIXED (3/0096). Charioteer: FIXED (6/0199, long hair, fillet, readable above the horses). Frieze repetition: FIXED.
- [major] Shot 4/0132: the dynasts' right forearm across the chest is a thin white stick, so it reads as a bone glued on. The mantle is still a smooth sheet without a single fold. BM 1000 has the right arm wrapped in a sling of the himation, a diagonal roll from the left shoulder, and deep vertical folds from the hip. FIX: forearm radius ×1.6, hand partly covered by a mantle fold (`_tube` sling from left shoulder to right hip, r 0.03·s), plus 5 carved fold tubes down the front (the scene already adds such tubes elsewhere).
- [major] Shot 3/0096, foreground right: the `persian` visitor's `tiara_persian` is a tall rigid white cylinder, which reads as a chef's hat or a mitre. The leg also pokes through the robe slit-wise (cross-cutting item 1). The Achaemenid kyrbasia is soft felt with a forward-flopping crown and cheek and chin flaps. FIX: colour #8A7458 or #6A5446, height 0.14·s, top bent forward 30°, side flaps to the jaw.
- [minor] Shot 3: `dyes` (L1675) is still 3/7 saturated, and the full-saffron figure at the left edge is the brightest object in frame. FIX: weight about 65 % undyed, as in 04, 06 and 08.

## 06 Colossus of Rhodes — score 6/10
r2 status: onlookers' `raised`: FIXED (`greet`). Contrapposto: PARTLY (2/0084: the hips still read almost level). Abdominals: PARTLY (the rows are fewer, but the flanks read as stacked sausages). Face: FIXED (5/0072, wider jaw, closed lips). Drapery hem: FIXED.
- [major] Shot 4/0309 (the scale shot, with the only near people): the 14 foreground pilgrims are clones. They have the same height, the same brown himation tube, the same `greet` arm at the same angle, all face the same way, and stand in an even grid. The result reads as a field of pegs. FIX: mix 5 templates (chiton+mantle, exomis, a woman with head-shawl, a child at 0.65 scale, an old man with a staff). Use poses `greet` (30 %), `arms_down`, `point` and `hand_on_hip`. Cluster them in 3 groups of 3–6 with ±0.6 rad yaw jitter, and have two pairs face each other.
- [minor] Shot 2/0084: the external obliques are 4 separate bulges on each flank. FIX: merge them into one smooth mass and raise the iliac crest. Tilt the pelvis a further 3° (left leg top z 0.885) so the hip line reads at this size.

## 07 Lighthouse of Alexandria — score 7/10
r2 status: Tritons: FIXED (3/0108, legible mermen blowing conchs). Background groups: FIXED (4/0199, talkers and woodpile). Mixed keeper hair: FIXED.
- [minor] Shot 4/0199: the near keeper's firewood bundle floats beside his head, with the hand behind it and not under it. FIX: `hold(..., 'shoulder', offset=(0,0.05,-0.06))`, so the bundle rests on the trapezius with the hand on its front end.
- [minor] Shot 5/0155: the crowning Zeus Soter stands with parallel straight legs and an arm stiff on the staff, so it reads as a mannequin in silhouette. FIX: free leg 0.1 m back with knee bent 0.25 rad, hip tilt 4°, himation over the left shoulder.

## 08 Walls of Babylon — score 7/10
r2 status: commoners: FIXED (3/0199, cream and buff majority). Crowd thinning: PARTLY (6/0199 left bank is still an even band to the vanishing point). Pipers' V: FIXED in source (not legible in the stills). Conical helmets: FIXED (6/0018).
- [minor] Shot 6/0199, end frame: 5 of the about 30 closest figures raise a straight arm with a fist (`roles` L1582–1585, `'raised'` ×3). Babylonian adoration is a raised hand bent at the elbow with the palm toward the face (*appa labānu*), as on the Hammurabi stele and kudurrus. FIX: a pose `((-1.6,-0.2,0),(-1.9,0,0.4))`, hand at the face, for all three `'raised'` roles.
- [minor] Shot 3/0199: in three-quarter front view the bearded faces are black masses. The beard and hair (#1E1610) swallow the face, and the heads read as hoods. FIX: raise the beard's top to the mouth corner, lighten the hair to #2E2018, and give the skin 0.1 more value on the near band.
- [minor] Shot 6/0199: FIX: double the gap probability beyond 60 m on the left bank and set the band depth to 1–2 there.

## Cross-cutting issues (toolkit-level)
1. **[major] Legs clip through long garments on walkers** (02 5/0120, 05 3/0096, and every ankle-length `chiton`, `robe`, `babylonian` or `himation` walker). `wrap`/`shell` skirts are rigid and `walk()` swings the thighs fully. FIX: in `walk()`, cap the thigh swing at 0.2 rad when `root['garment']` has its hem below 0.3·s. Also add two Hook modifiers on the bottom 3 skirt rings, bound to empties parented to `kneeL` and `kneeR` (weight 0.6), so the hem follows the knees. Widen the hem radii to (0.24, 0.19).
2. **Gesture library still incomplete.** `raised` (the "hailing a cab" fist) is still used in 02, 04, 05 (L1724) and 08. FIX: move 03's `orans` into `_POSE_ARMS` (with the shallower angle above) and add `point` and `adore_bab`. Make `set_pose(..., 'raised')` warn. Add an open flat hand mesh variant (`hands='open'`).
3. **`greek_short` hair still grapes** (L2568–2578: r 0.024·s, unchanged). It is still visible in 03 shot 3, 04 shot 3 and 05. FIX as in r2: r 0.015·s, 2× the count, centres sunk 0.01·s, bump 0.5.
4. **No arm swing in `walk()`**: every walker in all films marches with dead arms. FIX: key the arm-pivot x at ±0.18 rad in counter-phase to the same-side leg.
5. **`W.lead()` and `stance='contrapposto'`** are still implemented per scene (04, 05, 06). Move them into lib so crowds can use a weight shift (30 % of static figures).

## Scores
| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 6 | 7 |
| 02 Hanging Gardens | 6 | 6 |
| 03 Statue of Zeus | 6 | 6 |
| 04 Temple of Artemis | 7 | 7 |
| 05 Mausoleum | 6 | 6 |
| 06 Colossus of Rhodes | 6 | 6 |
| 07 Lighthouse | 7 | 7 |
| 08 Walls of Babylon | 6 | 7 |
| **Mean** | 6.25 | 6.5 |
