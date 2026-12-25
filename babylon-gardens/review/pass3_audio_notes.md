# Pass 3 audio: responses to the top 6 fixes in the pass-2 review

`tools/audio.py` renders `build/score.wav`: 48 kHz, 16-bit stereo, 60.000 s.

To reproduce:

```
AUDIO_STEMS=/tmp/st python3 tools/audio.py build/score.wav
python3 tools/audio_check.py build/score.wav /tmp/st review/pass3_audio_spectrogram.png
```

New helper: `tools/fauna_dump.mjs`. It evaluates the wader block of `src/main.js` with `fauna.js` and `layout.js` in scope, and reads the hoopoe position from `fauna.js`. Bird calls therefore follow the live source positions, just as the camera does through `camera_dump.mjs`.

## Measurements (final render; camera and fauna read live from src)

| Item | Pass 2 | Pass 3 |
|---|---|---|
| Integrated / LRA / TP | −16.0 LUFS / 7.8 LU / −1.6 dBTP | **−16.0 LUFS / 6.1 LU / −2.1 dBTP** |
| Per shot s1…s6 (LUFS) | −21.0 / −16.8 / −15.9 / −15.5 / −14.3 / −16.4 | −20.0 / −16.0 / −17.1 / −16.1 / **−14.3** / −15.6 (peak still s5; ST max −12.8 at 37.6–40.6) |
| Master limiter GR | 5.1 dB at 37.5, 4.4 at 39.5 | **max 1.1 dB** (≈ 0.9–1.1 at 36–41 s) |
| Music-bus peak control (5 ms attack, 120 ms release) | none | max 3.0 dB at 37.42 s, 0.61 s over 1 dB. See the caveats. |
| s3, 19–27 s: SFX bus vs music | +4.5 dB | **−3.2 dB** (music −22.3, SFX −25.6: creak −27.5, water −30.0) |
| Creak 100 ms envelope spread, p10–p90 | 4.8 dB | **11.4 dB** (−36.0 / −28.5 / −24.7) |
| Creak lift SNR vs music + ambience, 300–2200 Hz | +3.5 dB | −3.1 dB median, best −1.6. Effects sit under the score, as requested. |
| Shaduf pan vs three.js projection | 106/106 | 106/106 |
| s4 500 Hz octave re 1 kHz | +7.2 | +5.1 |
| 8 kHz octave re 1 kHz, s2–s6 | −13.4 … −17.4 | −11.1 … −13.3 |
| Lyre KS pitch error (D3–E4, B♭3) | ≤ 0.01 c | ≤ 0.01 c |
| Pipe onsets | duplicate at 48.0 | unique (asserted) |

The spectrogram (`review/pass3_audio_spectrogram.png`) shows the s3 creaks as separate bursts. The continuous 1 kHz and 2.4 kHz bands from pass 2 are gone.

### Bird pans (live positions, current camera)

| Time | Call | Source | NDC x | Pan | In frame? |
|---|---|---|---|---|---|
| 2.30 | Egret | wader on the mud bar, 29 m | +0.42 | +0.36 | yes |
| 2.62 | Egret | 25 m | +0.68 | +0.57 | no (below the frame) |
| 6.90 | Egret | 38 m | +0.69 | +0.58 | no (below the frame) |
| 7.25 | Egret | 45 m | +0.35 | +0.29 | yes |
| 4.20 | Heron | 33 m | +0.77 | +0.66 | yes |
| 25.6 | Heron (−90.2, −178) | 81 m | n/a | −0.95, LP 2 kHz | no |
| 42.8 / 45.9 / 49.0 | Hoopoe (24.5, −2.6), read live by tools/fauna_dump.mjs | 9–12 m | −0.56 / −0.66 / −0.48 | −0.48 / −0.56 / −0.41 | yes |

Two calls come out differently from the reviewer's figures, because the shots have moved since:
- **s3 heron.** It is now *behind-left* of the moved s3 camera, so it pans hard left rather than to the +1.33 the reviewer measured.
- **Hoopoe.** With the current s5 framing it is in frame on the left, not off-screen right.

The hoopoe now sits at (24.5, walkY, −2.6). `fauna_dump.mjs` reads that position live from `fauna.js` on every build, and the table above shows the current values.

## Changes

1. **Shadufs.**
   - Resonators moved to 380/850/1700 Hz with Q 5/6/6 and ±25% jitter. The rope squeak is kept.
   - The creak envelope is more peaked (vel^2.2).
   - Only the 2 nearest in-frame lifts play at full level. A swing or return plays at full level only if it is the nearest creak sounding at that moment. Every other creak is −16 dB. The brief asked for −10 dB, but at −10 the envelope spread stayed near 7 dB, short of the 12 dB target.
   - Swing and return strengths are 0.15 and 0.3.
   - Gains: G_CREAK 3.6 (on top of 1.6/max(1, d/8)) and G_WATER 2.6. These replace 1.6 / 3.5 because the creak model's RMS normalisation changed; the SFX-under-music target was matched by measurement.
   - The s3 duck is −2 dB.
   - The pour starts at spill-visible (u 0.622, from `life.js` `tilt > 0.3`) and lands √(2h/g) ≈ 0.29 s later. The flow fades between delay + 0.35·D and delay + 0.7·D.
