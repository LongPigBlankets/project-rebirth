# Retort ladder: Brick and G3 rungs

The second and third rungs of the retort ladder (Copper → Brick → G3), installed after the owner approved them. Both are available in **Build → Production**: **Retort G2** after Basic Furnace research and **Retort G3** (id `alloy_retort`) after Modular Steelmaking. Construction uses the normal 48-hour, two-builder system.

Like the Copper Retort (`docs/copper-retort-asset.md`) these are placeable prototypes. They take no recipes, consume nothing and need no operators; the inspector and status say "Processing not configured". Costs are provisional: Brick 30 Brick + 10 Iron; G3 20 Steel + 10 Copper Plates + 5 Brick.

All three rungs share a 4×3-tile footprint (8×6 m) and the same `Port_gas_out` on the east boundary at `(4, 0.45, 0)`, so each upgrade sits beside the same Condenser and Coolant Valve. Retort G3 adds three inputs; see below.

## Retort G2

A Victorian gasworks bench. Five fireclay retorts (three lower, two upper) sit in a brick setting heated by one producer fire, so a single insulated fire serves every retort.

- **Containment:** the fireclay tubes with cast-iron mouthpieces and screw-down luted lids are the vessels; the brickwork is only the setting. One lid is off so a retort bore shows. Overpressure goes through the hydraulic main's liquid seal, a weighted relief valve and a bleeder pipe.
- **Heat path:** producer fire bed behind peep and clinker doors, flue ducts through the setting, damper and chimney.
- **Gas path:** stand pipes and bridge pipes to the hydraulic main, foul main and seal pot, then down to the east outlet.
- **Fittings:** tar drain to a catch pot with a cock; pyrometer at the firing front.
- **Access:** a raised charging stage with steps and rails puts both lid tiers within reach, about 0.97 m and 1.52 m above the deck.
- **Size and budget:** 5.85 m tall. 11,308 / 5,580 / 2,892 triangles (budget 12,000 / 6,000 / 3,000), 5 material surfaces.

## Retort G3 (high-temperature inert vessel)

Remodelled to match `docs/design/goods-recipes-catalogue.md`, where Retort G3 makes hard carbon (1000–1500 °C under inert gas) and does the graphite bake (about 1000 °C). It is an electrically heated continuous shaft furnace with a water-cooled wall, so there is no combustion anywhere near the inert atmosphere and no flue.

- **Ports:** `gas_out` east `(4, 0.45, 0)`, offgas to the Condenser; `electricity_in` west `(-4, 1.05, 0)`; `inert_gas_in` north `(-1, 1.05, -3)`, an air-class duct from Ventilation, as the catalogue specifies; `coolant_in` south `(1, 0.65, 3)`, from a Coolant Valve.
- **Power:** power cabinet and oil-cooled transformer on the west side; copper bus bars into water-cooled feedthroughs; control cabinet.
- **Vessel:** stainless double-walled, water-cooled shell with dished heads and bolted water-cooled flanges. A cut-away on the south face shows graphite felt, a glowing heater bar and the charge. The cut-away is a deliberate stylisation; a real vessel is sealed.
- **Zones, top to bottom:** inert-purged two-gate charging lock → hot zone → bellows → water-jacketed cooling zone → two-gate discharge lock → sealed drum on a trolley.
- **Gas and water:** the inert-gas panel with flow meters and an oxygen analyser feeds three purge points; offgas passes through a water-jacketed cooler and tar pot to `gas_out`; cooling-water supply and return rise from the south, with flow indicators.
- **Safety and support:** bursting disc and relief valve with vent, gauges, thermocouples, an optical pyrometer at a sight port; the vessel hangs on sliding lugs from platform girders carrying the deck, rails and caged ladder.
- **Why it beats the brick rung:** no fuel burnt and no hot flue gas; the only standing loss is heat through the felt to the cooling water (about 11 kW); continuous operation through locks.
- **Size and budget:** 7.38 m tall. 13,500 / 6,688 / 3,168 triangles (budget 14,000 / 7,000 / 3,500), 8 material surfaces including one flat stainless paint.
- **Replaces:** the earlier low-temperature alloy retort (v14), whose files are kept in `.asset-image/batches/modules-1/alloy_retort/installed-v14-backup/`.

## Files and checks

- Runtime: `assets/buildings/retort/{brick,alloy}_retort.glb`.
- Editable source: `art_source/retort/{brick,alloy}_retort.blend` plus `_metrics.json`.
- Builder: `tools/blender/retort_family_builder.py`, which reads its contract from `tools/candidates/retorts.json`. Rebuild with `./tools/asset-build brick_retort --output <new folder> --execute` (or `alloy_retort`).
- Runtime wiring: `scripts/retort_factory.gd` (`RETORTS` lists all three rungs) through the industrial view.
- Tests:
  - `tests/retort_integration_test.gd` covers every rung: Production menu, research gate, all four rotations with the gas port at 45 cm, the Condenser connection, honest prototype status, and save/load. `tests/port_heights_test.gd` measures G3's four ports from the installed model.
  - `tests/port_heights_test.gd` measures the installed markers against the catalogue.

Built as candidates in `.asset-image/batches/modules-1/` (design research, reviews and renders). The last adversarial review covered the earlier versions; the owner's own feedback drove the final pass.
