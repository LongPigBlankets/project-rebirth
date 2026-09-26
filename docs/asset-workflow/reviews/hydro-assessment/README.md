# Hydro ladder assessment and sCO₂ curve correction — 26 September 2026

Recommendation: keep and refine the G1 water wheel; substantially rebuild G2's visible structure around its existing mechanism; rebuild G3's turbine core after resolving its head/site brief. G2 and G3 do not yet meet the shape and material standard of the revised machining tools, retorts and sCO₂. A material-only pass would improve them, but would leave the largest weaknesses intact.

## Evidence and scope

The HTML review presents G1–G3 in one isometric row at the same orthographic scale (16 m), target and lighting, with reverse, plan, actual-game and strategy views. G1 is the installed wheel; G2/G3 and the 4×2 dam are the existing `survey2` exports from the style-tokens worktree. Input GLB and external texture hashes are in input-artifacts.json. These existing hydro assets were copied for review, not rebuilt or replaced. Their geometry was also compared with the current hydro_builder.py. The first wheel render lacked its external sibling textures; dependency-preserving copies fixed that presentation issue before review. This was not an asset defect.

The isolated game preview passes 233 contract/candidate/legibility checks. These establish compatibility, not realism. The test mode retains existing report-only style/legibility warnings. G3 was inspected both alone and inside its dam chamber. Main captures show individual assets; the dam-lineup image shows the fitted assembly. The Blender floor hides below-grade wet parts, so river captures are necessary for judging the water path.

| Asset | Near / medium / far triangles | Near counted surfaces | Measured draw delta | Recommendation |
|---|---:|---:|---:|---|
| G1 water wheel | 3,568 / 1,680 / 1,168 | 6 | 34 | Keep geometry concept; selective refinement |
| G2 hydro turbine | 8,054 / 4,694 / 2,574 | 8 | 45 | Rebuild visible composition; retain engineering skeleton |
| G3 high-power turbine | 6,344 / 2,748 / 1,372 | 8 | 45 | Rebuild the turbine core after the head decision |
| Supporting 4×2 dam | 3,684 / 1,724 / 1,132 | 6 | 30 | Keep parametric layout; refine and review with G3 |

Draw deltas are viewport measurements on Apple M5 Pro, GL compatibility at 1600×900, including rendering passes. Whole-scene frame timings and texture allocations in the preview report are not per-asset GPU costs. Triangle counts alone do not determine quality.

## G1: recognizable and worth keeping

The large timber wheel, paired rims, spokes, paddles, iron axle and bank bearings form a clear early-power silhouette. Preserve that silhouette and the wet-strip placement. Refresh the iron to shared ForgedIron, improve timber grain direction/scale, differentiate masonry from coping, refine curved rims and add purposeful paddle/spoke joints and bearing hardware where visible. Recheck the cantilevered wheel support and its water contact during motion. Do not make all early materials shiny or clean just to match modern machinery.

## G2: sound idea, weak visual hierarchy

The Leffel-style globe casing, intake rack, raised gate, hoist, governor linkage, draft tube, bevel pair and supported output shaft form a considered mechanism. The builder contains useful gear ratio and clearance checks. Keep the 3×3 footprint, western wet strip and east mechanical output at 1.05 m; retain the 38:32 bevel relationship, moving groups and those constraints as the starting point.

The current timber forebay and hoist dominate the silhouette. The small red casing and exposed gears are visually subordinate, and the long shaft plus railings occupy much of the footprint. It reads as an older timber mill installation rather than a clear TL3 progression. Close views expose very angular diffuser geometry, coarse dark-metal texture, simple rectangular structural members and heavily weathered paint.

Rebuild the visible arrangement around a legible cast turbine/gear assembly and a more developed intake support structure. Reduce timber dominance through purposeful masonry or steel support, retain only necessary timber, model smooth cast transitions and a genuinely curved draft tube, improve bearing/plinth interfaces, flange seams and gear guards. Apply clean power enamel, dark cast metal, working steel and distinct masonry by component. This is a substantial visual rework, not a reason to discard the mechanism or start research from zero.

