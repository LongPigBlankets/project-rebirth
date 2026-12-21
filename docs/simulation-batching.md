# Sleep route batching and remaining GDScript costs

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

The new planner stages route searches for groups of settlers at bedtime and during exhaustion recovery. **All 545 staged sleep searches were used.** Across the two busiest sleep advances together, path work fell at both speeds. Full days took longer in all three timed comparisons. These measurements support keeping route batching for local stalls. They give no evidence that batching alone closes the 5× gap.

## Full-day replay

Each process used the same frozen catalogue, normal map, seed 42, noon start and 60 Hz time input. The [fixture](../tests/benchmark_day.gd) has 1,000 people including drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. It starts 570 people at work stands and 430 on 12 m trips. There is no forced continuous freight or combat. The headless timings on macOS arm64 with Godot 4.6.2 and a release Rust extension include simulation and publication. Setup, the first snapshot, logging, hourly hashing, UI and rendering are outside the timer.

| Speed | Control | Batched | Change | Budget | Batched capacity |
|---|---:|---:|---:|---:|---:|
| 1× | 52.65 s | 56.00 s | +6.4% | 144.00 s | 2.57× |
| 5× | 56.94 s | 60.80 s | +6.8% | 28.80 s | 2.37× |

A day requires 1,440 fixed advances at either speed. The game has 100 ms per simulated minute at 1× and 20 ms at 5×. The new 1× run exceeded that budget 52 times and the 5× run exceeded it 1,436 times. The worst advances were 1,052 ms at 18:01 and 1,622 ms at 06:01 respectively. Both involve water demand. Meeting the average 1× day budget still permits noticeable stalls.

The second 5× pair ran in reverse order. The batched day took **71.24 s** (2.02×) and the control took **69.10 s**, a 3.1% slowdown. Path work in the two targeted advances fell from 561 to 329 ms on that repeat. Publication rose from 16.17 to 17.57 s and production from 8.50 to 8.89 s. Across both 5× pairs, publication, movement and production cost far more than the new planner. The 5× control itself varied by 12.16 s. The full-day regressions include variation outside the changed code. These timings cannot establish the cause.

| Seconds per day | Before 1× | Batched 1× | Before 5× | Batched 5× |
|---|---:|---:|---:|---:|
| Snapshot publication | 12.18 | 12.85 | 12.80 | 14.17 |
| Movement including actor selection and write-back | 8.43 | 9.08 | 9.30 | 9.93 |
| Production | 6.47 | 6.99 | 7.01 | 7.42 |
| Dispatch | 5.62 | 5.76 | 5.93 | 6.42 |
| Arrivals and work | 4.94 | 5.39 | 5.32 | 5.61 |
| Needs and warmth | 3.51 | 3.71 | 3.78 | 3.96 |
| All route calls and staged searches | 2.82 | 3.07 | 3.21 | 3.44 |
| Sleep planning | — | 0.026 | — | 0.028 |

Route time includes the existing river batch and movement detours. The phase profiler deducts nested searches from the calling phase. Individual Rust call timings overlap these totals. All four main runs used the same catalogue, which has changed since the [earlier measurements](simulation-work-cache.md).

## What batching changed

The [planner](../native/src/routing.rs) reads a private count of free beds, respects daily roster rotation and chooses the first entrance reachable from each person's region. Multiple entrances share one capacity. Duplicate pairs consume separate beds and need only one search. The planner runs at job and need boundaries and uses the existing `simulation/routing/parallel_threshold` setting, default 32. Actual worker count also depends on uncached jobs, CPU and memory.

The live service pass still makes every claim and interruption in order. A staged route is usable only on the same terrain and exact ordered start and goal without temporary obstacles. New destinations use demand lookup. Unused paths never enter the cache. A terrain edit invalidates staging. River reservations take precedence. Vehicle detours remain ordered because earlier moves change available space. See the [boundary rules](simulation-boundary.md).

