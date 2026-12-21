# Persistent simulation and Rust boundary audit

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**1× has ample average headroom. Sustained 5× is still out of reach.** The updated game needed 34.49 s of simulation and publication to run a day at the 5× setting. Its target is 28.80 s. That leaves 5.69 s to save, or 16.5% of the measured time, before budgeting for drawing or UI reads.

## Timed days

The [headless replay](../tests/benchmark_day.gd) uses the existing generated map, seed 42 and a noon start. There are 1,000 people including drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. It begins with 570 people at work stands and 430 travelling. It follows their normal routines without forced freight or combat. This measures the current map and population. It does not test a 10 km × 20 km terrain.

Each timed day below used one independent process on macOS arm64, 18 logical CPUs and 24 GiB RAM, using Godot 4.6.2 and a release Rust GDExtension. Each speed feeds 60 Hz input without waiting for wall time. The timer covers simulation advances and publication. Map creation, initial publication, log formatting, state hashing, rendering and panel queries are outside it. Capacity divides the 144 s available at 1× by measured seconds. A day contains 1,440 simulated minutes at either setting.

CPU idle was 95.8–96.5% just before starting. After Chrome quit, the samples during all timed runs showed no swap-outs. All eight ran sequentially. The new build ran at 1× then 5×, followed by the previous release at 5× then 1×, for each catalogue. The controls use the previous Rust implementation with sleep route batching. Differences include normal variation between runs. Compare within a catalogue and treat small changes cautiously.

| Catalogue | Speed | Previous release | Updated release | Time saved | Day budget | Updated capacity |
|---|---:|---:|---:|---:|---:|---:|
| Current | 1× | 37.70 s | 35.10 s | 6.9% | 144.00 s | 4.10× |
| Current | 5× | 38.09 s | 34.49 s | 9.5% | 28.80 s | 4.18× |
| Original | 1× | 38.08 s | 35.89 s | 5.7% | 144.00 s | 4.01× |
| Original | 5× | 38.07 s | 36.82 s | 3.3% | 28.80 s | 3.91× |

The current catalogue runs averaged 91.3–92.0% system-wide CPU idle. One sample during the original 5× run dipped to 76.3%. Run-to-run variation makes the effect of catalogue edits hard to isolate.

| Current catalogue | Budget per minute | Mean cost per minute | Median advance | 95th percentile | Worst advance | Advances over budget |
|---|---:|---:|---:|---:|---:|---:|
| 1× | 100 ms | 24.38 ms | 22.01 ms | 38.21 ms | 301.40 ms | 6 of 1,440 |
| 5× | 20 ms | 23.95 ms | 21.75 ms | 37.31 ms | 295.56 ms | 1,153 of 1,440 |

Mean cost includes clock calls between advances. The other columns count calls that completed a simulated minute. At 1× the six long advances ended at 12:16, 18:01, 22:01, 06:00, 06:01 and 07:31. Both speeds peaked at 22:01. At 5× that advance included 746 path requests and 689 searches. Demand and staged path work together cost 195.80 ms. At 18:01 the water rush still took 187.52 ms, including 111.25 ms of path work. The 06:01 advance fell from 301.46 to 113.53 ms and 07:01 fell from 266.36 to 69.18 ms.

## Time by phase

| Current catalogue, seconds per day | Previous 1× | Updated 1× | Previous 5× | Updated 5× |
|---|---:|---:|---:|---:|
| Snapshot publication | 8.30 | 7.62 | 8.41 | 7.45 |
| Movement selection, solver and write-back | 6.09 | 6.23 | 6.16 | 6.13 |
| Production | 4.60 | 4.62 | 4.65 | 4.55 |
| Dispatch | 4.07 | 3.13 | 4.07 | 3.12 |
| Needs and warmth | 2.65 | 2.71 | 2.68 | 2.66 |
| Arrivals and work | 3.83 | 2.50 | 3.86 | 2.46 |
| Route calls and staged searches | 1.83 | 1.85 | 1.84 | 1.84 |
| Priorities | 0.89 | 0.88 | 0.89 | 0.87 |

These are selected phases. The profiler removes nested demand searches from their caller. Water selection is a separate diagnostic within these phases. At 5× it dropped from 1.679 to 0.115 s, including source indexing and storage checks. Movement and production show small changes in both directions across the two catalogues. The results give little evidence of a sustained gain in either.

