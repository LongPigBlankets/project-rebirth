# Worked example: copper alembic / retort

## What was made

The traditional pear-shaped copper vessel and downward beak are one continuous shell. The reference requirement was specifically a neck emerging from the crown, not a pipe stuck into the side. The game ID is `retort`; the exported file is `copper_retort.glb`. The current placeable prototype has no processing recipe; it must not be described as already producing gas.

## How the builder makes it

Read `tools/blender/retort_builder.py`, particularly `PROFILE`, `shell(b)`, `copper_maps()` and `retort(b)`.

1. `PROFILE` stores triples `(x, height, radius)` from the base, through the belly and crown, down to the outlet. Catmull–Rom interpolation fills in the path between control points.
2. At each sample, the builder derives a tangent in the X/Y plane and a perpendicular radial vector. A fixed Z binormal keeps the rings from twisting. It makes circular rings around that frame and joins adjacent rings with quads.
3. The same connected ring strip forms both body and neck—there is no hidden overlap seam at the shoulder. The first end is closed; the distal mouth stays open. A short separate flange/bore finishes the low outlet.
4. UVs wrap around each ring and accumulate centreline distance along the vessel. The UV seam is corrected so a polygon does not interpolate across the full texture width.
5. `copper_maps()` creates 512×512 colour, roughness/metallic and normal data using Blender noise. Fine height derivatives become normal detail; broad noise controls tarnish/colour. These are procedural texture calculations, not an image API call. Lower-shell vertex darkening adds soot without extra geometry.
6. The firing cradle, seam band, rivets, front charging hatch, handwheel, temperature gauge and outlet support are separate editable components. They become a merged opaque runtime mesh per LOD.

Near/medium/far use 64/40/24 vertices per ring and 3/2/1 profile subdivisions. Installed metrics: **9,910 / 4,698 / 1,794 triangles**, eight surfaces each. The documented envelope is 8×6 m, height below 5 m. `Port_gas_out` is at Godot `(4, 0.45, 0)` on the east boundary. Check the aperture and the support without changing that anchor.

## Rebuild and verify

```sh
./tools/asset-build retort --output .asset-image/builds/retort-v1 --execute
```

Source `.blend` and metrics go to `art_source/retort/` after approval; runtime GLB goes to `assets/buildings/retort/`. `scripts/retort_factory.gd` handles shared materials and 40/100 m LODs. Preserve any generated texture dependencies; the GLB contains packed/generated image data which Godot imports.

After promoting/importing the candidate, run:

```sh
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/retort_asset_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --headless --path "$PWD" --script res://tests/retort_integration_test.gd
"/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot" --path "$PWD" --script res://tests/retort_render_test.gd
```

The renderer writes to `/private/tmp/rebirth-retort/`. Inspect front, neck/outlet and rear. Failure cases: a pinched/intersecting loft, a capped gas mouth, floating pipe support, extra crown lid, or smooth plastic-looking copper. The gasification association is game art; the shell is not a validated high-temperature pressure vessel. See the existing `docs/copper-retort-asset.md` for gameplay limitations.

**Reuse this pattern for:** other curved vessels, bent ducts, funnels and necks. A fixed binormal works for this planar path; a genuinely spatial 3D path needs a suitable transported frame to avoid twisting.
