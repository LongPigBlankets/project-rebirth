# Rebirth simulation extension

This Cargo package builds an in-process Godot 4.6 GDExtension. It adapts the
indexed search in `routing-lab/solver.rs` and vector math, steering and
footfalls in `movement-lab/movement.rs`. Both were standalone prototypes.
This crate builds independently.
The [Godot licence](GODOT-LICENSE.txt) covers the original engine algorithms.

## Build and run

Use stable Rust with Cargo, the host platform's linker, Python 3 and an
imported Godot 4.6 project. Run these commands from the game root.

```sh
python3 tools/build_simulation.py
REBIRTH_SIM=rust godot --headless --script tests/native_simulation_test.gd
```

The helper runs a release build with the committed lockfile and installs
the library and descriptor under `simulation_bin/`. Restart the game after
a rebuild. Git ignores Cargo output and installed binaries. Build on each
target host before exporting. The descriptor has entries for macOS and
Linux on arm64 and x86_64, and Windows on x86_64. Only macOS arm64 has
been tested here.

The game uses the installed extension automatically. A checkout without
a build runs the GDScript implementation. `REBIRTH_SIM=gdscript` forces
the reference path. `REBIRTH_SIM=routing` enables native routing with
GDScript movement and services. `REBIRTH_SIM=rust` reports a missing or outdated extension as an
error. In PowerShell, set `$env:REBIRTH_SIM` before invoking Godot.
Remove the override to return to automatic selection.

## Code and ownership

* [navigation.rs](src/navigation.rs) builds a directed graph from live
  dimensions, elevations, walls and blocked cells. The indexed heap
  preserves the engine's float precision and ordering on ties. Temporary
  obstacles are rolled back after each search. Permanent edits invalidate
  the graph and route cache. Partial paths and flat AStarGrid2D fixtures
  continue to use Godot.
* [actors.rs](src/actors.rs) validates the entire movement input before
  consuming the last solved frame. `advance_step` reorders slots and
  patches only changed pose, parameters, vehicle and route fields. Routes
  keep their native waypoint cursor across unrelated edits. On a complete
  peaceful minute the same call advances every settler's needs, including
  workers omitted from collision checks. It also plans arrivals when no
  intervening service, half-hour drain, death or exploration can change
  those decisions. A standalone motion update leaves needs untouched.
* [movement.rs](src/movement.rs) advances unobstructed walks and the
  two-second movement loop in stable actor order. It checks slopes, bridge
  capacity, vehicles and obstructions. Collision and reservation decisions
  can depend on the actor immediately before them.
* [settlement.rs](src/settlement.rs) owns the clock accumulator, needs and
  service timers. It handles cache discovery, wellbeing, river assignment
  and combat target, cooldown and damage calculations. The clock returns
  up to 64 complete steps. A combat change invalidates the unused suffix.
* [dispatch.rs](src/dispatch.rs) plans service interruptions, arrivals
  and job priorities. Each population slot shares its target, last movement
  result and needs counters across phases. A byte of live input per person
  plus exact patches handles changes from commands and services.
  [native_dispatch.gd](../scripts/native_dispatch.gd)
  commits effects in actor order so the next person sees live reservations.
* [water.rs](src/water.rs) indexes accessible entrances, banks and claims
  for the current service pass. Each query sees current store quantities,
  claim changes and the requesting actor's prior reservation. Transfers
  and drinking remain ordered script effects.
* [factory.rs](src/factory.rs) registers recipes and evaluates workers,
  production, buffer limits and ordered inventory transactions. An earlier
  completion can supply or block a later job in the same minute.
  `recipe_eligibility` checks catalogue rules shared by sites. A changed
  production order refreshes its qualified crew indices and combined rate.
  Stock and progress advance on every pass, including cache hits.
  `advance_sites` keeps progress and crew rates by building instance. The
  ordered list is replaced whenever the sequence of a flush changes.
  An unchanged block can share a skip count with its neighbours. The
  adapter restores the last blocked status if another system wrote to it.
  A header-only change retains the prepared crew. The adapter reconciles
  external inventory changes at each ordered flush.
  [economy.rs](src/economy.rs) allocates graded inputs and matches peers
  and mentors for skill practice.
* [publication.rs](src/publication.rs) detaches changed mutable branches.
  `publish_work` produces a private work and practice frame, keyed by
  roster slot. Only a detail query needs to read the two nested containers.
  The snapshot can retain the packed movement and timer generations.
  Post-step edits take precedence over either one.
* [view.rs](src/view.rs) merges changed actor columns into a detached
  frame and captures progress directly from the factory when possible.
  Unchanged poses, timers and labels survive partial edits. The snapshot
  retains the frame and stable records. A matching movement route shares
  its immutable points and stores its cursor by value. Manual edits still
  replace the base record. A read can resolve one person or a whole
  collection on demand without reading the live world.
