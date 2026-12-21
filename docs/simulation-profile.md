# Full-day GDScript profile

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

This report covers the GDScript implementation. The [native extension results](simulation-native.md) include both Rust builds and the same GDScript comparison.

The simulation reached the next noon with 1,000 settlers, 200 pickups, 30 lorries and 520 buildings. All 24 hourly state digests matched across the new 1× and 5× runs and the pre-change 1× control. Every run published 1,440 snapshots and ended with zero time pending. Both requested speeds missed their budgets.

| Run | Time budget | Time measured | Achieved speed | Target reached | Speedup needed | Longest advance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Before, 1× | 144.0 s | 397.9 s | 0.362× | 36.2% | 2.76× | 15.99 s |
| After, 1× | 144.0 s | 380.1 s | 0.379× | 37.9% | 2.64× | 10.41 s |
| After, 5× | 28.8 s | 322.7 s | 0.446× | 8.9% | 11.21× | 12.03 s |

At 1×, one wall second represents 600 game seconds. The 5× setting requests the same simulated day in one fifth of the time. The replay feeds synthetic 60 Hz calls without sleeping. Timings cover the calls to advance the simulation and publish snapshots. Map creation, the first snapshot, hashing, rendering and UI queries are outside the timer.

## What changed

* Snapshot publication shares unchanged settler and building fields, samples motion and progress, and freezes changed containers. Most UI helpers build their detached objects on first use.
* Route searches share a graph of legal edges, connectivity labels and up to 4,096 cached results. A traffic detour can reuse a result only when the endpoints and temporary blockers match. Water searches reuse spatial groups while preserving storage priority, bank order and reservations.

| Cost | Before 1× | After 1× | Change at 1× | After 5× |
| --- | ---: | ---: | ---: | ---: |
| Publication | 110.6 s | 72.9 s | 34.1% lower | 58.8 s |
| Path calls | 92.6 s | 50.5 s | 45.4% lower | 42.5 s |
| Other work | 194.8 s | 256.7 s | 31.8% higher | 221.4 s |
| Total | 397.9 s | 380.1 s | 4.5% lower | 322.7 s |

Each optimized run made 35,650 path calls, including 27,361 cache hits (76.7%). Of those hits, 25,705 reused traffic detours. A* ran 8,289 times. The control recorded 35,788 path calls including its own cache hits. It did not count actual searches. Checking connectivity can avoid a path call entirely.

At the measured rates, the rest of the simulation alone took 256.7 s at 1× and 221.4 s at 5×. Even eliminating the entire path and publication cost would leave more work than either budget allows.

## Where time went

| Section | 1× seconds | 1× share | 5× seconds | 5× share |
| --- | ---: | ---: | ---: | ---: |
| Movement and collisions | 161.24 | 42.4% | 143.96 | 44.6% |
| Snapshot publication | 72.89 | 19.2% | 58.85 | 18.2% |
| Path calls | 50.52 | 13.3% | 42.52 | 13.2% |
| Needs and services | 29.37 | 7.7% | 21.19 | 6.6% |
| Production and industry | 27.40 | 7.2% | 22.74 | 7.0% |
| Tick preparation | 24.52 | 6.5% | 21.26 | 6.6% |
| Skill updates | 5.23 | 1.4% | 4.99 | 1.5% |
| Vehicles | 3.30 | 0.9% | 2.85 | 0.9% |
| Priorities | 2.31 | 0.6% | 2.00 | 0.6% |
| Combat checks | 2.57 | 0.7% | 1.74 | 0.5% |
| Frontier and ground wear | 0.45 | 0.1% | 0.37 | 0.1% |
| Clock and hourly work | 0.17 | 0.0% | 0.17 | 0.1% |
| Unattributed | 0.13 | 0.0% | 0.11 | 0.0% |

The replay subtracts nested navigation calls from each section. Path time includes cache checks, building the shared graph and retrieving cells. Choosing destinations and turning cells into waypoints stay with the caller. Preparation checks site indexes, deposits, research, discoveries and bridge changes. Unattributed time includes the session wrapper and timer overhead.

### Movement, services and production

These are subdivisions of the previous table. Shares still use the entire run.

| Section | 1× seconds | 1× share | 5× seconds | 5× share |
| --- | ---: | ---: | ---: | ---: |
| Movement grid | 5.76 | 1.5% | 4.42 | 1.4% |
| Overlap repair checks | 2.89 | 0.8% | 2.51 | 0.8% |
| Open walk checks and travel | 28.98 | 7.6% | 25.27 | 7.8% |
| Short steps and collision handling | 123.62 | 32.5% | 111.75 | 34.6% |
| Needs dispatch and reservations | 10.74 | 2.8% | 6.84 | 2.1% |
| Needs, warmth and support | 8.37 | 2.2% | 6.17 | 1.9% |
| Arrivals, services and work | 10.27 | 2.7% | 8.18 | 2.5% |
| Crews and production | 24.33 | 6.4% | 19.95 | 6.2% |
| Industry and animation state | 3.07 | 0.8% | 2.79 | 0.9% |

