# Scene authoring guide (Eight Wonders)

All scenes are 100% procedural Python for Blender 5.3 (`bpy` module) rendered with Cycles on CPU.
Reference implementation: `scenes/01_great_pyramid.py`. Shared toolkit: `lib/wonders.py` (read it).

## Environment
- Python venv with bpy: `. /tmp/claude-0/s/435046331946/scratchpad/venv/bin/activate`
- Run from `/home/user/solar-exploration/ancient-wonders`:
  `python lib/render.py --scene scenes/0N_x.py --quality thumb --out /tmp/claude-0/s/435046331946/scratchpad/rNN --stills [--shots 2,3] [--stillpos 0.1,0.9]`
  then `python lib/contact.py <outdir> <outdir>/sheet.png 2` and view the sheet with the Read tool.
- Qualities: `thumb` 640x268 (use this for iteration), `preview` 960x402. Do NOT render animations or
  `final`/`still` quality: the machine has 4 CPU cores shared by several agents.
- Do not modify `lib/*.py` (shared by other scenes). Put scene-specific helpers in your scene file.
  If you hit a real toolkit bug, work around it locally and note it in your notes file.

## Scene module contract
- Module-level `RENDER = dict(exposure=0.0)` (optional exposure tweak, AgX view transform).
- `build(quality) -> list[W.Shot]`. Must start with `W.reset(seed=...)`, create sky (`W.sky`),
  fog (`W.set_fog`), geometry, and return the shot list.
- Shots: `W.Shot(name, start_s, dur_s, keys, fstop=None, shake=0.0)`, keys = list of
  `(t_seconds_within_shot, cam_xyz, target_xyz, lens_mm)`; Bezier-eased. Shot durations must sum to
  exactly 60 s, contiguous starts (0, d1, d1+d2, ...). 5-7 shots. Each shot is rendered with frames
  1..dur*24 (shot-local time), so any object animation must look right over frames 1..dur*24.
  Animations of crowds/boats are keyed from frame 1 and apply to every shot.
- Conventions: metres, +Y north, +X east, +Z up, compass azimuth clockwise from north.
  `W.sky(elev, azim, sky_strength≈0.12, sun_strength≈5, sun_kelvin=...)` — sky & lamp agree.
  Low sun (<15°) → sun_kelvin 3200–4200. Night/dusk: lower sun_strength and sky_strength, use
  emissive fire (`W.mat_emission`) + point lights (`bpy.data.lights.new(..., 'POINT')`).
- Aerial perspective: `W.set_fog(dist, color, strength, maxf, start)` (in-shader fog applied by every
  `W.mat*` material; camera rays only).

## Toolkit highlights (lib/wonders.py)
- Materials: `W.mat(name, hex, rough, metal, spec, var, var_scale, bump, courses=dict(h,w,depth,vjoint,block_var), sss, translucent, emission, dirt)`,
  `W.mat_ground(...)` (noise-blended terrain colours, slope rock, `low=` lowland band),
  `W.mat_water(...)` (animated ripples), `W.mat_leaf`, `W.mat_emission`.
- Geometry: `W.terrain(name, height_fn(X,Y)->Z numpy, half_extent, n, center)`, `W.ocean(...)` (Ocean modifier sea),
  `W.water_plane`, `W.box`, `W.battered_box`, `W.pyramid`, `W.rect_pyramid` (stepped), `W.column_mesh` (fluted, entasis),
  `W.lathe(profile (r,z))` (bases, capitals, vases, drums), `W.prism_x` (gables), `W.merlons` (stepped crenellations),
  `W.skeleton_statue(joints, bones, radii, mat, subdiv)` (Skin-modifier organic forms for statues/animals),
  `W.obj_from_mesh`, `W.bm_to_obj`, `W.join`, `W.instance` (linked duplicates — use for repeated elements!),
  `W.hide_template`.
- Life: `W.make_palm(kind='date'|'dom')`, `W.make_tree(kind='broadleaf'|'olive'|'cypress'|'acacia'|'poplar')`,
  `W.make_reeds(kind='reed'|'papyrus')`, `W.scatter(...)`, `W.make_person(..., garment=kilt|loincloth|long_kilt|sheath|chiton|tunic|himation|robe,
  headgear=None|cap|polos|petasos|wig|helmet|fillet, beard, female, collar_color, belt_color, cloth2)`,
  `W.walk(root, path, speed)`, `W.bake_person` (freeze into one mesh → instance for crowds),
  `W.make_bird` + `W.fly_circle` / `W.fly_line`, `W.make_boat(kind='egypt_barge'|'skiff'|'merchant'|'galley')`.

## Quality bar (seven review criteria)
1. Historical accuracy of the depiction (follow the research brief; no anachronisms).
2. Cinematic quality: composition (rule of thirds, foreground/midground/background depth), motivated camera
   moves, lens choice, a clear reveal; avoid empty or blank frames.
3. Structural integrity of 3D models: no floating parts, no intersections, correct proportions/orders.
4. Lighting & reflections: physically plausible sun position for the brief, readable form (raking light),
   correct materials (polished stone sheen, bronze/gold metalness, water reflections).
5. Flora & fauna authenticity (species per brief).
6. Human figures: correct dress/colours/skin tones and plausible activities; scale figures present.
7. (Audio handled separately.)

Performance: keep total scene under ~3M triangles; use instancing for repeated columns/trees/people;
build time should stay under ~90 s. Large terrains: `n` ≤ 800.
