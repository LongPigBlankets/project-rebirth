# Where the tests spend their time

*Measured 26 December 2026 on the owner's Mac, four suites at a time. The full run of 198 headless suites went from about 13 minutes to 5, and from 3,027 to 1,047 seconds of work.*

The slow suites were not slow because they check a lot. They built the same map again and again.

## What was slow, and what changed

| Cause | Before | Now | Where |
|---|---|---|---|
| Working out the walking map for every new, loaded or shown settlement | 1.0 s each time, up to 46 times in one suite | once for each piece of ground; a new settlement takes 0.2 s in all | `Ground` in `scripts/terrain_navigation.gd` |
| Placing 12 s of grass in tests that start the game and never look at it | 21 s to start the game | about 10 s | `tests/ready_town.gd` |
| Two suites that stopped on an error and waited out the clock | 110 s each | `ground_mosaic` ends at once and says it needs a window; `landscape` runs to its end in 22 s | the two tests |
| Sorting the whole stock each time a machine looks for its inputs | a third of `industry` | only the goods the recipe names | `scripts/graded_inventory.gd` |

**One map for every scenario.** The map is worked out once per suite and every settlement on the same ground uses it. A different ground gets its own, and the last four are kept. Each scenario still starts from its own clean settlement, so nothing one scenario does can leak into the next. Suites still run as separate programs, so each works out the map once for itself.

The game gains too: a new game or a load no longer goes over the whole map in script.

| Suite | Before | Now |
|---|---|---|
| metallurgy_ladder | 44 s | 5 s |
| retort_gas | 50 s | 5 s |
| substation | 38 s | 4 s |
| sanitation | 29 s | 2 s |
| industry | 57 s | 17 s |
| ruined_factories | 65 s | 20 s |
| gas_pipes | 51 s | 16 s |
| conveyor_route | 72 s | 39 s |
| detail_levels | 60 s | 33 s |
| grass_latrine | 54 s | 51 s |

## Writing a test

- Needs a settlement: `WorldState.new()` and `create_map()`. It is cheap now.
- Needs the whole game: `preload("res://tests/ready_town.gd").open()` instead of `main.tscn`. It leaves the grass out when there is no window.
- Needs only the ground: call `preload("res://tests/ready_town.gd").bare()` before `terrain.build`.
- Checks the grass itself: open `main.tscn` directly, as `grass_latrine` does.

## Still open

- `landscape` now reaches its end, and two of its 9,680 checks fail: it expects hills north of the camp and more than 20 rock outcrops, and the present map has low ground and 17 there. The checks were never reached before.
- Starting the game takes most of the time that is left in the suites that do so.

The walking map was compared with the old one on the same ground: 3,500 random trips, with the compiled core and without it, gave the same routes, detours and connections. Every other suite gave the same result as before.
