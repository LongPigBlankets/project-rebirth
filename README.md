# Project Rebirth

Explore the [seven regions](docs/expanded-world.md) with **C** for the north coast, **V** for the delta, **P** to visit low crossings and salvage wrecks, **M** for the eastern rim, **L** for the southern lake and **Home** for camp. Press **J** or **U** for the new southern valleys and **K** for a plateau. Press **N** to cycle through six mountain paths leading to 300–500 m² terraces. The sea and clouds follow the game clock. Use the Pristine look on Forward+ for the volumetric sky.

The current art palette uses option 3's dark pine ground and grass, with original
light-to-dark green trees and reduced distance haze. Rivers now have narrow,
steeper earth banks instead of broad gravel beaches. See [river banks](docs/river-banks.md)
and the archived [future sea-shore concept](docs/concepts/sea-shores/README.md).

The latest progression adds east-side excavation, western ruins, fuelled motorised
carts, furnaces, local casting and day-12 refugees. See
[the frontier guide](docs/frontier-progression.md) for controls and recipe ratios.

**Debug terminal:** press F12 or click Terminal in the bottom bar. Enter
`unlock all` to unlock all research without granting resources or skills. The
cheat is saved with the settlement; Esc closes the terminal and restores speed.
`help` lists available commands. The terminal never executes shell commands.

Select a Digsite or the excavation patch to choose a specific square in the
10×10 plot selector. Dig workers stop at 2m on that square. Clear focus restores
whole-patch digging. Recipe buildings show a progress bar; settler skills appear
directly beneath the name in the inspector. Bottle totals distinguish Storage
from carried bottles, so automatic filling/equipment does not look like lost output.

The meadow is photographic grass in ten variants (fine and mixed meadow, tussocks,
straw, seed heads, buttercups, knapweed, clover and short sward, rush), nine tufts per
square metre, each with a stable id on a third-of-a-metre grid. Tufts are drawn near
the camera in four levels of detail; farther out the ground is the same grass baked
from above, in five families blended where the tuft variants grow. Rebuild the bakes
with `--path . --script res://tools/bake_meadow_ground.gd` (needs a display). See
[meadow grass](docs/meadow-grass.md).

River banks now include wet boulder bars, fallen branches and small driftwood
jams. A baked local-current map redirects the animated surface around them,
with sheltered wakes, eddies and broken foam; pond motion stays gentler. Debris
uses shared, spatially culled meshes and respects building/access clearances.
These are visual obstacles, not physical dams or new gathering resources.

### Menu and graphics settings

Esc or the top-right ☰ button opens a paused menu with Return to game, Settings,
and Exit to desktop. Settings follows Carbon and Capital's near-full-screen
layout with Gameplay, Audio, Graphics and Controls tabs; only Graphics is active.
Back/Esc discards staged changes. Apply commits the five independent shadow
optimizations and saves them in `user://graphics.cfg`, separately from settlements:
disable grass/pebble casting, simplified tree shadow meshes, two cascades,
zoom-dependent range, and a 2048px map. Disabling an optimization restores that
part of the original rendering. All start disabled to preserve existing visuals.
Closing the menu restores the previous speed, including an already-paused game.

Graphics also has **Water quality**. High, the default, draws the river and pond as
transparent water over the real riverbed, with depth colour, reflections of banks
and trees, sun glints, caustics and moving foam. Medium keeps the same surface as a
translucent layer without copying the frame, and Standard restores the original
opaque water; both use less GPU time. See [river water look](docs/river-water-look.md)
and, for how the rivers are shaped, measured and drawn, [how the water
works](docs/water-system.md).

Lighting now uses sky-based ambient fill, ACES highlight handling, warm low sun,
cool readable nights and light distance haze. The sun rises across 05:00–06:00 and
sets across 18:00–19:00: each transition starts on the hour and is complete an hour
later, with a little red at dawn and more at dusk. High simulation speeds keep noon lighting. A separate Lighting section in
Graphics offers **Contact shading (SSAO)**, enabled by default, with the same
staged Apply/discard behavior. It is independent of the five shadow optimizations.
Active ovens, kilns and furnaces cast a small warm, non-shadow-casting hearth light.
Entry/worker pads appear only for the selected building or placement preview;
staff counts and recipe progress stay visible during ordinary play.