## G3: core shape and site brief need work

The strongest existing elements are the nozzle direction, valve/actuator, shaft alignment, reducer, controls, platform slot and tailrace. Preserve the 2×2 mount envelope and east output height while redesigning.

The Pelton runner's near-LOD “split cups” are actually pairs of rectangular boxes plus back plates (`hsw_runner`). They do not form concave bucket bowls or a proper splitter. The spray hood is an eight-step flat-shaded arc; the valve and nozzle use sparse profile rings. The controls and oil system have the right broad locations but simple block shapes, while coarse mottling obscures steel, cast iron and paint differences. The massive slab competes with the machine. Inside the dam, the housing further hides its identity. More texture detail cannot repair these shape problems.

The hydraulic mismatch is already acknowledged in docs/asset-roadmap/06-dams-and-water.md; it is not a newly discovered promise of physical correctness. `HSW_HEAD=80` drives the 341 rpm / 172.5 kW calculations, but current source has pond +3.30 m and tailwater −0.12 m. That small dam cannot provide an 80 m head unless an external high-head supply is explicitly part of the fiction. The older roadmap's +3.90 m pond description is stale relative to current code.

The owner previously requested an impulse jet machine within the dam. Do not silently replace that with a different turbine. For a physically literal small-dam site, investigate a low-head Kaplan/propeller arrangement (or a suitable cross-flow design if retaining a visible impulse runner is important). If the approved jet-machine concept is retained, explicitly define a high-head supply or game abstraction, then build real curved split buckets, a proper hood/casing, smooth nozzle and valve bodies, purposeful access covers, mounts and service detail. No hydraulic simulation or turbine-type change was made during this review.

Primary references: [US DOE turbine types](https://www.energy.gov/cmei/water/types-hydropower-turbines) explains Pelton's high-head/low-flow application and the lower-head capability of cross-flow turbines. [ANDRITZ turbine families](https://www.andritz.com/products-en/annual-report/products/turbines-hydropower) distinguishes high-head Pelton from low-head Kaplan/bulb arrangements. These support the site mismatch and options; they do not validate the game's existing rating or this assessment's proposed dimensions.

## Animation and acceptance before replacement

The current runtime power_model.gd animates DriveRotor, but has no TurbineRotor or RunnerRotor hook. G2's vertical runner/bevel motion and G3's runner/reduction ratio are therefore not demonstrated by named groups or passing rest-pose tests. Add ratio/direction hooks and phase captures, and inspect swept clearance before claiming working machinery.

For replacements: review the same isometric/reverse/plan and river/strategy views; demonstrate water entry, runner, discharge and a continuous drive path; retain port/mount constraints; check control reach and service access; apply the shared finish scheme with changed-surface UV/weathering guards; record each triangle/surface increase and actual runtime cost. Keep old artifacts as the comparison baseline. No new concepts, paid image requests or hydro implementation were started for this assessment.

## Completed sCO₂ fix

The red Generator_gear_case used a convex hull of sampled circles extruded with flat shading. The near outline now samples 48 points per circle instead of 24 (medium 28 instead of 16; far 16 instead of 12), using the shared radius/LOD helper. Its rounded side walls now use split normals; front/back plates and sharp profile breaks stay crisp. The existing curved epicyclic housing remains unchanged. The prismatic helper's default remains flat for other uses.

Near/medium/far totals: 18,376 / 8,384 / 3,884 (+60 / +28 / +8). Surfaces stay 8 / 8 / 7 and measured draw delta remains 45. No budget changes. Builder engineering checks, 148 preview checks and 89 runtime material checks pass. Viewed in Blender from both sides and Godot; red enamel and concrete retained. This is staged, not installed or approved on the owner's behalf.

Self-review by the primary assistant. No child agents or image API calls; assistant token counters unavailable.
