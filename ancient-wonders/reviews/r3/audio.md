# audio review — round r3

**Method.** I read the current `audio/score.py` and `audio/synth.py`, my r2 report, all eight r3 contact sheets, and full-size stills where sound depends on what is visible (04/6, 07/5, 06/7, 01/5–6, 02/4). I analysed every `reviews/r3/NN/score.wav` with read-only scripts in `/tmp/claude-0/s/435046331946/scratchpad/aud_r3/`. They measure per-shot RMS and bands, level jumps at cuts, 2 s loudness profiles, spectral tilt and peaks, sub-bass, and HF transients. I rebuilt each film's `TempoMap` from `shots.json` and checked it against the WAV: the spectral-flux onsets line up with the computed beats within ±10 ms in every shot of every film. So the WAVs match the source, and the shared grid works as intended.

**Verified fixed (toolkit).**
- **NaN and silence guard.** `nan_to_num` is applied per bed, and the `isfinite`/RMS assert is in place. 02 is now audible: RMS -18.5 dBFS, no artefacts.
- **One tempo map for all layers.** Ostinato, melody, chant and percussion now share one grid. The bar restarts on every cut, so every cut lands on beat 1 and no beat is truncated.
- **Per-film `room_beds`.** Done.
- **Gated room reverb.** `inn` is crossfaded with `ienv`, and `lead` is the same everywhere.
- **Drone on `fifth_degree()`.** Done.
- **Cue accents tied to each film's percussion.** Done.

Mastering is clean. RMS is -18.5 dBFS in all films. Peaks are -1.6 to -3.3 dBFS, with no clipping. Stereo correlation is 0.75–0.92. Loudness range is 7.7–10.8 dB. Files start and end on digital zero.

## 01 Great Pyramid — score 7.5/10
r2: sync/metre FIXED (onsets within 0/-10 ms). Jump at the 18 s cut FIXED (-0.4 dB, was +4.2). Hooves and steps removed from `silhouette`: FIXED.
- [minor] The metre is still uneven at the end of every shot. The 66 bpm tempo map gives 11, 13, 11, 9 and 10 beats per shot. Each shot therefore ends on a 3-, 1-, 3-, 1- or 2-beat stub bar, and at 30 s and 48 s a single orphan beat comes before the cut. FIX: `bpm=60`. Every 01 shot (10, 12, 10 and 8 s) then holds exactly 2.5, 3, 2.5 and 2 bars at a 0 % stretch, once half bars are allowed (see cross-cutting).
- [minor] Shot 3 `haulers`: the work chant repeats every 1.25 s (`period=2.5`), against a 0.923 s music beat, so the chant and the music never lock. FIX: pass `period=4*60/bpm` to `haul_chant`, so each call falls on every other beat. Or schedule the calls from the `TempoMap` the way the percussion is scheduled.
- [minor] Shot 5 `slope` (stills 5/0016–0177): four men walk past the camera at 3–6 m and make no sound. FIX: add `steps=0.04` to `slope`.

## 02 Hanging Gardens — score 7/10
r2: silent master FIXED (the `creak` clip, plus the guard). `gallery` opening up at 80 % FIXED. The r1 design can now be heard and works: the harp, the doves and the cascade, and `reveal` peaks at -16.8 dB as the hero.
- [major] The tempo lurches at the last cuts. The map runs 60 bpm for four shots, then 65.5 bpm for `rack` (+9 %), then 53.3 bpm for `dusk` (-19 % at 52.5 s). It also leaves stub bars at 7, 13, 9 and 10 beats. FIX: the half-bar `TempoMap` from the cross-cutting section. A film tempo of about 68 bpm keeps every shot within 5.5 %.
- [minor] Shot 4 `gallery` (stills 4/0018–0108) is a vaulted corridor with no machinery visible until the shaduf at 80 %. Yet `creak=0.16` plays as an in-room bed from the first frame. FIX: `creak=0.06` for the corridor, rising to 0.14 over the last 20 % (the same fraction as `interior_until`). Add `lamps=0.02` for the lit niche in 4/0018.

