# Terrain detail and zoom filtering

Current grass: [meadow grass](meadow-grass.md) (ten variants, near tufts over a baked
meadow); the grass sections below describe earlier passes.
Current art update: [dark pine palette and earth river banks](river-banks.md).
The previous beach-like shore is preserved as a [future sea-shore concept](concepts/sea-shores/README.md).
Older measurements below describe their respective passes; the current grass
count is 188,257 after extending turf closer to the river's soil lip.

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
  mesh grass uses spatial view-cone culling and three geometry levels, then
  shrinks into the baked meadow at subpixel size. See the decoration pass below.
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

With Water quality set to High (the default), the river is instead a transparent
volume over this bed; see [river water look](river-water-look.md). The rest of
this section describes Standard.

Water remains an opaque depth-coloured surface with environment reflections,
not fluid simulation or true refraction of arbitrary submerged objects.

### Obstacle-aware currents and driftwood

`river_details.gd` adds 91 deterministic visual obstacles: irregular boulder
groups protruding into the river from its banks, fallen branching logs, small
caught-branch jams, and occasional pond-edge debris. The central river channel
stays open. Rocks reuse the existing mipmapped rock material; wet portions are
darker and smoother. Logs use one merged, low-sided trunk-and-branches mesh.
Both groups use 24m MultiMesh cells, the existing 20%-beyond-camera margin, and
180–220m distance shrink/culling. There are no added physics bodies or lights.

A 512×512 RGBA half-float field (2MiB GPU texture) stores current direction,
speed and turbulence. River flow follows the map's bends and banks; rocks
deflect it with a sheltered downstream wake and paired lee eddies. Pond speed
and froth remain substantially lower. The field bakes at map creation, then
updates in place only when clearance changes actually hide/reveal an obstacle.
The same clearance mask hides the corresponding mesh, so cleared rocks cannot
leave phantom wakes near bridges, fishing spots or new buildings. CPU images
retain a base and current field; no CPU fluid simulation runs per frame.

The water shader crossfades two bounded advection phases. This avoids both
world-coordinate rotation moire around obstacles and indefinitely stretching
UVs as time advances. Local foam breaks into smaller flecks at close zoom;
fine ripples fade below pixel size, and obstacle interaction fades over 95–180m.
The ground and riverbed retain their mipmaps. Surface movement is visual only:
there is no damming, water-level change, navigation change or extra resource.

`tests/river_detail_test.gd` checks bounded/normalized flow, bend direction,
slower wakes, pond speed, deterministic restoration, clearance invalidation,
texture reuse, shared geometry, distance culling and unchanged gameplay data.
`tests/river_detail_render_test.gd` captures river rocks at two animation times,
an hour-later phase, disabled interactions, bridge access, pond and overview.
Its short on/off timings keep identical geometry, camera and viewport; they
compare localized interaction, not the entire new pass against the old renderer.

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

## Grass and rocks: spatial decoration pass

`meadow_details.gd` now generates 186,912 meadow tufts and 1,157 irregular,
textured field rocks on the original map plus the western annex. These are visual
instances, not scene nodes or gameplay resources. Rock clumps reuse one 56-triangle
mesh, random rotation/proportions and the existing mipmapped rock texture. Grass
uses opaque bent blades, not alpha-blended cards; wind is vertex-shader-only.
The denser-field follow-up uses four jittered half-metre cells per square metre,
rather than sparse noise-selected clumps. Broad noise varies blade height without
cutting bare holes. Near fields have approximately six times the previous blade
count, with slightly wider/taller blades. Clearings remain open and rock locations
are preserved by a separate deterministic RNG stream.

`detail_batch.gd` partitions grass into 12m cells and the sparser rocks/pebbles/
hill outcrops into 24m cells. Each cell has a static MultiMesh buffer; all cells
in a group share materials and meshes. There is no per-blade update, physics,
navigation obstacle or simulation-state change. Buffers remain resident; this is
render culling, not disk streaming. Only visible flags and mesh LOD references
change when the camera moves, turns, zooms or resizes.

The perspective culling test expands **each viewport edge by 20% of the full
viewport dimension** (NDC ±1.4). Bounding-sphere/plane intersections retain any
cell touching that margin, so a chunk's center being outside does not hide its
visible edge. Bounds include wind displacement. Godot's own tighter frustum
culling still avoids actual draws for offscreen cells. This custom outer margin
keeps nearby offscreen shadow casters active and avoids activation at the edge.

- Near grass: 24 blades / 56 triangles per tuft (16 bent ribbons plus eight
  tapered triangles).
- Sixteen extra blades shrink over 38–52m; beyond that, cells use the same eight
  remaining blades in an eight-triangle mesh (86% less geometry, no LOD silhouette pop).
- Four more blades shrink over 110–160m, then distant cells use a four-triangle
  tuft (93% less geometry than close-up). The old 75–105m radial cutoff is gone.
  Grass stays in the actual perspective view cone at any camera tilt, fading
  only when its 0.7m reference footprint drops through 1.6–0.6 screen pixels.
  Conservative chunk bounds retain any still-visible nearby blades. Fully
  subpixel cells stop drawing. The fixed meadow/annex boundary softly blends
  into the hill material; there is no hard rectangular edge.
