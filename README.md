# Project Rebirth

A Godot 4.6 strategy-game prototype: 20 settlers in a flat, resource-filled valley.
No external assets, plugins, or packages are required. The project uses the
Compatibility renderer and generates its placeholder 3D models at runtime.

## Run

Open `project.godot` in Godot 4.6 or newer and press **F5**, or run
`Run-Rebirth.ps1` in PowerShell. The launcher searches PATH and the downloaded
Godot 4.6.2 installation on this computer; another executable can be supplied
with `-GodotPath`.

## Controls

| Action | Control |
| --- | --- |
| Pan | WASD or arrow keys |
| Orbit | Q / E |
| Orbit and tilt | Middle-mouse drag |
| Zoom | Mouse wheel |
| Select | Left-click a settler, building, or resource; or choose a name in the roster |
| Focus selection | F; double-click a roster name |
| Assign selected settler | Right-click on, or within 2 metres of, a building/tree/deposit |
| Move selected settler | Right-click clear ground; Shift-right-click forces movement near workplaces |
| Build | Open **Build** (B), choose a building in the scrollable left panel, then left-click clear land |
| Rotate building before placement | R |
| Cancel building placement | Escape or right-click |
| Pause / resume | Space or the top-bar button |
| Time speed | 1×, 4×, or 12× buttons |
| Save / load | F5 / F9, or the left-panel buttons |
| Diagnostics | **Debug log** button opens the recent session events and shows the log path |

The inspector scrolls. Names, happiness, health, access factors, carried goods,
and building condition/enabled state can be edited directly. Position fields
require **Apply position** or **Apply placement**. Invalid positions do not change
the entity. Position changes are debug operations, not walking or construction.

## Implemented rules

- 100 × 100 tiles, each **2 × 2 metres**. X/Z form the map plane; Y is elevation.
- Twenty settlers rendered as **0.55 × 1.8 × 0.45 metre cuboids**.
  Their five repeating colours are muted yellow, blue, pink, green and off-white.
- **0.3 m/s** with zero carried items; **0.2 m/s** with any positive amount.
  Health, job, and load quantity do not alter these speeds. Time acceleration
  advances the entire simulation, preserving distance per simulated second.
- Continuous settler positions and grid-based paths. Water, resources, and
  buildings obstruct travel; paths prevent diagonal corner cutting. Construction
  and relocation replan existing routes.
- Tile-snapped buildings with four orientations and protected entrance tiles.
  Building world positions are derived from their anchor and rotated footprint.
- Five placeable building types: communal tent, rudimentary kiln, rudimentary
  workshop, hand-operated water pump, and boiler. Pump placement requires water
  within three tiles of its footprint.
- Resource deposits: trees, bog coal, scrap iron, broken glass, clay, berries,
  mushrooms, pond fishing, and placeholder wildlife/hides.
- Gathering assignments select the nearest reachable deposit of a type.
  Settlers collect up to three units, then physically carry them to the stockpile.
  Right-clicking a particular resource makes it the preferred source across
  deliveries until exhausted; automatic gathering then continues elsewhere.
  Direct visible-object hits take priority over the nearest nearby footprint.
  Rejected assignments preserve the settler's previous job. Tents have no work slots.
- Workplace staffing capacities: kiln 2, workshop 3, pump 1, boiler 2. Production
  requires workers to reach the entrance, suitable condition, and available inputs.
- Kiln: 2 clay + 1 wood → 2 bricks. Workshop: 2 scrap + 1 wood → 1 part.
  Pump: → 4 water. Boiler: 2 water + 1 coal → 2 hot water.
- Economy and wellbeing updates every **0.5 simulated seconds**. Movement runs
  independently at the physics update rate, including while the camera looks away.
- Happiness and health are clamped to **−10…+10**. Food, hot-water comfort,
  entertainment, and recent workload determine target values; health changes more
  slowly than happiness. Work history tracks on-duty hours (including travel and
  waiting) over the preceding seven game days.
- Prototype calendar: **60 simulated seconds = one game hour**, 24 hours per day.
  Actual stock supplies food/hot-water access each hour. Allocation order rotates.
  The overview's **Simulate wellbeing** switch freezes needs and service consumption.
