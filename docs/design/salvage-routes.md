# Salvage routes for the 32 circular building dependencies

**Recommendation** — Guarantee a few specific finds in separate ruins. Start with ordinary industrial components and keep CNC tooling and servo equipment in the hardest sites. Leave the recipes, construction bills and starter stock alone. The quantities below are proposed allocations, not existing stock.

**Partly superseded.** This review predates two recipe changes. Metal pipe no longer needs plastic, and salvaged Hydraulic Equipment G1 can be reworked to G2. The Piping G2 and Hydraulic Equipment G2 finds are now optional. The tables below keep the original counts. See the [current audit](production-dependencies.md) for the remaining loops.

The [current audit](production-dependencies.md) counts a grade as available wherever it could be found. This review reserves each proposed find for one named use, except for the construction kit, which returns after each build. It counts a grade as locally available only after a production route opens. All 32 buildings, the 39 other blocked buildings and all 627 blocked orders then have a route. All eight proposed grades can eventually be produced locally.

## Suggested finds

| Suggested existing location | Good | Units | Reserve for |
|---|---|---:|---|
| Bottling plant | Hydraulic Equipment G2 (Low pressure) | 1 | Ore Sorter G1. Optional early access to iron. |
| L-shaped foundry | Hydraulic Equipment G3 (High pressure) | 1 | Concentrate Beneficiation G1. Prioritise copper, nickel and other trace ores before building a crusher. |
| Assembly works yard | Construction Equipment G2 (Excavator, loader, mixer, dump truck) | 1 | Reuse on successive builds, starting with Burner G3. Avoid consuming it in fleet conversion. |
| Refinery pipe rack | Piping G2 (Steel or lead with polymer fittings) | 4 | Process Column G1. Furnace G2 needs five, so make more first. |
| Machine shop and foundry | Tool G5 (Machine tool) | 8 | Three for Assembly G3, two for Drawing & Extrusion G3 and three for Press G3. |
| Assembly works inspection equipment | Optics G4 (Lithographic) | 2 | One for Cleanroom G3 construction and one to install the Chips G2 line there. |
| Assembly works machining bays | Tool G6 (Precision / CNC) | 11 | Six for Machine Tool G4 and five for Assembly G4. |
| Assembly works servo drives | Hydraulic Equipment G4 (Servo) | 2 | One each for Machine Tool G4 and Assembly G4. |

This is a 30-unit allocation including the optional early sorter. Keep the two late G4 builds together. If the player spends the first three precision tools on Additive Works G4 or uses the first servo on Press G4, the remaining stock may no longer cover both. For a more forgiving map, put duplicate finds in another industrial district or allow later trade. Keep at least one guaranteed route independent of ruin damage and random loot. Shelled foundations should keep their current salvage rules.

## Why the order matters

1. **Mining and heat.** Ordinary factory hydraulics are G1. The first sorter needs G2 and beneficiation needs G3. The G2 construction kit opens Burner G3. With nickel and G3 heat, players can make High-Temperature Alloy G2 for Process Chamber G3.
2. **Piping.** Process Column G1 can extract aromatics from Tar G2. The existing Liquid Reactor G1 can then make Thermoplastics G3. This satisfies the G2 minimum for steel pipe at Drawing & Extrusion G2. Assembly G2 can now make low-pressure hydraulics once spring copper is available. Buying or recovering G4 piping is unnecessary for this route.
3. **Machining.** Drawing & Extrusion G3 opens the higher pipe grades, including the specialist pipe for Furnace G3. Assembly G3 opens high-pressure hydraulics and the next construction kit. Press G3 supplies the forming work needed before precision manufacturing. Hold off on Machine Tool G3, Rolling Mill G3 and Process Column G3 until additional Tool G5 is available. Those three alone would consume another eight.
4. **Electronics.** Chips G2 feed Integrated Electronics G3, which feed Servers G3. Reserve 100 servers for the Compute installation. Industrial Robots G2 can then be built using six Compute, without relying on a repaired robot. An installed robot uses one Compute per operating cycle. Make two more servers per G4 manufacturing building that needs them. Surface Treatment G4 can make replacement Optics G4 with Glass G4 and molybdenum, so Cleanroom G4 can follow.
5. **Precision production.** Machine Tool G4 makes Fasteners G4 and Moving Parts G4. Assembly G4 makes Frames G4 and replacement servo hydraulics. Together these restore the inputs for both tool grades, including the G5 tools needed by the deferred buildings.

