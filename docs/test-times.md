# Where the tests spend their time

*Measured 26 December 2026 on the owner's Mac: 198 headless suites, four at a time, 50 minutes of work in about 13 minutes. Nothing here has been changed yet.*

A sixth of the suites take half the time: 34 suites of 30 seconds or more use 1,582 of 3,027 seconds, while 104 suites finish in under 10. The slow ones are not slow because they check a lot. They build the same map again and again.

| Kind of suite | Suites | Share of the time | Why |
|---|---|---|---|
| Simulation: places buildings and lets time pass | about 140 | about 70% | Every new or loaded settlement works out its walking map from nothing |
| Starts the whole game | 19 | 29% | The start alone takes about 23 s |
| Models and catalogue only | about 35 | about 3% | |

## 1. The walking map: 1 second each time

`configure` in `scripts/terrain_navigation.gd` goes over all 255 x 335 tiles and tests 340,000 steps between neighbours in script. It takes 1.03 s. Later updates of the same settlement take 0.06 s. `create_map` does it twice, because the ground and then the walls are set, and loading a save, a fresh `WorldState` or the first published snapshot do it again. The ground is almost always the same.

| Suite | Seconds | Walking maps built | Share of its time |
|---|---|---|---|
| metallurgy_ladder | 44 | 42 | nearly all |
| retort_gas | 50 | 46 | nearly all |
| sanitation | 29 | 27 | nearly all |
| substation | 38 | 35 | nearly all |
| watchtower | 30 | 27 | 93% |
| workforce | 20 | 18 | 93% |
| mountain_blockades | 27 | 24 | 91% |
| craft_works | 27 | 20 | 76% |
| snap_pipes | 34 | 22 | 67% |
| industry | 57 | 25 | 45% |
| steel_chain | 36 | 15 | 43% |
| simulation_timing | 41 | 16 | 40% |

**Remedy:** keep the list of allowed steps for a given ground and reuse it for every settlement that has the same ground. Players would gain a little too: a new game and each load would be a second or two quicker.

## 2. Starting the whole game: 23 seconds

Of this, 19 s build the ground, and 12 s of that place grass tufts one by one. Headless tests never see the grass. The suites that start the game do so once each: conveyor_route (72 s), ruined_factories (65), detail_levels (60), grass_latrine (54), gas_pipes (51) and others.

**Remedy:** let tests that do not look at grass start without it. The grass suites keep it.

## 3. Two suites that wait for the clock

`landscape` and `ground_mosaic` stop on an error when there is no window, never end, and each hold a place for the full 110 s. They have done so for a long time. **Remedy:** end at once and say that a window is needed.

## 4. Sorting the stock

Each time a machine looks for its inputs, `plan` in `scripts/graded_inventory.gd` sorts every kind of good in stock by grade. In `industry` that is 27,000 sorts and about a third of its time. **Remedy:** look only at the goods the recipe names.

## What to expect

Remedies 1 and 2 should roughly halve the full run. That is an estimate from the counts above, not a trial. Until then, `module.py test --related <files>` in the `project-rebirth-module-blender` skill runs only the suites that name what changed.

How it was measured: suite times from a full run; functions from the engine's script profiler on 16 slow runs; the walking map and the game's start timed again without the profiler.
