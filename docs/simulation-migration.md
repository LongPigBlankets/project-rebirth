# Rust migration, snapshot optimisation and boundary audit

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**1× fits on average. Sustained 5× still needs 2.43 times the final measured throughput.** The final day took 75.47 seconds at 1× and 69.84 seconds at 5×. The budgets are 144.00 and 28.80 seconds respectively. At 5×, even removing all 18.06 seconds of publication would leave 51.78 seconds of computation.

## Day results

| Stage | 1× total | 1× publication | 5× total | 5× publication |
| --- | ---: | ---: | ---: | ---: |
| Previous extension¹ | 83.67 s | 22.83 s | 89.54 s | 24.20 s |
| Migration | 78.26 s | 21.24 s | 78.11 s | 21.56 s |
| Changed branches | 76.88 s | 19.62 s | 77.93 s | 19.90 s |
| Final build | 75.47 s | 20.02 s | 69.84 s | 18.06 s |

¹ The control is the saved pair from the [previous native core](simulation-core.md). The three subsequent builds each ran a new 1× and 5× day in separate processes, one speed at a time. The first moved snapshot detachment, recipe transactions, route caching, lane alignment and service decisions to Rust. The second sent changed branches only and refined priority effects. The final build retained native movement columns and route mirrors, transferred crew selection to the factory and instrumented the publication subphases.

The final times changed by -9.8% at 1× and -22.0% at 5× against the earlier control. These are single observations on the same machine. Machine load, instrumentation and changes outside publication also affect the totals. The difference between requested speeds includes run-to-run variation and the different number of input frames.

The [fixture](../tests/benchmark_day.gd) used the existing map, seed 42, noon start, 1,000 people including the drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. Initially 570 people occupied work stands and 430 had 12 m trips. Normal simulation decisions followed. There was no forced continuous freight or combat. Godot 4.6.2 ran headless with a release extension and synthetic 60 Hz input. The timer covered simulation advances and publication. It excluded map setup, initial publication, logging, checkpoint hashing, drawing and UI reads.

### Equivalence

All eight days matched on all 24 hourly state digests, activity and routing counters and on every recorded non-timing minute counter, including the water outcomes. Each had 1,440 native movement steps, 1,440 publications, 35,650 route requests, 27,361 cache hits, 8,289 searches and zero pending time. The digest includes people, routes, buildings, stock, combat, research, carts, ground goods, terrain, wear, caches and clock state as defined by `state_record()` and its extra checkpoint fields. This compares the recorded projection at each hour. It cannot prove equality of every unrecorded intermediate value or UI field.

Final SHA-256 `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a`.

## Longest phase and optimisation

Seconds over one game day. The movement total includes spatial indexing, initial overlap repair, the solver and write-back. The profiler separates nested routing time and adds the staged searches to routing. Production includes eligibility, the inventory transaction and commit effects. The table shows selected phases.

| Phase | Migrated 1× | Final 1× | Migrated 5× | Final 5× |
| --- | ---: | ---: | ---: | ---: |
| Publication | 21.24 | 20.02 | 21.56 | 18.06 |
| Movement, including indexes and application | 14.71 | 14.80 | 14.77 | 14.01 |
| Production and inventory | 12.86 | 12.08 | 13.03 | 10.84 |
| Arrivals and work | 6.58 | 5.85 | 6.22 | 5.61 |
| Needs dispatch | 6.02 | 6.09 | 5.87 | 5.96 |
| Needs and warmth | 3.67 | 3.58 | 3.71 | 3.44 |
| Routing with staged searches | 3.39 | 3.44 | 3.22 | 3.20 |
| Discovery | 0.57 | 0.56 | 0.55 | 0.50 |

Publication was the longest phase at both speeds. Its cost fell by 5.7% at 1× and 16.2% at 5× versus the first migration. It still accounts for 26.5% and 25.9% of final compute time. The final 1× publication was 0.40 s slower than the intermediate changed-branch build. The 1× movement, dispatch and routing measurements also rose slightly versus the initial migration. Those changes remain enabled.

The original migration passed all 1,440,000 actor rows and 748,800 site rows through Rust. Capture now compares mutable branches as it reads live properties. Only changed branches require a native copy. The final build reused matching movement columns and already detached route buffers. It sent 704,050 person rows and 2,065 building rows. This preserves the publication cadence and lets older snapshots survive later edits, removal and ID reuse.

| Final publication, seconds | People and staffing | Buildings | World fields | Frontier and research | Indexes and fields | Remaining session and lifetime costs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× | 12.85 | 2.64 | 2.11 | 0.68 | 0.11 | 1.62 |
| 5× | 11.67 | 2.48 | 1.77 | 0.58 | 0.09 | 1.47 |

The last column is the difference between the outer publication timer and the measured construction sections. At 5×, the two Rust detachment calls took 0.72 s together. Most of the 18.06 s was spent outside those calls. The next opportunity is to mark changes where they happen and give the UI a compact read interface. A reliable implementation has to cover direct nested edits and commands between ticks before it can safely skip scanning unchanged rows.

