# Snapshot changes, production crews and route stalls

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**The new build sustains 1× on average. At 5× it processes a day in 33.92 s against a 28.80 s budget, equivalent to 4.25×.** It needs to save another 5.12 s (15.1% of measured time) before allowing for drawing and UI queries. Reducing the number of calls helped less than the traffic figures alone suggest.

## Independent full-day runs

| Speed | Previous release | New release | Time saved | Budget | New capacity |
|---|---:|---:|---:|---:|---:|
| 1× | 35.057 s | 34.537 s | 1.5% | 144.0 s | 4.17× |
| 5× | 34.756 s | 33.917 s | 2.4% | 28.8 s | 4.25× |

The [fixture](../tests/benchmark_day.gd) uses the existing generated map and a fixed catalogue, seed 42, noon to noon. It has 1,000 people including drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. Of the settlers, 570 start at work stands and 430 start travelling. The simulation follows its normal routines without forced freight or combat. A larger terrain, combat, player commands and full-time freight would need separate measurements.

A release Rust extension ran under Godot 4.6.2 headless on macOS arm64 with 18 logical CPUs and 24 GiB of RAM. Each process received simulated 60 Hz inputs. The previous 1× build ran first, then the new 1×, new 5× and previous 5× builds, sequentially. CPU idle averaged 91.6–92.3% across these processes with zero sampled swap-outs. One run per case gives a point estimate. Small differences can include ordinary variation.

Time covers clock input, simulation advances and publication. It excludes setup, the first snapshot, logging, hashing, panel reads and drawing. A day at 1× has 144 s of real time available. Dividing that by measured time gives estimated capacity. The replay never drops work to meet a speed setting.

| New release | Mean per minute | Median | 95th percentile | Maximum | Minutes over budget |
|---|---:|---:|---:|---:|---:|
| 1×, 100 ms available | 23.98 ms | 21.58 ms | 37.68 ms | 295.26 ms | 6 of 1,440 |
| 5×, 20 ms available | 23.55 ms | 21.01 ms | 37.33 ms | 285.40 ms | 1,076 of 1,440 |

The mean includes clock calls between advances. Percentiles and overruns count advances completing a minute. The earlier build missed 6 and 1,174 respective deadlines. The new median still exceeds 20 ms, so improving spikes alone cannot sustain 5×.

## Implementation

* [Actor changes](../scripts/data/settler_data.gd) track pose, animation, flags, activity, warmth, fear, progress and effort. The [snapshot adapter](../scripts/snapshot_record.gd) sends a complete first projection and then packs only touched columns. It coalesces changes to activity and working flags that cancel before publication. [Rust](../native/src/view.rs) inherits untouched values from the previous detached row. It uses a matching solved pose or receives the explicit override. Base record replacement invalidates the overlay. A matching building can take a single progress value from the native factory. Deferred reads never consult the live factory.
* [Active crews](../native/src/roster.rs) use assignment changes recorded by the workplace setter. Rust maintains the membership of affected sites in population order. Reordering or replacing actors forces a rebuild. The adapter resolves changed slots back to workers only for affected sites. Suspended assignments remain separate in UI staffing.
* [Production](../native/src/factory.rs) retains the last exact site sequence. An unchanged sequence costs no site IDs on the next flush. A reorder or partial flush replaces it. Blocked sites return one status value. The [adapter](../scripts/native_factory.gd) checks the full eligibility inputs before reusing a Rust verdict, and skips the retirement scan if every retained site was visited. Live inventory, crew qualification changes, research effects and production priority still apply in order. Every queued order advances or waits on the current stock.

## Time by phase

| Seconds per day | Previous 1× | New 1× | Previous 5× | New 5× |
|---|---:|---:|---:|---:|
| Publication | 7.589 | 7.292 | 7.517 | 7.160 |
| Movement including selection and write-back | 6.200 | 6.226 | 6.166 | 6.121 |
| Production | 4.615 | 4.449 | 4.590 | 4.377 |
| Dispatch | 3.140 | 3.161 | 3.116 | 3.071 |
| Needs and warmth | 2.687 | 2.679 | 2.667 | 2.652 |
| Arrivals and work | 2.504 | 2.503 | 2.499 | 2.475 |
| All demand and staged path work | 1.858 | 1.844 | 1.862 | 1.824 |

These are selected phases. The profiler deducts nested demand searches from the calling phase. Publication still accounts for 21.1% of the new 5× day. Within it, 3.35 s went to actor capture, 1.55 s to buildings and finalising the view, 1.24 s to world data and 0.37 s to frontier and research.

## Boundary audit

