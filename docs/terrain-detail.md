# Terrain detail and zoom filtering

This pass keeps the 200m playable floodplain and navigation heights unchanged.
Higher, domain-warped ridges and physical outcrops live on the non-playable apron,
now extended 160m beyond the map to support wide camera views. River mouths
continue through the same apron. No deposits, buildings or save data move.

## Baked materials

`tools/bake_ground_materials.gd` deterministically creates three seamless 512px
material pairs under `assets/terrain/`: grass, pebbly soil and fractured rock.
Grass contains 16,000 tapered curved blade/litter strokes; soil contains 1,900
rounded pebbles over fine aggregate. These are generated project-owned assets,
not downloaded photography or a dependency on an external asset service.

- `*_color.png`: RGB albedo, A height.
- `*_surface.png`: RG encoded plane-normal X/Z, B roughness, A local occlusion.
- PNG import presets bake the full mip pyramid (512 through 1px). Packed channels
  are data, not transparency; alpha-border correction is deliberately disabled.
- Materials use anisotropic mip filtering. Shader relief fades between 40–135m;
  folded geometry blades shrink smoothly between 28–80m into the baked ground.
  The geometry still has vertex-processing cost; this is not chunk streaming.
- A second rotated grass sample and large moisture/soil patches reduce repetition.
  Steeper hills use triplanar rock colour rather than stretched horizontal UVs.
- A small building-occupancy texture suppresses grass under newly placed or moved
  structures, without rebuilding the landscape mesh.

Regenerate with:

```sh
godot --headless --path . --script tools/bake_ground_materials.gd
godot --headless --path . --editor --import --quit
```

Textures are explicitly referenced for export. Imported mipmaps are reused at
runtime; a fallback builds mipmaps only if an import is missing them. The six
PNGs total about 3.6MB on disk. Height is available for future parallax work; this
pass uses baked normal relief, not expensive per-pixel parallax or displacement.

## Water and shore

The existing filtered navigation-derived mask still defines the river and pond.
Grass transitions to gravel, then dark, smoother wet material near the water.
The water shades a distorted baked gravel bed in the shallows, deeper blue-green
water in the channel, small caustic patterns and broken shoreline highlights.
Advected wave normals combine differently sized ripples; fine ripples fade when
their projected footprint becomes subpixel. Pond motion remains slower.

Water remains an opaque depth-coloured surface with environment reflections,
not fluid simulation or true refraction of arbitrary submerged objects.

## Review and regression

The initial render was revised to remove oversized dark grass spikes, overly
steep saw-toothed hills and an excessively bright turf colour. The review includes
maximum gameplay zoom (14m camera distance), intermediate zoom, a 235m overview,
bridge, pond, two water animation times and night lighting.

`tests/landscape_test.gd` checks playable heights, bridge alignment, mip chains,
material resolution, hill relief, vegetation, outcrops and existing tree geometry.
`tests/landscape_render_test.gd` captures 14 views, compares animated water pixels,
reports a short native-resolution frame sample and fails on logged engine errors.
These are local rendering checks, not a claim of photorealism or a cross-device
performance benchmark.

Final landscape run: 14 captures completed without logged engine errors; 3,037
of 4,524 sampled river pixels changed between explicit animation times. A short
overview sample took 953ms for 60 frames (about 63 FPS) at native 3600×2025 on the
local Apple M5 Pro, with 2,467 reported draw calls including scene/shadow/UI passes.
This sample includes the previously added denser forest. It is not a controlled
before/after comparison against the older, less populated map.
