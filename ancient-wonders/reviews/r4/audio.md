# audio review — round r4

**Method.** I read the changed `audio/score.py` (commit 5f745e2) and `audio/synth.py` (unchanged since r3). I looked at all eight r4 contact sheets, plus full-size stills where the sound depends on what is visible: 03/2, 07/5, 02/4. I also read the 07 fire keyframes in `scenes/07_*.py`. Every r4 `score.wav` was analysed with read-only scripts in `/tmp/claude-0/s/435046331946/scratchpad/aud_r4/`. They measure:
- per-shot RMS and bands, plus 1 s loudness profiles
- K-weighted integrated loudness
- 20–140 Hz sub-bands, and HF (>3 kHz) peak and crest
- spectral tilt

I rebuilt every `TempoMap` from `shots.json` and measured the real per-beat tempo after the ramps. Spectral-flux onsets fall within ±10 ms of the grid in every shot except 07 `ignite`, where the fire masks them. I also regenerated each score with the master/write stubbed out, both with and without ambience. That gives music and ambience stems; they correlate 0.985–0.994 with the delivered WAVs.

**Mastering.** It is consistent across the set:
- RMS -18.5 dBFS everywhere
- integrated loudness -15.3 to -15.7 LUFS, a 0.4 LU spread
- peaks -1.7 to -3.1 dBFS, with no clipping
- loudness range 8.7–11.4 dB
- stereo correlation 0.77–0.90

**Verified fixed (toolkit).** Ambience values now accept in-shot keyframes. The tempo map now uses half bars, searches for the film tempo and ramps between shots. Cuts land on beat 1 with no stub bars in 01, 06, 07 and 08. The oil-lamp bed is separate from `fire`. The 07 whoomp is in.

## 01 Great Pyramid — score 8/10
r3: metre FIXED: exactly 60 bpm, 0 % stretch, whole and half bars in every shot. `haulers` chant lock NOT fixed. `slope` steps NOT fixed.
- [minor] Shot 3 `haulers` (18–30 s): `haul_chant` still has `period=2.5`, so a call comes every 1.25 s against a 1.000 s beat. The pulling chant drifts against the music for the whole shot. FIX: in `make_bed('chant')` call `S.haul_chant(dur, 1.0, period=2.0)` and set its `t0 = 0.0`. The 01 grid is exactly 60 bpm and starts on whole seconds, so every call then lands on a beat.
- [minor] Shot 5 `slope` (40–48 s, stills 5/0016–0177): four men walk 3–6 m from the camera in silence. FIX: add `steps=0.04` to `'slope'`.

## 02 Hanging Gardens — score 7.5/10
r3: tempo lurch PARTLY fixed. The map is now 64 bpm, but the real beats run 58.4–69.9 bpm (±9 %) and ramp inside every shot. The `gallery` creak, with keys, and `lamps=0.02`: FIXED.
- [major] The music climax lands in the corridor, not on the gardens. Music stem RMS: `reveal` (16–29 s) -18.1 dB, `gallery` (29–38 s) -15.7 dB. The gallery melody sits in the upper octave: 400–800 Hz is +6 dB against `reveal`, with partials at 586, 662, 744 and 773 Hz. A narrow vaulted passage is the loudest moment of the film. FIX: add a per-shot music trim (see cross-cutting) with `mus_trim={'gallery': -4.0}`. Or set `settle=0.6, settle_at=(5.0, 3.0)`, so the level falls from 27 s.
- [minor] `dusk` (51.5 s) re-swells: the cut jumps +7.1 dB and the music sits at -17 dB at 52–54 s, louder than `terrace` and `rack`. The closing view should resolve. FIX: the `settle` above also covers this, or use `mus_trim={'dusk': -3.0}`.
- [minor] The creak reaches 0.14 only at 9.0 s, the last frame. The shaduf is visible from 7.2 s. FIX: `creak=[(0,0.06),(7.0,0.06),(7.8,0.14)]`.