### Smoothness

| Request | Compute capacity | Median minute, ms | p95, ms | p99, ms | Peak advance, ms | Minutes over budget | 18:01, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× | 1.91× | 37.2 | 106.1 | 209.6 | 1475.9 | 93 of 1,440 | 528.6 |
| 5× | 2.06× | 36.8 | 96.6 | 195.3 | 1777.2 | 1440 of 1,440 | 213.2 |

At 1×, a game minute gets 100 ms. At 5× it gets 20 ms. Both slowest advances occurred at 07:01 the following morning. Dispatch alone took 622 ms at 1× and 832 ms at 5×. That makes the morning service wave the main target for reducing stalls. At 18:01 both speeds again produced 708 river routes and 292 unavailable results. One staged search batch took 252 ms and 90 ms respectively. The headless averages provide no guarantee of smooth rendered frames.

## Measured boundary traffic

| Stage | Speed | Calls into Rust | Script callbacks | To Rust, MB | From Rust, MB | Snapshot reference rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Previous extension¹ | 1× | 28788 | 28787 | 119.94 | 123.57 | — |
| Previous extension¹ | 5× | 21876 | 28787 | 119.55 | 123.52 | — |
| Migration | 1× | 31282 | 0 | 171.27 | 146.10 | 2188800 |
| Migration | 5× | 24370 | 0 | 170.87 | 146.04 | 2188800 |
| Changed branches | 1× | 30325 | 0 | 175.08 | 146.10 | 954556 |
| Changed branches | 5× | 23413 | 0 | 174.68 | 146.04 | 954556 |
| Final build | 1× | 30325 | 0 | 174.08 | 146.10 | 706115 |
| Final build | 5× | 23413 | 0 | 173.69 | 146.04 | 706115 |

The original 28,787 callbacks comprised 1,440 fixed steps and 27,347 detours, including 25,705 detour cache hits. Both paths now stay inside their respective native calls or return batches. At 5×, total two-way calls fell from 50,663 to 23,413. Numeric traffic grew from 243.07 to 319.73 MB. The three largest exchanges were movement (150.84 MB), vitals (62.09 MB) and production (61.11 MB). They accounted for 85.7% of measured numeric traffic.

Selected 5× calls are shown below. The 8,303 ordinary route calls and the 27,347 internal detours account for every request. The clock ran more often at 1× because of the number of input frames.

| Observer key | Calls | To Rust, MB | From Rust, MB | Inclusive ms | Reference rows |
| --- | ---: | ---: | ---: | ---: | ---: |
| movement | 1440 | 83.99 | 66.86 | 3117.83 | — |
| vitals | 1440 | 14.86 | 47.23 | 18.71 | — |
| produce | 1440 | 47.39 | 13.72 | 49.63 | — |
| arrivals | 1440 | 5.77 | 5.76 | 15.70 | — |
| dispatch | 1440 | 5.77 | 5.76 | 14.53 | — |
| practice | 1353 | 7.31 | 1.46 | 100.57 | — |
| publish_people | 1440 | 2.82 | 0.00 | 711.66 | 704050 |
| publish_buildings | 483 | 0.00 | 0.00 | 8.86 | 2065 |
| route | 8303 | 0.07 | 2.78 | 2249.69 | — |
| drive | 1728 | 0.10 | 0.06 | 16.08 | — |

## Audit of the 24 exposed methods

The [bindings](../native/src/lib.rs) expose six navigation methods and eighteen world methods. No Rust routine calls a GDScript function. Native publication still uses Godot’s own container methods to duplicate and seal data. The observer counts logical numeric arguments and results, including packed arrays. It counts borrowed snapshot rows separately. Totals exclude the size of those rows, object handles, nested containers, allocations, loader operations and UI queries. The measured bytes describe the interface. Actual memory copying and bandwidth were not measured. Method times include work done inside the call. Movement includes native detours. Neither these times nor the nested water timings should be added to the phase table.

