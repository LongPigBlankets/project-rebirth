# Object schema

`scripts/data/data_schema.gd` defines the JSON-compatible records and their
defaults. `Definitions` holds the current Good, GoodGrade, Recipe, BuildingType,
TransportClass and KnowledgeDomain catalogs. Building instances and settlers
remain Godot resources because movement and placement already use those classes.
Deposits, cells, caches and events use normalized dictionaries.

## Unfinished data

Use `DataSchema.normalize("recipe", raw_record)` before passing authored or loaded
data to simulation. Every field can be omitted, null or empty. Scalars receive
the declared default, lists/maps become empty, nested records normalize recursively,
and invalid list entries are dropped. Numeric strings are not treated as numbers.
Non-finite numbers also fall back safely. Unknown fields are ignored; add them to
the schema before relying on them.

```gdscript
var recipe := DataSchema.placeholder("recipe")
if recipe.placeholder:
    # This content has not been configured yet.
    pass

var authored := DataSchema.normalize("recipe", {
    "id": "experimental_kiln",
    "building_type": "kiln",
    "consumes": null,
    "produces": [{"good": "brick", "grade": 1, "qty": 2}],
    "duration": null
})
# duration defaults to 0; the production system pauses this recipe.
```

Empty string IDs mark catalog records as placeholders. Explicit
`placeholder: true` remains true after normalization; set it false when promoting
a placeholder to configured content. A placeholder recipe, zero duration or empty
outputs pauses production. Missing quantities are zero. A missing labour profile
has no worker slots. No division uses an unconfigured duration.

`density = 0` means unknown, not a physical density: do not divide by it.
`storage_capacity = 0` means no capacity has been configured. Pollution half-life
and spread default to zero (no configured sink dynamics). Empty lists of compatible
vehicles, roads or allowed recipes grant no compatibility. Multipliers default to
1; HP defaults to 100; condition defaults to 1. Base value defaults to 0 and may be
negative for disposal costs. These defaults are scaffolding, not balance values.

The normalization boundary protects loaded/authored data. Runtime resource fields
are typed; normalize new inputs instead of assigning raw nulls to typed fields.

## Record contracts

| Object | Fields and conventions |
| --- | --- |
| Good | `id`, `name`, `asset`, `icon`, `category`, `unit`, `display_unit`, `base_value`, `density`, `perishable`, `decay_rate`, `hazard`, `stack_size`, `tags`, `transport_class`, `sink_behaviour` |
| GoodGrade | `good_id`, `level` (starting at 1), `name`, `value_mult`, `icon_modifier`. These are separate records, never an array on Good. |
| Recipe | `id`, `name`, `produces`, `consumes`, `emits`, `energy`, `capital`, `duration`, `building_type`, `knowledge_domain`, `knowledge_cost`, `remembered`, `tooling_min_grade`, `labour_profile`, `era`, `tags`, `research_yield`, `efficiency_curve` |
| BuildingType | `id`, `name`, `asset`, `footprint`, `allowed_recipes`, `ports`, `utility_hookups`, `max_hp`, `base_maintenance`, `construction_recipe`, shared `storage_capacity` |
| BuildingInstance | `id`, `building_type`, `position`, `rotation`, `current_recipe`, `mode`, `hp`, `condition`, `staff_assigned`, `inventory_buffers`, `stats`. Existing enabled, name, progress and batch fields also persist. |
| Settler | Existing movement, health and wellbeing fields plus `skills`, `remembered_recipes`, `loyalty`, `stability`, `home_cell`, `health_components`, `starving`, `last_eaten_day`, `needs_day`, `warmth_seconds`, `eating_until`, `resting_building_id`. `working_speed` is derived from health and starvation. |
| Deposit | `id`, `good`, `cell`, `quantity`, `renewable`, `regen_rate`, `grade`, derived `depletion_state` (`available` or `depleted`) |
| Cell | `position`, `terrain`, `elevation`, `pollution_fields`, `wind_neighbours`, `water_neighbours`, `deposits`, `buildings`, derived `ground_goods` |
| GroundGood | `id`, `good`, `cell`, `quantity`; restricted to goods settlers can carry. |
| TransportClass | `id`, `name`, `vehicles`, `roads`. All seven classes exist: bulk, liquid, gas, palletized, fragile, hazardous, oversize. |
| KnowledgeDomain | `id`, `name`, `aggregate_level`; `world.knowledge_domain(id)` derives the aggregate as the sum of settlers' levels. |
| Cache / Event | `id`, `contents`, `location`, `discovery_condition`; caches have `discovered`, events have `triggered`. Empty discovery conditions are inert until an event system is implemented. |

Inputs use `{good, min_grade, qty}`; outputs and emissions use
`{good, grade, qty}`. Capital entries use `{good, min_grade, qty,
depreciation_per_run}`. Cache/event contents use output entries. Emissions identify
a Good, whose `sink_behaviour` names the `pollution_field`, `half_life` and
`spread_rate`. Hazard is a dictionary of `flammable`, `toxic`, `corrosive` and
`radioactive` booleans.

Canonical quantity categories are `mass: kg`, `volume: L`, `energy: MWh`,
`count: piece`. `display_unit` is presentation metadata; it never changes quantities.
Density is kg/L. Durations and decay/regen rates use simulated seconds; energy is
MWh per run. Existing prototype quantities retain their numeric values under
these provisional unit assignments. Stock now preserves fractional quantities.

