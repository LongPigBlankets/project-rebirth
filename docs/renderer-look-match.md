# Forward+ and the approved looks

The project renders with **Forward+** (Metal on macOS, Vulkan or Direct3D 12 on Windows).
Machines without those APIs fall back to Compatibility
(`rendering_device/fallback_to_opengl3`).

The lighting looks were tuned and approved on Compatibility. Forward+ lights the scene
with the full sky radiance, so the same settings lift shadows, pale the foliage, grey the
meadow and turn nights bright. Two fixes keep the approved looks:

- **Water body excluded from scene ambient.** `river_hq.gdshader` uses
  `ambient_light_disabled` and adds its own skylight (`sky_fill`) from the bound sky
  colours. Compatibility barely lit the water body with ambient; Forward+ lit it with
  the full sky, which made the same water milky.
- **Renderer correction in `lighting_controller.gd`.** `_match_renderer()` runs last in
  every lighting update, on top of whichever look is active, and blends a day and a
  night set of multipliers by the night weight:

| | Ambient | Exposure | Saturation | Contrast | Sun | Sky share | Fog light |
|---|---:|---:|---:|---:|---:|---:|---:|
| Day | ×0.45 | ×0.75 | 1.26 | 1.05 | ×1.10 | ×1.00 | ×2.2 |
| Night | ×0.78 | ×0.40 | 1.29 | 1.05 | ×1.00 | ×0.52 | ×1.0 |

Compatibility applies none of them.

## Standard water on Forward+

The original opaque water (Water quality → Standard) was lit by the engine's sky on
both renderers. Forward+ reflects the full sky radiance, which turned it cyan: its mean
water colour was 6.7 ΔE from Compatibility's, with about 1.7 times the chroma. On
Forward+ it now uses `ambient_light_disabled` and draws its own fill (0.3 of the sky
colour times its albedo) and a Fresnel-weighted reflection of the horizon colour
(0.8), bound from the lighting like High's. Fitted on water pixels only, masked by
captures with the water hidden, over the baseline and overgrown looks at 10:00 in five
views: the mean water colour is now 5.4 ΔE from Compatibility, slightly greener and
yellower rather than cyan. Less fill and a bluer or stronger reflection did not do
better. Compatibility draws Standard exactly as before.

## How the values were fitted

Reference captures of the baseline and overgrown looks were rendered on Compatibility
(`tests/river_look_capture.gd`, views camp, forest, bridge, pond, overview and close, at
10:00 and 21:30, with the water clock and meadow wind frozen so frames are
deterministic). `tests/renderer_look_fit.gd` rendered grids of multiplier variants on
Forward+ inside one session, and `tools/renderer_look_score.py` scored each against the
references as CIE76 ΔE on 64×36 box-filtered frames, which compares overall colour and
brightness rather than pixel detail. Coordinate descent picked the day and night sets
jointly for both looks.

Mean difference over 36 frames (two looks, three times of day, six views):

| | Mean ΔE |
|---|---:|
| Forward+, no correction | 15.8 |
| Forward+, corrected | 8.6 |
| Two identical Compatibility runs | 0.6–2.4 (before freezing the wind) |

Dusk (17:24) was not fitted and lands in the same range. What remains is material
detail the renderers shade differently: Forward+ gives foliage a paler sky sheen and the
meadow a slightly yellower cast. Lower leaf and blade specular reduced it on Forward+
only marginally while changing the Compatibility look by up to 4.8 ΔE, so it was left
alone.

Refit after changing a look or the sky model:

```sh
RIVER_LOOK_LIGHTING=overgrown RIVER_LOOK_HOUR=10 RIVER_LOOK_OUT=ref-compat-overgrown-10 \
  godot --path . --rendering-method gl_compatibility --script res://tests/river_look_capture.gd
LOOK_FIT_JSON=fit.json LOOK_FIT_OUT=/tmp/fit godot --path . --script res://tests/renderer_look_fit.gd
python3 tools/renderer_look_score.py fit.json ref-compat-overgrown-10 /tmp/fit
```

## Water qualities on both renderers

Every water quality captured on both renderers (10:00, baseline look, seven views:
close, narrows, bridge, pond, western rapids, low angle, concrete bridge), scored on
water pixels found by recapturing with the water hidden. The table gives the CIE76
difference between the two renderers' mean water colour and the lightness shift,
Compatibility minus Forward+:

| Quality | Mean water colour ΔE | Lightness | Largest view |
|---|---:|---:|---|
| Standard | 5.4 | −3.2 to +2.4 | narrows and pond, 6.1 |
| Medium | 8.4 | −12.3 to −4.0 | low angle, 12.6 |
| High | 9.4 | −13.0 to −1.8 | low angle, 13.5 |

Both renderers run the same water shaders. On Compatibility, Medium and High water
comes out darker and more teal-green, most at low angles; Standard is about as bright
and a little bluer, with a larger sky reflection. For scale, on Forward+ Standard to
Medium is a 10.2 ΔE step and Medium to High 3.1. The land differs at every quality:
its mean colour is 5.9 ΔE apart (Compatibility's meadow deeper and cooler green, bare
patches straw-coloured, tree shadows harder), and whole frames at 64 × 36 differ by
9.7 to 10.3 ΔE. Nothing corrects Medium and High for Compatibility yet; fitting them
to Forward+ on water pixels, as Standard was fitted above, is the way to match them.

## Cost

On the Apple M5 Pro at 3600 × 2025 with High water, Forward+ took 14–39% less frame
time than Compatibility across four views (medians of three alternating runs each), in
line with the renderer benchmark in the asset roadmap. Windows hardware should be
measured with `tests/water_quality_bench.gd` before tuning defaults there.
