# audio review — round r2

**Method.** I read the rewritten `audio/score.py` and `audio/synth.py`, my r1 report, the r2 contact sheets and `shots.json`. I also ran a read-only analysis of each `reviews/r2/NN/score.wav`: per-shot RMS and band levels, level jump at each cut, spectral tilt and peaks. From the source I computed the beat-grid phase at every cut. Scripts are in `/tmp/claude-0/s/435046331946/scratchpad/aud_r2/`.

**Changes verified as working.**
- **Reverb gain fix.** Stereo correlation is now 0.77–0.89 (r1: 0.12–0.16, and -0.02 in 03). The mix is mono-safe.
- **Soft-knee limiter.** Only 0.01–0.11 % of samples are above the -6 dBFS knee. Peaks are -1.9 to -3.4 dBFS, with no clipping. RMS is -18.5 dBFS in all seven films that rendered.
- **Ostinato and cadence.** `fifth_degree()` makes them use the mode's real P5 or P4.
- **Entry and climax.** Music enters on the first cut, and `hero` is set per film.
- **Per-shot ambience with J-cuts.** It works and broadly follows the picture.
- **Interior muffling.** It works in 03: the air band drops from about -38 to -42 dB outside to -45 to -48 dB inside.

## 01 Great Pyramid — score 6/10
r1: frame drum removed (FIXED). Hauling chant and per-shot chisel (FIXED). Pentatonic M6 bug (FIXED). Memet beating unison (FIXED). Ibis on the flood (FIXED).
- [major] Shots 4–6: the re-phased beat grid moves the ostinato and percussion against the melody. `beat_grid()` re-phases only the strings and percussion. The melody and the chant stay on the grid that starts at entry. After the cuts at 30, 37 and 45 s, the two layers are 181, 90 and 181 ms apart, which sounds like two bands not playing together. The bar counter `b % meter` is also never reset, so cuts land on beats 2–4. The last beat before each cut is shortened to 0.2–0.8 of a beat. FIX: see cross-cutting (per-shot tempo stretch).
- [minor] Shot 3 `haulers`: the level jumps +4.2 dB at the 18 s cut. Two things enter at once: the chant at 0.16 and the intensity ramp. FIX: chant at 0.12, with a 1.5 s fade-in starting at the J-cut.
- [minor] Shot 6 `silhouette`: there are hooves and steps (0.03 each), but no animals or people are in frame. FIX: remove both and keep wind and kites.

## 02 Hanging Gardens — score 1/10
r1: the redesign of interior, windlass creak, cascade, doves and harp is FIXED in CFG, but none of it can be heard.
- [blocker] **`score.wav` is completely silent** (all 2 880 000 frames are zero; RMS is -inf in `audio_stats.json`). Root cause, confirmed by calling `make_bed('creak')`: in `synth.creak()`, the expression `np.sin(np.pi*t/t[-1])**0.7` evaluates sin(π) ≈ -1e-16 on the last sample. A negative number raised to a fractional power gives NaN. The NaN spreads through the reverb and `master()`, and `write_wav` then writes zeros. FIX: `np.clip(np.sin(...), 0, 1)**0.7`. Also add `assert np.isfinite(mix).all()` in `compose()`, and make the stats step fail when RMS is -inf.
- [minor] Shot 4 `gallery`: the shot ends outside, at the shaduf (still 3), but the whole shot is marked interior, so the end is muffled. FIX: move the cut, or make the interior envelope end at about 80 % of the shot.
- The design cannot be judged until the film is re-rendered. On paper it is good: harp, `babylonian_b`, a 0.4 Hz creak, doves, cascade, and `hero=22` inside `reveal`.

