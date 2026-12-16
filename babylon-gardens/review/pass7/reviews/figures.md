# Review, pass 7: human figures (dress, regalia, hair and beards, social roles, posture, gesture, proportions, grounding)

Reviewer role: historian of Ancient Near Eastern dress and daily life, and character-animation supervisor.

**Evidence.** All files are in `/tmp/claude-0/s/256094680244/scratchpad/rev7_figures/`.
- `out/`: 12 diagnostic stills at 1600x670, rendered on port 8266 from the same camera definitions as pass 5/6 (`b01 b03 b04 b07 b08 b09 b11 b13 b20 b25`), plus `c01`/`c02`, two summit overviews to check the new pavilion columns against the figures.
- `crops/` (from the raw 1920x804 pass-7 frames):
  - `s5_42.5.png` (shot5 f0024)
  - `s5_44.5_party.png` (f0072)
  - `s5_44.5_hems3x.png` (3x, the hems and contact shadows; compare with `rev6_figures/crops/s5_44.5_feet.png`)
  - `s5_47.5_party.png` (f0144)
  - `s5_46.5_arm3x.png` (3x, f0120, the pointing courtier and the harpist)
  - `s5a_40.0.png` (shot4 f0072)
  - `s3_22.5_full.jpg` (shot2 f0108)
- What changed for figures in pass 7 (commit e21d30d): the `addContactShadow` gradient stops are now `0/1, 0.6/0.95, 0.75/0.5, 1/0`, and the summit call in main.js:233 is `addContactShadow(p, 0.42, 0.7)`. Nothing else in `people.js` or in the figure staging changed. The pavilion got column pairs at x 32.5 and 39.25, z ±6. No summit figure stands within 2 m of them (the largest |z| is the gardener at 5.0, x 24.6, and the priest at 3.75), so nothing intersects. `c01` and `b01` confirm this.

## 1. Scores

| | criterion | pass 1 | pass 5 | pass 6 | **pass 7** |
|---|---|---|---|---|---|
| a | costume accuracy by social role | 4 | 9 | 9 | **9** |
| b | hair, beards, grooming | 5 | 8 | 8 | **8** |
| c | props, activities, social plausibility | 4 | 9 | 9.5 | **9.5** |
| d | anatomy, proportions, silhouette, faces and hands | 4 | 7.5 | 7.5 | **7.5** |
| e | animation believability (incl. grounding) | 3 | 8.5 | 8.5 | **9** |
| f | anachronism and cultural correctness | 5 | 9 | 9 | **9** |
| | **overall** | **4** | **8.5** | **8.5** | **8.5 (upper)** |

**Justification**

**(a) 9, unchanged.** Dress is correct by rank in every s5 frame (`crops/s5_44.5_party`, `s5_47.5_party`):
- King: red rosette robe, a fringed blue shawl crossed twice, a tall cap with a gold diadem, and a gold-knobbed sceptre.
- Queen: blue rosette robe, bleached veil with red edging, gold diadem.
- Beardless attendants carry the parasol and whisk.
- Bearded courtiers wear fringed sashes and fillets. Guards have pointed helmets and wicker shields.
- In s5a, seen from behind (`crops/s5a_40.0`, 40.0 s), the woman attendant's brown mantle still reads as a plain bell with no visible edge trim (N24 residue). Polish.
- Why not 10: the robes are lathe cones with no drape. That is within the stylisation budget.

**(b) 8, unchanged.** No change in code. The beards and fillets read correctly at film scale. Examples: the harpist and the pointing courtier in `crops/s5_46.5_arm3x`, and the king at 47.5 s. The flat moustache tab in 3/4 view (`out/b03`) is unchanged (N28).

**(c) 9.5, unchanged.**
- The lotus is held at the upper chest, clear of the face, at 44.5–47.5 s.
- The vertical angular harp, the lyre, the whisk and the parasol are all correct to the Ashurbanipal garden-party and audience reliefs.
- The courtier's gesture of address from 45.5 s is socially right. Its form is not (see d/e, N30).

**(d) 7.5, unchanged.**
- The hands are still mittens.
- There is still a chin crease on beardless faces at close range (`out/b04`, N26). It is invisible at film scale.
- The pointing arm is still a straight, rigid rod at chest height (`crops/s5_46.5_arm3x`, 46.5 s). The upper arm and forearm are collinear.

