# Simulation commands and snapshots

See the [current benchmark and boundary audit](simulation-throughput.md)
for measurements and the [extension guide](../native/README.md) for build
and replay commands.

Earlier reports cover [the migration](simulation-migration.md),
[tracking changes at source](simulation-tracking.md), [the spatial grid](simulation-grid.md),
[production and work snapshots](simulation-work-cache.md), [batched routes](simulation-batching.md),
[shared state](simulation-persistent.md) and [snapshot fields](simulation-columns.md).

`SimulationSession` owns `WorldState`. UI commands carry values and stable IDs.
The session copies each request, resolves its IDs and applies it in order
between complete simulation steps. Commands also work while paused.

## Clock and decisions

All deadlines use game time. Both speeds feed the same accumulator, including
when switching speeds or loading a partial minute. No elapsed time is dropped.

| Interval | Work |
| --- | --- |
| 20 seconds while enemies are present | Targeting, movement and combat. Short internal checks resolve weapon cooldowns and swept collisions. |
| One minute | Travel in peace, arrivals, interrupted jobs, production progress, active services, environmental exposure and practice credit. |
| 15 minutes | Idle job selection, automatic visits, bedtime opportunities and retries for unavailable water. |
| 30 minutes | Hunger, thirst and sleep drain. Partial uphill effort and time awake accumulate between updates. |
| One hour | Health and happiness, renewable deposits and publication of changed ground wear. |
| Midnight | Skill awards, daily warmth accounting and recovery of worn grass. |

A minute split by combat still runs minute-level production once. The
presentation interpolates movement between published positions. The clock
remains authoritative for all decisions.

Active workers earn practice in their actual domain. A 10 m grid limits peer
and mentor checks to nearby workers, followed by an exact distance check.
Awards use the completed day's practice. A newly qualified worker can mentor
on the following day.

A meal reserves one unit at dispatch. The goods report counts it as reserved.
Arrival consumes it and starts eating. Completion is the first half-hour mark
at least 30 minutes after arrival. For example, arrival at 12:01 finishes at
13:00 and arrival at 12:30 also finishes at 13:00. Restoration is applied
once at completion. Cancelling before consumption returns the unit.

## Work orders and freight

Needs run first. Idle workers retain their existing decision order. Player
orders, active jobs and services take precedence. People deliver carried
cargo, look for loose goods, try cooking when prepared meals run out and
otherwise seek a fire or tent. Cooking stations use building priority then ID.

* Each settler holds their own claims. The priority pass accounts for earlier
  decisions before the next worker chooses. Two workers can split a pile if
  enough units remain. Grades stay with their source pile and inventory token.
* Workplace stands, extraction quantities, tent beds, water access and
  incoming vehicle loads are checked before departure. A needs break retains
  the interrupted work order. Changing orders releases the corresponding
  claims. Saves retain orders, partial drain, service deadlines and cargo.
* A boarded driver can accept loose freight compatible with the vehicle.
  A right-click order on a pile collects it. Automatic haulers also need a
  route to storage. Pickups and lorries carry one base good at a time.
  Existing weight, package and deck limits apply to cargo plus reservations.
  A catalog transport allowlist restricts eligible modes. Pipe-only utilities
  cannot be assigned to a person or road vehicle.
* An empty lorry fits the appropriate body when it accepts a job. The scene
  animates the detachable tank independently of inventory. Actual loading
  still waits for arrival. The tank stays fitted until a solids job replaces it.

## Publication and scheduling

`WorldSnapshot` exposes getter-only records. It reuses unchanged data and
freezes changed branches, including vehicle cargo. Packed paths are detached.
Navigation changes invalidate the detached navigation copy. Terrain wear is
published on its hourly revision. The first request for the goods report or
a helper needing all people materializes detached data from that snapshot.
Bridge models are available for terrain queries. Other buildings are
materialized individually or as a group on the first query that needs them.
The main loop publishes after a completed update or command and reuses
snapshots during pauses.

On a regular native step, each changed person queues their roster slot
once. The session checks that the roster has the same objects in the same
order, then samples just those queued slots and updates their staffing
contributions. Unchanged rows can share the prior pose and detached data.
Each snapshot retains its own packed clock values and detailed records.
An actor whose timer changed after the native update uses exact script
values and is revisited on the next publication.

Work intervals and practice have an independent journal. Slot `i` uses
keys `2*i` and `2*i+1`. Multiple edits coalesce until publication.
Rust detaches the changed containers in `RebirthWorkFrame` and shares
unchanged private copies between generations. The native person row
contains the roster slot. The snapshot owns both the frame and the
detail cache, so even a shared row with a script timer override reads
the right minute. The first detail read seals the returned work values.
Standalone records and the reference backend keep their own copies.

