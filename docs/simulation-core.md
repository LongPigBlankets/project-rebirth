# Rust simulation migration and boundary audit

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**The migrated game fits the average 1× compute budget. It needs about 3.11 times the measured throughput for sustained 5×.** All four replays matched at all 24 hourly checkpoints and on all 1,440 recorded minute counters. The migration is in use when the extension is installed. Systems that measured slower are still enabled.

## The measured day

| Request | Before | After | Change in compute time | Day budget | Effective speed after | Longest advance before → after |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× | 92.45 s | 83.67 s | −9.5% | 144.00 s | 1.72× | 1.28 → 1.78 s |
| 5× | 92.37 s | 89.54 s | −3.1% | 28.80 s | 1.61× | 1.54 → 0.91 s |

The control used the preceding Rust movement and routing extension with the same frozen game data. Each speed ran separately before and after, with the existing map, seed 42, 1,000 settlers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. The 230 drivers are included in the 1,000 people. There were 570 people at work stands and 430 initial 12 m trips. After setup the game chose its own work. There was no forced continuous freight or combat.

These are elapsed compute times with synthetic 60 Hz input in Godot 4.6.2 headless and a release Rust library. The measured section includes snapshot publication. Scene rendering, UI consumption, setup, checkpoint hashing and log output are excluded. There was one run per condition. Differences include machine load and the cost of the new observer. In particular, the 3.1% result at 5× needs repetitions to establish a reliable speedup.

There was no dropped time. Each day published 1,440 times, took 1,440 native movement steps, had 35,650 route requests, 27,361 cache hits and 8,289 searches. Every run finished with zero pending time. At every hour, digests, activity and route counts agreed. All recorded per-minute non-timing counters, including the water outcomes, agreed as well. The state digest covers the [replay projection](../tests/benchmark_day.gd). The hourly checks cannot prove equality of every intermediate field.

Final SHA-256 `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a`.

### What sped up and what slowed down

| Seconds over one day | Before 1× | After 1× | Before 5× | After 5× |
| --- | ---: | ---: | ---: | ---: |
| Discovery | 15.39 | 0.62 | 14.98 | 0.68 |
| Skill practice and awards | 3.16 | 1.93 | 2.95 | 2.35 |
| Snapshot publication | 20.23 | 22.83 | 20.54 | 24.20 |
| Person capture within publication | 12.30 | 14.12 | 12.60 | 14.92 |
| Production | 11.76 | 12.83 | 11.31 | 14.39 |
| Movement adapter, solve and apply | 9.42 | 11.41 | 10.09 | 12.06 |
| Movement indexes and overlap checks | 6.65 | 6.91 | 6.58 | 7.63 |
| Needs, support and warmth | 3.29 | 4.13 | 3.33 | 4.37 |
| Routing including staged searches | 3.86 | 4.11 | 4.18 | 4.35 |

Movement combines `movement_native` and `movement_apply` after the change. The profiler deducts nested demand path lookups. Routing includes the new `batch_routes` phase. Do not add the person capture row to publication. The cache discovery win comes from filtering by skill once per pass and testing only eligible people against the remaining caches. This fixture had no successful discoveries. A separate test exercises successful discovery.

### Spikes and the evening river trips

At 18:01 the same 1,000 attempts produced 708 river routes and 292 unavailable results. That minute fell from 1,159 to 233 ms at 1× and from 1,303 to 390 ms at 5×. The native calls took 0.42 and 0.52 ms for allocating banks and 90 and 128 ms for one batch of 708 uncached routes. Pooling applied to this one wave. Ordinary retries, mixed sources and dynamic detours remain separate.

| After | Median minute | 95th percentile | 99th percentile | Minutes over 100 ms | Minutes over 20 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 42.28 ms | 111.94 ms | 260.76 ms | 104 | 1,440 |
| 5× | 46.31 ms | 132.83 ms | 318.04 ms | 140 | 1,440 |

A game minute gets 100 ms at 1× and 20 ms at 5×. The worst 1× spike was at 07:01 next morning. Dispatch took 808 ms, publication 257 ms and route requests 254 ms. At 5× the worst spike was 06:00, with 756 ms in arrivals and work. The replay does not guarantee smooth frames.

## Measured traffic

