# Excavation, western ruins and metallurgy

The prior build is captured in PR #3. This next feature set lives on
`codex/excavation-motorised-logistics`.

- Exhausted deposits disappear permanently and cannot intercept clicks or block
  movement/building. Renewable deposits replenish only until exhausted.
- Buildings display assigned staff (including workers away for needs) and the
  active worker count in brackets. Building coordinate editors are removed.
- Sunlight crosses the horizon at 05:00 and 19:00; dawn is complete by 06:00 and dusk
  starts at 18:00. At speeds above 2× the existing
  steady-daylight rule remains. The roster marks idle settlers live.

## Excavation

The east patch is 10×10m, from world (138,100), represented by 100 separate 1m
plots. Place a Digsite within 5m of its edge and assign workers. One worker
removes one 1m-deep cube after eight effective work-hours; each additional
worker adds 25% of their health/skill-adjusted speed to the shared shift.
Existing per-worker saved progress is pooled once. Dirt disappears.
Workers strip the shallowest plots first; hematite starts uniformly at 2m.
Use the 10×10 plot selector in the Digsite or excavation inspector to toggle
multiple squares. Both digging and mining stay inside that selection, working
shallowest-first. Dig workers descend selected squares to 2m and stop. No
selection restores whole-patch work. Selected squares are highlighted in one
batched world mesh. Hover each exposed square to see its remaining hematite.
Choose **Mine Hematite** at the Digsite to extract one unit per eight work-hours;
workers first collect a Basic Tool if needed. Ore is dropped at the Digsite for
hauling. Each 1m ore block at 2m and below holds 10 hematite: the first nine
cycles leave its depth unchanged, and the tenth removes the block and exposes
the next metre. Mining continues into the underlying seam (no finite bottom
yet). Multi-selection and partial block depletion survive saves. Legacy saves
retain their excavated depths and existing cargo, migrate the old single
selection, and start their current exposed blocks at 10 units; no retroactive
ore is awarded for blocks already removed.
One batched terrain mesh draws all floors and walls with mipmapped soil/ore
textures. The pit is excluded from normal walking navigation.

## Western ruins and carts

A 100×100m annex spans x=-100..0, z=100..200, adjoining the existing southwest
side without relocating old buildings. The western river runs down its west side
in a gorge ([western-river.md](western-river.md)). A ruined garage stands in the
south of the annex, east of the river. Mira (third settler) starts with Survival. Select her and secondary-click
the ruin to recover one Car Engine and ten Fuels. On recovery the engine and
both fuel cans disappear, leaving an empty pallet. Salvage appears outside and
must be hauled to Storage. Recovery is once-only and persists in saves.

Five detached houses stand in the western annex. Select a house to inspect its contents.
Each house starts overgrown, including in older saves. Use **Overgrown** under
**Ruin condition** to switch to the original appearance. Each house saves its
setting independently, and vegetation remains after the goods are collected.
A settler with Survival can recover each house once by the same secondary-click order.
The items disappear on arrival, and the goods are left outside the entrance for hauling.
Only the garage unlocks engine inspection.

| House | Footprint | Pickup tile (x, z) | Goods |
| --- | --- | --- | --- |
| Bungalow | 10 × 8 m | −10, 56 | 3 kg fabric, 3 small containers, 5 kg roof tiles |
| Brick house | 8 × 8 m | −5, 67 | 9 bricks, 3 clothing |
| L-shaped house | 12 × 8 m | −12, 97 | 8 kg sawn lumber, 3 kg preserved vegetables |
| Solar house | 8 × 8 m | −4, 97 | 1 battery, 6 wire |
| Concrete villa | 12 × 10 m | −7, 88 | 3 electrical components, 3 window hardware |

Four ruined warehouses use the same Survival order and save their contents independently.
The freight warehouse has two 8 m wide wings. Its yard is open to people and vehicles.
Recover its hardware at the first shutter inside the yard.

