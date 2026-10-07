# UI and controller ownership

The project already separates the pure simulation (`WorldState`), data definitions, and 3D presentation (`WorldView`). Keep that separation. Parenting nodes under the main scene is normal Godot ownership and is not itself a problem; the problem is putting every controller and panel implementation inside `main.gd`.

The Settlers accordion has a dedicated script loaded by explicit `preload` path. It does not require the editor to register a global class name before startup. It owns expansion, buttons, and selection highlighting and emits an ID when a settler is selected. Main resolves that ID into world selection and camera focus.

Implemented components:

- `scenes/camera_rig.tscn` and `scripts/camera_controller.gd`: camera ownership, orbit state, keyboard movement, mouse and trackpad navigation. Main forwards unhandled camera events and exposes compatibility properties for selection/focus callers. The rig owns its update loop.
- `scripts/map_generator.gd`: deterministic terrain/deposit layout; WorldState retains navigation and simulation ownership.
- `scenes/map_layer.tscn` and `scripts/terrain_layer.gd`: a map root with separate Terrain and Deposits children. Ground, Foundation and Water live under Terrain. Buildings and people remain separate dynamic entities.
- `scripts/view_menu.gd`: the view menu, an eye at the left end of the bottom bar opening tickboxes for what the world shows (Show roofs, Show trees; both start ticked). It owns its button, icon and when it is open, and emits a signal per box; main applies them (halls cut away through `enclosure_view.gd`, trees through `WorldView.set_trees_shown`), and H toggles Show roofs as well.
- `scripts/goods_graph.gd`: whole-goods overview and focused producing recipes/consumers, derived from Definitions. Opening it blocks world camera input.
- `scripts/research.gd` and `scripts/research_panel.gd`: persistent extraction milestones and a separate panel. Chopping 20 wood unlocks coal recovery; mining 10 coal unlocks clay recovery. Recovery permits three-unit carrying of the newly learned material. Starting inventory and deliveries do not increment research progress. Older saves without extraction counters start at zero.

Remaining candidates are the general HUD shell and the selection inspector's settler/building/deposit panels. Main still coordinates selection, building commands, saving/loading and those older UI elements. Continue these extractions incrementally as features grow.

## Timing, resources and controls

The clock advances an hour in six real seconds at 1×, or 1.2 seconds at the maximum 5×. Existing saves retain their game time, including conversion of legacy version-3 saves using their original time scale.

Deposit `regen_rate` is units per in-game day. Fish, Wild Game, berries and mushrooms grow continuously at 1, 0.5, 2 and 3 respectively; other deposits do not replenish. Fractional quantities persist through harvesting and saves. No maximum stock was specified, so replenishment is uncapped. Renewable sites remain reserved and selectable while exhausted. Wild Game is now distinct from non-food hides; the Oven converts it to Cooked Meat.

The third research milestone, Oven, unlocks after digging 10 clay. Bridge validation lives in `bridge_layout.gd`; bridge geometry remains a building visual and its passable deck is an explicit navigation override. Typed recipe resources and adapters live in `data/recipe_def.gd` (see `recipe-def.md`).

Fullscreen is now the startup mode; previously `window/size/mode` was absent and Godot used its default windowed mode. F11 switches fullscreen/windowed. Two-finger pan, pinch zoom, Shift + two-finger orbit/tilt and Command-click or Control-click assignment complement mouse and keyboard controls. Physical trackpad behavior still needs checking on the user's device; automated tests inject the corresponding Godot events.