| Advance ending | Speed | All path work before → after | Whole advance before → after |
|---|---:|---:|---:|
| 22:01 | 1× | 347 → 221 ms | 459 → 332 ms |
| 07:31 | 1× | 145 → 80 ms | 264 → 210 ms |
| 22:01 | 5× | 363 → 303 ms | 477 → 574 ms |
| 07:31 | 5× | 229 → 64 ms | 466 → 187 ms |

Here path work includes demand calls, staged searches and planning. The two advances together saved 191 ms at 1× and 225 ms at 5× in this measure. At 5× the bedtime advance itself got slower. The separate tracing run shows 257 vehicle detour requests at bedtime, including 212 searches. At recovery there were 42 detours with 18 searches.

### Same route inputs, with and without parallel workers

In an isolated copy of the 5× replay, each burst reused its actual terrain, cache and ordered pairs. One warm-up preceded eight alternating serial and parallel trials per burst. The serial trial forced the same native staging call to use a single worker. Each result was discarded before the next trial, leaving the live FIFO unchanged. Medians include the staging call. They exclude GDScript prediction, ordered commitment, vehicle work and route delivery.

| Dispatch start | Distinct predicted pairs | Uncached | Used live | Single worker | Parallel | Speedup |
|---|---:|---:|---:|---:|---:|---:|
| 22:00 | 300 | 300 | 300 | 318.3 ms | 84.0 ms | 3.79× |
| 07:30 | 246 | 245 | 245 | 118.5 ms | 38.6 ms | 3.07× |

All repeats returned the same miss indices. Live use comes from the separate route trace. The two sets of searches happen once each in this fixture, so even a several-fold speedup saves only a fraction of a second across a day.

## Where Rust could help next

The [diagnostic](../tests/benchmark_day.gd) timed individual script loops in a separate 5× day with `--profile-work`. The times include Godot operations and the diagnostic itself. They overlap the corresponding phases above. Only the bank test below ran an alternative implementation on the same inputs.

| Area | Measured work per day | Next experiment |
|---|---|---|
| [Snapshot rows](../scripts/world_snapshot.gd) | 5.44 s sampling people and staffing, 2.82 s checking buildings | Publish immutable pages of pose, activity and site state from their owners. Share unchanged pages and construct UI records only when queried. Retain old snapshots across later updates and saves in tests. |
| [Production](../scripts/native_factory.gd) | 2.50 s checking sites and special cases, 1.44 s building orders, 1.92 s validating crews, 1.17 s applying status and worker changes | Retain site and crew rows in Rust. Update them on stock, skill, attendance, command and catalogue changes. Keep work in building priority order and flush around connected pumps, construction and research changes. |
| [Decision inputs](../scripts/native_dispatch.gd) | 2.32 s for dispatch, 2.12 s for arrivals and 0.21 s for priorities | Maintain the common actor facts beside the existing Rust decisions. Refresh movement and service effects before each phase. Keep final reservations ordered. Compare every action word before giving the new path control. |
| [Movement](../scripts/native_movement.gd) | 2.43 s packing inputs. Actor and obstacle selection took another 2.78 s and application took 1.92 s | Reuse the same roster for motion, decisions and publication. Patch commands, parked vehicles, load changes and teleports. Keep the ordered movement solver. |
| [Vitals](../scripts/native_world.gd) | 0.78 s preparing inputs, 0.021 s in the native call | Share timer and effort columns with movement and publication. Keep exact boundaries for depletion, wake times, warmth and service callbacks. |

**Start with shared actor facts.** Across 2,976,000 actor visits the script spent 4.65 s deriving decision flags. The existing Rust calls for those three phases together took 0.043 s over the day. They consume already prepared flags. This comparison measures separate operations and provides no language speed ratio. Halving flag preparation would save about 2.3 s before any new synchronisation costs. The same facts can feed motion and snapshot capture, reducing the number of times the game reads and copies each actor. Preserve the script fallback for commands and unsupported steps.

