# Getting the simulation closer to sustained 5×

> This report covers an earlier stage of the migration. See [current measurements and verification](simulation-throughput.md) for the review build.

The [shared grid results](simulation-grid.md) cover the implementation and the two profiles proposed below. This document records the earlier design review.

**Keep the simulation inside the existing Rust extension.** The first code experiment I would run is to consolidate movement into one spatial grid. It has a well-defined reference algorithm and a measured 6.18 s of preparation and overlap checks to target. In parallel with that investigation, measure why each person is republished and where production spends its time. Use that evidence to scope a larger transfer of workplace state to Rust. Address the morning stalls separately. Keep the GDScript path as the reference during development.

This is a design review of the [source tracking replay](simulation-tracking.md). It includes 20 focused reviews by GPT-6 Luna at high reasoning effort, checked against the code and logs. The measurements below predate the shared grid.

## The size of the problem

The seed-42 day used 1,000 people including drivers, 200 pickups, 30 lorries, 520 buildings and 874 deposits. It took 69.33 s at 1× and 68.93 s at 5×. The 5× budget is 28.80 s, leaving **40.13 s to remove**, or 58.2%. Headless capacity is 2.09×. Input is synthetic at 60 Hz, with no rendering, UI queries, setup, logging or checkpoint hashing charged to the advances. The fixture starts with 570 workers at stands and 430 short trips. It does not sustain continuous freight or combat.

* **Most time is outside the timed extension calls.** Summing the inclusive observers gives 6.59 s, including binding overhead and work nested inside calls. In the generous thought experiment where all that time disappears and everything around it stays the same, the day still takes at least 62.34 s. This is an upper bound on savings from accelerating just those timed regions. The remaining time includes GDScript preparation, engine work, allocation and applying results.
* **An ordinary minute is already too expensive.** The fastest completed 5× minute was 24.49 ms against a 20 ms budget. All 1,440 missed. The median was 34.42 ms. The 324 minutes with zero route requests still took 13.44 s in aggregate. Even discarding the slowest 10% of minutes entirely would leave 48.57 s. Smoothing spikes matters for responsiveness and cannot close the throughput gap alone.
* **Better ownership matters more than lower byte counts.** The previous change cut numeric traffic by 44.6%, while the fresh 5× comparison improved 8.8%. Vitals exchanged 62.09 MB in calls timed at 37 ms. The production phase spent 11.68 s with just 63 ms inside its main Rust calls. The expensive work to investigate is how the game prepares and consumes these calls.

All calculations use the `after5` entry of [machine results](simulation-tracking-results.json), and the `after`, speed 5 rows of the original minute timings and [call timings](benchmarks/source-tracking-boundary.csv). The sum of per-minute advances omits frames with no completed step. Phase totals and crossing timers overlap and must not be added together.

## What has to get faster

| Change to measured work | Day time | Compute capacity |
| --- | ---: | ---: |
| Current 5× run | 68.93 s | 2.09× |
| Make all timed native calls twice as fast | 65.64 s | 2.19× |
| Make all routing instantaneous | 65.74 s | 2.19× |
| Make publication, movement and production twice as fast | 48.62 s | 2.96× |
| Make those three groups plus arrivals, dispatch, needs and warmth three times as fast | 31.29 s | 4.60× |
| Make that wider group four times as fast | 26.59 s | 5.42× |

These are independent what-if calculations. For each row, subtract the targeted cost from 68.934 s and add back that cost divided by the assumed speedup. Compute capacity is 144 divided by the resulting time. They assume everything else stays fixed. A fourfold improvement in a phase is an experimental target. Neither Rust nor four cores guarantees that result.

The top three groups total 40.63 s. They would have to lose 98.8% of their time if everything else stayed fixed. The wider group totals 56.46 s. Reducing that to **16.33 s** would get the day to 28.8 s with the remaining 12.47 s unchanged. That is a much more useful target for an architecture experiment, although still demanding. Any new synchronisation or omitted UI costs consume additional time.

## Proposed architecture

Use the existing [RebirthWorld](../native/src/lib.rs) as a stateful simulation service inside the game. Godot continues to own input, presentation and the UI. Move one connected set of decisions at a time into Rust. A system that owns a field also owns changes to it. Persisting another mirror of the same field and comparing it every minute would retain much of the current cost.

