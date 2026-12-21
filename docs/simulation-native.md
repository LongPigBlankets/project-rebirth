# Native simulation performance

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

**The final release processed the 1× day in 104.3 seconds against a 144-second budget. The 5× day took 111.2 seconds against a 28.8-second budget.** At the measured 5× rate, the simulation would need another 3.86× improvement. This measures headless throughput. The slowest call at 1× still took 2.07 seconds.

The seed-42 settlement contains 1,000 people, 200 pickups, 30 lorries and 520 buildings on the existing terrain. Each run covers one full day from noon to noon. All 24 hourly SHA-256 digests, activity counts, route requests, cache hits and search counts matched across the optimized GDScript and native runs. The [pre-change 1× control](simulation-profile.md) also matched all 24 state digests. Every run published 1,440 snapshots and ended with zero time pending.

## Throughput

| Backend | Requested | Time | Budget | Achieved | Target reached | Longest advance |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Optimized GDScript | 1× | 380.1 s | 144.0 s | 0.38× | 37.9% | 10.41 s |
| Optimized GDScript | 5× | 322.7 s | 28.8 s | 0.45× | 8.9% | 12.03 s |
| Rust, first build | 1× | 101.1 s | 144.0 s | 1.42× | 142.4% | 2.79 s |
| Rust, first build | 5× | 97.3 s | 28.8 s | 1.48× | 29.6% | 1.57 s |
| Rust, final build | 1× | 104.3 s | 144.0 s | 1.38× | 138.1% | 2.07 s |
| Rust, final build | 5× | 111.2 s | 28.8 s | 1.29× | 25.9% | 1.51 s |

The first release used the explicit Rust setting. The final release used automatic selection after a rebuild with named actor flags and fixed-width input rows. Both releases ran all 8,289 searches and all 1,440 movement steps in Rust during each day. The cache served the remaining 27,361 of 35,650 route requests, including 25,705 traffic detours.

The headless processes ran one at a time on a Mac17,9 with 18 logical CPUs and 24 GiB RAM, using Godot 4.6.2 and release builds of the Cargo crate. Other work continued on the machine. In particular, system load fell between the GDScript and Rust runs. Even unchanged GDScript sections became faster. These observations describe the measured runs and cannot isolate the effect of the language change.

## Time by section

Values are seconds per day. The Rust columns use the final build.

| Section | GDScript 1× | Rust 1× | GDScript 5× | Rust 5× |
| --- | ---: | ---: | ---: | ---: |
| Snapshot publication | 72.89 | 31.60 | 58.85 | 33.75 |
| Minute preparation | 24.52 | 16.57 | 21.26 | 17.70 |
| Movement and collision handling | 161.24 | 16.29 | 143.96 | 17.50 |
| Needs, services and arrivals | 29.37 | 14.74 | 21.19 | 14.55 |
| Production and industry | 27.40 | 13.58 | 22.74 | 14.84 |
| Path calls | 50.52 | 4.30 | 42.52 | 4.74 |
| Remaining work | 14.15 | 7.21 | 12.22 | 8.16 |

Movement includes the GDScript spatial index and overlap pass. The Rust portion, including data transfer and write-back, took 11.05 s at 1× and 11.71 s at 5×. Nested route calls are counted only under paths. Preparation covers site refresh, deposit checks, research, discovery and bridge checks.

At 5×, publication alone used 117.2% of the day budget. Removing path and movement costs entirely would still leave 89.0 s. The next candidates for profiling are publication of changed records and work repeated at the start of every minute. The busiest hour in the final 1× run was 18:00–19:00, with 766 people on water tasks by the end. Trace individual advances in that window to find the cause of the remaining stalls.

## Reproduction and limits

See the [build guide and replay commands](../native/README.md), [native measurements](simulation-native-results.json) and [GDScript measurements](simulation-profile-results.json). The final recorded digest is `2a67c127849c09071ebd176ea46f127dac56772df224bf95ab8d3ea299ce9355`. The direct [differential test](../tests/native_simulation_test.gd) also compares movement after each step in five smaller scenarios with traffic, bridges, refuelling and combat.

The replay uses the same frozen catalogues and synthetic 60 Hz input for each speed. It starts 570 workers at workplaces and 430 travellers on 12 m trips, including the 230 drivers. Normal simulation decisions follow. There is no continuous freight dispatch or fighting in the day replay. Map setup, initial publication, checkpoint encoding, UI and rendering are excluded. Equality at hourly checkpoints does not prove equality at every intermediate step or on every map.