The short-step loop took 76.7% of movement time at 1× and 77.6% at 5×. It handles traffic, slopes, bridge crossings and stalled travellers. The next useful measurement would separate the cost of stalled retries from successful movement, terrain checks and collision queries. The current counters cannot attribute that entire loop to collisions.

## Hourly checks

The slowest simulated hour ended at 22:00 at 1× and 23:00 at 5×. Counts show the state at the end of each hour. Travellers on a water task can appear in both columns.

| Hour | Clock | Before 1× (s) | After 1× (s) | After 5× (s) | Moving | Water tasks | Indoors | Producing | All three states |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 13:00 | 14.11 | 9.63 | 14.29 | 200 | 0 | 0 | 285 | Match |
| 2 | 14:00 | 7.64 | 11.40 | 7.12 | 197 | 0 | 0 | 285 | Match |
| 3 | 15:00 | 7.65 | 7.08 | 9.71 | 157 | 0 | 0 | 285 | Match |
| 4 | 16:00 | 7.36 | 6.20 | 6.71 | 122 | 0 | 0 | 285 | Match |
| 5 | 17:00 | 7.40 | 8.09 | 5.80 | 77 | 0 | 0 | 285 | Match |
| 6 | 18:00 | 4.90 | 4.79 | 6.36 | 21 | 0 | 0 | 285 | Match |
| 7 | 19:00 | 25.38 | 20.60 | 13.44 | 626 | 766 | 0 | 0 | Match |
| 8 | 20:00 | 15.90 | 14.48 | 13.18 | 702 | 487 | 0 | 34 | Match |
| 9 | 21:00 | 23.72 | 28.27 | 15.76 | 606 | 262 | 0 | 58 | Match |
| 10 | 22:00 | 19.81 | 33.20 | 20.02 | 479 | 218 | 0 | 115 | Match |
| 11 | 23:00 | 40.76 | 31.33 | 34.20 | 583 | 189 | 69 | 159 | Match |
| 12 | 00:00 | 14.83 | 13.22 | 14.01 | 438 | 157 | 143 | 193 | Match |
| 13 | 01:00 | 21.12 | 20.38 | 17.86 | 458 | 212 | 220 | 130 | Match |
| 14 | 02:00 | 15.44 | 14.12 | 11.26 | 393 | 164 | 273 | 130 | Match |
| 15 | 03:00 | 20.63 | 12.81 | 14.92 | 436 | 201 | 288 | 88 | Match |
| 16 | 04:00 | 15.91 | 17.50 | 14.68 | 447 | 151 | 289 | 78 | Match |
| 17 | 05:00 | 12.98 | 18.74 | 10.56 | 351 | 126 | 289 | 135 | Match |
| 18 | 06:00 | 22.22 | 19.31 | 15.51 | 531 | 109 | 0 | 144 | Match |
| 19 | 07:00 | 24.94 | 26.01 | 17.40 | 557 | 193 | 0 | 172 | Match |
| 20 | 08:00 | 23.14 | 21.16 | 19.32 | 613 | 138 | 15 | 12 | Match |
| 21 | 09:00 | 15.03 | 9.35 | 11.18 | 366 | 118 | 147 | 40 | Match |
| 22 | 10:00 | 15.16 | 15.60 | 11.80 | 218 | 61 | 204 | 50 | Match |
| 23 | 11:00 | 10.69 | 8.30 | 8.91 | 181 | 58 | 230 | 51 | Match |
| 24 | 12:00 | 11.19 | 8.53 | 8.72 | 183 | 70 | 240 | 59 | Match |

The last SHA-256 digest was `2a67c127849c09071ebd176ea46f127dac56772df224bf95ab8d3ea299ce9355`. The [raw results](simulation-profile-results.json) contain every digest, activity count and timing bucket. The digest covers the recorded simulation clock, people, paths, buildings, production, stock, vehicles, frontier, combat, research, resources, terrain, traffic and events. This comparison checks hourly state, including the final state. It cannot establish equality between checkpoints or for every other map and workload.

## Reproduction and limits

Use the [verification commands](simulation-boundary.md#verification) to run the [day replay](../tests/benchmark_day.gd) and [compare logs](../tests/compare_days.gd). The generated map uses seed 42 and contains 874 deposits. Initially 570 people have workplace assignments and 430 start 12 m trips, including all 230 drivers. Normal simulation decisions follow. The workload has no enemies or continuous forced freight dispatch.

The measurements used Godot 4.6.2 headless on a Mac17,9 with 18 logical CPUs and 24 GiB of memory. The pre-change control and the two profiled runs ran in separate processes, in sequence. The two profiled runs used the same copied scripts and data while unrelated catalogue edits continued in the workspace. Catalogue hashes are recorded in the results file. The [older replay](simulation-day.md) ran both speeds concurrently with different catalogue data.

Each timing is a single wall-clock sample on a shared machine. Load varied, so the before/after differences include scheduling noise, and differences between speeds should not be interpreted as different simulation workloads. Profiling is enabled only in the new replay. No frames were rendered.
