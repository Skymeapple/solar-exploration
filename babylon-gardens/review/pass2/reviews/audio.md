# Audio review, pass 2: score and sound design

**Reviewer role:** film composer, sound designer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, `tools/audio.py` (pass-2 rewrite), `review/pass2_audio_notes.md` (the fixer's claims), the pass-2 MP4, frames and sheets.
**Method:**
- I re-rendered with `AUDIO_STEMS`. The result is **bit-identical** to `build/score.wav`.
- The MP4's AAC decodes sample-aligned to the WAV (lag 0).
- I wrote my own analysis scripts, in `/tmp/claude-0/s/256094680244/scratchpad/rev2_audio/` (`a1.py` … `a5.py`, `proj.mjs`):
  - BS.1770 per shot;
  - octave bands;
  - KS pitch by phase-slope demodulation;
  - stem SNR;
  - the onset grid;
  - the limiter gain curve;
  - a click scan.
- I checked the JS and Python mulberry32 output for seeds 300–310, and projected the fauna positions through `src/camera.js` with a three.js camera.

---

## 1. Scores

| Criterion | Pass 1 | **Pass 2** | Verdict |
|---|---|---|---|
| (a) Historical appropriateness | 6 | **8** | The texture is CBS-style dyads, with no Alberti, triads or iqāʿ. The double pipe is one breath with no vibrato. The lyre stays in D3–E4. Pythagorean tuning now renders to < 0.05 c. Deduction: the advertised UET VII 126 retuning is barely sounded and is contradicted at 48.0 s (see N2). |
| (b) Musical quality | 4 | **6** | Through-composed per shot, on one grid. The peak lands on the summit cut and the film cadences on D at 55.5 s. Deductions: the s3 work song is buried under the shaduf creaks, there is a B♭/B♮ collision and a lost trill at 48.0, and the limiter takes 5 dB off the climax hit. |
| (c) Sound-design realism and sync | 3 | **6** | Shaduf timing and panning are now correct, and the sources are real (scoop, drips, pour, bubbles). But the creaks overshoot from inaudible to a continuous tonal bed louder than the music. Four bird placements are panned to the wrong side of the picture, and there are still no human voices. |
| (d) Synthesis / timbre | 4 | **6** | The lyre is good (fractional delay, double decay, body, sympathetic strings). The harp, drum and cymbal are credible, and the birds are now species-like. The creak model is a pitched buzz (Q 14–18 resonators at 164–196 Hz and 380 Hz). The pipe is still a static wavetable at heart. |
| (e) Mix and mastering | 5 | **6.5** | −16.0 LUFS, −1.6 dBTP, dithered, s1 correlated. The s4 hiss and s5 boom are gone. New: SFX sit +4.5 dB over the music in s3, s4 has a +7.6 dB 500 Hz honk, the mix is dull above 6 kHz, there is 5.1 dB of limiting on the climax, and the AAC true peak is −1.5. |
| (f) Technical defects | 7 | **8** | No clipping, DC, truncation clicks or aliasing. TPDF dither and a cos² fade matched to the picture. One logic bug: two pipe notes on the same onset at 48.0 s. |

**Overall: about 6.7 / 10, up from 4.8.** The pass-1 brief was implemented almost item by item, and most of the fixer's numbers check out. The main remaining problems come from overcorrection (shaduf level and density) and a few small sync and score bugs.

---

## 2. Verification of the fixer's claims (`review/pass2_audio_notes.md`)

| Claim | My measurement | Status |
|---|---|---|
| −16.0 LUFS, TP −1.6, LRA 7.8 | WAV: −16.0 / −1.6 / 7.8. AAC: −16.1 LUFS, **TP −1.5 dBTP** | True (AAC TP is at the edge) |
| Per-shot loudness 21.0 / 16.8 / 15.9 / 15.5 / 14.3 / 16.4 | −21.0 / −16.8 / −15.9 / −15.5 / −14.2 / −16.4 | True |
| Short-term max −11.6 at the summit | −11.6 LUFS in the 37–40 s window | True |
| KS pitch RMS 0.01 c | Bare `ks_core`: ≤ 0.016 c. Full `lyre_string` (2 polarisations and glide): ≤ 0.043 c. Harp: ≤ 0.005 c | True |
| 195 onsets on `q()` | 157 exactly on the eighth; the rest are strum/roll offsets of 25–120 ms | True |
| Shaduf timing equals `people.js` | mulberry32 period and offset are identical to 6 decimals for k = 0…10. The phase windows match `update()` (lift 0.12–0.45, swing 0.4–0.6, return 0.75–0.98) | True |
| Shaduf pan agrees with the picture | Stills at 22.25 and 26.25 s show the stair rising to frame-left with the near, lower shadufs on the right. Events pan from −0.42 (far, 59 m) to +0.60 (near, 35 m) | True |
| Creak SNR median +3.5 dB | Creak stem −22.9 dB against music −25.2 dB (19–27 s). **The SFX bus as a whole is +4.5 dB over the music** | True, but overshoots (N1) |
| s4 4k/8k at −4.2/−13.4, s5 63/125 at −5.9/−3.7 | s4 −3.8 / −13.5; s5 −5.1 / −4.9 | True |
| s1 correlation 0.60 | 0.60 | True |
| Limiter: 0.56 s over 1 dB, max 5.1 | 0.557 s over 1 dB. **0.23 s over 3 dB**, at 37.44–37.72 (−5.1 dB) and 39.44–39.61 (−4.4 dB) | True. I treat this as a defect (N5) |
| "Retuned phrase with B♭" in s5 | B♭ sounds only on harp B♭2 at 46.04, lyre B♭3 at 47.5 (half a beat), and two 45 ms pipe graces | **Overstated** (N2) |
| Apotome, not limma | 27/16 ÷ 128/81 = 2187/2048 = 113.7 c | **The fixer is right; my pass-1 wording was wrong.** |

---

## 3. Status of the pass-1 findings

### (a) Historical
| # | Finding | Status |
|---|---|---|
| a1 | Minor-triad Alberti, D-minor arpeggios and a final triad | **Fixed.** Only 5th/4th/octave dyads are used. The final chord is a D2-A2-D3-A3 roll. |
| a2 | Arabic *dum–tak* iqāʿ | **Fixed.** A 2-beat palm stroke with stochastic finger taps. |
| a3 | Western vibrato on the reed | **Fixed.** No vibrato; grace notes and trills instead. |
| a4 | Three separate pipes, D2/A2 drone | **Fixed.** One breath, with the drone pipe on D3 at about 8 dB under the melody. |
| a5 | Lyre over three octaves | **Fixed.** An `assert` keeps the lyre to D3–E4. Low statements go to the harp. |
| a6 | Integer KS tuning (8 c errors) | **Fixed.** < 0.05 c. |
| a7 | Use the UET VII 126 retuning for development | **Partly fixed.** The machinery is there (`RETUNED`, `tuning_at`), but it is barely audible and collides at 48.0 s (N2). |

### (b) Musical
| # | Finding | Status |
|---|---|---|
| b1 | One theme 7×, no development | **Fixed.** Phrases a, b, call/answer, retuned a, harp descent and a final phrase. |
| b2 | No common grid (45/91/200 ms flams) | **Fixed.** 60 BPM, `q()`, and an assert that the cuts are on the grid. |
| b3 | Peak in s4, not s5 | **Fixed.** s4 is −15.5 and s5 −14.2. The ST max is at 37–40 s. |
| b4 | Unresolved ending on E | **Fixed.** Pipe D4 plus a D–A roll at 55.5 s, then only the drone and reverb. It sits under the settled end title (54–57 s). |
| b5 | Octave "doubling" actually in unison (s4) | **Fixed.** The s4 lyre plays dyads, not the melody. |
| b6 | F-A-B tritone in the theme | **Fixed in s5** (B♭). s2 phrase a avoids B. |

### (c) Sound design
| # | Finding | Status |
|---|---|---|
| c1 | Creaks inaudible (−17 dB) | **Fixed, then overcorrected** (N1). |
| c2 | Pan mirrored (0/35) | **Fixed** (verified on code, camera and stills). |
| c3 | River a steady roar | **Fixed.** About 5 dB of slow movement, Poisson lapping, reeds, correlated body. |
| c4 | Cascades white noise with 7 Hz tremolo | **Fixed.** 10 trickle chutes with bubbles, LP 6.5 kHz, −30 dB stem. |
| c5 | Sine-beep birds | **Fixed.** Harmonic sparrow "chis-ick", laughing dove, heron rasp, egret croak. |
| c6 | Missing sources | **Partly fixed.** Hoopoe, swallows (matching the animated barn swallows, a defensible substitute for the dossier's swifts), palm crackle and the bucket scoop were added. **Still missing:** workers' voices or calls (11 operators on screen in s3) and the donkey (visible only at 230–360 m in s2, so optional). |
| c7 | Pour a bare noise burst | **Fixed.** Gush, fall delay, impact and Minnaert bubbles. Small timing lag (N7). |
| c8 | Ambience reverb is a room | **Fixed.** Discrete reflections only. |

### (d) Timbre
| # | Finding | Status |
|---|---|---|
| d1 | KS lyre: no body, one polarisation, truncation | **Fixed.** |
| d2 | Harp equals a dark lyre | **Fixed.** Mid-string comb, 6 ms attack, its own box, long decay. |
| d3 | Reed is a static organ tone | **Partly fixed.** Breath, glides, chiff, formant and brightness-with-breath are in, but the core is still two fixed wavetables cross-faded. |
| d4 | 808 kick drum | **Fixed.** 7 inharmonic modes, ≤ 4 % bend, palm/finger slap. |
| d5 | Sine-bell cymbal | **Fixed.** 50 partials in beating pairs, decays of 0.6–1.8 s. |

### (e) Mix
| # | Finding | Status |
|---|---|---|
| e1 | s4 hiss | **Fixed.** |
| e2 | s5 boom | **Fixed.** |
| e3 | Synced FX buried | **Overcorrected** (N1). |
| e4 | Cathedral music reverb | **Fixed.** Band-dependent T60, early reflections and predelay. |
| e5 | Decorative compressor, peak normalisation | **Fixed.** LUFS target plus a TP limiter. |
| e6 | s1 no centre | **Fixed.** Correlation 0.60. |
| e7 | WAV TP −0.97 | **Fixed** (−1.6). The AAC is −1.5 (N8). |

### (f) Technical
| # | Finding | Status |
|---|---|---|
| f1 | Hard KS truncation | **Fixed** (`release_env`, damping on restrike). |
| f2 | No dither, truncation instead of rounding | **Fixed** (TPDF, `np.round`). |
| f3 | Linear fade not matched to the picture | **Fixed.** cos² over 57.8–60 s, matching the picture fade (sheet 57.75–59.75). |
| f4 | Logic bugs (unison comment, dropped final D) | **Fixed.** New bug: duplicate pipe onset (N2). |

---

## 4. New findings

### N1 (major, sound design and mix): the shaduf creaks are now a continuous, pitched wooden drone over the music in s3
- **Density.** Over 19–27 s an average of **8.3 creak events** are active at once (minimum 5, maximum 12; 6.2 of them in frame). The 100 ms creak envelope moves only 4.8 dB between its 10th and 90th percentiles (−26.3 / −23.2 / −21.5 dB). This is a bed, not events, so the eye cannot attach any creak to a particular beam. The sync work is therefore perceptually wasted.
- **Level.**
  - Creak stem −22.9 dB and water −24.8 dB, against music −25.2 dB (all after the −4.5 dB duck).
  - SFX bus −20.7 dB, so **+4.5 dB over the music**.
  - By band, the creaks exceed the music by **+5.9 dB at 150–300 Hz** and **+7.2 dB at 600–1200 Hz**.
  - The lyre call (stem −30.3) and the pipe answer (−27.8) of the "work song" are masked.
  - All of this happens at **35–65 m** camera distance, where the beams are a few pixels wide (still 22.25 s). That is hyper-real.
  - The cause is `G_CREAK = 4.0` on top of `creak_amp = 1.6/max(1, d/8)`, plus the 4.5 dB music duck.
- **Timbre.** `creak_sound` drives Q 16/18/14 resonators at 190/420/950 Hz (±15 % random) with a 16–50 Hz pulse train. The creak spectrum peaks at **164–196 Hz and 378–384 Hz**, i.e. pitched hums between E3 and G3 and between F♯4 and G4. They are not tuned to išartum, so they sound out of tune against the D-mode music in the same register. Real pivot friction is more broadband and higher, with intermittent squeal.

### N2 (major, music and history): the retuning barely sounds, and the s5→s6 join has a B♭/B♮ collision and a lost trill
- `RETUNE_T = (37.5, 48.0)`. In practice B♭ is heard only on:
  - the harp B♭2 at 46.04 (ring 4 s);
  - the lyre B♭3 at 47.5 (an eighth note);
  - two 45 ms pipe graces (39.5 and 43.0).
- The pipe phrase `phrase('pipe', 43.0, [... (5, 5, 1, 'g')])` puts its B at **48.0**. That is outside the window, so it sounds as **B♮4**, the loudest note there (57–59 dB in the band). The lyre B♭3 is still ringing (to 49.2 s) and so is the harp B♭2 (to about 50 s), sounding 114 c below in a lower octave. Spectrum check at 48.0–48.5: B4 at 57.1, B♭4 at 38.4 and B♭3 at 37.1 dB (band peaks). The result is a melodic B♭→B♮ cross-relation within half a beat, which reads as a wrong note rather than a deliberate return.
- `pipe_notes.append((48.0, 4, 1.0, 't'))` adds a **second pipe note on the same onset**. `double_pipe` overwrites it, so the planned trilled A at 48.0 never sounds (`events.json` shows `[48.0, 5, 1, 'g'], [48.0, 4, 1.0, 't']`).
- The development that pass 1 asked for therefore exists in code but not to the ear.

### N3 (moderate, sync): four bird calls are panned against the picture
I projected `fauna.js` and `main.js` positions through `cameraForShot`:

| Time | Call | Visible bird (NDC x, distance) | `audio.py` pan |
|---|---|---|---|
| 2.3 / 2.62 s | Little egret croaks | Little egrets on the mud bar at **+0.56 and +0.38** (22–30 m) | **−0.65** |
| 4.2 s | Grey heron "fraank" | Heron at **+0.63** (35 m) | **−0.50** |
| 6.9 / 7.25 s | Egret croaks | Nearest in-frame little egret at **+0.23** (51 m) | −0.30 |
| 25.6 s | Heron (s3) | Far-bank heron at **+1.33** (off right, 81 m) | −0.70 |
| 42.8 / 45.9 / 49.0 s | Hoopoe | Hoopoe at (22.2, 6.4), **off-screen right at +1.7 to +2.4**, only 10–12 m from the camera | −0.6 / −0.6 / −0.5 |

### N4 (moderate, mix): s4 honk and dull top end
- Octave bands re 1 kHz, s4: 500 Hz at **+7.6 dB**. The pipe's fundamentals (D4–D5, 294–587 Hz) sit there, and the s4 pipe stem is −20.7.
- The whole mix is dark above 6 kHz: the 8 kHz octave is −12 to −18 dB and 16 kHz is −25 to −35 dB re 1 kHz (s5: −18.4 / −34.7). The pass-1 hiss fix (cascade LP 6.5 kHz, harp LP 3.8 kHz, IR HF 0.8 s) overshot. The golden-hour outdoor scenes lack air, and the sparrows and swallows are the only content above 4 kHz.

### N5 (moderate, mastering): the limiter flattens the climax
- At 37.44–37.72 s the gain reduction is **5.1 dB**, and at 39.44–39.61 s **4.4 dB**. The cause is the cymbal plus drum slap plus 3-string harp and 3-string lyre strums plus the pipe entry, all on one sample.
- The 60 ms-release duck pulls the drone and the cymbal tail down at the very moment the film's peak should bloom.

### N6 (minor, sound design): still no human voices
s3 shows 11 operators, and the subtitle says "Men set to the task…". Dossier §8 lists "workers' voices calling". One or two distant, unintelligible calls would anchor the work-song idea far better than more creak.

### N7 (minor, sync): the pour lands about 0.1–0.15 s late and runs about 0.4 s past the spill
- In the picture, `spill.visible` turns on at u ≈ 0.622 and off at about 0.735 (`tilt > 0.3`).
- The audio gush starts at `T(0.6) + 0.04·Pd + √(2h/g)`, i.e. u ≈ 0.68. Physically it should be at about 0.663 (spill start plus 0.29 s fall).
- `flow` decays only by about u 0.81–0.83.
- The pours are 36–65 m away, so this is minor.

### N8 (minor, delivery): AAC true peak is −1.5 dBTP
The WAV is at −1.6 dBTP, which leaves no margin for the AAC encode. Use a −2.0 dBTP ceiling for the master that feeds AAC.

### Confirmed working (keep)
- The cuts and the music agree:
  - the 9.0 hard cut has a matched river level step (`river_env` 0.3 → 0.03 within 40 ms);
  - s2 crescendos into 18.5;
  - the summit tutti lands on 37.5;
  - the drum drops out at 41.5 for the couple;
  - the cadence at 55.5 falls under the settled title;
  - the fade matches the picture.
- The stereo image from s1 on is healthy (correlation 0.60–0.79, L/R within 2.3 dB).
- The click scan found only musical attacks; no truncation or step clicks remain.

---

## 5. Top-6 prioritised fixes

1. **Thin and lower the shaduf creaks (N1),** in `tools/audio.py`, shaduf section:
   - Set `G_CREAK` from 4.0 to **1.6** (−8 dB), and `G_WATER` from 5.0 to **3.5**.
   - Change the s3 `duck` from −4.5 dB to **−2 dB**.
   - Play only the 2–3 **nearest in-frame** `lift` events at full level per moment. Put `swing` and `return` at strength 0.35 → **0.15** and 0.6 → **0.3**. Put the other in-frame lifts at −10 dB.
   - In `creak_sound`, change the resonators from 190/420/950 Hz at Q 16/18/14 to **≈ 380/850/1700 Hz at Q 5/6/6**, with jitter ±25 %. Keep the rope squeak.
   - Target: SFX bus about 3 dB **under** the music in 19–27 s, with clear gaps (a 100 ms envelope spread of ≥ 12 dB).
2. **Make the retuning audible and fix 48.0 (N2):**
   - In the s5 pipe phrase, change `(5, 5, 1, 'g')` to **`(4.5, 5, 0.5, 'g')`** (B♭ at 47.5, ending before the cut). Change `(1.5, 1, .5)` to **`(1.5, 5, .5)`** so B♭ is a structural melody note at 44.5.
   - Add the harp F–B♭ fourth at 42 as well as 46.
   - Give the 46.0 harp strum and the 47.5 lyre note a ring ending ≤ 48.0 (harp `ring=1.9`, lyre `ring=0.5`).
   - Delete the duplicate `pipe_notes.append((48.0, 4, 1.0, 't'))`, or move it to 48.5.
   - Add `assert len({p[0] for p in pipe_notes}) == len(pipe_notes)`.
3. **Pan the birds from the fauna positions (N3):** use `project()` with the `fauna.js` coordinates, as already done for the shadufs.
   - s1 egret croaks at 2.3/2.62: pan **+0.45**. At 6.9/7.25: pan **+0.2**.
   - Heron at 4.2: pan **+0.55**.
   - s3 heron at 25.6: pan **+0.95**, low-passed at 2 kHz (off-screen).
   - Hoopoe at 42.8/45.9/49.0: pan **+0.95**, `lp 2500`. Alternatively, move the hoopoe in `fauna.js` to an in-frame spot near (20, 3).
4. **Let the climax bloom (N5):**
   - At 37.5 and 39.5, lower the tutti strums (harp 0.6 → **0.45**, lyre 0.55 → **0.42**).
   - Move the `slap` from 37.5 to **38.0**, and offset the cymbal to `q(37.5) + 0.03`.
   - Alternatively, add a −2 dB, 5 ms-attack, 120 ms-release peak control on the music bus before the master.
   - Target: limiter GR ≤ 2 dB.
5. **Spectral balance (N4):**
   - Apply a −3.5 dB peaking EQ at **450 Hz, Q 1.0** on `mus['pipe']`, in s4 only (or `mel_gain` −2 dB for 27.5–37.5).
   - Add a **+2.5 dB high shelf at 6 kHz** on the music bus, and raise the `music_ir` HF band T60 from 0.8 to 1.0 s.
   - Raise the lyre `bright` from 0.5 to **0.6**.
   - Target: 8 kHz octave about −11 dB re 1 kHz in s2–s6.
6. **Add workers' calls in s3, and fix pour timing and AAC margin (N6–N8):**
   - Two distant unintelligible calls, at 20.0 and 24.0 (on the grid, answering the lyre call). Use a glottal pulse train at f0 140–180 Hz through vowel formants (700/1200/2600 Hz), 0.4–0.7 s with a falling contour, at about −32 dBFS, panned to the operators in frame (+0.3, −0.2).
   - In the pour, start at `T(0.6)` without the `+ 0.04*Pd` offset, and shorten the flow decay to `delay + D*0.35 … delay + D*0.7`.
   - Change the master `tp_gain(y, -1.6)` to **−2.0** for the AAC.

*Known issues the lead is already fixing (static s5 party, murky 50–52 s rise, end-title pitch) do not affect the audio, except that the s6 rise sits under the harp descent, which works.*
