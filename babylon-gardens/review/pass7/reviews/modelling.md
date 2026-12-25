# Pass 7 review: 3D modelling and spatial integrity
Reviewer role: senior environment and modelling supervisor.

Material used:
- `review/pass7/hanging_gardens_pass7.mp4`, the seven pass-7 contact sheets, and the raw 1920x804 frames (`pass7/shot0..6`).
- The pass-7 diff `e21d30d`: the pavilion structure (N6-1) and the wet strips (N6-2) changed. The other changes are in lighting, figures and fauna.
- 14 diagnostic stills at 1920x804, rendered on port 8263.

Where the files are (all under `/tmp/claude-0/s/256094680244/scratchpad/rev7_modelling/`):
- Views: `views1.json`
- Stills: `out1/*.jpg`
- Crops: `crop_chute34.jpg`, `crop_chute34b.jpg`

How I cite things: frame k of shot i is at t = t0 − 0.5 + k/24.

## 1. Scores

| Area | P1 | P5 | P6 | **P7** | Verdict |
|---|---|---|---|---|---|
| (a) Geometric integrity | 5 | 9 | 9.5 | **9.5** | The new columns, girders and rafters seat cleanly. Each column stands on its 0.25 m limestone base. The rafters (bottom at walk +5.27 m) sit on the girders (top at walk +5.25 m) and run up to the roof slab (`out1/p2_pav_under`, `p7_mid_girder`). The rafters stop at the face of the back wall, x 46.5. I found no clipping with figures, beds or the arbour. The front ±6 columns stand 2.4 m from the guards (z ±3.6) and 2 m from the bed kerb at x 30.5 (`out1/p5_frontcol_base`). I found no new floating objects or z-fighting. |
| (b) Scale & proportion | 7 | 9 | 9 | **9** | The roof is now 6 / 12 / 6 m bays on 0.22–0.26 m posts. That is slender but reads as palm-trunk posts under a light reed roof. The breastwork merlons are still a little heavy, as in pass 6, and that is acceptable. |
| (c) Spatial / structural logic | 4 | 9 | 9 | **9.5** | **Fixed:** N6-1. Girders now run along z on the front and middle rows, and the rafters run front to back with spans of about 6.75–7.25 m. The s6 pull-back at 49.8–53 s reads as a real post-and-beam kiosk: four posts across the front, and rafter ends showing along the eave (`shot6/f0072`, `out1/film_51`). **Residual (minor):** the back-row girder at x = `px1` still spans the full 24 m between the corner posts. It stands 0.25 m clear of the back wall and does nothing, because the rafters bear on the wall (N7-1). It is visible only from under the roof (`out1/p2`, `p3`, `p7`) and does not appear in the film. |
| (d) Modelling detail vs. camera | 5 | 8.5 | 8.5 | **8.5** | **Fixed (mostly):** N6-2. The wet strips now show brick courses and read darker and wet (`crop_chute34`, 34 s). The strip has a hard rectangular edge and is a little red-saturated, but that is polish. **Not fixed:** N6-3. The service range's west face is still a blank pale slab in s1, 5–9 s (`out1/film_06`, right of the corner tower). |
| (e) Vegetation placement | 6 | 8.5 | 8.5 | **8.5** | Unchanged. The vine stocks still come straight out of the paving with no pit (N6-4). No crown clips the new girders or columns. The cypress pair still clears the eave (`shot6/f0072`). |
| (f) Rig animation | 5.5 | 9 | 9 | **9** | Unchanged. The operator-stage sawtooth is deferred (N6-5). |

**MUST-FIX: none.** N6-1, the only pass-6 must-fix, is resolved. Everything below is polish.

## 2. Status of pass-6 findings

