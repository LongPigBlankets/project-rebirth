# Water gameplay: current delivery and remaining work

Updated 2026-09-26. The selected first pass covers live water queries, dams, direct dam-mounted G2/G3 power, extraction and a first pollution field. The owner has queued general pipe modules immediately after the current river pass, starting with water pipe G1; see the [production sequence](../asset-workflow/PRODUCTION-SEQUENCE.md). The simulation is still bounded to the existing river corridor.

## Implemented in this pass

| Area | Behaviour now available |
| --- | --- |
| Froth | White surface froth is independent of sediment colour; wheel spray is restored at the simulated water height. Natural sediment remains subtle above 150 mg/L. |
| Live flow | Power eligibility reads current simulated flow every power tick, including isolated simulated basins. An unchanged shoreline no longer keeps an old current cached. Dynamic wheel power is based on current speed and wetted sweep, with a 10 kW equipment cap. Legacy fixed rivers keep their former recipe behaviour. |
| Flow calibration | The old level-equalisation rate cap is replaced by local face acceleration with semi-implicit Manning friction, CFL substeps and conservative donor limits. Six analytic steady-discharge cases cover two spacings and three timesteps. This is not a full momentum solver or a calibrated dam-break model. |
| Dams | Costed placement, grade upgrades, explicit crest changes, repair and removal through the River water panel. G1 timber: 1–2 m; G2 brick/metal: 1–5 m; G3 concrete/metal: 1–10 m. Mixed 1 m/2 m segments occupy independent halves of 2 m hydraulic faces. Pillars follow segment joins. Dry abutments and overlap are checked; low banks can still bypass. |
| Direct turbines | Existing G2 and Kaplan G3 assets are installed. Their west inlets mount on complete dam faces. Built-in intake collars and tailwater downspouts connect the model to its simulated openings; these are not placeable pipe modules. Water, sediment and pollution pass through the turbine to its physical discharge cell. Surface flow and all turbines compete for the same donor volume. |
| Power and upgrades | Output uses `9.81 × delivered m³/s × head × efficiency` kW. Head uses upstream surface minus the higher of tailwater and outlet elevation. Provisional G2/G3 flow caps are 2/3 m³/s and efficiencies .72/.84, including internal losses. Dry intake, reverse head, paused/unfinished/disabled machinery and missing dam connections prevent operation. G2→G3 retains the saved connection heights, bed datum, footprint, shaft, phase and water; it increases capacity/efficiency without increasing site prerequisites. |
| Pump and drinking | The existing pump selects automatic, river or groundwater extraction. Catalogue water is litres: 4 L removes .004 m³. River withdrawal removes the matching sediment/pollutant fraction and is budgeted. A drink removes 2 L. Untreated sources above the pollution cutoff are refused; clean alternatives may be chosen. Pump output is still hauled to storage. |
| Groundwater | Pumps in the same 20×20 m parcel share a finite 100 m³ reserve. Depletion persists across saves and cannot be reset by moving/rebuilding a pump in that parcel. This is a first finite aquifer budget, not geological simulation; recharge/infiltration remains future work. |
| Pollution | A separate generic industrial pollutant mass is advected with the same limited water transfers, exported at outlets/withdrawals and preserved when ground dries. Surface-water recipe emissions and deferred local emissions feed it. Pollution drives the distinct pollution tint; natural sediment cannot trigger it. This first pass uses one pollutant class, not separate chemical species. Existing recipes do not yet declare surface-water emissions, so producer-specific effluent quantities still need authoring; the receiver is wired and tested. |
| Persistence | Water v3 stores face discharges, dam records and withdrawals; quality v3 stores pollution and accounted external effluent concentrations. Older water/quality records still load. Settlement saves also retain groundwater depletion. Invalid mass budgets, dam spans and connection values are rejected. |

## Controls and contracts