## 03 Statue of Zeus — score 6.5/10
r3: climax FIXED (`reveal` is now the peak at -15.7 dB, and `detail` sits 3.4 dB below it). Oil lamps FIXED (own bed, no crackle). Paeonic metre and tempo: WORSE.
- [major] The tempo lurches badly. The cut now adds a 6 s `threshold` shot, and the search hit its ±15 % limit (maxdev 0.147). Real beats run 63 → 76 bpm across `east_front`, 86 bpm at the start of `threshold`, then 65.5 bpm in `pool`. That is +26 % against the film tempo and up to 13 % from one beat to the next: within 15 s the music rushes and then drags. FIX in `TempoMap`: for meter 5, allow both complete groups as the half bar: `half = {5: (2, 3)}`, with `allowed |= {k*5+2, k*5+3}`. With that, 03 lands at 68.7 bpm with a max stretch of 3.1 % (beats 10, 7, 10, 13 and 8; `threshold` = 5+2).
- [minor] Interior crowds are treated as exterior. `crowd` is not a room bed, so inside the cella it goes through `lp 400 × 0.13` and is effectively muted. Interior ambience is -48 to -52 dB, 30 dB under the music. `closing` (50–60 s, 7/0020–0221: worshippers with raised arms) has no sound from them at all. FIX: `room_beds={'crowd'}` for 03, `closing: crowd=0.05` (a low prayer murmur), and `reveal: crowd=0.02`. Add a room-tone bed `noise_bed(dur, 60, 400, 0.02)` to all interior shots.
- [minor] `east_front` has `fire=0.05`, but no fire is visible (2/0018). The crackle is unmotivated. FIX: `fire=0`. The camera also cranes up to the pediment (2/0108, 0199: no people in frame). FIX: `crowd=[(0,0.08),(4,0.05),(9,0.03)]`.
- [minor] `valley` is a high aerial, yet it inherits `crowd=0.05` from `'*'`. FIX: `'valley': dict(crowd=0.0)`.

## 04 Temple of Artemis — score 7.5/10
r3: tempo PARTLY fixed. The map is 64 bpm (6.7 %), but the ramp rescale pushes the real beats to 57.9–71.6 bpm (-10 %/+12 %): `reeds` decelerates 71.6 → 62.7 inside a 7 s shot. The `sekos` → `dusk` jump is NOT fixed: still +4.4 dB, with ambience going from -53 to -32 dB in under 2 s and frogs still at 0.10.
- [minor] `dusk` (51 s): music sits at -22 dB in the last 2 s of `sekos`, then jumps to -16 dB on the cut. Ambience rises 20 dB at the same moment. FIX: `dusk: frogs=0.06, cicadas=0.03`. Give `shot_env` a per-cut `xfade` override, `xfade={'dusk': 1.2}`. Use `mus_trim={'dusk': -2.5}`.
- [minor] Tempo: with a wider search, 83.5 bpm gives a max stretch of 4.4 % (see cross-cutting).

## 05 Mausoleum — score 7.5/10
r3: tempo PARTLY fixed (64 bpm, real 58.4–68.6, -9 %/+7 %, with ramps inside each shot instead of steps). `sunset` settle PARTLY fixed: the shot average is now -18.4 dB against -15.5 dB for `quadriga`, but its first 3 s (52–55 s) still play at -14 to -16 dB, as loud as the climax.
- [minor] FIX: `settle=0.5, settle_at=(3.0, 4.0)` (hero 46 → the fall starts at 49 s).
- [minor] `propylon` (17–25 s, 3/0016–0177: a slow procession of dark-robed mourners): `chisel=0.04` taps through it. No mason is visible. FIX: `propylon: chisel=0.0`. Add `steps=0.05` for the procession.

## 06 Colossus of Rhodes — score 8/10
r3: coda rumble FIXED (`coda_rumble=(0,0)`; `coda` is now a calm -23.7 dB). Coda crowd PARTLY fixed (0.03, but no low-pass). Keleustes PARTLY fixed (`lp 1500`, but no extra wet). Metre FIXED (71.6 bpm, max 4.5 %, every shot a whole bar or a 5+3).
- [minor] `coda` crowd: the people are 30–150 m below a high camera (7/0016). FIX: route it through `S.lp(..., 1000)`. Simplest is a `crowd_far` bed kind = `lp(crowd, 1000)`, used here and in 08 `closing_crane`.
- [minor] The `predawn` keleustes is still dry, against a 300 m-distant ship. FIX: send the `keleustes` bed through `apply_reverb(…, reverb_ir(1.2, 0.04, 3000), 0.35)` before mixing.

## 07 Lighthouse of Alexandria — score 8/10
r3: the ignite fire FIXED. The audio keys (0.6 s → 0.02, 1.7 → 0.1, 4.0 → 0.25) track the scene's `fire=[(14,0),(40,0.3),(95,1.0)]`, and the whoomp lands at 37.6 s on frame 14. The pre-ignite hole is FIXED and now moot. Stub bars FIXED (69.2 bpm, max 3.9 %).
- [minor] `beacon` (44–51 s, 6/0014–0155) is a view from the sea at night, with the tower about 1–2 km away. `fire=0.08` puts the fire's crackle in the viewer's ear from across the harbour. FIX: `beacon: fire=0.0, water=0.08`, plus a soft hull creak for the foreground ship (`creak=0.03`). `night_arc` is high above the lantern: `fire=0.02`.
- [minor] `ignite` HF peaks reach -8 dBFS above 3 kHz, the hottest of the set. These are the `fire` cracks, see cross-cutting.

