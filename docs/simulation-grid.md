# Shared Rust grid and full-day profile

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**The new build fits 1× on average. It delivers about 2.17× of simulation throughput in the 5× run.** The grid saved 6.07 s of movement work in that run and cut the 06:00 wake-up advance from 958 to 171 ms. Snapshot publication and production are now the two largest phases.

## Separate day replays

| Speed requested | Fresh control | Shared grid | Time saved | Budget | Capacity |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 78.45 s | 68.92 s | 9.52 s (12.1%) | 144 s | 2.09× |
| 5× | 73.41 s | 66.38 s | 7.03 s (9.6%) | 28.8 s | 2.17× |

The [fixture](../tests/benchmark_day.gd) uses the existing generated map, seed 42, a noon start, 1,000 people including drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. It starts 570 people at workplaces and 430 on 12 m routes, then lets the simulation run normally. It does not force continuous freight or combat.

Each timed replay ran in a separate headless Godot 4.6.2 process on macOS arm64 with a release Rust extension and synthetic 60 Hz input. The two controls ran first. The two shared-grid runs followed in the same speed order. Times cover 24 hours of advances including publication. Setup, initial publication, logging, checksums, drawing and UI reads are excluded. Each cell is one observation. The [previous report](simulation-tracking.md) measured the control build at 69.33 s and 68.93 s. That variation makes small timing differences unreliable. Both new comparisons show a roughly 40% reduction in movement time.

| Phase, seconds | Control 1× | Grid 1× | Control 5× | Grid 5× |
| --- | ---: | ---: | ---: | ---: |
| Publication | 16.92 | 16.37 | 15.68 | 15.57 |
| Production and inventory | 13.10 | 13.08 | 12.16 | 12.45 |
| Movement including preparation, repair and write-back | 16.22 | 9.58 | 15.35 | 9.28 |
| Needs dispatch | 6.27 | 6.09 | 6.00 | 5.88 |
| Arrivals and work | 6.89 | 5.66 | 6.67 | 5.64 |
| Needs and warmth | 4.57 | 4.36 | 4.37 | 4.32 |
| Pathfinding including staged searches | 4.15 | 3.57 | 3.52 | 3.54 |

The profiler separates nested route time from movement. The table shows the largest phases. At 5×, production took 0.29 s longer than the fresh control. It changed by less than 0.03 s at 1×. The grid leaves the production rules intact.

### What changed

The [movement adapter](../scripts/native_movement.gd) sends ordered actors, parked motor positions and passive bridge loads. [Rust](../native/src/movement.rs) builds one 4 m grid per supported step and updates it as actors move. The same grid serves initial overlap repair, swept movement and validated pedestrian exits. The old path built a script index, repaired overlaps, built another index in Rust and then updated the script index during write-back.

* The solver keeps the original actor order, seven repair rings and 16 headings. A repair can relocate an idle actor without charging fuel, wear or travel distance. Parked vehicles remain obstacles. Pedestrians and wheelbarrow users can pass through one another. Workers on valid stands stay out of avoidance. Deck loads still include those workers and parked wheelbarrows.
* [Arrivals](../scripts/native_dispatch.gd) compare the current motor positions with the solved positions before borrowing the grid. Live terrain and bridge checks still apply. Driver interruptions invalidate reuse. Spread-out spawns, stale or unsupported cases use the [script checks](../scripts/settler_movement.gd). A missing-building exit now appends the depot to a typed tile list, fixing an existing fallback error found by the exit tests.
* At 5× the script grid and overlap phases previously cost 4.63 s and 1.79 s. Selecting actors and obstacles now costs 2.88 s. Packing, native grid construction, repair and solving together took 4.48 s. Applying movement took 1.92 s.
* One vehicle validation and 289 exit queries replaced repeated proximity index builds. They cost 0.355 ms in total inside the measured calls at 5×. Calls rose from 23,413 to 23,703 at 5× and from 30,325 to 30,615 at 1×. Numeric payload grew by 0.48 MB per day, mostly parked positions. There were no observed callbacks. The [boundary audit](simulation-boundary.md) explains the ownership rules. Inclusive call timings overlap phase totals. Byte counts omit object headers and referenced contents.

### Stalls

| Requested | Median minute | p95 | p99 | Over budget | Worst advance |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 32.0 ms | 103.7 ms | 203.0 ms | 82 of 1,440 above 100 ms | 1,256 ms at 07:31 |
| 5× | 32.7 ms | 91.8 ms | 222.0 ms | 1,440 of 1,440 above 20 ms | 1,919 ms at 22:01 |

Times of day label the end of the advance. At 06:00 the arrivals phase alone fell from 786 to 13 ms at 1× and from 776 to 20 ms at 5×. The entire advance went from 943 to 118 ms at 1× and 958 to 171 ms at 5×. The 18:01 water rush took 238 and 219 ms respectively.

Peak stalls remain a risk. At 22:01, 746 requests triggered 689 searches at each speed. The 5× advance spent 929 ms on routing, 326 ms on publication and 185 ms on dispatch. The same advance took 491 ms total at 1×. At 07:31 the 1× run was slower. One sample at each speed cannot isolate the reason for this variability.

## Production

A separate 5× replay with `--profile-work` measured 13.29 s for production, including instrumentation. The [production loop](../scripts/world_state.gd) and [factory adapter](../scripts/native_factory.gd) time successive stages. Percentages use the 13.28 s of named intervals. The remaining 9 ms sits outside those intervals. Timers add overhead, particularly at high call counts.

