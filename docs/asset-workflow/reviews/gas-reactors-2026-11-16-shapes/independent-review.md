# Gas Reactor shape revision independent review — 2026-11-16

Final status: **ready for owner appearance review**, G1 shape-v6 and G3 shape-v7. All seven tracked findings are closed; no remaining critical or major finding in this bounded revision review. Scope is the authorized G1/G3 silhouette change; G2 remains unchanged. No installation approval. The iteration findings below are retained as history and superseded by final closure.

G1's shortened two-level vessel with a separate tall heater has a more compact, early-industrial silhouette. G3's widened shouldered pressure crown and four-fan horizontal cooler produce a stronger distinction from G2. These directions support the owner-approved recommendation. The following physical regressions must be corrected before appearance closure.

| ID | Severity | Evidence and correction |
|---|---|---|
| SH-01 | Major | G3's widened left gantry post at X−0.97/Z−0.50 lies within the top deck X[−1.55,−0.70], leaving about0.53m west of its0.10m post and0.22m east. The full walking route, not just ladder endpoint boxes, needs clearance. Coordinator is rotating the gantry to north/south supports. Recheck after build. |
| SH-02 | Major | Actual shape-v1 mesh: crown collar/shoulder/flange intersects Access_Diagonal.005; flange also intersects the upper ladder stile; head overlaps top bridge grating, edges and joist; closure studs intersect deck/bridge edges. Rotating the gantry alone will not fix these. Move upper access frame/ladder clear of the full crown envelope and terminate the bridge at the actual head surface. |
| SH-03 | Major | Actual shape-v1 mesh: new cooler west-front column intersects Feed_Suction; east-rear column intersects Cooling_ToSeparator and Liquid_LevelDraw; both east baseplate groups intersect Liquid_LevelDraw. The west-rear foot/baseplate also overlaps Compressor_Grout. Relocate supports/routing with full pipe/fitting and base envelopes considered; deliberately seat a shared plinth if that solution is chosen. |
| SH-04 | Minor | G1 source enlarges six adjacent temperature-head discs to radius0.125m despite0.20m X spacing and very small central Z offsets; the middle discs overlap. Coordinator has already planned to restore their original size and obtain brass coverage from the existing instrument-board face. Verify the final source/render. |

Targeted read-only Blender audit: `.asset-image/gas-reactors-2026-11-16-shapes/reviewer-scratch/shape_audit.py`; actual shape-v1 pair results in `g3-shape-v1.json`. It loads the saved near mesh and uses world-space BVH overlap for cooler supports against process route/nozzle/flange meshes and compressor objects, crown against access meshes, and gantry against relief. The gantry/relief pair set is clear in shape-v1. This bounded result does not certify all plant clearances or hidden bores. No geometry builder, spec or asset was edited by the reviewer.

Reviewed the source diff against `builder-before.py`, shape-v1 G1 and G3 front renders, and the actual G3 mesh audit. Further final views and completed strict/runtime checks remain pending. Existing pipe-junction/audit passes do not include these arbitrary new support/access obstacles and therefore do not supersede the findings above.

## Shape-v4 recheck

G3 SH-01 and SH-02 are closed by source and saved-mesh evidence: rotated fore/aft gantry, relocated upper tier/ladder, fully guarded east edge without the old head bridge. No crown/access or gantry/relief intersections remain. A full upper-deck interior traverse box (X−1.70..−1.10, Z−2.60..−0.75, Y9.61..11.40) is clear of actual near meshes, using both BVH boundary crossings and contained mesh vertices.

SH-03 is reduced but remains open: east-front cooler baseplate intersects the liquid draw south bend; the shared rear-left sole, anchors and column overlap the existing compressor rear base rail. Contact between the sole and the shared grout is intended and is not a defect. The cooler rear beam at Z1.02 does not reach the casing starting at Z1.31; add transverse bearing joists between front/rear beams or another explicit supported load path, while preserving inlet clearance.

New SH-05 (major): the added north lower `UpperAccess_Knee` intersects `Cold_RecuperatorToHeater` at the Y3.0/Z−2.65 header. Reframe that knee or locally reroute the header, checking support continuity and route separation afterward.

