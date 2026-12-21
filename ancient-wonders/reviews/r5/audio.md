# audio — round r5 review

**Method.** I read the r5 score changes (commit 217162f: `audio/score.py` +74/−38 lines; `synth.py` changes only `haul_chant`). I looked at all eight r5 contact sheets, plus the full-size still 04/7_0108 (dusk altar). Each `reviews/r5/NN/score.wav` was analysed with the venv Python, using scripts in `/tmp/claude-0/s/435046331946/scratchpad/aud_r5/`. The analysis covers:
- per-shot RMS in four bands, and level jumps 0.5 s either side of each cut
- 4× oversampled true peak, and the fraction of samples above the −6 dBFS knee
- energy below 70 Hz and in sub-bands, HF (>3 kHz) peak and crest, spectral tilt (120–500 Hz against 2–6 kHz)
- the `TempoMap` rebuilt from `shots.json`, giving per-beat tempo after the ramps
- spectral-flux onsets against the grid

I also regenerated every score twice, full and music-only, with the master and write stubbed out. Those stems correlate 0.986–0.993 with the delivered WAVs. That gives music (M) and ambience (A) levels per shot; A is full minus music.

**Set-wide results.**
- **Mastering:** RMS −18.5 dBFS in every film; true peak −1.4 (08) to −3.2 dBTP; no clipping; LRA 8.5–10.6 dB; stereo correlation 0.77–0.90.
- **Sync:** onsets fall within ±10 ms of the grid in every shot of every film. Every cut lands on a downbeat.
- **Toolkit items now fixed:** 2- or 3-beat closing groups in 5/8, `search=0.25`, symmetric 3-beat ramps, deviation checked after the ramps, per-shot `mus_trim`, and the `room` bed with `room_beds`.

## 01 Great Pyramid — score 8.5/10
r4: `haulers` chant FIXED. `period=2.0, t0=0`; the flux lag in `haulers` is −10 ms and alignment is the strongest in the film (ratio 35.6). Calls fall on 18, 20, 22 s, with the heave in the picture. `slope` steps FIXED (0.05).
- No film-specific issues remain. Toolkit items are below.

## 02 Hanging Gardens — score 8/10
r4: gallery climax-theft FIXED: `gallery` M −20.8 dB against `reveal` −17.0. Dusk re-swell FIXED: `dusk` M −25.5 dB, with a gentle −2.5 dB cut. Creak timing NOT fixed (still `(7.2,0.06),(9.0,0.14)`). Tempo PARTLY fixed.
- [minor] **Tempo swings 67 → 58 → 66 bpm in 17 s.**
  - `gallery` (29–38 s) holds 67.2 bpm.
  - `terrace` (38–46 s) drops to 58.4 by its 3rd beat, then `rack` returns to 66.4.
  - That is a 13 % slow-down and speed-up between neighbouring shots. The ramps keep each beat-to-beat step under 4.6 %, but the slow-down is still audible.
  - FIX: set `meter=2` for 02. 2/4 bars fit every shot length. I ran this through the actual `TempoMap`: 66.7 bpm, body range 64.4–69.0 (±3.5 %), max step 3.4 %. The frame drum's 4-beat pattern can still accent every other bar.
- [minor] **Shaduf creak comes late.** It reaches 0.14 only on the shot's last frame, but the shaduf is visible from 7.2 s. FIX: `creak=[(0,0.06),(7.0,0.06),(7.8,0.14)]`.
- [minor] **Gallery ambience is too low.** It sits at −44 to −55 dB for 29–35 s, 25–30 dB under the music. The vaulted brick passage, with a woman carrying a jar (4/0108), sounds like a vacuum. FIX: add `room=0.05` to `gallery`, and raise its `steps` to 0.07.

## 03 Statue of Zeus — score 7.5/10
r4 status:
- Tempo lurch FIXED: 68.4 bpm, real 65.6–71.4 (±4 %), max step 3.8 %. `threshold` is 5+2 beats.
- `east_front` fire FIXED.
- Interior crowd and room tone PARTLY fixed. Interior A rose from −48/−52 to −37/−38 dB, but it is still 18–21 dB under the music.
- `valley` crowd NOT fixed. `east_front` crowd taper NOT fixed.

