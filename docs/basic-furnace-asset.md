# Basic Furnace: long blast-furnace asset and ventilation interface

New `furnace` buildings occupy 6×3 tiles (12×6 metres), with the long axis
rotatable. Preserves the 15-brick cost, staffing, recipe list, output rates and
Crucible transfers. This is a blast-furnace-inspired game-scale design, not an
engineering simulation. The earlier three-route production rebalance remains
separate work.

Integrated brick hearth, tapering riveted shaft, bell charging hopper,
enclosed hand-cranked inclined lift, capped charging throat, charging platform,
rear access ladder, tap runner and lower blast ring. Exactly one snapping
connector: east ventilation dock at (6,1.05,0),
aligned to existing Ventilation's west outlet. Other visible features are
integrated furnace parts, not additional docking ports.

The lift rises at 55° from the ground, pivoted around the existing receiving
point, with an open direct discharge at about 7.95m inside the upper furnace.
There is no separate bent transfer chute. The main black shaft extends to
7.00m and the cap reaches 8.24m. The side-exit exhaust stays below the crown.
A 9m selection collider covers the intermediate-height
layout; the compact legacy layout retains its 8m collider. Sheet-metal access panels, a loading
door and a reachable reduction-drive handwheel enclose the lifting mechanism.
The Blender generator asserts that lift parts clear platform
decks, posts, rails and supports in every LOD. `LiftAxisBase`, `LiftAxisMid`
and `LiftDischarge` verify collinearity and the 55° rise angle as well as the
runtime outlet position; this is still a static model, not a new transport sim.
The lift, inclined inlet cut, underrails and scaffolding are centred on the
furnace's z=0 midline. The receiving bin follows the same 0.48m lateral shift.

An open brick receiving box at the foot has a dark floor and rear opening into
the lift. It is material-neutral (scrap, hematite, iron, or other recipe inputs),
not a new independently simulated inventory. The drive handwheel sits on the
outer side, accessible without reaching over the bin. Two continuous underrails
support the full enclosure, tied together at regular intervals. Three scaffold
towers on brick footings use identical 1.20×1.05m bays, equal-width crossbeams
and equal-length crossed braces, rather than elongated tower-to-tower diagonals.
They now have two, three and four bays; the service platform is at
3.70m to keep its rails clear of the lift.
The generator asserts uniform brace lengths and tests actual triangle geometry
for platform clearance when bounding boxes overlap. The far LOD omits selected
redundant members without stretching the remaining braces.

The upper shell has a matching inclined opening for the lift, cut through the
shaft, throat, hopper and cap wherever they intersect, plus an exhaust takeoff.
A furnace-owned pipe leaves horizontally through the side of the upper casing,
then uses two swept 90° bends (horizontal to down, down to horizontal) to reach
the existing ventilation dock. The top-facing opening and extra overhead bend
are removed, and the return is coplanar with the dock, without a lateral dogleg.
No extra snapping port is introduced. The model includes `ExhaustTakeoff`,
`ExhaustSideOutlet` and `ExhaustReturn` anchors. Crown textures use planar
UVs to avoid a pinched radial pattern.

Save compatibility: new instances serialize `furnace_layout: 2`. Missing/null
layout on an old furnace loads as layout 1: original 3×3 footprint, position,
east [2,1] port and `basic_blast_furnace_compact.glb`. This avoids expanding a
saved furnace into its neighbours. New layout uses [5,1]; both rotate correctly.
The compact GLB is the preserved previous model, not a scaled long model.

`is_connectable` separates physical connections from module-owned production:
the furnace continues to use normal recipe workers/skills and Crucibles. The
blower can connect, run manually or by engine, report airflow in the furnace
inspector and route its exhaust through its own optional tower. Existing
furnace production is not gated or accelerated by airflow in this asset pass.
Making air mandatory would require an early-game Ventilation unlock and cost
review: currently that module is behind Steelmaking and costs iron/concrete.

Five opaque materials, three shared renderer-managed LODs (14,914 / 7,354 /
3,720 triangles), reused mipmapped brick/refractory/iron maps. Existing hearth
light retained and repositioned, no new lights or particle systems. Blender
source: `art_source/furnace/basic_blast_furnace.blend`; reproducible generator:
`tools/blender/blast_furnace_builder.py` with the usual `--kind furnace --output
DIR --project REPO` arguments.

Validation: `blast_furnace_test.gd`, `steel_asset_test.gd`,
`blast_furnace_render_test.gd`, `furnace_lift_asset_test.gd`, plus industry,
exhaust, construction and metal-spec regressions. The furnace regression also
checks normal recipe outputs and Crucible transfers.
