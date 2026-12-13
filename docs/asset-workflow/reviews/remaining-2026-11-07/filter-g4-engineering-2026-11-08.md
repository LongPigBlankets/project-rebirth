# Particulate Filter G4 — independent engineering review, 8 November 2026

## Final verdict — engineering v7

**Ready for owner review. No unresolved critical, major or minor finding remains in this scoped pass.** Technical readiness does not imply owner visual approval or installation. G1–G3 approved artifacts remain unchanged.

Final build: `.asset-image/remaining-2026-11-07/filters/g4-engineering-2026-11-08-v7`. Final validation: `.asset-image/remaining-2026-11-07/filters/g4-engineering-preview-2026-11-08-v7/preview-report.json`.

- Editable source SHA-256: `75dcf829e4397f783c74ee8b367a3e1327cb9b8e1c3b6138f66f323081eb224a`.
- GLB SHA-256: `ca729c2600006d1484a85d17744f9397ea9a4cd9a31ea8de8641f16142e4074a`.
- Fresh-reopen source check passes: 401 / 318 / 192 editable near / medium / far objects; 36 packed images.
- Geometry: 13,752 / 7,636 / 4,176 triangles, 21 surfaces, within unchanged budgets; 11 m maximum height. Standard gas/dust port frames are unchanged and geometry contracts pass.
- Full-ladder validation: **861 checks, 0 failures** (36 asset contract + 764 candidate + 23 strict legibility + 38 ladder). Import/capture pass. G3→G4 silhouette now differs by **21%**, above the unchanged 20% threshold; the earlier deferred silhouette finding is resolved.

## Final findings disposition

| Finding | Final status and evidence |
| --- | --- |
| E01 — HV circuit/termination | **Fixed.** HV conductor starts axially at the transformer metal terminal and ends at the insulated field feedthrough, with an internal field bus. Low-voltage controls have a separate conduit. Final SW/NE/top views and source show distinct destinations. |
| E02 — perpendicular inlet termination | **Fixed.** West inlet turns through a circular elbow into an X-normal neck/flange and round-to-rectangular casing transition at y=5.20. Side renders show a continuous aligned joint. |
| E03 — pinched lower elbows | **Fixed.** G4-local circular sweep uses explicit R0.30/R0.35 elbows and analytic ring tangents, with radius/length assertions. R0.30 exceeds tube radius 0.21; port-back straights remain. Approved G1–G3 helpers were not changed. |
| E04 — roof outlet loop/supports | **Fixed.** East outlet opposes the inlet at y=5.20, with aligned transition/flange, elbow and side downcomer. Wall brackets/collars reach the risers. The gas loop over the electrical deck is removed. |
| E05 — plates/rappers | **Fixed.** Collecting plates lie in XY planes, wires occupy the lanes, hangers and suspension bars connect, and rapper rods meet their crossbar. Screen-rapper arms reach their screens through glands. Source inspection verifies concealed joins. |
| E06 — LV conduit through walkway | **Fixed.** Outer conduit at x=1.20, z=-2.02 clears the north walkway/kick plate, with extended support clips. It also clears the tiered gallery and ladders. |
| Intermediate upper-access dead-end / overhang | **Fixed.** Access enters the south aisle through an outside-edge ladder/landing. Rapper row z=0.65 leaves about 0.65 m front aisle. Lower east gallery reaches x=2.62, leaving about 0.74 m outside the upper deck edge x=1.88 before rail thickness. Cantilevers/front braces connect and the north guard leaves the main ladder exit open. |
| Intermediate floating beacon | **Fixed.** Beacon base sits on the southwest upper deck at (-1.74,7.82,1.10), clear of the main aisle and sequence-cabinet working position. |
| Final short-ladder guard crowding | **Fixed in v7.** South guard stops at x=1.95 instead of 1.35, leaving a 0.60 m opening behind the short ladder. Final source and top/SW renders show it; floor and ladder geometry otherwise remain unchanged from v6. |

## Final review evidence and scope

Read final source/helpers, v7 metrics/source-check/build/preview reports and full-ladder log. Inspected full-height SW/NE/top and side views during the engineering iteration; checked v7's exact guard delta in final SW/top renders, and inspected its Godot review sheet, strategy and lineup. Earlier v6 source/render checks cover the unchanged remainder. Final preview retains the approved G1–G3 artifact hashes.

The gas circuits now have aligned equipment nozzles and sensible bends. Field cable and control conduit have distinct purposes. The tiered gallery preserves a route to the upper service aisle. This is a visual engineering review, not a flow-performance or fabricated electrical/pressure rating. No reviewer build, new test or shared-source edit was performed.

The original findings below are retained for traceability and superseded by this final ready verdict.

---

# Historical baseline review — recovered v9

**Verdict: revise. One critical and four major findings.** This review concerns G4 only. G1–G3 remain outside the revision scope. Baseline is the recovered G4 v9, GLB `de3db63f10216e5b57408519d51696c33ef86519864966595c4c695c7f4ef39e`, and its SW/NE/top renders under `.asset-image/remaining-2026-11-07/filters/g4-v9/renders/`.

