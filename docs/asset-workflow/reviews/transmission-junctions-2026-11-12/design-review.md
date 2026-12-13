# Independent junction design review — 12 November 2026

## Verdict: ready to build, conditional on actual saved-source validation

The six approved visual concepts and authoritative brief/spec packets define a coherent family. The G3 corner's latest owner-approved manual image is **no platform, stairs or mast**. The G3 cross raster does not prove four arms; its model must explicitly have west/east/north/south arms. These are authorized construction corrections, not requests for another paid image.

Reviewed: all six approved concept PNGs (G3 corner `transmission_g3_corner-v3-no-platform.png`); concept-review and prompts; `briefs/transmission_junctions.json`; `tools/candidates/transmission_junctions.json`; the prior straight-family access/mechanism findings and engineer's proposed dimensions. No model or performance approval is inferred from raster art.

## Agreed layout and required implementation

| Area | Reviewed design / proof required |
| --- | --- |
| Mechanical contract | 6×6m plot; axes Y1.05; corner W/S, tee W/E/S, cross W/E/N/S. Separate radial cores enter the enclosed hub and extend through the hollow port bands to disc inner faces at radial2.90. Do not cross two full solid axles inside the case. Guard all spans to standard docking fittings; no surplus branch or hidden missing cross arm. |
| Hero progression | G2 corner/tee housing1.32m→G3 1.62m; cross1.44m→1.76m. Actual hero bounds must establish progression; unrelated reservoir/mast size does not count. |
| G2 access | Ground fill station approximately X1.8/Z−1.8, actual north-facing fill handle/level controls aroundY1.1–1.4, stance(1.8,0,−2.45). Elevated reservoir requires a genuine hand-transfer pump; keep feed/return supports out of the approach. |
| G3 corner | Compact grounded service centre(2.15,−1.4), west-facing controlsY1.20, stance(1.55,0,−1.4). No elevated platform, stair or mast; no residual raised railings from rejected concept. |
| G3 tee/cross deck | NE deck X[.80,2.05],Z[−2.05,−.80],topY.45. Minimum .8m actual unobstructed aisle after rail/toe-board projections. North stair centreX1.425, three .15m rises/.30m goings; tread centresZ−2.80/−2.50/−2.20 and heights.15/.30/.45. Real opening and continuous handholds; no branch crossing. |
| G3 tee/cross service | Grounded unit centreX2.53/Z−1.4, padwidth.62 (maxX2.84), actual west-facing controlsX2.19/Y1.70 reached from(1.75,.45,−1.4). Rail top1.55 stays below the arm path. Mast(2.55,−1.85) stays off stairs/landing. Other routine hub controls need reachable supported positions, not low handles behind rails. |
| Case/deck clearance | For cross case halfwidth.88, proposed NE chamfer x−z≤1.44 leaves .113m ideal planar separation from deck corner(.80,−.80). Require ≥.05m measured separation of actual case/flanges/bolts from deck/rails, except an intentional named supported control bracket. No intersecting mesh workaround. |
| Supports | Treads connect through actual seats/brackets to stringers/feet; handrail posts bear on feet or deck. Repeat prior straight-model checks that caught floating tread edges/posts. Each radial bearing and heavy casing has a grounded load path. |
| Lubrication | Closed feed/collection routes, reachable fill, actual supports and physically plausible returns. Any below-deck uphill return needs an explicit collection/scavenge stage. No unexplained plant-air source or condensate-trapping floor dip in a mist vent. |
| Materials / rings | G2 dark iron/red crowns/brass and brick-faced supports. G3 silver housing and sleeve, four fixed red reinforcing rings on the designated west sleeve at every LOD, neutral mesh/guards. Tee/cross retain restrained yellow deck protection; G3 corner omits platform/mast without losing grade cues. |

## Proof plan and ownership

Independent `tools/blender/transmission_junction_access_audit.py` is syntax-checked and frozen at SHA-256 `92f0db307d354a4a5f0ccc64a385b31b04b82a977be520c337406f34569ffc11` before builds. It reopens saved sources and checks actual body/head/sole routes, full aisle volumes, discrete stair transfers, radial shaft/bore/guard continuity, configured support/connection contacts, specified mechanism separation, correct branch count, no-platform corner and four red rings in each editable LOD. Six independent layout JSONs will be populated against actual builder names before audits. Frozen tool code remains unchanged during builds; read-only diagnostics can live under the staging directory.

Later review must compare complete model renders against approved styles and topology, measure case/deck clearance, and close any actual-mesh findings. These checks assess rest-pose visual engineering and access; they do not certify tooth design, load/torque ratings, structural capacity, guard standards or a complete moving simulation. Runtime/install acceptance remains with the coordinator.
