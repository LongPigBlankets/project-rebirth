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
the ruin to recover one Car Engine and ten Fuels. Salvage appears outside and
must be hauled to Storage. Recovery is once-only and persists in saves.

At the Rudimentary Workshop, **Inspect Car Engine** requires Ada's stable
identity, takes eight effective work-hours, and preserves the engine. This
unlocks Motorised Cart research and **Build Motorised Cart**, consuming the engine to
create a cart at the workshop entrance.

Select a cart and choose a driver, or secondary-click it with an empty-handed
settler selected. While linked, selecting that person selects the cart.
Secondary-click ground to drive, or a deposit/workplace to establish its waiting
site. **Release settler** restores ordinary assignments. Needs breaks park the
cart and return the same driver afterwards.

Driving speed is 0.30m/game-second (five times normal unencumbered speed), subject
to the usual starvation penalty. Cargo capacity is 50 mixed items. Workers
within 12m of a cart waiting at its assigned site prefer it over Storage. A full
cart unloads at the nearest reachable Storage and returns. Partial deliveries
leave excess goods with the hauler; explicit unloading is also available.

Each Fuel grants 1000m of actual travel, including avoidance and return trips.
Remaining range persists across saves and driver changes. Refuelling draws from
cargo first, or communal stock within 5m of Storage, a workshop entrance or
starting supplies. An empty tank stops the cart. Carry Fuels to a stranded cart
and secondary-click it to refuel, including when its cargo is full.

## Furnace progression

Five combined days of actual kiln operation unlock Basic Furnace; each costs
25 bricks. Recipes take eight effective worker-hours:

| Recipe | Inputs | Outputs | Skill |
|---|---|---|---|
| Melt Scrap | 3 Scrap | 1 Iron + 1 Waste Metal | Any |
| Melt Hematite | 5 Hematite | 1 Iron + 2 Waste Metal | Any |
| Preheat Hematite | 3 Hematite | 3 Molten Hematite | Metallurgy |
| Cast Hematite | 3 Molten Hematite | 1 Iron | Metallurgy |

Molten output is local to its furnace, not global stock. Two constructed
furnaces unlock Crucible. Place one and choose source/destination furnaces in its
inspector. It transfers three molten units per game-hour, bounded by available
material. A furnace has at most one outgoing/incoming connection; disabled or
damaged endpoints stop flow. Visible troughs show the configured links.

At the start of day 12, three refugees arrive at the annex's north edge, east of
the western river, and
walk towards camp: Sable (Survival), Anika (Metallurgy), Bram (Weaponry). They
become ordinary settlers immediately. Weaponry has no effect yet. Any worker
accumulates furnace experience only while actually producing; twenty cumulative
working days grants Metallurgy.

Simulation regression: `tests/frontier_test.gd`. In-engine visual/UI regression:
`tests/frontier_render_test.gd`, writing captures to `test-results/frontier/`.
