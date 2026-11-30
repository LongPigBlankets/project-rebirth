# Press G1–G4 independent review — 2026-11-17

Verdict: **ready for owner review** of posed Blender assets only. **Revise before promotion/installation:** one major silhouette gate remains. No installation or validated production motion is approved.

Final evidence set: G1/G2/G4 builds and renders `v9`; G3 build and renders `v10`. Runtime evidence is `runtime-v10`, which stages that mixed final set. Paths below are relative to `.asset-image/presses-2026-11-17/` unless specified otherwise.

## Outstanding finding

| ID | Severity | Lens | Evidence | Required correction |
|---|---|---|---|---|
| R03 | Major | Promotion contract | `runtime-v10/ladder_test.log`: adjacent silhouette differences19%,9%,10%, below20%;38 checks,3 failures. `preview-report.json` correctly reports `passed:false` and `installs_into_game:false`. | Before installation, revise grade-specific outer silhouettes and repeat the gate, or record an explicit owner-approved exception through the project workflow. Owner review of the current appearance can proceed; it does not waive this gate. |

## Focused fidelity/mechanism re-review

| ID | Status | Evidence |
|---|---|---|
| R01 — Unsupported trim flywheel | Fixed | Final `cpress()` has crankshaft, bearing blocks, eccentric, connecting rod and wrist pin. G1 has manual lever; G2 has motor and aligned belt. Visible in `renders/g1-v9/press_g1-front.png` and `renders/g2-v9/press_g2-front.png`. |
| R02 — Insufficient purposeful detail | Fixed enough for owner visual review | G1 substantial bearing piers and tapered cam supports; G2 raised cast flanges, inspection/anchor plates; corrected small brick courses and furnace seams; G3 three aligned pumps, coupling/valve/gauge detail, manifold and filter return. Verified final front views and G3 reverse. The game assets retain simpler surface wear and less incidental clutter than the raster concepts; owner appearance approval remains required. |
| R04 — Legacy G4 top-lid prose | Fixed | `docs/asset-workflow/reviews/presses-2026-11-17/build/design-as-built.json` explicitly makes approved bottom loading authoritative and labels old motion prose unimplemented reference. |

## Earlier findings and re-review

| ID | Status | Evidence |
|---|---|---|
| P01 — G1 perpendicular reduction axes | Fixed for posed geometry | `g1()`, parallel north–south input/countershaft/cam axes; two belts lie in their pulley planes. Authored ratio is about 6.59:1. |
| P02 — G1 wrong cam-contact sense | Fixed for posed geometry | `g1()`, four-lobe cam above tail follower; depressing tail raises head about single helve pivot. No full-cycle animation certified. |
| P03 — G2 board and friction rolls | Fixed for posed geometry | `g2()`, 2.6 m board spans Y1.8–4.4 at rest; +1.2 m travel still encompasses roll height3.6; opposed roll radius.30 at Z±.36 gives .12 m throat for .12 m board. |
| P04 — G4 pressure load on handling lift | Fixed at visual design level | `g4()`, separate lower reaction ring/cheek seats and retracted pressure wedges, independent of handling scissors. Detailed lock motion/stress validation is outside this posed asset review. |
| P05 — G4 robot reach/blocked basket handoff | Fixed in shown pose | Enlarged arm ends above basket; open eastern transfer face. West conveyor aperture and rear oven opening also clear the formerly intersecting glass. |
| P06 — G3 die-car guard/footprint | Fixed for posed/travel corridor geometry | Front rail has opening; car Z1.405–2.435 remains within footprint; bed changed to cheeks around1.2 m channel;1.45 m lower tool spans cheeks. Exchange sequencing/lift is not animated. |
| S01 — G2 disconnected roll-drive shaft | Fixed | Final `CrossDrive`, `RollRightAngleCase`, `NS_RollFeed` and final roll-drive case share X−1.85. |
| S02 — G4 feed intersects guard | Fixed | Final west pane starts Z.625, beyond roller bandZ±.4; rear pane removed for oven transfer. |
| S03 — G4 gas piping through yoke | Fixed | Delivery/return run in front of yoke at Z.82 then enter vessel/upper-closure tangencies normally. |
| S04 — G3 pressure/return merge and bottle collision | Fixed | Distinct crown nozzles X.78/.18; return passes behind accumulator bank at Z−2.75 and above it at Y3.65. |
| S05 — Motion claims exceed authored joints | Fixed in engineering report | `press_engineering.json` now says separate editable assemblies; joints and production animation not authored. `motion_check.status` remains `not_animated`. |
| S06 — Initial coverage failures | Fixed | All final metrics show no style or coverage problems; source reopen checks passed. |

## Checks actually performed

- Read reviewer protocol, project style, four approved concept briefs/image review, build design, and complete shared builder; followed subsequent source corrections.
- Inspected all four approved concept images; final G1/G2/G4 v9 front views and G3 v10 front/reverse views; v8 fronts and earlier v6 front/reverse views informed revisions.
- Analytic coordinate checks of cam sense, shaft axes, board/roll engagement, die-car/bed channel, robot handoff, guard apertures and flagged pipe routes. No independent full mesh-collision sweep or dynamic cycle was run.
- Read final metrics/source checks: near triangles G1 26,262, G2 26,738, G3 56,898, G4 84,946; near surfaces24/22/27/27. Bounds remain within12×6 m and grade height limits; style/coverage problem lists are empty and source-check reports passed.
- Read final runtime-v10 report evidence: candidate1131 checks/0 failures; contract36/0; legibility24/0. Grade-ladder38/3 failures above. Terrain contrast passed. These passing subsets do not make the aggregate preview pass.
- No reviewer builds, GUI launches, installs, or production animation tests. Runtime evidence was produced by the parent agent and read independently.

## Keep

- Distinct helve, board hammer, four-column hydraulic press and compact wire-wound HIP identities.
- Corrected G3 unobstructed carriage channel and G4 open robot/basket transfer.
- Separate process circuits and credible yoke reaction elements.
- Editable staged sources, restrained manufacturing orange and meaningful grade-specific accessories.
- Explicit posed-asset scope: no claim of validated joints, complete cycles or installation readiness.