| Request | GDScript calls into Rust | Rust callbacks into GDScript | To Rust | From Rust |
| --- | ---: | ---: | ---: | ---: |
| 1× | 28,788 | 28,787 | 119.94 MB | 123.57 MB |
| 5× | 21,876 | 28,787 | 119.55 MB | 123.52 MB |

These are logical numeric fields in decimal MB, counted in the direction of travel, including callback arguments and results. Reference handles, Variant headers, copies, allocations, object creation and Godot internals are excluded. The byte counts describe the API surface. They cannot measure physical memory copies. Call times include native computation and nested work. Script packing before a call and write-back after it are timed by the enclosing phase. Summing inclusive call times would double-count callbacks and searches.

| 5× call group | Calls | Both directions | Inclusive time | Observation |
| --- | ---: | ---: | ---: | --- |
| Movement | 1,440 | 150.75 MB | 5.91 s | Includes reroutes. GDScript also compares slots and applies returned positions, counters, paths and wear. |
| Vitals | 1,440 | 62.09 MB | 0.056 s | The common timer frame is 32 bytes per person per step. Another three values per person are returned on half hours. |
| Detour callback | 27,347 | 7.51 MB | 2.19 s | 25,705 hit the route cache. The other 1,642 called Rust again for 0.72 s of searches. |
| Practice | 1,353 | 8.77 MB | 0.140 s | Positions and domains cross on productive minutes. Script applies credits. |
| Production and grade planning | 5,995 | 3.45 MB | 0.055 s | 1,440 continuation calls, 4,185 starts or changes, 370 inventory plans. |
| Staffing deltas | 736 | 0.20 MB | 0.035 s | The world still samples the full population and building set on each publication. |

**Where to work next**

1. **Publication and movement share the largest remaining cost.** At 5× the 24.20 s publication phase alone consumes 84% of the target day. Movement and vitals pass 212.84 MB combined, 87.6% of measured traffic. Publish changed pose and timer columns directly from the native arena and retain generations for historical reads. Invalidate affected rows at command, service and arrival commits. The current mutable script mirrors force full scans.
2. **Move production eligibility and ordered inventory commits together.** The three native entry points account for about 55 ms inside a 14.39 s phase. Most work remains around these calls, including crew checks, dictionary access, live utility checks, progress validation, ledger and output updates. A native transaction must let an earlier completion affect later buildings in that same minute.
3. **Keep detour lookup and lane alignment together.** Move the cache and alignment rules behind the movement solver to avoid 27,347 callbacks. Keep the same FIFO insertion order, temporary obstacle keys, terrain invalidation and bridge rules. Only 6% of the callbacks actually needed a new path.
4. **Move complete service transitions before removing the fixed-step callback.** A 5× day spent 65.28 s inside `drive` and 65.24 s inside its nested step callbacks. The difference was about 42 ms. The callback body includes most simulation work. Much of it runs in GDScript, with nested native calls. Removing the invocation alone cannot recover those 65 seconds.

## What crosses the boundary

The two extension classes expose 20 methods. Two GDScript callbacks run inside native calls. [The bindings](../native/src/lib.rs) define both directions. [The clock adapter](../scripts/native_world.gd), [movement adapter](../scripts/native_movement.gd), [production schedule](../scripts/production_schedule.gd) and [navigation facade](../scripts/terrain_navigation.gd) contain the call sites. [The replay observer](../tests/benchmark_day.gd) counts the logical numeric payload at each site. The extension loader, class registration and instance creation are outside the payload counts.