## Every building in the original loop list

Only requirements blocked in the original map audit appear below. Ordinary base materials still apply. Grades are minimums and construction equipment is a loan. The stage is the earliest cumulative group with a route under the reservations above. It does not imply that every input is available immediately.

| Stage | Building | Original blocked requirements | Use of proposed salvage |
|---|---|---|---|
| 1 · Mining and refining | Burner G3 | 1 × Construction equipment G2 | shared G2 kit |
| 1 · Mining and refining | Concentrate Beneficiation G1 | 1 × Hydraulics G3 | 1 × Hydraulics G3 |
| 1 · Mining and refining | Furnace G2 | 5 × Piping G2 | Make locally |
| 1 · Mining and refining | Ore Sorter G1 | 1 × Hydraulics G2 | 1 × Hydraulics G2 |
| 1 · Mining and refining | Ore Sorter G2 | 1 × Hydraulics G2 | Make locally |
| 1 · Mining and refining | Ore Sorter G3 | 1 × Hydraulics G2 | Make locally |
| 1 · Mining and refining | Process Chamber G3 | 2 × High-temperature alloy G2 | Make locally |
| 1 · Mining and refining | Process Column G1 | 4 × Piping G2 | 4 × Piping G2 |
| 1 · Mining and refining | Process Column G2 | 14 × Piping G2 | Make locally |
| 2 · Machining | Assembly G3 | 3 × Tools G5, 1 × Hydraulics G2, 1 × Construction equipment G2 | 3 × Tools G5, shared G2 kit |
| 2 · Machining | Burner G4 | 2 × High-temperature alloy G2, 3 × Piping G2, 1 × Construction equipment G3 | Make locally |
| 2 · Machining | Concentrate Beneficiation G2 | 1 × Hydraulics G3 | Make locally |
| 2 · Machining | Concentrate Beneficiation G3 | 1 × Hydraulics G3 | Make locally |
| 2 · Machining | Condenser G1 | 5 × Piping G3 | Make locally |
| 2 · Machining | Condenser G2 | 5 × Piping G3 | Make locally |
| 2 · Machining | Condenser G3 | 5 × Piping G3 | Make locally |
| 2 · Machining | Drawing & Extrusion G3 | 2 × Tools G5, 1 × Hydraulics G2, 1 × Construction equipment G2 | 2 × Tools G5, shared G2 kit |
| 2 · Machining | Furnace G3 | 5 × Piping G4, 2 × High-temperature alloy G2 | Make locally |
| 2 · Machining | Press G3 | 3 × Tools G5, 1 × Hydraulics G3, 1 × Construction equipment G2 | 3 × Tools G5, shared G2 kit |
| 2 · Machining | Process Chamber G4 | 3 × High-temperature alloy G3, 6 × Piping G4, 1 × Construction equipment G3 | Make locally |
| 2 · Machining | Retort G3 | 3 × High-temperature alloy G2, 3 × Piping G4 | Make locally |
| 3 · Electronics | Cleanroom G3 | 1 × Optics G4, 1 × Construction equipment G2 | 1 × Optics G4 plus 1 for Chips G2, shared G2 kit |
| 3 · Electronics | Cleanroom G4 | 1 × Optics G4, 1 × Industrial robot G1, 2 × Servers G3, 1 × Construction equipment G2 | shared G2 kit |
| 3 · Electronics | Joining G4 | 2 × Servers G3, 1 × Industrial robot G1, 1 × Construction equipment G3 | Make locally |
| 3 · Electronics | Surface Treatment G4 | 2 × Servers G3, 1 × Industrial robot G1, 1 × Construction equipment G3 | Make locally |
| 4 · Precision | Additive Works G4 | 3 × Tools G6, 2 × Servers G3, 1 × Industrial robot G1, 1 × Construction equipment G3 | Make locally |
| 4 · Precision | Assembly G4 | 5 × Tools G6, 2 × Servers G3, 1 × Industrial robot G1, 1 × Hydraulics G4, 1 × Construction equipment G3 | 5 × Tools G6, 1 × Hydraulics G4 |
| 4 · Precision | Machine Tool G3 | 4 × Tools G5, 1 × Hydraulics G2, 5 × Piping G2, 1 × Construction equipment G2 | shared G2 kit |
| 4 · Precision | Machine Tool G4 | 6 × Tools G6, 2 × Servers G3, 1 × Industrial robot G1, 1 × Hydraulics G4, 1 × Construction equipment G3 | 6 × Tools G6, 1 × Hydraulics G4 |
| 4 · Precision | Press G4 | 4 × Tools G6, 2 × Servers G3, 1 × Industrial robot G1, 1 × Hydraulics G4, 1 × Construction equipment G3 | Make locally |
| 4 · Precision | Process Column G3 | 1 × Tools G5, 16 × Piping G2 | Make locally |
| 4 · Precision | Rolling Mill G3 | 3 × Tools G5, 1 × Hydraulics G2, 1 × Construction equipment G2 | shared G2 kit |

