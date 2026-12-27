# How a module is put together

Worked examples, best first: Assembly (`assembly_kit.py`, `assembly_*_builder.py`, `scripts/assembly_model.gd`, `tests/assembly_test.gd`, commit c2ab39f0 shows every file it touched) and the Machine Tools (`machine_tool_kit.py`, `portal_mill_builder.py`, `scripts/machine_tool_model.gd`).

## Axes

- 1 tile is 2 m. In a builder: x east, y north, z up, metres from the plot's **south-west corner**.
- In the game: x east, y up, z **south**, metres from the plot's middle. For a 16 x 10 m plot, builder (x, y, h) is game (x-8, h, 5-y).
- `clearance` and click areas use the game's axes; `photo` aims in them too.

## The builder

`assets/builder_template.py` in this skill is a small complete one. The pattern:

- Drawing functions emit faces into the current part. `tint(value, hue)` sets the colour, `with here(x, y, z):` moves the origin, `near()` and `far()` say which level of detail is being drawn. Leave small bolts out of `far()`, and wrap costly detail in `near()`.
- `PARTS = [(name, parent, matrix, function)]`. Everything that never moves is one part called `Steel`. Each moving part has its own entry and is drawn round its own pivot; its name starts with `Cut` (Machine Tools) or `Work` (Assembly).
- `build(PARTS, name, height, MARKS)` handles the arguments, finishes, glass, three levels of detail and shared textures. `height` is the highest the model may be. `MARKS` are the ports as (x from the middle, y from the middle, height).
- Limits checked by tests: 90,000 triangles near, 36,000 at medium distance, 12,000 far; nothing outside the plot, also while moving.

What exists already, so that it is not drawn again (read the docstrings):

| File | Has |
|---|---|
| `salvage_kit.py` | beams, scaffolding, corrugated sheet, barrels, gas cylinders, gauges, handwheels, brick piers, planks, belts' wheels, glass pane |
| `machine_tool_kit.py` | plates (`cover`, `louvres`, `joint`), motors, conveyors, rollers, troughs of shavings, pulleys and belts, gears, bars, hoses, cable chains, cabinets |
| `assembly_kit.py` | welded bodies (`hulk`, `pan`, `girder`), stainless steel, goods line, robots, pressure vessels, racks, crates, control screens, meshing gears (`mesh`, `beside`, `spur`), rubber strips (`curtain`) |
| `roof_kit.py` | folded roofs with real roof windows, gutters, halls, coolers |
| `advanced_kit.py` | composite walls, domes, bevelled bodies (`plated`), ducts, ladders, cages, electrodes, cables |

## The moving script

`scripts/<module>_model.gd`, one for all grades. Four functions: `fit()` finds the parts by name and remembers where they rest, `run(delta, working)` turns and moves them and slows to a stop, `rest()`, and `pose(seconds)` puts everything where it belongs at one moment. `pose` must depend on nothing but its argument, so that checks and pictures can ask for any moment. A part whose name is missing from `IDS` stays still without an error.

## Files to touch

Changing the model of a grade that exists:

1. The builder, then its `.glb` in `assets/buildings/<folder>/`.
2. The moving script, if parts were added.
3. Click areas in `scripts/world_view.gd`: one low box for the yard and one box per tall body, `[size, (x, z) of its middle]`.
4. `hit_height` in `data/catalog/buildings.json`, if the highest point changed.
5. The module's test and its page in `docs/`.
6. `module.py icons`.

A new module or a new footprint also needs:

7. `data/catalog/buildings.json`: footprint, ports, asset, grade, Tech Level, cost (mark made-up numbers under `provisional`).
8. `data/catalog/ladders.json` for grades and shared ports; `data/catalog/build_menu.json` for its place in the menu.
9. A list of its kinds in `scripts/data/definitions.gd`; its script in `scripts/power_factory.gd`; the line in `scripts/world_view.gd` that calls `run`.
10. Remove its old entries from the tables in `scripts/shared_finish.gd`, or the new paint is painted over.
11. Recipes in `tools/recipe_revisions.py`, then run that file; pace in `scripts/process_lines.gd`.
    A recipe that needs a second machine has a `line`. An edge with `beside` only asks for a machine that touches, without ports; `touch` allows no pipe; `unless` names grades that have it built in. `production.equipment` keeps a recipe from the grade below.
12. The derelict works in `scripts/restoration.gd`, if one of its machines is this kind: check that its conveyors still meet.

## The module's test

Copy `tests/assembly_test.gd`. It checks what a picture does not show: the plot is filled, triangles are within limits, ports lie where goods leave, nothing leaves the plot while it moves, the one mechanism really does what it shows, it stops when work stops, and each grade makes what the grade before made. For new moving parts add a line on how they move together, such as gears that turn at the ratio of their teeth.

Gas openings stand 0.45 m above the ground and liquid ones 0.65 m, in the middle of a 2 m tile. Put the model's `Port_` marks there from the start, or the test of the marks fails and neighbours do not join.

When a new module replaces one with another look, `pair` compares the wrong things if the catalogue already names a committed version of the new model: give it `--was` a commit from before, or use an older game picture from `art_source/`.

## Tests

- `module.py test --related FILES` picks the suites that name the changed files or the buildings that use them. Run it after each change that matters.
- `module.py test --all` runs every suite, longest first. Some suites fail on `main` too, so compare with a saved run (`--against`) and read only what differs. `references/test_seconds.json` holds how long each suite takes; refresh it from a `--save` file now and then.
- A suite with no result line, or that reaches the time limit, counts as not clean even though the engine may report success.
