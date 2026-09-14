# Simulation commands and snapshots

`SimulationSession` owns the mutable `WorldState`. The main scene drives the
session clock but receives only `WorldSnapshot`. Views, the terrain/map layer,
inspectors, the roster, research and the goods graph read published snapshots.

UI actions call `_command(kind, values)`. Commands carry stable settler, building,
deposit and cart IDs, not objects captured from an inspector. The session copies
the payload, rejects object references, resolves IDs against the current world,
validates the operation and applies it serially between fixed simulation steps.
The current single-threaded handler returns an immediate result; edits and
assignments also work while paused. Save/load are session lifecycle operations.

`WorldSnapshot` exposes read-only query methods and detached `SnapshotRecord`
objects. Record scalar setters cannot change fields, and all nested arrays and
dictionaries are frozen. Read helpers operate on private detached model copies,
never on the live simulation. Navigation is copied on its revision changing and
shared only between snapshots, not with the mutable simulation navigation.
Keeping an old snapshot or an inspector open cannot change its values or direct
a later command into an old, unloaded world.

Snapshots are published after a simulation update or command, not per internal
20-game-second substep. Pausing reuses the last snapshot. No worker thread or
asynchronous acknowledgements are introduced here; this boundary prepares for
that subsequent change without sharing mutable scene-tree state.

## Speed-aware collision broad phase

The movement system rebuilds a 4m spatial grid at the start of each fixed step.
Only outdoor settlers enter it. Buckets are updated immediately after movement
or overlap repair, so subsequent settlers see the current positions. Results are
sorted in simulation settler order to preserve deterministic avoidance.

Collision radius in metres:

`max(1.5, 1.0 separation + 0.25 margin + (own speed + other speed) × 2 seconds)`

The initial bucket query uses the fastest present settler as a conservative
bound, followed by the pair-specific radius. Walkers therefore use at least
1.5m; two full-speed carts use 2.45m. Speeds are **metres per game-second**:
starvation, carried loads and driving affect the radius; the 1x–10x wall-clock
multiplier does not. Swept tests cover the whole imminent movement segment.
Path replanning uses a separate, longer two-minute travel horizon to avoid
nearby stationary crowds; it is not an all-map collision scan.

`spatial_index_test.gd` checks the query against a brute-force oracle, negative
coordinates, bucket crossing, sleeping exclusions and swept collisions. The
sparse 400-settler fixture inspects 400 bucket candidates versus 160,000 for an
all-pairs scan (a candidate-count comparison, not an overall FPS guarantee).
Existing head-on/campfire tests and full-state cross-speed tests remain required.

`simulation_boundary_test.gd` checks frozen nested data, old snapshot isolation,
stale IDs, command validation, edits, placement, recipes, digging, cheats and
save/load replacement. Render fixtures may stage private authoritative state for
testing, but must explicitly publish and bind a snapshot before inspecting UI.
