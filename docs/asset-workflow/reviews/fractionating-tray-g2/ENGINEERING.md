# Fractionating Tray G2 · TL4 · Sieve section

G2 is a five-stage mounted column section. It retains the approved G1 lower mount datum, 2.6m mating height, 2.58m flange diameter, east SideDraw at (1.55, 0.30, 0), 150mm side-draw bore and 2.8m stack pitch. A mixed G2/G1 fixture uses the real module-assembly API. Neither section is a ground-placeable building.

## Mechanism and access

Five 3mm stainless decks sit at 0.25, 0.75, 1.25, 1.75 and 2.25m. The near mesh drills nominal 12mm holes on a 35mm triangular pitch. The reusable sieve helper tiles and clips a triangular drilling grid, shares plate edges, and creates real upper/lower faces and through bores without thousands of separate boolean operations. It excludes inlet seal pans, outgoing segments, plate joints, stiffeners and the draw pocket. The near pattern has 2,515 holes per tray, rather than blindly copying the brief's approximate full-circle count of 4,200. Twelve-sided bore geometry approximates circular holes; ideal infinite-grid open area is 10.66%, polygonal open area about 10.18%, and the total deck fraction is lower because of undrilled areas.

Five downcomers alternate NE/SW. Each outlet has a 60mm weir; upper downcomers end 40mm above the receiving deck inside its 60mm inlet seal pan. The bottom seal leg projects 100mm into the joint. The lower tray's separate overflow pickup feeds a small sump, with an outward pipe rising outside the jacket to preserve the existing side-draw datum. This is a visual pressure-vessel circuit, not a rated gravity-drain calculation. No flow rate, efficiency or separation capacity is inferred from the mesh.

The shared tube helper now accepts an optional minimum segment count without changing existing callers. G2 uses 48/32/16 segments for its close/medium/far manway profile, with matching bores and flange rims.

A 600mm north-west manway has a raised face, seated gasket, swing-bolt cover, lifting eye and shell-supported davit. Its opening spans the adjacent tray plane; service requires removal of bolted tray panels. The review hides the cover for inspection; it does not simulate an operator entering or certify a collision-free maintenance sequence. The davit has a named pivot group, but no working articulation is claimed. Five independent two-tap level chambers avoid creating a common liquid bypass. A red low-level index is a static marker, not an asserted automatic first-tray weeping alarm.

## Envelope and materials

The welded 2.4m pressure shell carries 50mm radial insulation and a 2mm sheet-metal jacket, giving 2.504m outside diameter. This corrects the source brief's arithmetic: 50mm radial insulation alone does not increase 2.4m diameter to 2.6m. Enclosed insulation is represented by its envelope, not textured visible wool. Jacket seams, clamping bands and closures receive real penetrations at nozzles and davit supports. Davit brackets reach the pressure shell rather than relying on thin insulation cladding.

Shared satin steel, sheet-grey cladding, clean chemistry-green upper paint, dark fasteners, stainless gauge frames and small yellow safety accents distinguish TL4 from G1. No new texture family or paid image generation. The shell remains closed by default; cutaways hide the front shell and front gauges only for explanation. Open axial ends are column joints, not an open operating tower.

## Cost, validation and remaining work

The near model prioritises inspection fidelity and is intentionally expensive: around 1.08 million triangles. Medium/far use visibly coarser hole grids at 70/140mm pitch, scaling hole diameter with pitch as a visual proxy. They do not represent alternate engineering specifications. All three retain five trays and the same interface. Exact budgets, counts and measurements are in the review manifest. Further production optimisation, such as a baked perforation material for enclosed internals, remains an explicit next step before mass deployment; this authoring source is preserved.

Checks include manifold plates, rays through every modelled sieve hole, open outgoing downcomer slots, solid receiving floors, UV/Weathering presence, bounds at every LOD, four rotations of interface markers, invalid/occupied sockets, actual assembly mounting, and mixed-grade stacking. These are scoped geometry checks plus author visual review, not an exhaustive intersection proof or fluid simulation. Runtime frame measurements include vsync and the surrounding scene, not isolated GPU timings.

As for G1, the column host must collect and redistribute liquid across the 0.2m joint between odd-stage sections. This review does not implement that chassis fluid circuit, operating animation, reflux/reboiler, recipes or game installation. G2 is a different tray technology, not a claim that sieve plates improve every operating condition: low vapour load and turndown need separate gameplay balancing.

## Primary engineering references

- [Sulzer sieve trays](https://www.sulzer.com/en/shared/products/sieve-trays): perforated plates and available 5–25mm hole sizes.
- [Sulzer tray technologies](https://www.sulzer.com/en/products/separation-technology/trays): sieve trays for service without high turndown requirements; bubble-cap alternatives for low liquid loads.

Dimensions, service details and the compact five-stage layout are game-scale interpretations, not a manufacturer's certified vessel design.