| Boundary | Contract |
| --- | --- |
| Start, restore or map replacement | Initialise native tables from the authoritative state once. Keep stable IDs and a separate ordering vector. Invalidate reused slots when actors or the map change. |
| Commands | Apply ordered edits at the current command boundary, including while paused. Return the result and a detached revision before the next UI read. |
| Simulation | Keep the existing game clock, one-minute peace steps and 20-second combat steps. Preserve partial minutes, pending time and all current decision intervals. Use the existing phase order and commit reservations and stock changes in the original order. |
| UI and snapshots | Emit immutable columns for frequent motion, animation and timers. Share unchanged historical data. Provide one bulk pose read, plus details by ID and generation. Keep delayed reads independent of the live world. |
| Saves, unsupported operations and migration | Materialise exact current fields at a well-defined boundary. While a subsystem stays in GDScript, reconcile changes where they occur. Apply fallback before mutation or restore a complete checkpoint to avoid duplicate consumption. |

### Why start inside the game

* **Keep one authoritative simulation.** [SimulationSession](../scripts/simulation_session.gd) currently executes commands synchronously and publishes their outcome. An external service that mirrored existing fine-grained calls would have to exchange data, order commands, acknowledge paused edits and coordinate save/load across processes. Isolation could help a future multiplayer or dedicated server. The current headless benchmark provides no evidence that IPC would improve throughput.
* **Separate responsiveness from throughput.** A background worker owning plain Rust data could let the renderer keep drawing the last complete frame. It still has to compute the next step on time. Start synchronously so timing and correctness remain easy to compare. Later test a worker with ordered command barriers, a bounded queue and a visible backlog counter. Never drop game time or silently overwrite an important alert when coalescing presentation frames.
* **Keep parallel jobs independent.** Use stable input indices and merge results in simulation order. Earlier actors change collision positions, bridge loads, bed claims and inventory availability for later ones. Keep those effects serial. Existing [path staging](../native/src/routing.rs) is a useful model. A population threshold by itself predicts neither the amount of work nor the cost of splitting it.

## First experiment and next steps

### Measure one ordinary minute before extending the port

The two most useful questions are how often a person gets republished for **only** a timer, interval end, pose or working-state change, and how much production time goes into static checks, crew preparation, the transaction and applying results. Count the reasons separately and in combination. Include the cost of maintaining the counters in a separate diagnostic run.

Read the results as a decision tree. If repeated validation dominates the 748,800 daily building visits, compile the static checks first. If changes to work clocks and histories dominate the 1,154,104 sampled people, test the workplace experiment below. If those affect too little of the day, prioritise the movement adapter and service lists after the grid experiment. Use the measured cost of the eligible work as a ceiling before writing a replacement.

### 1. Remove duplicated work in movement

The 5× run spent 4.49 s building the script grid, 1.69 s repairing overlaps, 5.46 s in the adapter and solver, and 2.64 s applying movement. The native movement observer measured 3.15 s inclusive, which overlaps the solver and detour timers. Treat the phase totals as the budget.

[The script movement pass](../scripts/settler_movement.gd) rebuilds a spatial index and tests overlaps before calling [the adapter](../scripts/native_movement.gd). [Rust then constructs its own 4 m grid](../native/src/movement.rs). Bring the input order, parked vehicle representation, initial bridge loads and overlap repair into one native frame. Use the current script logic for unsupported steps. Keep the seven repair rings, 16 headings, exact distance and travel checks and actor order. Include repaired people who had no active route. Workers on valid stands remain outside collision checks but still count toward deck load. Test parked, moving, hand-pushed and low-fuel cases.

The script grid and overlap checks account for 6.18 s. Start by comparing both grids in the same replay before switching which one supplies the overlap decisions. Check membership, order, bridge loads and positions before and after repair. A smaller fallback experiment is to update the script index incrementally on moves, stand changes, teleports, parking and boarding while retaining the full ordered overlap pass. Some of that work must still happen. Measure the cost of building the Rust inputs before crediting savings. Later, the initial unobstructed pedestrian pass is a plausible parallel candidate because it excludes drivers and decks, and motor positions have not advanced. Merge grid changes and tread records in actor order before the swept movement loop. Profile serial cost by eligible count first. Keep vehicle contacts, short steps and reroutes in stable order.

### 2. Give Rust ownership of working time for an ordinary crew

