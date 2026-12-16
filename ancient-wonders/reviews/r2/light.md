# light review — round r2

Method: I viewed every r2 contact sheet and the key stills at full size. On all 145 stills I measured mean level, clipped pixels (≥250) and crushed pixels (<8), and on the horizons I sampled pixel columns. I checked each "r2 changes" claim against the scene source and `lib/wonders.py`. Nothing was edited or rendered.

## 01 Great Pyramid — score 7/10
r1 status: neutral high-key look **mostly FIXED** (warm WB 7200 K, −0.45 to −1.1 EV, sun 6.8 / sky 0.075 confirmed in source). Unfogged reflections **FIXED** (the shot 1 reflection matches the direct view). Shot 3 shadows **FIXED** (long, correct direction). Shot 2 contre-jour facades **PARTLY**. Pyramidion glint **NOT** visible (rough 0.12 is set, but no frame shows a glint).
- [major] Shots 4 and 6: the horizon does not blend. Shot 6 @0180, x=880: sky 217 → far ground 180 → a **dark seam line at 152/120/84** on the terrain edge. Shot 4 @0084: sky 170 → 123 seam → 146 ground. The far desert stays saturated tan right up to the horizon. Cause: probably the toolkit probe bug described under cross-cutting. FIX: fix the probe first, then check that far-ramp ground within 1° of the horizon converges to the sky value.
- [minor] Shot 6: `sun_intensity` 1.0 still gives a flat white 9 px disc with little circumsolar bloom. FIX: compositor Glare (Fog Glow, threshold ~0.9), or rely on the final bloom but check it there.
- [minor] Shot 2 @0120: the camera faces the sun (az 251), yet the camera-facing east face reads ~165, which is too close to the lit faces. FIX: −0.3 EV on this shot, or `sky_bg` 0.06 for it.
- [minor] The pyramidion never catches the sun. FIX: frame one moment of shot 4 or 6 where the sun's reflection vector meets the tip, or accept and drop the claim.

## 02 Hanging Gardens — score 5/10
r1 status: dusk fog wall **FIXED** (sky 254 → ground 230 → 205, a smooth blend). Shot 1 contrast **FIXED**. Rack exposure **FIXED**. Terrace black canopy **NOT fixed**. Gallery monochrome **NOT fixed**.
- [major] Shot 5 (terrace): **42 %, 30 % and 60 % crushed** at 0020, 0120 and 0221 (mean 20–37), which is worse than r1. The notes' "+1.1 EV, leaf translucency 0.5, sky fill" exists in source, but `WalkFill` is 260 W spread over an 8×40 m area 14 m up (≈0.8 W/m², under 20 % of the sun), and `leaf_ao` blackens the crown interiors. FIX: `WalkFill` ~1500 W, a second camera-invisible fill low on the walk's west side, `leaf_ao` strength halved for this shot, exposure +1.5. Target crush below 10 %.
- [major] Shot 4 (gallery): still orange monochrome, mean RGB 105/64/27 (blue at 26 % of red). The `ArchSky` lights are 45 W each on 2.6×2.8 m, which is invisible next to the sun patches. FIX: about 400 W each, and check that the floor beside each arch reads neutral-cool against the warm sun patches.
- [minor] Shot 1: the far plain sits as a band ~45 levels below the sky (231 → 184 within 6 px at y≈100), so the horizon reads as an edge. FIX: toolkit probe fix, and/or `far=(3500, 9000)`.
- [minor] Shot 7: no river glint, although the notes describe a "glinting river". FIX: lower the river roughness to 0.03 for the dusk shot.

