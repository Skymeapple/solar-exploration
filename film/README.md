# A Slower Swing

A 15-second film of one prediction: **in 2088, an oak on Mars will be strong enough to hold a child's swing.**

[Watch it](a-slower-swing.mp4) (1920×1080, 24 fps, sound)

An acorn leaves Earth in this repository's 2033 launch window and falls around the Sun for 274 days. The line from the
Sun to the ship becomes the rope of a swing, because an orbit and a pendulum are both just falling. The swing looks
ordinary but takes too long; then the camera pulls back through the glass.

## What is calculated

`tools/physics.py` computes these and writes `physics.json`, which the picture and the music both read.

| On screen | Source |
|---|---|
| 28 April 2033, 274 days | minimum-energy window in `../results/mission_windows.csv` |
| The transfer arc and both planets' positions | two-body trajectory between those dates; launch energy C3 is 7.8 km²/s², against 7.7 from the repository's solver |
| Four seconds, six and a half | period of a 4 m pendulum swinging 20° each way: 4.04 s at 9.807 m/s², 6.56 s at 3.721 m/s². The animation runs at the Mars rate |
| Earth in the evening sky | its position relative to the Sun from Hellas Planitia (42° S) at sunset on 24 July 2088: 19° up, 31° to the right |
| Sun 0.35° across in a blue glow under a tan sky | its size from Mars, and the colours rovers have photographed |

## What is imagined

- That there will be families, a 20 m pressurised glass dome and a living oak on Mars by 2088. Nobody has shown that a tree
  can grow there. Radiation, perchlorates in the soil, water and pressure are all unsolved at this scale.
- The oak's size: about 12 m at 54 years is plausible on Earth, unknown at 0.38 g.
- The look: planets in the transfer shot are enlarged, and Earth and the stars are brighter than they would be with the Sun still up.

## Rebuild

```bash
./build.sh
```

Everything is generated from code: no footage, models, samples or AI-generated images. `src/` holds the three shots and the
compositor (WebGL2 through three.js), `render.mjs` writes the frames, and `tools/audio.py` synthesises the score.