- Field rocks shrink over 180–220m; whole distant cells are disabled. Bank pebbles
  stop at 100m, and large hill outcrops retain the landscape's 600m viewing range.
- Separate grass and rock clearance masks retain excavation, ruined garage,
  building footprints, entry aprons and worker stands. Only rocks clear deposits
  and starting supplies: grass grows underneath them, including the former bare
  camp circle. Both masks cover negative annex coordinates and update in place
  when buildings move; instance buffers do not need rebuilding.
- Wind is a shared world-space vector with travelling gust fronts and smaller
  flutter. Converting it into each tuft's local frame removes the conflicting
  directions caused by randomized instance rotation. Roots stay fixed and the
  displacement fits within the existing wind-expanded culling bounds.
- Existing grass/pebble shadow controls propagate to every chunk. Larger field
  rocks cast shadows; there are no added lights or shadow maps.

### Initial spatial-batching comparison, 10 September 2026

The following comparison is for the earlier 75,861-tuft version, before the
continuous-field density increase; it is retained as the batching baseline.

Godot 4.6.2 Compatibility, Apple M5 Pro, captured 3600×2025 viewport. Same paused
09:00 scene/cameras, hidden UI, contact shading plus all five shadow optimizations
enabled. 180 frame intervals after 45 warm-up frames per view:

| View | Previous mean | New mean | Previous submitted primitives | New primitives |
| --- | ---: | ---: | ---: | ---: |
| Close, 18m | 8.33 ms | 8.34 ms | 1.67 million | 0.84 million |
| Normal, 70m | 12.19 ms | 12.65 ms | 3.68 million | 3.01 million |
| Far, 180m | 19.80 ms | 19.94 ms | 6.43 million | 5.59 million |

Draw calls increase from 460/1,164/1,632 to 490/1,302/1,824: extra rocks and spatial
batches trade some submission overhead for less vertex work. A first 12m-rock-cell
iteration was slower and was replaced with 24m rock cells. Moving-camera culling
measured 0.312ms median, 0.341ms p95; a stationary camera skips that work. The far
test has zero active grass and bank-pebble cells. These are local frame timings,
not isolated GPU timings, power measurements or a guarantee on other hardware.

`tests/decoration_test.gd`: 2,654 checks cover the exact margin, intersecting bounds,
LOD, instance budgets, shared resources, annex/building clearances and shadow
switch propagation, plus continuous half-metre coverage and identical surviving
blades across LODs. `tests/decoration_render_test.gd` captures the three zooms,
construction clearance, annex and shoreline; 16,493/40,500 sampled grass pixels
changed between explicit wind times. Lighting/menu/work-area regressions also pass.

The dense-field test now forces rendering during timing samples so an unfocused
macOS window cannot report artificially fast non-rendered frames. Those timings
are not directly comparable with the earlier ordinary-frame samples above.
The first dense version used 72/24 triangles per near/medium tuft; review retained
the 24/8 blade counts but reduced geometry to 56/8 triangles. No extra draw-call
groups, shadow maps or per-blade CPU animation were added. At that stage far views
disabled all mesh-grass cells; the view-cone follow-up below supersedes that rule.
The final culling pass measured 0.308ms median / 0.338ms p95. Display dimensions
varied between runs, so there is no reliable like-for-like FPS delta for this
density increase. The final normal-view grass cells contain 776,920 active
triangles versus 1,508,712 in the first dense implementation; visual coverage and
the 24/8 blade counts are retained. The denser grass still costs more than the
earlier sparse version when close or at normal zoom.

### Tilted-view and wind follow-up, 11 September 2026

The existing culler already used sloping perspective frustum planes. The visible
hole came from its separate 105m distance limit and matching shader fade. Replacing
that limit with projected size keeps fields visible through the whole tilted
cone, including the 20% edge margin. Four-triangle far tufts bound the extra cost.
Viewport resizing invalidates the culling cache as well as camera/projection changes.

The updated decoration tests cover distant visible cells at a low camera angle,
subpixel rejection, identical surviving geometry across all three LODs, grass
under deposits/supplies, and unchanged building/rock clearances. Visual checks now
include low and steep angles, three zoom levels and two explicit wind times.
The final revised run changed 32,648 of 40,500 sampled wind pixels and passed all
render assertions; its 3,135 structural checks passed too. Main-camera LOD values
are shared with shadow passes so light projections cannot shrink different blades.
Final moving-camera culling measured 0.405ms median / 0.478ms p95.

Keeping distant fields visible intentionally adds work: the comparable tilted
view submits about 4.38M total primitives versus 4.05M before; overview submits
6.31M versus 5.60M. Both capture 3600×2025 with identical shadow settings. Timing
varied substantially even within the baseline run, so these runs do not establish
a reliable FPS speedup or isolated GPU cost. Mesh/instance budgets, shared buffers,
subpixel culling and the 93%-cheaper distant tuft are the performance safeguards.
