# Round-2 revision brief (all scene builders)

Read the section for YOUR film in every report in `reviews/r1/`:
cinema.md, history.md, light.md, structure.md, audio.md (for info only; audio is handled centrally),
nature.md, people.md, plus each report's "Cross-cutting issues" section. Look at your review pack
`reviews/r1/NN/stills_sheet.jpg` to see what the reviewers saw.

Fix every blocker and major item, and as many minor items as is practical. Where reviewers disagree,
the director's decisions below take precedence.

## New toolkit (lib/wonders.py), USE IT
Read the docstrings before you write code.
- **People:** `make_person(..., hair_style=, sandals=, pose=, hands=, head_shawl=, garment='exomis'|'babylonian', headgear=petasos|pilos|kausia|tiara_persian|babylonian_king)`, `walk(root, path, ..., knee=True, turn=True)`, `hold(prop, root, side='L', pose='carry'|'front'|'shoulder'|'raised'|'pull')`, `set_pose`, `hand_socket`. The 'L' limbs are the figure's anatomical right, and the mantle covers the 'R' arm. A shield is a shallow dish, never a sphere.
- **Plants:** `make_tree(kind=broadleaf|acacia|cypress|poplar|olive|pine|stone_pine|tamarisk|multistem|sycomore_fig|white_poplar)` puts leaf cards on by default. Use `cards=False` or a low `card_density` for distant templates; a card costs memory per template, not per instance.
- **Palms and ground plants:** `make_palm(kind='date'|'doum', season=, offshoots=, skirt=)`, `make_reeds(kind='reed'|'papyrus')`, `make_grass(kind=tuft|halfa|sedge|dry)`, `make_herb`, `scatter_herbs`.
- **Scatter:** `scatter(mode='cluster'|'rows', exclude_bboxes=[...])`.
- **Birds:** `make_bird(species=ibis|egret|stork|kite|gull|dove|swallow|duck|goose)` and `flock(species, n, center, mode='v'|'line'|'loose'|'circle'|'raft'|'stand')`.
- **Animals:** `make_donkey(load='panniers'|'sacks')`, `make_cattle(coat=...)` (Egyptian long-horned cattle), `make_deer(sex=)`, `walk_quadruped`, `graze`.

## Fog has changed
The aerial fog now takes its colour from the real sky colour at the horizon at each azimuth (`set_fog(..., sky_mix, far=(f0,f1))`), and the horizon blends seamlessly into the sky. Most scenes are now TOO hazy and lack contrast.
- Re-tune `dist`/`maxf`/`start` per shot so that the midground keeps contrast and only the far distance hazes.
- In clear Mediterranean or desert air, `dist` is usually 3000–8000 m and `maxf` is 0.5–0.8.

## Rules for every film
- The closing shot is at least 7 s long. Vary how the films close: not every film ends on a pull-back.
- Vary shot lengths and avoid equal metronomic cuts. The total stays exactly 60 s, and the shot list (`out/shots/NN.json` via `--dump-shots`) must be regenerated.
- Keep 2.39:1 framing in mind and keep subjects out of the letterbox zone.
- Use people and animals at a believable scale and density for the activity shown. Nobody should slide or T-pose.
- Keep the frame count to 1440 at 24 fps. Final renders use `--step 2`, so motion must read well at 12 fps and is interpolated afterwards. Avoid very fast lateral camera pans.

## Director's decisions per film
- **01:** The haulers drag a royal STATUE on a sledge, with a man pouring water before the runners, rather than a casing block. Use hold pose 'pull'. The stone barge goes downstream with its sail struck and oars out.
- **02:** Replace the chain-of-pots with a shaduf relay up the terraces. Add the west-bank city across the Euphrates, consistent with 08.
- **03:** Model the face on the Elean coin type (Hadrianic period): a calm, full beard and a wreath of olive. Give the statue gold sandals. Shot 6 becomes an 85 mm rack focus from the Nike to the head. The Nike needs a real figure with wings and a wreath, not a stick figure.
- **05:** The quadriga horses are STANDING, not rearing, and have no gold collars.
- **06:** The bronze is POLISHED and warm; patina appears only on the ruin (if a ruin is shown). Model the crown on Rhodian coins: anastole hair with rays all round, 360°.
- **07:** Add donkeys with keepers on the ramp, hauling fuel.
- **08:** Show the west bank of the city. Rotate the gate's axis 5–10° from the grid.

## Deliverables
1. The updated `scenes/NN_*.py` and `.notes.md`, the latter with a short "r2 changes" section.
2. A regenerated `out/shots/NN.json`.
3. Thumb-quality stills of every shot (`render.py --stills`), which you have looked at yourself.
4. Confirmation that the scene builds and renders with rc=0.

Do not run git. Do not edit lib/ or other scenes; if you need a toolkit change, describe it in your report. Peak RAM must stay under about 9 GB, because other builders run in parallel.