## 03 Statue of Zeus — score 6/10
r1: interior hush and room reverb (FIXED). Reed drone (FIXED). Washy reverb (FIXED). Krotala in place of tympanon (PARTLY: a tympanon still sounds on every cut, see below).
- [major] Metre and sync: 5-beat paeonic metre at 58 bpm. The ostinato is offset from the melody by 206, 34, 172, 206 and 68 ms after the cuts at 17, 24, 33, 44 and 51 s. The 3+2 grouping restarts in mid-group at every cut (bar positions 4, 1, 0, 1, 3). This is the worst case of the sync bug.
- [minor] `cue='soft'` puts a 70 Hz tympanon thump on every cut. That reintroduces the drum r1 objected to. FIX: a krotala click, or no cue accent, for 03.
- [minor] The music reverb is 3.0 s for the whole film, including the exterior shots 1–2. FIX: about 1.6 s outside. Use the long IR only inside.
- [minor] Shot 2 `east_front` has altar fire but still no oxen. Optional.

## 04 Temple of Artemis — score 6/10
r1: female chorus (FIXED). Altar fire in shot 3 (FIXED). Facade swell at about 24 s (FIXED: `altar` is the loudest shot at -16.5 dB). Cicadas and cymbal (FIXED). Torch-lit sekos (PARTLY fixed; see the next item).
- [major] Shot 6 `sekos`: the torch `fire` is treated as an exterior bed. On the interior shot it is low-passed at 400 Hz and set to ×0.13, so the crackle (above 1.5 kHz) is lost, and the torches visible in stills 6/0018–0199 make no sound. FIX: add a `torches` kind and put it in `INTERIOR_BEDS`, or let CFG declare `room_beds` per film.
- [major] Sync bug: offsets of 58, 205, 58, 29 and 205 ms after the cuts, with truncated beats down to 0.2 of a beat at 51 s.
- [minor] The room IR (2.6 s, wet 0.35) applies to the `inn` bus for the whole film. As a result the outdoor altar steps in shot 3 sound as if they were in a stone hall. FIX: `inn = inn*(1-ienv) + reverb(inn)*ienv`.
- [minor] Shot 5 `forest` (inside the pteron): frogs, bees and cicadas from the default bed continue. FIX: frogs 0 and bees 0.02 there.

## 05 Mausoleum — score 5/10
r1: ostinato and cadence tritone (FIXED). Surf replaced by water lapping and summit wind (FIXED). Female voice (FIXED). Distant taps (FIXED). Bottom-heavy mix (PARTLY: 120–500 Hz still sits 12.5 dB above 2–6 kHz).
- [major] A semitone clash is still there. The drone always plays root plus a pure P5 (247.2 Hz). Mixolydian has no P5: the melody's degree 4 is the diminished fifth, 231.5 Hz. 231.5 Hz is still the third-strongest line in the film, sounding against the drone fifth. FIX: build the drone on `fifth_degree(mode)` (P4 = 219.7 Hz for Mixolydian), not on a hard-coded `PY['P5']`.
- [major] Sync bug: offsets of 107–178 ms after every cut.
- [minor] The cut from `harbour` to `crane` at 8 s jumps +3.7 dB. Music entry and the end of gulls 0.12 coincide. FIX: start the melody 1 bar after the cut. The drone and strings can enter on the cut.
- [minor] Shot 4 `frieze` close-up: chisel taps read as carving in progress on a finished, painted frieze. FIX: keep the taps only in the wide shots 2–3 at 0.03, panned far away.

## 06 Colossus of Rhodes — score 6/10
r1: salpinx limited to calls on harmonics 2, 3 and 4 at 43 s (FIXED). Oars only in shots 1 and 3, with keleustes (FIXED). Lament coda (FIXED). 5/8 metre (FIXED in source).
- [major] The paeonic metre is broken at the cuts. Bar positions at the cuts are 2, 1, 0 and 3. The melody is offset by 83–166 ms, and the beat before the cut at 36 s is cut to 0.2 of a beat. A 3+2 metre only reads as paeonic if the cut lands on beat 1.
- [minor] Coda: the rumble (sub-60 Hz at -59 dB, 12 dB above the other films) says "the quake is happening now". The picture shows the aftermath, with people walking around the fallen pieces. FIX: halve the rumble and end it before the cut, as a memory. Or drop it and let the reed lament carry the shot.
- [minor] Shot 1: the keleustes call at 0.1, with no distance filtering, sounds close, but the ship is about 300 m away. FIX: low-pass at 1.5 kHz, gain 0.05, more reverb.
- [minor] The spectrum is the darkest of the set: centroid 498 Hz, with 120–500 Hz 14.5 dB above 2–6 kHz.

