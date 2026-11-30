# Transport units and clearance — agreed design, 12 October 2026

Design contract only; the catalogue and transport simulation are not migrated by this document.

Goods have a transport unit, weight class, and size class independent of quality grade. Existing kg/L/count/energy recipe quantities need an explicit conversion before migration; a unit is not automatically one kilogram.

| Weight class | Load per unit | Examples |
|---|---:|---|
| Featherweight | 0.1 | CPUs |
| Lightweight | 0.5 | |
| Medium | 1 | |
| Heavy | 2.5 | Uranium |
| Ultraheavy | 10 | Modular building frames |

Enforce both a unit-rate ceiling and shared weighted-load ceiling. For one good, units/time = min(unit ceiling, load ceiling / multiplier). Mixed loads share both capacities.

| Size | Examples | Route constraint |
|---|---|---|
| Regular | All liquids/gases, all ores, ordinary discrete goods | Compatible ordinary routes; phase and goods compatibility still apply |
| Large | Vehicles except larger overrides, manufactured pipe sections, solar panels, larger electrical components | Conveyor transport requires two flat belts side by side acting as ONE double-width route. Trucks, trains and cranes may carry them if rated. No double trough exists. |
| Very large | Modular building frames, wind turbines/blades, assembled BESS batteries, locomotives, large electrical equipment | Train, truck or crane ONLY. Never belts, troughs or gravity chutes. |

Individual battery cells remain Regular; assembled BESS units are Very large. Manufactured pipe goods are Large; liquid inside a pipe is Regular. Specific goods override broad categories.

Double flat belts have one shared cargo inventory and synchronized movement, with two-belt clearance at every segment, junction and endpoint. Size is a fit gate, not a second weight multiplier. Grades alone do not grant increased size clearance. Equipment must still fit the actual load, span and turning envelopes.

Heat retains its dedicated building/heat-pipe contract. Electrical power is continuous network delivery; do not turn electricity into belt cargo.
