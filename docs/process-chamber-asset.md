# Process Chamber (grade 1)

A drum of patched plate on a brick base, on a 40 x 40 m plot. It replaced the 10 m
chamber on 24 Dec 2026 (owner: at least 12 m tall, a large drum whose lid opens 90 degrees now and then, and a plot that
is well filled). Grades 2 to 4 still stand on the old 10 m plot with the old ports.

## What the review found

| | Old chamber | New drum |
| --- | ---: | ---: |
| Plot | 10 x 10 m | 40 x 40 m |
| Height | under 4 m | 14.6 m to the rim, 15.9 m with the lid, 21.3 m stack |
| Plot covered above 0.6 m | 30% | 72% |
| Triangles near / medium / far | 11,864 / 6,496 / 3,952 | about 58,700 / 33,700 / 19,900 as repaired, with its troughs |

- **Tints.** Blender 5.2's exporter keeps vertex colours only for the first material of a mesh and writes white for the
  rest. `keep_every_tint()` in the builder corrects it; the asset test checks every material. Other builders that export a
  named colour layer (`iron_runner_builder.py`) still lose theirs.
- **Mipmaps.** Twelve shared pictures (sheet grey, fine concrete, forged iron, working steel) had none and would shimmer
  far away. They are on now, for every module that uses them.

## How it works, as built

- Liquid iron arrives from a Basic Furnace at the west edge and runs down a trough into a pan. A hoist on the north-west
  lifts the pan 15 m, tips it into the open mouth and brings it back.
- The lid (16.5 m across, lined with fire bricks) turns on bearings at the back. Two stacks of iron blocks on cables round
  quarter wheels balance it, and a hand winch tips the balance. The blocks sink exactly as far as the wheels turn.
- Air from the Ventilation enters on the east and feeds a ring of nozzles round the drum.
- Heat (Steel G2 only) comes through a brick flue on the north. Carbon comes in on the north, up a bucket lift and down a
  chute; `chamber_carbon_hopper.glb` stands at the edge when nothing touches the inlet.
- Smoke goes from the shoulder through a dust catcher and down a duct to the Ventilation at the east edge. A found chamber
  has a small flue instead.
- Water from the tank tower cools the rim and runs back to a tub; a pipe rack carries it along the south side.
- Steel leaves by a tap on the south-west, down a trough to the Casting Mould.
- The yard holds what the drum uses: scrap, pressed cars, solid iron in a bunker with a crane, fire bricks, spare pans,
  ingot moulds, plate and pipe, and the crew's shed. The loose stock is in parts of its own (`Yard_*`), and gives way where
  a runner to a moved port passes (docs/snap-pipes.md).

## The found chamber and the built one

There are two, both grade 1 (owner, 24 Dec 2026). The grades stay what they are for every module, a step up in technology,
so the two are told apart by what stands on the plot (`stats.starter`), not by grade.

- **Found.** A ruin 210 m east of the depot, at tile (145, 44), repaired like the [other sites](repairable-sites.md).
  It has a small lance and a small flue of its own, which stand in for the real modules.
- **Built.** Has neither, so it needs Ventilation from the start and takes carbon by hand, trough or lance.

| Found chamber, with a furnace, a Casting Mould and Cooling | Molten Steel an hour |
| --- | ---: |
| As repaired: small lance (2 Carbon an hour, brought from Storage) and small flue (half the air) | 3 |
| With Ventilation joined to an Exhaust; the flue and its stack go | 6 |
| With an Injection Lance and a Carbon Source; the small lance goes | up to 12 |

- The last step doubles what the chamber can take, not what feeds it: 12 an hour takes the iron of two furnaces.
  One Carbon Source is enough. With one furnace the chamber still gives 6.
- The real modules may come in either order. Each takes over only when it works: Ventilation must be turning and have
  Exhaust Chimneys or an Exhaust, and the lance must have Carbon behind it. Until then the small part keeps going.
- A small part that has gone never comes back, even if the real module is later removed.
- In the model they are the nodes `StarterFlue`, `FumeDuct` (the duct that follows it), `StarterLance` and `Ruin` (bare
  lining, fallen plates and bricks). `dress()` in `process_chamber_model.gd` shows them. A ruin's lid is stuck ajar.
- Rules: `hand_over()` and `FLUE_AIR` in `scripts/industrial_modules.gd`. Test: `tests/found_chamber_test.gd`.

## Ports (tile on the 20 x 20 plot)

| Port | Tile | Side | Height |
| --- | --- | --- | ---: |
| iron | 2, 0 | north | 0.8 m |
| heat | 6, 0 | north | 1.05 m |
| carbon | 14, 0 | north | 1.2 m |
| air | 19, 4 | east | 1.05 m |
| molten (out) | 4, 19 | south | 0.8 m |
| molten_iron | 0, 4 | west | 0.8 m |

Neighbours that touch it, from its corner tile: Heat Source 3,-10 and Carbon Source 10,-6, both turned three quarters; Ventilation 20,0, turned half round; Casting Mould -10,20 and
Cooling -13,23, both turned a quarter. A steel hall (5.6 m eaves) cannot stand over it or over the 10 m casting wheel, so the `steel mill` cheat roofs only Cooling.

## The lid

`scripts/process_chamber_model.gd`, played by `world_view.gd` with the game's own clock: every 45 seconds of play while
steel is being made, for 17 seconds. It stands still while the game is paused, and always comes down again if work stops.
It is presentation only and never touches the recipe.

## Files

- Model: `assets/buildings/steelworks/chamber/process_chamber_drum.glb`, built by
  `blender -b art_source/furnace/furnace_g2.blend --python tools/blender/process_chamber_drum_builder.py -- --output assets/buildings/steelworks/chamber`
- Troughs: `tools/blender/iron_runner_builder.py`. Glowing fire bricks: `shaders/hot_lining.gdshader`.
- Drawn near under 75 m, medium to 190 m, far beyond. No lights or particles of its own.
- Tests: `tests/process_chamber_asset_test.gd`, `tests/found_chamber_test.gd`, `tests/steel_render_test.gd -- process_chamber` (needs a window).
- The old model, its textures and `tools/blender/process_chamber_builder.py` are kept.
