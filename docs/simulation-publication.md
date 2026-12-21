# Settler snapshots, minute preparation and the evening water rush

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**The game clears the 1× day budget on average. Individual minutes still stall, and sustained 5× needs roughly three times the current throughput.** Both speeds produced identical outcomes at every hourly checkpoint. The profiling runs used the existing map with 1,000 settlers, 200 pickups, 30 lorries and 520 buildings.

## Full-day replay

| Catalogue | Requested | Compute time | Budget | Effective speed | Publication | Longest advance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current | 1× | 86.12 s | 144 s | 1.67× | 19.01 s | 1.03 s |
| Current | 5× | 84.26 s | 28.8 s | 1.71× | 17.94 s | 1.60 s |
| Original | 1× | 87.78 s | 144 s | 1.64× | 19.29 s | 2.05 s |
| Original | 5× | 87.88 s | 28.8 s | 1.64× | 19.10 s | 1.68 s |

The current catalogue includes 11 additional ores and removes three grade-4 steel entries. The benchmark hashes the whole stock dictionary, including empty slots. Both pairs used the original state hash unmodified. Each pair matched all 24 checkpoints for state, activity counts and routing counts. Each also matched all 1,440 sets of recorded minute counters. Every run finished with zero pending time and 1,440 publications. Hourly checks cannot establish equality at every intermediate step.

The final SHA-256 digest was `3e66e02919b18f1b128880328a5fa50e05f65271f3193bb2019f7705c02a0f0a` with the current catalogue and `2a67c127849c09071ebd176ea46f127dac56772df224bf95ab8d3ea299ce9355` with the original. In a separate untimed comparison, each current checkpoint was copied, its 11 new zero-valued stock entries were verified and removed, and the three former empty steel slots were reinserted in their previous order. All 24 copies at each speed then matched the pre-change run. The original speed-to-speed comparisons include every stock entry.

For a direct comparison with [the previous native run](simulation-native.md), the repeat with the original catalogue kept all inputs fixed. Its 1× day fell from 104.30 to 87.78 s and its 5× day fell from 111.24 to 87.88 s. Publication dropped from 31.60 to 19.29 s at 1× and from 33.75 to 19.10 s at 5×. These are separate runs under variable machine load. Some of the change in total time came from other phases.

## Changes in GDScript

* **A. Drawing and HUD.** Each settler has a compact motion sample, with the next point only while moving. The world, defence and vehicle views share it. The roster and HUD can read current values without requesting the whole detail list. The vehicle view uses the driver's ID. Stationary workers retain their orientation and have no travel target. Gathering and turret operation retain their own animation rules.
* **B. Details on demand.** The first lookup by ID builds a detailed record from that publication. A panel can request the full path, exact work intervals, skill credits, combat data and timers, including after a pause or subsequent commands. Changed mutable data still has a copy cost at publication. Exact historical reads require detaching it before the simulation edits it again. The UI never reads a newer live world through an older snapshot.
* **C. Independent needs updates.** Food, sleep, water, health and related values share a separate revision. A half-hour update or an immediate meal or drink leaves the identity and assignment fields reusable. Drain, warmth and practice still advance in simulation time. Changing a timer alone reuses the visual data.
* **Workers and vehicles.** A worker physically at a work stand is omitted from vehicle checks and legacy overlap repair, including while waiting for inputs. Travel, interruption, combat or boarding restores normal checks. Both solvers use this filtered list. Vehicle blocking, building footprints, deck capacity and staffing remain in force. I extended this rule to builders after starting the timed runs. The day fixture uses completed buildings. A dedicated test covers active construction sites.

With the original inputs the 5× median publication was 9.88 ms. At the 48 half-hour boundaries it was 16.26 ms, compared with 47.80 ms in the earlier publication profile. The headless replay excludes the cost of opening panels or actually drawing poses.

## Minute preparation

| Seconds per current-catalogue day | 1× | 5× |
| --- | ---: | ---: |
| Hidden cache discovery | 14.54 | 14.00 |
| Site refresh | 0.52 | 0.50 |
| Research | 0.41 | 0.40 |
| Deposit retirement | 0.28 | 0.27 |
| Bridge checks | 0.21 | 0.22 |
| **Total** | 15.96 | 15.39 |

