# audio — round r6 review

**Method.** I read the round-6 score commit (0a89262: `audio/score.py` +40/−24, `audio/synth.py` master, `write_wav` and `fire`) and looked at all eight r6 contact sheets. `shots.json` is unchanged from r5 in every film. Each `reviews/r6/NN/score.wav` was analysed with the venv Python (scripts in `/tmp/claude-0/s/435046331946/scratchpad/aud_r6/`):
- per-shot RMS in four bands, and the level jump 0.5 s either side of each cut, plus a 0.2 s profile around suspicious cuts
- 4× oversampled true peak, a 3 s short-term loudness range, and stereo correlation
- energy below 70 Hz, HF (>3 kHz) peak and crest with its source located, and spectral tilt (120–500 Hz against 2–6 kHz) for the mix, the music and the ambience separately
- the `TempoMap` rebuilt from `shots.json`, and spectral-flux onsets against the grid

I regenerated every score as full and music-only stems with `master` and `write_wav` stubbed out. The stems correlate 0.987–0.993 with the delivered WAVs. I then ran the new `S.master` on the pre-master mix to measure the limiter's actual gain reduction.

**Set-wide results.**
- **Levels:** RMS −18.5 dBFS everywhere. True peak −1.45 (08) to −3.0 dBTP. No clipping, and no samples above −3 dBFS beyond 0.001 %. LRA 4.8–7.9 dB. Stereo correlation 0.77–0.90.
- **Limiter:** it is now a real gain limiter and is transparent. It acts only in 05 (0.45 dB, one event), 07 (0.2 dB) and 08 (1.8 dB for 9 ms, at a pre-limit peak of +0.3 dBFS).
- **Sync:** onsets fall within ±10 ms of the grid in every shot of every film, and every cut lands on a downbeat.
- **Tempo:** 01 and 04 run at exactly 60.0 bpm, and 02 at 66.7 (±3.5 %). 03 sits at ±4 %, 07 at +5 % and 08 at ±4 %.

## 01 Great Pyramid — score 8.5/10
r5: no film-specific items. Nothing changed and it is still clean: the `haulers` chant lag is −10 ms and the alignment ratio is 35.5.
- Cross-cutting items only.

## 02 Hanging Gardens — score 8.5/10
r5 status:
- Tempo swing FIXED. `meter=2` gives 66.7 bpm, 64.4–69.0, with a max step of 3.5 %. `terrace` no longer drops to 58.
- Shaduf creak FIXED: `(7.0,0.06),(7.8,0.14)`.
- Gallery ambience PARTLY fixed.
- [minor] **Gallery (29–36 s) is still nearly silent under the music.** With `room=0.05` and `steps=0.07`, the ambience measures −41/−42 dB a second against music of −20 to −25 dB, still 17–20 dB under. The interior muffle (`lp 400 ×0.13`) also removes the cascade. A woman walks past with a jar at 4/0108, but on TV speakers her steps are inaudible. FIX: `gallery: room=0.09, steps=0.10, lamps=0.03`, which brings the room up by about 5 dB.

## 03 Statue of Zeus — score 8/10
r5 status:
- `valley` crowd FIXED: `crowd=0`, ambience −33.9 dB.
- `east_front` taper FIXED.
- `reveal` crowd FIXED (0.04).
- `closing` crowd PARTLY fixed.

Issues:
- [minor] **`closing` (50–57 s): the worshippers are still about 16 dB under the music.** Raised arms fill the lower third of the frame (7/0020–0221). The crowd now rises from 0.08 to 0.12, giving ambience −33/−34 dB a second against music −16 to −18 dB. That is a 3.5 dB gain, but the crowd still reads as faint reverb. FIX: `closing: crowd=[(0,0.12),(3,0.18)]`, plus a `mus_trim={'closing': -1.5}`.
- [minor] **Still the dullest score of the set.** Music tilt is 14.4 dB, against 10.5–10.7 in 01, 02 and 07. See cross-cutting.

## 04 Temple of Artemis — score 8/10
r5 status:
- `dusk` FIXED. Frogs ramp 0.03 → 0.07, `crowd_far` 0.04 and `fire` 0.02 are in. Ambience goes −41 → −38 → −34 dB over 50–52 s with no slam, and the mixed cut is −1.8 dB.
- `sekos` FIXED: `steps=0`, `room=0.05`.
- Tempo FIXED: `meter=2` gives exactly 60 bpm with 0 % deviation.

Issues:
- [minor] **The spectrum got duller.** Mix tilt went from 11.9 to 13.7 dB, and music tilt is 14.4, the same as the other Greek films. 04 is the only Greek film that did not get `air=0.9`. With lighter alternate-bar drums under 2/4, less HF is left. FIX: add `air` to 04 together with the cross-cutting body fix.

## 05 Mausoleum — score 8.5/10
r5 status:
- `sunset` FIXED: the trim is −3 dB. Sunset music is −21.2 dB against `quadriga` at −17.5, and the cut into `sunset` is now −1.3 dB (was +2.7).
- `propylon` chisel FIXED.
- `quadriga` wind FIXED: ambience −25.6 dB (was −22.3).
- `avenue` hooves FIXED (0.03).
- The +7 dB jump into `frieze` at 25 s is a 1 s phrase-end breath (music falls to −28 dB at 24.8 s), followed by a downbeat. The mixed level is steady at about −17.5 dB on both sides, so it is correct articulation, not a level step.