| Methods | What crosses | State and ordering |
| --- | --- | --- |
| `configure`, `components` | Terrain size, elevations, solids, walls, street layout and returned reachability labels | [Navigation](../scripts/terrain_navigation.gd) invalidates the native graph, component labels, FIFO and speculative paths on permanent edits. UI queries have a separate map. |
| `route`, `routes`, `discard_routes` | Endpoints and temporary blockers, or a packed batch. Demand returns status and cells. Staging returns request indices. | [Rust](../native/src/routing.rs) owns the 4,096-entry FIFO shared by ordinary requests and detours. It sorts unique blockers, joins independent searches in request order and inserts a staged answer only when requested. Unused results expire. Partial paths and flat fixtures retain the reference path. |
| `align_lanes`, `advance` | Vehicle paths and bridge geometry, ordered slots, changes, routes, wear and returned movement columns, cursors, fuel and detour totals | [Movement](../native/src/movement.rs) aligns bridge and street lanes and resolves detours internally. The script spatial index handles initial overlaps and the [adapter](../scripts/native_movement.gd) mirrors results. Ineligible movements, including a possible refuel, use the ordered script loop. Stationary workers at their workplace stay out of the obstacle set. |
| `drive` | Time accumulator, delta, cadence and combat status. Returns at most 64 fixed steps. | [The clock adapter](../scripts/native_world.gd) commits each step at the original time. A change of combat state discards the remaining plan and resumes from the last committed tail. |
| `actions` | One packed flag and one result per person, separately for dispatch, arrivals and job priorities | [Rust](../native/src/dispatch.rs) selects actions and conditional effects. [GDScript](../scripts/native_dispatch.gd) applies them in order, including live supply checks, holds, physical travel, visits and inventory claims. Each person sees prior commits. |
| `reserve_banks`, `job_claims`, `occupancy` | Actor and bank positions, reachability, pile quantities, workplaces and outdoor destinations. Returns bank indices or reservation totals. | Rust assigns independent river trips in daily rotation and seeds job indexes. Dynamic mixed sources, destination selection, cart compatibility, bed availability and claim updates use the live world. |
| `vitals`, `wellbeing` | Effort, sleep and hold flags, edited rows, hourly work and health data. Returns timer and needs columns, health and happiness. | [Rust](../native/src/settlement.rs) integrates the clocks. Services and commands can change the live values before the next snapshot. |
| `discover`, `practice` | Eligible explorers and sites, or working peers and domains. Returns discoverer indices or practice modes. | First qualifying actor wins. Script applies discoveries, practice credit and midnight awards. |
| `register_recipe`, `produce` | Recipe table changes, graded balances, work orders, attendance, qualifications and buffer space. Returns ordered worker slots, status, progress, deductions, outputs and resulting balances. | [The native transaction](../native/src/factory.rs) applies tool, specialist, skill and crew rules, optional penalties, learning, buffer checks and stock changes. Later orders see earlier completions. [The adapter](../scripts/native_factory.gd) observes work stands and building eligibility and mirrors commits. It flushes before interacting work such as construction, connected irrigation and locked research. Accounting, physical storage, pollution and vehicle creation remain scripted. |
| `publish_staff`, `publish_person_changes`, `publish_building_changes` | Assignment deltas, branch masks and borrowed rows requiring detachment. Returns staff totals and seals the changed branches in place. | [Capture](../scripts/snapshot_record.gd) verifies the native movement and timer columns against live edits, retains matching generations and reuses detached route mirrors. [Rust](../native/src/publication.rs) detaches mutable inputs before the snapshot becomes visible. GDScript still visits every actor and building, samples script properties, indexes IDs and materialises poses and UI details on request. |
| `targets`, `cooldowns`, `hits` | Combat positions, timers and ordered strikes. Returns target slots, cooldowns and hit points. | Exercised by the combat checks. The measured day is peaceful. Script handles line of sight, traps, siege and entity removal. |

The live world, commands, saves, construction, specialised industrial modules and UI remain in GDScript. The factory owns balances for each ordered transaction. Outside one, the game’s inventory is authoritative. No background thread holds a live settler, scene node or borrowed row. A new world gets new native state. The GDScript fallback remains available.

## Checks

All 18 Rust unit tests passed. Cargo formatting and Clippy with warnings denied passed. The final suite comprised 34 headless Godot runs including seven GDScript fallback runs. They reported 10,419 checks plus the street mesh assertions. The [native comparison test](../tests/native_core_test.gd) exercises partial saves, combat cadence changes, reservations, route invalidation, same-minute material competition, nested edits, retained movement frames, ID reuse and delayed reads.

The [cooking test](../tests/cooking_bridge_recipe_test.gd) originally expected a meal to restore hunger one minute after arrival. That assertion also failed with the previous extension and GDScript. The revised test checks a serving consumed on arrival, no credit before the deadline and full restoration at 01:00 for a 00:01 arrival. Both backends passed. This test correction did not change the meal rules.

The [strict comparator](../tests/compare_days.gd) passed on all four pairs and rejected a deliberately changed minute counter. Godot emitted a macOS certificate-store diagnostic and the speed UI test could not open its optional diagnostic log. The captured test and benchmark logs remained available.

## Verification and reproduction

[Machine-readable results](simulation-migration-results.json) include the input log checksums, all 24 shared checkpoint digests, the phase breakdown, call totals and the worst minutes. See [the boundary audit by stage and speed](benchmarks/rust-migration-boundary.csv) for per-call totals.

From the game directory, build the release library and run the two speeds sequentially. A third log argument before `--strict-minutes` compares a historical control. Omit the flag for older logs without minute counters. Keep the map, catalogue, seed and fixture fixed across builds.

```sh
python3 tools/build_simulation.py
REBIRTH_SIM=rust godot --headless --script tests/native_core_test.gd
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 1 24 > /tmp/rebirth-1.log 2>&1
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 > /tmp/rebirth-5.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/rebirth-1.log /tmp/rebirth-5.log --strict-minutes
```
