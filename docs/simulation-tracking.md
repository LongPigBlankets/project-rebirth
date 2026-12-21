# Source tracking, native state and morning stalls

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

The new build completed a full simulated day in **69.33 s at 1×** and **68.93 s at 5×**. Both speeds reproduced the control's recorded results. The 1× budget is 144 s. Sustained 5× needs another 2.39 times the measured throughput to fit 28.8 s.

## Day comparison

| Stage | 1× day | 1× publication | 5× day | 5× publication |
| --- | ---: | ---: | ---: | ---: |
| [Previous measurements](simulation-migration.md) | 75.47 s | 20.02 s | 69.84 s | 18.06 s |
| Fresh control with that release | 76.85 s | 20.70 s | 75.58 s | 19.94 s |
| Source tracking and native state | 69.33 s | 15.22 s | 68.93 s | 14.68 s |
| Change from fresh control | −9.8% | −26.5% | −8.8% | −26.4% |

The [replay](../tests/benchmark_day.gd) ran one speed per process in sequence, using the existing map, seed 42 and a noon start. The 1,000 people include the drivers of 200 pickups and 30 lorries. The fixture has 520 buildings and 874 deposits. Initially 570 people occupy workplaces and 430 have 12 m trips. Normal decisions follow. This workload does not force continuous freight or combat.

Headless Godot 4.6.2 on macOS arm64 used a release extension and simulated 60 Hz input. The clock measures advances and publication. Setup, initial publication, logging, checkpoint generation, drawing and UI reads are outside the timer. These are single observations. The old 5× result differed by 5.74 s from its fresh control. Treat small timing differences cautiously.

| Phase, seconds | Control 1× | New 1× | Control 5× | New 5× |
| --- | ---: | ---: | ---: | ---: |
| Snapshot publication | 20.70 | 15.22 | 19.94 | 14.68 |
| ↳ People and staffing within publication | 13.15 | 8.26 | 12.72 | 7.87 |
| Movement with grid, overlap repair and write-back | 14.94 | 14.14 | 14.81 | 14.28 |
| Production and inventory | 11.85 | 12.16 | 12.07 | 11.68 |
| Arrivals and work | 6.16 | 6.11 | 5.93 | 6.10 |
| Needs dispatch | 5.90 | 5.63 | 6.04 | 5.67 |
| Needs and warmth | 3.64 | 4.11 | 3.58 | 4.06 |
| Routing including staged searches | 3.95 | 2.80 | 3.51 | 3.19 |
| Discovery | 0.54 | 0.53 | 0.53 | 0.54 |

Publication is still the largest phase, just ahead of movement. The new 5× run spent 2.57 s on buildings and 1.86 s on world fields within publication. At both speeds needs and warmth took about 0.47 s longer than the control. Production increased at 1× and decreased at 5×. Further gains in production depend on the cost of preparing crews, orders and applying results. The native production calls themselves took only 63 ms across the 5× day.

### What changed

