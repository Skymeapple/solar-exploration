# Review, pass 6: human figures (dress, regalia, hair and beards, social roles, posture, gesture, proportions, grounding)

Reviewer role: historian of Ancient Near Eastern dress and daily life, and character-animation supervisor.

**Evidence.** All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev6_figures/`.
- `out/`: the same 31 diagnostic stills as pass 5 (b01–b25 plus six film-camera stills), re-rendered on port 8266 at 1600x670 from the identical `views.json`, so passes compare like for like.
- `crops/` (from the raw 1920x804 frames):
  - `s5_42.5.png` (shot5 f0024)
  - `s5_44.5_party.png` (2x, f0072)
  - `s5_44.5_feet.png` (3x, hems and contact shadows)
  - `s5_47.5_party.png` (2x, f0144)
  - `s5_arm_seq.png` (f0096/0120/0144/0160, the pointing courtier)
  - `s5a_40.0.jpg` (shot4 f0072)
  - `s3_22.5_full.jpg` (shot2 f0108)
- What changed in pass 6 for figures: commit fe6f66e changed the lotus hold and aim, and the contact-shadow defaults and gradient. Commit 7eb663f changed the summit call site to `addContactShadow(p, 0.55, 0.55)`. Nothing else in `people.js` changed.

## 1. Scores

| | criterion | pass 1 | pass 2 | pass 3 | pass 4 | pass 5 | **pass 6** |
|---|---|---|---|---|---|---|---|
| a | costume accuracy by social role | 4 | 7.5 | 8.5 | 9 | 9 | **9** |
| b | hair, beards, grooming | 5 | 6 | 7 | 7.5 | 8 | **8** |
| c | props, activities, social plausibility | 4 | 6 | 8 | 8.5 | 9 | **9.5** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | 5.5 | 6.5 | 7 | 7.5 | **7.5** |
| e | animation believability (incl. grounding) | 3 | 6 | 7.5 | 8 | 8.5 | **8.5** |
| f | anachronism and cultural correctness | 5 | 7.5 | 8.5 | 9 | 9 | **9** |
| | **overall** | **4** | **6.5** | **7.5** | **8** | **8.5** | **8.5** |

**Justification**

**(a) 9, unchanged.**
- In every s5 frame the dress is correct by rank (`crops/s5_44.5_party`, `s5_47.5_party`):
  - King: red rosette robe with a fringed blue shawl crossed twice, a tall *kulūlu*-type cap with a gold diadem, and a gold-knobbed sceptre.
  - Queen: blue rosette robe, bleached veil with red edging, gold diadem.
  - Beardless *ša rēši* attendants carry the parasol and whisk.
  - Bearded courtiers wear fringed sashes, and guards have pointed helmets and wicker shields.
- From behind in s5a (`crops/s5a_40.0`) the attendant's brown mantle reads as a mantle over the white robe. It is still a stiff bell, and the 4.5 cm edge trim does not register at 1920 px (pass-5 residue, polish).
- Why not 10: these are lathe cones with no drape or hem weight. That is within the stylisation budget.

**(b) 8, unchanged.**
- No code changed. The king's beard and moustache read correctly at film scale (`s5_47.5_party`).
- The moustache is still a flat tab in 3/4 view (`out/b03`, N28 open).

**(c) 9.5 (+0.5).**
- **The lotus is now right.** In `out/b21` and `crops/s5_44.5_party` / `s5_47.5_party` a white five-petal blossom sits on the upper chest against the blue robe, offset to her right. The stem runs down to her hand at the waist. Her face is clear.
- This now reads exactly as the queen's "held flower" motif. The "white bib" reading from pass 5 is gone.
- The courtier's raised, outstretched right arm from 45.5 s (`crops/s5_arm_seq`) reads as the attested Assyrian-Babylonian hand-raised gesture of address and pointing. It is appropriate.
- The priest still stands alone with his bowl. This is deferred and accepted.

**(d) 7.5, unchanged.**
- The chin crease on beardless faces is still present: a wavy line across the lower face at mouth height on the queen and the attendant (`out/b04`). It is invisible at film scale (`s5_47.5_party`).
- The hands are still mittens. Accepted at this budget.

**(e) 8.5, unchanged. Grounding is better, but it is still the weakest visible point in s5.**
- At 3x (`crops/s5_44.5_feet`) the king and queen now have a soft dark pool under the hem that follows them. The queen's attendant behind them has one too.
- The figures no longer look pasted onto the paving. But the shadow is now a **wide, soft smudge**: the main.js call uses radius 0.55 against a hem radius of about 0.3, at opacity 0.55. So there is no dense contact line where the hem meets the stone. The darkening spreads 25 cm beyond the hem and reads as faint ground staining rather than occlusion.
- The ready pose and the shaduf rhythm are unchanged and clean in s3 (`crops/s3_22.5_full`).
- The river operator's contact is still about 0.54. Accepted.

**(f) 9, unchanged.** Nothing anachronistic was added. The reasons it is not 10 are the same as in pass 5:
- The regular polka-dot rosette field is a simplification of rosette appliqués.
- The Assyrian parasol is assumed for Babylon, which the dossier accepts.

---

## 2. Status of pass-5 findings

| # | finding | status | evidence and notes |
|---|---|---|---|
| N25 | Lotus at the queen's chin | **Fixed** | `hold.R (-0.1, 0.98, 0.3)`, aim (0.22, 1, 0.45). The blossom is at the upper chest and clear of the face (`b21`, `s5_44.5_party`, `s5_47.5_party`). |
| N27 | Contact shadows too faint | **Partly fixed** | The new texture gradient (core 0.9 to 0.55) is good. But the lighting pass overrode the call to radius **0.55**, opacity 0.55 (main.js:233). The pool is now wider than the hem by 25 cm and has no tight contact core (`s5_44.5_feet`). It is better than pass 5 and acceptable. See N29. |
| N26 | Chin crease on beardless faces | **Not fixed** | `b04` is identical to pass 5. Close range only. |
| N28 | Moustache projects as a tab in 3/4 | **Not fixed** | `b03` is unchanged. Polish. |
| N24 residue | Attendant mantle trim too thin to read | **Not fixed** | `s5a_40.0`: the back of the mantle is plain brown. Polish. |
| N21 residue | River operator reach (0.54) | **Not fixed (accepted)** | The ready pose covers the gap. |

---

## 3. New findings

### N29. LOW (s5 42–48): contact shadow is a wide smudge, not a contact

**Evidence:**
- `crops/s5_44.5_feet`: the darkening under the king and queen fades out gradually over roughly 0.25 m beyond the hem. The hem/paving junction itself is no darker than the pool.
- The `contactMat` opacity comes from the first call only. All summit calls pass the same value, so this is not a bug today. But a per-figure radius only works through `scale`, not through opacity.

**Fix:**
- main.js:233: `addContactShadow(p, 0.42, 0.7)` for everyone, and 0.5 for the king (`p === king`).
- In `addContactShadow`, people.js ~623, set the gradient stops to `0 → 1, 0.6 → 0.95, 0.75 → 0.5, 1 → 0`.
- This gives a dense ring right at the hem radius of about 0.3 and a short falloff.
- If the lighting reviewer wants the broader pool kept, layer it instead: add a second, larger (0.6, opacity 0.25) decal under the tight one.

### N30. POLISH (s5 45.5–48): the pointing courtier's arm is perfectly straight and rigid

**Evidence:** `crops/s5_arm_seq`. The forearm and upper arm are collinear and nearly horizontal at shoulder height, with only a 4 cm sine sway. On the reliefs the gesture is a raised forearm with the elbow bent, the hand at or above face height, and the index finger extended.

**Fix (people.js `rig.gesture`, ~593):** set the target to `new V3(-0.26, 1.48 + 0.06*w, 0.32 + 0.04*w)`. That keeps the hand closer and higher, so the IK bends the elbow about 30–40°.

### Checked and found fine
- There are no regressions in the whisk, harp, lyre, guards, labourers, the hoeing gardener, the jar-carrying woman or the donkey driver (pass-5 view set re-rendered: `out/b07`–`b20`).
- The king is under the canopy throughout s5.
- The diadems read as gold.
- The s3 operators stand on their stepped stands with no float (`s3_22.5_full`).
- The veiled women and beardless attendants are still distinct from the bearded courtiers at film scale.

---

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** Nothing in the figures would make an expert viewer object at delivery resolution. Both pass-5 polish items that were taken (N25 and N27) landed. N25 is fully fixed and N27 is mostly fixed.

**Polish, in order of value per minute:**
1. **N29, tighten the contact shadow.** In main.js:233 use radius 0.42 and opacity 0.7 (0.5 for the king). Use gradient stops 0/1, 0.6/0.95, 0.75/0.5, 1/0. About 5 min. Visible in s5.
2. **N30, bend the pointing arm.** Gesture target (-0.26, 1.48+0.06w, 0.32+0.04w). About 2 min. Visible in s5 45.5–48.
3. **N26, chin crease.** Merge the chin into the skull geometry for beardless faces (code in the pass-5 review). About 15 min. Close range only.
4. **N24 residue, mantle trim.** Widen the edge strips to `Math.PI * 0.09` and add a 3 cm hem band in the trim colour. Visible in s5a.
5. **N28, bow the moustache.** Use `BoxGeometry(0.075, 0.014, 0.025, 6, 1, 1)` with `z -= 0.012*(x/0.0375)**2`.
6. **River operator shuffle** toward the tank in u 0.5–0.8 (optional; contact 0.54 → about 0.75).

Verdict: the figures are historically sound and at final quality for this render budget. Nothing blocks delivery.