Coordinates below are Godot metres `(x, y, z)`, +Y up, +Z south. All proposed dimensions are visual-model design recommendations, not a pressure/electrical rating or fabrication specification. The old candidate passed connection/bounds checks but those did not establish tangent continuity, minimum bend curvature or correct circuit destinations. This detailed pass supersedes the earlier limited statement that no further pipe defect had been identified.

## Findings

| ID | Severity | Evidence | Required correction |
| --- | --- | --- | --- |
| E01 | Critical | `g4()` / `Accent_03_HVCable`: begins `(1.20,9.94,-.42)` within the vertical glass bushing and ends at the ground `ControlCabinet`, via `(1.90,9.94,-1.98)`. SW/NE/top renders: thin diagonal cable leaves the side of the transformer terminal and descends the rear. | Give the transformer HV output its own short roof circuit to a field feedthrough and discharge-electrode suspension. Exit a metal terminal above the insulator along its axis. Model separate low-voltage/control conduit to the ground cabinet, with physical glands and tray/brackets. Do not portray the HV output as a control-cabinet feed. |
| E02 | Major | `DirtyGasRiser` ends vertically at `(-2.48,4.95,0)`. `DistributionNozzle` starts there but its mouth is X-normal. SW view, left-middle: riser disappears into the corner of the rectangular taper without an elbow or round-to-rectangular neck. | Turn +Y into +X with a real circular elbow, then straight spool, X-normal flange and round-to-rectangular transition. The round bore must actually align with the nozzle mouth; merely intersecting both capped primitives is insufficient. |
| E03 | Major | Current `candidate_kit.py:119–129` locally defines **quadratic** fillets, with trim limited to 45% of adjacent segment length. G4 inlet bottom leg is 0.38 m (`-2.86` to `-2.48`), outlet leg 0.36 m (`2.42` to `2.78`), pipe radius 0.21 m. | Replace only G4's gas elbows with tangent-controlled circular sweeps or separate elbows/spools. Do not modify the shared helper for approved G1–G3. Current trims are 0.171/0.162 m; ideal quadratic midpoint curvature radii are approximately 0.121/0.115 m, below the pipe radius. The tube cannot maintain a non-pinched inside wall there. Use explicit R0.30 lower elbows and R0.35 upper elbows with exact tangent rings and sufficient straight lengths. |
| E04 | Major | `CleanOutletDuct` starts at `(-1.10,7.76,-1.20)` directly in the deck, climbs to 10.12 m, crosses behind the HV set and drops at `(2.42,*,0)`. No nozzle collar/flange, pipe saddles or loop supports. Top view shows only ~30 mm nominal tank-to-tube clearance. | Replace the unnecessary roof-spanning gas loop with an X-normal outlet on the east casing face, opposite the inlet, then one elbow into an east downcomer. Add a nozzle collar, bolted flange, supported straight spool, accessible damper and guided riser supports. Keep the HV deck and upper ladder landing clear. |
| E05 | Major | `Internal_CollectingPlate` boxes have thickness in X, hence lie in YZ planes; inlet flow is +X. `RapperRod` endpoints include x±1.72 while the casing is only x±1.30. The screen-rapper heads/arms end outside their actual screens. | Align collecting plates in XY planes with spacing along Z so gas can pass between them. Put discharge wires in those lanes. Carry rapper rods into actual suspension rails within the casing; connect screen-rapper rods to screen supports through credible sealed penetrations. Keep the existing editable articulated groups. |

## Recommended pipe arrangement

A single direct crossflow arrangement is clearer than preserving the roof loop. Set both housing nozzle centrelines to **y=5.20, z=0**, with a west inlet and east outlet. The recovery author agreed this revision after the initial y=6.60 outlet alternative; the aligned route is the current recommendation.

### Dirty-gas route

1. Preserve standard port face `(-3,.45,0)` and fitting back `(-2.86,.45,0)`.
2. Straight +X from `(-2.86,.45,0)` to `(-2.80,.45,0)`.
3. True R0.30 quarter elbow, tangent +X at its start and +Y at its end `(-2.50,.75,0)`; circle centre `(-2.80,.75,0)`.
4. Vertical straight at x=-2.50, z=0 to `(-2.50,4.85,0)`.
5. True R0.35 elbow turning +Y to +X, ending `(-2.15,5.20,0)`; circle centre `(-2.15,4.85,0)`.
6. Straight +X spool to approximately `(-1.95,5.20,0)`, with an X-normal flange around x=-2.04. A compact, explicitly modeled round-to-rectangular transition then widens to the existing casing opening at x≈-1.28. Keep a visible neck before the flare; do not simply terminate a round pipe against a square cap.
7. Put the distribution screens and their external rapper attachments on this same y=5.20 flow axis. Preserve the casing-side attachment flange/bolted rectangular frame.

The compact transition has a short length within the footprint. Use a real loft and visible screen/turning-vane cue where appropriate; its performance is not numerically validated. Do not invent a claimed flow/efficiency benefit from these dimensions.

### Clean-gas route

