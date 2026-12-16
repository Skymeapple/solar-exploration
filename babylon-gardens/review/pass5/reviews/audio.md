# Audio review, pass 5: score and sound design

**Reviewer role:** film sound designer, re-recording mixer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, `build/music_cues.json`, `review/pass5/hanging_gardens_pass5.mp4` (AAC 260 kb/s), `review/pass5/loudness*.txt`, `review/pass5/spectrogram.png`, `tools/audio.py` and `tools/audio_check.py` (diff against the pass-4 review commit f298a90; audio commit cef6546), frames at 27.5–33 s.

**Method.** Scratch is `/tmp/claude-0/s/256094680244/scratchpad/rev5_audio/` (`render.log`, `check.txt`, `spec.png`, `donk.mjs`, stems).
- Re-rendered with `AUDIO_STEMS` into scratch. `music_cues.json` is identical to `build/`. The WAV differs from `build/score.wav` by at most 3 LSB (difference RMS −109 dBFS). The cause is the s3 camera-key nudge in ab23edb (07:18), which came after the 04:00 build. The difference is inaudible, so the stems below are what ships.
- Ran `tools/audio_check.py build/score.wav <scratch>`. All gates pass. I ran the same (current) checker on my pass-4 re-render to get like-for-like before/after numbers.
- Decoded the MP4 AAC. It is sample-aligned with the WAV (lag 0) and measures −16.1 LUFS, LRA 5.6, **−1.8 dBTP**.
- Measured the bass pitch content of the key sonorities with FFT, and B♭ against B♮ per instrument stem at 42/44/46 s.
- Projected the scene donkey (`main.js:225–229`) through the real `cameraForShot` for every shot.

---

## 1. Scores