## 03 Statue of Zeus — score 6/10
r1 status: overlit cella **FIXED, now overcorrected**. Gold **FIXED** (#E8B85A, metallic, rough 0.2, good highlights). Ivory **NOT as claimed**. White specks **PARTLY**. HeadKey **NOT as claimed**.
- [major] The notes don't match the source. The notes say ivory #EADBB8, SSS 0.15; the source has `Ivory` **#B39878**, sss 0.12. The notes say HeadKey 50 W, higher and to the side; the source has **650 W placed 3 m below and in front of the head** ("thrown up at the face"). The notes say PoolBounce 350 W; the source has 180 W. Result: under warm light, ivory and gold have the same hue, and in shot 6 the face reads as a gold mask. FIX: lighten the ivory to about #D9C7A2 so it separates from the gold. Put HeadKey above and to the side at about 80–120 W, as promised.
- [major] Shots 5–7 are now too dark: **16–34 % crushed**, mean 35–50. The door shaft still never reads as the brightest element; there is no identifiable sun patch on the floor or the oil. FIX: `INT_EXPOSURE` 0.9. Add a camera-visible sun patch: check that the door opening isn't blocked and that `SUN_ELEV`/`SUN_AZ` actually throw the shaft into the cella.
- [minor] Shot 5 @0132: the himation inlays are now coloured, but they read as evenly scattered confetti dots. FIX: cluster them into rosette or lily motifs at about 2× the size, with gold rims.
- Pool reflection (shot 4) is excellent. Exteriors are consistent.

## 04 Temple of Artemis — score 7/10
r1 status: fire **PARTLY**. Sekos gold/amber cast **PARTLY**. Door shaft **FIXED** (a broad trapezoid on the floor in shot 6). Dusk court **FIXED** (4000 W). The hypaethral-roof cause and the real sky light are verified.
- [major] Shot 3 @0020: the altar fire is still a pale salmon/pink translucent sheet. Strength 2.6 against a sunlit court lands in the pale range of the AgX tone curve, where colours desaturate. FIX: raise only the core to about 5, keep the outer ramp #F26A16, and add a dark-red base (#8A2406) at full alpha so the silhouette holds. Alternatively, add a little smoke behind the fire to separate it from the white marble.
- [minor] Shot 6: the statue is mostly dark with a few highlights. At this framing it is ~20 px wide and doesn't read as gold. FIX: raise the `GoldReflector` card emission 4 → 10, or move StatueKey to be frontal-high.
- [minor] Shot 7: the midground plain is near-black (~30) under a bright sky (~170). That is plausible but heavy. FIX: +0.3 EV, or `sky_bg` +20 % for dusk.

## 05 Mausoleum — score 7/10
r1 status: quadriga silhouette **FIXED** (horse bodies measure 37–46 against sky 150–170, with rim light). Harbour water **FIXED** (darker, reflections of the quay and sails). Sunset tomb warmth **FIXED**.
- [minor] Shot 6: the sun disc is a hard 254 white circle with only modest circumsolar glow. FIX: compositor glare, or check the final bloom.
- [minor] Shot 5 (orbit): the sky reaches p95 245 and both marble faces are near-equal in brightness, so the tomb reads flat. FIX: −0.3 EV. Aim the orbit's end so that one face is in shade (sun az 260).
- [minor] Shot 1: no sun glitter. That is correct for this view direction, so no change is needed.

## 06 Colossus of Rhodes — score 7/10
r1 status: shot 2 fog glow **FIXED** (`sky_mix` 0.3, #6E6E88). Pedestal clipping **FIXED**. Crown edges **FIXED** (rays at rough 0.30). Pre-dawn brightness **PARTLY** (mean 177 → 149).
- [minor] Shot 1 (sun −1.2°): it still reads as a bright overcast day, mean 149 with p5 at 50. FIX: a further −0.4 EV.
- [minor] Shot 7 (coda): the fallen bronze is near-black (21/13/9) under a bright sunset sky. A weathered bronze should still show a sky sheen and green patina. FIX: `BronzeWeathered` roughness ~0.45, and raise the verdigris amount.
- Sun progression and shadow direction are consistent. Plaza shadows (85–94) against sunlit walls (233) are correct.

## 07 Lighthouse of Alexandria — score 7/10
r1 status: shot 2 fog wall **PARTLY**. Ocean tile edge **FIXED**. Flame clipping **FIXED** (no white blob). Glitter path **FIXED** (a nice broken path in shot 6).
- [major] Shot 2: the tan wall is gone. In its place is a **50 px band of perfectly uniform colour (150/136/129, zero gradient)** with a darker stripe at the true horizon (135/116/117). Cause: with `far=(3200, 7500)` everything past 7.5 km takes exactly the per-azimuth horizon colour, with no change by elevation, while the sky above it has a gradient. FIX: cap the far ramp at about 0.9, let the real terrain extend to the horizon, and apply the probe fix below.
- [minor] Shot 5: the fire now reads as a soft glowing egg with no tongues at this scale. FIX: more noise contrast in the alpha cut-out, and 2–3 separate tongue lathes.
- [minor] Shot 7: a flat pale band runs along the top of the frame at the horizon (sun −8°). FIX: shift the colour toward a deeper blue-violet and lower the brightness of that band.

## 08 Walls of Babylon — score 6/10
r1 status: passage chrome **FIXED** (`glaze_pass`, per-brick jitter, bounce lights `visible_glossy` False confirmed). Aerial contrast **FIXED**. Lion frieze in shadow **FIXED** (sun az 105 / el 30, lions sunlit with cast shadows). Glaze macro specular **NOT fixed** (the notes admit `GlazeGlint` is off).
- [major] Shot 5 and the whole film: the glaze never shows a specular sheen in any sunlit shot (3, 4, 5, 7), so the hero material reads as matte painted plaster. FIX: give `mat_glaze` a coat of 0.4 at coat roughness 0.08, applied per brick with a slight random normal tilt (±3°), so that some bricks catch the sun at 30° and many small highlights appear. Fix the halo problem by keeping `GlazeGlint` small and placing it so it lies on the mirror direction rather than adding it as a glossy-only light.
- [minor] Shot 2 @0018: 9.8 % crushed in the canyon shade. FIX: +0.3 EV, or a faint bounce from the sunlit wall.
- [minor] Shots 4 and 6: the pavement is near-white (p95 220+), which competes with the gate. FIX: pavement albedo to about #CFC4B0.

## Cross-cutting issues (toolkit-level, affect several films)
- **[major] Probable `_horizon_probe` contamination (from reading the source; not verified with a render).** The probe renders `sc.world` at elevation 0.15°±0.1°. At that elevation, the world mix in `sky()` (MapRange Z 0→0.012) is about **78 % the below-horizon `world_ramp`** and only about 22 % sky. On the first call, from inside `sky()`, `world_ramp` is the default black→white ramp, so the "horizon colour" becomes a greyscale ramp running round the compass from black at due north to white just short of it. That creates a seam at north. Later syncs feed the previous ramp back in. This would explain the dark horizon seams and the unconverged ground in 01 (shot 4 looks north) and the step in 02 shot 1.
  - FIX: during the probe, either set `mr.inputs['From Max']` to 1e-6 (or the mix factor to 1), or probe at ≥1.0° elevation (Z > 0.012), and restore afterwards.
- **[minor] The far ramp converges to 100 % of the flat azimuth-only colour.** This gives featureless bands in high aerials (07 shot 2). FIX: limit `ramp` to about 0.9, or add a small elevation term (sample the probe at two elevations).
- **[minor] `fog_sync` runs once per shot at whatever frame is current.** Its key ignores sky tint, air and aerosol. Film 06 keys the sun within shot 2; the effect is negligible now, but the sync should call `frame_set(f0)` first and include the tint in the key.
- **Fog midground contrast is now good everywhere** (01, 02 shot 1, 05, 08 aerials). Horizons blend well in 02 shot 7, 03 shot 1, 04 shots 1 and 7, and 06 shot 2.
- **Notes accuracy:** film 03's light claims (ivory, HeadKey, PoolBounce) don't match the source. Film 02's fills exist in source but are too weak to have an effect. Reviewers in later rounds should not take r2 notes on trust.