**Next, retain production inputs.** Only 7,046 of 449,280 regular order inputs changed (1.57%). A total of 376,859 of 472,082 crew candidates reused their inputs. The current code still constructs rows to discover that most are unchanged. Rust eligibility and production calls took about 0.10 s combined. Skipping unchanged input construction has substantially more room to help than tuning the ledger arithmetic. An unchanged order still advances every minute and competes for stock.

**Snapshot work has the largest individual phase budget.** There were 910,555 person samples across the day, including changing motion and activity. Building comparisons returned the existing row 550,407 times out of 748,800. A shared immutable frame can avoid repeated comparisons. It must handle direct nested edits, resets, load, roster reorder and retained snapshots. A per-field extension getter would add crossings while leaving the script scans in place.

**Scale of the gap.** The measured script loops for people and building sampling, decision flags, motion inputs and vitals inputs total 16.11 s in the instrumented run. Cutting all of them in half would save roughly 8.1 s before new costs. That is a sensitivity calculation. It would still leave a substantial gap to the 5× budget. Production, live service effects, vehicle work and long individual advances would remain.

### Direct comparison for water selection

**The clearest small Rust migration is the river search when storage or existing claims prevent a full river batch.** A disposable diagnostic ran the current [GDScript selector](../scripts/water_access.gd) and the existing [Rust bank search](../native/src/settlement.rs) side by side. Only the original script could commit a choice. The Rust test ran one query per live actor using cached coordinates and region labels, masked other people's claims and rejected banks, and kept the current storage choice on a distance tie.

| Measured across the same day | Current GDScript | Rust with GDScript adapter |
|---|---:|---:|
| Build index for 38 service passes | 37.6 ms | 52.7 ms |
| Find the best eligible bank | 2,010.6 ms | 307.2 ms |
| Combined | 2,048.1 ms | 359.9 ms |

All 2,501 comparisons agreed, including 1,392 bank selections. None were skipped. The combined search was **5.69× faster** including packing and claim filtering. The paired difference was 1.69 s in this diagnostic. The regular timed 5× day spent 1.41 s in the whole water candidate stage, including storage comparisons, so expect the absolute saving to vary. The comparison excludes supply checks, assembling storage choices, route finding and drinking. The regular river-only batch is unchanged.

The same diagnostic measured 0.87 s in 7,346 stocked-store claim scans. A count per store, updated on claim, release, retry and consumption, would avoid repeatedly scanning the population. Exclude the requesting actor's own prior claim. That change can be tested independently in GDScript. Neither the alternative selector nor the claim index was enabled in the game.

An experimental diagnostic patch in a disposable checkout ran the 5× day to emit `SLEEP_TRIAL` and `WATER_TRIAL`. This run deliberately repeats work. Its total time is excluded from the performance comparison.

## Integrity and reproduction

[Strict comparisons](../tests/compare_days.gd) matched all 24 hourly state hashes and every non-timing minute counter for each day against the controls. Each day made 35,650 path requests, with 27,361 hits and 8,289 native searches. All 1,440 native movement steps and 1,440 publications completed with zero pending time. The final state SHA-256 was `9da8c16c145a183e1e29a2c64610cfe4806bf2b0ed0ae8b7718ba3bbebdcb424`. The checks cover recorded state hourly, with counters between those checkpoints.

In separate 5× runs, `--profile-stalls` hashed the ordered endpoints, partial-path flags, returned waypoints, search and cache outcomes for every script path request. The digests matched before and after. Internal vehicle detours are checked by counts and hourly state. At 5× the new build made 36,176 measured boundary calls, up 106. The added logical numeric traffic was 496,249 bytes over the day. Byte counts exclude allocation, container headers and referenced objects.

The release build passed formatting, Clippy with warnings denied and 27 Rust tests. Twelve headless test runs passed 6,006 checks, including differential bed claims, ordered movement, timing, publication, priorities, sleep, daily needs and river access. The host emitted its macOS certificate lookup message. The simulation tests reported zero failures.

[Commands](../native/README.md#verification) · [Results and hourly hashes](simulation-batching-results.json) · [Boundary calls](benchmarks/batching-boundary.csv)