Issues:
- [minor] **`closing` (50–60 s): the worshippers are inaudible.** Raised arms fill the foreground (7/0020–0221). `crowd=0.05` gives A −36 dB against M −19 dB. FIX: in `closing`, set `crowd=[(0,0.08),(3,0.12)]` so the murmur swells as the camera rises. In `reveal`, set `crowd=0.04`.
- [minor] **`valley` (0–8 s) is a high aerial over empty hills.** It inherits `crowd=0.05` from `'*'`. FIX: `'valley': dict(crowd=0.0, birds=0.08)`.
- [minor] **`east_front` crowd stays at 0.08 as the camera cranes to an empty pediment** (2/0108, 2/0199). FIX: `crowd=[(0,0.08),(4,0.05),(8,0.03)]`.

## 04 Temple of Artemis — score 7.5/10
r4: `dusk` jump PARTLY fixed. The music trim is −1 dB, and the mixed cut is +2.5 dB (was +4.4). But ambience still steps from −55 to −33 dB within 1 s of the cut: frogs are 0.10 and there is no crossfade. Tempo IMPROVED: 68.3 bpm, 65.2–71.9 (±5 %).
- [minor] **`dusk` frogs and missing altar sound.**
  - Frogs and cicadas slam in on the cut.
  - The shot (7/0108, full size) shows about 40 worshippers and a lit altar fire 100–150 m away, but the shot has no crowd and no fire.
  - FIX: `dusk: frogs=[(0,0.03),(2.0,0.07)], cicadas=0.04`, plus `crowd_far=0.04` (see cross-cutting; or `crowd=0.03`) and `fire=0.02`.
- [minor] **`sekos` (42–51 s) plays footsteps (`steps=0.06`) in an empty cella** (6/0018–0199 show no one), and there is no room tone (A −47.9 dB). FIX: `sekos: steps=0.0, room=0.05`.
- [minor] **Tempo dips between `drums` and `forest`.** `drums` runs at 71.9 bpm and `forest` at 65.2 (−9 % in 4 beats). FIX: `meter=2` for 04. With every shot an integer number of seconds, that gives exactly 60 bpm and 0 % deviation, with the lyre phrases kept in 4-beat units. Alternatively, keep 4/4 and set `bpm=80`, which gives ±3.8 %.

## 05 Mausoleum — score 7.5/10
r4: nothing in 05's config changed. `sunset` settle NOT fixed. `propylon` chisel NOT fixed.
- [minor, close to major] **The closing shot is louder than the climax.**
  - `sunset` (52 s) opens at M −17/−16/−15/−15 dB for 52–55 s. That is the loudest music in the film: `quadriga`, the hero shot, runs −17 to −20 dB.
  - The cut into `sunset` jumps +2.7 dB.
  - FIX: `settle=0.5, settle_at=(3.0, 4.0)` (the fall starts at 49 s), or `mus_trim={'sunset': -3.0}`.
- [minor] **`propylon` (17–25 s) has chisel taps under a procession of mourners** (3/0016–0177), with no mason in sight. FIX: `propylon: chisel=0.0, steps=0.06`.
- [minor] **`quadriga` wind is the loudest ambience of the set.** `wind=0.25` gives A −22.3 dB, peaking at −22 dB at 48–49 s, only 4 dB under the music. It reads as noise over the hero moment. FIX: `wind=0.16`.
- [minor] **The `avenue` herd is silent** (2/0018–0199: about 10 goats or cattle near the camera). FIX: `hooves=0.03` (light, irregular).

## 06 Colossus of Rhodes — score 8/10
r4: nothing in 06's config changed. Coda `crowd_far` NOT fixed. Keleustes reverb NOT fixed. Tempo slightly WORSE than r4:
- r4: 71.6 bpm, max 4.5 %
- r5: 72.0 bpm, real 68.0–76.6 (±6 %). `sunrise` runs 68.0, `harbour` and `crown` 76.6.

Issues:
- [minor] **Coda crowd is too present.** The crowd sits 30–150 m below a high camera (7/0016), but it plays unfiltered. FIX: `crowd_far` (lp 1000).
- [minor] **The `predawn` keleustes is still dry.** FIX: run the bed through `apply_reverb(x, reverb_ir(1.2,0.04,3000), 0.35)`.
- [minor] **The coda lament is a bass drone.** In `coda`, the 60–90 Hz band holds −4.5 dB of the shot's total energy, peaking at 82 Hz: `reed(root/2)` at gain 0.16, plus one pluck at +1.2 s and then 6 s of drone. On TV or laptop speakers the coda drops out to wind. FIX in the coda branch of `compose`:
  - play the reed at `root` with gain 0.10, plus `root/2` at 0.06
  - add a three-note descending kithara figure (degrees 4-3-2-1 of dorian: A–G–F♯–E, 1.2 s apart), with the final pluck at +5.5 s