A fresh session, load, roster change, renumbering, combat transition,
movement fallback or missing native timer frame requires a full sample.
Commands and explicit `publish()` calls also validate the whole roster.
This lets paused commands and direct edits replace packed values. The
session is the sole owner of the live world. A snapshot never needs to
read the live roster when a panel opens.

The renderer, vehicle view and roster read `poses` or `get_pose(id)`.
A pose contains only the next waypoint when moving, plus the shared
appearance, animation and HUD data. The needs revision is independent
of identity and assignment. Needs alarms and half-hour consumption run
in the simulation even when the UI never asks for details.

`get_settler(id)` builds one detailed record on demand. Reading `settlers`
builds the full list for queries that need it. Each snapshot retains detached
routes, practice, work intervals and exact timer values, including changes
to existing entries. Drawing never needs to copy a full path. The ID index
owns the lazy caches so a retained view cannot keep the live world alive.

### Adding simulation fields

* Give scalar identity or needs fields a revision setter. For motion or
  activity fields call `s.changed_view(Column.FIELD)` with the matching
  bit. Keep `SettlerData.Column`, `SnapshotRecord.stage_actor` and Rust
  `RebirthViewFrame::publish` in sync. An override of a native timer also
  needs `s.changed_view()` so publication checks the packed value.
* Mark in-place route edits with `s.changed_view()`. Use `s.clear_path()`
  when clearing a route. For in-place changes to work intervals use
  `s.changed_history()`. Practice credit uses `s.changed_practice()`.
* Call `s.changed_data()` for in-place changes to combat, water source,
  suspended task, recovery goods, skills, practice mode, remembered recipes
  and health components. Array and dictionary edits can bypass setters.
  Unmarked in-place edits outside the session can leave the next automatic
  snapshot stale. Use commands or explicitly publish after such edits.
* Add the matching slots to `SnapshotRecord`. Keep slot names and sampled
  fields in the same order. Buildings still use per-building revisions and
  container comparisons. Run the publication and native core tests, then
  run the replay with `--verify-publication` to check against full sampling.

### Native state

The Rust population shares roster slots between motion, decision facts and
needs. The movement packet includes the original roster index even when
stationary workers are left out of the solver. Decision inputs are
invalidated by instance, identity and needs revisions. The live byte covers
travel, combat, needs alarms, bed validity, cold and timer overrides. Changes
to the source fields must update the appropriate revision or the live byte.
The verification mode recomputes the old flags at all three phase boundaries.

During an incremental publication, stable actor records are shared. A
detached native frame carries activity and pose updates. A first projected
row sends every column. Subsequent changes supply the slot, flags and field
mask together. Unchanged motion and labels come from the previous immutable
row. A new base record removes the projection. Paths and nested
edits still take a fresh sample. A late timer change uses the explicit
values until the next native step. Building operation changes share the
detached scalar and container fields. A matching production slot supplies
progress directly. First access resolves a single actor or the full roster
and the building list is projected on demand. A paused publish, roster
change or unsupported step takes the full sampling path.

Rust retains the previous ordered movement frame. GDScript validates
identity and transmits the order plus changes to pose, motion parameters,
fuel and routes. An unchanged route keeps its progress across other edits.
Movement results contain changed actors, vehicle updates and ground wear.

Active workplace assignments use a separate journal on each world. An edit
to `workplace_id` queues the slot and assignment. Rust updates the ordered
membership of affected workplaces at the same point where the reference
path indexes crews. Roster changes or transfers between worlds rebuild the
index. The verification replay checks every index against the reference.

The native factory retains recipes, production orders and committed stock
balances per world. Orders follow building instance IDs. The adapter compares
each flush's full priority list with the last one. An empty sequence packet
reuses the last ordering. Empty flushes make no call. A header patch preserves worker
qualification when the crew inputs are identical. The next flush removes
retired slots. Within one pass, sites of the same kind and recipe
share a plan. The adapter reuses the last Rust eligibility result only
when the complete ordered rules match. Damage, mode, research gates, local
buffers and stock remain live. Construction and support sites keep their
special handling. Each changed order updates the qualified worker indices
and rate. The adapter checks the recipe, site identity and revision, walls,
ordered crew identity, scalar and needs revisions, position, route presence,
combat and skills before reusing inputs. Changes to eligibility fields
must invalidate the corresponding check. The verification replay compares
reused inputs with fresh worker evaluations.

GDScript reconciles external stock edits and changed
order inputs at each flush. The factory selects attending workers
by qualification, computes their joint rate and checks inputs and local output
capacity in building priority order. Every completion updates the working
balances before the next building. The adapter applies the resulting ledger
and physical effects in order. Work flushes before an intervening operation
can read or change these balances, including construction, a connected pump
and a research unlock. The GDScript reference backend keeps its independent
recipe input and completion schedule.

## Navigation and collisions

Routes use the existing eight neighbours, with blocked corners, cliffs, walls
and bridge rules. Searches share a bounded cache of 4,096 results keyed by
ordered endpoints and the sorted set of temporary obstructions. Each caller
gets a separate copy. Partial paths bypass the cache. A full cache evicts
one entry at a time in insertion order.

