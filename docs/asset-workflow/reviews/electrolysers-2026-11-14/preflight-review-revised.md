# Electrolysers — revised host concept preflight

Verdict: **revise before paid concept preparation: 0 critical, 2 major findings**. The abstract electrochemical-host direction is now coherent. The remaining corrections are bounded layout/wording changes; they do not require modelling, recipe simulation or new image variants.

Reviewed the exact rewritten G1–G3 entries in `briefs/thermal_chemical.json`: roles, hero/components, all external interfaces and circuits, heights, progression, accents, moving groups and rest-state cues. Owner TL2/TL3/TL5 and8×6/8×6/12×6m dimensions are present. No geometry or capacity was measured.

| ID | Severity | Evidence | Required concept correction |
|---|---|---|---|
| R01 | Major | G2 west end is only1.6m between its4.8m central bank and8m plot edge, but `Period electrical equipment`, `Feed and return skid` and `Service deck` all use that bay. G3 west end is2.5m deep, yet `Contained dry-feed handling`, `Isolated liquid and gas services`, `Electrical and coolant skid` and `Access deck` all occupy it; bulk port west[0,2] enters the proposed southwest stair zone. | Assign actual non-overlapping concept zones and stairs, as below. Move power equipment away from the stair bay. Move G3 bulk inlet to west[0,0], or give an equally concrete route that avoids stairs and does not float above an unsupported hopper. Record its tile change in `contract_delta`. Do not rely on a generic phrase that routes remain clear. |
| R02 | Major | G3 `offgas_out.carries` still includes `fluorine` although the revised host disclaims a universal process and the previous review flagged elemental-F2 versus fluoride emissions. | Replace with explicit compatible species such as `new:hydrogen_fluoride`, or state that existing `fluorine` is a catalogue proxy for fluoride-bearing offgas, never an elemental-fluorine production claim. Keep chlorine as an alternative process effluent, not a gas mixed with hydrogen. No need to implement new goods during concept preparation. |

## Feasible bounded layout corrections

Coordinates are metres, X east, Z south; these are concept reservations, not final mesh proof. Pipe/support/rail thickness must fit inside them.

**G2:** retain bankX[-2.4,2.4],Z[-1.1,1.1],bottomY.5. Put a1.1m nominal south deck atY1.2,Z[1.3,2.4], with at least.9m clear after rails. Reserve a straight stair in west bayX[-3.65,-2.65],running alongZ approximately[-1.2,1.8] including landings: eight.15m rises and seven.27m goings consume1.89m plus landing space. Upper landing connects directly east into the south deck, with no rail across its mouth. Reserve NW wet equipmentZ[-2.7,-1.4]; route the west-centre liquid connection north along a narrow edge-side pipe corridor before entering that skid, outside the stair body envelope. Move the electrical cabinet to an east dry bay with a north-facing control approach; retain the liquid draw near its actual east-centre port, below/away from the control standing area. North separators remain in the north strip. All these zones need explicit compact equipment sizes in the prompt; do not imply a full industrial cabinet fits wherever left over.

**G3:** retain cell housingX[-3.5,3.5],Z[-1.15,1.15],bottomY.7. South deckY1.8,Z[1.4,2.55] provides a nominal1.15m band for≥1.0m clear walking space. Reserve SW stairsX[-5.7,-3.65],Z[-.6,2.7]: two.9m rises (six.15m risers each), approximately1.35m flight runs and≥.9m intermediate/upper landings, with two adjacent clear flight widths around.85m. Join upper landing directly into the west end of the deck. Reserve NW feed/lift bayX[-5.7,-3.7],Z[-2.7,-.9], bulk inlet west[0,0] atZ−2. Route the west-centre liquid feed north along the boundary-side corridor, not through either stair flight. North separators/services occupyZ[-2.75,-1.4] beside the shell. Move power/coolant equipment to an explicitly compact NE package, approximatelyX[3.85,5.6],Z[-2.7,-1.45], facing a separate ground-control aisle south of it. Reserve east tapping corridorZ[-.65,.65] through toX6. The argon receiver may use the southeast bay beside its south connection, leaving its valve approach clear. North exhaust atX3/Z−3 must remain outside the NE cabinet volume.

These reservations show that the wider G3 is plausible without reducing its hero or hiding cabinet/stair intersections. They do not establish full cassette removal clearance; the brief correctly promises only a supported parked lift/rest pose, not a proven maintenance cycle. For G1, retain a real central/perimeter aisle around the stated two-row low bank and keep lift posts out of it.

## Prior findings status

