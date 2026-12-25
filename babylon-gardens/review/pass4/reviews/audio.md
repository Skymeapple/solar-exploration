# Audio review, pass 4: score and sound design

**Reviewer role:** film sound designer, re-recording mixer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, the pass-4 MP4 (AAC 261 kb/s), `tools/audio.py` (1383 lines; diff against the pass-3 review commit 486939b), the pass-4 section of `review/pass3_audio_notes.md`, `review/pass4/spectrogram.png`, loudness files, frames and sheets, and raw frames for shot4 (s5a) and shot5 (s5).

**Method.** Scripts and outputs are in `/tmp/claude-0/s/256094680244/scratchpad/rev4_audio/` (`a1.py`, `a2.py`, `a3.py`, plus inline scripts; `pluck.jpg`, `spec_detail.png`).
- I re-rendered with `AUDIO_STEMS`. The WAV and `music_cues.json` are both **bit-identical** to `build/`, so the stems below are exactly what ships.
- The MP4 AAC decodes sample-aligned (lag 0).
- Analysis covered:
  - BS.1770 loudness (integrated, per shot, short-term 3 s, momentary);
  - true peak of the WAV and the AAC;
  - octave bands and stereo correlation per shot;
  - band-limited stem balance in s3;
  - in-band SNR of the workers' calls;
  - breath-gap and drone continuity;
  - B♭/B♮ partials at 42–49.5 s;
  - master gain-reduction timing against the pre-limiter peaks;
  - an HF click scan;
  - picture-cut detection in the MP4;
  - pluck sync by frame-differencing the musicians' hands against `music_cues.json`.

---

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | **Pass 4** | Verdict |
|---|---|---|---|---|---|
| (a) Historical appropriateness | 6 | 8 | 8.5 | **9.0** | The double pipe now behaves as one instrument: the drone enters with the melody at 20.5–21.0, and both pipes stop together for five shared 0.3 s breaths (measured: pipe and drone both silent in every gap; drone runs 20.6–24.4, 24.5–27.7, 27.9–36.7, 36.9–42.7, 42.8–51.5, 51.8–59.2). The s1–s2 opening is lyre plus a harp D2 pedal, with no unexplained drone. Harp and lyre are diegetic and pluck on their notes, while pipe, drum and cymbal are centred and wetter, so they read as score. That is a defensible convention. Deductions: the harp's D2 (73 Hz) is low for the 8-string prop (longest string about 0.84 m); Assyrian vertical harps had about 18–22 strings. Nothing on screen accounts for the pipe. |
| (b) Musical quality | 4 | 6 | 7.5 | **8.5** | The arc is now right: s5a −13.3 / s5 −14.3 against s6 −17.3, and s6 short-term stays ≤ −16.3 except for the 55.5 cadence bloom. The new 42.0 hard cut is landed musically: the harp F2–B♭2 strum (B♭2 49 dB against 24 for B♮2 at 42.0–42.5), a soft dum and the retuned lyre phrase all fall on the cut frame. The worker's call now *is* the call at 23.0, which gives the work song its call-and-response. Deduction: the first pipe answer (21.0) is now 1.3 dB *under* the SFX in band (pass 3: +2.2 over). See NF-1. |
| (c) Sound-design realism and sync | 3 | 6 | 7.5 | **8.0** | Pluck sync is real. Frame-difference peaks in the lyrist's hand region fall one frame after the cue onsets (43.04, 43.54, 44.04 s), and in the harpist's at 44.08. Pans flip correctly at the 42.0 cut and match the players: s5a harpist at NDC −0.25 with pan −0.22 (shot4 f0060); s5 lyrist at NDC −0.40 with pan −0.32, harpist +0.31 / +0.25, hoopoe −0.57 / −0.48 (shot5 f0037). Calls come from in-frame operators (k2 at NDC +0.69; k3 at +0.55). Deductions: the shaduf SFX dominate s3 again (NF-1), and the calls have no distance cue (NF-3). |
| (d) Synthesis / timbre | 4 | 6 | 6.5 | **7.0** | The voice now glides: 24 interpolated formant filters, a clean harmonic f0 arc in the stem spectrogram, and a tanh-shaped crest. The breath gaps have 40/50 ms ramps, so there are no clicks. The pipe is still two cross-faded static wavetables, and the voice is still a source-filter toy, though it is acceptable at 35 m. |
| (e) Mix and mastering | 5 | 6.5 | 7.5 | **7.5** | Delivery is on target: −16.0 LUFS, LRA 4.6, −2.1 dBTP WAV and **−1.8 dBTP AAC** (≤ −1 required). The 500 Hz octave is fixed (≤ +2.2 dB re 1 kHz in every shot, from +5.4). The farewell recedes. **Regression:** in s3 the SFX bus is now +0.9 dB *over* the music (pass 3: −3.1), and SFX exceed the music in 69 % of 100 ms frames (pass 3: 30 %). The biggest master gain reduction in the film (1.54 dB at 23.285) comes from a pour plus the call, not the climax (NF-1). |
| (f) Technical defects | 7 | 8 | 7.5 | **8.5** | The gain computers are correct now. On all 18 master gain-reduction events above 0.3 dB, the GR minimum sits −4 to +5 ms from the pre-limiter peak (−1 ms on most), with ≥ 40 ms hold and a linear release. The steepest change is 0.76 dB/ms. The bus GR is 2.1 dB at 37.53, *after* the tutti, and an assert guards it. The click scan finds only grid attacks plus sparrows (15.67, 41.61, 41.68) and swallows (57.04–57.35). There is no DC, no clipping, and the edges are clean. New minor issue: duplicate drum onsets at 36.0 and 36.5 (NF-2). |