| Call or callback | Inputs and results | Ownership and ordering |
| --- | --- | --- |
| `drive` → `step_callback` | Clock, frame delta, cadence and combat state. Each complete step calls back with duration, time, pending time and partial minute. GDScript returns whether enemies remain. | Rust advances fixed time. GDScript mirrors it for save files and interleaves the world operations in order. Changing speed preserves the unconsumed tail. |
| `configure`, `components` | Region, cell size, solids, elevations and walls go in. Region IDs come back once needed. | RebirthNavigation keeps terrain and search scratch space until permanent map edits. The UI navigation model is a separate copy. |
| `route`, `routes` | Start, goal and optional temporary obstacles, or many stable pairs. Return cell IDs. The audit splits `route` into ordinary and `detour` calls. | GDScript owns FIFO cache order, overlays and waypoint conversion. Independent searches use private scratch and join in input order. Partial paths and flat grid fixtures use Godot. |
| `advance` → `detour_callback` | Ordered slots, actor and route edits, bridge loads and wear grid. Return changed positions, cursor movement, replacement routes, fuel and wear. The callback asks for an aligned local detour. | Rust keeps movement state. GDScript detects edits and mirrors results, handles initial overlap repair and checks live cart inventory. A possible refuel, invalid vehicle, unsupported terrain or unsupported step uses the ordered reference loop. |
| `vitals`, `wellbeing` | Effort, sleep and hold flags, corrections by slot. Return a packed timer frame and half-hour counters. Hourly health and happiness use work and access data. | Rust integrates timers. GDScript applies changes and handles food, bottles, shelter, support and accounting. Changes between steps replace affected slots. |
| `discover`, `practice` | Eligible skill groups and cache conditions, or productive workers grouped by domain. Return discoveries and training modes. | Rust chooses the first qualifying discoverer and checks peers and mentors. Script applies drops, credits and midnight awards. |
| `reserve_banks` | Candidate positions and reachability groups in daily rotation order, bank positions and groups in map order. Return a bank index or failure for each person. | Rust allocates serially. Only the corresponding independent routes are parallel. Existing services, mixed water sources and uncertain reachability use live checks. |
| `job_claims`, `occupancy` | Current pile and workplace claims or outdoor positions and destinations. Return counted claims and occupied tiles. | Rust seeds the priority indexes. Script decides jobs and updates reservations immediately before the next actor chooses. Individual claims stay on their owners. |
| `continue_runs`, `start_run`, `plan_inputs` | Confirmed building IDs, new or changed crew data, available grades and recipe lines. Return candidate progress and ordered material deductions. | Rust keeps production clocks. Script rechecks eligibility in priority order. A changed crew, condition, recipe, progress or interrupted order disqualifies the proposal. Script commits stock, buffers, outputs and ledger entries. |
| `targets`, `cooldowns`, `hits` | Combat positions, weapon timers and ordered damage. Return hostile target slots, timers and HP after each hit. | Script handles line of sight, equipment, siege, traps and removal. Damage stays simultaneous. No combat in this replay. |
| `publish_staff` | Changed assignment slots and population length. Return changed building totals. | Rust tracks the count, including interrupted work. GDScript retains an immutable dictionary per revision and reuses the timer frame for lazy details. Commands and post-step edits override stale timer rows. |

### What still runs in GDScript

[SimulationSession](../scripts/simulation_session.gd) accepts copied commands and stable IDs, including while paused. Commands, game-specific service rules, priority choices, inventory commits, logistics, construction, research, saves and the detached UI model still use [WorldState](../scripts/world_state.gd). The extension holds no live settler, scene node or UI reference between calls. A fresh world gets a fresh native instance. Removing the extension keeps the GDScript reference path available.

[WorldSnapshot](../scripts/world_snapshot.gd) still visits each person and building. It materializes detailed records on demand and compares mutable containers to preserve historical reads. The UI does not call Rust per person. Preview path requests can use the detached navigation instance. UI interaction, preview paths, rendering, initial publication and load are outside this benchmark.

## Verification and replay

14 Rust unit tests passed. Formatting and Clippy passed with warnings denied. 26 headless Godot runs passed 7,296 checks, including four reference-backend runs. The new [core comparison](../tests/native_core_test.gd) covers partial clocks, save and reload, successful discovery, slot changes, same-length route edits, river capacity, staged route invalidation, historical reads, interrupted job claims, grade planning and combat. It also verifies that the three combat calls are instrumented. Godot emitted its macOS certificate-store diagnostic during headless runs and the UI speed test could not open its optional diagnostic log. The test output and benchmark logs were captured separately.

[Day and hourly data](simulation-core-results.json) include input log checksums, phase times, the slowest minutes, water timings, all common digests and call totals. See [the boundary table](benchmarks/native-core-boundary.csv) for per-call totals.

From the game directory, build the release library and run one replay at a time. The last command compares both new logs. Pass a prior 1× log as the optional third argument to compare the control. Keep the map, catalogue and benchmark fixture fixed.

```sh
python3 tools/build_simulation.py
REBIRTH_SIM=rust godot --headless --script tests/native_core_test.gd
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 1 24 > /tmp/rebirth-core-1.log 2>&1
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 > /tmp/rebirth-core-5.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/rebirth-core-1.log /tmp/rebirth-core-5.log
```