[Hidden cache discovery](../scripts/site_access.gd) visits the people in order for each undiscovered cache. All 28 remained undiscovered at every hour. With this population, the loop can visit 40.32 million cache and settler pairs a day. The largest opportunity is to group people once per required skill in original settler order, then check the eligible outdoor people against each cache in the original cache order. Keep the exact radius and first qualifying person, including for newly learned skills. A per-minute list would still detect arrivals immediately.

## The advance ending at 18:01

At 17:59 nobody was out of water. The half-hour drain at 18:00 depleted all 1,000. At 18:01 all requested water. Of those, 708 claimed river access and 292 found no available source. Three finished drinking in the same step. The remaining 997 included 705 with distinct river targets. The number of people stationed at work dropped from 570 to zero. At 18:15 the 292 unsuccessful applicants tried again. Another 83 got a spot and 209 still had to wait.

| Current catalogue, milliseconds | 1× | 5× |
| --- | ---: | ---: |
| Whole advance | 1028.50 | 1570.15 |
| Choosing sources | 536.11 | 682.89 |
| ↳ Storage check | 22.28 | 35.84 |
| ↳ Index preparation | 1.68 | 4.05 |
| ↳ Candidate scan | 508.95 | 635.44 |
| ↳ Reachability | 1.57 | 2.88 |
| ↳ Claim writes | 0.61 | 3.14 |
| Creating water routes | 393.89 | 686.52 |
| ↳ Path searches | 373.33 | 644.76 |
| Snapshot publication | 24.59 | 47.79 |

Water selection and route creation are inclusive timings. The indented costs in those groups are already counted. The normal phase totals deduct nested route calls. The logged reservation cost measures committing an available claim. Checking whether candidates are free is included in candidate selection.

The access scan and the 708 uncached water paths dominate the stall. The entire advance made 952 route requests, including 939 searches. A safe first change would maintain the count of unclaimed banks in each existing spatial group and skip full groups. Preserve storage-first ties, original bank order, reachability checks and immediate reservation. Then profile batching the independent path searches after choices are fixed, verifying identical paths and applying results in the original order. Delaying thirst or assigning people to different minutes would change gameplay.

## Remaining gap

At 1×, 135 of 1,440 advances exceeded the 100 ms minute budget. At 5×, 1,440 exceeded 20 ms. The current 5× run needs 2.93× the measured throughput. Removing all discovery time would still leave 70.27 s against 28.8 s. Movement took 14.58 s, needs and arrivals 12.95 s, and production and industry 12.33 s. These are separate from path calls and publication. Water selection and route creation together took 4.28 s across the day. Improving those two costs would help the worst pauses much more than the daily average.

## Regression checks

Twenty headless runs of 18 test scripts passed 6,445 checks, including the GDScript fallback, native movement, paused selection and editing, historical snapshots, workplace traffic, construction, combat, needs and logistics. The native differential case drove a lorry across a work stand without displacing the worker or adding distance.

The original [river test](../tests/river_water_test.gd) also failed on the pre-change code. It assumed an initial communal water stock, a completed pump and immediate service during travel. The revised fixture uses the base map with its initial stock, installs completed scenario buildings and lets travellers reach their destinations. It checks the thirst alarm at the half-hour boundary and recovery after dispatch. All 816 river checks passed on both versions. The water service rules are unchanged.

## Reproduction and scope

[Benchmark](../tests/benchmark_day.gd) · [Comparison script](../tests/compare_days.gd) · [Timings and hourly digests](simulation-publication-results.json)

The four days ran one at a time with Godot 4.6.2 headless and the automatic release Rust backend for routing and movement. All changes here are GDScript. Seed 42 creates 874 deposits. The fixture begins at noon with 570 people at work stands and 430 on initial 12 m trips including all 230 drivers. Normal decisions follow. The replay has no continuous forced freight or combat. Setup, initial publication, logging, digest calculation, UI and rendering are untimed. The simulation receives synthetic 60 Hz inputs. The reported time is compute time, so hitting a day budget does not guarantee smooth frames.

From the game root with the [native extension](../native/README.md) built, run each command after the previous one finishes.

```sh
godot --headless --quit-after 1 --script tests/benchmark_day.gd -- 1 24 > /tmp/rebirth-publication-1.log 2>&1
godot --headless --quit-after 1 --script tests/benchmark_day.gd -- 5 24 > /tmp/rebirth-publication-5.log 2>&1
godot --headless --quit-after 1 --script tests/compare_days.gd -- /tmp/rebirth-publication-1.log /tmp/rebirth-publication-5.log
```