**Overall: about 8.1 / 10, up from 7.5.** All six pass-3 fixes landed, and five of them measure as fixed. The single must-fix is a side effect: the s3 effects balance slipped about 4 dB, because the music lost level to the 500 Hz cuts and the loudness renormalisation then raised the untouched SFX.

---

## 2. Verification of the pass-4 sound notes

| Claim | My measurement | Status |
|---|---|---|
| −16.0 LUFS / 4.6 LU / −2.1 dBTP | WAV −16.00 / 4.6 / −2.10; AAC −16.07 / 4.7 / **−1.83** | True |
| Per shot −18.2 / −16.4 / −16.2 / −16.2 / −13.3 / −14.3 / −17.3 | Identical | True |
| Bus control 2.1 dB at 37.53, after the tutti | Render log: 2.1 dB at 37.53, 0.39 s over 1 dB. Assert passes | True |
| Master max GR 1.54 dB, release ≥ 40 ms, 0.76 dB/ms | 1.54 dB at 23.284 (peak 23.285); steepest 0.76 dB/ms | True. But the 1.54 dB event is an SFX/voice peak, not music |
| Call in-band SNR +1.2 / +2.1 dB | +0.1 / +1.0 dB (300–3000 Hz, whole call against everything else). Per 50 ms: mostly +1 to +5, −5 to −15 in the release tails | Essentially true (window choice) |
| 500 Hz octave per shot −0.6 … +2.2 | −0.6 / +1.1 / +1.3 / +1.7 / 0.0 / +2.2 / +2.0 | True |
| Breath gaps clear of onsets | Pipe and drone both at −200 dB inside each gap | True |
| s6 −17.3, 52.0 dum gone | True; ST at 50 / 52 / 54 / 55.5 = −17.4 / −16.3 / −17.1 / −16.9 | True |
| 192 cues in `music_cues.json` | 192 (41 harp, 67 lyre), consumed by `main.js:195–199` → `people.js setCues` | True. 2 duplicate drum cues (NF-2) |

---

