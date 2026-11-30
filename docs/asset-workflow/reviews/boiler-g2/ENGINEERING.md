# Boiler G2 — design corrections and evidence

Prepared 2026-11-03 from `batches/modules-2/briefs/thermal_chemical.json` and `.md`, id `boiler_g2`. Existing batch briefs remain intact; this document records proposed corrections for the next concept.

## Primary references

- [ACME CEJS manufacturer's bulletin, revision 2022-06, pp. 1–2](https://www.aepthermal.com/wp-content/uploads/2025/04/Bulletin-CEJS-Rev.-2022-06.pdf): recirculation feeds electrode jets; a motor-driven sleeve diverts selected jets to regulate output. Stopping circulation stops heat production. Water conductivity is integral to operation. This is the selected mechanism reference, not a source for the game's dimensions or exact assembly layout.
- [AEP Thermal CEJS product description](https://www.aepthermal.com/jet-type-steam-boiler/): insulated pressure equipment, electrical protection and monitoring support the modern electric-boiler visual language.
- [PARAT IEH](https://parat.no/products/ieh-high-voltage-electrode-boiler): comparison reference from the original brief. Its immersed-electrode/level-control arrangement must not be conflated with the selected jet/sleeve mechanism.

## Proposed resolutions

| Original issue | Proposed resolution |
|---|---|
| 2.4 m diameter, 4 m tangent length and hemispherical heads cannot fit the stated 4 m shell envelope | Keep the intended 1–5 m shell envelope; use 2.8 m barrel and 0.6 m ellipsoidal heads. Diameter describes finished cladding, not metal plus an extra insulation layer. |
| A straight stair to 3.2 m conflicts with the compact east bay; that deck also leaves the upper actuator out of comfortable reach | Raise the service deck to 4.2 m and propose a fixed ladder at the north-east with guarded/gated landing. All ordinary operating controls remain at ground level. This access change is part of concept review. |
| Tiny cabinet called a transformer and switch cabinet | Depict controls/switchgear and enclosed supply trunk only; do not imply a complete high-voltage transformer fits inside. |
| Calorifier description implies an unmodelled district-water return | Split the existing water supply to the calorifier water side; keep its boiler-side condensate return internal. Do not add a fourth fluid port. |
| Ultrapure water suggested as mandatory for a conductive heating process | Keep the feed contract and show conditioning/monitoring; no new gameplay dependency in this visual task. |
| Relief continuously vents in running/blocked states | Close relief during normal operation; stop/unload on blocked output, reserve lifting for overpressure. |
| Steam buffer open question | Carry forward the existing eight-unit buffer for compatibility. |

The separator, calorifier, platform and all precise dimensions are project design proposals. Manufacturer evidence supports the operating principle, not certification of this arrangement. Spatial plausibility remains to be checked in the model.

Do not automatically remove an existing fuel conveyor during future upgrade integration. Determine and test the game's existing migration behaviour before offering G1→G2 replacement. No runtime/catalogue changes are made at this concept stage.