| Criterion | Pass 1 | Pass 2 | Pass 3 | Pass 4 | **Pass 5** | Verdict |
|---|---|---|---|---|---|---|
| (a) Historical appropriateness | 6 | 8 | 8.5 | 9.0 | **9.0** | The harp now keeps to A2–A3, which an 8-string, 0.84 m prop can actually sound. That is organologically honest (`HARP_RANGE` assert). The off-screen pack-donkey bray is an apt Babylonian street sound, and the donkey is in the scene. The CBS dyad practice is intact: the fourth A2–D3 is a legitimate "pair 5–1′" dyad. Deduction (carried): nothing on screen accounts for the pipe. Neutral: moving the harp up an octave fixed the organology but cost the bass (see b). |
| (b) Musical quality | 4 | 6 | 7.5 | 8.5 | **8.3** | Gain: the s3 work song reads again. The 21.0 pipe answer is +2.8 dB over the effects (pass 4: −1.3), and call-and-response with the workers now works. Loss (**regression, NF5-1**): the film's lowest sounding note is now A2. The **final cadence at 55.5 sits on A2**: A2 is the loudest partial in 55.6–57.6 s, 7 dB over D3, and D2 is −50 dB. The film therefore ends on the fifth in the bass, a 6/4-like open sonority, not the tonic. The 37.5 summit tutti also has A2 under D3. The s6 "low statement" (48.0) is now A3→D3, in the melody octave, so the farewell loses its descent into depth. s3 is now the quietest shot (−18.0 LUFS, below s1 at −17.8), a small sag in the arc. |
| (c) Sound-design realism and sync | 3 | 6 | 7.5 | 8.0 | **8.2** | The calls now have distance: −2.3 dB at 35 m, a 2.4 kHz low-pass and IR mix 0.4. They sit across the canal instead of on mic, and their pans still match the operators (+0.59/+0.47). Deductions: (1) the donkey bray is panned **left** (−0.3), but the scene donkey leaves frame **right** at 27.5 s (NDC +0.97, 72 m) and is at NDC +1.6…+1.9 (79–83 m) while it brays (NF5-2). (2) The 8 dB effects dip under the calls swallows three **in-frame** pours. The water lands at ≈20.75 (k2, NDC +0.66, the caller's own shaduf), 23.59 and 23.69, and the worst pour is now −11.2 dB in band (NF5-3). (3) The shaduf "sync shaduf by shaduf" is now more texture than event: in-frame lift median −4.0 dB in band (pass 4 −1.5), return −5.6 (−2.7). |
| (d) Synthesis / timbre | 4 | 6 | 6.5 | 7.0 | **7.0** | Unchanged instruments. The new donkey is a reasonable source-filter (sawtooth larynx, hee/haw formants, tanh), and at 80 m with a 3 kHz LP it passes. The 2.4 kHz LP softens the call's buzz. The pipe is still two static wavetables. |
| (e) Mix and mastering | 5 | 6.5 | 7.5 | 7.5 | **8.6** | **NF-1 fixed on every target**: s3 effects −3.42 dB re music; effects over music in 33.8 % of 100 ms frames (≤ 35); 300–600 Hz music +3.6; pipe answer +2.8; GR at 23.285 is 0.0 dB. Delivery: WAV −16.0 LUFS / −2.1 dBTP, AAC −16.1 / **−1.8 dBTP**, LRA 5.6 (from 4.6, mainly the quieter s3). The arc holds: s5a+s5 −13.6 is +2.4 LU over the next shot, and s6 is −17.0. 500 Hz octave ≤ +2.2 dB re 1 kHz in every shot. Minor: the max master GR is now 1.74 dB on the 41.0 lyre dyad (was 1.54 on the pour), which is transient-only (4.8 ms attack, 112 ms release). |
| (f) Technical defects | 7 | 8 | 7.5 | 8.5 | **9.0** | Drum onsets are 45/45 unique, and the per-hit seeds are preserved. Build gates now live in `audio.py` (nothing is written on failure) and in `audio_check.py`. There is no DC or clipping, the fade tail is −82.6 dBFS, and the AAC is sample-aligned. Remaining: no staleness gate. `build/score.wav` predates ab23edb (harmless, ≤ 3 LSB), but nothing would catch a larger scene change. Stale comments remain (NF5-5). |

**Overall: about 8.4 / 10, up from 8.1.** The one pass-4 must-fix is fixed and meets all of its targets. The new issues are mostly side effects of the harp re-ranging and of the call dip.

---

## 2. Status of the pass-4 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| NF-1 | s3 shaduf effects mask the work song (MUST-FIX) | **Fixed** | `G_CREAK, G_WATER = 2.45, 1.9`, plus an 8 dB effects dip under the calls. s3: music −23.9, effects −27.3 (**−3.4 dB**; pass 4 +0.9). Frames with effects over music: 33.8 % (69 %). Bands: 300–600 Hz −3.6, 600–1.2 k +1.3, 1.2–2.4 k −0.7 (pass 4 +0.5 / +5.7 / +3.7). Pipe answer 21.0: **+2.8** (−1.3), 25.0: +5.7. GR at 23.285: 0.0 dB (1.54). Call SNR +3.4 / +3.0 dB (target +1…+3; marginally high). Side effects: NF5-3, NF5-4. |
| NF-2 | Duplicate drum onsets at 36.0/36.5 | **Fixed** | `_DRUM_DROP` removes the random cell hits ≥ 35.9. 45 onsets, 45 unique; asserted in both tools. Other hits keep their seeds, so nothing else moved. |
| NF-3 | Calls have no distance cue | **Fixed** | `VOICE_DIST = (12/d)^0.25` (−2.3 dB at 35 m, gentler than my suggested ^0.5, which is fine). LP 3000 → 2400 Hz. Calls get their own IR at 0.4. Audibly across the canal now. |
| NF-4 | Harp range against the prop | **Fixed, but by the other route, with a musical cost** | The figures were not enlarged. The score was moved into A2–A3 with an assert. That is organologically correct, but the D2 tonic floor is gone: the cadence and tutti now have A in the bass (NF5-1). |
| NF-5 | Stale −1.5 dBTP in the docs | **Fixed** | Header and `tp_gain` default are −2.1. `TP_CEIL` notes that the AAC lands about 0.3 dB higher (measured −1.8). |
| Fix 6 | Freeze the deliverable; build gates | **Partly fixed** | LUFS, TP, s3-balance, drum-uniqueness and harp-range gates exist and pass. Missing: the AAC TP gate (it is measured on the WAV only) and the staleness check (`music_cues.json`/`score.wav` against `src/` mtimes). The shipped WAV already predates the last `src/camera.js` change. |

Pass-1 to pass-3 items all stay fixed:
- The 42.0 cut is landed. The harp B♭2–F3 fifth has B♭2 43 dB against B♮2 −6 dB in the harp stem at 42.0–42.6, and B♭2 45 against B♮2 16 at 46.0.
- Five shared pipe/drone breaths.
- Bird pans match the picture (hoopoe NDC −0.56 / pan −0.48, etc.).
- The musician pans flip at 42.0.
- Pours sit within 5 ms of `spill.visible`.
- Pitch error is 0.01 c.

---

## 3. New findings

### NF5-1 (MUST-FIX, low cost, music): the film cadences on A2, not D
Side effect of NF-4: every harp dyad that went below A2 was inverted.

| Window | D2 | A2 | D3 | A3 | D4 |
|---|---|---|---|---|---|
| Final cadence, 55.6–57.6 s | −50 | **0** | −7 | −26 | −7 |
| Summit tutti, 37.6–39.4 s | −23 | −5 | 0 | −10 | −4 |

Levels are in dB, relative to the loudest partial in the window.

- At 55.5 (`audio.py:472`), the harp plays A2 + D3 and the lyre D3 + A3. A2 is the loudest and lowest pitch of the last sonority, and the drone D3 sits above it. To any ear the last chord is an open fourth on A: it sounds suspended, not final.
- A fourth dyad is historically legitimate as a CBS pair. The issue is that the *final* tonic sonority needs D in the bass.
- The tutti at 37.5/39.5 (`audio.py:454–455`, harp `[-3, 0]`) has the same problem, but there D3 still leads by 5 dB, so it is acceptable.

### NF5-2 (polish, sound design): donkey bray panned to the wrong side
- `DONKEY_PAN = -0.3` (`audio.py:1306`), with the comment "left of frame".
- The scene donkey (`main.js:225–229`, x −77.2, z = −1 + 0.95t) is in frame in s4 only at 27.5 s, at the **right** edge (NDC +0.97, 72 m). At the bray (31.25–33.5) it projects to NDC +1.59…+1.89, 79–83 m: off-screen right and slightly below.
- An attentive viewer sees the donkey leave right and then hears it from the left.
- Its level is fine: −30.6 dBFS RMS while sounding, about 10 dB under the music.

### NF5-3 (polish, mix): the 8 dB call dip swallows in-frame pours
`SFX_CALL_DIP_DB = 8.0` with a 120 ms in / 150 ms out ramp. Three in-frame pours land inside the dip:
- k2 at NDC +0.66 lands at ≈20.75. This is the calling operator's own pour, so his water goes 8 dB quiet while he shouts.
- Two more at NDC +0.31 / +0.12 land at 23.59 / 23.69.

The worst in-frame pour went from −7.5 to −11.2 dB in band. The calls are now at +3.4 / +3.0 dB SNR, above the +1…+3 target, so the dip is deeper than it needs to be.

### NF5-4 (polish, mix/arc): s3 is now the quietest shot, and shaduf events read as texture
- Per shot: s1 −17.8 / s2 −16.2 / **s3 −18.0** / s4 −16.0 / s5a −13.0 / s5 −14.2 / s6 −17.0.
- The busy work scene now sits below the river opening. The −2 dB music duck (`audio.py:700`) is still in place even though the effects came down 3.3 dB.
- In-frame shaduf lift/return medians are −4.0 / −5.6 dB in band (pass 4: −1.5 / −2.7).
- The creaks are still audible as texture, but the "one shaduf at a time" sync that the deliberate single-chain decision relies on is weaker.

### NF5-5 (trivial, docs)
- `audio.py:696` still says "shaduf duck (−4.5 dB in s3)". The duck is −2 dB.
- `audio.py:1306` says "left of frame".
- The s6 harp comment (`audio.py:468`) still calls it the "low statement" in spirit, in the module docstring arc ("s6 harp low statement").

### NF5-6 (observation, mastering)
- The largest master GR is now 1.74 dB at 41.008 s, from the 41.0 lyre A–D dyad (`audio.py:457`, amp 0.45; the lyre contributes +1.01 pre-master).
- It is inaudible as limiting (one transient, 4.8 ms attack). If wanted, amp 0.45 → 0.40 brings it under 1.3 dB.

### Confirmed working (keep)
- **s3 balance:** the work song, the calls and the shadufs now coexist. This is the best s3 to date.
- **The 42.0 cut and the B♭ colour of s5**, the pans flipping with the reverse angle, and the five shared breaths.
- **Emotional arc:** summit +2.4 LU over the rest, farewell receding, the 55.5 bloom and the matched cos² fade.
- **Delivery:** −16.0/−16.1 LUFS, −2.1/−1.8 dBTP, AAC sample-aligned.

---

## 4. Top-6 prioritised fixes

### MUST-FIX
**1. Put D back in the bass of the final cadence (NF5-1).**
- `audio.py:472`: replace the list with `[(0, 0, True), (4, 1, True), (4, 2, False), (7, 3, False)]`. This gives harp D3–A3 (pair 1–5) and lyre A3–D4 (pair 5–1′): a stacked D–A–D, rolled 40 ms, with D3 as the lowest note and doubled by the drone.
- Update the comment to match.
- Optionally do the same at 37.5/39.5 (`audio.py:455`: harp `[-3, 0]` → `[0, 4]`). Keep the A2 elsewhere for weight.
- Re-check the 500 Hz octave in s6 (≤ +2.5 dB) and the s5a+s5 margin (≥ +2.4 LU).
- Target: in 55.6–57.6 s, D3 ≥ A2 + 3 dB.
- Cost: one line plus a re-render.

### Polish
**2. Halve the call dip (NF5-3).**
- Set `SFX_CALL_DIP_DB` from 8.0 → **5.0** (`audio.py:1272`).
- Targets: call SNR +2…+3 dB, worst in-frame pour ≥ −8 dB in band, s3 effects still ≤ −2.5 dB re music.

**3. Pan the donkey where the donkey is (NF5-2).**
- Set `DONKEY_PAN` −0.3 → **+0.75** (`audio.py:1306`).
- Better: compute the pan from the `main.js` donkey path through the s4 camera, as the birds do, clamped to ±0.95 for off-screen. Expect about +0.9 at 31.25 s.
- Fix the comment.

**4. Lift s3 out of the valley without changing its balance (NF5-4).**
- `audio.py:700`: duck −2 → **−1 dB**.
- `audio.py:1059`: `G_CREAK, G_WATER` 2.45, 1.9 → **2.75, 2.13** (+1 dB).
- Expected: s3 ≈ −17.0 LUFS, effects re music unchanged at about −3.4 dB, in-frame lift median about −3 dB.
- Re-normalise, then check that s5a+s5 stays ≥ +2.4 LU over the next shot and that the GR at 23.3 stays ≤ 1 dB.

**5. Restore a real low statement for the farewell (NF-4 / NF5-1, figures and audio).**
- If the figures team can, give the `people.js` harp 12 strings (0.03 m spacing) with a longest string of ≥ 1.1 m (box `T0` y 1.86 → about 2.1).
- Then set `HARP_RANGE = (-7, 4)` and return the 48.0 phrase to `[(0,-3,1),(1,-4,.5),(1.5,-5,.5),(2,-6,1),(3,-7,1)]` and the s1 pedal to D2.
- If the prop stays small, fix 1 alone is sufficient.

**6. Close the deliverable loop (fix 6 remainder, NF5-5).**
- In `tools/review_kit.sh` (or `compose.py` before muxing), fail if `build/score.wav` is older than any of `src/camera.js`, `src/lib/people.js`, `src/main.js` or `src/lib/fauna.js`. Re-run `audio.py` in that case.
- Add an AAC true-peak check on the muxed MP4 (≤ −1.0 dBTP; currently −1.8).
- Fix the stale comments at `audio.py:696` and `:1306` and the docstring "s6 harp low statement".
- Optional: set the 41.0 lyre amp to 0.45 → 0.40 (NF5-6).

**Candidate-final verdict.**
- MUST-FIX: **NF5-1**, the cadence bass. It is a one-line change and needs a re-render.
- Fixes 2–6 are polish.
- With fix 1 the score is shippable. Delivery loudness and true peak already meet spec in both the WAV and the AAC.
