# Metal grades and reusable exhaust

Implemented 2026-09-13. This pass implements the agreed named metal subtypes and
grade-safe inputs, plus the Exhaust Tower. It does not implement the earlier
proposed three production-route rates, Workshop attachment bays, electric modules,
injection lances, chemical cooling or automated casting. Those remain future work.

## Catalogues and grades

Iron remains a single good: G1 Cast Iron; G2 Forgeable Iron; G3 Refined Iron;
G4 High-Purity Iron. Steel remains a single good: G1 Basic Steel; G2 Standard Steel;
G3 High-Quality Steel; G4 Precision Steel. The same names are defined for existing
Molten Steel and Hot Cast Steel intermediates. These are gameplay tiers, not an
engineering classification. DRI, Austenite and GOES were not added as grades.

Definitions live in `data/catalog/grades.json`. All four rows appear in the
resource table and goods graph. Recipe hovers describe named material subtypes.

- Tools G2 from Iron and Iron Parts G1 require Iron G2+ (not Cast Iron).
- Tools G3 from Iron and Iron Parts G2 require Iron G3+.
- Refine Iron requires exactly G1 and produces G2; it cannot silently consume
  higher-grade iron and downgrade it.
- Generic construction continues to accept all Iron grades.
- No new production recipes for G3/G4 were unlocked in this pass.
- Existing recipe IDs, outputs, research milestone IDs and durations remain stable.

Existing saves preserve numeric grade IDs, quantities, tools already equipped and
production progress. Existing G1 inventory now displays Cast Iron. A normal tool
recipe waiting on the old input can wait for the newly required Forgeable Iron;
inventory is not automatically upgraded or erased. Save version stays unchanged.

## Exhaust Tower: final design and connectivity

One buildable building with **three aligned dark-brown metal stacks emerging
directly from a substantial brick mass**. The middle stack is lower; the two outer
stacks are slightly taller. Includes retained rain hoods with open discharge gaps,
bands/rivets, service ladder, inspection doors, drains, gauges and low pipework.
There are no projecting side intake pipes.

- Build menu: Production. Research: Modular Steelmaking.
- Footprint: 3×3 tiles; selection volume height 8 m.
- Cost: 10 Brick + 10 Iron + 10 Concrete; normal 48-hour construction.
- Zero production workers. UI explicitly says: This building doesn't need workers.
- Exactly one south-facing exhaust intake at local `(0, 3.2, 3)` metres.
- Matches the existing Ventilation north outlet at `(0, 3.2, -3)`.
- Connection matching rejects non-ventilation buildings, even if their duct type
  and geometry otherwise match. No direct Cooling connection is exposed or loaded.
- Air delivery remains separate from the ventilation exhaust outlet.

The earlier experimental Cooling extraction hood/side-port and multi-inlet tower
were superseded by the user's final direction. Their temporary source/export files
may remain as inactive iteration artifacts; the game loads neither the Cooling
hood nor any tower side connectors.

## Flow model

`scripts/exhaust_network.gd` routes nominal duct-load units/hour, not mass or energy.
The authored `exhaust_profile` on Ventilation currently produces Smoke while its
connected chamber is actually processing. The shared interface also accepts Steam
and Other media delivered through Ventilation; tests exercise those profiles. This
does not add steam-producing recipes or an upstream exhaust duct network to every
other building yet.

Capacity is 12 nominal units/hour multiplied by condition. The inspector shows
current per-medium flow and cumulative totals. Flow advances on simulation ticks,
stops with unavailable/idle sources and survives save/load. Missing/null profiles
default safely to no flow. No per-frame scene-tree simulation was added.

The tower is a passive outlet, **not a filter**. It does not remove existing
pollution, consume fuel/electricity or grant the proposed future +25% electric
ventilation bonus. Unconnected, unavailable or excess exhaust vents locally so
existing compounds do not become blocked by a newly introduced requirement.
There is no fluid/particle plume simulation or additional lighting in this pass.

## Asset and performance

Source: `art_source/steelworks/exhaust/exhaust_tower.blend`.
Runtime: `assets/buildings/steelworks/exhaust/exhaust_tower.glb`.
Builder: `tools/blender/exhaust_builder.py`.

The model uses existing baked brick, weathered metal and refractory maps. Godot
rebinds the maps to shared resources and applies the dark brown metal tint.
Mipmaps and anisotropic filtering are retained. Geometry is merged by LOD with
four opaque surfaces at each level; small service details are removed at distance.

| LOD | Triangles | Range |
| --- | ---: | --- |
| Near | 12,138 | <40 m |
| Medium | 5,878 | 40–100 m |
| Far | 2,218 | ≥100 m |

These are asset budgets, not an FPS/temperature benchmark. The approved Cooling
model and its rendering budget are unchanged after removing the experimental hood.

## Verification

Passed: metal specs/save/exhaust 42 checks; actual Godot render/UI 19; steel assets
397; schema 1,029; complete industry suite 482; steel chain 30; recipe row 82;
cooling production 31; cooling asset 266; construction 207.

The formerly stale industry suite now uses completed-building fixtures, supplied
cooling water, the new grade requirements and cart-ID lookup instead of assuming
the first vehicle is the test cart. No production/construction checks were bypassed
in gameplay; scenario placement is confined to fixture setup.

Captures and logs: `metal-specs-pass` in the writable staging workspace.