`tests/lighting_render_test.gd` checks lighting times, pause/high-speed behavior,
access-marker selection and hearth state, captures multiple times/zoom levels,
and compares contact shading on/off in a paused scene. On the M5 Pro with all five
shadow optimizations enabled, a native-window run measured approximately 9.8 ms
mean frame interval with contact shading versus 8.3 ms without (120 samples after
30 warm-up frames; 3600×2025 captured viewport). These are display/frame timings,
not isolated GPU timings or a simulation-throughput benchmark. They were taken on
the Compatibility renderer, before the project moved to Forward+; terrain textures and
mipmaps are unchanged by this lighting pass.

### Work areas, sleeping and exploration

- Buildings have three-tile entry aprons and separate worker stands. Workshops
  support four workers; kilns, pumps, ovens and boilers support two. Deposits
  support six gatherers at distinct surrounding stands.
- Sleeping settlers disappear inside tents, do not block movement, and return
  through an available entrance before resuming work or idle priorities. Normal
  sleep runs from 22:00 to 06:00; below 20% rest, a whole day without sleep
  triggers an eight-hour recovery sleep at any time. [Rest depends on the bed](docs/rest-and-housing.md). Waking settlers leave the entry apron clear.
- Ground move orders hold for six game-hours **after arrival**, even if an
  individual food or water need empties. A missed day's sleep breaks the hold;
  new explicit orders replace it. The timer survives saving and loading.
- Rowan starts with Exploration. Search the far northwest (tile 2,2): coming
  within 10 metres reveals a hidden cache of 20 broken tools with a light flash.
  Ada retains Mechanical for repairing those tools. Discovered caches stay found.

A Godot 4.6 strategy-game prototype: 20 settlers in a wooded, resource-filled floodplain.
No external assets, plugins, or packages are required. The project renders with
Forward+ (Metal, Vulkan or Direct3D 12), falling back to Compatibility on machines
without them ([renderer notes](docs/renderer-look-match.md)), with procedural
branching trees, moving reflective water, gravel banks, surrounding hills and
readable day/night lighting. Settlers and
buildings retain their simple prototype forms. See the [landscape review and
reproduction guide](docs/landscape-gauntlet.md).

## Run

Open `project.godot` in Godot 4.6 or newer and press **F5**, or run
`Run-Rebirth.ps1` in PowerShell. The launcher searches PATH and the downloaded
Godot 4.6.2 installation on this computer; another executable can be supplied
with `-GodotPath`.

For the native simulation, install stable Rust and run
`python3 tools/build_simulation.py` here before starting Godot.
The game selects the extension automatically when available. See the
[Cargo project](native/README.md) for instructions and the
[snapshot, production and boundary audit](docs/simulation-throughput.md) for measured performance.

## Controls

| Action | Control |
| --- | --- |
| Pan | WASD or arrow keys, hold Shift for fast travel |
| Coast, mountains, camp | C, M, Home |
| Orbit | Q / E |
| Orbit and tilt | Middle-mouse drag |
| Zoom | Mouse wheel |
| Select | Left-click a settler, building, or resource; or choose a name in the roster |
| Focus selection | F; click a name in the Settlers accordion |
| Trackpad camera | Two-finger pan; pinch zoom; Shift + two fingers orbit/tilt |
| Trackpad assignment | Secondary click, Command-click or Control-click |
| Fullscreen / windowed | F11; fullscreen is the startup default |
| Assign selected settler | Right-click on, or within 2 metres of, a building/tree/deposit |
| Move selected settler | Right-click clear ground; Shift-right-click forces movement near workplaces |
| Build | Open **Build** (B), choose a building in the scrollable left panel, then left-click clear land |
| Rotate building before placement | R |
| Cancel building placement | Escape or right-click |
| Pause / resume | Space or the top-bar button |
| Time speed | 1×, 2× or 5× buttons; 1× is the default and 5× the maximum |
| Goods Graph | G or the bottom button; All goods returns from focused recipes to the entire web |
| Research | T or the bottom button; milestone progress unlocks recovery automatically |
| Save / load | F5 / F9, or the left-panel buttons |
| Diagnostics | **Debug log** button opens the recent session events and shows the log path |

