# Retort cooling modules

Retort costs exactly **10 Copper Plates** (no bricks). Copper Plates are a new G1, palletized, haulable good with a stacked-plate icon and copper-coloured ground pile. Existing settlers can carry five; the resource table discovers it from the catalog. No copper production recipe or extra caches are invented. Until that supply chain is defined, `add copper plates 10` (or `add copper_plates 10`) creates a normal pickup pile near the tent/bridge.

Both modules appear under **Build → Production**, using the existing Basic Furnace unlock and normal 48-hour/two-builder construction. Provisional costs pending balancing: **10 Iron each**. The two cooling modules do not require copper. No operators are required in this prototype.

- Condenser: open satin stainless-style serpentine pipe rack with separate fine coolant coils and a darker frame. 6×6m footprint, west gas inlet at 0.45m; south liquid coolant dock at 0.65m. Condensate end remains blanked until a downstream process is specified.
- Coolant Valve: elevated matte-grey metal tank, service hatch, level indicator and hand-height valve. The intended fluid is not restricted to water. 6×6m footprint; two small feed/return pipes share a north-facing coolant dock at 0.65m. One logical liquid connection represents the pair, not two independently simulated fluids.
- Place the Condenser immediately east of the Retort and the tank immediately south of the Condenser, or rotate the arrangement. All mating endpoints are on footprint edges. Matching input/output types use the existing flashing-green feedback. Gas cannot connect to liquid.
- Selection reports missing connections or connected ports. **Processing is not configured:** no gas yield, liquid yield, water inventory, heat transfer, pumping or coolant consumption is simulated. This is an asset/placement extension of the existing Retort prototype, not a working chemistry chain.

Runtime: `assets/buildings/retort/{condenser,coolant_valve}.glb`; editable source: `art_source/retort/`; reproducible builder: `tools/blender/condenser_builder.py`. The factory shares only the LOD policy: the cooling modules have separately named opaque steel/grey materials with subtle rolled-metal grain and 512px mipmapped colour/ORM/normal maps. They do not inherit the Retort's copper or coarse hammered finish. No runtime geometry creation, particles or additional lights.

Triangle counts (near/medium/far): Condenser 14,724 / 6,778 / 2,752, three surfaces; Coolant Valve 7,536 / 3,360 / 1,632, five surfaces. LOD boundaries 40m and 100m with hysteresis.

Material rationale: condensers use different materials depending on the process and coolant; copper is not an assembly-wide default. [Alfa Laval shell-and-tube examples](https://www.alfalaval.com/globalassets/documents/industries/refrigeration/shell-and-tube-water-cooled-condensers.pdf) use steel shells and copper/copper-nickel tubes; [stainless-steel heat exchangers](https://www.alfalaval.com/products/heat-transfer/plate-heat-exchangers/fusion-bonded-plate-heat-exchangers/) demonstrate a copper-free alternative. The satin-steel condenser and grey tank are visual/game abstractions, not an engineering claim of compatibility with every fluid. Iron is a provisional construction-cost abstraction; no stainless alloy good was added.

Tests: `tests/condenser_modules_test.gd`, `tests/retort_integration_test.gd`, `tests/retort_asset_test.gd`; standalone and game captures in `tests/condenser_render_test.gd` and `tests/condenser_game_render_test.gd`. Tests create their own fixtures, not player saves.

Verified 2026-09-14: 135 new-module checks and 27 Retort integration checks passed after the grey-metal revision. Earlier in the same pass, 55 Retort asset checks, 501 industry checks and 1,032 schema checks also passed. Standalone and actual-game captures completed with the revised materials. Captures use fixture worlds; no player saves were edited.
