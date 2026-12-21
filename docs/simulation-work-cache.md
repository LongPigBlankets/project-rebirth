# Production caching, work snapshots and route stalls

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**At 5× the new build ran the day in 57.72 s against a 28.80 s budget.** This is about 2.49× of headless throughput. The requested 1× fits on average. Some advances can still freeze a frame for much longer than its budget.

## Matched replays

The [benchmark](../tests/benchmark_day.gd) ran one speed per headless Godot 4.6.2 process on macOS arm64 with a release Rust extension. Each process simulated 24 hours from noon with 60 Hz input, the existing map, seed 42, 874 deposits, 1,000 people including drivers, 200 pickups, 30 lorries and 520 buildings. Initially 570 people occupy work stands and 430 have 12 m routes. The simulation then makes normal decisions. The fixture does not force sustained freight or combat.

| Requested speed | Control | New | Change | Budget | Capacity |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 65.14 s | 67.78 s | +4.0% | 144.00 s | 2.12× |
| 5× | 72.42 s | 57.72 s | −20.3% | 28.80 s | 2.49× |

The 1× run got slower overall despite a 4.07 s reduction in production time. Movement, routing, arrivals and other phases took longer in that run. The 5× run saved 14.69 s across the day. This leaves 28.92 s to remove for sustained 5×, about half the remaining compute time. These single-run differences include substantial timing variability. The control and new build executed the same path requests and produced the same recorded outcomes.

The main comparison uses a frozen copy of the goods catalogue that includes ceramics. That entry appeared in the shared workspace during the first comparison. An hour of detailed comparison located the discrepancy in the stock dictionary. The controls were rerun with the same updated inputs. Later unrelated catalogue edits, including welding equipment, are outside the frozen fixture. No catalogue files were changed by this optimisation.

I repeated the comparison using the original catalogue from the [shared grid run](simulation-grid.md). Its 1× result moved in the opposite direction. Production time and the people portion of publication fell across both speeds and both catalogues. Use those repeated changes and the work counts to judge the optimisation. The total-day differences are more sensitive to stalls.

| Original catalogue | Day | Production | People and staffing | Publication |
| --- | ---: | ---: | ---: | ---: |
| Control 1× | 66.55 s | 12.42 s | 8.34 s | 15.71 s |
| New 1× | 55.47 s | 6.79 s | 5.92 s | 12.47 s |
| Control 5× | 67.07 s | 12.62 s | 8.45 s | 15.83 s |
| New 5× | 54.81 s | 6.78 s | 5.80 s | 12.34 s |

Timing covers advances and publication. Setup, the initial snapshot, log writing, hashes, UI queries and drawing are outside the timer. Capacity is 144 seconds divided by measured compute time. The benchmark runs as quickly as possible and does not measure rendered frame rate.

| Seconds per day | Control 1× | New 1× | Control 5× | New 5× |
| --- | ---: | ---: | ---: | ---: |
| Snapshot publication | 15.08 | 15.16 | 16.96 | 13.10 |
| ↳ People and staffing, included above | 8.09 | 7.15 | 8.84 | 6.29 |
| Movement including grid and write-back | 9.01 | 10.97 | 9.88 | 9.22 |
| Production and inventory | 12.38 | 8.31 | 13.59 | 7.13 |
| Needs dispatch | 6.14 | 6.97 | 6.72 | 6.16 |
| Arrivals and work | 5.40 | 6.74 | 6.30 | 5.73 |
| Routing including staged searches | 3.22 | 4.37 | 3.66 | 2.98 |

| Requested | Median minute | p95 | p99 | Over budget | Worst advance |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 32.8 ms | 96.8 ms | 222.4 ms | 65 of 1,440 above 100 ms | 2,706 ms at 22:01 |
| 5× | 29.1 ms | 83.2 ms | 236.5 ms | 1,419 of 1,440 above 20 ms | 928 ms at 06:01 |

## What changed