- Local JSON save/load stores settlers, building records, resource depletion,
  inventories, working-time history, assignments, and simulation time.

## Scope and simplifications

This is a construction and simulation **sandbox**, not a balanced survival game.
Construction is free, instant, and unlocked. No independence system is present.
The tent has a displayed capacity of 20; sleeping schedules, occupancy assignment,
and shelter effects are not yet simulated. Workers stay on duty until unassigned.
Goods and wellbeing can be created or changed with the debug inspector.

Buildings access the communal inventory directly. Physical hauling currently
applies to gathering, not transfers between factories. Pipes, roads, cables,
module swapping, steam pressure, cooking, chemistry, advanced metallurgy,
leather processing, combat, injuries, population growth, and group agents are
future work. Wildlife is a static, finite hides source. Food is a simplified
pooled service without cooking or nutritional differentiation. Deposits do not
regrow. Settlers may share space; there is no crowd collision or avoidance.

Save files use Godot's `user://settlement.json` (normally under
`%APPDATA%\Godot\app_userdata\Project Rebirth`). A save replaces this one slot.
Manual walking commands reset on load; workplace routes are rebuilt and gatherers
resume their assignments. Rendering never owns authoritative simulation state.

## Project structure

| File | Responsibility |
| --- | --- |
| `scripts/data/settler_data.gd` | Individual ID, position, wellbeing, inventory, assignment, movement, work history |
| `scripts/data/building_data.gd` | Building ID, type, anchor, rotation, condition, derived footprint and position |
| `scripts/data/definitions.gd` | Tile scale, building definitions, resource definitions, conversions |
| `scripts/world_state.gd` | Placement, pathfinding, economy, gathering, wellbeing, persistence |
| `scripts/world_view.gd` | Placeholder geometry, lighting, selection, preview, path display |
| `scripts/main.gd` | Camera, input, HUD, inspector, save/load controls |
| `tests/simulation_test.gd` | Simulation regression checks |
| `tests/render_test.gd` | Real scene, physics picking, inspector interaction, rendered screenshots |

The supplied supply-chain document informed the design discussion; it is not
imported as recipes or treated as project instructions.

## Logging

The game begins a local JSONL log when its main scene starts. Each entry includes
wall time, simulation time, severity, event name, sequence number and entity/context
fields. Commands, failed placement and movement, assignments, gathering/delivery,
building status changes, completed production, saves/loads and inspector edits are
recorded. Godot runtime errors are captured with source/function/line information.
There is no per-frame position logging and no telemetry upload.

Open **Debug log** to see the newest 150 events and the actual file location.
Normal play logs are in `%APPDATA%\Godot\app_userdata\Project Rebirth\logs` as
`session_<timestamp>_<process>.jsonl`. Events are flushed immediately; engine errors
are drained into the log on the next UI update or at shutdown. Active files rotate
at approximately 2 MiB with two backup segments per session. Older sessions remain
available for diagnosis. Engine errors before the main scene starts are outside
this logger's capture window.

Read [the reuse assessment](docs/reuse-assessment.md) for what was inspected and
adapted from Price of Everything and its Claude skills.

## Verification

Run `Test-Rebirth.ps1 -GodotPath "path\to\godot_console.exe"`. Add `-Render` to
include graphical integration checks and screenshots in `test-results/`.
Tests keep application data inside the ignored `.runtime/` directory. That
directory is only used by tests; normal play uses Godot's standard save location.

The simulation suite checks movement distances and frame subdivision, rotated
footprints, placement rejection, blocked routes, gathering/delivery, staffing,
input consumption, wellbeing history, and save/load. The graphical suite loads
the actual game, places all five buildings through its click handler, picks
settlers/buildings with physics rays, edits inspector sliders, assigns a worker,
and captures seven screenshots, including the Build panel and diagnostic log.

Godot documentation used during development:
[AStarGrid2D](https://docs.godotengine.org/en/stable/classes/class_astargrid2d.html),
[Camera3D](https://docs.godotengine.org/en/stable/classes/class_camera3d.html).