G1 shape-v4 restores radius0.10 sensor discs, removing the previous volumetric overlap. Three adjacent pairs still report tangent BVH contact because diameter equals0.20m spacing. Radius0.095 would provide a visible10mm gap; this is a minor readability refinement, not another major collision. Saved results: `reviewer-scratch/g1-shape-v4.json` and `g3-shape-v4.json`. Final appearance review remains pending.

## G1 shape-v5 / G3 shape-v6 recheck

SH-03/SH-04/SH-05 are closed by actual saved near-mesh checks. All sensor pairs are separated. New cooler bearings/joists/corbels and upper supports clear the selected route/nozzle/flange meshes; all unexpected support/compressor contacts are gone. The sole-to-shared grout contact remains intentionally seated. Crown/access, gantry/relief and the full upper traverse box remain clear. Evidence: `reviewer-scratch/g1-shape-v5.json` and `g3-shape-v6.json`.

However, **SH-06 (major)** remains: matching G3 shape-v6 `access-audit.json` fails Access1 forward top exit because `Access_Diagonal.005` crosses its actual arrival body box (X−1.395..−0.855, Y6.38..8.0, Z−1.95..−1.40). The upper tier's relocated east brace is inside the middle-tier arrival route. Reframe that diagonal while retaining crown clearance; rerun all starting-stance and exit checks. Passing runtime tests do not supersede this actual-mesh access failure.

**SH-07 (minor)**: new G1 rear thermowell cable tails end at (1.05,1.55,−1.68) without a visible destination. Terminate in a bracket-mounted junction box or complete a supported run to the instrument board. G1 shape-v5 front/reverse images inspected; compact silhouette and regular brick courses read clearly. Final appearance closure remains pending corrected candidates.

## Final closure — G1 shape-v6 / G3 shape-v7

Inspected all six final Blender views (front, reverse, junction-detail) in `.asset-image/gas-reactors-2026-11-15/renders/g1-shape-v6/` and `g3-shape-v7/`, plus `runtime-shapes-v4/review-sheet.png`. The compact two-level G1 vessel and separate heater are substantially different from the tall twin-vessel G2. G3's enlarged stepped pressure crown and broad four-fan cooler are visible in both principal studio views. Black access ladders/rails remain; the new cooler support frame is satin steel. The full Blender views establish the revised silhouette; the G1 runtime close-view crops cut off part of its top and should not be used alone for a complete-model presentation. The runtime strategy and lineup captures include the complete asset.

SH-01/02/03/04/05/06/07 are closed. Final G3 actual-mesh recheck (`reviewer-scratch/g3-shape-v7.json`) finds no unexpected cooler supports/joists/corbels versus process-route/nozzle/flange intersections, no upper support/header intersections, no crown/access intersections, no gantry/relief intersections, and no obstruction in the0.60m-wide upper-deck traverse. The only reported support/compressor contact is the deliberately seated sole on the shared grout. The newly shortened upper east diagonal sits on the outer frame below the crown; matching standard access audit now passes all six starting/arrival checks, including the formerly obstructed middle-level exit.

G1 restored sensor spacing was verified in the saved shape-v5 mesh, then retained in shape-v6. New rear cables now terminate inside the bracket-mounted junction box; source coordinates and final reverse image confirm closure of SH-07. Matching final G1/G3 junction and access reports pass; both completed build reports have no coverage problems.

The exact final `runtime-shapes-v4/preview-report.json` passes import/capture and **664 checks** (36 contract,582 candidate,18 legibility,28 grade-ladder), with strict strategy-camera terrain contrast acceptance. Adjacent grade silhouette differences are33% and31%. Mean-colour similarity warnings remain advisory; this review does not claim that every view has the same contrast margin or that there are no warnings. The G2 GLB hash in this final runtime copy exactly matches the approved g2-contrast-v2 build report (`ba52ee59a0db980792fff1b752e410504bec07386889235cd32ffea20516461f`).

This closure concerns the authorized shape revisions and the detected consequences for nearby support, piping and access. It is not whole-plant engineering or pressure-equipment certification. The runtime preview explicitly does not install into the game; owner appearance approval remains the next step.
