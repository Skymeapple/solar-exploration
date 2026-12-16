# Audio review, pass 7: score and sound design

**Reviewer role:** film sound designer, re-recording mixer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, `build/music_cues.json`, `review/pass7/hanging_gardens_pass7.mp4` (AAC 260 kb/s), `review/pass7/loudness*.txt`, `tools/audio.py`, `tools/audio_check.py`, `tools/compose.py`.
**Changes since pass 6:**
- 52491e7 (`audio.py`): the lyre members of the final chord are now amp 0.35, `G_CREAK` is 2.6, and the stale comments are corrected.
- e21d30d: `camera.js` changes only the s6 `exposureAt` easing (0.12 → 0.17). No pose or timing changed. `people.js`, `fauna.js` and `main.js` are cosmetic.

**Method.** Scratch is `/tmp/claude-0/s/256094680244/scratchpad/rev7_audio/`.
- **Re-render at HEAD.** I re-rendered with `AUDIO_STEMS`. Both the WAV and `music_cues.json` are **byte-identical** to `build/`. The score was built at 08:57, before e21d30d (09:02), but that commit does not touch anything `audio.py` reads, so the shipped score is current.
- **Checker.** `tools/audio_check.py`: all gates pass (`check.txt`).
- **Limiter GR events.** I ranked them with `gr.py` and compared against the pass-6 stems.
- **Two candidate fixes, tested in scratch copies of the tree** (`treeA/`, `treeB/`). The project files are untouched.
  - A: cadence roll `0.04*i` → `0.06*i`.
  - B: as A, plus lyre 0.30 and an A2 harp pickup at 55.0.
- **MP4.** The AAC is sample-aligned (lag 0; 512 samples of encoder padding at the end) and measures **−16.1 LUFS, LRA 5.3, −1.7 dBTP**.

---

## 1. Scores

| Criterion | Pass 1 | Pass 5 | Pass 6 | **Pass 7** | Verdict |
|---|---|---|---|---|---|
| (a) Historical appropriateness | 6 | 9.0 | 9.2 | **9.2** | No change. The tuning is Pythagorean (max error 0.01 c), the B♮/B♭ (128/81) retuning is intact, and the harp stays within A2–A3. Every structural sonority is D-rooted. Carried: nothing on screen accounts for the double pipe. |
| (b) Musical quality | 4 | 8.3 | 8.8 | **8.8** | No change in the notes. In 55.6–57.6 s, D3 is now −2.8 dB re A3, with A2 at −66 dB. The film still ends on the tonic, but the farewell still has no bass step (NF6-2, not done). The cadence is still limited (NF6-1, see below). |
| (c) Sound-design realism and sync | 3 | 8.2 | 8.6 | **8.5** | Sync is perfect: 106/106 pan signs, pours ≤ 5 ms from `spill.visible`, and the bird pans match the picture. The donkey is right (L−R −14 dB) and the calls are +1.4 / +1.2 dB SNR. **Small regression from the creak trim:** in-frame lift median −3.4 → **−3.9 dB**, return −4.7 → **−5.2 dB**. The shaduf-by-shaduf events are slightly less legible. Pours are unchanged (median −4.2, worst −9.3). |
| (d) Synthesis / timbre | 4 | 7.0 | 7.0 | **7.0** | No change. The KS lyre and harp are clean. The pipe is still two static wavetables with no per-note breath. |
| (e) Mix and mastering | 5 | 8.6 | 8.7 | **8.7** | WAV −16.01 LUFS / −2.10 dBTP. AAC −16.1 / −1.7 dBTP. The arc holds: s5a+s5 is +2.3 LU over the next shot, s6 −17.1. s3 effects are −3.34 dB re music, now centred in the target band (pass 6: −3.05). The frames-over-music rate is **unchanged at 37.5 %**. The final-chord limiter bite is **essentially unchanged: 1.83 dB at 55.636** (pass 6: 1.88). The max film-wide GR is still 1.88 dB, now at 19.043. |
| (f) Technical defects | 7 | 9.0 | 9.0 | **9.1** | Deterministic: the re-render is byte-identical. No DC, no clipping, 45/45 unique drum onsets, tail −82.7 dBFS. The stale comments are fixed. Still missing: the staleness gate and the AAC loudness / true-peak gate in `compose.py`. |

**Overall: about 8.7 / 10, unchanged.** All three pass-6 changes were made. Only one of them, the creak trim, moved its intended metric (the effects ratio), and it cost a little shaduf legibility. The lyre trim did not move the limiter at all.

---

## 2. Status of the pass-6 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| NF6-1 | The final cadence takes the largest limiter bite | **Not fixed** (applied, no effect) | Lyre 0.42 → 0.35 is in place (`audio.py:473`). GR at the cadence went only 1.88 → **1.83 dB** (55.636). The music stem peak at 55.5–55.8 s actually rose, −2.81 → −2.66 dBFS. The peak is the sum of the roll members and the ringing harp landing within 40 ms, not the level of one lyre note. **Tested fix:** widen the roll to `0.06*i` (my optional half of the pass-6 fix). GR in 55.4–56 s then falls to **0.0 dB**. Time over 0.5 dB GR goes from 1.24 to 1.12 s. s6 stays −17.2 LUFS, all gates pass, and as a bonus D3 becomes the strongest partial of the chord (D3 0 dB, A3 −2.2). |
| NF6-2 | The farewell has lost its bottom | **Not fixed** | There is no harp A2 in s6. Octave bands re 1 k: 125 Hz +1.3, 250 Hz +3.2. **Tested:** with `harp(55.0, -3, amp=0.22, ring=1.5)`, A2 sounds equal to D3 at 55.05–55.45 and has decayed to **−13.5 dB** under the cadence (target ≥ 10 dB below). The cadence stays D-rooted. |
| NF6-3 | Stale comments | **Fixed** | `:23`, `:28`, `:467`, `:696` and `:1305` all read correctly now. |
| NF6-4 | s3 frames-over-music 37.5 % | **Partly fixed** | Effects re music −3.05 → −3.34 dB (on target). The frames-over-music rate is **still 37.5 %**, so the metric is driven by the water, not the creaks. Side effect: lift and return medians are each 0.5 dB weaker. My recommendation is to accept 37.5 %: the pipe answer at 21.0 clears by +3.0 dB and GR at 23.285 is 0.0 dB, so the work song is never masked. |
| Fix 4 (pass 6) | Deliverable gates in `compose.py` | **Not fixed** | `compose.py` muxes AAC 256k (`:129`) with no mtime staleness check and no post-mux `ebur128` check. The current build would pass both. |
| Fix 6 (pass 6) | Pipe breath noise | **Not done** (optional) | — |