The inspector scrolls. Names, happiness, health, access factors, carried goods,
and building condition/enabled state can be edited directly. Position fields
require **Apply position** or **Apply placement**. Invalid positions do not change
the entity. Position changes are debug operations, not walking or construction.

## Implemented rules

- 100 × 100 tiles, each **2 × 2 metres**. X/Z form the map plane; Y is elevation.
- Twenty settlers with cuboid heads, torsos, arms, hands, legs and feet.
  Walking alternates left foot/right hand and right foot/left hand. Work poses
  bend at the waist and move the hands in front. Animation follows simulation
  movement/work and freezes while paused. Their five repeating colours are muted
  yellow, blue, pink, green and off-white.
- Movement is **0.06 metres per in-game second empty-handed**, or **0.04 carrying**.
  Starvation halves both speeds. People and wheelbarrows can pass through
  each other. Short swept steps and side-stepping keep motor vehicles apart
  from pedestrians and other motor vehicles, including parked ones.
- Secondary-click a loose ground pile to pick up up to three units and wait for
  further instructions. This manual hold survives save/load and overrides idle AI.
- Idle priorities, in order: haul loose goods to reachable storage; cook an
  available Oven recipe when communal cooked food is zero; stay within five metres
  of a campfire when cold; otherwise stay by a tent. Explicit work/rest orders are
  not overridden. No storage means no automatic pickup/drop loop.
- River fishing holds 300 fish and recovers 2/day; pond fishing holds 200 and
  recovers 1/day, capped at those capacities. New maps include a denser west-bank
  forest, three additional hunting grounds, two mushroom sites and three berry
  sites, connected to camp through the bridge and forest trails.
  The clock converts real time into game seconds, so distance per real second scales
  with 1×/2×/5×. At 0.06 m per game second an uninterrupted, unladen walker covers
  216 metres per displayed hour, which is 36 metres per real second at 1×.
  Starvation halves movement. Health affects work speed.
- Continuous settler positions and grid-based paths. Water, resources, and
  buildings obstruct travel; paths prevent diagonal corner cutting. Construction
  and relocation replan existing routes.
- Tile-snapped buildings with four orientations and protected entrance tiles.
  Building world positions are derived from their anchor and rotated footprint.
- Nine placeable building types: communal tent, rudimentary kiln, rudimentary
  workshop, hand-operated water pump, boiler, campfire, Storage, wooden bridge and Oven. Pump placement requires water
  within three tiles of its footprint.
- Resource deposits: trees, bog coal, scrap iron, broken glass, clay, berries,
  mushrooms, pond fishing, and Wild Game. Wild Game is distinct from hides.
- Settlers can carry at most **3 units**, and only wood, water, or goods tagged as
  food, plus raw Wild Game. Research enables coal and then clay carrying.
  Scrap, glass, hides, bricks, parts and hot water cannot be carried. Unsupported gathering assignments are unavailable/rejected. Gathering
  fills the three-unit load, then the settler physically returns to the nearest
  functioning Storage building. Without Storage, the load becomes a persistent
  ground pile at the nearest tent entrance. With neither Storage nor tent, it is
  dropped at the settler's current tile so goods are not lost. Ground piles persist
  in saves but cannot yet be picked up.
- A full carried/dropped wood load appears as three brown logs. Food appears as a
  pile of five red balls. Water appears in a brown open-topped cylinder with cyan
  fill. The fixed central marker represents starting supplies; gathered deliveries
  only enter communal stock through Storage.
  Right-clicking a particular resource makes it the preferred source across
  deliveries until exhausted; automatic gathering then continues elsewhere.
  Direct visible-object hits take priority over the nearest nearby footprint.
  Rejected assignments preserve the settler's previous job. Tents have no work slots.
- Workplace staffing capacities: kiln 2, workshop 3, pump 1, boiler 2. Production
  requires workers to reach the entrance, suitable condition, and available inputs.
