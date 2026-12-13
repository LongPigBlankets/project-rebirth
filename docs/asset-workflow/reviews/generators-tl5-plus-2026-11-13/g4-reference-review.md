# Generator G4 reference and paired revision design check

Reviewed 2026-11-14. **Conditional design pass for the proposed 5.40 m G5 / 6.80 m G6 shells**, with actual saved-mesh and strategy-view validation still required. This does not approve installation or recertify the historical ladder.

## Exact historical reference

`g4-reference-design.json` binds the historical G4 Blender source, all-LOD measurement output and a reproducible installed-geometry equivalence record. The defining `Stator_casing` measures **4.30000007 × 2.09999990 × 2.09999990 m** in near, medium and far. The consistent new comparison is shell **X length**, excluding shaft, exciter, plinth, pipework and empty space between parallel machines. Both new shells share their longitudinal bounds; their union therefore does not add aisle width to the measure.

The new proposed lengths give G4→G5 **25.58%** and G5→G6 **25.93%** growth against the unchanged 25% threshold. G4–G6 remain TL5, so each new step also needs an increased accent count.

The retrospective G4 declaration counts **three functional visual accent families**: glass coupling guard, teal status/HMI indicator suite, and grey control/cabinet enclosure suite. Repeated RTD lamps, bottles, cabinet panels and instances are not additional cues. The grey suite inherits the actual CabinetGrey role, retained as SheetGrey by the approved finish treatment. This is an explicit semantic reconstruction, not a claim that the old metrics already contained accent metadata. G5/G6 need at least four/five corresponding distinct functional groups. A genuinely modeled oil-level sight assembly is a reasonable additional shared function; renaming arbitrary subparts is not.

All four historic staging GLBs match their original receipt hashes. Their decoded mesh attributes, indices, material assignments and node trees match the currently installed G1–G4 GLBs exactly. Whole-file hashes and embedded texture payloads differ. Consequently the historical Blender source is suitable for geometry/semantic reference, while **current installed GLBs must provide runtime appearance and silhouette captures**. No old source, GLB, metrics or catalog entries were modified.

## Revision layout conditions

- Both bodies start X=−3.45. G5 ends at 1.95; G6 at 3.35. This leaves more credible coupling space than retaining the previous body centre while stretching the shell westward.
- Distribution centre X=−4.25, output bearing near −3.905, coupling −4.10..−3.55 and local bearing near −3.60 can fit within the west edge. Saved meshes must confirm actual bore/shaft overlap, guard termination, pedestal clearances and end-cover contact; a transformed legacy support chain is not sufficient evidence.
- G6's compact exciter/tail must stay at or inside approximately X=3.95, including bolts, end cap and local guard. Preserve a genuinely clear east bypass, not merely a clear centreline. No claim of matching a commercial exciter or validated electrical rating follows from the shortened enclosure.
- The 1.05 m axes and existing diameters retain the central aisle clearance. Preserve the raised deck, stair landings, rail opening and body/head envelopes while extending the shell beside the stairs.
- Cabinets at Z=±2.98 preserve outboard separation from the longer main bodies. Confirm their east-facing controls, cabinet footing and service stance remain clear of the tail and footprint boundary. The outboard coolant pipes, terminal buses and gantry posts require fresh collision checks after longitudinal remapping.
- Extend the actual rotor, jacket and frame interfaces with the shell. Keep lifting points and saddles connected; add or redistribute real supports if the existing end supports leave an implausible visual span. The resulting long industrial casings are acceptable illustrative forms, without implying manufacturability, critical-speed performance or increased gameplay capacity.
- Retain dark walking surfaces, yellow safety features and red power identifiers. Measure lighter neutral finishes in the actual strategy camera; do not lower contrast thresholds.

The historical G2→G3 silhouette failure remains separate. Rebuilding G5/G6 cannot correct or silently waive that predecessor result.