## Alternatives tested

**Fewest different finds among the eight blocked building input families tested.** A five-grade plan also worked with one Construction Equipment G2, four Piping G2, three Hydraulic Equipment G4, nineteen Tool G6 and two Optics G4. It uses one servo at Beneficiation G1 and eight precision tools in place of ordinary machine tools. The extra early sorter is omitted. All 70 four-family combinations failed even when the highest grades were available in unlimited amounts. This comparison covers direct building inputs only. It does not rule out combinations involving other intermediates.

**If lithographic optics are too specialised for the ruins.** Replace the two optics with 102 Servers G3 (Rack server). Use 100 to generate Compute and two for Surface Treatment G4. Produce a robot using Compute and make optics locally at Surface Treatment. This works in the catalogue. The office ruins currently supply G1 servers, so the proposed find would be a major increase. Two optical assemblies preserve more of the electronics chain.

**If the goal is to build every grade immediately.** The earlier audit's 24 buildings with four additional types assumed unlimited quantities. Here, eight Tool G5 allow 21 of the 32 buildings by the machining stage. Sixteen Tool G5 cover all six G5 tool bills in the 32-building list. The separate Precision Casting Mould would cost another two.

## Simulation limits and implementation notes

- This analysis uses the headless runtime graph, including potential map salvage and the current temporary hosts. It checks grades, host alternatives, catalyst and installation requirements, equipment loans and Compute for automated hosts. Each proposed allocation is restricted to its listed use. No stock or recipes were changed.
- The graph tests whether a route exists. It does not simulate other input quantities, depletion, power throughput, travel, staffing, time or research. The Compute installation alone requires 100 servers. Making those at G3 takes 200 Integrated Electronics G3 if no higher grades are used. A full run should check that the finite mineral supply supports that volume.
- Factory section salvage currently loads goods at G1. The quickest implementation would use separate graded caches at the suggested sites. A full integration into the factory inventory would need grade handling for both workers and vehicles. A guaranteed cache should be accessible without a building that depends on its contents.
- Source files include [the catalogue export](../../tools/production_graph.gd), [the current dependency audit](../../tools/production_dependencies.py), [construction loans](../../scripts/construction.gd), [factory salvage](../../scripts/factory_salvage.gd) and [graded caches](../../scripts/site_access.gd).