Knowledge costs, research yields and settler skills are maps keyed by domain ID.
`remembered` belongs to recipes and seeds starting settlers' `remembered_recipes`.
The current labour profile is `{domain_id: worker_count}` with `general` for
unskilled slots. More detailed qualification thresholds can be added when that
system is implemented. Learning curves contain `{runs, multiplier}` points;
the helper interpolates between points and holds the endpoint outside the range.
`DataSchema.grades_at_least(grades, good_id, minimum)` returns matching grades in
ascending order.

Footprints are `[width, height]` in tiles. Instance position is the tile anchor;
rotation is a number of clockwise quarter-turns. World-space position and
`BuildingData.pollution_cell()` derive from that anchor. Ports contain
`{id, offset: [x, y], direction, kind, transport_class, height, storage_capacity}` in the
unrotated local footprint, with cardinal direction names and `in|out|two_way|utility`
kinds. Two ports connect when their edge tiles touch and face each other, their
transport classes are equal, their kinds pair (`in` with `out`; `two_way` with `in`,
`out` or `two_way`) and their `height` in metres above the building origin agrees
within 2 cm. `two_way` ports carry a flow either way (shaft pieces today); the older
`shaft` kind still loads as `two_way`. Every catalog port declares a height equal to
its model's `Port_<id>` marker, which `tests/port_heights_test.gd` checks. Separate
utility hookups contain `{kind, offset, capacity}` with kinds such as power, water
and heat. Port capacity enforcement is future work.

## Runtime integration and persistence

The nine current buildings have separate static types. Their recipes own inputs,
outputs, duration and labour counts; the UI's `Definitions.BUILDINGS` dictionary
is a presentation adapter. Production uses the selected allowed recipe, fractional
quantities and its learning curve. Condition is 0–1 internally and still displayed
as a percentage. Zero HP or zero condition stops production independently; condition
scales throughput. `accident_multiplier()` exposes the provisional condition risk
factor. Current staff lists are refreshed from settler workplace assignments on
production ticks and save.

`world.get_cell(tile)` derives building/deposit membership. `world.cells` stores
authored cell overrides, such as elevation and pollution, sparsely; the default
terrain is derived from the existing map. Caches and events are world collections.

Save version 4 uses canonical in-game seconds and preserves instance, settler,
deposit, ground-good, cell, cache and event fields,
including daily meals, starvation, warmth and six health components. Versions 1
and 2 migrate the old 60-seconds-per-hour calendar; version 3 migrates its
0.5-seconds-per-hour clock. All retain day/hour, work-history durations and recipe
completion fractions. Version 1 saves also
migrate percentage condition and the old deposit
`kind/tile/amount` names. Building records retain old aliases for existing consumers.
Null collections load empty. Non-object entity entries and unknown deposits are
skipped. Missing building types fall back to a tent; out-of-map buildings are skipped.
Malformed JSON and unsupported save versions still return a failed load.

The typed RecipeDef contract and example-loader are documented in [recipe-def.md](recipe-def.md).
Milestone research, deposit replenishment, gathering transport, cooking, optional
inputs and emission accumulation are implemented. The LP, grade-aware inventory,
knowledge-based research execution, skilled-role eligibility, pollution spread,
decay, maintenance consumption and random accidents remain future work. The
current communal inventory/gathering still represents G1. Production pauses recipes
requiring higher grades, tooling, capital or energy rather than satisfying those
requirements from the current pool. Research mode pauses pending that subsystem.
Other new metadata is stored for the systems that will use it.

## Content validation

`tests/catalog_validation_test.gd` keeps production chains closed as goods and recipes are added:

- **References:** every recipe belongs to an existing building that can select it (directly or through `inherits`), and every referenced good exists.
- **Grades:** every grade used is defined in `grades.json`, and `min_grade`/`max_grade` windows are not empty.
- **Reachability:** starting from what the world provides, every consumed good can be obtained and every selectable recipe can eventually run. The world's goods are deposits in `Definitions.RESOURCE_TYPES`, starting supplies, map caches, and the code-side sources listed in `WORLD_SOURCES` (hunting hides, salvage, river water).
- **Waste:** every good tagged `waste` is consumed by some recipe or has a code-side sink in `WORLD_SINKS`.

Research gating is ignored. `KNOWN_GAPS` records accepted problems with a reason and works as a ratchet: a new problem fails the test, and so does a listed gap that has since been fixed. The test also prints goods that are produced but consumed by no recipe (food, equipment, electricity and other end uses) for review.

## Repeatable placeholder check

Run `Test-Rebirth.ps1` on Windows, or on this Mac:

```sh
/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot --headless --path . --editor --import --quit
/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot --headless --path . --script res://tests/schema_test.gd
/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot --headless --path . --script res://tests/simulation_test.gd
/Users/crisu/Desktop/Godot.app/Contents/MacOS/Godot --headless --path . --script res://tests/daily_needs_test.gd
```

The schema suite exercises null/missing/wrong-shaped fields for every record,
nested values, independent placeholders, canonical units, minimum-grade queries,
inert recipes, fractional learning output, HP/condition separation, legacy saves,
and persistence of the new fields. Add a behavior check here whenever a previously
unused field starts affecting gameplay.