| Warehouse | Footprint | Pickup tile (x, z) | Goods |
| --- | --- | --- | --- |
| Brick depot | 12 × 12 m | 47, 89 | 8 kg preserved fruit, 6 kg preserved meat |
| Storage hangar | 10 × 26 m | 105, 25 | 24 kg sawn lumber, 12 wire |
| Freight warehouse | 26 × 22 m, L-shaped | 102, 41 | 16 fasteners, 6 piping, 4 steel parts |
| Distribution centre | 32 × 22 m | 117, 75 | 8 cleaning products, 10 toiletries, 6 bandages |

### Dismantling equipment

Survey a section, then send any settler there and press **Dismantle equipment**. Pipes, vessels, moving parts, motors, engines, compressors, hydraulics, transformers, wiring, electrical components, circuit boards and computers stay locked until someone does this. Fuel, chemicals, metals, tools, batteries, tyres and packed goods need no dismantling.

The best mechanic within 10 m decides how much survives. Intact parts keep their grade. The rest of the weight becomes scrap, which depends on the item.

| Mechanics | L0 | L1 | L2 | L3 | L4 | L5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Intact | 0% | 20% | 40% | 65% | 85% | 100% |

Each section can be dismantled once. The inspector shows what your best mechanic would save and what the people already there would save, so you can wait for someone better. Anyone can carry the results. The rates and scrap shares in [`dismantling.gd`](../scripts/dismantling.gd) are provisional.

The same rule covers wrecked vehicles, the substation lorry and apartment services. It does not cover the small ruins whose goods appear outside after recovery. Trip counts below assume an L5 mechanic.

### Factory vegetation

The machine shop, textile mill, bottling plant, foundry and assembly works
start overgrown, including in older saves. Each factory saves its own
**Overgrown** setting under **Ruin condition**. It applies to the original
ruin, heavily damaged ruin and shelled foundation.

Switching vegetation leaves access, survey progress and salvage unchanged.
Recovered equipment disappears independently of the ivy and grass. Shelled
foundations offer only bricks. The foundry yard and the courtyard between the
assembly wings remain open for hauling.

### Ruined machine shop

The 10 × 10 m shop stands north of the settlement, centred on tile (42, −1).
Select it and send Mira or another settler with Survival to **Survey section**.
Secondary-clicking the shop with a Survival settler also surveys the next available
section. Surveying reveals the stock and leaves it in the workshop.

| Section | Pickup tile | Starting units | Examples |
| --- | --- | ---: | --- |
| Tool room | 41, 2 | 400 | Tools, fasteners and steel parts |
| Machine beds | 42, 2 | 830 | Alloys, moving parts, six motors, two engines, two compressors and two hydraulic units |
| Electrical bench | 43, 2 | 500 | Wire, conductive alloy, circuit boards and electrical components |
| Offcut bin | 44, 2 | 270 | Steel |

Send an empty-handed settler to the section to collect portable goods. For machinery
or a full load, assign a driver, refuel and send the vehicle to the loading bay from
the shop inspector. Select a good to prioritise it, or **Fill from surveyed sections**
to start with the current section and continue through the others. Pickups and lorries
load the first available good and collect more of it from other sections. A full vehicle
automatically seeks Storage. **Unload at Storage** sends a partial load. The driver
returns to the loading bay, ready for another order.

Hauling all 2,000 units takes 42 pickup trips or 16 lorry trips. Stock is deducted only on transfer. The empty shell
remains after all four sections are cleared. An industrial engine is distinct from
the garage car engine used in the research chain.

### Ruined textile mill

The 30 × 18 m mill is northeast of the settlement at tile (91, −8). Its three
glazed roof ridges run beside each other over the looms. The 4,000 units of
salvage are independent of the machine shop. Survey each section with a Survival
settler and choose a specific good, or fill a vehicle from surveyed sections.

