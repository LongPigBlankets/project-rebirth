# Workshop G2 — roof and modular sides

Owner direction: retain the rectangular building, increase roof complexity, and make tools/forge room additions legible. This is the existing `advanced_workshop` game ID, not the new future G3 chassis.

The 8×8 m footprint, south entrance, four worker slots and 4 m height remain. Two pitched roof planes carry a raised monitor: opaque dark glazing on the east, sheltered louvres on the west, timber rafters/ties, a capped ridge, panel seams, gutter lips and clipped downpipes. The existing kiln/chimney moves to the west central wall pier; its flue passes through a real split-panel aperture with perimeter flashing. Upper monitor parts stay below 4 m.

Four 4×4 m room plots sit OUTSIDE the host, two on each long side. Each bay has a 1.6 m-wide, 2.15 m-high clear passage, raised 0.30 m with the timber floor, a lintel, visible coupling lugs, weather flashing and a removable bolted timber cassette. Anchors sit at x ±4 m and z ±2 m; adjacent plots meet without overlap. Exported `Socket_*` transforms use the shared mounting convention, with socket-local +Z pointing outwards. Clearance envelopes and host passages are tested separately. Main front access is not an attachment bay.

The panels are named static groups with all three LODs; `workshop_attachment_visual.gd` opens/restores the entire cassette. This is visual assembly support, not implemented placement, saves, research or utility supply. The shared assembly validator is tested with representative boxes, which are test fixtures rather than finished tool/forge rooms. No fictitious external pipe/conveyor ports are added.

Shared forged iron covers framing/hardware; worked steel appears on the lathe, drill spindle/column and anvil face. Brick, timber, ember grille and dark glazing keep their roles. ReclaimedSheet and AbrasiveStone carry forward from approved G1. Benches and the drill move clear of the side passages; wall shelves that blocked those paths are removed. G1 is reproduced byte-for-byte.

The future G3 must retain these four transforms. It may add north-side bays, with additional headroom reserved explicitly. Taller specialist rooms/stacks in the old briefs must receive a reviewed envelope and a roof collar compatible with the host; no claim that the original 5.4 m wall plate fits G2. The four room bodies have independent foundations/load paths, not cantilevered loads on the bay lugs.

All three LODs retain the bays and monitor. Appearance review uses a scoped 14-surface ceiling; the original five-surface production cap is still reported as exceeded. No triangle-budget increase is needed (original caps 30k / 7k / 3.5k). Scoped geometry checks cover passages and chimney/roof intersections; they are not exhaustive collision certification. Existing static hot grille is decorative and does not create fuel or heat gameplay.