## 3. Status of the pass-3 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| N-1 | Gain computers hold before the peak (2.9 dB pre-dip before 37.5) | **Fixed** | `gain_curve()` now holds backward-looking (`origin=(H-1)//2`) with a linear 25 dB/s release. Bus GR minimum at 37.53 (after the 37.5 tutti). Master GR minima within −4…+5 ms of the peak on all 18 events. An assert guards the bus. |
| N-2 | s5 music staged as source music, but the picture does not support it | **Fixed (option c plus plucks)** | Harp and lyre pluck on cue: frame-diff peaks at onset +1 frame, so the visible flick lags the sound by about 40 ms, inside lip-sync tolerance. Pipe, drone, drum and cymbal are centred with IR mix 0.3 against 0.15, so they read as non-diegetic score. Pans follow the shot through the 42.0 flip. No piper or drummer was added; I accept that as a convention. |
| N-3 | Workers' calls inaudible | **Fixed** (slightly over: see NF-3) | Calls at 20.5 and 23.0 from the nearest in-frame operator (pan +0.59 / +0.47, 34–36 m). Voice RMS −20.4 dBFS while sounding, against music −24.4 / −23.5. In-band SNR +0.1 / +1.0 dB. The formant glide is smooth. The 23.0 lyre call was replaced by the worker. |
| N-4 | Double pipe acts as a separate drone; 58 s circular breathing | **Fixed** | Drone silent before 20.5. Five shared breaths, both pipes silent (measured). Harp D2 pedal at 1.0 and 19.0 instead. |
| N-5 | Farewell nearly as loud as the summit | **Fixed** | s6 −17.3 LUFS (target about −17). s5a+s5 −13.8, +2.4 LU over the next loudest shot. ST ≤ −16.3 in s6 outside the cadence. |
| N-6 | Whole-score 500 Hz bump | **Fixed** | ≤ +2.2 dB re 1 kHz in every shot (target ≤ +2.5). The low end (harp D2 at 9–17 s and 55.5–58 s, visible as the sub-150 Hz bands in the spectrogram) is musical, not rumble. |
| N-7 | No vocal element (observation) | **Partly addressed** | The audible work calls now give the score a human voice. No action needed. |

The pass-1 and pass-2 items all stay fixed:
- The retuning reads: B♭4 52.7 dB against 41.3 for B♮4 at 44.5; B♭3 47.8 against 16.2 at 47.5; B♮4 trill 46.4 against 41.8 at 48.0–48.5, and 52.0 against 31.8 at 48.5–49.5.
- Bird pans match the frames.
- The 9.0 and 42.0 hard cuts are frame-exact in the MP4, and the music hits sit on them.
- The fade matches the picture fade (luma 100 → 14 over 57.75–59.75; audio cos² over 57.8–60).

---

## 4. New findings

### NF-1 (MUST-FIX, moderate, mix): the s3 shaduf effects mask the work song again
The s3 window, 19–27 s, measured on the stems:

| | Pass 3 | **Pass 4** |
|---|---|---|
| Music / SFX (dBFS RMS) | −22.3 / −25.4 | **−24.1 / −23.2** |
| SFX relative to music | −3.1 dB | **+0.9 dB** |
| 100 ms frames where SFX > music | 30 % | **69 %** |
| 300–600 Hz, SFX re music | music +7 dB | **SFX +0.5** |
| 600–1200 Hz, SFX re music | SFX +1.3 to +1.6 | **SFX +5.7** |
| 1.2–2.4 kHz, SFX re music | | **SFX +3.7** |
| Pipe answer at 21.0 against SFX, 250–2500 Hz | +2.2 dB | **−1.3 dB** (the 25.0 answer is still +2.7) |

**Cause.** Fix 6 took about 3 dB out of the music: −3.5 dB at 500 Hz on the bus, −4 dB at 460 Hz on the pipe, and the 23.0 lyre call removed. The integrated-loudness normalisation then raised the master gain. `G_CREAK = 3.6` and `G_WATER = 2.6` were not re-trimmed, so the SFX came up about 2 dB in absolute terms.

**Symptom.** A pour at 23.285 s (sfx 0.63 against music 0.11 pre-master) coincides with the second call and produces the largest limiter action in the whole film (1.54 dB).

### NF-2 (minor, technical): duplicate frame-drum onsets at 36.0 and 36.5
- `audio.py:484` keeps the random s4 hits with `h[0] < 36.75` and then appends `(36.0, 'slap', 0.6), (36.5, 'tap', 0.4)`.
- `events.json` therefore holds 36.0 tap 0.368 + slap 0.6 and 36.5 tap 0.368 + tap 0.4.
- With the ±4 ms per-hit jitter, these are 0–8 ms flams (comb filtering) on the bar before the climax.
- Both duplicates also go into `music_cues.json`.

### NF-3 (polish, sound design): the calls have no distance cue
- `spatialise(..., lambda _d: 1.0, ...)` gives the call no distance attenuation, and it uses the same ambience IR mix (0.25) as near sources.
- A shout from 34–36 m therefore arrives 4 dB louder than the score, with a fairly dry, present timbre, from a figure about 40 px tall.
- It is audible, which was the goal, but it sits "on mic" rather than across the canal.

