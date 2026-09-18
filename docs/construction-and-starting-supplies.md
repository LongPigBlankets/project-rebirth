# Construction and starting supplies

Placement pays for a construction site; two settlers must then build it. Costs are
authored in `data/catalog/buildings.json`, shown in build-menu tooltips and the
building inspector. Missing-material feedback shows available/required quantities.
Materials come from communal Storage first, then settlers' carried cargo. This
lets the founders build their first Storage without needing an existing store.
Loose piles, equipped items, carts and production buffers must be delivered first.
Grade 1 or higher can satisfy costs. Invalid placement/insufficient funds spends
nothing. Successful construction appears as consumption in the 24-hour goods table.
Moving an existing building does not charge again. Research unlocks do not waive costs.

Construction takes **48 active crew-hours with two builders present**, except
**Tents (2 hours)** and **Latrines (6 hours)**. These are crew-hours, not the sum of
two workers' individual hours. Assign both builders through the building inspector
or by secondary-clicking the site with selected settlers. One worker cannot make
progress. Needs breaks, combat, absence or disabling the site pause construction.
This construction clock has no health/skill speed bonus; ordinary recipe staffing
bonuses apply only after completion. A third builder cannot be assigned.

Unfinished sites show scaffolding and a progress bar. They cannot provide storage,
shelter, production, heat, water, treatment, watchtower detection or traps. Materials
are paid once at placement. Completed staffed workplaces retain their builders as
workers; zero-worker facilities release the builders to idle. Furnaces count toward
the Crucible unlock only when completed. Progress and assignments survive saves;
old buildings and the scenario bridge start completed, not as new sites.

| Building | Cost |
| --- | --- |
| Furnace, Oven, Kiln | 15 Bricks each |
| Rudimentary Workshop | 5 Bricks + 10 Wood |
| Every steelworks module (six modules) | 10 Bricks + 10 Iron + 10 Concrete each |
| Tent | 5 Plastic + 5 Leather |
| Latrine | 5 Wood |
| Water Pump | 10 Wood + 5 Bricks + 5 Scrap |
| Digsite | 10 Wood |
| Storage | 10 Wood |
| Palisade | 5 Wood |
| Trap | 5 Wood + 2 Scrap |
| Armoury | 5 Bricks + 5 Iron + 5 Wood |
| Watchtower | 10 Wood |
| Campfire | 5 Wood |
| Wooden Bridge | 20 Wood |
| Boiler | 10 Bricks + 5 Wood |
| Workshop (upgraded) | 15 Bricks + 15 Wood |
| Crucible | 5 Bricks + 5 Iron |
| Fortification | 10 Wood + 10 Bricks |
| Improvised Medical Station | 10 Wood + 5 Bricks |

Unspecified quantities are initial defaults: Digsite/Storage 10 Wood, Palisade
5 Wood, plus the final seven rows above. The map's pre-existing bridge is scenario
infrastructure, not charged to the founders. Only tents use Plastic/Leather as
construction materials. A tent hosts six sleepers; approaching sleepers reserve
beds, and the inspector reports reservations/occupancy. Old overcrowded saves move
overflow settlers to distinct reachable spots outside, without deleting people.

## New-game inventory

Each settler has five cargo slots (unchanged restrictions on extracting locked
resources and carrying building-only utilities). Twenty founders have 100 slots.
The requested manifest totals **90**, not 100; eighteen founders carry five items
each and two begin with empty hands. No additional resources are hidden in stock.

| Good | Quantity |
| --- | ---: |
| Wood | 20 |
| Blunt Weapons G1 | 5 |
| Scrap | 20 |
| Plastic | 20 |
| Leather | 10 |
| Bottles | 5 |
| Medicine | 10 |

These are cargo, not automatically equipped weapons/bottles. Starting Scrap can
be transported even before scrap extraction is unlocked; this does not unlock
mining. Normal and cheat pickups now take up to five. The top bar shows a carried
items/capacity total, and All resources includes the individual cargo goods.

Concrete and Medicine are physical, haulable catalogue goods, initially salvage
only. Medicine is stored for future use; healing does not consume it yet.

## Arrival pickup trucks

New games place two pickups immediately beside the founders. The intact pickup
starts with no fuel or cargo and uses the motorised-cart system: one linked driver,
50-item cargo limit, 0.30m/game-second (5× ordinary movement), terrain restrictions,
one Fuel per kilometre, automatic unloading at reachable Storage when full, then
returning to its assigned site. Nearby workers can deliver to it. Its panel provides
Assign driver, Release settler and Unload controls. Deliver fuel with a settler, or
refuel from stock near Storage/Workshop; no free fuel is granted.

The broken pickup cannot be repaired, driven or used as storage. Use its Salvage
button, or secondary-click it with a selected settler. On arrival the settler
dismantles it into one 30-Scrap ground pile (no tool/skill requirement or additional
timed salvage task). The pile must be picked up/transported. The wreck disappears,
and save/load never respawns it. Existing saves do not receive new arrival trucks.

## Seeded salvage

New games create **24 additional hidden caches**, each containing ten units of one
resource. A game-start seed determines their positions and random contents. The
seed and cache records are saved; loading does not reroll or refill them.

Sixteen caches select from a curated physical-resource pool. Two starter caches
contain Bricks (20 total), preventing the first 15-brick kiln from being locked
behind its own recipe. Six contain Concrete (60 total), enough for one complete
steelworks. All locations are seeded, distinct, reachable dry land away from camp
and deposits; starter brick caches remain on the camp side of the river.

Existing Exploration discovery applies: approach within 10m with an explorer, or
use a staffed Watchtower within 200m. Revealing a cache creates pickup piles once.
Existing story caches remain. Older saves do not receive new starter cargo or
random caches, and existing buildings are not retroactively charged.

Dedicated tests: `construction_test.gd` and `construction_render_test.gd`; existing
schema, daily-needs and combat fixtures explicitly use scenario placement where
the test concerns something other than construction payments.
`build_time_trucks_test.gd` and `build_time_render_test.gd` cover timed construction,
crew presence, site availability, completion visuals, vehicle fuel/salvage and saves.