**(e) 9 (+0.5). The grounding fix landed.**
- At 3x (`crops/s5_44.5_hems3x`, 44.5 s) the king, the queen, the parasol bearer and the courtiers now each have a dense dark line right at the hem/paving junction, with a short falloff of about 10 cm.
- Compare pass 6 (`rev6_figures/crops/s5_44.5_feet`): there the pool was a pale smudge reaching 25 cm out from the hem.
- The figures now sit firmly on the paving in the s5 front shot (`out/b01`, film 42–48 s) and in the s6 pull-out (48.25–49.75 s).
- The shaduf operators' rhythm and stance are unchanged and clean (`crops/s3_22.5_full`).
- Why not higher: the rigid pointing arm (N30) is the one visibly "puppet" motion left in the hero shot.

**(f) 9, unchanged.** Nothing anachronistic was added. The reasons it is not 10 are unchanged:
- The regular polka-dot rosette field simplifies the appliqué rosettes.
- The Assyrian parasol is assumed for Babylon, which the dossier accepts.

---

## 2. Status of pass-6 findings

| # | finding | status | evidence and notes |
|---|---|---|---|
| N29 | Contact shadow a wide smudge | **Fixed** | Gradient `0/1, 0.6/0.95, 0.75/0.5, 1/0`, radius 0.42, opacity 0.7 (main.js:233). There is now a dense contact core at the hem (`s5_44.5_hems3x`, `b01`, `b11`, `b25`). The optional slightly smaller king radius (0.5 vs 0.42) was not taken. Not needed. |
| N30 | Pointing courtier's arm straight and rigid | **Not fixed** | `s5_46.5_arm3x`, `s5_47.5_party`: the arm is still straight and roughly horizontal at chest height. people.js:593 is unchanged. |
| N26 | Chin crease on beardless faces | **Not fixed** | `b04` is identical to pass 6. Close range only. |
| N28 | Moustache projects as a tab in 3/4 | **Not fixed** | `b03` is unchanged. Polish. |
| N24 residue | Attendant mantle trim does not read | **Not fixed** | `s5a_40.0`: the back of the brown mantle is plain. Polish. |
| N21 residue | River operator reach (0.54) | **Not fixed (accepted)** | Unchanged. The ready pose covers the gap. |

---

## 3. New findings

No new defects in the figures.

Checked and found fine:
- **Pavilion columns vs figures.** The new pairs at (32.5 / 39.25, ±6) are well clear of every figure and every walker path. The walkers run at z −1.75 to 1.75, the guards stand at ±3.6, and the gardener at (24.6, 5.0) is outside the pavilion. The columns frame the party more convincingly in 42–48 s. That is a gain for the scene's reading as a royal kiosk audience.
- **Summit paving tint.** This was a lighting change. The robes' colour contrast against the paving is unchanged or slightly better. The queen's blue no longer sits on an olive ground.
- **No regressions** at 42.25–47.75 s, 37.75–41.75 s or 48.25–51.75 s in:
  - the whisk, harp, lyre, guards or priest
  - the s5a back views
  - the s6 pull-out

---

## 4. Top-6 prioritised fixes

**MUST-FIX: none.** Nothing in the figures would make an expert viewer object at delivery resolution. The one pass-6 item that was taken (N29) is fully fixed.

**Polish, in order of value per minute:**
1. **N30, bend the pointing arm** (visible in s5 at 45.5–48 s, the only remaining figure motion that reads as rigid in the hero shot).
   - In `rig.gesture`, people.js:593, change the target to `new V3(-0.26 + 0.03*Math.sin(t*1.1), 1.48 + 0.06*w + Math.sin(t*0.7)*0.03, 0.32 + 0.04*w)`.
   - This brings the hand closer and higher, to about face height. The IK then bends the elbow about 30–40°, which matches the relief gesture of address.
   - About 2 min.
2. **N24 residue, mantle trim** (s5a 37.5–42).
   - In the woman/veil mantle builder, widen the edge strips to `Math.PI * 0.09`.
   - Add a 3 cm hem band in `veilTrim` (0x2f4f8a) around the mantle's lower edge.
   - About 10 min.
3. **N26, chin crease.** Merge the chin into the skull geometry for beardless types (eunuch, queen, woman, priest). Code is in the pass-5 review. About 15 min. Close range only.
4. **N28, bow the moustache.** Use `BoxGeometry(0.075, 0.014, 0.025, 6, 1, 1)` with `z -= 0.012*(x/0.0375)**2` on its vertices. About 5 min. Close range only.
5. **Harpist hand placement** (very low).
   - The right hand rests below the strings near the soundbox foot (`s5_46.5_arm3x`).
   - Raise the pluck target 0.12 m so the fingers meet the strings mid-height, as on the Ashurbanipal relief.
   - About 3 min.
6. **River operator shuffle** toward the tank in u 0.5–0.8 (optional; the contact goes from 0.54 to about 0.75).

Verdict: the figures are historically sound and at final quality for this render budget. Grounding, the last visible weak point in pass 6, is now solved. Nothing blocks delivery.