- [minor] **Tempo.** FIX: `bpm=87` in 5/8 gives a body range ±4 % with max step 3 %. Or accept ±6 %.

## 07 Lighthouse of Alexandria — score 8.5/10
r4: `beacon` fire FIXED (`fire=0.0`). `night_arc` fire 0.05 is acceptable: the lantern sits 30–60 m below the camera (7/0018). Tempo is good: 66.7 bpm, 66–70, max step 2.9 %.
- [minor] **`ignite` HF crest is still the highest of the set** (−8 dBFS peak above 3 kHz, crest 24 dB) from the `fire` cracks. See cross-cutting.

## 08 Walls of Babylon — score 8/10
r4: sub swell FIXED. In `lions`, 45–60 Hz is now −35 dB relative (was −21). Under 70 Hz `lions` measures −40 dB and `gate_reveal` −38, in line with 04 and 05. Crowd level FIXED: `lions` A −24.5 against M −17.2; `gate_reveal` A −22.7 against M −18.5. Acclamation swells NOT added. `closing_crane` `crowd_far` NOT fixed.
- [minor] **The crowd bed is a static wash.** Hundreds of spectators line the way in `lions` and `gate_reveal` (3/0108–0199, 4/0221), but nothing in the crowd rises to the music's swell into `gate_reveal`. FIX: in `gate_reveal`, `scatter_events` of 1.2 s crowd bursts (+6 dB, rate 0.15/s, first one at the cut, 25.0 s).
- [minor] **`closing_crane`: crowd 0.03 is unfiltered from about 150 m up.** FIX: `crowd_far`.

## Cross-cutting issues (toolkit-level)
- [minor] **Master: still no dither, and the "limiter" is a static tanh waveshaper.**
  - `write_wav` still truncates to 16-bit.
  - Above −6 dBFS, `master` applies the tanh curve: 0.04–0.17 % of samples are waveshaped (06 0.16 %, 07 0.17 %), not gain-reduced.
  - FIX: before the cast, `x += (rng.random(x.shape) - rng.random(x.shape)) / 32768` (TPDF).
  - Replace the tanh with a 5 ms-lookahead gain limiter (release 80 ms, ceiling −1.5 dBTP), or lower `target_rms` by 1.5 dB so the peaks clear the knee.
- [minor] **`synth.fire` crackle is unchanged.** It runs 12 cracks/s with a 2 ms decay, high-passed at 1.5 kHz, and peaks at −8 dBFS HF in 07 `ignite`. FIX:
  - rate 6/s
  - 4 ms decay
  - `lp 7000` per crack
  - per-crack gain `RNG.uniform(0.3, 1.0)`
- [minor] **Spectral tilt is unchanged.** 120–500 Hz sits 15.1 dB above 2–6 kHz in 03, 13.8 in 05 and 14.3 in 06, against 9.5–9.7 in 01, 02 and 07. The Greek films are audibly duller. FIX:
  - kithara body resonance 250 → 200 Hz
  - lyre body resonance 300 → 240 Hz
  - `mus = mus + 0.9*hp(mus, 2200)` for 03, 05 and 06
- [minor] **The `crowd_far` bed kind is still missing.** FIX: in `make_bed`, add `if kind == 'crowd_far': return 0.7 * S.lp(make_bed('crowd', dur), 1000)`, then use it in 04 `dusk`, 06 `coda` and 08 `closing_crane`.
- [minor] **`TempoMap` ramp side-effect.** The free beats absorb the time the ramp beats take, which pushes the shot body further from its own tempo (02 `terrace` 58.4 bpm, from a nominal 60). FIX: let `meter` be overridden per film by an `allow_2_4=True` that adds 2-beat bars, used for 02 and 04 (see above). Also add the spread of the body tempo, `max(lb)/min(lb)`, to the search key, with weight 0.5.

| Film | r4 | r5 |
|---|---|---|
| 01 Great Pyramid | 8 | 8.5 |
| 02 Hanging Gardens | 7.5 | 8 |
| 03 Statue of Zeus | 6.5 | 7.5 |
| 04 Temple of Artemis | 7.5 | 7.5 |
| 05 Mausoleum | 7.5 | 7.5 |
| 06 Colossus of Rhodes | 8 | 8 |
| 07 Lighthouse of Alexandria | 8 | 8.5 |
| 08 Walls of Babylon | 7.5 | 8 |