- Every building recipe requires **8 baseline worker-hours per cycle**. One settler
  at 100% work speed completes one cycle after eight hours; two such workers take
  four clock hours. Condition and individual work speed scale contributed
  worker-seconds. Kiln: 2 clay + 1 wood → 2 bricks. Workshop: 2 scrap + 1 wood →
  1 part. Pump: → 4 water. Boiler: 2 water + 1 coal → 2 hot water.
- Economy and wellbeing update every **60 in-game seconds**. Movement runs
  independently at the physics update rate, including while the camera looks away.
- Health has six 0–1 components: food, warmth, water, sleep, pollution and disease;
  **1 means healthy** for each. Overall health moves toward their mean mapped to
  −10…+10, at up to two health points per day. Food, water and sleep follow timed
  needs; pollution and disease remain editable placeholders. Happiness
  uses food, hot-water comfort, entertainment and recent workload. Work history
  tracks duty hours, excluding meals and resting, over the preceding seven days.
- Each settler returns to supplies for an **Eat** task when food reaches zero,
  consumes one food-tagged good, then resumes the previous assignment. A meal
  resets the 24-hour timer. Missing food sets `starving`; eating clears it.
- Work speed is `clamp((health + 10) / 16, 0.25, 1.25)`, multiplied by 0.5 when
  starving. Health 6 gives baseline work speed. Both factory production and
  gathering use this multiplier.
- Warmth requires **12 hours per day** working/resting indoors or within **5 m** of
  a functioning campfire. Protected time accumulates across both sources.
  Warmth is satisfied as soon as the threshold is reached; the completed day's
  result carries through the next day while a new counter accumulates. The first
  day begins without warmth credit. Idle settlers follow the priorities above;
  **Rest** assignments can also target workplaces. Merely standing beside a tent
  or travelling toward a building does not count as indoor time.
- A **24-hour clock** runs at **one hour per 6 real seconds at 1×**, a 144-second
  day. At 2× a day takes 72 seconds; at the 5× maximum it takes 28.8 seconds. (1× is
  the rate that used to be called 0.5× and 2× is the old 1×; 5× is two and a half
  times the old 1×, and the old 2×, 5× and 10× rates are gone.) Day/night lighting
  cycles at 1× and 2×, stays in daylight at 5×, and freezes on pause.
- Deposit inspection shows remaining units and replenishment per in-game day:
  pond fish 1, river fish 2, Wild Game 0.5, berries 2, mushrooms 3; all other deposits 0.
  These rates apply only while a deposit remains active. Once exhausted, it is
  permanently removed, releases its occupied tile, and never reappears.
- Local JSON save/load stores settlers, building records, resource depletion,
  inventories, working-time history, assignments, and simulation time.
- Research counts actual extracted units: chop 20 wood to unlock Coal Mining,
  then mine 10 coal to unlock Clay Digging. Each unlock enables gathering and
  three-unit carrying of that material. Progress and unlocked recovery persist
  through saving/loading; starting stock and delivery do not count as extraction.
- The Goods Graph includes every catalog good. Its overview connects recipe inputs
  to outputs; focused mode lists all producing recipes, grades, quantities,
  duration, energy, emissions and consuming recipes. It supports pan, zoom and fit.
- Dig 10 clay to unlock Oven research. Choose Cooked Mushrooms, Cooked Meat or
  Cooked Fish in the Oven inspector: 3 corresponding raw food + 1 wood produces
  3 cooked food per eight-hour work cycle. Cooked food counts toward daily meals
  and the food total. Click Food in storage for separate food quantities.
- New maps have a walkable river bridge. Place more through Build; rotate with R.
  Bridge ends must sit on dry banks around a four-tile water span.

## Scope and simplifications

This is a construction and simulation **sandbox**, not a balanced survival game.
Construction is instant; most buildings are free, with research gates where
specified. Basic Furnaces cost 25 bricks each. No independence system is present.
Normal sleep runs from 22:00 to 06:00, with an eight-hour recovery break for
anyone below 20% rest who has missed a whole day's sleep; individual bed allocation
is not yet simulated. Resting/working at a reached building entrance is the
prototype's logical indoor occupancy; paths do not enter blocked building cells.
Campfires currently need no fuel. Workers stay on duty until unassigned, with
automatic return trips for food, water and sleep, then resume their assignment.
Goods and wellbeing can be created or changed with the debug inspector.

