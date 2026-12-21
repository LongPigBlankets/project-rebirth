# Full-day simulation throughput

## Review build on the main catalogue

Two separate headless replays on the catalogue from main at `88e9d65` took **29.757 s at 1×** and **29.220 s at 5×** for simulation and publication. The 5× sample missed the 28 s goal and exceeded the 28.8 s real-time budget by 0.420 s. Both speeds produced the same state at all 24 hourly checkpoints and identical non-timing counters for all 1,440 minutes. The [review results](benchmarks/review-results.json) include both measurements and hourly digests. A separate 5× replay with `--verify-publication` checked fresh records against the published snapshots and matched the timed runs at every checkpoint. Verification overhead is excluded from the two timings.

The earlier measurements below used a development catalogue that included separate goods and grade changes. The digest includes the full stock dictionary, including zero-quantity goods. With that earlier catalogue restored in a separate checkout, the review build reproduced all 24 original hourly hashes and 1,440 minute counters. These runs do not isolate the cause of the timing difference.

## Development measurements

The median of four 5× replays was **24.824 seconds**. Each process started the same noon-to-noon workload from scratch. They ranged from 24.636 to 24.853 seconds. The median leaves 3.98 seconds in the game's 28.8-second day at 5×, or 2.30 ms per 60 Hz input on average. Rendering and opening UI panels still need their own measurements.

The [benchmark](../tests/benchmark_day.gd) ran headless with the release Rust extension on macOS arm64, Godot 4.6.2, seed 42 and the existing generated map. The 1,000 settlers include drivers for the 200 pickups and 30 lorries. The fixture contains 520 buildings and 874 deposits. The simulation processes normal work and service decisions. These measurements cover this map and workload. They do not establish performance on the proposed 10 km × 20 km map, under combat or with a full-time freight workload.

## Timed runs

| Run | Simulation + publication | Capacity | Minutes over budget | Median minute | p95 | Peak |
|---|---:|---:|---:|---:|---:|---:|
| Original 1× | 34.264 s | 4.20× | 6 | 21.42 ms | 37.22 ms | 293.08 ms |
| Original 5× | 33.614 s | 4.28× | 1,040 | 20.89 ms | 36.74 ms | 289.88 ms |
| Final 1× | 24.717 s | 5.83× | 3 | 15.55 ms | 29.93 ms | 255.30 ms |
| Final 5× A | 24.636 s | 5.85× | 150 | 15.53 ms | 29.64 ms | 253.07 ms |
| Final 5× B | 24.809 s | 5.80× | 155 | 15.65 ms | 29.90 ms | 256.53 ms |
| Final 5× C | 24.853 s | 5.79× | 154 | 15.67 ms | 29.94 ms | 247.82 ms |
| Original 5× recheck | 30.990 s | 4.65× | 532 | 19.23 ms | 34.83 ms | 308.00 ms |
| Final 5× recheck | 24.838 s | 5.80× | 151 | 15.69 ms | 29.88 ms | 256.96 ms |

Each timed replay was run separately. The day metric includes the clock, simulation and snapshot publication. It excludes scene setup, initial publication, hashing, log I/O, drawing and UI reads. The minute budget is 100 ms at 1× and 20 ms at 5×. The harness feeds simulated frame deltas as fast as possible.

Performance shifted across the session. The final back-to-back control and optimized builds took 30.990 and 24.838 seconds, respectively, a **19.9% reduction**. Use this pair to estimate the improvement. The initial control alone implies a larger saving. Across 18 CPU samples during the recheck, the machine averaged 93.5% idle with zero sampled swap-outs. The final observer also attributes packed travel calls when the optional trace is enabled. The simulation code and binary are identical in all four final runs.

## Changes and measurements

These are successive standalone 5× trials. Individual differences include normal machine variation.

| Trial | Day | What changed |
|---|---:|---|
| Original | 33.614 s | Previous release and fixed catalogue |
| Combined [actor step](../native/src/lib.rs) | 32.362 s | Rust uses ordered movement results directly for uphill effort and arrival decisions. Combat and standalone motion keep separate clocks. Half-hour drains and service interruptions replan using live state. |
| [Production](../native/src/factory.rs) | 31.518 s | Retain site orders, crew qualification and progress. Recheck stock every minute. Consecutive unchanged blocked sites share one skip count. |
| Packed travel and early route preview | 31.522 s | Only 1 of 200 predictions was used. The first 26 idle people collected goods and displaced later destinations. |
| [Stage after pickup claims](../scripts/native_dispatch.gd) | 28.731 s | A paired repeat measured 29.364 s before routing changes and 28.820 s after. Actual arrivals and requests still decide all reservations and FIFO admission. |
| [Retain paths in snapshots](../native/src/view.rs) | 27.329 s | Share immutable native waypoints with a captured cursor, resolve on read and honor post-step overrides. Skip rebuilding the default stock catalogue in detached queries. A repeat took 27.508 s. |
| [Collision grid](../native/src/movement.rs) | 26.826 s | Directly index the existing 4 m cells on compact maps, reuse touched bins and fall back to sparse cells for large maps and outliers. Collision rules and actor order are unchanged. |
| [Location checks](../scripts/world_lookup.gd) | 25.815 s | Track site revisions, actor position and stand membership. Recheck changed walls, capacity, assignments and availability. |
| [Routine dispatch](../scripts/world_state.gd) | 24.636 s | Handle no-op and bottle checks without the general service interpreter. Keep live stock, supply access and the rotating actor order. |

