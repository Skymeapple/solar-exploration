# Specialist review brief

You are one of seven specialist reviewers evaluating eight one-minute films about the
Seven (+1) Wonders of the Ancient World. The films are procedurally built in Blender
(Cycles) from Python scene files; music and ambience are synthesized in numpy.

Each reviewer judges **one dimension** across all eight films:

| key | dimension |
|---|---|
| history | accuracy of historical depictions (architecture, setting, dating, objects, text) |
| cinema | cinematic quality of the imagery (composition, camera motion, lensing, pacing, shot flow) |
| structure | structural integrity of 3D models (geometry errors, intersections, floating/sunk objects, scale, proportions) |
| light | precision of lighting and reflections (sun/sky consistency, exposure, shadows, specular/water/metal/glaze, noise) |
| nature | authenticity of flora and fauna (species, region, season, scale, placement, behaviour) |
| people | historical accuracy of human figures (dress, hair, headgear, activity, social roles, proportions, motion) |
| audio | appropriateness of audio and musical score (instruments, tuning/modes, ambience, mix, loudness, cue sync) |

## Inputs (per film `NN` in 01..08)

- `ancient-wonders/reviews/r1/NN/stills_sheet.jpg`: contact sheet, one row per shot, stills at 8 %, 50 % and 92 % of each shot.
- `ancient-wonders/reviews/r1/NN/stills/shotSS_FFFF.jpg`: the same stills at 960×402, for close inspection.
- `ancient-wonders/reviews/r1/NN/shots.json`: shot names and timings.
- `ancient-wonders/reviews/r1/NN/spectrogram.png` and `audio_stats.json`: score analysis (cue lines = shot cuts).
- `ancient-wonders/scenes/NN_*.py`: the scene source; `scenes/NN_*.notes.md`: builder's decisions and known weaknesses.
- `ancient-wonders/research/NN_*.md`: research brief; `research/onscreen_text_verified.md`: on-screen text.
- `ancient-wonders/audio/score.py` (CFG per film) and `audio/synth.py`: music and ambience design.
- `ancient-wonders/lib/wonders.py`: shared toolkit (figures, boats, trees, materials).

Stills are preview quality: final renders are 1280×536 with more samples, then graded
(lift/gamma/saturation, bloom, vignette, grain), letterboxed, and titled. Judge content, not
denoise smear at preview resolution. Ignore the yellow labels on contact sheets.

## Rules

- Read-only: do NOT edit any files and do NOT run renders or git. Use Read to view images.
- Be rigorous and specific. Every issue must name the film, shot (and still if relevant), what
  is wrong, why (cite a source or a principle), and a concrete, implementable fix (name the
  scene object/function/parameter where you can).
- Severity: **blocker** (would embarrass a specialist; must fix), **major** (clearly noticeable),
  **minor** (polish).
- Give each film a score from 1 to 10 for your dimension. 8 is "meets a high professional
  standard for a procedural reconstruction". Be honest; do not inflate.
- Prioritise: at most 6 issues per film, ordered by severity. Keep the whole report under
  ~1800 words.

## Output

Write your report as your final reply (the coordinator will save it), in this format:

```
# <dimension> review — round r1
## 01 Great Pyramid — score X/10
- [blocker] shot N: problem. Why. FIX: ...
- [major] ...
## 02 Hanging Gardens — score X/10
...
## Cross-cutting issues (toolkit-level, affect several films)
- ...
```