- **Fixed at concept level:** genuine divided inserts, separated gas spaces/headers/returns; no copper in liquid output; no invented membrane clean-water split; no universal960°C or nitrogen; chemistry-dependent services explicitly isolated; neutral non-glowing rest pose; enclosed fume destination; actual mechanical bulk lift; revised TLs/footprint/east offsets.
- **Fixed in principle, needs R01 zoning:** high G2 straight-stair/deck assumption and G3 deck-through-cabinet collision. The new1.2/1.8m deck heights are feasible, but all west-bay equipment cannot share the same footprint.
- **Still unresolved:** R02 fluoride wording.
- **Not a concept blocker:** solid-metal harvest is explicitly manual service. Later recipe/contract work must preserve that logical-handling abstraction rather than silently using a liquid outlet for solid inventory.

Progression has two honest cues: G1 cell depth.70m to G2 contained-bank height2.4m plus TL2→TL3; G2 housing4.8m long/2.4m high to G3 housing7.0m/3.2m plus TL3→TL5. Freeze the measured hero assembly definition before later strict tests, excluding piers, lift beams and masts. Accent groups must be counted by actual functional assemblies; the combined G2 yellow-rail/brass-board prose is not itself a measured assembly count. No need to invent more accents now because hero growth and era already supply two cues.

Component counts7/8/9 are appropriate; none padded. Keep the separate closed services, grounded handling structure, modest chemistry-green upper covers, manual-to-contained-to-modern silhouettes, and stated recipe abstraction. The tall G1/G2 closed risers should visibly pass through a defined cooling/separation path and return to the appropriate compartment; do not draw capped decorative dead ends or an atmospheric stack.

Engineering references remain those in `preflight-review.md`; no additional research or execution was needed for this scoped re-review.

### Exterior-interface routing clarification

For G3, keep east liquid port(6,.65,−2) separate from the NE cabinet: route its pipe around the cabinet's north side atZ−2.87, then outside its east side atX5.8 before the final normal entry. Reserve pipe radius≤.05m and bends≤.10m in that boundary corridor. The north exhaust(X3,Y3.2,Z−3) is west of the cabinet; support it without blocking the low liquid line. Keep east molten port(6,.8,0) in theZ±.65 tapping corridor. Place the argon receiver nearX4.5/Z2.3; approach it from south port(3,1.05,3) alongZ2.8, outside deck edgeZ2.55. NW compact dry hopper nearX−5.25/Z−2.05 and separate liquid receiver nearX−4.15/Z−2.1 can share the reserved bay without sharing a process vessel.

For G2, bound the cabinet toX[2.65,3.55],Z[-1.3,.1], facing a ground stance nearX3.1/Z−1.9. Bound the separate cooler/draw package toX[2.65,3.6],Z[.5,1.5]; route its outlet alongX3.8 to east port(4,.65,0), outside the cabinet. Keep NW inlet routing atX−3.9 until north of the stair. These bounds must include equipment feet and leave their named routes empty; they are not permission to fill the whole reserved bay with unconstrained parts.

## Resolution re-review — final concept-preparation gate

**Ready for owner concept-generation review: 0 unresolved critical or major findings.** R01 and R02 are fixed in the current authoritative entries and matching prompt reservations.

- R01 fixed: G2 separates west stair/NW wet equipment from the east cabinet and cooler, with explicit boundary-side liquid routes. G3 reserves a2.2m-wide SW stair bay, moves bulk feed to west[0,0] and its NW receiver, relocates power/coolant to the NE package and keeps its1.0m south control aisle separate from the tapping corridor. The east liquid line passes north and east around the cabinet. Argon remains outside the south deck edge. These are feasible concept reservations; measured mesh clearances remain a modelling-stage requirement.
- R02 fixed: G3 offgas now uses `new:hydrogen_fluoride`; the prompt explicitly identifies fluoride-bearing offgas routed to external treatment, without elemental-fluorine or shared-hydrogen-exhaust claims.

This bounded re-review inspected the amended component positions, `concept_layout_zones`, exterior ports and final prompt reservation sections only. It adds no modelling, simulation or operating approval. No further research or tests were performed.

Reviewed file hashes:
- Authoritative thermal_chemical.json: `79fd85720f25f5d0c7c208e7d7b5f2e0e846d8f1c81bb19f2e960bfa7f34a34e`
- electrolyser_g1-concept.md: `07cd3e2f0b5fc42eeb9d2dc52956fc6ecc4d601d53e3a621fce9728b67ac8d18`
- electrolyser_g2-concept.md: `3123acf763c6945dc3d81aab63319baaffa3d64e592da98e95a5217df918d0e2`
- electrolyser_g3-concept.md: `e36320f61b2ec75b61a2b166caa80ed6d952578e73703c2b687a693a94cb671b`