## 07 Lighthouse of Alexandria — score 7/10
r1: fire on ignite and beacon (FIXED). Gulls out at night (FIXED). Donkey hooves on the ramp (FIXED). Hydraulis held back to the fire (PARTLY). Unmotivated jump at the 27 s cut (FIXED: now +1.6 dB).
- [minor] The organ drone switch is snapped to the 8 s drone segments. The first segment with its midpoint after 38 s starts at 40.5 s, and it has a 1 s fade. The hydraulis therefore enters about 3 s after the ignite cut, and the reed drone plays over the flame reveal. FIX: start a new drone note exactly at `late_t`, crossfading over 0.5 s.
- [minor] The melody plays the hydraulis only on every third phrase (`p%3==2`). From 38 s, make it the lead.
- Not affected by the sync bug: the cuts fall on whole beats at 60 bpm.

## 08 Walls of Babylon — score 6/10
r1: per-shot ambience, crowd and hooves (FIXED). Climax at the gate (PARTLY: `hero=27`, but lions -17.0, gate_reveal -17.5 and glaze_macro -16.9 dB, so there is no audible peak). Kettle sub-bass (PARTLY: sub-60 Hz is still -58.6 dB, and the 0.15 cue kettle still plays on every cut).
- [major] Sync bug: offsets of 166, 83, 83 and 166 ms after the cuts.
- [major] Climax: the intensity curve holds its maximum from 27 to 51 s (`base` stays at 0.75, with only a +0.3 Gaussian on top). FIX: make `base` fall to about 0.55 after `hero+6`, and add a lilissu roll plus cymbal swell on the 25 s cut only.
- [minor] Shot 7 `closing_crane` is a high aerial view, but the crowd is at 0.1. FIX: 0.03, low-passed.
- [minor] The cue kettle (50 Hz, 2.5 s) on every cut, including the macro shot: keep it only on the cuts into processional shots.

## Cross-cutting issues (toolkit-level)
- [blocker] **No NaN or silence guard.** A single NaN in one bed silently produced a zero-filled master for film 02 (fix above). Add `np.nan_to_num` to every bed in `make_bed`, an `isfinite` assert before `write_wav`, and a CI check that RMS is above -40 dBFS.
- [major] **The beat-grid re-phase is incomplete.** Only the ostinato and percussion follow `beat_grid()`. The melody, chant and salpinx keep the grid from entry, so after any cut that is not on a whole beat the layers sit 30–206 ms apart (01, 03, 04, 05, 06, 08; 02 and 07 escape only because their cuts fall on whole beats). The bar counter is not reset at cuts, and the last beat before each cut is truncated. FIX: per shot, choose the local tempo that fits a whole number of bars into the shot (at most ±5 % from `bpm`). Generate every rhythmic layer from that one tempo map, and reset the bar position to 0 at each cut. The melody should be scheduled in beats, not seconds.
- [major] **Interior bed classification is hard-coded** (`INTERIOR_BEDS = {steps, lamps, creak}`). On interior shots, in-room fire and torches are muffled away (04 sekos). FIX: a per-film `room_beds` set, or a `torches` kind.
- [minor] **Room reverb is not gated.** `inn` gets the 2.6 s room IR at every time, including exterior shots (02 quay creak, 04 altar steps). The interior envelope (`lead=0.0`) is also 0.3 s out of step with the bed envelopes (`lead=0.3`). FIX: use one `lead` for both, and crossfade between the dry and reverberant `inn` with `ienv`.
- [minor] **The drone assumes a P5** whatever the mode (05). Use `fifth_degree()`.
- [minor] **Spectral tilt is still dark.** 120–500 Hz sits 11–14.5 dB above 2–6 kHz in every film except 01 (6.5 dB), and centroids are 500–700 Hz. The +0.6 high-pass presence lift helps less than lowering the strings' `body` resonances below 300 Hz would.
- [minor] **Cue accents.** `'soft'` means a tympanon on every cut, whatever the film's percussion. Tie each film's cue to an instrument in its own `perc` list.
