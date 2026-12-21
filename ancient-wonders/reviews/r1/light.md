# light review, round r1

I reviewed all eight films. Film 03 had no pack in `reviews/r1/03/`, so I reviewed it from `/tmp/claude-0/s/435046331946/scratchpad/r03final4/sheet.png` and its shot PNGs. I also measured exposure on every still (mean level, percentage of clipped pixels at ≥250 and of crushed pixels at <8).

## 01 Great Pyramid: score 5/10
- **[major] All shots: late-afternoon light reads as neutral, high-key midday.** The stated light is a 15° sun at 3900 K, but the stills average about 180–200 with neutral or cool RGB (shot 5 is blue-dominant). Shadow faces are barely darker than lit ones: in shot 4 the east face (N·L < 0 at az 251°) is nearly as white as the sunlit south face. At 15° elevation the shadow side should be 3–4 stops down, and the whole frame should be warm. The constant emissive fog (#D8C7A8, strength 0.95) also fills shadows from 150 m onward.
  - FIX: in `W.set_fog` drop strength to about 0.5 and darken the colour to about #B89E7A. Lower the per-shot `expo()` by about 0.5 EV in shots 3–6. Raise `sun_strength` against `sky_strength` (for example 6.5 / 0.10). Add the warm-ward grade before the final pass.
- **[major] Shots 1–2: water reflections disagree with the direct view.** The fog group multiplies by `Is Camera Ray`, so mirrored rays are unfogged. The pyramid, sail and valley temple show as dark, saturated reflections under pale, fogged originals (shot 2 at 0120 shows this most clearly).
  - FIX (toolkit): apply the fog factor to camera **and** glossy rays (`Is Camera Ray` + `Is Glossy Ray`, clamped), using ray length for glossy rays.
- **[major] Shot 3 (haulers).** The casing face fills about 60 % of the frame as a featureless cream plane, and the course bump of 0.05 is invisible. The figures' cast shadows read short and soft, not about 6 m long toward frame-right as a 15° sun from WSW requires. Their bodies look front-lit, not side-lit from the left.
  - FIX: check the shadows from `Sledge` and the walkers against the sun (render a single frame with `sun_angle` 0.3). Raise `courses.depth` and `bump` on `TuraCasing` to about 0.15, so the grazing light shows the joints.
- **[minor] Shot 2 (contre-jour).** The east facades of the valley temple and pyramid face the camera in shadow, yet render as bright as the sky. FIX: same as above (lower fog strength).
- **[minor] Pyramidion catches no glint.** It has `spec` 0.55 and rough 0.22, but shots 4 and 6 show no glint at all. FIX: lower rough to 0.12 or add slight metallic gilding if that is historically justified.

## 02 Hanging Gardens: score 6/10
- **[blocker] Shot 7 (dusk): a fog wall stands at the horizon.** `dusk()` lowers the sun to 5° but never calls `set_fog`. The distant city therefore glows in daytime #D6BE98 at strength 1.0, in a pale band brighter than the mauve sky, and meets it at a hard line.
  - FIX: in `light()` pass fog per state, for dusk about `set_fog(dist=3000, color='#9E7E70', strength=0.45)`, so its luminance matches the sky just above the horizon.
- **[major] Shot 5 (terrace): black canopy.** About 35 % of pixels are crushed and the tree crowns are near-black against a hot sky. The promised dappled sun on the path barely appears.
  - FIX: raise the `garden` exposure to about +1.1. Add `mat_leaf` translucency 0.5 for backlit leaves. Thin the west-side canopy so sun patches reach the path, or add a hidden low-energy sky-coloured area fill above the walk.
- **[major] Shot 4 (gallery): monochrome orange.** Mean RGB is 72/34/10, with the blue channel near zero. The 2100 K lamp, orange brick and +1.4 EV leave no cool skylight through the arches, so the space reads as tinted, not lit.
  - FIX: add a 6500 K area light in each west arch opening (`visible_camera` False) at about 30 % of the sun patch. Cut the exposure to +1.0.
- **[minor] Shot 1: low contrast.** Fog at 2.6 km with `maxf` 0.85 washes the city out. FIX: dist 4000, maxf 0.7.
- **[minor] Shot 6 (rack).** The sky behind Etemenanki sits at a pale clip, and the vine spray has no rim light even though the sun is low. FIX: −0.3 EV.

## 03 Statue of Zeus: score 5/10
- **[major] Shots 3–7: cella is overlit and unmotivated.** It reads like a bright museum: columns and walls are near-white, and 14 % of shot 4 at 0037 clips (the left column and the pool kerb). The light comes from `PoolBounce` (900 W), `CellaFill`, `CeilingSkyBounce` and `HeadKey` at once, so the sun shaft through the door, which is the motivating key, never reads as a distinct patch on the oil.
  - FIX: lower `INT_EXPOSURE` to about 0.6. Halve `CellaFill` and `CeilingSkyBounce`. Cut `PoolBounce` to about 350 W. Let the door shaft be the brightest element, with a contrast ratio of at least 8:1 against the aisles.
- **[major] Gold reads as brown bronze, ivory as matte white plastic.** The himation and throne are orange-brown with few highlights, and the face and feet are flat white with no warm translucency (shots 5–6). Chryselephantine needs warm cream ivory with subsurface scattering, and gold needs bright small highlights from the lamps.
  - FIX: set ivory to about #EADBB8 with subsurface weight 0.15 and radius about 2 mm. For gold, use base about #E8B85A, metallic 1, roughness 0.18–0.22. Glossy blur 2.0 kills the lamp highlights, so drop `blur_glossy` to 1.0 and clamp indirect light instead.
- **[major] Shots 5–6: firefly-like white specks.** Isolated white dots sit on the himation, chest and beard (shot 5 at 0204, shot 6 at 0030 and 0163). Whether they are white Voronoi inlays or fireflies, they read as render faults.
  - FIX: tint the inlays (cream, blue, green only) and make them larger than about 4 px at final resolution. Keep `sample_clamp_indirect` at or below 1.5.
- **[minor] Shot 6: face is clipped white.** The hidden 5200 K `HeadKey` produces a frontal, sourceless look while 15 % of the frame is crushed. FIX: move `HeadKey` higher and to the side (more top light, toward the door), at about 50 W.
- **[minor] Exteriors (shots 1–2) are consistent.** The sun at az 86° and 18.5° matches the tree shadows. No issue.

## 04 Temple of Artemis: score 6/10
- **[major] Altar fire (shot 3) and torch flames (shot 6) render as pink or white solid cones.** `Fire` #FF7A1E at strength 5 and `FireCore` at 9 are pushed into AgX desaturation, and the cones are hard-edged.
  - FIX: use the film 07 approach: lathe tongues with a #9A2A08→#FFB45A emission gradient, an animated noise alpha cut-out, and strength about 2–3. Use blackbody 1600–1800 K for the core only.
- **[major] Shot 6 (sekos): gold statue and amber cast.** The cult statue reads as dark brown, not gold. `StatueKey` at 60 W is too weak and the gold has little to reflect, while the whole frame is amber (blue mean about 4). The 5400 K `CourtFill` meant to stand in for daylight does not register.
  - FIX: lower the exposure to +0.5 and raise `CourtFill` so daylight stays cool. Add a small warm reflector card (camera-invisible, glossy-visible) before the statue so the gold gets highlights.
- **[minor] Shot 6: the door shaft is a thin laser line.** A low sun through a doorway several metres wide should lay a broad trapezoid on the floor. FIX: check what is occluding it (pronaos columns, `WallSun` placement). Enable the `Haze` volume at final samples only.
- **[minor] Shot 7 (dusk): the altar court is brighter than the facade.** This is with the sun at 2.2°, and the fire's 9000 W point light over-reaches. FIX: about 4000 W.
- Sun direction and shadow continuity in shots 1–5 are correct (shadows fall away from the camera toward the east).

## 05 Mausoleum: score 6/10
- **[blocker] Shot 6 (quadriga): the "silhouette" is front-bright.** The sun disc sits just above the horses (shot 6 at 0108), yet their camera-facing (shadow) sides are as bright as the sky. The planned silhouette fails, and the sun reads as a dull white moon because `sun_intensity` is 0.25 with no glare.
  - FIX: exposure about −2.3 for this shot. Darken the shadow fill by lowering `sky_bg` to 0.06 for this shot. Raise the sky node's `sun_intensity` to about 1.0, or add a compositor glare so the disc blooms. Rim light will then come for free.
- **[major] Shot 1: harbour water is a flat, saturated blue plane.** It shows no Fresnel gradient toward the horizon and no sun glitter. Boats cast dark oval shadows on the water as if on an opaque floor.
  - FIX: lower `mat_water` base colour to about #0E2A33 so reflection dominates. Set wave_strength to about 0.6. Use a lower roughness (0.03).
- **[minor] Shot 7 (sunset epilogue): the tomb reads cool grey.** The sky is 2900 K orange, so the epilogue lacks the warm last light. The tomb is physically in shadow from this angle, which is defensible. FIX: aim the camera about 20° further north so the sunlit west faces show.
- Frieze (shot 4) raking shadows to the east are correct and good.

## 06 Colossus of Rhodes: score 7/10
- **[major] Shot 2 (sunrise): unlit fog glows.** The anti-solar sky and Belt of Venus are correct and beautiful. But the occluder-shadowed hills and town blend toward an unlit emissive fog colour (#9B9AA6), so the distant shadowed terrain glows brighter than the shadowed foreground. That undercuts the "only the statue is sunlit" idea.
  - FIX: fog strength about 0.35, colour about #6E6E88.
- **[minor] Shot 1 (pre-dawn).** At −1.2° with +1.2 EV, mean luminance is 177, which reads as an overcast day. FIX: exposure +0.5.
- **[minor] Shot 4: white pedestal faces near-clip.** FIX: −0.3 EV, or a marble albedo of about #E6DCCB.
- **[minor] Shot 5: hard crown edges.** Polished bronze `mat_bronze` reads well, but the crown rays clip at their edges. FIX: raise roughness to 0.3 on the rays.
- Sun progression across cuts is good: 1.0→1.29° (shot 2), then 3.5, 4.5, 5 and 6° (shots 3–6), all at az 60°.

## 07 Lighthouse of Alexandria: score 6/10
- **[blocker] Shot 2 (aerial): fog wall.** Behind the city sits a flat tan band (fog #E2B48A), then a dark line, then a purple sky (shot 2 at 0120). The far terrain and the sky do not meet.
  - FIX: same toolkit fix as below. Set this shot's fog to dist about 6000, matched to the twilight horizon colour (about #B08A86), or extend the terrain so the horizon is the sea and is fogged consistently.
- **[major] Shot 2: the Ocean modifier tile shows a hard rectangular edge** against the calm harbour plane, causing a specular discontinuity at frame bottom. FIX: move `ocean` offset or enlarge it for this shot. Alternatively, give the calm plane matching bump (wave_strength about 0.3).
- **[major] Shot 5 (ignite): the flame core clips to a white blob** with a pink rim, so the fire loses its form. FIX: cap fire emission (fire_base × gain) so only the core touches 1.0 after AgX. Add #FF8A2A to the outer tongues.
- **[minor] Shot 6 (beacon): no glitter path on the swell.** A 135 mm view of a point source over swell should throw a vertical glitter path, and none shows. FIX: lower ocean material roughness to 0.02, and give the beacon a camera-invisible small sphere light so reflections pick it up.
- Twilight progression across shots 3→7 (1.5°, −1.2°, −4°, −5.5°, −8°) is well managed.

## 08 Walls of Babylon: score 6/10
- **[major] Shot 6 (through arch): passage glaze reads as brushed chrome.** It shows blotchy pink and violet smear reflections and a vertical seam (shot 6 at 0096). The glossy coat reflects the warm paving and the hidden `PassageBounce` lights. Glazed brick is a dielectric, so its reflections should be weak, blue-tinted and broken per brick.
  - FIX: for `mat_glaze` in the passages use coat about 0.15 and rough about 0.25, and add per-brick roughness jitter of ±0.08. Set `PassageBounce` `visible_glossy` False (also check that the try-block did not fail silently).
- **[major] Shot 5 (glaze macro): bricks are flat matte blue.** No sun specular appears, despite "raking light, specular blue". With the sun at 25° raking, the tilted bricks should each catch small highlights.
  - FIX: reframe so the reflection vector of the sun crosses the wall, or add a camera-invisible small area "sun-glint" card. Lower the glaze rough to 0.12 here.
- **[major] Shots 1 and 7: milky, low contrast.** Fog at 2.6 km with `maxf` 0.82 washes the 25° morning light out. FIX: dist 6000, maxf 0.65 for the aerials.
- **[minor] Shots 3–4: lion frieze in full shadow.** The processional way is wholly shaded at this sun angle, which is physically correct, but the lion frieze never gets light. FIX: move SUN_AZ to about 105 and elevation to about 30, so the upper half of the west wall is sunlit.
- The 20° rotation of the gate is documented and the grazing facade light is consistent with it.

## Cross-cutting issues (toolkit-level, affect several films)
- **`fog_group` is an unlit, camera-ray-only emission mix.** As a result:
  - fogged objects mismatch the sky at the horizon (02 shot 7, 07 shot 2, 01);
  - fog glows inside shadows and at twilight (01, 06 shot 2);
  - reflections are unfogged (01 shots 1–2).

  FIX: drive the fog colour from the sky (sample the sky texture in the view direction, or set the fog colour per shot to the measured horizon colour). Include glossy rays. Scale fog strength with sky/sun strength in `set_sun`, and make every per-shot `setup` set the fog.
- **Sun disc in sky is dim (`sun_intensity` 0.25).** Wherever the sun is in frame (05 shot 6, 01 shot 1) it reads as a moon. FIX: expose `sun_intensity` as a parameter of `sky()` and use 1.0 when the sun is in shot, with a compositor glare.
- **Emissive fire saturates to pink or white under AgX** (04, 07, 03 lamp flames). FIX: add a toolkit `mat_flame()` with a gradient, a noise cut-out and capped strength.
- **`render_setup` sets `blur_glossy` 1.0 and `sample_clamp_indirect` 8.** Final quality at 28 spp with an adaptive threshold of 0.03 is marginal for the interiors (03, 04 shot 6, 02 shot 4) and the night shots (07). FIX: interior and night shots should use ≥64 spp and clamp indirect at about 2.
- **The shared `sky_strength` of 0.12–0.13 gives hard black shade under canopies** (02 shot 5) while open shadows look fine. Fix it per shot (fill cards), not globally.

No files were edited; nothing was rendered.