Begin with a narrow slice of the workplace cycle. Select assigned workers on a valid stand with no path, service, cart, combat or construction. Record how many person-minutes qualify and how frequently eligibility changes. Compare actual time in this group against the total before investing in a larger port. The initial 570 workers do not imply 570 are eligible all day.

* **At the current needs step**, let [Rust's retained vitals](../native/src/settlement.rs) update its own counters. Maintain exact repeated arithmetic, hold logic and exposure after movement. Half-hour drain, drinking credit, clocks visible on save, and day changes remain observable. A shared, immutable generation supplies selected-person reads. Start by maintaining live access for immediate readers, such as wake checks and service interruptions.
* **At arrivals**, preserve the history of time assigned to work. [Dispatch](../native/src/dispatch.rs) records some work intervals even when production will fail. Store completed intervals separately from the current interval's mutable end. Freeze that end in each snapshot. Trim using the existing seven-day rule. A failed recipe must not erase this history.
* **During production**, use the existing [ordered Rust ledger](../native/src/factory.rs). Only productive work earns skill practice. Keep the original order for qualifying operators, shared inputs, competing outputs, pumps, research and construction. Resolve peer and mentor credits using the same pre-award levels and 10 m tests. Use the prior working state for animation until the same point in the step where it changes today.
* **At publication**, supply working state, animation, task progress and timers as packed columns. Coalesce intermediate changes for publication only. A person who is marked resting during arrivals and goes back to work during production may have the same final status as before. The simulation still needs to see both transitions. Update staffing when active work, assignment or a saved post changes. Preserve old snapshots by retaining immutable generations.
* **On departure or an exception**, transfer the exact state at that boundary and resume the existing path. Track departures, role changes, tools, health, stock changes, eligibility and commands at their writers. Check every mirrored field against the original before removing write-back. Stop if synchronization and extra UI reads erase the measured gain.

This experiment establishes the cost of transferring ownership. It cannot deliver 5× on its own. Do not keep a permanently separate simulation for people at work. Reuse the same native fields and ordered phases for movers and service users as coverage expands.

### 3. Eliminate repeated preparation

| Area | What to try | Important constraint |
| --- | --- | --- |
| Factory | Compile static recipe checks once per recipe and building kind. Retain ordered crews and invalidate changed membership or attendance. Avoid building arrays for sites whose inputs still match. | [The current production loop](../scripts/world_state.gd) runs construction, support and industrial logic too. Keep special sites, orders and flushes. Stock, capacity, condition, tools, research, skills and access remain live. |
| Dispatch | Maintain an ordered set of people with pending needs, deadlines, services, holds, fear or a possible supply visit. Compute actor-local decisions from the state at the start of the phase. Apply effects in the daily rotation. | A person near supplies can become eligible during the pass because an earlier person returned a bottle. Preserve live provisioning, fear resets, day changes, rest and retries. Include a full-pass fallback until every writer is covered. |
| Occupancy and heat | Share verified attendance and location facts where valid. Invalidate on position, path, job, building state, fire or layout changes. | [The current heat cache](../scripts/world_state.gd) constructs an array key per check. Measure that separately. Preserve post-movement exposure and changes of state inside a minute. |
| Building and world publication | Split dynamic progress and status from the infrequent detached records. Measure world fields individually. Reuse frozen terrain when the same world and revision guarantee unchanged data. | The 2,065 native building submissions count mutable branches. Scalar progress can change without one. The building revision omits operation fields and nested containers. Reusing solely by revision could silently publish old values. Retain full validation for explicit publication, loads and commands. |

### 4. Fix bursts independently

| Minute ending | Proposed change | Guardrail |
| --- | --- | --- |
| 06:00 | Use a vehicle-only obstacle query for ordinary pedestrian tent exits. Build the vehicle list lazily for the arrivals pass, refreshing driven and parked positions on changes. This attacks 289 complete rebuilds. | Keep walkability and bridge admission checks. Fall back for visitor spreading, motor movers and uncertain edits. An indoor driver can still exclude a cart from the parked list. Arrivals took 643 ms here at 5×. |
| 07:01 | Build live building claim counts during the existing water index pass. Compare whole physical units against other people's claims, and retain the global stock gate. Cache ordered storage perimeters. | [A failed trip](../scripts/settler_needs.gd) clears the source but leaves [the tile reserved](../scripts/water_access.gd) until the pass resets. Keep the two lifetimes separate. Preserve storage-first ties, original bank order and reachability retries. All water selection cost 2.11 s for the day. |
| 07:31 | Stage a bounded set of likely bed routes, using existing connectivity labels. Keep tent choice, capacity and assignment in the original order. Discard unused paths and handle misses normally. | [Calling can_reach](../scripts/terrain_navigation.gd) speculatively can increment counters or perform a real search. Avoid it. Insert into the FIFO only at the normal request. Check wasted searches and exact tied paths. All searches took 472 ms here at 5×. |

The labels are the end of each advance. These costs are already inside the measured phase totals. Count them once. Fixing the 06:00 spike is the first choice for visible smoothness. A speedup at that minute alone would save less than one second over the full day.

## How to decide whether to continue

1. **Reproduce a control.** Run at least three alternating pairs of the existing and experimental releases, one process at a time per speed. Use identical initial state and workload. Report the median and range of full-day time, phase time, p95, p99, peak, backlog and step counts. Compare wall time and individual phase changes. The same prior 5× build previously varied by 5.74 s between runs.
2. **Measure the boundary of each experiment.** Split preparation, native call, application and publication. Count candidates, changed records, actual native work, fallbacks and list maintenance. Compare normal minutes separately from the three bursts. Keep optional fine-grained probes out of the headline comparison. Include a sustained freight run, mixed services, combat and a second day before extrapolating.
3. **Require stronger equivalence.** Keep [the current checks](../tests/compare_days.gd) for 24 hourly checkpoints, 1,440 minute records, path counts and no pending time. In a separate validation replay, compare exact state at each minute and combat substep. Include actual fear because [the save projection](../scripts/data/settler_data.gd) writes zero for that field. Log chosen worker IDs, reservations, grade and quantity of stock movements, paths, bridge loads, tread order and per-actor deadlines at the phase where they occur. Check the first divergence.
4. **Read old views independently.** [The existing verifier](../tests/benchmark_day.gd) supplies the current row to the sampler, so a revision error can make it reuse the same stale field. Compare against a fresh capture without sharing prior records. Cover nested edits, removal, reordering, ID reuse, paused commands, save/load, and retained snapshots queried several steps later.
5. **Time the real consumer.** [The view](../scripts/world_view.gd) walks all poses and updates scene data each physics tick. [The summary](../scripts/main.gd) scans poses and refreshes roster labels every 0.2 s. Benchmark first pose read, summary, an open panel, whole-roster reads and memory with older generations held. Then measure rendered frame times and input latency separately. Update changed scene properties once per publication and interpolate visible motion per frame. Preserve selection, collisions and access to off-screen people.
6. **Expand only on evidence.** Require equivalence and a repeatable reduction in total time including adapters and consumer reads. If the largest gain comes from suppressing UI work, classify it as a presentation improvement. If reconciliation costs dominate, change the ownership boundary before adding workers or extending the same design.

### Ideas I would defer

* Skipping snapshots until the first UI read can make a headless replay appear faster. The real view requests poses on physics updates. Retain the benchmark's publication count and include first reads when testing a cheaper representation.
* A general event scheduler would need to reproduce every change to stock, service state and movement. Begin with a sparse dispatch list and specific deadlines. Avoid fast-forwarding sleeping actors through changes that could wake them.
* A general-purpose thread pool adds coordination to small calls. The existing path planner already takes advantage of independent queries. Test its current threshold of 32 uncached routes against the actual batch sizes. For pedestrian work, first measure cost at increasing eligible counts and enable workers only above a demonstrated break-even point.

### Future map constraint

The [10 × 20 km goal](map-feasibility.md) gives 50 million cells at 2 m spacing. The [current native navigation code](../native/src/navigation.rs) reserves space for eight edges per cell. With 16 bytes per edge, that alone is roughly 6.4 GB of allocation capacity. A search arena adds about 1.45 GB at 29 bytes per cell on a 64-bit target. These are layout estimates. Actual resident memory depends on allocation and use. Use global cell IDs with paged terrain and search storage, allocate only touched pages, and test paths across page boundaries with unchanged neighbor order, slopes, corner checks and tie-breaking. Avoid making an entire new map copy per worker or snapshot. Treat this as a future capacity requirement, separate from current-day savings.
