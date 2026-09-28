# G4 generator: finish and geometry review

G4 retains its hydrogen-cooled turbogenerator arrangement and existing 8×6 m site, 2.4 m west mechanical input, 1.05 m electrical marker and 0.65 m south coolant marker. This remains an existing size/shaft-height exception relative to G3, not a drop-in upgrade.

The gas, water and seal-oil auxiliaries are appropriate to the represented generator type. [Siemens Energy’s generator auxiliary overview](https://www.siemens-energy.com/us/en/home/products-services/service/utility-generators.html) supports those separate systems; [Siemens’ generator gas-analysis description](https://www.siemens.com/en-us/products/process-analytics/set-gga/) supports the monitoring cabinet’s role. These references do not validate the compressed asset’s nominal electrical rating or machinery dimensions.

## Changes

- The main casing has a centred burgundy band covering 50% of its curved outer surface, with satin metal ends. The helper splits existing faces without an overlapping paint shell.
- Casing, cooler covers and process tubing use SatinSteel; the working rotor shaft/coupling use PolishedMetal. Cast hardware and skids use DarkAlloy, cabinets use SheetGrey, and all foundation/piers use shared FineConcrete. The gauge face has the labelled nonmetallic PaleDielectric finish. Glass and electronic indicators retain their original roles.
- Current tessellation and split-normal helpers remove the old faceted cylinder appearance while retaining hard rims. Main casing, end shields, bosses and shaft seals now have genuine bores instead of solid discs through the shaft.
- Concave metal saddles follow the casing’s actual circular profile and bear on the concrete piers. Anchor pads and bolts retain that load path. The coupling guard now has brackets reaching the bearing pier.
- Cooling-riser brackets reach the casing at their actual heights; the hydrogen riser’s previously floating support now reaches the casing too.
- The west oil-feed endpoint now enters the tank. The cooler supply starts at the pump rather than the motor housing, and a return connects the cooler to the tank.

The shoulder cooler covers intentionally overlap the pressure-casing envelope as integrated cooler housings. Shafts through bearings and nozzles seated into equipment are intended connections, not accidental free-standing intersections. The sealed casing is not a complete internal electromagnetic or fluid model.

## Validation

- 133 Godot preview checks passed: contract, imported model/materials, footprint, ports, named groups, LODs and legibility under the route’s existing acceptance policy.
- 24 focused source checks passed across three LODs: centred half-area band, two curved saddles, and conservative shaft-to-bore clearance using the bore polygon’s apothem.
- Seven selected routes were checked for mesh-surface intersections: cooling supply/return, hydrogen fill, both seal-oil feeds and cooler supply/return. No unexpected contacts were found. The allowed contacts are named nozzles, valves, equipment and supports, with reasons.
- Author inspected Blender isometric/reverse and Godot captures. This is not independent review or exhaustive swept-motion certification. The pipe audit excludes the separately tagged kit dock fittings and does not prove containment or flow simulation.

| LOD | Triangles including fittings | Material surfaces excluding the legacy port band |
|---|---:|---:|
| Near | 19,020 | 9 |
| Medium | 9,976 | 9 |
| Far | 4,932 | 9 |

Measured visible draw-call delta: **50**. The unchanged material limit of ten is met. The existing family triangle policy allows 20% overshoot and, in report mode, excludes fitting triangles from its blocking count: medium/far totals still exceed the inclusive effective limits of 9,600/4,800. These warnings remain visible; no production threshold was widened. The isolated material-study ceiling of 18 was not needed by this asset.

## Remaining integration work

The old coolant arrangement depicts supply and return alongside one catalogue `coolant_in` marker. It also overlaps an authored flange with the kit’s generic fitting; the pipeline reports that explicitly. Before production integration, the paired coolant connections must become an authoritative supply/return area (or two declared ports), and the redundant fitting must be removed. This pass preserves the existing external contract rather than silently inventing a new gameplay outlet.

The historical report-only coverage rules still flag limited category/accent/port-band visibility. The restrained burgundy band follows the owner’s direction; those thresholds were not rewritten. Medium/far inclusive triangle cleanup remains outstanding. Appearance approval is distinct from these integration gates.

Editable Blend, runtime GLB, component finish ledger, geometry report, scoped contract, tool/source/texture hashes and author usage record accompany the review. Two local builds were used: initial geometry/finish pass, then oil/support corrections. No paid image request or subagent was used; token counts are unavailable.
