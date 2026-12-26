# UI and controller ownership

The project already separates the pure simulation (`WorldState`), data definitions, and 3D presentation (`WorldView`). Keep that separation. Parenting nodes under the main scene is normal Godot ownership and is not itself a problem; the problem is putting every controller and panel implementation inside `main.gd`.

The Settlers accordion has a dedicated script loaded by explicit `preload` path. It does not require the editor to register a global class name before startup. It owns expansion, buttons, and selection highlighting and emits an ID when a settler is selected. Main resolves that ID into world selection and camera focus.

Implemented components:

- `scenes/camera_rig.tscn` and `scripts/camera_controller.gd`: camera ownership, orbit state, keyboard movement, mouse and trackpad navigation. Main forwards unhandled camera events and exposes compatibility properties for selection/focus callers. The rig owns its update loop.
- `scripts/map_generator.gd`: deterministic terrain/deposit layout; WorldState retains navigation and simulation ownership.
- `scenes/map_layer.tscn` and `scripts/terrain_layer.gd`: a map root with separate Terrain and Deposits children. Ground, Foundation and Water live under Terrain. Buildings and people remain separate dynamic entities.
- `scripts/view_menu.gd`: the view menu, an eye at the left end of the tool row opening tickboxes for what the world shows (Show roofs, Show trees; both start ticked). It owns its button, icon and when it is open, and emits a signal per box; main applies them (halls cut away through `enclosure_view.gd`, trees through `WorldView.set_trees_shown`), and H toggles Show roofs as well.
- `scripts/goods_graph.gd`: whole-goods overview and focused producing recipes/consumers, derived from Definitions. Opening it blocks world camera input.
- `scripts/research.gd` and `scripts/research_panel.gd`: persistent extraction milestones and a separate panel. Chopping 20 wood unlocks coal recovery; mining 10 coal unlocks clay recovery. Recovery permits three-unit carrying of the newly learned material. Starting inventory and deliveries do not increment research progress. Older saves without extraction counters start at zero.

Remaining candidates are the general HUD shell and the selection inspector's settler/building/deposit panels. Main still coordinates selection, building commands, saving/loading and those older UI elements. Continue these extractions incrementally as features grow.

## Timing, resources and controls

The clock advances an hour in six real seconds at 1×, or 1.2 seconds at the maximum 5×. Existing saves retain their game time, including conversion of legacy version-3 saves using their original time scale.

Deposit `regen_rate` is measured in units per in-game day. Backyard vegetables replenish at one per day up to ten. Fully exhausted deposits retire. The kiln and kitchens convert wild game to Cooked Meat. Kitchens can also butcher it for raw Meat.

The third research milestone, Kitchens, unlocks after digging 10 clay. Bridge validation lives in `bridge_layout.gd`; bridge geometry remains a building visual and its passable deck is an explicit navigation override. Typed recipe resources and adapters live in `data/recipe_def.gd` (see `recipe-def.md`).

Fullscreen is now the startup mode; previously `window/size/mode` was absent and Godot used its default windowed mode. F11 switches fullscreen/windowed. Two-finger pan, pinch zoom, Shift + two-finger orbit/tilt and Command-click or Control-click assignment complement mouse and keyboard controls. Physical trackpad behavior still needs checking on the user's device; automated tests inject the corresponding Godot events.

## Red oxide plates

The approved look (owner, 23 December 2026): dark red oxide plates with worn patches of blue-grey steel, chalk symbols, mint for what is chosen or healthy, amber for what needs attention.

- `scripts/oxide.gd` holds the colours, the theme and every shared piece (keys, marks, goods cards, grade squares). `oxide_plate.gd` draws the plate itself, `oxide_gauge.gd` the pips, bars, steps and switches, `oxide_portrait.gd` the settlers' portraits. New interface parts take their look from here.
- `scripts/selection_plates.gd` puts separate plates around the selected building, settler or the site of a new building, and holds the lists for assigning people and changing the job. It reads the snapshot and changes things only through Main's commands. The older side panel is now the details of a selection and opens from the ⓘ on its name plate; halls, vehicles, enemies, ruins and deposits still use that panel directly.
- Grades are Roman numerals: `Oxide.badge()` for the black square, `Oxide.roman()` or `Oxide.grades(text)` in words. The simulation's status text keeps its "G2" spelling and is converted where it is shown.
- Placing: the first click sets the building down; ✓, Enter, a second click on it or a double click builds; R turns it; ✕ lifts it again; right click cancels.
- `assets/ui/buildings/<kind>.webp` are pictures of the game's own models for the construction strip. After adding or changing a building run `AGENT_GODOT_WINDOW=1 godot --path . -s tools/building_pictures.gd -- <kind>` and import.
