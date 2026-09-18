# Landscape gauntlet

## Scope and visual direction

The gameplay baseline is PR #2, branch `codex/gameplay-foundations`.
Landscape work is isolated on `codex/landscape-gauntlet`.

Direction: a naturalistic, readable 3D floodplain with explicit leaf and branch
geometry, grounded shadows, gravel shoulders, blue-green moving water and a
cool readable night. Price of Everything's approved Blender material studies
informed silhouette, material separation and lit-plane readability; none of its
assets were changed or copied. No Blender MCP was available. Everything here
is editable native Godot geometry and shaders, with no external asset dependency.

## Components

- `scripts/tree_factory.gd`: six seeded cached tree variants, tapered branching,
  root flares, folded pointed leaves, birch/brown bark, shared precise picking shapes.
- `scripts/terrain_layer.gd`: indexed half-metre channel mesh, filtered shore mask,
  surrounding hills, continued river mouths, batched patchy grass and bank pebbles.
- `shaders/ground.gdshader`: world-space grass/soil/gravel variation with filtered
  high-frequency detail. The playable ground receives shadows but does not cast
  unnecessary self-shadows, avoiding fine shadow-acne hatching.
- `shaders/river.gdshader`: irregular advected multi-scale normals, shallow/deep
  colour separation, broken glints and sky reflections. Pond animation is slower.
- `shaders/bark.gdshader`, `shaders/foliage.gdshader`: material separation and wind.
- `scripts/world_view.gd`: four-split sun shadows, sky reflection environment,
  independent night fill and actual mesh-shaped resource picking.

## Gameplay boundaries

The walkable floodplain deliberately stays level, within 8 cm of the simulation
plane. Riverbed relief is below that plane; higher hills are outside the 200 m
playable map. The filtered shoreline derives from the existing navigation mask,
not a second unrelated river layout. Bridge navigation and its 0.27 m deck are
unchanged. No resource quantities, recipes, regeneration or map seeds changed.

Water is a shader surface, not a fluid simulation. Reflections are the environment
sky rather than screen-space reflections of every building. The environmental
water/wind animation uses real time; settlement time still follows the game clock.
Grass and pebbles are decorative, non-colliding batched geometry.

## Independent review

Pass criterion: every aspect at least 8/10, no gameplay/rendering blockers.
The reviewer inspects actual Godot frames at play distance and close-up.

| Pass | Trees | Terrain | Water | Lighting/readability |
|---|---:|---:|---:|---:|
| Baseline | 2 | 2 | 1 | 5 |
| Round 1 | 6.5 | 7 | 4 | 8 daylight; night pending |
| Round 2 | 8 | 7.5 | 8 | 7 |
| Round 3 | 8 | 8 | 8 | 8 |

Round 1 rejected paper-like foliage, rope-like bark, repetitive surface texture,
and a regular zigzag water pattern. Round 2 accepted trees and water but rejected
ground hatching, a square-ended river and unreadable nighttime bodies. Round 3
addresses those issues with corrected shadow handling, a continued valley/channel
and stronger cool fill. The independent reviewer accepted all four aspects after
inspecting all nine round-three frames; no remaining visual blockers.

Final verification also passed after precise tree colliders were introduced:
15 general render captures, nine landscape captures, and a water-motion image
check (3,011 of 3,746 sampled water pixels changed at the two explicit times).
The tree interaction test now finds exposed geometry before issuing the actual
right-click command, rather than assuming the previous solid cone's centre is
still a visible surface. It still asserts assignment to the exact intended tree.

## Reproduce verification

Run with Godot 4.6+ from the project directory:

```sh
godot --headless --path . --script tests/landscape_test.gd
godot --path . --script tests/landscape_render_test.gd
godot --path . --script tests/render_test.gd
```

The geometry suite checks every dry tile's grounding, tree mesh/cache invariants,
continuous terrain/water and bridge height (9,436 checks). Existing simulation,
schema, daily-needs, research and cooking/bridge suites add 1,129 checks.
The landscape capture suite writes nine real-renderer frames under
`test-results/landscape`, checks image saves and compares rendered water samples
at two explicit animation times. General render coverage writes 15 further frames.
`Test-Rebirth.ps1 -Render` includes both suites.

Observed overview sample: 60 frames in 620 ms (about 97 FPS) at native 3600×2025
on Apple M5 Pro using GL Compatibility and 4× MSAA; 1,501 reported draw calls
including HUD/shadow passes. This is a short local sanity measurement, not a
cross-hardware performance guarantee. Generated screenshots are ignored by Git.