| Build | Calls | To Rust | To GDScript | Numeric total | Reference records |
|---|---:|---:|---:|---:|---:|
| Previous 1× | 47,066 | 132.79 MB | 119.87 MB | 252.67 MB | 1,807,267 |
| New 1× | 36,110 | 86.07 MB | 115.85 MB | 201.92 MB | 1,163,540 |
| Previous 5× | 40,154 | 132.40 MB | 119.82 MB | 252.22 MB | 1,807,267 |
| New 5× | 29,198 | 85.67 MB | 115.80 MB | 201.47 MB | 1,163,540 |

At 5× there were **27.3% fewer calls and 20.1% fewer numeric bytes**. These are instrumented gameplay calls and logical numeric fields in decimal MB. Reference-backed strings and nested rows are counted separately. Their sizes, engine bookkeeping, memory allocation and physical copying are outside this measure. Initialisation crossings are counted. No Rust-to-GDScript gameplay callbacks were observed. Return values travel back in each request. Rust also uses Godot methods internally to duplicate and seal containers.

| Changed interface at 5× | What changed |
|---|---|
| Eligibility | 11,520 calls fell to 8. Reusing identical verdicts saved 1.29 MB and about 18 ms of inclusive call time. |
| Crew membership | 556 calls carried 0.12 MB in total. The full GDScript membership scan used to run every minute. |
| View publication | Still 1,439 calls. Numeric input fell from 61.44 MB to 19.49 MB. Reference records fell from 733,481 to 89,754. |
| Production | Still 1,440 calls. Numeric input fell from 4.48 MB to 0.89 MB. Output fell from 13.72 MB to 9.69 MB. |

The [complete call table](benchmarks/columns-boundary.csv) lists both directions. Inclusive time includes work performed in the callee, with overlap between timers. It cannot be interpreted as the cost of the language boundary alone.

| Main calls in the new 5× day | Count | Inclusive time | Source |
|---|---:|---:|---|
| Ordinary routes | 8,303 | 1,061 ms | [Navigation](../scripts/terrain_navigation.gd) returns cell IDs even on hits. |
| Mixed water choices | 2,501 | 11 ms | [Source selection](../scripts/water_access.gd) observes current claims and stores. |
| Clock | 1,728 | 4 ms | [World adapter](../scripts/native_world.gd) receives the time plan. The 1× input schedule makes 8,640 calls. |
| Movement | 1,440 | 2,059 ms | [Movement adapter](../scripts/native_movement.gd) sends actor edits and receives changed positions, paths, vehicles and wear. |
| Vitals | 1,440 | 9 ms | [Needs update](../scripts/native_world.gd) returns timer columns and periodic needs values. |
| Production | 1,440 | 39 ms | [Factory adapter](../scripts/native_factory.gd) commits the ordered ledger and applies gameplay effects. |
| Work publication | 1,440 | 424 ms | [Snapshot](../scripts/world_snapshot.gd) submits 1,063,453 reference edits. |
| View publication | 1,439 | 50 ms | [Snapshot](../scripts/world_snapshot.gd) submits column changes after the initial complete frame. |

### Where the route calls originate

Ordinary routes account for 28.4% of 5× calls. The separate [trace](../tests/benchmark_day.gd) recorded the same split on both releases. Dispatch initiated 3,471 calls, including 1,832 for water. Arrivals and work initiated 2,992 calls, including 441 for water. Job priorities initiated 1,008 calls and vehicle logic initiated 832. The total is lower than the 35,650 path requests because the movement solver handles most vehicle detours internally.

Arrivals and work accounted for about 634 ms of inclusive route calls in the new trace. Priorities took 295 ms and dispatch 145 ms. The 832 vehicle calls together took under 2 ms. These figures justify profiling search and waypoint conversion where work starts. Combining the cheapest calls offers little benefit.

## Stall trace

The two timing columns and the path column come from the untraced 5× days. Path work includes demand and staged search time. Attribution and counts come from separate 5× traces to keep the instrumentation outside the timed days.

| Advance ending | Previous | New | New path work | Observed cause |
|---|---:|---:|---:|---|
| 12:16 | 212 ms | 212 ms | 159 ms | 219 priority requests, all searches, none staged. |
| 18:01 | 187 ms | 185 ms | 108 ms | All 708 staged river paths were used. The water choice itself cost 2.7 ms. |
| 22:01 | 305 ms | 285 ms | 186 ms | All 300 staged sleep paths were used. The solver received 257 detour requests, 45 hits and 212 searches. |
| 06:00 | 103 ms | 103 ms | 52 ms | Arrivals and work triggered 223 route requests including 214 searches. |
| 06:01 | 112 ms | 111 ms | 57 ms | The water service requested 283 routes, including 282 searches. |
| 07:01 | 69 ms | 71 ms | 10 ms | Water retries, recovery, priority work and 100 vehicle detour searches. |
| 07:31 | 163 ms | 159 ms | 57 ms | Recovery used all 245 staged searches. Dispatch cost another 49 ms. |