| # | Finding | Status | Evidence |
|---|---|---|---|
| N6-1 | The pavilion roof spans 24 m clear | **Fixed** | `architecture.js buildPavilion`: posts at `(px0, ±6)` and `(pmx, ±6)`, girders along z on three rows, and rafters along x. In the s6 film the front is now 4 posts with bays of 6 / 12 / 6 m (`shot6/f0072`, `out1/film_495`, `film_51`). In s5 the new posts form a second, darker colonnade behind the arbour, exactly as projected, and they do not crowd the royal party (`shot5/f0084`, `out1/film_45`). In s5a they frame the reverse view at the left and right edges (`out1/film_40`). The one leftover is the back-row girder (N7-1). |
| N6-2 | Wet strips read as pale plaster | **Fixed (polish remains)** | `water.js buildCascades` now uses a `M.brick` clone (`0x8a7a68`, roughness 0.3). Courses are visible and the strips read darker than the dry wall (`crop_chute34`). The edges are hard, so the strip shows as a rectangle beside the fall where parallax pushes the fall sideways (N7-2). |
| N6-3 | Blank 28 m service-range west face | **Not fixed** | `out1/film_06` (6.5 s). |
| N6-4 | Vine stocks have no pit or collar | **Not fixed** | No change in `vegetation.js` or `architecture.js`. |
| N6-5 | Operator-stage sawtooth | **Not fixed (deferred)** | — |
| N6-6 | Niche courses misaligned with the wall | **Not fixed (very minor)** | Not visible in the film. |

## 3. New findings

### N7-1. The back-row girder spans 24 m against the wall with no purpose (polish)
- **Code:** `architecture.js buildPavilion`. The loop `for (const x of [px0, pmx, px1]) beams.push(box(x − 0.25, …, pz0 − 0.25, x + 0.25, …, pz1 + 0.25))` puts a free 24.5 m beam at x 45.75–46.25. There is a 0.25 m air gap to the wall face at 46.5, and it rests only on the two back corner posts.
- **Fix (pick one):**
  - Embed it as a wall plate. Change the `px1` entry to `box(px1 + 0.5, y + ph + 0.25, pz0 − 1.3, px1 + 0.9, y + ph + 0.65, pz1 + 1.3)`, so it runs inside the wall. Alternatively, drop `px1` from that loop.
  - Or add the posts at `(px1, ±6)` as well, which makes all three rows consistent. Those posts stand 0.5 m in front of the wall, beside the glazed surround (|z| ≤ 2.6), so they are clear of it.
- **Visibility:** only from under the roof, never in the film.

### N7-2. Wet strips have hard rectangular edges (polish)
- **Where it shows:** at 34 s, the darker brick panel shows as a crisp rectangle wider than the fall. On the lower tier-1 chute it shows to the left of the sheet (`crop_chute34`).
- **Fix (`water.js` wet strip):**
  - Narrow it to `w/2 − 0.05`.
  - Or give it a vertical alpha gradient that fades out over the bottom 0.4 m and the side 0.1 m: `transparent: true` plus an `alphaMap`. Keep `depthWrite: false` and `polygonOffset` −1.
  - Lower the saturation slightly with `color 0x857a6e`.

## 4. Top-6 prioritised fixes

**MUST-FIX: none.**

**Polish**

1. **N6-3, service range west face** (`architecture.js` service range, `x === -70` branch). Add a mud-brick toothing course `box(x − 0.45, h − 1.2, z0, x, h − 0.9, z1)` and two or three slit windows (`M.gallery`, 0.5 × 1.2 m at y 6–7). This is the most visible remaining blank surface, in s1 at 5–9 s.
2. **N7-1, back-row girder.** Turn it into an in-wall plate at x `px1 + 0.5 … px1 + 0.9`, or add posts at `(px1, ±6)`.
3. **N6-4, vine stocks.** At each summit arbour stock, add a 0.6 × 0.6 m `M.soil` pit at `yy + 0.01` with a 0.08 m brick kerb.
4. **N7-2, wet strips.** Soften the edges, narrow the strip to `w/2 − 0.05`, and desaturate it to `0x857a6e`.
5. **N6-5, operator stage** (deferred). Add a stepped north return in `people.js makeShaduf`.
6. **N6-6, niche courses.** Offset the triplanar UV by 0.45 m. This only shows in close views.