### Production

The [Rust factory](../native/src/factory.rs) caches the catalogue eligibility result for each building kind and selected recipe. It compares the complete ordered inputs, including capability levels, labour requirements, emissions and supported goods. The [adapter](../scripts/native_factory.gd) prepares those inputs once per distinct selection per pass. Different selections can still run in priority order. Building condition, construction, research, mode, stock, local buffers and completion effects stay live. An earlier site can still unlock a recipe or take the last input before the next site.

A changed order now computes its eligible worker indices and joint rate in Rust. Matching orders reuse them. The adapter checks the site, walls, recipe, crew order, identity, revisions, motion and mutable skills and combat state before reusing worker inputs. Production still advances every minute. The [reference loop](../scripts/world_state.gd) remains available.

* Across 748,800 building visits the factory handled 449,280 regular orders, including 7,046 new or changed input rows and 229 batch completions.
* It reused inputs for 376,859 of 472,082 crew candidates (79.8%). The verification replay independently recomputes cached worker inputs on every hit.
* The isolated 5× production diagnostic spent 2.55 s on site checks and special cases, 1.75 s on attendance and skills, 1.40 s on order inputs and 1.18 s applying workers and status. Those four stages account for 84% of the 8.25 s instrumented production phase. The native ledger took 56 ms. The diagnostic timers add overhead. Use the uninstrumented pair for the day comparison.

### Publication

The [work frame](../native/src/publication.rs) has two independent columns per roster slot. The [session](../scripts/simulation_session.gd) coalesces writes to a work interval or practice log before each publication. Rust makes a private copy of each changed container and shares unchanged values between snapshots. A detail query reads the correct generation even if the same person row spans many minutes. A roster change or an explicit publish rebuilds the columns from the current actors. Saves and the timing of practice, work-hour calculations and daily awards are unchanged.

The number of sampled person rows fell from **1,154,104 to 910,555** per day. That removes 243,549 samples (21.1%). Unchanged general rows can still carry clock, interval or practice changes in separate storage. The observer compares actual history and practice values across generations. It also handles the first transition from inline script records to a native frame.