### NF-4 (observation, organology): harp range against the prop
- The score uses the harp down to D2, both as the s1 pedal and in the s6 low statement.
- The `people.js` harp has 8 strings with a longest string of about 0.84 m. A 73 Hz gut string at that length is possible but slack and thick.
- Ashurbanipal-period vertical harps show about 18–22 strings on a box about 1.2 m long.
- This is for the figures team. The score is plausible as is.

### NF-5 (trivial, docs): stale master ceiling in the header
- The `audio.py` docstring (line 27) and the `tp_gain` default say −1.5 dBTP, but the call uses `tp_gain(y, -2.1)`.

### Confirmed working (keep)
- **The 42.0 cut.** The harp B♭ strum, the dum and the lyre land on the cut frame. The pans flip with it. The breath at 42.6 lets the cut breathe before the 43.0 B♭ phrase.
- **Emotional arc.** s1 −18.2 → s2–s4 about −16.3 (s4 ST builds −16.7 → −15.3) → summit −13.3 / −14.3 → farewell −17.3, with the 55.5 bloom and the fade.
- **Mastering mechanics.** The master limiter now does peak-only work of ≤ 1.5 dB; the climax itself takes < 1 dB (37.03: 0.85; 41.01: 1.33).

---

## 5. Top-6 prioritised fixes

### Must-fix
**1. Re-balance the s3 effects (NF-1).** In `tools/audio.py`:
- Set `G_CREAK, G_WATER = 3.6, 2.6` → **`2.5, 1.8`** (−3.2 dB).
- Alternatively, set the s3 `duck` to 0 dB (`10 ** (-2/20)` → `1.0`) and the G values to `3.0, 2.15` (−1.6 dB).
- Then re-trim `G_VOICES` from 0.3 to about **0.25**, because the calls gain SNR when the SFX drop.
- Targets in 19–27 s:
  - SFX −2.5 to −3.5 dB under the music;
  - SFX > music in ≤ 35 % of 100 ms frames;
  - music leads 300–600 Hz by ≥ +3 dB;
  - the 21.0 pipe answer ≥ +2 dB over the SFX in 250–2500 Hz;
  - call in-band SNR +1 to +3 dB;
  - the master GR at 23.285 ≤ 1.0 dB.
- Re-normalise and check that s5a/s5 stay ≥ 2.4 LU above the rest.

### Polish
**2. Remove the duplicate drum onsets (NF-2).** At `audio.py:484`, change `h[0] < 36.75` to **`h[0] < 35.9`**. Add `assert len({round(q(t), 3) for t, *_ in drum_hits}) == len(drum_hits)`.

**3. Give the calls distance (NF-3).**
- In the `VOICE_EVENTS` loop, pass `amp_fn=lambda d: min(1.0, 12 / d) ** 0.5`: a gentle −2.4 dB at 35 m, then compensate in `G_VOICES`.
- Lower the `worker_call` low-pass from 3000 to **2400 Hz**.
- Convolve `amb['voices']` separately with `amb_ir()` at mix **0.4** instead of the shared 0.25.
- Keep the in-band SNR target from fix 1.

**4. Make the harp prop match the range it plays (NF-4, figures team).**
- In `src/lib/people.js`, harp branch: change `for (let i = 0; i < 8; i++)` with `0.05` spacing to **16 strings at 0.025 m**.
- Lengthen the box (`T0` y 1.86 → about 2.0) so the longest string is ≥ 1.0 m.
- Optionally drop the s1 pedal to A2 (`harp(1.0, -3, ...)`) if the prop stays small.

**5. Fix the stale docs (NF-5).** In the `audio.py` header and the `tp_gain` default, change −1.5 to **−2.1 dBTP**. Add a note in `review/pass3_audio_notes.md` that the AAC measures −1.8 dBTP.

**6. Freeze the deliverable.**
- `audio.py` reads the camera, shaduf and fauna positions live from `src/`, so any late scene edit silently changes the score.
- In `tools/review_kit.sh` (or the compose step), re-run `audio.py` after any `src/` change before muxing.
- Fail the build if any of the following hold:
  - |LUFS + 16| > 0.2;
  - AAC TP > −1.5 dBTP;
  - the s3 SFX-over-music ratio is > −2 dB;
  - `music_cues.json` is older than `score.wav`.

**Candidate-final verdict:** after fix 1, which is a two-constant change plus a re-render, the score is shippable. Fixes 2–6 are polish.