## 03 Statue of Zeus — score 6.5/10
r2: sync FIXED. Tympanon on the cuts replaced by krotala: FIXED. Exterior 1.6 s and interior 3.0 s reverbs: FIXED.
- [major] The paeonic metre and the tempo are still broken. The map gives 9, 7, 9, 10, 7 and 6 beats per shot, so the bars run 5+4, 5+2, 5+4, 5+5, 5+2 and 5+1. Five of the six shots end in a truncated 3+2 group. The tempo also swings 60 → 54.5 → 60 bpm (±10 %) at 33 s and 44 s. FIX: half-bar `TempoMap`, with h = 3 (the complete "3" group). About 66.5 bpm keeps every shot within 6.6 %.
- [minor] The climax comes 8 s late. The `reveal` shot (33–44 s, the statue unveiled) sits at -18.3 to -19 dB. `detail` (44–51 s) is the loudest stretch at -15.8 dB. FIX: `hero=34` and `settle=0.6`, so the music falls back after the reveal.
- [minor] Interior shots 3–7: `lamps` is the `fire` bed, high-passed at 900 Hz. It keeps fire's 12 cracks per second, so the oil lamps tick like a bonfire. HF transients reach -14 dBFS, with a 22 dB crest. FIX: give `lamps` its own bed with crackle rate 0.5/s and amp 0.3, plus a 200–600 Hz flutter.

## 04 Temple of Artemis — score 7.5/10
r2: sync FIXED. Room reverb gated, so the altar steps are now dry: FIXED. `forest` frogs 0 and bees 0.02: FIXED. The `sekos` torches item is moot: the stands in 6/0018–0199 are now unlit bronze, and `torches=0` matches the picture.
- [minor] Tempo steps of 68.6, 72, 70, 65.5, 66.7 and 70 bpm, with stub bars in shots 4, 6 and 7. FIX: the cross-cutting half-bar map.
- [minor] The cut from `sekos` to `dusk` at 51 s jumps +4.5 dB, because the exterior beds return at full level on the cut. FIX: `dusk` frogs 0.06 and cicadas 0.03, and `xfade=1.2` for this cut only.

## 05 Mausoleum — score 7/10
r2: semitone clash FIXED (the drone is now on P4, 219.5 Hz, the strongest line; 231.5 Hz is only a melodic degree). Melody entry delayed by one bar: FIXED (the jump is -0.1 dB). Frieze chisel removed: FIXED.
- [major] The tempo swings at every cut: 53.3, 60, 54.5, 60, 53.3 and 60 bpm, ±12 % every 7–11 s. The ostinato audibly speeds up and slows down. FIX: half-bar map with a film tempo of about 64 bpm (all shots within 6.8 %), and limit adjacent changes to 4 %.
- [minor] The aerial resolution at `sunset` (52–56 s) plays at -15.8 dB, as loud as the quadriga climax (-15.1 dB). FIX: `settle=0.5`.

## 06 Colossus of Rhodes — score 6.5/10
r2: paeonic metre PARTLY fixed. Cuts now fall on beat 1, but the shots end in 5+3, 5+3, 15+2, 5+2 and 10+2 bars, with tempo steps of up to 6.3 %. Coda rumble PARTLY: the gain was halved, but it still plays over the aftermath. Keleustes PARTLY: the gain is 0.05, but there is no distance filter.
- [major] Coda (52 s, stills 7/0016–0177: people walking around the fallen pieces). The rumble starts at 51.8 s and lasts 2 s. It puts 25–60 Hz at -36.6 dB, 25 dB above the bar before the cut. The debris crackle in it adds a burst of transients (28 detections at 51.8–53.6 s). It still says "the quake is happening now". FIX: `coda_rumble=(0.0, 0)`. Or start it at `coda_t-2.5` with length 2.3, so it dies before the cut as a memory.
- [minor] `coda` has no crowd, although dozens of people are visible. FIX: `crowd=0.03`, low-passed at 1 kHz.
- [minor] Keleustes in shot 1: the ship is about 300 m away. FIX: run the bed through `S.lp(...,1500)` and give it 0.2 extra wet reverb.
- [minor] Half-bar map. About 83 bpm with h = 3 keeps every shot within 3.6 %.

## 07 Lighthouse of Alexandria — score 7.5/10
r2: hydraulis drone now crossfades exactly at the ignite cut (36.5–37.5 s): FIXED. Hydraulis as lead from `ignite`: FIXED. Tempo stays at a constant 60 bpm.
- [major] `ignite` is the hero moment, and the sound does not follow the flame. The scene keys the fire at frame 14 = 0 (37.6 s), frame 40 = 0.3 (38.7 s) and frame 95 = 1.0 (41.0 s). The `fire=0.25` bed is at full roar from the J-cut at 36.7 s, 1 s before any flame exists and 4 s before the fire is full. FIX: let `amb` values be keyframe lists, e.g. `'ignite': dict(fire=[(0,0),(0.6,0.02),(1.7,0.1),(4.0,0.25)])` in seconds into the shot. Add an ignition "whoomp" (an 80–400 Hz noise swell, 0.4 s, gain 0.12) at 37.6 s.
- [minor] There is a 0.6 s hole (-23 to -24 dB, 6 dB down) at 36.4–37.0 s, just before the ignite cut. It works as a breath before the fire, so keep it, but make it deliberate: duck the music 4 dB from `late_t-0.6`. Also start the fire swell after the hole, not before it.
- [minor] The shots end in stub bars: 9, 9 and 7 beats in 4/4. The cross-cutting fix applies.