There is a cost at the language boundary. At 5× the observed call count rose from 23,703 to 36,070. Numeric traffic increased from 177.46 to 184.48 MB. The new build made 11,520 eligibility calls and 1,440 work publications. General mutable person records submitted for detachment fell from 704,050 to 8,268. The work journal carried 1,063,453 individual column edits. A column edit is smaller in scope than a whole person row. The 5× timed run spent 33 ms inside eligibility calls and 738 ms in work publication. Inclusive boundary times overlap the phase totals. Byte counts exclude referenced contents, strings and object headers. See the [writer rules](simulation-boundary.md#adding-simulation-fields).

## Stall profile

The times label the **end** of the advance. For example, bedtime dispatch starts at 22:00 and appears in the 22:01 row. The table uses the two timed runs. All requests include movement detours. Action counts come from separate diagnostics.

| Advance | 1× total | 5× total | Routes at 5× | Publication at 5× | Requests | Searches |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 22:01 | 2,706 ms | 483 ms | 366 ms | 16 ms | 746 | 689 |
| 06:01 | 588 ms | 928 ms | 179 ms | 47 ms | 316 | 289 |
| 07:01 | 322 ms | 304 ms | 13 ms | 11 ms | 323 | 239 |
| 07:31 | 315 ms | 256 ms | 138 ms | 19 ms | 340 | 270 |

**22:01.** The bedtime check ran for 782 people. Of those, 312 ended the dispatch seeking sleep, 99 on cart jobs and 371 on work. The entire bedtime action, including resumed jobs, made 411 requests to 151 destinations. There were 399 distinct origin and destination pairs, 399 searches and 12 hits. Movement added 257 detour requests including 212 searches. The vehicle phase added 78 short requests. The isolated 5× probe attributed 229 ms to bedtime paths and 144 ms to movement paths. It measured 2.9 ms releasing the prior snapshot. The timed 1× outlier had identical request counts but spent 1,404 ms on paths and 247 ms publishing. Several other phases also slowed down. This profile cannot attribute the full outlier to a single algorithm.

**07:31.** Sleep recovery ran for 577 people. It accounted for 286 requests to 48 destinations, 246 new searches and 40 hits. Movement added 42 requests and the other actions added 12. Recovery paths cost 125 ms in the 5× probe. Publication in that probe rose to 136 ms, including 84 ms for people and 27 ms releasing the prior generation. The two timed publications took 30 and 19 ms. This cost varies even when the state and amount of route work agree.

**06:01 and 07:01.** The worst advance in the timed 5× run was the morning water rush. At 06:01, 283 settlers each selected a different access point, 73 at storage and 210 at the river. Choosing sources cost 584 ms, of which 506 ms were spent checking storage and building the list of access points. Water paths cost 176 ms. At 07:01 another 145 water requests cost 227 ms in selection and just 3 ms in pathfinding. These figures are nested within the total advance.

### Next experiments

1. In [water access](../scripts/water_access.gd), keep counts of existing claims per store for each ordered service pass and reuse each store's access tiles. Update counts on each claim, release or change of source, excluding the requesting settler's own prior claim. Preserve the storage-first tie rule. The current storage stage includes repeated scans of all people for each candidate store, plus access tile construction. Its timing is an upper bound on the possible saving.
2. For bedtime and sleep recovery, group eligible tent entries by connected region, preserving their order. Try staging paths only once the exact reservations are known. Keep live fallbacks for failed routes and resumed cart jobs. Compare exact waypoint sequences and route cache order. An ordinary pair cache already hits just 12 times in the 411 bedtime requests. Repeated destinations alone cannot justify reusing a path.
3. Keep vehicle detours ordered while profiling their search work separately. The occupancy grid changes during movement. Precomputing those routes against an earlier grid could change who gets through.

These are profiling recommendations. The new build keeps the existing sleep, water, movement and reservation decisions.

## Verification

[Strict comparisons](../tests/compare_days.gd) cover all 24 hourly state hashes and 1,440 sets of non-timing minute counters. The state hashes include people, vehicles, routes, buildings, inventories, map changes, research and combat. Every timed day completed 1,440 native movement steps, 1,440 publications, 35,650 path requests, 27,361 cache hits and 8,289 native searches with zero pending time. The hashes check full recorded state hourly. Between checkpoints the comparison covers counters.

The updated-catalogue final SHA-256 is `9ce0ad6ad57d74ea7623501ce0b97fa7c7c907f38f804adfb0500cb5a7c6eb70`. The original-catalogue comparison uses the [shared grid checkpoints](simulation-grid-results.json) ending in `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a`.

A separate 5× verification replay compared 1,440,000 freshly sampled actor records including both work columns and recomputed staffing for every minute. All 24 Rust tests passed. Clippy passed with warnings treated as errors. The 37 headless Godot test runs completed 10,638 counted checks and a street mesh assertion suite. These included [held snapshot and cache invalidation tests](../tests/native_core_test.gd). The host logged its macOS certificate lookup message and the speed UI test could not open an optional session log. The replay and test outputs were saved separately.

The timed pairs ran separately from the diagnostics. The isolated 5× stall probe measured 22:01 and 07:31. A 1× probe added 06:01 and 07:01 and counted native movement paths directly. The 5× movement counts are the total less the paths observed in script. The 1× probe confirmed that breakdown. The isolated production diagnostic supplies stage timings. A corrected observer compares actual values when switching from inline work records to Rust storage. Its replay supplies the change counts. Only counts are used from diagnostic replays that ran alongside other checks.

[Reproduction commands](../native/README.md) · [Machine-readable results](simulation-work-cache-results.json) · [Boundary measurements](benchmarks/work-cache-boundary.csv)