Issues:
- [minor] **The tempo drags through the hero.** The tempo map gives 53.3 bpm nominal, but `orbit` runs 52.6 → 51.0, `quadriga` 53.6 → 51.4 and `sunset` 49.7 → 47.5 (−11 %). The closing ritardando is acceptable. The sag under the quadriga hero (46 s) is not. FIX: `meter=2`. That gives exactly 60.0 bpm with 0 % deviation, a steady funeral pace; keep the tympanon on alternate bars as in 02 and 04.
- [minor] **Spectral tilt** (music 14.3 dB): see cross-cutting.

## 06 Colossus of Rhodes — score 8.5/10
r5 status:
- Coda `crowd_far` FIXED.
- Keleustes reverb FIXED (`apply_reverb(…1.2 s…, 0.35)`).
- Coda bass drone FIXED. In the coda, 60–90 Hz fell from −4.6 to −13.0 dB of the shot's energy. The spectral peak moved from 82 Hz to 164 Hz, and the 4-3-2-1 kithara figure lands on the final at +5.5 s.
- Tempo NOT fixed.

Issues:
- [minor] **Tempo is still ±6 %.** The film runs 72.0 bpm, with `sunrise` at 68.0 and `harbour`/`crown` at 76.6. FIX: `bpm=87`. Through the actual `TempoMap` that gives 88.8 bpm, range 85.2–92.7 (±4.3 %), and a max step of 2.9 %.
- [minor] **Spectral tilt** (music 14.4 dB): see cross-cutting.

## 07 Lighthouse of Alexandria — score 9/10
r5: `ignite` HF crest FIXED. The HF peak fell from −8 to −11 dBFS and the crest from 24 to 20 dB; the softer `fire` cracks now sit under the hydraulis. Cut jumps of +6.7 dB (music entry at 9 s) and +6.4 dB (`ignite` flare at 37 s) are intended. Tempo is 66.7 bpm, at most +5 %.
- No issues left in this dimension.

## 08 Walls of Babylon — score 8.5/10
r5 status:
- `closing_crane` `crowd_far` FIXED.
- Acclamation PARTLY fixed. `cheer=0.2` was added to `gate_reveal`, but it does not do what the note says.

Issues:
- [minor] **There is no acclamation on the gate reveal cut.**
  - The `cheer` bed is `scatter_events(dur, 0.15, …)`, which places its first event at an exponential random time over the whole 60 s, not at the cut. Only the bursts that happen to fall inside 25–35 s survive the shot envelope.
  - Measured result: ambience rises from −26 to −23 dB once, around 27.6–28.4 s, and nothing happens at 25.0 s.
  - Each burst is also scaled by `uniform(0.4,1.0)`, so it lands at +1 to +3 dB rather than the intended +6 dB.
  - FIX: make the kind deterministic, `if kind=='cheer'`, with a burst at the shot start and then every 3.2 ± 0.6 s. Either add a `make_bed(kind, dur, t0)` argument, or compute the bursts inside the shot loop. Set `cheer=0.35`.
- [nit] The kettle cue at about 36.3 s (`glaze_macro`) is the HF peak of the film: −8 dBFS, 24 dB above the local HF level, 100 ms long. It is musical rather than a click, but `cymbal`/kettle gain −2 dB would sit better against the quiet macro shot.

## Cross-cutting issues (toolkit-level)
Fixed since r5:
- **Master: FIXED.** The look-ahead gain limiter is transparent (at most 1.8 dB of gain reduction, in one 9 ms event in 08), the ceiling holds at ≤ −1.45 dBTP, and TPDF dither is added before rounding.
- **`synth.fire`: FIXED** (6/s, 4 ms decay, lp 7000, varied gain).
- **`crowd_far`: FIXED,** and used in 04, 06 and 08.
- **2/4 metre: FIXED** for 02 and 04. It should also be used for 05, and `bpm=87` for 06; see those films.

Still open:
- [minor] **Greek films are still audibly duller: PARTLY fixed.**
  - `air=0.9` raises the >2.2 kHz shelf by only about 1.5 dB. Music-only tilt is 14.3–14.4 dB in 03, 04, 05 and 06, against 10.5–10.7 in 01, 02 and 07. Whole-mix tilt is 14.0, 13.7, 13.0 and 13.5, against about 9.5–9.9.
  - The cause sits at the source: the `kithara` body in `synth.pluck` is `resonator(y,250,4,0.6) + (700,5,0.4) + (1800,7,0.2)`, which is low-heavy, and it was not touched.
  - FIX:
    - `kithara`: `0.55*y + resonator(y,220,4,0.4) + resonator(y,700,5,0.35) + resonator(y,2400,7,0.3)`
    - `lyre`: `resonator(y,240,5,0.4)`, with the 2400 Hz gain at 0.22
    - for kithara/lyre plucks in these films, raise `bright` by 0.15
    - `air=1.1` for 03, 04, 05 and 06
  - Target: music tilt of 11–12 dB.
- [minor] **The `cheer` bed's code and comment disagree** (see 08). The general point is that event beds which must sync to a cut need a deterministic first event. `scatter_events` should accept `first=0.0`.

| Film | r5 | r6 | Status | [major] left |
|---|---|---|---|---|
| 01 Great Pyramid | 8.5 | 8.5 | READY | none |
| 02 Hanging Gardens | 8 | 8.5 | READY | none |
| 03 Statue of Zeus | 7.5 | 8 | READY | none |
| 04 Temple of Artemis | 7.5 | 8 | READY | none |
| 05 Mausoleum | 7.5 | 8.5 | READY | none |
| 06 Colossus of Rhodes | 8 | 8.5 | READY | none |
| 07 Lighthouse of Alexandria | 8.5 | 9 | READY | none |
| 08 Walls of Babylon | 8 | 8.5 | READY | none |