The 22:01 movement detours took 123 ms before and 125 ms after in the separate diagnostic. The lower peak in the timed run cannot be attributed to a detour improvement. The main opportunities for stall reduction are preparing independent priority routes before the first shift and reusing detour searches only when the exact obstacle set matches. Keep occupancy, reservation and cache commits ordered. Earlier vehicles can change what a later vehicle sees. These are profiling findings. This change leaves navigation and collision rules intact.

## Which work to move next

The work observer ran independently on both builds. These loop timers include instrumentation and overlap the phase totals. They measure the current cost of each loop.

| Observed loop | Previous 5× | New 5× |
|---|---:|---:|
| Sampling people and staffing | 3.01 s | 2.90 s |
| Building rows | 1.60 s | 1.53 s |
| Dispatch, arrival and priority inputs | 2.01 s | 2.02 s |
| Movement inputs | 1.51 s | 1.52 s |
| Vitals inputs | 0.52 s | 0.53 s |
| Crew index and catalogue preparation | 0.19 s | 0.06 s |
| Site checks and special cases | 1.65 s | 1.62 s |
| Attendance and skills | 0.97 s | 0.97 s |
| Order inputs | 0.78 s | 0.81 s |
| Apply workers and status | 0.75 s | 0.77 s |

Of 536,741 projected actor edits, 508,358 inherited a pose, 9,096 used the solver and 19,287 supplied an override. Only 22,949 activity labels were sent. Of 196,328 operation records, 129,523 needed only the progress value. The same observer forced the lazy roster and building views. The 1,439 calls of each kind took 562 ms and 37 ms respectively, outside the timed days. Neither regular run opened panels.

1. **Keep movement, needs and decision inputs in one Rust update.** Movement and vitals returned 87.69 MB, 75.7% of the 5× return payload. Persistent numeric columns could supply the next decision and detached view directly. Pass commands and post-step overrides in, return only changed gameplay fields and ordered effect requests. Avoid one getter per actor. Keep a bulk read for rendering and a full export for saves. Compare every decision and retained snapshot against the current path before removing script mirrors.
2. **Expand native production ownership selectively.** Both runs queued 449,280 orders and changed only 7,046 inputs (1.57%). They still visited 748,800 sites and checked 472,082 crew candidates. Keep the site and crew data required for ordinary recipes beside the Rust ledger. Update it on attendance, tools, skills, damage and recipe changes. Resolve support, construction and connected pump exceptions in order. Keep checks for untracked nested edits until every writer records its changes. The ledger call alone took 39 ms. The larger opportunity lies in constructing and applying the orders.
3. **For route bursts, return packed waypoints or retain native path handles.** The [script facade](../scripts/terrain_navigation.gd) reconstructs tile arrays, and [movement orders](../scripts/world_state.gd) convert them into a travel path. A batch can keep those results in Rust until a command or UI read needs them. Preserve path direction, tie order, temporary obstacles, slot ownership and FIFO admission. This is primarily a latency experiment. Even removing all 1.82 s of daily path work would leave a gap of about 3.29 s.

The new observer timings suggest testing one change at a time. Reaching 5× requires a further 5.12 s reduction. Halving the measured people, building, movement-input and decision-input loops would save about 3.98 s before synchronisation costs. That sensitivity estimate still leaves more than a second to find.

## Outcome checks and evidence

The [strict comparator](../tests/compare_days.gd) matched the two speeds, the pre-change build and each diagnostic run. All 24 hourly state hashes and 1,440 sets of non-timing minute counters agreed. Each day had 1,440 native steps, 1,440 publications, 35,650 path requests, 27,361 cache hits, 8,289 native searches and zero pending time. The final state SHA-256 was `6dfee68684fa82d45a3379f709d2da22d9440c279d3b121796d1e98d4abca41e`.

The separate verifier compared 1,440,000 fresh actor rows, 748,800 building rows, staffing, 1,440 complete crew indexes, reused qualification inputs, 2,976,000 decision words and 2,501 water choices. The ordered script route trace matched across builds, including endpoints, waypoints and cache results. Native detours are counted separately. Hourly hashes cover the replay's recorded state. They cannot establish equivalence for every possible map or player action.

All 32 Rust tests and 4,650 checks across ten headless Godot test runs passed, including retained snapshots and reassignment. Rust formatting and Clippy passed. Some macOS logs include a system certificate lookup warning tolerated by the comparator. No script failures or Rust panics occurred in the completed replays. The control trace uses its original work observer so it can run without the new column definitions. The route instrumentation is shared between the two trace runs.

[Run commands](../native/README.md#verification) · [Results and CPU samples](simulation-columns-results.json) · [Calls and payloads](benchmarks/columns-boundary.csv) · [Previous audit](simulation-persistent.md)

The files label the pre-change release `before` and the new release `after`. Each diagnostic used its own process. The two work profiles include instrumentation and forced bulk reads. Use the four regular day runs for performance comparisons.