* [roster.rs](src/roster.rs) maintains active production crews by roster
  slot, with a separate count for UI staffing that includes suspended
  assignments. It also seeds the ordered job and space reservation indexes.
* [lib.rs](src/lib.rs) owns the Godot bindings. Each navigation instance
  owns its terrain and scratch space. Movement shares the immutable terrain
  through an Arc. [routing.rs](src/routing.rs) holds the demand cache
  and staged paths. Rerouting and lane alignment during movement stay
  inside the native call.
* [native_world.gd](../scripts/native_world.gd) creates one RebirthWorld
  per running world. Replays, loaded worlds and detached snapshots never
  share a mutable native arena. The script mirrors remain available for
  commands, services and saving.
* [native_movement.gd](../scripts/native_movement.gd) sends ordered slot
  references and field patches after checking instance and game IDs.
  It applies changed movement records, separate vehicle updates and wear.
  A single native 4 m grid supports ordered overlap repair, movement and
  pedestrian exit checks. Compact maps index cells directly and clear only
  touched bins. Large maps and out-of-bounds positions use sparse buckets.
  The game validates motor positions before using
  the grid during arrivals. An unsupported step uses the script index.
  A step that may require refuelling or involves a broken
  vehicle in motion runs in GDScript before any native movement is applied.
  This preserves inventory claim order. Flat fixtures, nonplanar paths and
  steps over a minute also retain the reference loop.
* GDScript owns live resources and scene-specific effects, including
  physical water stores, pile and vehicle claims, construction, research,
  commands, saves and presentation. The [boundary audit](../docs/simulation-throughput.md)
  describes the individual calls and their measured cost.
* Parallel searches run only for independent staged paths. Set
  `simulation/routing/parallel_threshold` in Project Settings to change the
  default threshold of 32 uncached requests. It counts paths in one batch.
  The pool also observes CPU, work per thread and memory limits.
  Bedtime, exhaustion and bed retries can stage routes at job or need
  boundaries. This uses the same threshold to skip small groups before
  staging. Live bed claims and cart returns retain their dispatch order.
  The first actual rest request can also stage a group of paths after
  pickups have claimed their destinations. A private occupancy count
  predicts tiles. Only a real request updates the FIFO. The native trip
  API returns the packed path and the length from the exact starting point.
  Rebuild the extension after a change to the binding signatures.

## Verification

```sh
cargo fmt --manifest-path native/Cargo.toml --check
cargo clippy --manifest-path native/Cargo.toml --locked --all-targets -- -D warnings
cargo test --manifest-path native/Cargo.toml --locked
REBIRTH_SIM=rust godot --headless --script tests/native_core_test.gd
REBIRTH_SIM=rust godot --headless --script tests/publication_routes_test.gd
REBIRTH_SIM=rust godot --headless --script tests/native_simulation_test.gd
REBIRTH_SIM=gdscript godot --headless --script tests/benchmark_day.gd -- 1 24 > /tmp/reference.log 2>&1
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 1 24 > /tmp/native1.log 2>&1
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 > /tmp/native5.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/native1.log /tmp/native5.log /tmp/reference.log
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 --verify-publication > /tmp/verified.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/native1.log /tmp/verified.log --strict-minutes
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 --profile-work > /tmp/profiled.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/native1.log /tmp/profiled.log --strict-minutes
REBIRTH_SIM=rust godot --headless --script tests/benchmark_day.gd -- 5 24 --profile-stalls > /tmp/stalls.log 2>&1
godot --headless --script tests/compare_days.gd -- /tmp/native1.log /tmp/stalls.log --strict-minutes
```

Keep the map, seed, catalogues and scripts fixed between runs. `native_searches`
and `native_steps` in each DAY record show actual backend usage.
`movement_grid` covers actor and obstacle selection. `movement_native` includes
packing, the grid build, overlap repair and solver. `movement_apply` records
write-back. Demand path calls and the separate `batch_routes` phase both
contribute to routing. `boundary` lists inclusive call times and numeric
payload sizes. See the [measured results](../docs/simulation-throughput.md).
Variable-size snapshot rows are counted separately as `records`.
Use `--profile-work` separately for a WORK record with production phase
times, world field costs and changes between detached generations. Its
`script_us` timers cover the actor and building sampling loops, flag
construction and preparation of motion and timer inputs. These overlap
the phase totals.
Use `--verify-publication` to compare fresh actors, buildings, work columns,
staffing, cached worker inputs, decision words and mixed water choices.
Use `--profile-stalls` to emit STALL records
for the advances ending at 12:16, 18:01, 22:01, 06:00, 06:01, 07:01 and 07:31
with service, path, capture and release timings. The records include staged
and used search counts. `ROUTE_ORIGINS` splits ordinary route calls by
initiating phase and identifies the calls made for water.
The final `ROUTE_TRACE` digest covers all script-requested paths in order
with endpoints, waypoints and cache results. The native solver handles
vehicle detours internally. Their counts are checked separately.
Run each diagnostic separately from timed replays.
