# Dark iron, authoritative radial sCO₂ and retort materials

Owner request 26 September 2026: darker iron; select radial sCO₂ and delete axial; refresh the next building family, retort.

## Material decisions

ForgedIron is now linear RGB (0.035, 0.042, 0.045), roughness 0.72, metallic 0.70. The shared colour map was regenerated deterministically. Machining G1, steam G1, transmission G1 and retorts G1/G2 use the same finish with weathering retention 0.70. TL2 moving assemblies no longer receive WorkingSteel simply because they move. UV/weathering edits remain restricted to changed surfaces. Approved machining G2–G4 variants are unaffected; machining G1 has a new staged darker variant beside its preserved approved original.

Retort G1 retains hammered copper, copper seams, oxide, brick and soot; G2 retains brick, refractory and combustion surfaces. Their iron now matches machining G1. G3 uses satin steel on the water-cooled vessel and services, dark alloy structure and clean chemistry-green enamel. Copper busbars, graphite, glow, insulation and connector markings remain untouched. Material surface counts remain bounded. The subsequent owner-requested curve correction smooths cylindrical walls and increases tessellation where needed; exact old/new triangle counts are recorded below.

G3 steam insulation and concrete are now separate roles: FineConcrete on Base_slab, Deck_column and Turbine_deck; fine off-white InsulationLagging on the white hot pipe/casing covers. Instrument faces retain their original material. This adds two surfaces within the existing eight-surface budget. The former common refractory texture is no longer used for both lagging and the concrete structure.

## Canonical sCO₂ source

`tools/candidates/turbines.json` and `tools/blender/turbine_builder.py::supercritical_co2_turbine` are authoritative. The registry and module context retain radial only. The axial candidate, its builder/helper block, active backlog entry and local staged GLB/Blender/render copies have been removed. Historical review records and Git history remain for traceability, not as an active alternative. The radial choice does not replace the separate supercritical steam design and does not install new game mechanics. G3 steam and radial are TL5; the previous page's TL4 captions were incorrect and are corrected here.

## Validation

The complete steam/retort preview passes 2,483 checks, including material round trips, model/port contracts, retort integration, shaft network and ladder tests. All eleven models in this preview have measured positive draw deltas. Machining G1 has its own final passing candidate and legibility preview. Earlier combined or partial ladder runs incorrectly demanded unstaged machining grades; final previews separate the single-grade reference from complete steam and retort ladders. Python suite: 31 tests passed. Blender mixed-surface/UV/weathering/family eligibility guards pass. Curved-shape regression checks smooth walls, flat caps, disconnected panel seams and unchanged UVs, including a GLB export/reimport normal check.

Material exports and renders are staged for visual approval; no game installation. Legacy report-only style and engineering warnings remain, including accent/port-fitting issues. Passing checks do not establish animation clearance. See provenance.json and preview-report.json for exact warnings and measured costs. Build source and artifact hashes are recorded. Self-review by the primary assistant; no child agents or image API calls. Assistant token counters unavailable, recorded as null.

## Curved shapes and budgets

`tools/blender/curved_shapes.py` supplies split normals and radius/LOD-based tessellation (target chord error 6 mm near, 25 mm medium, 80 mm far; existing higher detail retained). Shared cylinders no longer force flat shading. Hex nuts/bolts remain faceted. Pipes, annuli, revolved shells, steam domes, the half-round shaft guard and separate retort arc panels have smooth walls with hard caps/profile transitions. Coincident polygon corners share normals without welding UV seams or changing materials. This audit covers the twelve models in this review, not every asset in the repository. All GLBs remain polygon meshes; smooth normals and enough silhouette geometry produce the curved appearance.

Radial sCO2 near budget explicitly changes from 14,000 to 18,500: the old model already had 18,028 total triangles; the corrected model has 18,316 including fittings (+288). Other budgets and acceptance multipliers stay unchanged. Source geometry checks still run; no new claim of swept-motion validation.

## Presentation

One isometric row per ladder, common camera/scale within each row. Reverse, plan and actual-game views are available. Retort before/after uses installed assets as baseline; power before/after uses the previous material pass. Machining G1 is a separate shared-iron reference. Existing copper, masonry and soot can therefore appear intentionally more weathered than modern steel. The retort render uses chemistry tint; power uses red; machining uses orange.

| Asset | Near triangles, old → new | Near surfaces | Measured draw delta |
|---|---:|---:|---:|
| G1 · copper retort | 9,910 → 9,910 | 8 | 40 |
| G2 · brick retort | 11,308 → 11,748 | 5 | 30 |
| G3 · electric alloy retort | 13,500 → 14,964 | 8 | 45 |
| Machining G1 · iron reference | 23,834 → 23,842 | 18 | 90 |
| G1 · straight transmission | 1,836 → 1,836 | 3 | 16 |
| G1 · corner | 2,748 → 2,748 | 4 | 21 |
| G1 · tee | 3,492 → 3,492 | 4 | 21 |
| G1 · cross | 4,280 → 4,280 | 5 | 26 |
| G1 · mill engine | 11,880 → 11,912 | 11 | 60 |
| G2 · steam turbine | 13,928 → 14,118 | 7 | 40 |
| G3 · supercritical steam | 17,020 → 17,830 | 8 | 44 |
| G3 · radial sCO₂ | 18,028 → 18,316 | 7 | 40 |
