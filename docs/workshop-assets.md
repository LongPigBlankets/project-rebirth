# Workshop models

Both existing workshop kinds now use opaque Blender models instead of the old
post/roof/bench boxes. No catalog values, recipes, progression, worker capacity,
construction costs, save IDs or simulation behaviour were changed.

- `workshop` / Rudimentary Workshop: open timber repair shelter, mismatched
  reclaimed metal roof sheets with raised ribs and fasteners, brick footings,
  knee braces, four benches with vises, tool rack and hand-powered grinding wheel.
- `advanced_workshop` / Workshop: same open repair-shelter shape and metal roof,
  with a brick wall on the left when facing the entrance (local −X). The wall
  has running-bond brickwork and follows the roof slope. Equipment includes a
  manual drill press, hand lathe, wall shelving, parts bins, stock bars, cabinet,
  improved benches, grinder and anvil. Props illustrate purpose, not live inventory.
  Only this tier has a brick mini-kiln with an open firebox, glowing grate and
  ash lip, connected through masonry shoulders to the extraction hood and
  improvised sheet-metal flue with join bands, flashing and a rain cap. The
  lathe moves into the interior and the front-left bench is removed to expose
  the kiln mouth; the drill bench is the fourth station. Existing worker slots
  remain unchanged. The grate uses one shared emissive material, with no extra
  lights, particles or frame scripts. It is a decorative hot grate, independent
  of recipe/working state, not a new fuel or ventilation mechanic. The rudimentary
  asset is unchanged and has neither kiln nor glow.

Both roofs have a 1:5 single pitch (about 11.3°), dropping approximately 1.46m from
back to front. The former enclosed/gabled upgrade has been replaced; front and
right sides remain open. This is an art revision, not an enclosure/heat mechanic.

Both fit the unchanged 8m × 8m footprint and 4m selection collider. The default
entrance faces Godot +Z (Blender −Y). Original perimeter worker stands remain
unchanged; visual benches do not create new interior navigation. Rotation follows
the existing building pivot. Construction continues to show scaffolding until
completion. Selection, staffing labels, recipe progress and access markers are
still managed by the existing world view.

## Performance

| Model | Near triangles / surfaces | Medium | Far |
|---|---:|---:|---:|
| Rudimentary Workshop | 10,560 / 4 | 1,332 / 4 | 648 / 3 |
| Workshop | 17,790 / 5 | 4,446 / 5 | 960 / 5 |

The runtime has one merged mesh per LOD, not one node per plank or prop. Only one
LOD renders at a time: near 0–45m, medium 45–110m, far beyond 110m, with 2m
hysteresis and no alpha fade. Meshes are shared between instances. No new lights,
physics bodies, processes, transparency or dynamic textures are introduced.

Timber reuses the storage building's mipmapped colour, normal and roughness maps
through a shared material with a (0.76, 0.735, 0.70) tint. Per-board vertex colour
and UV origins break up repetition. The GLBs contain no redundant texture set.
Iron, brick and reclaimed roofing use simple rough PBR materials. Near geometry
has selective bevels; distant geometry drops ribs, individual bricks and equipment.

## Authoring and verification

`tools/blender/workshop_builder.py` generates both GLBs, the editable
`art_source/workshops/workshops.blend` and a geometry metrics JSON. It uses the
same Carbon and Capital primitive kit as the storage builder. Each tier and LOD
has an editable collection; the basic near collection is initially visible.
Textures are packed in the source. `.gdignore` prevents importing the authoring
scene and its lights into the game.

```sh
/Applications/Blender.app/Contents/MacOS/Blender --background --factory-startup \
  --python tools/blender/workshop_builder.py -- \
  --output /private/tmp/rebirth-workshops --project "$PWD"
```

Pass `--kit` to override the shared kit path on another machine. Generated GLBs
go into `assets/buildings/workshops`; Godot's factory applies the shared timber
maps. Roof-clearance assertions check transformed wall/post vertices before export.

`tests/workshop_asset_test.gd` checks all LOD budgets, bounds, shared resources,
vertex colours, material pigments, mipmaps, roof slope and left-wall placement.
`tests/workshop_render_test.gd`
checks actual rendered LOD transitions in both directions, completed/construction
visuals, quarter-turn rotations and selection/worker access, then captures both
models at close, entry, rear, medium and far views. Previews use disposable test
buildings and Balanced daylight at 09:00; user settings and saves are untouched.