## Remaining bottlenecks

| Seconds per 5× day | Original recheck | Final recheck |
|---|---:|---:|
| Movement and input preparation | 5.735 | 5.599 |
| Snapshot publication | 6.141 | 4.913 |
| Production | 4.024 | 3.020 |
| Needs and warmth after movement | 2.522 | 1.701 |
| Service dispatch | 2.854 | 1.687 |
| Arrivals and work | 2.337 | 1.482 |
| Industry and site poses | 1.305 | 1.195 |
| Skills | 1.015 | 0.971 |
| Vehicles | 0.978 | 0.876 |
| Demand and staged routing | 1.775 | 1.446 |

The combined movement phase now includes clock inputs and most arrival planning. Routing includes the measured search time for native detours. The separate work profile found 1.39 s in movement input preparation and 0.98 s in vitals inputs. Sampling people and staffing took 1.91 s and building rows took 1.36 s. These diagnostic timers overlap the phase totals. A future throughput pass could keep these inputs together in the native roster and use explicit overrides for script commands.

**The day target is an average.** In run B, 155 minutes exceeded 20 ms and three simulated hours exceeded 1.2 seconds. The slowest advance was 22:01 at 256.53 ms. The trace saw 300 staged bed searches used and 257 ordered detour requests, including 212 searches taking about 126 ms. Earlier vehicles alter later obstacles, so speculative reuse would require matching the actual obstruction set. The 12:16 advance took 87.98 ms in run B and used all 174 staged rest searches in the trace. The 18:01 water wave used all 708 staged searches. No simulation minutes were dropped.

## Boundary audit

The 5× call count fell from 29,198 to **26,432**. Numeric traffic changed from 201.47 to **200.85 MB**. Packed 3D travel points are larger than cell IDs. They avoid constructing a tile array and converting it again in GDScript. Counts cover observed gameplay calls, with results included on the same call. Numeric byte counts exclude allocator overhead, nested records and string storage. They describe the logical payload. The physical copying cost depends on storage ownership.

* Travel accounts for 8,303 requests, with 8,284 packed trips and 19 tile queries. Of these, 3,471 came from dispatch, 2,992 from arrivals and work, 1,008 from priorities and 832 from vehicles. The first two include 2,273 water-related requests. The separate 2,501 live water choices took about 11 ms in run B. The calls preserve ordered access to stores and banks.
* There were 1,440 combined actor calls. Only the 48 half-hour boundaries required separate arrival plans in this fixture. The combined calls accounted for 22.29 MB in and 93.26 MB out, including the detachable clock frame. Their inclusive time was 1.29 s in run B. This leaves much of the movement-phase time in preparing and applying results.
* The production ledger ran 1,440 times, taking 31 ms in run B. The work replay queued 449,280 orders, refreshed 7,046, reused 390,375 worker checks and recorded 229 completions. The ledger still reevaluates inputs in priority order after each stock change.
* The work journal published 1,063,453 variable-size records in 1,440 calls. The native view used 323,349 solved poses. The next cost to investigate for smoother frames is ordered vehicle detours at bedtime.

## Equivalence and artifacts

The [strict comparison](../tests/compare_days.gd) checks every recorded state hash, hourly activity count and route count plus every non-timing minute counter. The 1×, 5× and control days matched at all 24 checkpoints and 1,440 minutes, with 1,440 publications and zero pending time. All had 35,650 path requests, 27,361 cache hits and 8,289 native searches. The separate ordered route trace matched the original directions, waypoints and cache results. Native detours are counted separately.

* Final state SHA-256 `6dfee68684fa82d45a3379f709d2da22d9440c279d3b121796d1e98d4abca41e`
* Ordered script path SHA-256 `6572ea99f118af89572dc2bb98dcc34c47c2f7035b9cc6d4b4e6930c93f3086d`

A separate verification replay compared 1,440,000 actor records and 748,800 building records against fresh captures, plus work and skill histories, staffing, crews, worker inputs, 2,976,000 decision results and 2,501 live water selections. The observed hourly peaks were 766 settlers seeking water, 289 sleeping and 285 buildings producing. These tests cover the measured scenario and the targeted edge cases in the test suites.

Rust formatting, Clippy with warnings denied, 33 Rust tests and 9,238 checks across 25 headless Godot suites passed. The foot-traffic save/load test needed write access to Godot's user data directory. A system certificate lookup warning appeared in sandboxed logs. The comparator tolerates that warning. The verified logs contain no script errors or Rust panics.

See [structured results](simulation-throughput-results.json), [per-call audit](benchmarks/throughput-boundary.csv) and [build and replay instructions](../native/README.md#verification). Run B is `service/repeat` and the paired recheck uses `base/late` and `audit/day5`. Detailed profiling and exhaustive comparisons were separate from the timed runs.
