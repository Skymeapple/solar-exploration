# Audio review, pass 6: score and sound design

**Reviewer role:** film sound designer, re-recording mixer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, `build/music_cues.json`, `review/pass6/hanging_gardens_pass6.mp4` (AAC 260 kb/s), `review/pass6/loudness*.txt`, `review/pass6/sheets/s3_shadufs.jpg`, `tools/audio.py`, `tools/audio_check.py`, `tools/compose.py`, `tools/review_kit.sh`. The audio change since pass 5 is fe6f66e (8 lines in `audio.py`). Pass-6 commit 7eb663f touched only `architecture.js`, `fauna.js` and grading, none of which `audio.py` reads for timing or pans.

**Method.** Scratch is `/tmp/claude-0/s/256094680244/scratchpad/rev6_audio/` (`render.log`, `check.txt`, `spec.png`, `pitch.py`, `mp4.wav`, `st/stems.npz`).
- Re-rendered `audio.py` with `AUDIO_STEMS` at HEAD. Both the WAV and `music_cues.json` are **byte-identical** to `build/`, so the shipped score is current with the scene. The pass-5 staleness worry does not apply to this build.
- Ran `tools/audio_check.py build/score.wav <scratch>/st`. All gates pass. I compared the results line by line with my pass-5 `check.txt`.
- Measured the partials (D2, A2, B♭2, B2, D3, F3, A3, D4, A4) of the key sonorities with an 8× zero-padded FFT, in both the mix and the music stem (`pitch.py`).
- Decoded the MP4 AAC. It is sample-aligned (lag 0) and measures −16.0 LUFS, LRA 5.2, **−1.8 dBTP**.
- Camera and shaduf timing are unchanged since pass 5 (`src/camera.js` was last touched in ab23edb, before the pass-5 audio). Sync was re-verified by the checker: 106/106 pan signs, pours ≤ 5 ms from `spill.visible`.

---

## 1. Scores

| Criterion | Pass 1 | Pass 4 | Pass 5 | **Pass 6** | Verdict |
|---|---|---|---|---|---|
| (a) Historical appropriateness | 6 | 9.0 | 9.0 | **9.2** | Every structural sonority is now a CBS-legal dyad with D as its lowest pitch: the summit cut (37.5/39.5) has harp D3–A3 (pair 1–5), and the final cadence has harp D3–A3 plus lyre A3–D4 (5–1′). Harp range A2–A3 (8-string prop), Pythagorean tuning to 0.01 c, and the B♮ → B♭ (128/81) retuning at 42.0 → 48.0 are all intact. Carried deductions: nothing on screen accounts for the double pipe. The only sub-D3 colour left is the harp A2 in s1–s4, so the "low statements to the vertical harp" idea of the docstring no longer exists. |
| (b) Musical quality | 4 | 8.5 | 8.3 | **8.8** | **NF5-1 fixed.** In 55.6–57.6 s the lowest sounding pitch is D3 (−5 dB re A3), with A2 at −49 and D2 at −53. The film ends on the tonic. At the summit tutti D3 leads A2 by 11.6 dB (pass 5: 5 dB), so the cut lands on D. s3 is no longer the valley: −17.3 LUFS against s1 at −17.9. Remaining: (1) the farewell has no descent into depth. The 48.0 harp phrase is A3→D3 and the s6 sonorities bottom out at D3, so the "low statement" is gone and the end is noticeably thinner (s6 125 Hz octave +1.1 dB re 1 k, from +1.9). (2) The final bloom now takes the film's largest limiter bite, 1.88 dB at 55.622 (NF6-1). |
| (c) Sound-design realism and sync | 3 | 8.0 | 8.2 | **8.6** | **Donkey now on the correct side**: L−R −14.0 dB, i.e. right, where the beast leaves frame at 27.5 s (pass 5: L−R +4.3, wrong side). **Calls** are in target: SNR vs everything is +1.2 / +1.1 dB (pass 5: +3.4 / +3.0), so they read as 35 m shouts, not dialogue. **In-frame pours**: median −4.3 dB in band (−4.8), worst −9.4 (−11.2). **Shaduf lift / return medians**: −3.4 / −4.7 dB (−4.0 / −5.6), so the shaduf-by-shaduf sync is a little more legible. Remaining: the worst in-frame pour is still 1.4 dB short of my −8 dB target, and in-frame scoops sit at a −8.3 median (texture only). |
| (d) Synthesis / timbre | 4 | 7.0 | 7.0 | **7.0** | No instrument changes. Karplus-Strong lyre and harp are clean and in tune. The pipe is still two static wavetables with no breath-noise modulation per note. The donkey and call models are adequate at their distances. |
| (e) Mix and mastering | 5 | 7.5 | 8.6 | **8.7** | Delivery: WAV −16.01 LUFS / −2.10 dBTP, AAC −16.0 / −1.8 dBTP, LRA 5.2. The arc holds: s5a+s5 is +2.4 LU over the next shot, s6 −17.1. s3 effects are −3.05 dB re music (target −3.5…−2.5); pipe answer 21.0 +2.6 dB; GR at 23.285 is 0.0 dB. Minor misses: effects are over the music in **37.5 %** of 100 ms frames in s3 (target ≤ 35 %; pass 5: 33.8), and the max limiter GR rose from 1.74 to **1.88 dB** and moved onto the last chord (NF6-1). The 41.0 lyre trim worked: that dyad is no longer the max. s6 250 Hz octave is now +3.2 dB re 1 k (pass 5 +1.0). That is warm, not muddy, but it is the highest low-mid value in the film. |
| (f) Technical defects | 7 | 8.5 | 9.0 | **9.0** | Deterministic: the re-render is byte-identical. No DC, no clipping, 45/45 unique drum onsets, tail −82.7 dBFS, AAC sample-aligned. Still missing: the staleness gate and the AAC true-peak gate (`compose.py` / `review_kit.sh` have neither). Stale comments remain at `audio.py:23`, `:28`, `:467`, `:696` and `:1305` (NF6-3). None of this is audible. |