## 08 Walls of Babylon — score 6.5/10
r2: sync FIXED. `settle` and the lilissu roll plus cymbal into `gate_reveal`: FIXED (+4.1 dB on the 25 s cut). Kettle cue only on processional cuts: FIXED. `closing_crane` crowd 0.03: FIXED in level, but it is still not low-passed.
- [major] There is still no audible climax. The 2 s loudness stays on a -16.6 to -18.7 dB plateau from 16 s to 42 s. `glaze_macro`, an intimate single-dragon macro, is the loudest shot at -17.1 dB, against -17.4 dB for `gate_reveal`. FIX: `hero=29`, with `settle` starting at `hero+3` over 4 s. Add `perc_off={'glaze_macro'}`, so only drone and lyre play over the macro. The gate then stands out by about 3 dB.
- [major] Sub-bass is up 4 dB on r2 (sub<60 Hz -54.4 dB in the stats, the highest of the set by 10 dB). The <70 Hz band sits at -33 dB in `lions` and `gate_reveal`, only 15 dB below full band. The cause is a 55 Hz kettle with a 2.2 s tail on every bar at gain 0.3. FIX: kettle `f0=75`, gain 0.18, first-mode decay 0.9 → 0.5. High-pass the kettle at 45 Hz. Remove `closing_crane` from `processional`, so no kettle plays on the high aerial.
- [minor] `closing_crane` crowd: apply `lp 800` (distance).

## Cross-cutting issues (toolkit-level)
- [major] **`TempoMap` swaps truncated beats for truncated bars and tempo lurches.** Only 9 of 45 music segments hold whole bars. Tempo jumps between adjacent shots reach 18.5 % (02), 12.5 % (05) and 10 % (03). FIX, in `TempoMap.__init__`:
  1. Allow `nb = k*meter + h`, with h = 2 in 4/4 and 3 in 5/8 (a complete paeonic group). Place it as the shot's last bar.
  2. Pick the nb that minimises |stretch|.
  3. Add a per-film bpm search over ±15 % of `bpm` that minimises the maximum stretch. Results: 01 → 60 (0 %), 02 → 68 (5.5 %), 03 → 66.5 (6.6 %), 04 → 64 (6.7 %), 05 → 64 (6.8 %), 06 → 83 (3.6 %), 07 → 69 (4.7 %), 08 → 83 (3.6 %).
  4. Ramp the tempo linearly over the last bar when adjacent shots differ by more than 4 %.
- [major] **Ambience values are constant per shot.** They cannot follow an event inside a shot (07 fire ignition, 02 creak at the shaduf). FIX: accept `[(t_rel, value), ...]` keyframes in `amb` and interpolate them inside `shot_env`.
- [minor] **The `fire` crackle is clicky.** It uses 12 cracks per second, each 20 ms and high-passed at 1.5 kHz with a 2 ms decay. It drives HF crest factors of 18–22 dB (03 interior, 04 altar, 07 beacon). FIX: rate 6, decay 4 ms, and low-pass the cracks at 7 kHz.
- [minor] **The spectral tilt is unchanged.** 120–500 Hz sits 12–14.6 dB above 2–6 kHz in 03, 04, 05 and 06 (r2: 11–14.5 dB). Centroids are about 500–550 Hz. FIX: move the kithara body resonance from 250 to 200 Hz at gain 0.4, and the lyre's from 300 to 240 Hz at 0.35. Raise the 2.2 kHz presence lift to 0.9 in 03, 05 and 06 only.
- [minor] **No dither.** `write_wav` truncates to 16-bit. FIX: add TPDF dither (±1 LSB) before the cast.

| Film | r2 | r3 |
|---|---|---|
| 01 Great Pyramid | 6 | 7.5 |
| 02 Hanging Gardens | 1 | 7 |
| 03 Statue of Zeus | 6 | 6.5 |
| 04 Temple of Artemis | 6 | 7.5 |
| 05 Mausoleum | 5 | 7 |
| 06 Colossus of Rhodes | 6 | 6.5 |
| 07 Lighthouse of Alexandria | 7 | 7.5 |
| 08 Walls of Babylon | 6 | 6.5 |
