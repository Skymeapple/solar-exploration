# Pass 2 audio: what changed and what was measured

`tools/audio.py` is rewritten. It renders `build/score.wav` (48 kHz, 16-bit stereo, 60.000 s) in about 22 s.

To reproduce the measurements:

```
AUDIO_STEMS=/tmp/st python3 tools/audio.py build/score.wav
python3 tools/audio_check.py build/score.wav /tmp/st review/pass2_audio_spectrogram.png
```

New helper files:
- `tools/camera_dump.mjs` dumps every shot's camera from `src/camera.js`, so the panning follows the live SHOTS, including the arc-length sampling.
- `tools/audio_check.py` runs the measurements.
- `tools/audio_projcheck.mjs` re-projects each shaduf event with a three.js `PerspectiveCamera`.

## Measurements (final render)

| Item | Pass 1 | Pass 2 |
|---|---|---|
| Integrated loudness (ffmpeg ebur128) | −15.3 LUFS | **−16.0 LUFS** |
| LRA | 6.6 LU | 7.8 LU |
| True peak | −0.97 dBTP | **−1.6 dBTP** (limiter ceiling −1.5, 4× oversampled) |
| s1 | −17.4 | −21.0 (quiet open under the title) |
| s2 | −18.3 | −16.8 |
| s3 | −16.3 | −15.9 (shadufs forward, music ducked) |
| s4 | **−12.3** (peak) | −15.5 |
| s5 | −14.8 | **−14.3** (peak). Short-term maximum −11.6 LUFS at 37–40 s, the summit tutti. |
| s6 | −15.8 | −16.4 |
| Shaduf creak (lift), in-band 300–2200 Hz SNR against music and ambience | median −17.1 dB, 0/28 above 0 dB | **median +3.5 dB**, 7/9 above 0 |
| Shaduf creak (lift), against everything, other shadufs included | n/a | in frame: median +0.8 dB, 4/6 above 0 |
| Pour, 500–7000 Hz, against music and ambience | −10.6 dB | **+4.4 dB**, 11/11 above 0 |
| Shaduf pan against picture | 0/35 correct | three.js projection sign agrees **106/106**. Maximum NDC difference 0.087 (50 ms automation). |
| Lyre KS pitch error against Pythagorean, D3–E4 | RMS 3.4 c, max 8.4 c | **RMS 0.01 c, max 0.01 c**. B♭3 (128/81) +0.01 c. Harp D2–C3 max 0.01 c. |
| s4 4 kHz / 8 kHz octaves re 1 kHz | +2.1 / +1.3 dB | −4.2 / −13.4 dB (no cascade hiss) |
| s5 63 / 125 Hz re 1 kHz | +9.5 / +9.2 dB | −5.9 / −3.7 dB (no boom) |
| s1 L/R correlation | 0.0 | 0.60 |
| Last melodic onset | E at 58.9 s | D–A dyad rolled at 55.50–55.62 s. Only the drone and the reverb continue after it. |
| Grid | flams of 45, 91 and 200 ms | 195 onsets through one `q(t)` (60 BPM, eighth = 0.5 s). The only off-grid onsets are the following strings of a strum or roll (25–40 ms). Drum humanisation is ±4 ms. |
| Limiter | n/a | Gain reduction exceeds 1 dB for 0.56 s in total. Maximum 5.1 dB on the 37.5 s tutti hit (cymbal, drum and strums). |

Other technical results:
- No samples at or above 0.999.
- DC offset is about 1e-6.
- The output is TPDF-dithered.
- The fade is cos² from 57.8 to 60 s. The last 0.1 s is at −85 dBFS.

## Changes, by reviewer item

**M1 grid.**
- BPM is 60 and every onset goes through `q()`.
- The script asserts that all cuts lie on the eighth grid.
- The off-grid 18.7 s canon is removed.

**M2 arc.** Each shot has its own material:
- s1: open CBS dyads (D–A, A–D′, G–D′) on the lyre while the drone pipe breathes in.
- s2: phrase a on the lyre, harp fifths and fourths on beats 1 and 3, crescendo into the cut.
- s3: work song. The lyre calls and the pipe answers over the frame drum. The music is ducked 4.5 dB for 18.5–27.5 s.
- s4: phrase b on the pipe over rising harp fifths (D–A, E–B, F–C, G–D, A–E), building to a suspended A–E at 37.0.
- s5: the cymbal and two bars of tutti on D–A land on the 37.5 cut. The drum then stops at 41.5. The retuned phrase follows, with B♭ (128/81) and a harp F–B♭ fourth.
- s6: B♮ returns, the harp gives a low statement, and the music cadences on a D–A dyad at 55.5.