Publication accounts for **21.6% of the 5× day**. Its capture timers recorded 3.47 s for people, 1.64 s for buildings and finalising the shared view, 1.26 s for world data, 0.38 s for frontier and research and 0.04 s for indexes and fields. The remaining 0.65 s includes other publication work and release of the previous generation.

## GDScript and Rust boundary

The [per-call table](benchmarks/persistent-boundary.csv) counts instrumented gameplay calls. Bytes are logical numeric payloads in decimal MB. The counters omit strings, deep container sizes, handles, allocation overhead and engine bookkeeping. They cannot establish physical copy volume. Reference records count the variable-size inputs separately. Call times include binding overhead and native work, can overlap and must not be added to the phase totals. The boundary counters include initialisation calls that the day timer excludes.

| Replay | Calls | To Rust | To GDScript | Numeric total | Reference records |
|---|---:|---:|---:|---:|---:|
| Previous 1× | 43,088 | 65.58 MB | 119.85 MB | 185.43 MB | 1,073,786 |
| Updated 1× | 47,066 | 132.79 MB | 119.87 MB | 252.67 MB | 1,807,267 |
| Previous 5× | 36,176 | 65.19 MB | 119.79 MB | 184.98 MB | 1,073,786 |
| Updated 5× | 40,154 | 132.40 MB | 119.82 MB | 252.22 MB | 1,807,267 |

At 5× the update added **3,978 calls (+11.0%) and 67.24 MB (+36.3%)**. Both catalogues produced the same counts and payloads. The extra 6,912 calls at 1× are clock inputs. The replay recorded no native callbacks into GDScript. Rust still uses Godot methods to duplicate and seal mutable containers in [publication.rs](../native/src/publication.rs).

| Changed calls at 5× | Extra calls | Numeric change | What crosses |
|---|---:|---:|---|
| [View publication](../scripts/world_snapshot.gd) | 1,439 | +61.44 MB | ID and slot keys, pose and activity state. Separately, 537,153 activity strings and 196,328 building operation records. |
| [Movement](../scripts/native_movement.gd) | 0 | +4.30 MB | Roster indices for sharing solved movement with decisions and publication. |
| [Production](../scripts/native_factory.gd) | 0 | +3.58 MB | Ordered site identities, changes and retirements. Rust retains prepared crews and progress. |
| [Water access](../scripts/water_access.gd) | 2,539 | +2.16 MB | 38 source indexes and 2,501 ordered queries with current stock and claim edits. |
| [Dispatch, arrivals and priorities](../scripts/native_dispatch.gd) | 0 | −4.25 MB | A live byte per person plus changes to stable fields, positions and timers. |

Each minute the script applies service effects in roster order. Earlier reservations and inventory changes are visible to the next decision. Rust retains [population state](../native/src/dispatch.rs), [water access candidates](../native/src/water.rs), [site progress](../native/src/factory.rs) and [detached view values](../native/src/view.rs). GDScript handles live commands, saves, service effects, inventory reconciliation and the reference fallback. The ledger still processes each eligible order, including unchanged orders, in priority order.

### What is expensive

* **Snapshot preparation.** The new view accounts for 91.4% of the numeric increase. Its 1,439 calls took only 67.8 ms in total at 5×. The work observer separately measured 3.11 s sampling people and staffing, and 1.67 s building site rows. Those loops include validation, comparisons, packing and other script work. Saving every millisecond inside the view call would close about 1.2% of the 5× gap.
* **Repeated pose data.** Of 910,555 actor samples, the first full publication used 1,000. The remaining 909,555 ID and slot pairs cost 14.55 MB. The [six scalar values](../scripts/snapshot_record.gd) for each of 537,153 projected actors cost 25.78 MB. The remaining 21.11 MB corresponds to 527,639 five-value pose overrides. This implies just 9,514 projected rows took the native pose directly. The current format sends full poses even when the solver produced no new pose for an actor. Some overrides are essential after script edits.
* **Other large transfers.** Vitals return 47.23 MB and movement 40.46 MB per day, together 73.2% of the return payload. Work publication sends 1,063,453 reference edits and took 0.43 s in the measured calls. Dispatch, arrivals and priorities together took 20.1 ms in native calls. Preparing their inputs took 2.18 s in the separate observer.
* **Production.** Only 7,046 of 449,280 queued orders changed inputs. Of 472,082 crew candidates, 376,859 reused prepared inputs. The observer spent 1.70 s checking sites and special cases, 1.03 s on attendance and skills and 0.79 s preparing order inputs. The timed production call itself took 42.5 ms across the day.
* **Deferred UI cost.** Headless timed replays never called `read_actor`, `read_actors`, `read_sites` or `read_work`. Forcing full population and building reads in a separate work replay added 1,439 bulk reads of each kind. Those calls took 0.59 s and 0.07 s respectively, excluding subsequent script processing and drawing. The observer also compares work generations outside the timed loop. Rendering and individual inspector reads still need a separate measurement.

