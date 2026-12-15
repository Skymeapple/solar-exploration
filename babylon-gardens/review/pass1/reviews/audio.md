# Audio review, pass 1: score and sound design

**Reviewer role:** film composer, sound designer and ethnomusicologist (ancient Near East)
**Material:** `build/score.wav` (48 kHz / 16-bit stereo, 60.0 s), `tools/audio.py`, `research/dossier.md` §8, stills in `review/pass1/sheets/`
**Method:** Signal analysis in `review/pass1/work_audio/`. `audio.py` was re-rendered with stem dumps (`audio_stems.py`). The re-render is bit-identical to `build/score.wav`, so every stem figure below describes the shipped mix. Scripts `basic.py`, `a2.py` … `a7.py`. Spectrograms `spec_*.png`. Note that the bright horizontal line near 800 Hz in `spec_full_log.png` is an artefact of ffmpeg's log-frequency rendering: Welch PSD shows no peak or notch there.

---

## Scores

| Criterion | Score | One-line verdict |
|---|---|---|
| (a) Historical appropriateness | **6 / 10** | Right instrument family, right Pythagorean heptatonic, no Hijaz. But the texture (minor-triad Alberti arpeggios, a final minor triad, an Arabic *dum–tak* iqāʿ, Western vibrato) is modern, and the dyad practice of the tuning texts is unused. |
| (b) Musical quality | **4 / 10** | One 16-beat theme played 7 times with no development. The layers are off-grid (45/91/200 ms flams against the drum). The climax falls on the cascades, not the royal reveal. The melody never resolves at the end. |
| (c) Sound-design realism and sync | **3 / 10** | The shaduf creaks are inaudible (−17 dB in band), their panning is mirrored (0 of 35 events on the correct side), the river's "lapping" is inert (0.4 dB), the cascade is white noise with a 7 Hz tremolo, and the birds are pure-sine beeps. Several species and sources from the dossier are missing. |
| (d) Synthesis / timbre | **4 / 10** | The KS lyre is passable. The reed is a static additive organ tone, the frame drum is an 808-style sine kick, the cymbal is a sine-bell, and the birds are chiptune. |
| (e) Mix and mastering | **5 / 10** | Integrated loudness is on target (−15.3 LUFS, LRA 6.6). But s4 is hissy (4–8 kHz above 1 kHz), s5 is boomy (63–125 Hz +9 dB re 1 kHz), the music sits under a constant drone, the synced FX are buried, the reverb suggests an indoor hall, and the compressor does nothing. |
| (f) Technical defects | **7 / 10** | No clipping, DC (1e-7) or aliasing. Minor problems: hard note truncation, no dither, and a WAV true peak of −0.97 dBTP, a hair over a −1 dBTP spec. |

**Overall: about 4.8 / 10.** The scoring intent and the historical brief are good. The execution is closer to a sketch than a documentary mix.

---

## Key measurements

**Loudness (EBU R128, `ffmpeg ebur128`)**

Whole file: I = −15.3 LUFS, LRA 6.6 LU, TP −0.97 dBTP (WAV, 4× oversampled). The AAC in the MP4 measures I = −15.4 LUFS, TP −1.6 dBTP.

Per shot (integrated):

| Shot | Time | LUFS |
|---|---|---|
| s1 river | 0–9 | −17.4 |
| s2 aerial | 9–18.5 | −18.3 (quietest, on the big establishing reveal) |
| s3 shadufs | 18.5–27.5 | −16.3 |
| s4 cascades | 27.5–37.5 | **−12.3** (loudest) |
| s5 summit, royal couple | 37.5–48 | −14.8 |
| s6 farewell | 48–60 | −15.8 |

Short-term loudness peaks at −11.6 LUFS at 32–34 s, during the cascades and not the reveal.

**Compressor gain reduction** (`gain.npy`): maximum 1.1 dB and mean 0.0–0.1 dB in every section, so the "bus compression" is effectively off.

**Music versus ambience** (wet stems, pre-master, dB RMS):

| Section | Music | Ambience | M − A |
|---|---|---|---|
| 0–9 | −29.3 | −23.8 | −5.5 |
| 9–18.5 | −24.3 | −30.0 | +5.7 |
| 18.5–27.5 | −22.3 | −27.2 | +5.0 |
| 27.5–37.5 | −20.4 | −22.2 | +1.9 |
| 37.5–48 | −19.4 | −28.2 | +8.8 |
| 48–60 | −21.0 | −30.1 | +9.1 |

**Drone versus melodic content** (dry): drone −23.0 against melodic −22.8 in s5, and −24.4 against −22.6 in s6. The drone is as loud as the tune.

**Octave-band balance** (mix, dB re the 1 kHz band):