2. **Retuning.**
   - The s5 pipe phrase now places B♭ at 44.5 (structural) and 47.5.
   - The harp plays F2–B♭2 fourths at 42 and 46 (ring 1.9 s).
   - The lyre B♭3 at 47.5 rings for 0.45 s.
   - An assert checks that every B♭ ends by 48.0. The trilled A at 48.0 is now the only pipe note on that onset, and an assert keeps pipe onsets unique.
3. **Birds.** Calls are panned through `project()` from the live fauna positions. Off-screen calls get gain 0.5–0.6, are low-passed at 2–2.5 kHz and are hard-panned to ±0.95.
4. **Climax.**
   - Tutti harp is 0.40 with a 45 ms sweep.
   - The lyre tutti moves to the "and" (38.0 and 40.0, amp 0.32), so the attacks don't stack. The following lyre fourth moves from 40.5 to 41.0.
   - Drum: the dum on each strum downbeat is 0.7. Slaps sit on 39.0 and 41.0.
   - The cymbal is +30 ms after the strum, with a softer strike transient.
   - A drone swell (0.95) carries the loudness without adding peaks.
   - Added a music-bus peak control (5 ms attack, 120 ms release, at the 99.6th percentile of the music's 10 ms peak envelope over 9–60 s).
   - The lyre attack is now 3 ms.
5. **Spectral balance.**
   - The pipe gets −3.5 dB at 450 Hz (Q 1) in s4 only, ramped over 27–28 s and 37–37.5 s.
   - The music bus gets a +2.5 dB high shelf at 6 kHz.
   - The music reverb's HF T60 is now 1.0 s.
   - The lyre brightness default is now 0.6.
6. **Smaller items.**
   - Two distant workers' calls on the grid at 20.0 (+0.3) and 24.0 (−0.2): glottal pulses with a rising-then-falling f0 (140–180 Hz) through o→e formants (650→560, 1050→1700, 2500 Hz), low-passed at 3 kHz. Each is about −32 dBFS while it sounds.
   - The master ceiling is −2.0 dBTP (limiter at −2.1).

## Caveats
- The climax is now limited ≤ 1.1 dB at the master, but the music-bus control still takes up to 3.0 dB on the 37.4–38.0 s transients (5 ms attack, so the attack transient itself passes). This misses the ≤ 2 dB target. Only about 0.6 s is affected, compared with 0.56 s of 1–5 dB master limiting before.
- The creak envelope spread is 11.4 dB, just under the 12 dB target.
- Scoops are now quiet (median −7 dB against music and ambience).
- The s4 500 Hz octave is still +5 dB re 1 kHz.

## Follow-up: scene-accurate shaduf, musician and bird positions

This follow-up uses the figures agent's new shaduf geometry and the flora agent's new positions.

New dumps:
- **`tools/shaduf_dump.mjs`.** It calls `people.js` `makeShaduf` with the same arguments as `main.js`, using the basins of `architecture.js` `buildWaterStair`. A DOM stub stands in for the canvas textures. It outputs the pivot `P`, `info.D`, `info.U`, the seed timing, and a sampled trace of the bucket and `spill.visible`. `audio.py` now places the following from this dump:
  - creaks at `P` (river shaduf: (−82.85, 4.0, −68.03));
  - the scoop and drips at `D` (xz) on the water surface;
  - pours at `U` (xz) on the upper tank's water (k=0: (−80.4, 0.75, −65.2)).
- **Phases from the trace.** Both phases are now measured from the trace rather than assumed:
  - spill visible at u 0.622–0.732;
  - the bucket enters the water at u ≈ 0.964.
- **Fall height** is `U.y − upper.y` = 0.4 m, so the water lands 286 ms after the spill starts.
- **Fallback.** The layout formula is kept only for when the dump fails. A `tools/shaduf_timing.json` file would still override it.
- **`tools/fauna_dump.mjs`** now also outputs:
  - the summit dove perches (with take-off times);
  - the sparrow spots;
  - the hoopoe at (24.5, walkY, −2.6);
  - the harpist (31.6, 2.55) and the lyre player (31.4, −2.55).

What uses the new positions:
- **Musicians.** In s5, lyre and harp notes are panned to the projected players: lyre −0.29 to −0.34, harp +0.22 to +0.26. The pans ease back to the score layout as the camera rises from 48.5 to 51 s.
- **Birds.** Laughing-dove calls come from doves still perched at that moment. Sparrow bursts in s5 come from their spots.

Measured on the final build (deterministic; a second render is bit-identical):

| Item | Value |
|---|---|
| Loudness / LRA / true peak | −16.0 LUFS / 6.1 LU / −2.1 dBTP |
| Per shot s1…s6 (LUFS) | −20.0 / −16.0 / −17.0 / −16.1 / **−14.3** / −15.6 |
| Short-term max | −12.8 LUFS at 37.6–40.6 s |
| Master limiter | max 1.1 dB |
| Music-bus peak control | max 2.9 dB at 37.42 s |
| Pour onset vs `spill.visible` rising edge | 12 pours, max \|Δt\| 5 ms. Pour source on `U` (0.00 m xz offset). |
| Shaduf pan vs three.js projection | 106/106 (max ΔNDC 0.097) |
| s3 SFX vs music | −3.0 dB |
| Creak 100 ms envelope spread | **14.7 dB** (the target of ≥ 12 is now met) |
| Creak lift SNR vs music + ambience | median −3.2 dB |
| Lyre pitch error | ≤ 0.01 c |


## Pass 4 (pass-3 review fixes 1, 3, 4, 5, 6 + the coordinator's fix 2; s5 split at 42.0)

**Cuts.** 42.0 is a hard cut (`XF[42.0] = 0.04`) between `s5a_reverse` (37.5–42.0, looking west) and `s5_summit` (42–48, looking east).
- Every pan follows the shot via `camera_dump.mjs`. The s5 musicians flip side at the cut: in s5a the lyre is at +0.21…+0.24 and the harp at −0.22…−0.20; in s5 the lyre is at −0.34…−0.31 and the harp at +0.24…+0.26.
- Doves and the hoopoe are panned per shot as well.
- The cut is marked musically by the harp F–B♭ strum, the retuned lyre phrase and a new soft dum (0.45), all landing on 42.0.

**Fix 1 (limiting).**
- `gain_curve()` is now shared by the music-bus control, the sfx-bus control and the master limiter, and works in dB:
  - look-ahead attack: max over ±look, then a centred ramp;
  - hold that looks back, i.e. starts at the peak (the old hold ran forwards, so gain reduction began before the peak);
  - linear release at 25 dB/s.
- An assert checks that the music-bus gain-reduction minimum falls between 6 ms before and 130 ms after the bus peak.
- Master: 2 ms look-ahead and a 40 ms hold, so recovery always takes ≥40 ms. Measured: max GR 1.54 dB, attack 1.9 ms, release 162 ms, steepest change 0.76 dB/ms.
- Music-bus peak control: 2.1 dB at 37.53 s, i.e. after the 37.5 tutti, not before it.

**Fix 3 (workers' calls).**
- Calls are at q(20.5) and q(23.0); the 23.0 lyre call was removed and its strum lowered to 0.2.
- Each call is spatialised to the nearest in-frame operator, using `stand` from people.js plus 1.6 m.
- Formant glides are smooth: 24 fixed filters with per-sample linear crossfade.
- tanh shaping lowers the crest factor.
- Gain is 0.3 (was 0.2) after compression, which is about +9 dB RMS.
- In-band SNR (300–3000 Hz) against everything else: +1.2 dB and +2.1 dB.

**Fix 4 (farewell).**
- The 52.0 dum is gone. From 51.5 the pipe is −1.5 dB.
- The arc is 1.05 → 0.95 (50.5) → 0.86 (53.5–55.3) → 1.0 at the 55.5 cadence.
- s6 is −17.3 LUFS.

**Fix 5 (drone and breath).**
- The drone is silent until 20.5 and fades in over 20.5–21.0. A soft harp D2 pedal sounds at 1.0 (ring 7.5) and 19.0.
- Shared breath gaps for both pipes, each about 0.3 s: 24.3–24.6, 27.65–27.95, 36.66–36.94, 42.6–42.9 and 51.5–51.8. An assert keeps them clear of pipe onsets.

**Fix 6 (500 Hz).**
- Music bus: −3.5 dB at 500 Hz (Q 0.75).
- Pipe: −4 dB at 460 Hz for the whole film. The pipe dominated this octave in every shot.
- The lyre body mode at 390 Hz drops to 0.5 and the harp box mode at 470 Hz to 0.15.
- The 500 Hz octave relative to 1 kHz, per shot:

| s1 | s2 | s3 | s4 | s5a | s5 | s6 |
|---|---|---|---|---|---|---|
| −0.6 | +1.1 | +1.3 | +1.7 | 0.0 | +2.2 | +2.0 dB |

**Fix 2 (s5 ensemble).**
- Pipe, drone, drum and cymbal are centred and form a separate group with music-IR mix 0.3. Lyre, harp and sympathetic strings use 0.15.
- Both groups get the same arc, EQ and bus gain.
- `build/music_cues.json` is written next to the wav. It holds 192 cues, `[{t, instr, deg, amp}]`, sorted by t, with instr one of harp, lyre, pipe or drum. Strums list each string at its swept time.

**Loudness.**
- Integrated −16.0 LUFS, LRA 4.6 LU, true peak −2.1 dBTP.
- Per shot (LUFS):

| s1 | s2 | s3 | s4 | s5a | s5 | s6 |
|---|---|---|---|---|---|---|
| −18.2 | −16.4 | −16.2 | −16.2 | −13.3 | −14.3 | −17.3 |

- s5a+s5 together: −13.8 LUFS, +2.4 LU over the next loudest shot.