1. Fit an east-facing (+X) casing collar at `(1.30,5.20,0)`, starting just inside at x=1.28. Use a short straight nozzle and X-normal flange around x=1.60; outward flow reaches `(2.07,5.20,0)`.
2. True R0.35 elbow turning +X to −Y, ending `(2.42,4.85,0)`; circle centre `(2.07,4.85,0)`.
3. Vertical downcomer at `(2.42,y,0)` to y=.75.
4. True R0.30 elbow turning −Y to +X, ending `(2.72,.45,0)`; circle centre `(2.72,.75,0)`.
5. Straight +X to the unchanged fitting back `(2.78,.45,0)` and east port face `(3,.45,0)`.

Keep the current 0.21 m outer tube radius unless a deliberate adapter is modeled. Suggested flange outside radius 0.28–0.30 m and thickness about 0.05–0.06 m; flange planes must be perpendicular to their nozzle axis. Use actual axis tangents for the terminal rings so a final short segment cannot tilt the interface.

### Clearances, joints and supports

- Both proposed bottom bends have minimum exterior y≈0.24 m. The existing dock-channel top is 0.20 m: retain that 40 mm geometric clearance, and do not fill the channel with the 0.40 m slab. The inlet riser's eastmost surface is x=-2.29, outside the slab-core edge x=-2.175; outlet riser's innermost surface is x=2.21, also outside the core.
- Add paired brackets/clamps from real frame members to each riser, around y=1.2 and 3.0, with a higher nozzle/spool support as needed. Frame post centres are x±1.90, z±1.15. A cross-arm between the two side posts can reach the riser at z=0; do not begin a support in mid-air. Use one visually fixed lower clamp and guided upper clamps instead of welding every point rigidly to the casing.
- Keep supports off the low dock mouths and away from the ground/upper ladders. Check actual swept pipe envelopes against deck edges, rails, frame diagonals and cabinet access from SW, NE and top.
- A flexible HV cable may curve naturally; it need not use rigid-pipe elbows. Its bushing terminal must still attach to the correct metal end, not cut diagonally through the glass. Current bushing top is y=10.21; the new roof field feedthrough should have its own collar/insulator and internal connection.
- Preserve exact external port frames, 3×3 tile envelope, 11 m maximum height, dust circuit and standard materials. Keep HV apparatus/insulators as the purposeful tall G4 cue. Do not add a decorative pipe loop merely to pass silhouette differentiation.

## Reference basis

The EPA's component description identifies the transformer/rectifier supply and discharge-electrode field; it supports separating the field feed from the controller circuit. See [EPA Electrostatic Precipitators, §3.1 and Fig. 3.1](https://www.epa.gov/sites/default/files/2020-07/documents/cs6ch3.pdf).

The manufacturer calls for attention to bend-induced flow imbalance, inlet distribution screens and outlet flow uniformity. That supports the aligned nozzle/transition design, not a particular certified elbow radius: [PPC ESP Design Considerations — inlet and outlet ducts](https://ppcair.com/products-services/electrostatic-precipitation/esp-design-considerations).

## Checks actually performed and re-review gate

Read the applicable asset workflow, Blender workflow introduction, modules-1 reviewer protocol, modules-2 design rules, recovered-filter README, current G4 builder, current `candidate_kit` pipe/fillet/port helpers, and v9 metrics. Inspected full-height SW/NE/top renders and read the EPA/PPC primary references. Calculated port backs, quadratic trim/curvature, proposed tangent points and slab clearances from source dimensions. No build, new render, shared file edit or physical performance simulation was performed.

After implementation: inspect exact tangent/normal agreement and flanges at both housing nozzles and both ground ports; verify circular elbow clearance numerically and by detail views; inspect HV destination and support load paths; verify plate orientation and rapper attachments; run the normal G4 contract/legibility checks and full G1–G4 ladder. The pre-existing **19% G3→G4 silhouette difference vs 20% required** remains unresolved until the revised model is measured. Do not infer acceptance from the engineering fixes alone.

Keep the existing narrow casing, heated hoppers/auger, south dust port, supported service decks and technology/material progression. The corrections should make the process route easier to read without changing approved G1–G3.

## Engineering-v3 re-review — interim

Inspected `g4-engineering-2026-11-08-v3` SW, NE, top, west and east renders and the corresponding source implementation. E01's HV destination/terminal axes, E02's inlet transition, E03's exact circular elbow tangents, E04's side outlet/supports and E05's plate/rapper orientation are corrected. The aligned side routes read cleanly in both orthographic side views and three-quarter views. The G4-local sweep explicitly checks usable tangent lengths and radius greater than tube radius; no shared-helper change is needed.

**E06, major — new LV conduit passes through the north walkway:** `LowVoltageConduit` has a vertical segment at x=1.20, z=-1.59, crossing `MachineWalkway` at y=3.42 inside its x±2.38, z=-1.86…-1.43 solid deck. It is visible descending through the walkway in the NE view. Move that outside run and its upper/lower turns to z=-2.02, with extended clips to the casing, or create an explicit sleeved opening in the deck. The outer route clears the deck and kick plate and stays away from the two ladders. Recovery author notified; final verdict awaits that repair and validation.