| Section | Pickup tile | Units | Contents |
| --- | --- | ---: | --- |
| Fabric stores | 86, −3 | 1,500 | 800 kg fabric, 300 kg wool, 300 kg thread, 100 clothing |
| Loom drives | 90, −3 | 1,000 | 32 motors, 4 compressors, 264 moving parts, 400 kg flexible alloy, 300 steel parts |
| Switch room | 94, −3 | 1,000 | 650 wire, 150 electrical components, 150 kg conductive alloy, 48 circuit boards, 2 transformers |
| Maintenance bay | 97, −3 | 500 | 280 kg alloy scrap, 150 kg durable alloy, 68 fasteners, 2 engines |

The loading lane runs south from tile (91, −3). Send a staffed vehicle via
the mill inspector to collect motors, compressors, transformers and engines.
Hauling all 4,000 units takes 84 pickup trips or 19 lorry trips.
The cloth rolls, drive trays, looms and cable reels disappear in stages.
Partial quantities, surveys and the cleared state persist when you save.

### Ruined oil refinery

Look north of the textile mill, on the south bank of the northern river.
The 60 × 48 m refinery centres on tile (100, −25). Send a Survival settler
to survey each area. A staffed vehicle can load liquids in the central lane.
Use **Fill from surveyed sections** to collect one good across all surveyed sections.

| Section | Survey tile | Contents |
| --- | --- | --- |
| Tank enclosure | 97, −17 | 8,000 L stale diesel |
| Process towers | 97, −28 | 2,000 L kerosene, 1,000 piping (700 G2, 200 G3, 100 G4) and 118 vessels (80 G2, 30 G3, 8 G4) |
| Blending hall | 102, −33 | 2,500 L solvent |
| Maintenance bay | 97, −34 | 1,500 L lubricant, 950 moving parts (750 G2, 200 G3), 40 motors (30 G2, 10 G3) and 10 compressors (8 G2, 2 G3) |
| Electrical room | 102, −23 | 1,500 wire and 500 electrical components (150 G2) |
| Dispatch dock | 102, −18 | 800 kg alkali, 900 kg industrial salt and 300 kg pigment |

Hauling all 20,118 units takes 350 pickup trips or 26 lorry trips. Stale diesel goes into
Storage as grade 1 diesel. Vehicles still consume Fuels. The normal and
heavily damaged ruins share their remaining stock. The shelled foundation
yields only bricks, up to 36 per section. Emptying the last section clears
the site across all three conditions.

The refinery starts overgrown, including in older settlements. Toggle
**Overgrown** under **Ruin condition** to see the bare plant. This choice
persists for the refinery across all three damage levels. The six survey
points, vehicle access and salvage quantities stay the same.

On older maps the refinery keeps the surrounding woods' deposit IDs and
quantities. It moves trees on the site eastward if there is space. It skips
the site when a worker has a tree reserved there or development blocks it.

### Chemical store, solvent blending plant and fuel tank farm

Approach the store and blending plant from the south. At the tank farm,
drive into the yard between the tanks and the pump island. Survey each
section and load liquids directly into a staffed vehicle. Stale diesel
enters storage as grade 1 diesel.

| Site | Survey area | Tile | Contents |
| --- | --- | --- | --- |
| Chemical store | Dry sacks | 77, −15 | 800 kg industrial salt, 450 kg alkali and 250 kg pigment |
| Chemical store | Sealed drums | 79, −15 | 300 cleaning products and 200 L solvent |
| Solvent blending plant | Mixing vessels | 101, 61 | 2,500 L solvent |
| Solvent blending plant | Pigment stores | 98, 61 | 500 kg pigment |
| Solvent blending plant | Service bay | 105, 61 | 800 L lubricant and 200 L stale diesel |
| Fuel tank farm | Tank enclosure | 57, 2 | 6,000 L stale diesel |
| Fuel tank farm | Loading canopy | 62, 2 | 1,500 L kerosene |
| Fuel tank farm | Pump shed | 68, 5 | 500 L lubricant |