| Section | 63 | 125 | 250 | 500 | 1k | 2k | 4k | 8k | 16k |
|---|---|---|---|---|---|---|---|---|---|
| 0–9 | −3.7 | −0.8 | −0.7 | +2.0 | 0 | −3.6 | −5.1 | −13.5 | −27.6 |
| 27.5–37.5 | +4.9 | +3.4 | −0.9 | +2.8 | 0 | +1.3 | **+2.1** | **+1.3** | −7.8 |
| 37.5–48 | **+9.5** | **+9.2** | +5.8 | +7.2 | 0 | +0.5 | +0.5 | −6.6 | −16.5 |

In s4 the ambience alone is 9.5 dB louder than the music in the 2–5 kHz band (−35.9 against −45.4 dB). That is the cascade noise.

**Stereo correlation:** about 0.0 for 0–9 s (−0.12 to 0.15 per second). The river, wind and cascade are built from independent L/R white noise, so they are fully decorrelated with no centre image. From 9 s on the correlation is 0.3–0.7, which is healthy. The L/R balance is within 1.9 dB.

**KS tuning accuracy** (integer delay line, period p + 0.5 samples), against the Pythagorean target:

| Note | Error | Note | Error |
|---|---|---|---|
| D2 | +0.8 c | D3 | +2.2 c |
| A3 | +3.5 c | F4 | **+5.2 c** |
| A4 | **+7.5 c** | B4 | **+6.5 c** |
| C5 | **+8.4 c** | | |

RMS error is 3.4 c and the maximum is 8.4 c. The difference between Pythagorean and equal temperament is only ±2–6 c (F −5.9, B +5.8, C −3.9). In the upper octave, KS quantisation is as large as the tuning distinction the score claims. The rendered F4 lands 0.7 c from equal temperament, and C5 lands 4.5 c sharp of ET where it should be 3.9 c flat.

**KS hard truncation:** notes are cut by array length with no release. The fundamental is still at the following level when the note is cut:

| Note | Cut | Level at cut |
|---|---|---|
| Harp D2 | 3.0 s | **−3.9 dB** |
| Harp A2 | 3.0 s | −5.8 dB |
| Harp D2 (s6) | 2.4 s | −3.1 dB |
| Lyre D3 | 2.6 s | −11.8 dB |

The dry step at a cut is about 0.01 FS (about −40 dBFS). In the mix it is mostly masked: the median HF burst at the 46 cut points is −0.2 dB against local level, and only 2 of 46 exceed +6 dB (21.09 s and 53.58 s). The audible result is low strings being gated off rather than clicks.

**Shaduf events:** 28 creaks and 11 pours fall in 18.5–27.5 s. The timing matches `life.js` exactly: mulberry32 periods and offsets were verified against Node.

| Event | In-band SNR against everything else | Audible? |
|---|---|---|
| Creaks (300–2200 Hz) | median **−17.1 dB**, best −10.6, worst −24.6 | 0 of 28 above 0 dB |
| Pours (500–7000 Hz) | median −10.6 dB, best −5.2 | |

**Shaduf panning versus picture:** the pan sign matches the screen side in **0 of 35** off-centre events. The camera in s3 looks toward +x+z, so camera-right is world (−0.84, 0, 0.54) and higher-x shadufs appear on screen-*left*. The stills confirm this: the stair rises to frame-left. `audio.py` pans them right. Most events are also off-screen (|tan x| > 0.65) yet still panned to ±0.9.

**River and city amplitude modulation:** `lp(|N(0,1)|, 3 Hz)` has a mean of about 0.8 and almost no variance. The resulting AM depth is 0.42 dB peak-to-peak for the river and 0.26 dB for the city, so neither modulates at all.

**Ending:**
- The last melodic onsets are C 56.18, B 56.64, A 57.09, G 58.00, F 58.45 and **E 58.91**.
- The theme's final D (beat 14, 60.7 s) is skipped by the `tt >= DUR-0.5` guard.
- The "final chord" at 56.2 lands *under* the melody's C.
- The audio fade runs from 57.5 to 60 s, linear in amplitude: −21.5 dB at 57.5, −32.7 at 59.0 and −42.4 at 59.5.

---

## (a) Historical appropriateness: 6/10

### What works

- **Tuning.** `RATIOS = [1, 9/8, 32/27, 4/3, 3/2, 27/16, 16/9]` is a correct chain of pure fifths and fourths (Pythagorean) giving the T-S-T-T-T-S-T pattern on D. That is the dossier's recommended reading of *išartum*. It is consistent with the fifth/fourth tuning procedure of **CBS 10996** (Nippur: string-pair names for the seven tunings) and the retuning sequence of **UET VII 126** (Ur), as read by Kilmer, Dumbrill and West. The mapping to a Greek or modern mode is contested, and the code comment rightly says "read as". There is no augmented second and no "Hijaz" anywhere (dossier error #6 avoided).
- **Instruments.** The choice of lyre, vertical angular harp, reed pipes, frame drum and small cymbals matches the Neo-Assyrian and Neo-Babylonian iconography the dossier cites: Ashurbanipal reliefs including BM 124920, and the "Elamite orchestra" relief BM 124802 with vertical harps and a double pipe. There is no oud or kettledrum.
- **Ranges.** The theme spans exactly the 7 degrees D–C, which fits a 7–9-string lyre (the *sammûm* of h.6 is nine-stringed).