### Where to optimise next

1. **Avoid reconstructing unchanged poses and activity fields.** Carry forward the previous detached pose for unchanged slots, consume native movement results directly and send explicit overrides only for subsequent changes. Track changes where commands, movement and service effects write them. Keep a full refresh for reordered rosters, loads, paused edits and unsupported steps. Check retained snapshots against fresh records.
2. **Reduce repeated actor and site scans.** Share one updated roster across decisions, movement and publication. Invalidate crews and site inputs on actual edits. Continue advancing production and reserving stock in the same order every minute. Measure data preparation, result application and lazy reads separately.
3. **Treat spikes separately from sustained throughput.** Profile the 22:01 vehicle detours and ordered dispatch alongside the 18:01 river batch. The traced bedtime step had 257 detour requests including 212 searches. All route work across the entire day is only 1.84 s. Even removing it entirely would leave a 3.85 s gap. Halving publication alone would still leave 1.96 s to save.

## Correctness and evidence

The [strict comparator](../tests/compare_days.gd) found identical recorded outcomes at 1× and 5× and against each corresponding pre-change release. Each timed run produced 24 hourly state hashes, 1,440 matching sets of non-timing minute counters, 1,440 publications, 1,440 native steps and zero pending time. All eight runs had 35,650 path requests, 27,361 cache hits and 8,289 native searches. The hashes cover the [benchmark state](../tests/benchmark_day.gd), including people, inventories, vehicles, buildings, terrain, traffic and time. Minute counters are a separate check between hashes.

* Current catalogue final SHA-256 was `6dfee68684fa82d45a3379f709d2da22d9440c279d3b121796d1e98d4abca41e`.
* Original catalogue final SHA-256 was `b5ab4705e9c90aacca953b51af3473cc9dc9534ae3ea606d356f38f1371de9ae`.
* The current catalogue added books, packaging and dry carbs. [World initialisation](../scripts/world_state.gd) gives every good a stock key. A separate replay checked that those three balances stayed at zero at every checkpoint. Removing only those keys from a **copy for a second hash** reproduced all 24 original digests exactly. The primary comparison always used the complete state.
* The original-catalogue verification replay checked 1,440,000 fresh actor records, 748,800 building records, staffing, 2,976,000 decision words, 2,501 mixed water choices and reused crew inputs. The before and after ordered script route digests also matched. Native vehicle detours are covered separately by counters. All diagnostic runs passed strict comparison with their own catalogue.
* The test logs show 30 Rust tests and 4,641 checks across ten Godot test runs passing. Some macOS processes logged a system certificate lookup error on exit. The comparator allows that specific OS message. There were no script failures or Rust panics.

The three resumed diagnostic runs were used only for correctness and counts. The unpaused current-catalogue work observer supplied the additional script and lazy-read timings above. It ran alongside verification and includes observer overhead. These timings overlap phase totals and indicate where to investigate. They do not establish achievable savings.

[Detailed results and CPU samples](simulation-persistent-results.json) · [Boundary calls](benchmarks/persistent-boundary.csv)

In the files, `control` and `latest` are the previous and updated builds on the current catalogue. `before` and `after` use the original catalogue. Speed suffixes identify the two independent processes. The archive includes the expected cross-catalogue mismatch and the secondary digest check in `catalogue/comparison.log`. See the [replay commands](../native/README.md#verification) and [ownership rules](simulation-boundary.md).