Open **River water** from the game toolbar. The Water tab sets the start cell used for a dam and retains the existing test bank-edit controls. In Dams, choose span direction, grade, crest and comma-separated segment widths. For an 8 m river, `2,2,2,2` or `1,1,2,2,2` cover the same width. Start on the last upstream row of wet cells for a north/south river; choose “Across X”. The span must end at a dry bank. Material costs appear before placement. These are immediate costed structural commands; a separate labour/construction-job schedule is not yet implemented for dams.

In Machinery, use the selected building ID to choose a pump source, load/edit turbine intake and outlet elevations, or upgrade G2 to G3. Heights change in 0.5 m steps; only `output < input` can be saved. The bed datum and crest stay fixed. Inlet submergence, dam crest and outlet burial checks remain separate from grade limits. A dam of a supported height does not automatically make every inlet setting a valid site. The downstream discharge cell stays reserved against later building placement.

A grade upgrade preserves the dam crest and retained water. Raising/lowering a crest is an explicit action. Removing a dam opens its faces without deleting reservoir water. Panels share a reserved structural envelope across grades; the current structural art is a functional first pass, not the final dam asset ladder.

Water runs on physical seconds with the game speed/pause factor. The calendar runs 600× faster. Goods remain actual litres, and the power ledger now integrates kW over physical seconds rather than multiplying hydraulic energy by the calendar factor. Legacy water outside the simulated region remains an explicit external source, with withdrawals recorded separately.

## Evidence

`water_gameplay_test.gd` covers analytic discharge, mixed dam joins, cost/overlap rejection, grade/crest preservation, direct outlet volume/energy, shared donor limits, stopped machines, live-flow membership, upgrades, invalid height edits, river/groundwater extraction, polluted drinking rejection, pollution transport, save/load and circular 3D outlet cross-sections. Existing water, sediment, game, schema, power and hydro-connection suites are also run; exact counts and source hashes live in `validation.json`.

The review includes actual game renders of the wheel, a constructed dam with G2, its in-place G3 replacement, and game controls. The dam capture uses an authored test reservoir with suitable banks; it does not claim the default shallow river can retain every crest. The G2 case delivers approximately 2 m³/s at 2.1 m head, about 30 kW. The capture and scenario tests keep water-balance error near floating-point roundoff.

## Next work

1. **G1–G3/4 pipe modules:** routed supply/return, pressure and head losses, valves, capacity sharing, source-to-storage connections, construction costs and animation. Reuse the conservative delivery/withdrawal interfaces rather than inventing water in the pipe network.
2. **Water quality depth:** separate pollution species/colours, treatment modules, contaminated stored-water handling and exposure/health effects. The current untreated-water cutoff of 1 mg/L is a gameplay setting, not a real health standard. Add rotor-to-bed clearance and bed-specific erodibility; high river level alone is not bottom contact.
3. **Flood gameplay:** building/stock inundation, bridge clearance, stranded settlers, costed terrain jobs and structural failure/damage integration. Wet-cell path blocking alone does not complete these behaviours.
4. **World and weather:** the western 3° reach, connected branching rivers and rainfall lakes in the playable map; catchment boundaries; groundwater recharge; a long-term lake water budget; legacy migration and the ordinary-river 10 m overflow policy. Mountain Dam remains a separate draft up to 80 m.
5. **Polish and scale:** smooth shores, terrain-aligned vegetation, dam/turbine civil works and clash review, fewer mesh/navigation rebuilds, long-run and whole-game profiling. The new solver matches steady Manning targets but still needs broader transient reference validation. Repair the two pre-existing failing test fixtures before claiming the whole repository suite passes.

## Water appearance update

The shared game renderer now uses irregular reconstructed banks, depth-dependent transmission, scene reflection probes and current-dependent small waves. Dam faces and building footings stay fixed. The standalone appearance study demonstrates physical boulder/branch-jam routing and accounted imaginary effluent sources. See [APPEARANCE.md](APPEARANCE.md) for scope, limitations and verification.