## 08 Walls of Babylon — score 7.5/10
r3: climax FIXED: `gate_reveal` -15.7 dB, `glaze_macro` -18.3 dB, with drone and lyre only there via `perc_off`. Kettle PARTLY fixed (75 Hz, gain 0.18, hp 45, and `closing_crane` removed from `processional`). `closing_crane` crowd low-pass NOT fixed.
- [minor] The sub swell is still there: in `lions`, 45–60 Hz sits at -21 dB relative to the shot's total energy. The other 55 shots of the set measure -28 to -48 dB. The cause is the `swell_into` lilissu roll: 14 hits of `drum(60, kind='kettle')` with no high-pass, gains up to 0.21, at 23.4–25 s. FIX: in the swell loop use `S.hp(S.drum(90, 0.5, kind='kettle', damp=0.5), 60)` and cap the gain at 0.15. The 75 Hz downbeat kettle needs `hp(..., 55)` with order 4; the current order-2 filter at 45 Hz is too gentle.
- [minor] `lions` and `gate_reveal` show hundreds of people lining the processional way (3/0108–0199). Yet the crowd bed sits 9 dB under the music (ambience -28 dB against music -19.4 dB). FIX: `crowd=0.22` in `lions` and 0.2 in `gate_reveal`, with a few acclamation swells: a `scatter_events` of `crowd` bursts at a rate of 0.15/s.
- [minor] `closing_crane` crowd: use `crowd_far` (lp 1000), as in 06.

## Cross-cutting issues (toolkit-level)
- [major] **`TempoMap` 5/8 half bar and ramp rescale.** `half={5:3}` alone cannot fit short shots, and it failed in 03. The ramp then rescales the whole shot (`d *= L/d.sum()`), which pushes the early beats away from the nominal tempo (04 `reeds` +12 %). FIX:
  1. For 5/8, allow both 2 and 3 as the closing group.
  2. Widen `search` to 0.25 (04 → 83.5 bpm, 4.4 %).
  3. Ramp symmetrically across the cut: the last 2 beats of shot j and the first 2 of shot j+1 meet at the mean tempo. Shot j's earlier beats then stay at their own tempo.
  4. Assert `max per-beat deviation ≤ 6 %` after the ramps, not before.
- [minor] **No per-shot music trim.** The intensity curve is global, so one loud phrase can steal the climax (02 `gallery`, 02 `dusk`, 04 `dusk`). FIX: `mus_trim={shot: dB}`. Build it with `shot_env(shots, [10**(mus_trim.get(nm,0)/20) for nm in names], n, xfade=1.0)` and multiply it into `mus` before the reverb.
- [minor] **`fire` crackle is still clicky.** `synth.fire` is unchanged: 12 cracks/s, high-passed at 1.5 kHz with a 2 ms decay. It gives HF peaks of -8 dBFS in 07 `ignite` and -13 dBFS in 04 `altar`. FIX: rate 6, decay 4 ms, `lp 7000` on each crack, and an amplitude spread of `RNG.uniform(0.3, 1.0)` per crack.
- [minor] **Spectral tilt is unchanged.** 120–500 Hz sits 13.3–14.7 dB above 2–6 kHz in 03, 04, 05 and 06, against 8.3–9.5 dB in 01, 02 and 07. The Greek films sound dull next to the Egyptian and Babylonian ones. FIX, as in r3:
  - kithara body resonance 250 → 200 Hz at 0.4
  - lyre body resonance 300 → 240 Hz at 0.35
  - `mus + 0.9*hp(mus, 2200)` for 03, 05 and 06
- [minor] **Master.** There is no dither: `write_wav` still truncates. The "limiter" in `master` is a static tanh waveshaper above -6 dBFS, so 0.02–0.11 % of samples are distorted instead of gain-reduced. FIX:
  - TPDF dither, `x += (rng.random(n)-rng.random(n))/32768`, before the cast
  - replace the waveshaper with a 5 ms-lookahead gain limiter, or lower `target_rms` by 1 dB so that the peaks clear the knee.
- [minor] **No `crowd_far` or room-tone bed kinds.** Distant crowds (06 coda, 08 crane) and interior people (03) have nothing suitable. FIX: add `crowd_far` (lp 1000, -3 dB), `murmur` (a crowd routed as a room bed) and `roomtone` (60–400 Hz noise, 0.02).

| Film | r3 | r4 |
|---|---|---|
| 01 Great Pyramid | 7.5 | 8 |
| 02 Hanging Gardens | 7 | 7.5 |
| 03 Statue of Zeus | 6.5 | 6.5 |
| 04 Temple of Artemis | 7.5 | 7.5 |
| 05 Mausoleum | 7 | 7.5 |
| 06 Colossus of Rhodes | 6.5 | 8 |
| 07 Lighthouse of Alexandria | 7.5 | 8 |
| 08 Walls of Babylon | 6.5 | 7.5 |
