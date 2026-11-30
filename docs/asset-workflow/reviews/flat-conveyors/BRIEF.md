# Flat conveyor ladder G1–G4

Owner: G1/TL2, G2/TL3, G3/TL4, G4/TL5. Direct Blender construction with the established material scheme; no image-generation requests.

Build straight 4m visual modules in single and synchronized double configurations. All grades preserve a 0.8m carrying plane and 0.8m individual belt width. Local +Z is travel, ground-centred pivot, input at (0,0.8,-2), output at (0,0.8,2). Single reserves 2×4m, double 4×4m including drive/access clearance. Double lanes are centred at ±0.45m and share one cargo route. No central guard protrudes above the carrying plane. The physical item envelope still needs checking; the size enum is not an unlimited load guarantee. Very large goods never fit any belt route.

G1 uses woven canvas, timber legs/frame, dark iron bearings/straps and an external shaft coupling. G2 uses rubber, steel frame, guarded gearmotor and modest orange covers. G3 uses machined alloy, removable steel covers, optical sensing and precise support fittings. G4 uses a sealed drum motor, chamfered grey covers with dark reinforcement ribs, low orange inserts and integrated drive electronics. Avoid broad orange paint coverage and keep all carrying surfaces flat.

Mechanism: closed belt loops around head/tail drums, supported carrying bed, a clear return run and return idlers, take-up screws, mounted bearings, anchored legs, guarded drive fittings. Small transfer lips finish the common input/output seam. Both double lanes share head/tail axles and animation phase. Material scrolling must move +Z on the top and -Z underneath; geometry-only named groups are not animation proof. Smooth plain rollers have no visible phase markings; their rotational physics are not simulated in this pass.

Retain existing throughput multipliers 1/3/6/12 as design data. Do not invent absolute unit rates or weighted-load limits, or equate visual belt speed with capacity. Display one illustrative 0.35m/s animation for all grades during review.

Reference: [Dorner end-drive belts](https://advancedmotion.dornerconveyors.com/products/2200-series/2200-belted-conveyor/flat-belt-end-drive) informs pulley/bed/tracking arrangements. [Interroll transfer conveyors](https://www.interroll.com/products/lcp/lcp-transfer-conveyor) informs a future distinct transfer mechanism; a flat belt cannot simply be bent sideways and treated as a junction.

Scope: this straight ladder and paired version for owner review. Corners, split/merge transfers, ramps and elevated runs will need separate geometry and swept cargo checks. Transport simulation and installation are not included. Three LODs, 24k/14k/7k triangle limits, maximum twelve surfaces; actual counts recorded. Check support/return-belt intersections, seam heights, size gates, double synchronization, input/output rotation and real renderer results.