**Overall: about 8.7 / 10, up from 8.4.** All four pass-5 audio fixes that were taken landed on or near their targets, and the one must-fix is closed.

---

## 2. Status of the pass-5 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| NF5-1 | Cadence on A2, not D (MUST-FIX) | **Fixed** | `audio.py:472`: `[(0,0,True),(4,1,True),(4,2,False),(7,3,False)]`, amp 0.42. In 55.6–57.6 s (music stem, dB re loudest): D2 −82, A2 −72, **D3 −5**, A3 0, D4 −10. Target "D3 ≥ A2 + 3 dB" met by 67 dB. Tutti at 37.5/39.5 is now harp `[0, 4]`: D3 0, A2 −11.7. Side effects: NF6-1 (limiter on the cadence) and a thinner s6 bottom (NF6-2). |
| NF5-2 | Donkey panned to the wrong side | **Fixed** (comment not updated) | `DONKEY_PAN = 0.75`; checker L−R −14.0 dB. Matches the off-screen-right donkey (NDC +1.6…+1.9 at 31.25–33.5 s). Level unchanged at −30.7 dBFS while it sounds. `audio.py:1305` and docstring `:28` still say "left". |
| NF5-3 | 8 dB call dip swallows in-frame pours | **Mostly fixed** | `SFX_CALL_DIP_DB = 5.0`. Call SNR +1.2 / +1.1 dB (target +2…+3; slightly under, still clearly audible as call-and-response). Worst in-frame pour −9.4 dB (target ≥ −8; pass 5 −11.2). s3 effects −3.05 dB re music (target ≤ −2.5 ✓). |
| NF5-4 | s3 the quietest shot; shaduf events read as texture | **Fixed** | Duck −2 → −1 dB, `G_CREAK, G_WATER = 2.75, 2.13`. s3 −17.3 LUFS (from −18.0; now above s1 −17.9). In-frame lift −3.4 (target about −3) and return −4.7. Effects re music −3.05 (was −3.42; predicted "unchanged", drifted 0.4 dB toward the effects). The frames-over-music rate went from 33.8 to 37.5 %, a small miss on the ≤ 35 % target. |
| Fix 5 | Real low statement for the farewell (needs a bigger harp prop) | **Not done** (optional) | The harp prop is unchanged and `HARP_RANGE` is still A2–A3. The 48.0 phrase is A3→D3. Acceptable, because fix 1 alone was declared sufficient, but it is now the main musical weakness of s6 (NF6-2). |
| Fix 6 / NF5-5 | Staleness and AAC TP gates; stale comments | **Partly fixed** | The 41.0 lyre is trimmed 0.45 → 0.40 (NF5-6 done; that GR is gone). No staleness gate and no AAC gate, though the current build is verified current. Comments not fixed: `:696` "duck (−4.5 dB in s3)" (actual −1 dB), `:1305` and `:28` "left", `:23` and `:467` "harp low statement". |
| NF5-6 | 41.0 lyre GR 1.74 dB | **Fixed, but the max moved** | The 41.0 dyad no longer appears in the top GR list. Max GR is now 1.88 dB at 55.622 (NF6-1). |

Pass-1 to pass-4 items all stay fixed:
- 42.0 cut and B♭ colour; musician pans flip at 42.0 (lyre +0.24 → −0.32, harp −0.23 → +0.25).
- Five shared breaths (all five gaps measured).
- Bird pans match the picture.
- Pours within 5 ms of `spill.visible`, 106/106 pan signs agree.
- Drum onsets unique; pitch error 0.01 c.

---

## 3. New findings

### NF6-1 (polish, mastering): the final cadence takes the film's largest limiter bite
- Master GR is **1.88 dB at 55.622 s**: attack 1.8 ms, release 112 ms, steepest change 0.93 dB/ms. Time over 0.5 dB GR is 1.19 s (pass 5: 0.96 s).
- Cause: the new cadence rolls four notes at amp 0.42 under the arc step to 1.0 at 55.5. The last two lyre members (A3 at 55.58, D4 at 55.62) stack on the ringing harp.
- It is transient-only and not audible as pumping. But it is the one moment of the film that should bloom unlimited, and a 1.8 ms attack on a plucked onset slightly dulls the pluck.
- Fix: the lyre members of the cadence at amp 0.42 → **0.35**, harp members unchanged. Or widen the roll to 60 ms (`0.04 * i` → `0.06 * i`; still ≤ 55.7, the assert holds). Target: GR at 55.6 ≤ 1.0 dB, with the cadence still the loudest event of s6 (short-term max for s6 is now −15.2 LUFS).

