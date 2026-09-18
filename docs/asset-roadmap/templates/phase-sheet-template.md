# Phase sheet: [module id] ([ladder] G[n] · [type name])

Fill this table in the module's `design.md` under "5. Mechanism and circuits → Phases", and copy the result into the spec's `animation` block. One row per phase; 16 phases by default (10, 12 or 20 allowed, see `docs/asset-roadmap/01-process-animation.md`). Progress is the normalised recipe progress `p` from `WorldSnapshot.recipe_progress()`; phase `k` covers `p ∈ [k/N, (k+1)/N)`.

- Driver: `recipe_progress` | `power_phase` | `construction_progress` | `airflow` | `none`
- Phases (N): 16
- Recipe duration: [8 h | 1 h | continuous]
- Moving groups (must match `moving_groups` in the spec): [Tilt, ChargeGate, PourStream, …]
- Effects nodes: [HotBath (emissive), PourStream (visible), Spray (shader phase)]
- Loops: [DriveRotor about x, 8 turns per cycle]
- Rest pose: P00
- Cameras for the sheet: sw (default), plus [ne | south] if the mechanism faces away from sw

| Phase | Name | Real-world step | Group poses (channel, value) | Effects | What the player should read |
| --- | --- | --- | --- | --- | --- |
| P00 | charge gate open | vessel idle, gate raised | ChargeGate pos y 0.9 | — | "ready for charge" |
| P01 | charging | scrap and iron in | ChargeGate pos y 0.45 | — | |
| P02 | gate closed | | ChargeGate pos y 0.0 | — | |
| P03 | heat up | burner on | — | HotBath emissive 0.3 | "working" |
| P04 | melting | | — | HotBath 0.6 | |
| P05 | melting | | — | HotBath 0.8 | |
| P06 | boil | | — | HotBath 0.8 | |
| P07 | boil | | — | HotBath 0.8 | |
| P08 | sample | slight tilt toward the door | Tilt rot z −6° | HotBath 0.8 | "checking" |
| P09 | back upright | | Tilt rot z 0° | HotBath 0.8 | |
| P10 | refine | | — | HotBath 0.8 | |
| P11 | tilt to tap | | Tilt rot z 20° | HotBath 0.8 | "tapping" |
| P12 | pour | stream into the launder | Tilt rot z 20° | PourStream visible, HotBath 0.8 | the output leaves at the molten port |
| P13 | pour ends | | Tilt rot z 20° | HotBath 0.5 | |
| P14 | return | | Tilt rot z 0° | HotBath 0.2 | |
| P15 | gate opens | ready for the next charge | ChargeGate pos y 0.9 | — | "cycle complete" |

State frames (rendered as the fourth row of the sheet):

| State | Pose | Effects | Notes |
| --- | --- | --- | --- |
| idle | P00 | none | no inputs or no worker |
| blocked | hold last pose | streams off, hot surfaces keep their level | missing input, disconnected module, unstaffed |
| disabled | P00 | none | player disabled or damaged (hp 0 hides the model) |
| construction | reveal at 25 / 50 / 75 % | scaffold | uses `construction_reveal.gdshader` |

Checks before the sheet is accepted:

- Every group named above exists in `moving_groups` and has `_near/_medium/_far` children.
- Bounds and clearances hold at every phase (kit `sweep_group`).
- The mechanism is visible from the sw camera at strategy distance for at least one phase (the "tall element" or hero moves or glows).
- Blocked holds the pose; load restores the pose from saved `progress` and `batches`.
- At 5× (the maximum speed) a recipe of four work-hours or less shows the busy loop, not a strobe of poses.