Manufacturing includes the [Tannery and Leatherworks](docs/asset-workflow/reviews/production-module-pass/08-leather.md).
G1 handles two orders, salt-cured leather and simple leather goods. G2 retains both
and adds dyed leather and two further grades of leather goods.

[Timber, Pulp and Packaging Works](docs/asset-workflow/reviews/production-module-pass/09-paper.md)
also appears under Manufacturing. G1 processes logs and offcuts, binds books
and folds cartons. G2 retains these five orders and adds six for pulping, board,
printing and die-cutting.

Buildings access the communal inventory directly. Physical hauling currently
applies to gathering and water-pump output, not other transfers between factories. Pipes, roads, cables,
module swapping, steam pressure, chemistry, advanced metallurgy,
combat, injuries, population growth, and group agents are
future work. Food has raw and cooked goods, but no nutritional differentiation.
Fish, Wild Game, berries and mushrooms replenish at their defined daily rates
until exhausted; exhausted deposits never reappear, including after loading.
Settlers use local collision avoidance and path detours around stationary crowds.

Save files use Godot's `user://settlement.json` (normally under
`%APPDATA%\Godot\app_userdata\Project Rebirth`). A save replaces this one slot.
Manual walking commands reset on load; workplace/rest routes are rebuilt and
gatherers resume their assignments. Meals, starvation, health components and
daily warmth counters persist. Older saves migrate to the new clock while
retaining their calendar day/hour, recipe completion fraction and recorded work
hours. Save version 5 persists timed needs, tools, bottles and interrupted jobs;
older glass deposits/stocks migrate to Broken Glass and receive the NW tool cache.
Rendering never owns
authoritative simulation state.

The simulation advances by one game minute in peace and 20 game seconds
during combat. Swept collision checks use steps of at most two game seconds.
The accumulator preserves partial time through saves and speed changes.
Old saves default to zero queued time
and finish their existing partial minute before returning to the regular grid.
`tests/simulation_timing_test.gd` compares complete camp state at 6h, 12h and 24h
across 1x/2x/5x, jittery frames with speed changes, and large time advances.
Commands must be applied at the same simulation boundaries when comparing runs.

The UI now sends ID-based commands to `SimulationSession` and reads immutable,
detached snapshots. Collision avoidance queries nearby spatial buckets using a
speed-dependent lookahead radius. See [simulation boundary](docs/simulation-boundary.md)
for the schedule, collision rules and regression tests. Independent route searches can run
in parallel. The simulation applies results in request order.

## Project structure

Terrain now uses baked grass/soil/rock surface maps with full mip chains, fine
folded grass that fades with distance, wet gravel shores, shallow riverbed detail,
and ridged outer hills with physical outcrops. See
[terrain detail and zoom filtering](docs/terrain-detail.md) for the bake command,
rendering limits, review captures and verification.

### Tools, materials and needs

- The northwest cache at tile (2, 2) contains 20 Broken Tools. Haul them to storage.
  Ada starts with Mechanical skill. Select **Repair Tools** at a Workshop and
  assign her: 3 Broken Tools → 1 Basic Tool per eight-hour baseline work cycle.
- Producing 5 Basic Tools unlocks Digging and Mining. Scrap and Broken Glass
  gatherers fetch one Basic Tool from communal supplies before gathering.
- Gathering 20 Broken Glass unlocks Kiln glass melting (3 shards → 1 Glass).
  Three cumulative productive kiln-days unlock scrap smelting
  (3 Scrap → 1 Iron + 1 Waste Metal). Idle or input-starved kilns do not count.
- Workshop recipes: 1 Iron + 1 Wood → 1 Basic Tool; 3 Glass → 1 Bottle;
  1 Bottle + 1 Water → 1 Bottled Water. Waste Metal is stored only.
- Food and sleep drain linearly over 24 hours, ordinary hydration over 6 hours.
  Settlers physically return when empty. Bottled Water gives 24-hour hydration,
  then leaves an empty bottle; bottles are automatically collected/refilled
  from supplies when available. Fear remains 0%.
