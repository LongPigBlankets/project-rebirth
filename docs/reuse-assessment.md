# Price of Everything reuse assessment

Inspected on 8 September 2026. Source project:
`C:/Users/urigi/price-of-everything/price-of-everything-0.1`.
Associated Claude skills:
`C:/Users/urigi/price-of-everything/.claude/skills`.

This is a reuse assessment, not a migration of that game's design rules. Its
project files and skills remain unchanged. Rebirth's real-time, money-free
settlement design takes precedence over its market/turn/hex-map assumptions.

## Reused in this update

| Source | Applied to Rebirth |
| --- | --- |
| `scripts/session_log.gd` | Adapted the local session-log and Godot `Logger` error-capture approach. Rebirth writes structured JSONL from startup and flushes each event, rather than arming on turn one and buffering until exit. |
| `cnc-debugging-playbook` | Log exact entities, rejected commands, blocking reasons, and reproduction context; test a concrete hypothesis. Logging has no effect on simulation timing or RNG. |
| `cnc-ui-and-theming` | Left-panel ownership, explicit input blocking, readable text, container-sized build cards, and refreshing the visible log only when its revision changes. |
| `cnc-godot-discipline` | Quantity SpinBoxes update on text change; graphical tests load the actual scene and exercise picking. Keep simulation outside view code. |
| `cnc-save-and-migration` | New preferred-resource assignment uses a default when absent in old saves; tests cover both legacy and current records. |

The session logger is implemented for this project in `scripts/debug_log.gd`.
It does not depend on the source game's `AppPaths`, `MatchState`, end-turn button,
telemetry service, or debug flags. No network transmission is added.

## Strong candidates for later adaptation

| Candidate | Why useful | What must change |
| --- | --- | --- |
| `scripts/catalog.gd` and the live goods/building/recipe CSVs | Stable identifiers; recipes with multiple inputs, outputs, energy, labour and catalysts | Extract the data schema and validate every reference. Decouple it from market pricing, building aliases, routing globals and turn quantities. |
| `scripts/recipe_diagram.gd`, `recipe_row.gd`, goods graph views | Explain why a workshop is blocked and trace upstream dependencies | Adapt display to Rebirth's catalogue and utilities; existing panels depend on the source game's autoloads and design system. |
| `scripts/transport_service.gd`, `road_network.gd`, `power.gd` | Reachability, infrastructure separation, capacity and routing-cache invalidation patterns | Rebirth uses 2-metre square cells and walking routes, while the source uses its own hex/region/transport model. A direct copy would give wrong distances and dependencies. |
| `scripts/save_load.gd` | Atomic writes, explicit snapshot ownership, versioned migrations | Rebirth needs its own snapshot shape and real-time tick boundaries; source turn-phase guards do not apply directly. |
| `scripts/ds.gd`, `panel_stack.gd` | Central styling and consistent panel/Escape behaviour as UI grows | Retain Rebirth's visual direction; do not import the entire navy/metallic theme or its autoload dependencies. |
| `tools/parse_check.gd`, screenshot harnesses, simulation-analysis tools | Explicit parsing, scripted scenarios and visual evidence catch failures a basic import misses | Rebirth should use its own script inventory and fixtures. Existing tests exercise a different game. |
| `.claude/skills/blender-building-sprites/sprite_kit.py` | Parametric building parts, material roles and geometry lessons may help modular furnaces | Export actual 3D geometry/materials for rotation. The fixed isometric PNGs, ink outlines and sprite camera are not a direct replacement for 3D models. |

## Data findings

The current on-disk catalogue contains **76 goods rows, 204 recipe rows, 37
building rows and 5 infrastructure rows**. These are source-row counts, not
verified active gameplay counts. The content skill's historical 199-recipe count
is stale relative to this checkout.

`catalog.gd` confirms that the live source files are `Goods - goodsMVP.csv`,
`recipes_all.csv`, and `Buildings - buildingsMVP.csv`. It has building aliases and
filters recipes whose references cannot resolve. Some source recipes are hidden.
The content skill also warns that older source/generator files have conflicting
IDs. We should import an explicitly reviewed subset, not run the generators or
assume every CSV row is usable.

The existing ratios are not universally 1:1. For example, the source steel recipe
currently lists 37 iron ingots + 20 coal → 44 steel, alongside energy and labour.
Those are that game's balance units, not verified physical mass ratios. Rebirth's
current recipes remain unchanged by this assessment.

## Claude skills inventory

Seventeen skills were found. Their names/descriptions were inventoried; the
debugging, Godot, UI and save guides were read in detail, with targeted inspection
of the content and Blender guidance and their corresponding project code.

- Most transferable: architecture contract, debugging playbook, Godot discipline,
  UI and theming, save and migration, validation and QA, performance playbook,
  failure archaeology.
- Useful with Rebirth-specific adaptation: content pipeline, simulation-analysis
  toolkit, balance change control, balance campaign, research methodology,
  Blender building sprites.
- Reference only: economy reference, turn pipeline reference, design intent.
  Their market, pricing, no-combat and turn-order choices are not Rebirth rules.

No skills were installed or copied wholesale. No source-project balance values,
financial mechanics, art assets, remote telemetry or source saves were imported.

## Recommended reuse order

1. Continue the diagnostics, UI and verification patterns already applied here.
2. Extract a small validated goods/recipe catalogue when expanding production.
3. Add save validation and atomic persistence before saves become valuable.
4. Adapt network and modular-geometry patterns as pipes and building upgrades land.