### NF6-2 (polish, music): the farewell has lost its bottom
- With the cadence and 48.0 phrase both on D3–A3, s6 contains no harp pitch below D3. The only sub-D3 energy is room and drone.
- s6 octave bands re 1 k: 125 Hz +1.1 (pass 5 +1.9), 250 Hz +3.2 (+1.0). Energy moved up an octave into the low-mids.
- Reads as "lighter" rather than "receding into depth". It is not wrong, and the D-rooting matters more.
- Cheapest remedy without a new prop: add a single harp **A2 → D3 pickup** under the final dyad, e.g. `harp(55.0, -3, amp=0.22, ring=1.5)` on the grid. This puts a dominant-to-tonic step in the bass while the cadence itself stays D-rooted. Or let the drone pipe drop its D3 an octave for the last 4 s (not organologically plausible on a double pipe, so I prefer the harp pickup).
- The proper fix stays pass-5 fix 5 (a 12-string harp prop ≥ 1.1 m, `HARP_RANGE = (-7, 4)`).

### NF6-3 (trivial, docs): stale comments in `tools/audio.py`
- `:23` and `:467`: "harp low statement" → "harp descending statement (A3–D3)".
- `:28`: "(~31 s, left)" → "(~31 s, off-screen right)".
- `:696`: "shaduf duck (−4.5 dB in s3)" → "(−1 dB in s3)".
- `:1305`: "left of frame" → "off-screen right, where the donkey left frame at 27.5 s".

### NF6-4 (trivial, mix): s3 frames-over-music at 37.5 %
- This is the side effect of the +1 dB effects lift. It misses the ≤ 35 % target, which is my own rule of thumb, and the pipe answer at 21.0 still clears by +2.6 dB.
- If wanted: `G_CREAK` 2.75 → **2.6** only (the creaks fill the gaps between phrases). Water unchanged, so the pours keep their gain. Expect about 35 % and effects about −3.3 dB re music.

### Confirmed working (keep)
- **D-rooted summit cut and final cadence**: the harmonic architecture is now sound from start to finish.
- **s3**: calls at a believable distance, pours audible, work song on top. It is the best balance this scene has had.
- **Donkey on the correct side**, at a believable level.
- **Delivery**: −16.0 LUFS, −2.1 dBTP (WAV) / −1.8 dBTP (AAC), sample-aligned. The build is deterministic and current.

---

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** The score is shippable as is. Everything below is polish, in order of value per cost.

1. **Un-limit the final bloom (NF6-1).**
   - `audio.py:472–474`: give the lyre members of the 55.5 cadence amp **0.35** (harp stays 0.42), e.g. `amp=0.42 if hp_ else 0.35`.
   - Optionally widen the roll to `0.06 * i`.
   - Target: max master GR ≤ 1.3 dB film-wide, ≤ 1.0 dB at 55.6. s6 within ±0.3 LU of −17.1, and the integrated −16.0 gate still passes.
2. **Give the farewell a bass step (NF6-2).**
   - Add `harp(55.0, -3, amp=0.22, ring=1.5)`, an A2 pickup into the D3 cadence.
   - Check that the 55.6–57.6 s window still has D3 ≥ A2 + 10 dB (the A2 must have decayed under the cadence).
   - If the figures team ever enlarges the harp, do pass-5 fix 5 instead.
3. **Fix the stale comments (NF6-3).** Five one-line edits in `audio.py`: `:23`, `:28`, `:467`, `:696`, `:1305`.
4. **Add the deliverable gates (fix 6 remainder).**
   - In `tools/compose.py`, before the ffmpeg mux (around line 120), add:
     - Abort if `os.path.getmtime(audio)` is older than any of `src/camera.js`, `src/main.js`, `src/lib/people.js`, `src/lib/fauna.js`.
     - After muxing, run `ebur128=peak=true` on the MP4 and fail if TP > −1.0 dBTP or |I + 16| > 0.3.
   - The current build passes both. This only protects future rebuilds.
5. **Trim the creaks a hair (NF6-4).** `G_CREAK` 2.75 → 2.6 (`audio.py:1059`). Target: frames-over-music ≤ 35 %, effects −3.2…−3.4 dB re music, worst in-frame pour unchanged.
6. **Pipe timbre (carried, d).** Add per-note breath-noise modulation (band-passed noise at 1.5–4 kHz, −30 dB, following each note's envelope with a 30 ms onset burst) to the two pipe wavetables. This is the largest remaining gain in timbre, but it is the most expensive item here and optional for the final.

**Candidate-final verdict: MUST-FIX: none.** The pass-5 must-fix (D-rooted cadence) is closed and verified. Delivery loudness and true peak meet spec in both the WAV and the AAC, and the build is reproducible and current with the scene.