### Problems

1. **Major: Western harmonic texture.**
   - The harp figure `[0,4,7,4,2,4,7,9]` (9–37.5 s) is D-A-D-A-F-A-D-F: a minor-triad Alberti bass.
   - The s6 figure `[0,4,7,9,11,9,7,4]` is a D-minor arpeggio.
   - The "final chord rolled" `(0,-1),(4,-1),(0,0),(2,0),(4,0)` is a root-position D-minor triad with a Pythagorean minor third (32/27).

   The cuneiform system is organised by **dyads**. CBS 10996 names string *pairs* (fifths, fourths, and the "thirds/sixths" pairs), and the **Hurrian hymn h.6** notates its melody as a sequence of named interval terms (e.g. *qablīte, kitme, išarte* + numbers) in the *nīd qablim* tuning. Whether these were sounded as simultaneous dyads (Kilmer, Crocker) or as melodic patterns (Duchesne-Guillemin, West's partial reading) is debated, but nothing in the corpus supports triadic arpeggiation or a cadential triad. *Fix:* rebuild the accompaniment from CBS 10996 dyads: fifths (1–5, 2–6, 3–7), fourths (5–1′, 6–2′), and the occasional third pair. Use open strings struck together or in quick block-and-strum, and end on a D–A or D–D′ dyad (see Fix M3).

2. **Major: an Arabic iqāʿ on the frame drum.** `pat = [(0,'dum'),(1,'tak'),(2,'dum'),(2.5,'dum'),(3,'tak')]` is D . T . D D T ., a variant of Egyptian *baladi/maqsum* grammar, and the code even uses the modern Arabic *dum/tak* terminology. It reads as "Middle Eastern restaurant", which is the same orientalist shorthand the dossier warns against with Hijaz. *Fix:* use a non-iqāʿ processional or work pulse. One option is a 2-beat pulse of low stroke plus finger tap, with occasional single-stroke fills, varied each bar. Another is to derive the pulse from the shaduf cycle (Fix S1). Frame drums in Assyrian reliefs are played upright by the fingers and palm, often by women, so the soft finger-tap texture should dominate.

3. **Minor: Western vibrato on the reed.** The 5.2 Hz, ±0.4% (±7 c) vibrato with a 0.6 s onset on every melody note is a 19th-century orchestral oboe habit. Living Near-Eastern cane double-pipes (*arghul*, *mijwiz*, *launeddas* in the Mediterranean) play with circular breathing, **no vibrato**, and ornament with grace notes, mordents and trills. *Fix:* `reed(..., vib=0)` and add ornaments (Fix T3).

4. **Minor: the double pipe is modelled as three separate pipes.** The *embūbu* or V-pipe is one player with two pipes, one typically droning. Here the drone is two pipes (D2 + A2), always on for 60 s, plus a separate melody reed. *Fix:* a single `double_pipe()` voice in which the drone pipe and the melody pipe share one breath envelope and one stereo position, with the drone on D3 (the final), not D2/A2. A D2 drone needs a very long bass pipe; the D3 octave is far more plausible. The drone *itself* is a modern assumption, since no text attests one. Keep it, but treat it as [V].

5. **Minor: the lyre plays in three octaves.** Theme statements are at octave −1 (D2–C3, the 18.7 s canon), 0 and +1. A 9-string *sammûm* or lyre covers about 1¼ octaves. *Fix:* give the low statement to the vertical harp (15–22 strings), keep the lyre on D3–E4, and drop the "lyre at octave +1".

6. **Minor: the Pythagorean claim is not rendered in the upper register.** The integer KS delay gives errors up to +8.4 c, as large as the ET/Pythagorean difference. See Fix T1, the fractional delay.

7. **Opportunity: no modulation, yet UET VII 126 is literally a modulation procedure.** Its retuning cycle moves *one string by one semitone* (a Pythagorean limma, 256/243) to resolve the tritone and step to the adjacent tuning. Using it once, at the summit, would be historically grounded *and* give the score its missing development. An example is B (27/16) → B♭ (128/81) for 37.5–48 s, then back for s6. Which tuning-name that produces depends on the reading [V], so the narration and credits should not name it.

---

## (b) Musical quality: 4/10

### Shot-by-shot

**s1, 0–9 s (river, title): good restraint.** Sparse D-A-D′-A-G lyre plucks over a slowly entering drone are the right instinct. However, music is 5.5 dB under an inert noise bed, and the G at 7.4 s is left hanging into the cut. *Fit: 6/10.*

**s2, 9–18.5 s (aerial establishing): under-scored.** This is the quietest shot at −18.3 LUFS, on the biggest visual reveal. The theme enters with the mechanical one-note-per-beat Alberti harp, which has no rhythmic life or dynamics. *Fit: 4/10.*

**s3, 18.5–27.5 s (shadufs):**
- The drum enters on its own grid, `tt0 = 18.5`. That is 10.45 beats after the lyre and harp grid that started at 9.0, so **every harp and lyre note flams 45 ms against the drum's eighth-grid**.
- A second theme statement enters an octave down at 18.7 s, 9.7 s (10.67 beats) after the first. That puts it 200 ms off the eighth-grid, sounding seconds against the first statement (19.0 s G/A, 20.1 s E/F). It reads as an accident, not heterophony.
- The work-rhythm idea is excellent, but it is not tied to the 28 creaks on screen.

*Fit: 4/10.*

**s4, 27.5–37.5 s (cascades):**
- `play_theme(27.5, 0, inst='reed')` uses `freq(deg, octave+1)`, and `play_theme(27.5, 1, ...)` (lyre) also uses octave 1. The comment says "lyre doubles at the octave", but the two are actually **in unison**. With KS detuning of +7.5 c on A4 this beats at about 1.9 Hz.
- The 18.7 s low canon still runs until 33.2 s, the harp Alberti continues, and the cascade hiss is the loudest element. The result is the densest, loudest and least focused 10 s.
- The 27.5 entries are 91 ms off the drum grid.

*Fit: 4/10.*

**s5, 37.5–48 s (summit, royal couple):**
- The cymbal at 37.55 is a good marker.
- Then the music *drops* about 2.5 LU against s4. The new reed statement waits until 39.3 s, again 91 ms off-grid. The work drum continues at its highest gain (env 0.85–0.9) through an intimate royal moment.
- The low end is +9 dB re 1 kHz: drone plus D2 harp plus 72 Hz drum.
- The emotional peak of the film is not scored as one.

*Fit: 3/10.*

**s6, 48–60 s (pull-back, end title):**
- The theme restarts *from the beginning* at 48.0 s, 45 ms off-grid, under a half-beat D-minor arpeggio.
- A rolled chord at 56.2 lands under the melody's C, after which the tune keeps descending B-A-G-F and stops on **E at 58.9 s** into the fade.
- No cadence, no final, no tail: the ending simply evaporates.

*Fit: 3/10.*

### Global problems

- **Major: no development.** The same 19-note, 16-beat theme is played seven times (9.0, 18.7, 27.5 ×2, 39.3, 48.0) at the same tempo, with no variation, ornament, fragment, augmentation, modal shift, B-section or dynamic shaping per phrase. The film's shot arc (river, city, labour, water, royalty, farewell) has no counterpart in the music.
- **Major: no common rhythmic grid.** Phase against the drum eighth-grid is harp/lyre 0.10 (45 ms), low canon 0.44 (200 ms), s4/s5 reed and lyre 0.80 (91 ms), and s6 0.90 (45 ms). Nothing is quantised to a master clock, and the cuts (9, 18.5, 27.5, 37.5, 48) do not fall on the 66 BPM grid either (0.909 s beat).
- **Major: the arc peaks in the wrong place** (s4, −12.3 LUFS) instead of s5, and the ending is unresolved.
- **Minor: the theme outlines a tritone, F→A→B (beats 4–6).** That is acceptable in išartum, but it is exactly the interval UET VII 126 treats as "unclean" (the *la zaku* "not clear" tritone that triggers retuning). Prefer F-A-G or F-G-A at that spot, or let it trigger the s5 retuning on purpose.

---

## (c) Sound-design realism and sync: 3/10

### What works

- The shaduf event *timing* exactly reproduces `life.js`. The mulberry32 port is bit-exact (seed 300 gives period 7.7135 in both Node and Python), and the u-phases (0.12 dip end and lift, 0.6 pour, 0.76 return) are sensible.
- The doves (38.3–50.5 s) coincide with the dove flock wheeling over the summit.
- The heron and egret calls are placed on the river shot.
- The envelope automation follows the shots.

### Problems

1. **Critical: the shaduf creaks are inaudible.** Their in-band SNR is −17 dB median (best −10.6, 0 of 28 above 0 dB), so the main sync feature of the film cannot be heard. The cause is `wood_creak(0.5 / max(1, dist/6))`: at a distance of 12–20 m the amplitude is ≤ 0.25 of a sparse pulse train, under music at about −22 dB plus the drone.

2. **Major: the shaduf panning is mirrored.** The pan formula `(px - camx - 7)/9` assumes +x is screen-right, but in s3 camera-right is world (−0.84, 0, 0.54). The upper (higher-k, higher-x) shadufs are on frame-*left* in the stills, yet they are panned +0.9 right. This was checked on 35 off-centre events, and 0 match. Off-screen shadufs (8 of 11 at any moment) are panned at full ±0.9 and full level.

3. **Major: the river is a steady roar, not water.** It is `bp(white,120,900)` with an AM depth of 0.42 dB (see the measurements), giving fully decorrelated stereo noise and no lapping, gurgle or reed-bed. Played under a low river glide at y = 3 m, it sounds like distant traffic or a fan.

4. **Major: the cascades are white noise with a regular 7 Hz tremolo.** The code is `bp(white,600,9000)*(1+0.3*sin(2π·7t))`, about 5 dB peak-to-peak of periodic flutter. It sounds mechanical, like a helicopter. The dossier stresses *small* channel falls, not cliffs (error #2), so this should be trickles and splashes with bubble resonances, not broadband hiss at the loudest level in the film.

5. **Major: the birds are sine beeps.**
   - *Sparrows* are single 40–90 ms sine glides at 3.2–5.2 kHz under a sin² window. Real *Passer domesticus* chirps are harmonic and noisy, with rapid two-part FM ("chis-ick") and 2nd and 3rd harmonics.
   - *Doves:* 520/560/480 Hz tones with a **28 Hz FM at index 0.8**, which gives a buzzy, kazoo-like warble no dove makes. The species is also doubtful: the Eurasian collared dove's presence in 6th-century BCE Mesopotamia is uncertain. The **laughing dove (*Spilopelia senegalensis*)**, a resident breeder in Iraq with a soft bubbling "oo-oo-OO-oo-oo", and the rock dove are safer choices.
   - *Egret/heron:* 0.3 s of band-passed noise, i.e. a "shh". The grey heron's "fraank" is a harsh, harmonic squawk (f0 about 250–400 Hz, rich up to 3 kHz, 0.3–0.5 s).

6. **Major: sources from dossier §8 and `life.js` are missing.** These include the **hoopoe "oop-oop-oop"** on the terrace, the **swifts' screams** (26 swifts animated at golden hour), the donkey, workers' voices and calls (only a 0.26 dB-AM low-passed noise "city"), palm-frond *rustle* (the "wind" is smooth band noise with no crackle), sandals on brick, and the bucket scoop at the dip.

7. **Minor: the pours are a 0.7 s exponentially decaying noise burst** rather than a gush with a delayed basin impact. At −10.6 dB in-band SNR they are barely audible.

8. **Minor: the ambience reverb is a room.** Its T60 is 1.2 s (12% wet), but the soundstage is open air beside brick walls. Use short discrete reflections off the terrace walls instead.

---

## (d) Synthesis and timbre: 4/10

| Voice | Verdict |
|---|---|
| KS lyre (`ks_pluck`) | **5/10.** A plausible gut or nylon pluck. Problems: an integer delay (tuning errors up to 8 c); one 2nd-order band-pass as the "body", so there are no formants; a single polarisation (no double decay); no pitch glide at the attack; no sympathetic ringing of undamped open strings (characteristic of lyres); and hard truncation. |
| "Harp" | **3/10.** It is the same KS model with `bright=0.25`, so it is not a distinct instrument and sounds like a darker lyre. Angular harps have no bridge-to-soundboard coupling like a lyre, give softer finger plucks, and sustain longer with less attack noise. |
| Reed (`reed`) | **3/10.** A static additive odd-harmonic spectrum (1/k^1.15) plus 0.35 × even harmonics. There is no spectral change with dynamics, no attack chiff, and no amplitude or pitch micro-fluctuation besides sine vibrato. Each note is a separate 0.12 s/0.25 s envelope, so 0.5-beat notes (0.46 s) never reach steady state and the line sounds "tongued" and gappy. It sounds like an organ or chiptune patch. |
| Frame drum `dum` | **3/10.** A 72 Hz sine with a 1.6× exponential pitch drop and a 1.25 s T60, i.e. an 808 kick. A real frame drum has inharmonic membrane modes (about 1 : 1.59 : 2.14 : 2.30 : 2.65 …), a short low ring (0.2–0.4 s), little pitch drop, and a strong fingertip and palm slap. |
| Frame drum `tak` | 4/10. Noise from 700–5200 Hz plus a 340 Hz sine: a snare-like click. |
| Cymbals | **4/10.** Seven pure sines plus high-passed noise give a glassy FM-bell. Small cymbals have dense inharmonic partials with beating pairs, and their decay here (2.5–4 s) is long for small bronze cymbals. |
| Birds | **2/10.** See (c). |
| Water, wind, city | **3/10.** Static filtered noise; see (c). |

---

## (e) Mix and mastering: 5/10

### What works

- Integrated loudness of −15.3 LUFS (−15.4 in the AAC) is in the web window.
- LRA 6.6 LU is appropriate.
- The AAC true peak of −1.6 dBTP is safe.
- Stereo correlation from 9 s on is healthy (0.3–0.7) and the L/R balance is within 2 dB.
- The fade-in and fade-out roughly match the picture fade.

### Problems

1. **Major: the s4 hiss.** The 4 kHz and 8 kHz octaves are +2.1 and +1.3 dB above 1 kHz. The cascade drives s4 to −12.3 LUFS (K-weighting rewards the HF), which makes it the loudest shot for the wrong reason.
2. **Major: the s5 boom and mud.** The 63 and 125 Hz octaves are +9.5 and +9.2 dB re 1 kHz, from three things stacked:
   - the D2 + A2 drone, the same level as the melody;
   - the D2 harp;
   - the 72 Hz drum with a 1.25 s tail.
3. **Major: the synced FX are buried** (creaks −17 dB, pours −10.6 dB in band). Music is not ducked for them in s3.
4. **Minor: the music reverb** (T60 2.8 s, 32% wet, a frequency-flat exponential noise IR with no early reflections) puts an outdoor terrace ensemble in a cathedral. The HF decays as long as the LF, which makes the tail sound metallic and artificial.
5. **Minor: the compressor is decorative.** Gain reduction peaks at 1.1 dB. Peak normalisation (`/0.89`) sets the loudness by accident. It should be LUFS-targeted, with an oversampled true-peak limiter.
6. **Minor: s1 has no centre image** (correlation about 0), because all the noise beds are independent L/R noise. That is fine for wind, but the river should have a located, partially correlated body.
7. **Minor: the WAV true peak is −0.97 dBTP.** Many delivery specs want ≤ −1 dBTP, and for AAC −1.5 to −2.

---

## (f) Technical defects: 7/10

| Check | Result |
|---|---|
| Clipping | None (0 samples ≥ 0.999). |
| DC offset | 1.1e-7 / 1.5e-7. Clean. |
| Aliasing | None. All additive partials stay below 7.3 kHz, and KS, chirps and noise are band-limited. |
| Denormals | Not applicable (int16 output). |
| Start / end | The file starts and ends at exactly 0. |
| Note truncation | **Minor.** KS notes are cut by buffer length, with no damping. Low harp notes are still at −3 to −6 dB at the cut. The step (about −40 dBFS) is masked; HF bursts exceed +6 dB at 21.09 s and 53.58 s only. Low notes are audibly "gated". |
| Quantisation | **Minor.** `(mix*32767).astype('<i2')` truncates (it does not round) and has no dither. Low-level truncation distortion occurs in the last 1.5 s fade (−33 to −62 dBFS). |
| Fade shape | **Minor.** A linear-amplitude fade over 57.5–60 s, slightly earlier than the picture fade (57.8–60, `(60-t)/2.2`). |
| Logic bugs | The comment says "lyre doubles at the octave" but the lyre is in unison (octave+1 in `reed`). The comment says "final chord rolled" but the roll offsets are `0.09*deg`, which gives D2 and D3 together and A2 and A3 together. The theme's final D is dropped by the `DUR-0.5` guard. |

---

## Fixes, in priority order

### M1 (critical, music): one master grid, with the cuts on it

Set `BPM = 60`, so `BEAT = 1.0` and the eighth = 0.5 s. All cuts (9, 18.5, 27.5, 37.5, 48) then fall on the eighth-grid. Route **every** onset through one function:

```python
GRID0 = 0.0; EIGHTH = BEAT / 2
def q(t): return GRID0 + round((t - GRID0) / EIGHTH) * EIGHTH
```

Then:
- `play_theme` uses `tt = q(start + b*BEAT)`;
- the drum uses `tt0 = 18.5` (on-grid at 60 BPM);
- the harp loops start at shot boundaries;
- delete the 18.7 s off-grid canon. If heterophony is wanted, make it a deliberate on-grid ornamented variant one beat behind.

### M2 (critical, music): through-composed arc mapped to shots

Replace the seven identical `play_theme` calls with phrase material per shot.

| Shot | Time | Music | Approx. level |
|---|---|---|---|
| s1 | 0–9 | Open dyads on the lyre (D–A, A–D′), the drone pipe enters, a heron call answers. | |
| s2 | 9–18.5 | Phrase **a** (beats 0–7) on the lyre with harp *dyads* (5ths/4ths) on beats 1 and 3, no Alberti. Crescendo to the cut. | −16 LUFS |
| s3 | 18.5–27.5 | "Work song": frame drum pulse locked to the visible shaduf (see S1), call-and-response between the lyre (call) and the pipe (answer) using phrase **a′**. | |
| s4 | 27.5–37.5 | Phrase **b** (beats 8–15) on the double pipe, with the harp in rising fifths. Build to a suspended E–A dyad on 37.0. | |
| s5 | 37.5–48 | **Climax at the cut.** Cymbal plus the full ensemble for 2 bars on D–A, peak about −13 LUFS. Then the drum drops out and the intimate harp, lyre and ornamented pipe play phrase **a** *retuned* (UET VII 126 one-string move, B → B♭ = `128/81`). | peak about −13 LUFS |
| s6 | 48–60 | Return to išartum (B♮). The final phrase **c** (`(12,1,1.5),(13.5,2,0.5),(14,0,2)` augmented) lands on **D at about 55.5 s** with a lyre and harp D–A–D′ dyad. Only the drone and the reverb tail run into the fade. No melodic onsets after 56 s. | |

### M3 (major, historical): replace triads and Alberti with CBS 10996 dyads

Use `DYADS = [(0,4),(1,5),(2,6),(4,7),(5,8),(0,2),(4,6)]` (fifths, fourths, and a few thirds), with a block-and-strum helper `strum(degs, t, spread=0.025)`. In the final chord, use `[(0,-1),(4,-1),(0,0)]` only, rolled low to high at 40 ms.

### S1 (critical, sync): shaduf creaks and pours audible and panned correctly

- **Pan.** Project onto the real camera basis:

  ```python
  fw = normalize([tx-camx, 0, tz-camz]); right = np.cross(fw, [0,1,0])
  sx = (rel @ right) / (rel @ fw); pan = np.clip(sx / 0.65, -1, 1)
  ```

  with the target `tx = -67.5 + 18*f`, `tz = -66` and the shaduf z ≈ −68.7. Only events with `|sx| < 0.75` (in frame) play at full level. Off-screen events play at −12 dB and low-passed at 2 kHz.
- **Level.** Change the creak to `amp = 1.6 / max(1, dist/8)`. Duck the music 4–5 dB during 18.5–27.5 using a sidechain from the creak and pour stems, or simply drop the music bed by 0.6× in that shot.
- **Creak timbre.** A stick-slip pulse train (keep it) driven through 3 wooden resonators (`bp` at about 190, 420 and 950 Hz, Q about 6–10, via `scipy.signal.iirpeak`), plus a rope squeak (a 1.2–2.5 kHz narrow resonance, FM-jittered). Sustain it across the whole lift (u 0.12–0.45) with rising pitch, not just at two instants.
- **Water.** Add a bucket-dip slosh at u ≈ 0.03–0.10. Make the pour a 0.6–0.8 s gush: noise from 300–4000 Hz with random 8–20 Hz AM, plus the impact in the upper basin after a fall delay of `sqrt(2*h/9.81)` (h ≈ 1–1.5 m, about 0.5 s), plus 6–15 Minnaert bubbles (decaying sines from 600–2500 Hz rising about 10%, 20–60 ms).

### S2 (major, ambience): real water, birds and the missing sources

- **River.** Fix the AM: `g = lp(rng.standard_normal(N), 1.5); g = (g - g.mean())/g.std(); am = 10**(0.25*g)` gives about 5 dB of slow movement. Add *lapping* as Poisson events (3–6 per second) of 80–250 ms band-passed noise blobs (200–1200 Hz) with fast attack and slow decay, plus a reed-bed rustle. Partially correlate L/R: `L = a + 0.5b`, `R = a − 0.5b`.
- **Cascades.** Delete the 7 Hz sine AM. Build 4–6 trickle streams, each a 1/f-modulated noise from 400–5000 Hz plus a dense Minnaert bubble field (40–120 per second). Low-pass at 6–7 kHz, pan streams to the falls in frame, and set the level about 6 dB lower (`env 0.14 → 0.06`).
- **Birds.**
  - Sparrows: harmonic FM chirps, `f0 2.8–4.2 kHz`, with 2nd and 3rd harmonics at −8 and −16 dB, two-part "chis-ick" contour, 30–60 ms elements.
  - Laughing dove (resident in Iraq): 5–7 soft hoots at 400–480 Hz with a gentle rise-fall, about 120 ms each, no 28 Hz FM.
  - Grey heron "fraank": a band-passed sawtooth (f0 280–380 Hz with jitter and a downward glide, 0.35 s, formants at about 900 and 2200 Hz).
  - **Add** a hoopoe "oop-oop-oop" in s5 (3 × 90 ms hoots at about 400 Hz, 0.45 s apart).
  - **Add** swift screams in s6 (0.3–0.5 s trills at 5–8 kHz, 25–40 Hz AM) to match the 26 animated swifts.
- **Others.** Palm-rustle crackle (sparse band-passed impulses, 2–8 kHz, density driven by `gust`). A distant donkey bray in s2. Distant worker calls: formant-filtered glottal pulses, or better, short recorded voice samples at −30 dB, kept unintelligible.

### T1 (major, timbre): KS lyre and harp

- **Tuning.** Use a fractional delay: a Thiran 1st-order all-pass in the loop with `d = SR/f - 0.5 - int(...)`. This brings the error to < 0.5 c, so the 27/16 and 32/27 really render.
- **Release.** Apply damping instead of truncation: in the last 150 ms of the note, raise the loop loss (`decay → 0.95`), or multiply by a 120 ms raised-cosine before the buffer end.
- **Body.** 4 resonators (≈ 210, 390, 720, 1300 Hz, Q 4–8).
- **Physical details.** A 2-polarisation model (two delay lines detuned 0.3 c with different decays) for double decay. A 1–3 c downward pitch glide over 40 ms. Sympathetic ringing: feed 3% of each pluck into undamped open-string KS lines for D, A and G.
- **Harp.** Make the "harp" a separate `harp_pluck`: pluck position at 0.5 (comb notch, `buf -= roll(buf, p//2)`), softer 6 ms attack, `bright=0.15`, no lyre body, longer decay.

### T2 (major, timbre): frame drum and cymbals

- **`dum`.** Modal synthesis: f0 ≈ 85 Hz; modes `[1, 1.59, 2.14, 2.30, 2.65, 2.92, 3.16]` × f0, with amplitudes `[1, .5, .35, .3, .2, .15, .1]` and decays of 0.35 s down to 0.08 s. Pitch bend ≤ 4% over 30 ms. Add a fingertip or palm slap (band-pass 1–4 kHz noise, 8 ms).
- **`tak`.** A rim finger-stroke: 2–5 kHz noise, 15 ms, plus a 450–700 Hz shell mode.
- **Dynamics.** Humanise with timing ±8 ms and velocity ±2 dB.
- **Pattern.** Replace it per M3 and (a)-2.
- **Cymbals.** 40–60 random inharmonic partials between 900 and 9000 Hz in beating pairs (±1–3 Hz), decays of 0.6–1.8 s.

### T3 (major, timbre): double pipe

`double_pipe(melody, drone_deg=0)`:
- one breath envelope (1/f noise, ±1.5 dB) shared by both pipes;
- phase-continuous legato across notes (one oscillator whose frequency steps through `np.interp` with 15–25 ms glides);
- spectral tilt tied to breath (brighter when louder: a dynamic low-pass from 2–6 kHz);
- a reed buzz formant around 1.2–1.8 kHz;
- an attack chiff;
- **no vibrato**;
- ornaments: an upper-neighbour grace (30 ms) on long notes and a trill on the penultimate note of phrases.

The drone pipe sits on D3 at −8 dB re melody.

### X1 (major, mix)

- **Drone.** Move to D3 and drop 5 dB, or high-pass the drone at 90 Hz if it stays at D2.
- **Drum.** High-pass the `dum` bus at 55 Hz. In s5 the drum is cut or replaced by finger taps (`env 0.9 → 0.15`).
- **Cascade.** Low-pass at 6.5 kHz, plus a −4 dB shelf above 4 kHz in s4.
- **Music reverb.** Frequency-dependent decay: split the IR into three bands with T60 of 2.0 s (< 500 Hz), 1.6 s (500–3 k) and 0.8 s (> 3 k). Add early reflections at 11, 17, 23, 31 and 43 ms (brick terrace walls), predelay 20 ms, mix 0.2.
- **Ambience reverb.** Early reflections only, with a 0.4 s tail, mix 0.06.

### X2 (minor, master)

- Replace peak normalisation with LUFS normalisation to −16 LUFS integrated (BS.1770 K-weighting; `pyloudnorm`, or `ffmpeg loudnorm` two-pass).
- Use a 4×-oversampled look-ahead limiter at −1.5 dBTP.
- Apply TPDF dither and round when writing:

  ```python
  y = mix*32767 + (rng.random(mix.shape) - rng.random(mix.shape)); np.round(y).clip(-32768, 32767)
  ```

- Make the final fade cos² from 57.8 to 60.0 s, matching `(60-t)/2.2` in `camera.js`.

---

## What works (keep)

- A deterministic, first-principles pipeline. The render is bit-identical, and the shaduf timing exactly reproduces `life.js`, so syncing *can* be perfect once the level and pan are fixed.
- A correct Pythagorean heptatonic in a defensible *išartum* reading, with no Hijaz and no anachronistic instruments.
- Sound instrumentation choices: lyre, vertical harp, pipes, frame drum, small cymbals.
- A good dramaturgical skeleton: a sparse open-fifth opening over the river, the drum arriving with labour, a cymbal on the royal reveal, doves on the summit, a fade with the picture.
- Delivery loudness (−15.3 LUFS, LRA 6.6, AAC TP −1.6 dBTP) with no clipping, DC or aliasing.
- A clean stereo image from 9 s on.