- Thirsty settlers choose a reachable dry river-bank spot or nearby storage with
  physically delivered water. River drinking restores six hours without taking
  inventory or filling bottles. Multiple bank/perimeter access points prevent a
  single shared drinking queue. Empty storage automatically falls back to river.
- Pumps leave four water units at their output each production cycle. Idle
  settlers haul them to storage in loads of up to three; manual ground pickup and
  delivery also work. Only delivered water is a storage drinking/refill source.
  Initial communal water remains a recipe reserve, not magically delivered water.
  The top bar shows WATER STORED; storage inspectors show their local quantity.
- Settler inspectors also expose a manual Drink Water button. Interrupted jobs
  resume after drinking. Food and sleep still require food and shelter.
- Each settler's inspector shows need percentages. The top bar counts working,
  idle, hungry/thirsty/tired (<20%), and afraid (>80%) settlers.
- `tests/tools_needs_test.gd` covers this progression, conservation, need trips,
  sleep, null defaults and save/load.

Design intent lives in [docs/design](docs/design/README.md): the
[goods & recipes catalogue](docs/design/goods-recipes-catalogue.md),
[buildings & modules](docs/design/buildings-and-modules.md) and
[expeditions & communications](docs/design/expeditions-and-comms.md). They are guiding,
non-exhaustive design documents; the JSON catalogs in `data/catalog/` define what is in the game.

The [object schema and placeholder conventions](docs/data-schema.md) describe the
Good/Grade/Recipe catalogs, static building types, runtime instances, settlers,
deposits, cells, transport classes, knowledge domains, caches and events. Null or
unfinished data is normalized at load boundaries. `tests/schema_test.gd` is the
repeatable check to run as fields start affecting gameplay.

| File | Responsibility |
| --- | --- |
| `scripts/data/settler_data.gd` | Individual ID, position, wellbeing, inventory, assignment, movement, work history |
| `scripts/data/building_data.gd` | Building ID, type, anchor, rotation, condition, derived footprint and position |
| `scripts/data/definitions.gd` | Tile scale, building definitions, resource definitions, conversions |
| `scripts/world_state.gd` | Placement, pathfinding, economy, gathering, wellbeing, persistence |
| `scripts/world_view.gd` | Placeholder geometry, lighting, selection, preview, path display |
| `scripts/main.gd` | Input coordination, HUD, inspector, save/load controls |
| `scripts/camera_controller.gd` | Camera rig, navigation and trackpad controls |
| `scripts/data/recipe_def.gd` | Typed recipe contract, JSON loading, validation and runtime adapter |
| `scripts/bridge_layout.gd` | Bridge bank/span validation |
| `scripts/terrain_layer.gd` | Ground, foundation and water visuals |
| `tests/simulation_test.gd` | Simulation regression checks |
| `tests/daily_needs_test.gd` | Daily meals, starvation, warmth, health/work speed, clock and save migration |
| `tests/game_speed_test.gd` | 1×/2×/5× speed levels, six-second game hour, 5× cap, speed buttons and clock label, day/night by speed, enemy-sighting slowdown (needs a window) |
| `tests/render_test.gd` | Real scene, physics picking, inspector interaction, rendered screenshots |
| `tests/cooking_bridge_recipe_test.gd` | Supplied recipe examples, cooking/meals, bridge navigation and save/load |

The supplied recipe structure is implemented; its industrial JSON examples are
reference/test data, not playable catalog additions. See [typed recipes](docs/recipe-def.md)
for active behavior, compatibility and subsystem boundaries.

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
the actual game, exercises building placement and bridge navigation, picks
settlers/buildings with physics rays, edits inspector sliders, assigns a worker,
checks limb synchronization and speed-dependent lighting, and captures fifteen
screenshots including Build, diagnostics, goods graphs, research, bridge, Oven and
campfire views. The daily-needs suite checks clock rates, food exclusivity,
starvation recovery, work/gathering speed, warmth thresholds and task persistence.

Godot documentation used during development:
[AStarGrid2D](https://docs.godotengine.org/en/stable/classes/class_astargrid2d.html),
[Camera3D](https://docs.godotengine.org/en/stable/classes/class_camera3d.html).