The three sites hold 2,000, 4,000 and 8,000 cargo units respectively.
Clearing these sites takes 36, 69 and 134 pickup trips respectively, or 5, 6 and 9 lorry trips.

The original and heavily damaged versions share the remaining inventory.
Visible stock shrinks as you load it. Shelled foundations yield only bricks,
up to 56 at the store, 93 at the blending plant and 132 at the tank farm.

### Ruined supermarkets

Send a settler with Survival to survey each section from the south. Park a
staffed vehicle in the loading lane and use **Fill from surveyed sections**.
Each store has its own stock. Crates, shelf contents and machinery disappear
as the corresponding sections empty.

| Store | Survey tiles | Contents | Cargo units |
| --- | --- | --- | ---: |
| Neighbourhood grocery, 12 × 10 m | (83, 63), (86, 63) | Preserved fruit and vegetables, sugar, tea and coffee, small containers, bread | 110 |
| Supermarket, 26 × 18 m | (66, 86), (71, 86), (74, 86) | Preserved meat and fish, cooked food, cleaning products, toiletries, rice, flour | 320 |
| Hypermarket, 48 × 32 m | (40, 28), (51, 28), (54, 28), (58, 28) | Grains, vegetable oil, cooked rice, bottled water, clothing, bandages, batteries, piping, electrical components, compressors and motors | 830 |

Survey **Pantry shelves** for 10 kg of Bread, **Tinned food** for 20 kg of
Cooked Food and **Bulk food** for 30 kg of Cooked Rice. All three travel as
palletised goods in labelled crates on pickups and a single container on lorries.

The original and heavily damaged ruins share their remaining goods. Shelled
foundations contain only bricks, up to 44, 90 and 160 respectively. Clearing
a site exhausts it across all conditions. **Overgrown** starts on and can
be changed independently for each shop under **Ruin condition**.

### Ruined apartment block

The apartment starts overgrown. Use **Overgrown** under **Ruin condition**
to show or hide vegetation across all three damage levels. Your choice is
saved with the settlement. It leaves survey progress, stock and access unchanged.

The 22 × 12 m walk-up stands west of the brick depot. Approach from the
south and send a settler with Survival to survey the three sections.

| Section | Survey tile | Contents |
| --- | --- | --- |
| West flats | 33, 90 | 32 kg fabric, 18 clothing and 10 toiletries |
| Building services | 36, 90 | 50 wire, 30 piping and 10 electrical components |
| East kitchens | 39, 90 | 20 kg preserved vegetables, 12 small containers, 10 cleaning products and 8 window hardware |

The original and heavily damaged versions share 200 cargo units. Collect
goods by hand or park a staffed vehicle south of the steps and use
**Fill from surveyed sections**. Salvage disappears in groups as each
section empties. The shelled foundation offers only bricks, 23 per
section for a total of 69. Clearing the site exhausts it for all conditions.

### Ten-storey apartment ruins

Each tower occupies 22 × 14 m. The full-height tower is north of the walk-up.
The stepped tower west of the freight warehouse has a roof garden on the
six-storey wing. Its original tree and planters remain when **Overgrown** is
off. Each tower saves its own damage level, vegetation, surveys and stock.

| Building | West survey | Services survey | East survey | Total cargo |
| --- | --- | --- | --- | ---: |
| Apartment tower | 28, 72 | 31, 72 | 34, 72 | 400 |
| Roof garden apartments | 84, 41 | 87, 41 | 90, 41 | 320 |

Survey the south frontage for clothing and fabric, wiring, piping, electrical
components, kitchen supplies and window hardware. The garden wing also has
sawn lumber. The original and heavily damaged conditions share stock.
Each shelled foundation has only 72 bricks, 24 per section. Emptying a site
clears it across all three conditions.

### Earlier saves and garage research

When loading an older save, the game skips new ruins that would cover buildings,
settlers, vehicles, loose goods or undiscovered caches. Saved exclusions and
recovery flags are independent. Ruin IDs are append-only. Keep the historical
`recovered_houses` and `omitted_houses` keys for both houses and warehouses.

