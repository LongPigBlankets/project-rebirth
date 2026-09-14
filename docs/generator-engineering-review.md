# Hydro generator: engineering-informed revision

The `electric_turbine` save/building ID now depicts a **permanent-magnet alternator**, not a turbine or an electric motor. A water wheel supplies shaft work directly or through the shaft pieces (straight, corner, tee, cross); generators on one shaft network share its power. Steam machinery is not introduced by this change.

## Physical arrangement

- A single fixed, coreless, insulated stator sits between two shaft-mounted steel back-iron discs.
- Each rotor carries 12 alternating N/S poles. Corresponding inward-facing poles on opposite rotors have opposite polarity. Both discs rotate together.
- Nine stationary coils form three series strings: 0–3–6, 1–4–7 and 2–5–8. Starts meet at an insulated star point; the three line ends leave through separate terminal bushings. These are **AC phase outputs**, not positive/negative DC posts. Rectification and regulation are future electrical-system decisions.
- Coil artwork is a continuous spiral with separate start and finish leads; the finish returns beneath the turns. The small number of rendered turns represents a winding bundle, **not a winding specification**.
- The model has a 15 mm stator and 3 mm mechanical clearance on each side. Magnet-face separation is therefore **21 mm**, not 3 mm. Blender checks the actual transformed magnet and conductor vertices against this envelope.
- Both bearings and the input shaft share the standard 1.05 m centreline. The fake offset gearbox is removed; generator animation now follows the input phase 1:1. Axial tie studs pass through the stator's open centre, outside the shaft and inside the winding ring. Fixed stator mounts stay outside the rotor radius.
- A removable peripheral splash guard and radial bars protect the disc assembly. This is visual guarding, not a certified finger-safe enclosure. Phase leads pass through the opening at the top.

## What the preview means

`generator_exploded_review.glb` is exported from the same near-LOD geometry. Each rotor is displaced by 0.6 m and the potting over the coils is cut away for inspection. **These gaps and exposed coils do not occur in the assembled game asset.** The review GLB is not referenced by the gameplay factory.

## Reference basis and limits

The topology follows the dual-steel-rotor/coreless-stator principle described in [Hugh Piggott's axial-flux alternator](https://scoraigwind.com/SEIpics/axial.htm). His [recipe-book updates](https://scoraigwind.com/axialplans/recipe%20update/index.htm) explain series/star grouping, insulation and compact coil packing. This is an independently authored visual adaptation, not a reproduction of a dimensioned set of plans.

This revision corrects topology and obvious geometric contradictions; it does **not** establish a buildable 8 kW machine. Before a physical rating is credible we would need:

- Hydro head/flow, actual transmission ratio, shaft RPM and torque.
- Magnet material/strength, flux distribution, rotor thickness/deflection and magnetic attraction loads.
- Actual wire gauge, turn count, resistance, voltage, current, electrical loading and temperature rise.
- Bearing selection, axial location, balance, shaft/keyway dimensions, fastener preload and overspeed containment.
- A regulator/load controller, protections, earthing and a defined AC/DC consumer interface.

The existing 10 kW mechanical → 8 kW electrical conversion remains a **game-balance setting**, not a calculation from the asset. Neither output frequency nor voltage is simulated. The inherited internal material ID `Generator_Ferrite` identifies dark magnet artwork only; it does not specify the actual magnet chemistry.

## Compatibility and performance

Existing footprint, recipes, construction costs, unlocks, port cells, building ID and saves remain compatible. No new power consumer, battery, resource, texture map, light or particle system was added. Existing mapped materials remain mipmapped and shared. The two joined runtime groups are still static geometry and `GeneratorRotor`; three LODs remain enabled.

Automated coverage: actual Blender clearances/counts; Godot stator/rotor separation, pole sequence, phase animation, port rotations, footprint sweep, shared materials and LOD budgets; real-map water-wheel → transmission → generator generation and save/load restoration. These tests validate game integration and geometry, not electromechanical performance.

The previous source, asset, animation, catalog and tests are backed up under `/Users/crisu/Documents/ChatGPT/Project Rebirth/generator-engineering-pass/backups`.