| Stage | Seconds | Share |
| --- | ---: | ---: |
| Site checks, recipe eligibility and special cases | 6.206 | 46.7% |
| Worker attendance, tools, speed and skills | 2.734 | 20.6% |
| Recipe registration, crew lookup and order inputs | 1.588 | 12.0% |
| Applying workers and status | 1.185 | 8.9% |
| Comparing and packing orders | 0.640 | 4.8% |
| Crew index and stock catalogue | 0.330 | 2.5% |
| Saving site status and ordering buildings | 0.300 | 2.3% |
| Checking status changes | 0.196 | 1.5% |
| Native production ledger | 0.060 | 0.45% |
| Applying completions | 0.028 | 0.2% |
| Reconciling stock | 0.010 | 0.1% |

The loop visited **748,800 buildings**, queued **449,280 orders** and examined **472,082 crew candidates**. Only **7,046 ordered input rows (1.57%)** differed from their cached slots, including initial submissions. There were 229 completions. The other orders still require simulation. Workers can accrue progress, consume stock and change the outcome for later sites even if their prepared inputs match.

The first stage includes construction, support buildings, modules and eligibility checks before a normal order enters the queue. Its full cost is an upper bound on what could be saved there. The timed 5× run spent only 75 ms across 1,440 native production calls. Making the arithmetic faster would leave nearly all the cost in place.

## Snapshot publication

| Publication cost | Timed 1× | Timed 5× |
| --- | ---: | ---: |
| People and staffing | 8.75 s | 8.28 s |
| Buildings | 2.88 s | 2.75 s |
| World setup and fields | 2.12 s | 2.01 s |
| Frontier and research | 0.71 s | 0.70 s |
| Indexes and field assembly | 0.12 s | 0.11 s |
| Outside the five capture intervals | 1.78 s | 1.72 s |

The remainder includes the surrounding session work and replacing the previous snapshot. The diagnostic run keeps that snapshot alive for comparison, which shifts some release cost outside the timer. Use the timed replays above for totals. Inside the world interval, the diagnostic measured 364 ms for resources, 237 ms for water tiles, 183 ms for stock and 128 ms for terrain heights over the day.

The [observer](../tests/benchmark_day.gd) compared consecutive detached snapshots after each timed advance. It resolved native pose offsets locally, leaving the lazy views untouched. Source tracking skipped 285,896 person samples. Of 1,154,104 sampled rows, 158 reused the same row. Among 1,153,946 replacements, only 29 were equal across the compared value groups. The four packed per-minute clock columns are stored separately in each snapshot. The observer compares the timer row and its slot, so a reused row can still show a different clock.

| Most common combinations of changes | Person rows |
| --- | ---: |
| Pose, activity or timers, work history and practice | 351,082 |
| Work history alone | 243,902 |
| Pose and route | 232,487 |
| Activity or timers alone | 176,514 |
| Pose, history and route | 70,959 |

Across combinations, 697,377 replacements (60.4%) included work history and 365,446 included practice. Pose changed in 707,542 rows, including working animation and next waypoint changes. These counts overlap. They tell us how often fields changed. The cost of each combination still needs measuring. Of 748,800 building rows, 550,407 reused the previous object, 196,328 changed only operating fields, 1,863 changed both operations and containers and 202 changed containers alone. Native publication handled 704,050 variable-size person records and 2,065 building records.

### Where to spend the next optimisation effort

1. Cache static recipe and building eligibility checks and update worker inputs at the source. Invalidate on recipe, research, capability, assignment, attendance, tool, health or skill changes. Keep the ordered stock and progress pass, special buildings, pump flushes and same-minute completions intact. Verify changes against a full recomputation before removing the old checks.
2. Give work history and practice their own immutable snapshot storage. Preserve exact per-minute decisions and historical reads. Start with history-only replacements and profile the mixed animation and work rows separately. Another broad equality check would have caught only 29 equal replacements.
3. Profile the bursts at 22:01 and 07:31 across repeated runs. Separate route search, ordered dispatch and snapshot release costs. Preserve reservation order when testing reuse of route work.

At 5× the remaining gap is **37.58 s**, requiring 56.6% less compute time or 2.30 times the measured throughput. Even subtracting all publication and production would leave 38.36 s, still 9.56 s over budget. Reaching 5× will also require reducing other work.

## Verification and evidence

The two timed speeds and both fresh controls matched at **24 hourly state digests** including the final state. All **1,440 non-timing minute counter sets** also matched. Each run published 1,440 snapshots and used 1,440 native movement steps, 35,650 path requests, 27,361 cache hits and 8,289 native searches. None had pending time. The earlier source-tracking replay has the same hourly checkpoints.

The two extra 5× replays also matched. The `--verify-publication` run rebuilt **1,440,000 person records** from live settlers without reusing previously captured fields. It checked the stored fields, resolved poses and counted staffing independently at every minute. Lazy presentation caches are excluded. The hourly digest covers the [benchmark state record](../tests/benchmark_day.gd), including people, vehicles, buildings, inventory, ongoing routes, combat and map changes. Equality applies to this fixture and the recorded checks. The replay hashes the full recorded state hourly and compares counters between checkpoints.

All 22 Rust unit tests passed, as did Clippy with warnings treated as errors. The 33 headless Godot test runs completed with 10,409 counted checks and a street mesh assertion suite. The movement comparison covers overlaps, traffic, bridges, fuel, combat, workplaces and exits. Godot also logged its macOS certificate lookup message and a warning about the optional session log in the speed UI test. All benchmark and test output files were captured separately.

Final SHA-256 `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a`.

[Reproduction commands](../native/README.md) · [Strict comparison](../tests/compare_days.gd) · [Differential movement tests](../tests/native_simulation_test.gd) · [Machine-readable results](simulation-grid-results.json)

See the [boundary counts](benchmarks/shared-grid-boundary.csv) for all six replays.