At the Rudimentary Workshop, **Inspect Car Engine** requires Ada's stable
identity, takes eight effective work-hours, and preserves the engine. This
unlocks Motorised Cart research and **Build Motorised Cart**, consuming the engine to
create a cart at the workshop entrance.

Select a cart and choose a driver, or secondary-click it with an empty-handed
settler selected. While linked, selecting that person selects the cart.
Secondary-click ground to drive, or a deposit/workplace to establish its waiting
site. **Release settler** restores ordinary assignments. Needs breaks park the
cart and return the same driver afterwards.

A settler carries 2 units by hand. Build a **Wheelbarrow** in either workshop
with 3 wood and 4 hours of work, or use `spawn wheelbarrow` near a tent or bridge.
Assign a settler and send it to a worksite. Its tray holds 6 weight units, including
mixed goods. The settler pushes it at loaded walking pace without fuel. It takes
one pedestrian space on bridges and uses the same loading and Storage orders as
the motorised cart.

Motor vehicle driving speed is 0.30m/game-second (five times normal unencumbered speed), subject
to the usual starvation penalty. A motorised cart holds 20 weight units, a pickup holds 60 and a lorry holds 1,000. Pickups and lorries carry
one good at a time. Grades of the same good can travel together. Unload before
switching goods. The lorry flatbed fills at 14 transformers (700 weight units).
Motors, compressors and hydraulic assemblies weigh 10 units each. Engines weigh 20.
The pickup bed fits six motors, two compressors, two engines or three hydraulic assemblies.
The lorry fits 85 motors, 32 compressors, 24 engines or 32 hydraulic assemblies.
A pickup takes 60 clothing sets, 60 kg of thread, 60 kg of fabric or 44 kg of wool.
A lorry takes 1,000 clothing sets, 1,000 kg of thread, 770 kg of fabric or 494 kg of wool.
Goods carried in boxes elsewhere travel in one labelled shipping container on a lorry.
Older loads above these limits can still be unloaded in full.
Motorised carts can still carry mixed loads. Workers within 12m
prefer a compatible vehicle waiting at its assigned site over Storage. A full
vehicle unloads at the nearest reachable Storage and returns. Partial deliveries
leave excess goods with the hauler. You can also unload early.

Each Fuel grants 1000m of actual travel, including avoidance and return trips.
Remaining range persists across saves and driver changes. Refuelling draws from
cargo first, or communal stock within 5m of Storage, a workshop entrance or
starting supplies. An empty tank stops the cart. Carry Fuels to a stranded cart
and secondary-click it to put one unit directly in the tank, even with a full or incompatible load.

## Furnace progression

Five combined days of actual kiln operation unlock Basic Furnace; each costs
15 bricks. Recipes take eight effective worker-hours:

| Recipe | Inputs | Outputs | Skill |
|---|---|---|---|
| Melt Metal Scrap | 3 Metal Scrap | 1 Iron + 1 Waste Metal | Any |
| Melt Hematite | 5 Hematite | 1 Iron + 2 Waste Metal | Any |
| Preheat Hematite | 3 Hematite | 3 Molten Hematite | Metallurgy |
| Cast Hematite | 3 Molten Hematite | 1 Iron | Metallurgy |

Molten output stays in the furnace that produced it. Switch that furnace
to Cast Hematite to use the molten stock. Existing saves keep each furnace’s
stored material when obsolete transfer links are removed.

At the start of day 12, three refugees arrive at the annex's north edge, east of
the western river, and
walk towards camp: Sable (Survival), Anika (Metallurgy), Bram (Weaponry). They
become ordinary settlers immediately. Weaponry has no effect yet. Any worker
accumulates furnace experience only while actually producing; twenty cumulative
working days grants Metallurgy.

Simulation regression: `tests/frontier_test.gd`. In-engine visual/UI regression:
`tests/frontier_render_test.gd`, writing captures to `test-results/frontier/`.