* [SettlerData](../scripts/data/settler_data.gd) records each changed person once per publication. [SimulationSession](../scripts/simulation_session.gd) validates roster identity and order, then [WorldSnapshot](../scripts/world_snapshot.gd) samples changed people and updates staffing. Timer-only changes use the snapshot's own packed time values. A panel opened later can still read the correct historical state.
* Each new run skipped 285,896 of 1,440,000 person samples (19.9%). The remaining 1,154,104 samples include working and moving actors. The adapter also skips deep comparisons of untouched data. Whole-roster checks still protect commands, loading, roster changes, combat and fallbacks. In-place nested edits need a notification as described in the [writer rules](simulation-boundary.md#adding-simulation-fields).
* [Movement slots](../native/src/actors.rs) keep route progress, position, motion parameters and vehicle state in Rust across steps. GDScript sends the current order and patches based on the checked owner and game ID. Rust returns changed rows and separate vehicle updates. Collision order, bridge access and refuelling rules are unchanged.
* The [Rust factory](../native/src/factory.rs) carries balances, progress, completed runs and order inputs across batches. The [adapter](../scripts/native_factory.gd) reconciles outside edits at the same ordered stock boundaries. Script code still checks worker inputs, handles physical effects and keeps the game state available to commands and saves. New worlds get fresh native state.

### Boundary measurements

| 5× exchange | Control to Rust | New to Rust | Control from Rust | New from Rust |
| --- | ---: | ---: | ---: | ---: |
| Movement | 83.99 MB | 14.13 MB | 66.86 MB | 40.45 MB |
| Production | 47.39 MB | 0.90 MB | 13.72 MB | 13.72 MB |
| Vitals | 14.86 MB | 14.86 MB | 47.23 MB | 47.23 MB |
| All calls | 173.69 MB | 57.35 MB | 146.04 MB | 119.64 MB |

Numeric payload fell from 319.73 to 176.99 MB at 5× (−44.6%) and from 320.18 to 177.44 MB at 1× (−44.6%). The largest remaining exchange is vitals at 62.09 MB. Call counts stayed at 30,325 at 1× and 23,413 at 5× with zero observed script callbacks. The clock is called more frequently at 1×. The counts cover logical numeric fields in decimal MB and exclude allocation costs, object headers and referenced contents. Separate variable-size submissions remained at 704,050 people and 2,065 building records. Inclusive call timings can overlap the phase totals.

### Frame pressure

| Request | Compute capacity | Median minute | p95 | p99 | Minutes above budget | Peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1× | 2.08× | 34.3 ms | 102.7 ms | 232.0 ms | 78 / 1,440 above 100 ms | 790 ms at 06:00 |
| 5× | 2.09× | 34.4 ms | 106.3 ms | 214.4 ms | 1,440 / 1,440 above 20 ms | 1,176 ms at 07:31 |

The average 1× result leaves time for other work, but individual advances can still stall the game. These figures measure available compute throughput. They do not measure rendered frame rate.

## Investigating morning stalls

These are proposals only. The minute labels give the **end** of each advance. Dispatch for 07:01 starts at 07:00. The two isolated 20-hour probes matched the first 20 hourly states and all 1,200 minute counters. Their instrumentation affects timings, so the table uses the unmodified release runs.

| Advance | 1× | 5× | What the probes found |
| --- | ---: | ---: | --- |
| 06:00 | 790 ms | 768 ms | 289 successful tent exits and 289 complete spatial index rebuilds |
| 07:01 | 648 ms | 310 ms | 145 water choices, 141 river trips and 4 storage trips |
| 07:31 | 279 ms | 1,176 ms | 577 sleep interruptions, 3 water interruptions during dispatch and 289 dispatch route calls |

### 1. Share collision checks during the 06:00 wake-up

The most repeatable spike was the mass exit. Arrivals and work took 658 ms and 643 ms in the measured runs. [Tent exits](../scripts/site_access.gd) call `clear_position()`, which calls [nearby](../scripts/settler_movement.gd). Outside movement, each call rebuilds the full spatial index to ensure parked vehicles and teleports are current. The diagnostic run attributed 98% of the time inside tent exit to those rebuilds.

Build an index on the first exit in the arrivals pass and update it after each successful exit, boarding, parking, teleport or change in workplace eligibility. Preserve bridge loads, parked vehicles, visitor spreading and the current order of exits. Invalidate or fall back to a fresh index if an intervening change cannot be tracked. Ordinary pedestrians can still share an exit. Merely leaving the movement index active risks stale obstacles. The goal is one build plus local edits for this wave.

### 2. Index water claims before searching for access

At 07:01 the service pass mixes river and stored water. The existing river-only batch cannot allocate this wave safely. [Water.choose](../scripts/water_access.gd) spent 389 ms at 1× and 226 ms at 5×. The water routes themselves took 14 ms and 6 ms respectively.

| Water selection | 1× | 5× | Work counted at 07:01 |
| --- | ---: | ---: | --- |
| Storage and eligibility | 186 ms | 95 ms | 3,770 stores visited, 1,015 stocked tests and 933,578 checks of individual claims |
| Candidate comparison | 196 ms | 129 ms | 14,768 storage access points and 68,295 bank points |

Extend [WorldLookup.index_water](../scripts/world_lookup.gd) to count reservations by building in the same pass that collects occupied water tiles. Use the live whole units in that building minus other people's reservations, excluding the current person's own claim. Keep the global stock check and check physical buffers again at consumption. Commit each reservation before the next person chooses, and update counts on reassignment, failed routing, interruption, drinking, filling bottles and release. Rebuild for a new service pass and retain the standalone query path.

That replaces 933,578 person comparisons with at most 1,000 initial visits, 1,015 count lookups and incremental edits in this wave. Cache the ordered storage perimeters on site changes, then use the existing bank groups and distance bounds to avoid building option dictionaries per person. Maintain the daily rotation, storage-first ties, original site and bank order, reachability retries and live tile ownership. A deterministic Rust search can use these compact inputs once the script version matches the existing choices.

All water selection combined took 2.11 s in the new 5× day. Even eliminating that cost entirely would leave 66.82 s of compute. This work would primarily improve responsiveness during service bursts.

### 3. Stage independent paths for the 07:31 bed rush

The 5× advance issued 340 route requests. The probe attributed 289 to dispatch, 42 to movement detours, 6 to arrivals and 3 to priorities. Searches took 472 ms in the timed run. Only nine trips went to water across the whole minute. At 18:01 the existing river-only batch handled 708 river trips and 292 unavailable results, with total advances of 249 ms and 241 ms.

For beds, select the tent and entry and reserve its capacity in the same daily order. Collect only independent, known-reachable paths. Use the existing staged Rust route solver and insert results into the cache at the normal request, preserving eviction order. If a failed route or another service could change a later decision, resolve the current group and commit it before continuing. Avoid shifting sleep deadlines, job priorities or reservation timing. Compare the actual chosen people, sites, tiles and remaining paths as well as the hourly state.

## Verification and evidence

All six measured days agree at 24 hourly state digests and all 1,440 non-timing minute records. Each day has 1,440 native movement steps, 1,440 publications, 35,650 route requests, 27,361 cache hits, 8,289 native searches and no pending time. The final state digest is `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a`. These checks cover the saved state projection and recorded counters. They cannot certify every possible game state.

A separate 5× run with `--verify-publication` compared each published row against a full sample, including 1,440,000 person checks and 1,440 staffing comparisons. No differences were detected. The intermediate movement and factory build also matched the pre-change day. Both diagnostic days are excluded from the timing comparison.

Rust formatting and Clippy passed along with 20 Rust tests. The 33 headless game test runs included 10,381 counted checks with zero failures and a street mesh test using assertions. The suite exercised native and GDScript paths, rendering data, paused edits, reordering, ID changes, production, save/load, needs, reservations, combat and navigation. macOS reported a certificate lookup diagnostic and the game speed test could not open its optional diagnostic log. The test reports and benchmark logs were captured separately.

* [Machine results and shared checkpoints](simulation-tracking-results.json)
* [Per-call traffic](benchmarks/source-tracking-boundary.csv)
* `before` is the saved pair and `control` is the fresh baseline. `after` is the final release. `shadow2` checks every publication. `nativeChanges` is the intermediate build.
* [Build and verification commands](../native/README.md#verification). For a strict pre-change comparison, pass the old 1× log as the third file to `tests/compare_days.gd` and append `--strict-minutes`.
