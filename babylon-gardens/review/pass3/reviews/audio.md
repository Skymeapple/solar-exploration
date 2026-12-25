# Audio review, pass 3: score and sound design

**Reviewer role:** film sound designer, re-recording mixer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav`, the pass-3 MP4 (AAC), `tools/audio.py` (1319 lines), `review/pass3_audio_notes.md`, `review/pass3/spectrogram.png`, frames, sheets and raw shot4 frames.

**Method.** Scripts and outputs are in `/tmp/claude-0/s/256094680244/scratchpad/rev3_audio/` (`b1.py` … `b4.py`).
- I re-rendered with `AUDIO_STEMS`. The result is **bit-identical** to `build/score.wav`.
- The MP4 AAC decodes sample-aligned (lag 0).
- I re-ran `audio.py` with a hook that dumps the music-bus gain curve `MUS_GR` to `musgr.npy`.
- Analysis covered:
  - BS.1770 loudness (integrated, per shot, short-term 3 s, momentary);
  - octave bands per shot;
  - band-limited stem SNR in s3 (per phrase);
  - pitch-band spectra for B♭/B♮ at 42–50 s;
  - the creak spectrum;
  - an off-grid HF click scan;
  - the gain curves of both the limiter and the bus control;
  - bird and musician pans against frames;
  - a check of the musician rigs in `people.js`.

---

## 1. Scores

| Criterion | Pass 1 | Pass 2 | **Pass 3** | Verdict |
|---|---|---|---|---|
| (a) Historical appropriateness | 6 | 8 | **8.5** | The UET VII 126 retuning is now structural and audible. B♭4 at 44.5 is the loudest partial in its window (56.8 dB against 43 for B4). The harp plays F–B♭ fourths at 42 and 46, and the A4 graces at 39.5 and 43.0 now sound B♭. Deductions: the "double pipe" sounds its drone pipe alone for 19 s (2–21 s) and without breath for 58 s (N-4). The s5 ensemble on screen does not match the instruments heard (N-2). |
| (b) Musical quality | 4 | 6 | **7.5** | The work song now reads: the pipe answers are +2.2 and +7.1 dB over the SFX in 250–2500 Hz. The 48.0 join is now B♭4 (47.5) → A4 trilled with B♮ (48.0), which reads as an ornament rather than a wrong note. The climax is no longer flattened. Deductions: s6 is nearly as loud as the summit (ST −14.5 at 52 s against −12.9 at 38 s). The bus control pre-dips 2.9 dB just *before* the summit downbeat (N-1). |
| (c) Sound-design realism and sync | 3 | 6 | **7.5** | The creak overcorrection is solved: on average 2.2 full-level creaks sound at once (pass 2: 8.3), and the 100 ms envelope spread is 14.6 dB. Birds now follow live fauna positions and match the frames (hoopoe at NDC −0.57 = frame x 206 px at 43.25 s). Pours are tied to the spill trace. Deductions: the workers' calls are effectively inaudible (N-3). The s5 lyre and harp are panned onto musicians who do not move, and the loudest s5 instrument has no performer (N-2). |
| (d) Synthesis / timbre | 4 | 6 | **6.5** | The creak is now broadband friction: centroid 1.15 kHz, peaks spread over 350–980 Hz within 3 dB, no pitched hum. The voice model is basic (6 stepped formant blocks). The pipe core is still two cross-faded static wavetables. |
| (e) Mix and mastering | 5 | 6.5 | **7.5** | −16.0 LUFS, LRA 6.1, −2.1 dBTP (AAC −1.9). SFX sit −3.1 dB under the music in s3. The 8 kHz octave is now −11.0 to −13.4 re 1 kHz. Master limiting is ≤ 1.1 dB. Remaining: the 500 Hz octave is +3.3 to +5.4 dB in every shot from s2 on, the voices are buried, and s6 is hot. |
| (f) Technical defects | 7 | 8 | **7.5** | The duplicate pipe onset is fixed and asserts guard it. The click scan shows only musical attacks plus off-grid sparrows (15.47, 15.67 s) and swallows (57.2–57.35 s). There are no DC, clipping or truncation problems. **New:** both gain computers have time-reversed hold (N-1). This was latent in `tp_gain` in pass 2 and I missed it; it is now material in `peak_ctrl`. |

**Overall: about 7.5 / 10, up from 6.7.** Every pass-2 top-6 item was addressed. Most items are measurably fixed, and the s3 rebalance is a real improvement. What remains is a few mastering-code and diegesis issues, plus making the additions (voices) actually audible.

---

## 2. Verification of the sound team's claims (`review/pass3_audio_notes.md`)

| Claim | My measurement | Status |
|---|---|---|
| −16.0 LUFS / 6.1 LU / −2.1 dBTP | WAV −16.0 / 6.1 / −2.1. AAC −16.1 / 6.2 / **−1.9** | True |
| Per shot −20.0 / −16.0 / −17.0 / −16.1 / −14.3 / −15.6 | Same | True |
| ST max −12.8 at 37.6–40.6 | −12.8, window starting 38.3. Momentary max −11.3 at 39.5 | True |
| Master limiter max 1.1 dB | −1.05 dB, but over 37.537–37.607 with the peak at the **end** of the window (see N-1) | True as a level; wrong shape |
| Music-bus control 2.9 dB at 37.42 | −2.9 dB from **37.40** to 37.52. That is 100 ms *before* the 37.5 downbeat (N-1) | True, but that is the bug |
| s3 SFX vs music −3.0 | Music −22.3, SFX −25.4 (creak −27.2, water −29.9): −3.1 dB | True |
| Creak spread 14.7 dB | p10/p50/p90 = −38.9 / −28.2 / −24.3, so 14.6 dB | True |
| Shaduf pan 106/106 | Not re-projected. The code path now uses `people.js makeShaduf` via `shaduf_dump.mjs`, and the frame at 22.42 s (shot2 f0106) shows the near shadufs lower-right, consistent with positive pans for the near events | Accepted |
| Pour onset within 5 ms of `spill.visible` | Timing is taken from the sampled bucket trace (`tilt > 0.3`), and the fall delay is from `U.y − upper.y` = 0.4 m (286 ms). Pours are 34–63 m away and too small to verify by eye | Accepted |
| s4 500 Hz +5.1 | **+5.4** (Welch, mid-channel) | Essentially true |
| 8 kHz −11.1 … −13.3 | −11.0 / −11.4 / −12.1 / −13.4 / −13.1 (s2–s6) | True |
| Workers' calls "about −32 dBFS while sounding" | The ambience bus rises from −32.1 to −29.8 dB during 20.0–20.6, so the voice is about **−33.6 dBFS**. Music is −24.1 and SFX −25.9 in that window | True, but **masked** (N-3) |

---

## 3. Status of the pass-2 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| N1 | Shaduf creaks a continuous pitched drone over the music | **Fixed** | Full-level creaks active: mean 2.19, max 4, never 0 (pass 2: 8.3 / 12). Envelope spread 14.6 dB. SFX exceed the music in only 30 % of 100 ms frames. By band, the music leads by +7 dB at 300–600 Hz; SFX lead by only +1.3 to +1.6 dB at 0.6–2.4 kHz. The creak spectrum is now broadband (no 164–196 Hz or 380 Hz hum). Residual: all 15 pours play at full level, six of them start within 22.26–24.46 s, and an SFX transient at 23.51 equals the lyre peak (+0.50 against +0.47). Acceptable. |
| N2 | Retuning inaudible; B♭/B♮ collision and lost trill at 48.0 | **Fixed** | Pipe notes are now `[43.0 A 'g'], [44.5 B♭], [45.0 D 'g'], [47.0 F], [47.5 B♭ 'g'], [48.0 A 't']` with unique onsets. Band levels: B♭4 56.8 dB at 44.5 and 55.9 at 47.5. At 48.0–48.5 the B4 trill is 51.3 dB against 46.0 for B♭4. The residual B♭4 is mostly an 11 Hz trill sideband of A4, plus reverb tail. The lyre B♭3 is damped at 47.95, and the harp B♭2 rings to 47.94. |
| N3 | Bird calls panned against the picture | **Fixed** | s1 egrets +0.36 / +0.29 in frame (+0.57 / +0.58 off-frame below, low-passed). Heron 4.2 at +0.66 (NDC +0.77). Hoopoe −0.48 / −0.56 / −0.39, matching the bird at frame-left in t43.25. Doves come from perched birds. s3 heron is behind the camera, hard left, LP 2 kHz. |
| N4 | s4 honk; dull top | **Partly fixed** | 8 kHz is fixed (−11 to −13). 500 Hz is still +5.4 in s4 and +3.3 to +4.3 in s2, s3, s5 and s6. It is a whole-score bump, not only an s4 one (N-6). |
| N5 | Limiter flattens the climax | **Fixed in level; new timing defect** | Master GR is 1.1 dB, and the cymbal sits +30 ms off the strum. The lyre tutti moved to the "and". The music-bus control holds 2.9 dB *before* the hits (N-1). |
| N6 | No human voices | **Partly fixed** | Two calls were added at 20.0 and 24.0, but at about −8.5 dB in-band SNR they are not heard (N-3). |
| N7 | Pour late and long | **Fixed** | Onset is at spill-visible plus √(2h/g) from the scene trace. The flow fades between 0.35·D and 0.7·D. |
| N8 | AAC true peak −1.5 | **Fixed** | AAC −1.9 dBTP. |

The pass-1 items (a1–f4) all stayed fixed. I found no regressions: the lyre range assert holds, there is no Alberti or iqāʿ, and there is no vibrato.

---

## 4. New findings

### N-1 (moderate, technical and mastering): both gain computers hold *before* the peak, not after it. This causes a 2.9 dB pre-dip ahead of the summit downbeat.

Both `peak_ctrl()` (music bus) and `tp_gain()` (master) use:
```python
red = maximum_filter1d(1 - g, S, origin=-(S // 2) + 1)
```
With a negative origin, scipy moves the window **forward**, so `out[i] = max(in[i-1 … i+S-2])`. I checked this on an impulse: for S = 6 and an impulse at 10, the output is non-zero at 6…11.

The result is two problems:
- a **look-ahead of S** (120 ms on the bus, 60 ms on the master) before every over;
- a release of about 1 ms (bus about 20 ms after the 30 ms smoothing).

Measured on the real render:
- **Music bus** (`MUS_GR` dumped from a hooked run): −0.8 dB at 37.400, **−2.9 dB from 37.425 to 37.500**, −1.1 at 37.55, 0 by 37.625. The 37.5 tutti is the target. The same pre-dips occur at 37.94–38.11 (−2.1, before the 38.0 lyre), 40.91–41.05 (−2.3, before 41.0) and 51.90–52.01 (−1.3, before 52.0).
- **Master**: a rectangular −1.05 dB step from 37.537 to 37.607, with about 1 ms ramps at both ends. The peak at 37.598 sits at the *end* of the hold.

Musically, the tail of the s4 suspension (E–A at 37.0, the drone and the reverb) is pulled down 3 dB in the 100 ms before the film's biggest downbeat. That is a reverse-compressor "suck". The level targets were met, but by the wrong mechanism.

### N-2 (moderate, sync and diegesis): the s5 music is now staged as source music, but the picture does not support it
- `musician_pan()` places the lyre at −0.29 to −0.34 and the harp at +0.22 to +0.26 on the on-screen players. This is correct: the lyrist is at frame x ≈ 290/960 and the harpist at ≈ 615/960 in t43.25. That makes the music diegetic.
- But `rig.play = (t) => { rig.stand(...) }` (`src/lib/people.js:536`) is only a pose. Neither player's hands move: the shot4 frames 144–165 crops (`musicians.jpg`) show only camera motion.
- The **loudest s5 instrument, the double pipe** (stem −18.8 dB, against −22.3 for the lyre and −23.9 for the harp), the frame drum (37.5–41.5) and the cymbals (37.53) have **no performer**. The two round objects in frame are guards' shields.
- Assyrian ensemble reliefs (the Elamite musicians receiving Ashurbanipal, Nineveh, BM 124802; Ashurbanipal's garden-party relief) show harps with double pipes and drums. A piper and a drummer belong in this group.

### N-3 (moderate, mix): the workers' calls are below audibility
| Window | Voice (est.) | Music | SFX | In-band (250–2500 Hz) SNR |
|---|---|---|---|---|
| 20.0–20.6 | about −33.6 dBFS | −24.1 | −25.9 | about −8.5 dB |
| 24.0–24.5 | about −34 dBFS | −23.6 | −28.9 | about −7 dB |

Both calls overlap a lyre note (G3 at 20.0) and four to six simultaneous pours, all in the same 0.5–2.5 kHz region as the call's formants. The work-song idea the calls were meant to anchor is not heard. The formant glide is also done in 6 hard-switched blocks (`worker_call`, `k = 6`), so the vowel steps rather than glides. It produces no clicks after the 3 kHz low-pass (checked), but it will sound synthetic once the call is made audible.

### N-4 (minor, idiom): the "double pipe" behaves like a separate drone instrument
- `drone_env` brings the D3 drone pipe in from 2 s, but the melody pipe does not enter until 21.0. A double pipe is blown as one instrument: when the player blows, both pipes sound, and the melody pipe cannot be silent while the drone sounds.
- The drone then runs **unbroken for 58 s** (only ±1.5 dB breath noise and no gaps). That implies circular breathing. It is plausible from modern zurna and launeddas practice, but unattested for Mesopotamia, and it contradicts the "one breath" design note.

### N-5 (minor, dramaturgy and mix): the farewell is nearly as loud as the summit
- s6 is −15.6 LUFS against −14.3 for s5. s6 is louder than s2 (−16.0) and s4 (−16.1).
- The 3 s short-term loudness is −14.5 at 52 s and −15.2 at 54 s, against −12.9 at the summit.
- The 52.0 pipe phrase, the drum at 52.0 and the lyre peak at 52.015 (−2.2 dBFS pre-master) also drive a bus pre-dip.
- The rising aerial with the end title should recede, with only the 55.5 cadence blooming.

### N-6 (minor, spectral): a whole-score 500 Hz bump
Octave band at 500 Hz re 1 kHz:

| Shot | s1 | s2 | s3 | s4 | s5 | s6 |
|---|---|---|---|---|---|---|
| 500 Hz | +0.1 | +3.3 | +3.3 | +5.4 | +4.3 | +3.7 |

- The lyre body (390 Hz, Q 6), the harp box (470 Hz) and the pipe fundamentals all stack there. The s4-only pipe EQ cannot fix a bus-wide build-up.
- The low end is weighty but credible for a large frame drum (63 Hz octave −2.4 to −3.8 dB re 1 kHz in s3–s5). Leave it.
- Stereo correlation in s2–s6 is 0.72–0.80, with all music sources within ±0.35. This is narrow for an open garden, but acceptable.

### N-7 (observation, history): no vocal element
Most Mesopotamian music we know of is song: hymns, laments, and the h.6 Hurrian hymn is a song with lyre. The score is purely instrumental. This is defensible for a 60 s documentary with captions, and wordless "ethnic" vocals are a cliché to avoid. If the voices from N-3 become audible, they partly fill this role. No action required.

### Confirmed working (keep)
- **Edit points.** The 9.0 river step, the s2 crescendo into 18.5, the tutti on 37.5 and the drum drop-out at 41.5 all work. The cadence at 55.5 lands under the settled end title (title fully up by about 54.25 in the s6 sheet). The cos² fade over 57.8–60 matches the picture fade (58.25–59.75).
- **Retuning arc.** The B♭ material in s5 (harp fourths, structural pipe B♭, lyre B♭3) followed by the B♮ trill at the s6 join now gives the film a real modal "development and return".
- **s3 balance.** It is a model for the rest: a few legible near events over a gated bed, with the music owning 300–600 Hz.

---

## 5. Top-6 prioritised fixes

1. **Fix the gain-computer hold direction (N-1).** In `tools/audio.py`:
   - In `peak_ctrl()`, change `origin=-(int(rel*SR)//2)+1` to **`origin=(int(rel*SR)-1)//2`**. Look-ahead then comes only from the centred `minimum_filter1d(g, 2*A+1)`, and the 120 ms hold follows the peak.
   - Make the same change in `tp_gain()`: `origin=(int(rel*SR)-1)//2`. Replace the final `uniform_filter1d(g, L//2+1)` with an attack smoothing of `L+1` samples, plus a release ramp of **≥ 40 ms** (for example `uniform_filter1d(red, int(0.04*SR))` before `1 - red`).
   - Re-measure the result. Targets:
     - the bus GR is zero before 37.495;
     - GR ≤ 2 dB, held after the hit;
     - master GR ≤ 1.5 dB with no step shorter than 5 ms.
   - Add an assert that `argmin(MUS_GR)` falls within [peak − 6 ms, peak + 130 ms].
2. **Make the s5 ensemble match the sound (N-2).**
   - (a) In `src/main.js` (next to the `harpist` and `lyrist` at lines 185–186), add a **double-pipe player** at about (31.2, yTop, 3.6) and a **frame-drum player** at about (31.0, yTop, −3.8). Use `prop: 'pipes'` and `prop: 'framedrum'` in `people.js` (two 0.35 m reeds held in a V; a 0.45 m disc held vertically).
   - (b) Export onsets from `audio.py` to `build/music_cues.json`: lyre and harp `t` values, drum hits, and pipe note onsets. In `rig.play(t)` (`people.js:536`), add a pluck or strike flick on the playing forearm: `rotation.x += 0.3*exp(-(t-onset)/0.09)` for the latest onset ≤ t.
   - (c) If you add players, pan the pipe and drum to them with `musician_pan`. If not, keep them centre with more reverb (music IR mix 0.3 for the pipe and drum, 0.15 for the lyre and harp) so they read as score.
3. **Make the workers' calls audible and use them as the "call" (N-3).**
   - Replace the second lyre call (`phrase('lyre', 23.0, …)`, 23.0–24.5) with a worker call at **q(23.0)**, 0.7 s, then let the pipe answer at 25.0 as now. Keep the 23.0 lyre `strum` at 0.2.
   - Move the first call to **q(20.5)**, after the lyre's G3.
   - Raise `amb['voices']` from `VOICES * 0.2` to **`* 0.55`** (+8.8 dB). Pan to the nearest in-frame operator via `spatialise(... S3[0], operator_pos ...)`.
   - In `worker_call`, use `k = 24` blocks with 10 ms cross-fades, or a per-sample state-variable filter, so the formants glide.
   - Target: in-band SNR ≥ 0 dB against music plus SFX during the call.
4. **Recede the farewell (N-5).**
   - In `arc`, set the points to `(48, 1.0), (50.5, 0.9), (53.5, 0.82), (55.3, 0.82), (55.5, 1.0), (60, 1.0)`.
   - Delete the `(52.0, 'dum', 0.3)` drum hit.
   - Lower the 52.0 pipe phrase via `mel_gain` −1.5 dB after 51.5.
   - Targets: s6 about **−17 LUFS**; ST ≤ −16 except at the 55.5 cadence; s5 stays the loudest shot by ≥ 2.5 LU.
5. **Fix the double pipe's physics (N-4).**
   - Set `drone_env` to 0 until 20.5 and fade it in over 20.5–21.0 with the melody entry. In s1–s2, replace it with a soft **harp D2 pedal** (strike at 1.0 and 9.0, ring 7 s, amp 0.25) or nothing.
   - Add shared breath gaps of 0.3 s, gating melody and drone together, at phrase ends: **24.6, 27.3, 36.8, 42.85, 51.8**.
6. **Remove the bus-wide 500 Hz build-up (N-6).**
   - Add `music_dry = lfilter(*rbj('peak', 480, -2.5, 0.8), music_dry, axis=-1)` next to the 6 kHz shelf, for the whole film.
   - Lower the `LYRE_BODY` 390 Hz mode from 0.65 to **0.5**.
   - Lower the `harp_box` 470 Hz peak from 0.25 to **0.15**.
   - Target: 500 Hz octave ≤ +2.5 dB re 1 kHz in every shot. Re-check that s5 stays the loudest shot after the LUFS renormalisation.
