# Full-day simulation replay

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

Both speeds reached the next noon with 1,000 settlers, 1,440 snapshot publications and zero unprocessed time. The state hashes and activity counts matched at all 24 hourly checkpoints. Neither speed met its real-time budget.

| Requested | Budget (s) | Measured (s) | Achieved | Target speed reached | Speedup needed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1× | 144.0 | 619.9 | 0.23× | 23.2% | 4.30× |
| 5× | 28.8 | 616.6 | 0.23× | 4.7% | 21.41× |

The game runs 600 simulated seconds per wall second at 1×. A speed setting changes how quickly the clock requests work. Each run must still process a full day of decisions.

## Time spent

| Requested | Path calls (s) | Publishing (s) | Other work (s) | Slowest advance (s) |
| --- | ---: | ---: | ---: | ---: |
| 1× | 130.6 (21.1%) | 196.4 (31.7%) | 293.0 | 18.0 |
| 5× | 122.2 (19.8%) | 202.1 (32.8%) | 292.3 | 16.1 |

Each run made 35,788 path requests, including cache hits. The path timer wraps the navigation path call. It excludes water-source selection, checking known connectivity, building movement waypoints and walking them. Other work includes those costs, collision checks, services, production and the rest of the simulation. Percentages are shares of total timed execution.

## Hourly evidence

Elapsed times are per hour. Counts describe the end of the hour, except path requests, which cover the whole hour. The water column counts settlers on a water task, including travellers and those waiting for access. The indoor column counts settlers inside buildings. These counts can overlap with moving.

| Hour | Game clock | 1× (s) | 5× (s) | Path requests | Moving | Water | Indoors | Producing |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 13:00 | 16.9 | 15.7 | 244 | 200 | 0 | 0 | 285 |
| 2 | 14:00 | 11.5 | 14.4 | 46 | 197 | 0 | 0 | 285 |
| 3 | 15:00 | 13.9 | 13.4 | 16 | 157 | 0 | 0 | 285 |
| 4 | 16:00 | 11.6 | 9.3 | 36 | 122 | 0 | 0 | 285 |
| 5 | 17:00 | 9.6 | 14.4 | 53 | 77 | 0 | 0 | 285 |
| 6 | 18:00 | 13.5 | 10.0 | 85 | 21 | 0 | 0 | 285 |
| 7 | 19:00 | 37.9 | 39.7 | 2778 | 626 | 766 | 0 | 0 |
| 8 | 20:00 | 25.9 | 24.8 | 1802 | 702 | 487 | 0 | 34 |
| 9 | 21:00 | 34.4 | 33.3 | 1724 | 606 | 262 | 0 | 58 |
| 10 | 22:00 | 27.8 | 28.4 | 1892 | 479 | 218 | 0 | 115 |
| 11 | 23:00 | 46.9 | 61.3 | 2377 | 583 | 189 | 69 | 159 |
| 12 | 00:00 | 49.1 | 43.7 | 1536 | 438 | 157 | 143 | 193 |
| 13 | 01:00 | 36.2 | 29.2 | 2489 | 458 | 212 | 220 | 130 |
| 14 | 02:00 | 22.5 | 25.4 | 1900 | 393 | 164 | 273 | 130 |
| 15 | 03:00 | 31.7 | 31.5 | 2136 | 436 | 201 | 288 | 88 |
| 16 | 04:00 | 26.0 | 21.0 | 1886 | 447 | 151 | 289 | 78 |
| 17 | 05:00 | 19.5 | 17.7 | 1632 | 351 | 126 | 289 | 135 |
| 18 | 06:00 | 26.2 | 29.1 | 1864 | 531 | 109 | 0 | 144 |
| 19 | 07:00 | 38.0 | 39.2 | 2173 | 557 | 193 | 0 | 172 |
| 20 | 08:00 | 40.2 | 45.7 | 2594 | 613 | 138 | 15 | 12 |
| 21 | 09:00 | 28.3 | 23.6 | 1840 | 366 | 118 | 147 | 40 |
| 22 | 10:00 | 21.8 | 22.8 | 1647 | 218 | 61 | 204 | 50 |
| 23 | 11:00 | 19.2 | 12.3 | 1515 | 181 | 58 | 230 | 51 |
| 24 | 12:00 | 11.4 | 10.9 | 1523 | 183 | 70 | 240 | 59 |

The common starting water allowance expires at 18:00. The next hour combines a wave of drinking trips with disrupted production. Bedtime at 22:00 and waking at 06:00 create further routing demand. Profile the same transitions before choosing the next optimisation. Measure source selection, repeated searches, vehicle avoidance and returning to a parked vehicle separately.

## Reproduction and limits

The [standalone replay](../tests/benchmark_day.gd) uses the existing generated terrain with seed 42, 874 deposits, 520 scenario buildings and 1,000 settlers. Initially 570 have workplace assignments and 430 have 12 m trips, including the 200 pickup and 30 lorry drivers. The replay then follows ordinary simulation decisions. The fleet receives no continuous dispatch stream. There are no enemies. [Separate tests](../tests/day_cycle_test.gd) cover combat cadence, freight compatibility, driver selection, tank swaps, reservations and save/load.

The two Godot 4.6.2 headless processes ran concurrently with other test and asset work. These single samples measure throughput under shared machine load. They do not establish isolated hardware performance or frame rates. The clock receives synthetic 60 Hz calls. Timing covers simulation and publication, excluding setup, initial publication, checkpoint hashing, rendering and live UI consumers.

From the imported project root, run these commands individually for isolated measurements.

```sh
godot --headless --script tests/benchmark_day.gd -- 1
godot --headless --script tests/benchmark_day.gd -- 5
```

[Full timing and checkpoint data](simulation-day-results.json) include SHA-256 digests of binary game state covering the clock, people and routes, buildings and progress, inventory, frontier and fleet, combat, research, terrain, traffic and event records. They exclude internal caches and scene nodes. The final digest is `905d02e448bf7be602f636ab4364e29ce1515088838211214a71896316e1c331`. This comparison checks speed consistency under the revised rules. It does not establish equality to a previous version of the game or to every intermediate frame.
