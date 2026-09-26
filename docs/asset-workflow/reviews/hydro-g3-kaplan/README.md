# Water Turbine G3 — Kaplan review

Owner scope: briefs and Kaplan G3 now; water simulation and dam placement next. Staging `.asset-image/hydro-g3-kaplan/build-13`. No production installation or new image generation. Self-review by the builder, no child agents.

## Ladder and site decisions

Hydro G1 remains the approved installed wheel. G2 is the prior candidate and needs a separate pipe-feed revision; its forebay does not comply with the new transport direction. Hydro G3 is now `kaplan_turbine`. The former Pelton `hsw_turbine` and arch `dam_4x2` are preserved in the separate single-grade Mountain Dam draft; existing IDs keep their geometry identity. Other arch widths are G1 studies, not additional grades. Legacy geometry has not been enlarged to an 80 m dam.

The new scoped water-system brief requires pipes as the only constructed transport; natural surface water must redirect around barriers, overflow and retain conserved volume. River dams select 1–5 m crest height, 1/2 m horizontal modules and matching pillar spacing. G1 timber, G2 brick/metal, G3 concrete/metal at TL3+. Proposed western river: >=10 m wide, 3-degree reach, rocky banks 2–5.5 m above local bed. No map or simulation implementation in this pass.

## Machinery and finishes

Horizontal four-blade Kaplan with pitched hydrofoil surfaces and blade-root trunnions inside an enclosed pressure casing, upstream guide vanes and a connected gate actuator. The hollow elbow turns flow south while the shaft passes through a bored gland to dry journals and the east coupling. The west inlet and south outlet are full-bore pipe connections. Both connector bores remain open through their semantic bands; no tiny service-pipe constriction or authored water surface.

The unchanged 3x3 river-bank footprint gives space for concrete foundations, curved cradles, access to the governor cabinet and a grounded maintenance gantry. Shared finishes separate burgundy clean enamel, dark alloy pipework, forged iron, satin steel, polished actuator rod, cabinet sheet and concrete. Only changed material faces receive UV/weathering adjustments. Casing and pipe bends use smooth curved meshes, including recomputed normals after the shaft-bore Boolean.

The 3x3 footprint, western wet strip and east shaft port match G1/G2 exactly, with a regression test against the installed G1 catalog. No neighbouring shaft or ground-tile relocation is required. New pipe prerequisites must still be validated before replacement; that runtime guard belongs to the next simulation phase.

The east output remains at 1.05 m. That is a connector elevation, not a required river level: a closed return pipe leads to the site's submerged outlet. Priming, net head, discharge and cavitation margin remain site/simulation requirements. The 3 m / 1.5 m3/s / 82% example gives 36.20 kW only as an illustrative calculation. It is not a fixed game rating or a validated efficiency curve.

## Verification

- 2,716 Godot checks passed: candidate ports/materials/LODs, shared contracts, port heights, actual saved-phase motion and legibility harness.
- 365 sampled state/phase configurations passed the builder's motion contract; all LOD bounds, near-mesh surface intersection and component containment checked.
- Independent GLB geometry pass within the same self-review: 72 rotor phases and 144 short inlet/outlet clearance rays; packed textures verified.
- Seven Blender containment regression checks; 24 Python contract/spec/upgrade unit tests. Full candidate registry validates with zero errors and existing warnings.
- Cutaway is explicitly an inspection derivative. The production GLB retains its closed shell. Rotor turns about X, with blade handedness matching west-to-east flow. Pitch/governor regulation is a fixed operating setting; hydraulic control animation is pending.

Two shared checker defects were fixed rather than waived: duplicate BVH hits on one triangle, and XOR-style parity over joined overlapping solids. Containment now checks the union of connected closed components. The generic positive AABB-distance test cannot measure an annular bearing clearance, so this candidate uses the intersection/containment sweep plus its documented radial dimensions (20 mm blade tip, 18 mm shaft journal); it does not claim an AABB lower bound through a bore.

## Cost and remaining warnings

| LOD | Triangles | Counted surfaces |
|---|---:|---:|
| near | 12,754 | 9 |
| medium | 7,214 | 8 |
| far | 3,388 | 8 |

Explicit budgets are 26k/16k/8.5k with no triangle overshoot; owner allows geometry growth for detail. Draw-call delta 50 in the paused strategy scene. Apple M5 Pro / GL compatibility / 1600x900: whole-scene frame intervals p50/p95 8.551/8.659 ms; whole-scene texture allocation 177,845,400 bytes. These include the surrounding scene and vsync; they are not isolated asset GPU timings or memory.

Legacy family report-only policy remains visible. The general TL4 accent coverage target warns (no yellow accent; explicit safety-yellow material waiver). Strategy luminance separation remains about 0.01 against a 0.10 target. Neither warning is silently relaxed or presented as a full visual pass; owner review is still required.

See `provenance.json` for scoped brief, source, kit/tool, texture and artifact linkage, and `usage.jsonl` for available build/preview usage. Agent token counts are unavailable/null. Prior numbered attempts are retained, not overwritten.