Note on the retuning: B 27/16 → B♭ 128/81 is an **apotome** (2187/2048, 114 c), not a limma as the pass-1 brief says. It is the pure fourth above F.

**M3 texture.**
- Only dyads: fifths, fourths, and octave plus fifth.
- Block-and-strum is used, with strums swept low to high from the grid point.
- No triads or arpeggios.
- The drum plays a 2-beat palm stroke with varied finger taps per cell, not an iqāʿ.

**T1 lyre.**
- Fractional-delay KS: Lagrange-3 in the loop, with the phase delay solved at f0.
- Two polarisations (0.3 c apart, fast and slow decay).
- A 2 c attack glide.
- Four body resonances (210, 390, 720 and 1300 Hz).
- A finger-damped release, and damping when a string is restruck.
- Sympathetic D3, G3, A3 and D4 strings fed 3%.
- The lyre is limited to D3–E4.

**T1 harp.** A separate model:
- mid-string pluck (P/2 comb);
- 6 ms attack;
- dark tone and long decay;
- its own soundbox.

**T2 drum.**
- 7 inharmonic membrane modes, at most 4% pitch bend.
- Palm and finger slap; rim tap with a shell mode.
- High-pass at 55 Hz and fast bus peak control.

**T2 cymbals.**
- 50 partials (25 beating pairs) from 900 to 9000 Hz.
- Decays of 0.6–1.8 s.

**T3 double pipe.**
- One breath (1/f, ±1.5 dB) shared by the melody pipe (D4 octave) and a D3 drone pipe 8 dB down.
- Phase-continuous 18 ms glides.
- Brightness follows the breath.
- A reed formant at 1.5 kHz and an attack chiff.
- Grace notes and trills, no vibrato.

**S1 shadufs.**
- Timing is the mulberry32 port (seed 300+k, period 6.5+1.5r, off r·period).
- Geometry is the new water stair: basin 0 is the river at (−85.6, −2.6, −64.6), and basin k is at y = 0.3 + 2.68(k−1) + 0.45. The pivot is as in `makeShaduf`.
- A `tools/shaduf_timing.json` overrides these values if it appears.
- Each cycle has:
  - a sustained creak over the lift (u 0.12–0.45), using stick-slip through 190/420/950 Hz wooden resonances plus a rope squeak, with rate and level following the beam's angular velocity;
  - a lighter yaw creak;
  - a return creak;
  - a scoop (plop, slosh and bubbles) at the lower basin;
  - drips during the lift;
  - a pour at the upper basin: a gush with 8–20 Hz AM after a fall delay of √(2h/g), then an impact and Minnaert bubbles.
- Levels: creaks use 1.6/max(1, d/8) and water uses 1.1/max(1, d/8). Off-screen events are 12 dB down and low-passed at 2 kHz.
- Panning uses the camera's right vector (fw × up) and NDC from the real fov at 2.39:1, re-evaluated every 50 ms.

**S2 ambience.**
- River:
  - about 5 dB of slow level movement;
  - Poisson lapping at about 4.5 events per second;
  - reed rustle;
  - partially correlated L/R.
- Cascades:
  - 10 narrow-chute trickles, with 1/f AM noise from 400 to 5000 Hz and 40–120 bubbles per second;
  - low-passed at 6.5 kHz;
  - panned from the s4 camera.
- Birds:
  - house sparrow "chis-ick" with harmonics;
  - laughing dove "oo-oo-OO-oo";
  - grey heron "fraank";
  - little egret croaks in s1;
  - hoopoe "oop-oop-oop" in s5;
  - barn swallow twitter in s6.
- Palm-rustle crackle follows the gusts. The city murmur has real level movement.

**X1 and X2 mix and master.**
- Music reverb: early reflections at 11/17/23/31/43 ms, 20 ms predelay, T60 of 2.0/1.6/0.8 s per band, mix 0.2.
- Ambience: reflections only.
- Master:
  - BS.1770-4 normalisation to −16 LUFS;
  - 4× oversampled look-ahead limiter at −1.5 dBTP;
  - TPDF dither.
- Transitions follow the edit:
  - hard cut at 9.0;
  - 0.75 s dissolve at 18.5;
  - 1.0 s dissolve at 27.5;
  - 0.75 s dissolve at 37.5;
  - none at 48.

## Remaining caveats
- The creaks of 11 shadufs overlap, so in the 0.8–1.2 kHz band they form a steady wooden bed rather than isolated events. Scoops are audible against the score (median +0.6 dB) but are partly masked by the other shadufs' creaks.
- The 500 Hz octave in s4 is +7 dB re 1 kHz, because the pipe's fundamental sits there.
- s1 is fairly quiet (−21 LUFS) by design, under the title.
- The drone remains a [V] assumption: no text attests one.