The [Rust extension](../native/README.md) handles full terrain paths,
connected regions and movement when installed. It also owns the FIFO and
aligns reroutes to vehicle lanes. Detours share the same cache as demand
routes. A permanent terrain edit drops the native map and all its caches. For the GDScript fallback,
after 64 ordinary terrain searches on unchanged terrain, navigation builds a
second graph with only legal edges, in the original neighbour order. This
saves repeated GDScript corner and wall checks. Uphill costs still depend on
travel direction. Connected regions are labelled at that point or on the
first failed reachability check. Beds, work stands and water points can
then share the same reachability data. Local detours use the editable graph
and leave the shared graph intact. Permanent layout edits clear both the
cache and the compiled graph. This trades memory and a one-time build cost
for faster repeated searches.

When only river access is available and all participants are independent,
the native core reserves banks in daily dispatch order and stages the paths
in a batch. A staged path enters the FIFO cache at its normal request. The
service pass discards unused results. For mixed sources and occupied banks
with known connectivity, Rust indexes storage approaches first and river
banks second. Access claims last the pass. Store claims change on booking,
release, failure or retry. The adapter sends current balances on each query.
The requesting actor's own claim is excluded. Map and service changes
invalidate the index. For the reference path or unknown reachability,
access points are grouped into 32 m cells once per service pass.
Groups farther than the current best candidate can be skipped. Each
settler still checks live reservations and walkability. Ties prefer storage
and then the original order of banks.

On job and needs boundaries the script sends the dispatch plan to
`sleep_requests`. Rust filters and rotates candidates in dispatch order.
GDScript counts occupied beds separately from live claims and sends
origins and ordered tent doors to `bed_routes`. The native planner queues
the first walkable door per connected region and tent. The queues share
remaining capacity. Two people on the same tile consume two predicted beds
even when their path can be solved once. A reservation is made only by
the ordinary service pass. A staged search requires the exact live start
and end on the same terrain with no temporary blockers. A changed job,
water diversion or released bed can make a prediction unused. Discarding
that result leaves FIFO order unchanged. The existing river batch has
precedence. Vehicle detours keep observing live positions in actor order.

Movement builds an ordered list of travellers and keeps stationary obstacles
in the spatial index. Flat, unobstructed walks can advance across whole
waypoints. Slopes, bridges and nearby traffic keep ordered short swept steps.
Bridge loads update as people and vehicles enter and leave. Filtered queries
let pedestrians and wheelbarrows pass through each other while detecting
motor vehicles. Motor vehicles also block each other, including parked ones.
A stationary worker at a usable assigned work stand is outside vehicle
avoidance and overlap repair, even when waiting for inputs. Builders on
their assigned stand at an active construction site also qualify. The worker
rejoins the index on departure, a needs interruption, combat or boarding.
Stationary workers and parked wheelbarrows still contribute to bridge loads.

Rust rebuilds one 4 m grid per supported step from the ordered actors and
parked motors. Initial overlap repair updates this grid and deck loads before
travel, including for actors with no path. Repairs do not consume fuel or
add wear. The final grid can answer ordinary pedestrian tent exits during
arrivals after the live motor positions match. A driver interruption ends
reuse. Bridge admission stays live. Visitor spreading, other external queries
and unsupported steps use the script index.

## Verification

From the game root, run the targeted regressions and the full-day replay.

```sh
godot --headless --script tests/day_cycle_test.gd
godot --headless --script tests/simulation_timing_test.gd
godot --headless --script tests/simulation_scale_test.gd
godot --headless --script tests/simulation_boundary_test.gd
godot --headless --script tests/spatial_index_test.gd
godot --headless --script tests/publication_routes_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/benchmark_day.gd -- 1 24 > /tmp/rebirth-1.log 2>&1
REBIRTH_SIM=gdscript godot --headless --script tests/benchmark_day.gd -- 5 24 > /tmp/rebirth-5.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/rebirth-1.log /tmp/rebirth-5.log
```

The replay prints per-minute timings, hourly state digests and a final timing record.
The minute log uses the time at the end of each completed advance. Water
subtimings are nested inside phase and path totals. Logging is untimed. The
comparison script checks all 24 digests, activity and route counts, the
clock and unprocessed time. An optional third argument checks state against
a pre-change 1× replay. The profiler records phase times only during
benchmarking and deducts nested path requests from each phase. Rendering,
map creation, initial publication and checkpoint encoding are outside the
timed intervals. The day budget is 144 seconds at 1× and 28.8 seconds at 5×.
Use `--strict-minutes` when the route and water workloads should also
match exactly. See the [current measurements](simulation-columns.md), the earlier
[publication and water profile](simulation-publication.md) and the
[GDScript profile](simulation-profile.md).