Earlier items all stay fixed:
- The 42.0 cut, the B♭ colour and the musician pan flip.
- The five breath gaps.
- The D-rooted summit cut: D3 leads at 37.5 / 39.5.
- The donkey side.
- Pitch error 0.01 c.

---

## 3. New findings

### NF7-1 (polish, mastering): the max GR is the s3 entry, a doubled lyre D3 at 19.0
- Master GR is 1.88 dB at 19.043 s. It was 1.86 in pass 6, so this is not new; it has simply become the maximum.
- Cause: `audio.py:437` `phrase('lyre', 19.0, …, 0.52)` and `:439` `strum('lyre', [0, 4], 19.0, 0.3)` both pluck **lyre D3 at exactly 19.000**. That stacks 0.82 of in-phase-onset energy under the arc bump (18.1 → 1.15).
- Fix: drop D3 from the strum, i.e. `strum('lyre', [4], 19.025, 0.3, ring=1.5)`, or start the strum at 19.04. Expected GR at 19.04 ≤ 1.0 dB. The film max would then be the summit tutti at 37.578 (1.81–1.86 dB). That is the climax, where a little limiting is acceptable.

### NF7-2 (info): MP4 deliverable
- −16.1 LUFS (WAV −16.01), LRA 5.3, **−1.7 dBTP** (pass 6: −1.8). The AAC overshoot is +0.4 dB over the −2.1 ceiling and stays within −1.0 dBTP.
- Audio and video are both 60.000 s, start 0. The audio is sample-aligned with the score.

### NF7-3 (info): the end title and the audio
- The new end-title overlay keeps its timing: in 53.2–54.6, out 58.4–59.7 (`compose.py:97`).
- The cadence at 55.5 lands while the title is fully up. The audio cos² fade (57.8–60) starts just before the title fades and ends with it. This is a good fit; no change needed.

### Confirmed working (keep)
- A deterministic, current build. Sync is frame-exact.
- The D-rooted harmonic architecture.
- s3: calls at a believable distance, and the work song on top.
- Delivery loudness and true peak within spec.

---

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** Everything below is polish. Fixes 1–3 are each a one-line change and were verified, or are directly analogous to one that was.

1. **Un-limit the final bloom (NF6-1), tested.**
   - `audio.py:474`: `55.5 + 0.04 * i` → **`55.5 + 0.06 * i`**.
   - `:476` assert: `<= 55.7` → **`<= 55.75`**.
   - Result in scratch: GR in 55.4–56 is 0.0 dB, s6 −17.2 LUFS, all gates pass, and D3 becomes the strongest partial of the chord.
   - The lyre amp can stay at 0.35.
2. **Give the farewell a bass step (NF6-2), tested.**
   - Add `harp(55.0, -3, amp=0.22, ring=1.5)` before the cadence loop.
   - A2 → D3 dominant-to-tonic in the bass. Under the chord, A2 is −13.5 dB re D3. No GR, all gates pass.
3. **Un-double the s3 entry (NF7-1).**
   - `audio.py:439`: `strum('lyre', [0, 4], 19.0, 0.3, ring=1.5)` → `strum('lyre', [4], 19.025, 0.3, ring=1.5)`.
   - Target: GR at 19.04 ≤ 1.0 dB. The film max GR is then 1.86 at the 37.58 tutti, which is acceptable.
4. **Restore shaduf legibility (NF6-4 side effect).**
   - `G_CREAK` 2.6 → **2.75** (revert). The 2.6 trim did not move the frames-over-music rate (37.5 % both ways) but cost 0.5 dB on the lift and return medians.
   - Retire the ≤ 35 % rule of thumb for s3, and keep the effects-ratio gate (−3.5…−2.5).
5. **Deliverable gates in `tools/compose.py`** (before the ffmpeg mux, around `:120`).
   - Abort if `build/score.wav` is older than `src/camera.js`, `src/lib/people.js`, `src/lib/fauna.js` or `src/lib/layout.js`.
   - After the mux, run `ebur128=peak=true` on the MP4 and fail if TP > −1.0 dBTP or |I + 16| > 0.3.
   - Today's build passes both.
6. **Pipe timbre (carried, d).**
   - Per-note breath noise: band-passed 1.5–4 kHz at −30 dB re note, following each note's envelope, with a 30 ms onset chiff.
   - Optional for the final.

**Candidate-final verdict: MUST-FIX: none.** The score is shippable as it stands. I recommend fixes 1–3: they cost three lines and one re-render, and they remove both remaining audible limiter bites outside the climax.
