# Gas Reactors G1–G3 build-design review

Canonical design verdict: **ready for owner review / authorised construction** — BD-01 and BD-02 are fixed. Initial builder-source review identifies the implementation corrections below. This review does not certify future geometry, runtime results or installation readiness.

## Canonical re-review closure

| ID | Prior severity | Status | Verified correction |
|---|---|---|---|
| BD-01 | Major | Fixed | G1 knockout explicitly has gas inlet, gas outlet and separate drain. Only isolated hot/product-side exchanger drain joins liquid draw; cold/feed low-point connection is independently capped and never joins product. |
| BD-02 | Minor | Fixed | Refreshed roles/efficiency/accents state game abstraction, closed receiver and static/non-rated scope. Ladder assemblies remain black. All three refreshed packets equal canonical entries and source-file SHA checks pass. |

## Initial builder-source review

Evidence below is `tools/blender/gas_reactor_builder.py`, named function/object/route; the file is actively being corrected by the coordinator. These are source-coordinate findings, not measured rendered-mesh results.

| ID | Severity | Evidence | Correction / current status |
|---|---|---|---|
| BS-01 | Major | `access()`: rung plane uses z0+.18 or z1-.18; the previous deck's far rail remains at z0/z1. | Only .18m nominal depth exists behind the next climb plane on the starting deck. Reserve a usable approach depth (~.8m) behind each flight, recompute trimmed floors/thresholds/bridge ranges and verify actual open forward exits. Pending. |
| BS-02 | Major | G2 `ProductCoolerFin` rings atX2.40,Z1.75, axisY,Y2.95..3.45; actual product pipe at that location travels alongZ atY2.87. | Fins float off the pipe. Put them on a real aligned pipe segment or supported cooler housing with actual inlet/outlet. Pending. |
| BS-03 | Major | G3 `Recuperator_Fin` lies only on hot outlet; `Feed_Guarded` goes directly from filter to heater without a connected recuperator cold-side component. | Model a four-nozzle heat-exchange body with independent hot/cold paths, or equivalently explicit coaxial recuperator jacket and cold nozzles. Unconnected fins on a hot pipe do not implement feed-effluent heat recovery. Pending. |
| BS-04 | Major | G3 `GantryMount` ends .09m away from the shell on each side (left mount endsX-.54, shell beginsX-.45; right mount begins1.84, shell ends1.75). G1 `DavitPost` starts beside shell without a connecting bracket. | Add real supported radial mounting brackets/feet to the vessel/frame. Preserve head clear span and do not imply full basket extraction. Pending. |
| BS-05 | Major | G1 `KnockoutDrainValve` Y.85 and G3 `LiquidLetdown` Y.80 are inside their vessels; actual drain pipes startY.56/.55 and run atY.40. | Move valve bodies onto actual accessible drain segments, correctly oriented; keep G3 liquid control separate from gas export. Pending. |
| BS-06 | Major | G1 `Cold_HeaterToHead` approaches the exact hatch axis(.85,-.75) atY6.48, while `ClosedCatalystHatch` occupiesY6.41..6.59 with radius.22. | Put feed on a separate head nozzle clear of maintenance hatch and davit chain. Pending. |

Initial source conflicts already repaired during this pass: G1 feed no longer passes through its heater; G2 feed no longer passes through SteamWaterReceiver; G3 suction no longer passes through StartupReceiver; G3 loop circulator moved south out of foundation, and discharge now reaches the compressed header's Y.46 centreline. These closures are source-level only and still require full pipe/elbow/support mesh checks.

## CI-01–CI-06 propagation status

| Earlier finding | Status at design stage | Verified evidence |
|---|---|---|
| CI-01 product/regenerator cross-connection | Fixed in text | G2 Product train explicitly never tees to regenerator; Flue is regenerator→exhaust; local blower serves only regeneration air; both catalyst transfer slopes and separate X lanes are stated; no open exhaust stack. |
| CI-02 elevated concept ports | Fixed in contracts | Canonical JSON, candidate specs and packet endpoints agree exactly on all four ports plus G2 exhaust. Heat receiver explicitly uses1.1m fitting at1.05m. |
| CI-03 ladder exits and ground service | Corrected design; mesh check pending | All access components require alternating black flights, forward exits and appropriate deck/handhold heights. Coordinator’s implementation constraint trims decks behind incoming climb faces and starts later flights on the previous deck. Verify actual stage-to-stage walking route, ground stance and clear openings after construction. |
| CI-04 G1 exchanger bypass | Fixed in text; mesh check pending | Four identifiable exchanger nozzles; separate cold/feed and hot/product routes; explicit “No exchanger bypass.” The clarified three knockout connections and isolated hot-only drain remove the previous text ambiguity. |
| CI-05 G3 compressor and congested space | Corrected design; mesh check pending | Explicit two cylinders/crossheads, guard, motor, intercooler and separate loop circulation; compressor at(-1.4,1.45), separator at(2.45,.5), foundation2.6m at(.65,-.5); pipes go around foundation. |
| CI-06 black ladders | Fixed in text | All three access components require black ladder flights; yellow belongs to walkway/guard accents. |

## Other bounded checks

- G2 steam utility remains local: water receiver/pump/vaporizer→stripper; aqueous recovery/treatment returns locally, hydrocarbon liquid exports separately, makeup losses abstracted, no new material port.
- G3 converter→heat recovery→air/trim cooler→high-pressure separator is before letdown; recycle is dedicated final-stage/loop-circulator suction, never low-pressure makeup inlet; gas export/purge and liquid level-controlled draw are separate.
- G3 OD2.2m, bore1.88m, basket1.6m and radial annulus.14m are mutually consistent; parked head-service frame has2.5m span and11.6m limit. Full5.2m basket extraction is explicitly off-module.
- All candidates use static motion with empty moving groups; slot variants are expressly excluded. TL3/4/4,3×3 tiles and heights7.2/10.4/11.6m are retained.
- Candidate budgets are explicit prebuild allocations, not measured results. No triangle/surface/LOD/style/terrain/silhouette acceptance claim is made here.
- Actual port normals, complete fitting envelopes, pipe supports, separate circuits, stair/ladder standing boxes and ground/foundation clashes remain geometry-stage checks. A nominal free rectangle does not establish clearance until rails, elbows, nozzles and feet are included.

## Checks performed

Read the three selected modules in `docs/asset-workflow/batches/modules-2/briefs/process_column.json`, their scoped sections in `process_column.md`, `tools/candidates/gas_reactors.json`, all three `.asset-image/gas-reactors-2026-11-14/packets/*-build-packet.json`, and the earlier concept review. A read-only comparison confirmed each packet brief equals the current canonical module, its source-file SHA matches, candidate/canonical/packet ports agree exactly, and all candidates retain the stated static/TL/footprint/height scope. The builder source was subsequently read for actual route/access faults listed above. No builder execution, render, simulation or geometry test was run.

## Preserve

Keep the approved concept detail density and three distinct primary silhouettes.
Keep separate visible process circuits with purposeful valves, brackets and instrument routes.
Keep chemistry green, black access and restrained yellow; G3 red remains an accent.
Keep closed static rest poses and the original port contracts.
Keep mesh/render review separate from this design-stage closure.

## Source and rendered re-review: G1 v3 / G2 v2 / G3 v2

All six initial source findings BS-01–BS-06 are addressed in the subsequent builder: .8m next-flight approach offsets, G2 fins on the actual downcomer, real G3 four-nozzle recuperator, radial gantry/davit attachments, liquid valves on accessible low lines, and G1 feed offset from its hatch. Actual source/render corrections introduce or expose the following remaining checks; these supersede the earlier “Pending” labels.

| ID | Severity | Evidence | Required correction |
|---|---|---|---|
| BS-07 | Major | `access()` ground starts plus g1/g2 routes; G2 first planeZ1.40, Air_Discharge crossesX[-.975,-.375] atY.48/Z1.50; AnalogControl clips the approach's east edge. G1 first approachZ.8..1.6 nearX-.8 intersects exchanger end/flange extending toZ~1.465. | Clear complete ground standing and climbing volumes, not just rung planes. Reroute the air line, move the cabinet and remove the G1 exchanger overlap with the entry stance. |
| BS-08 | Major | G3 moved LoopCirculator_Foot occupiesX[-.43,-.07],Y[.425,.675],Z[1.60,2.00]; compressor grout endsX-.375. Discharge drops inside this solid foot. | Ground the circulator on its own support or extend the real base; provide a pipe corridor or leave the support envelope before dropping. |
| BS-09 | Major | Cold_RecuperatorToHeater leaves shell point(2.25,3,-1.32) alongX while its nozzle axis isZ. | Add a normal +Z nozzle stub before the elbow so piping does not leave the vessel tangentially or enter the flange sideways. |
| BS-10 | Major | G1 top WestConverterManway atX.01/Y6.35 lies above cylindrical course. Curved dome west skin there is approximatelyX.31, while flange ends nearX.06. | Add a real connecting neck to the dome or place the manway on the cylindrical course with reachable deck relation. |
| BS-11 | Minor | Front/reverse images: G2/G3 have notably smooth large courses and long unbroken pipe lengths; the G2 catalyst transfers/valves are largely hidden between vessels. | Improve purposeful route flange/valve/support readability and show a detail/review angle exposing both catalyst transfer paths. Preserve clean hierarchy; do not add arbitrary ornaments. |

Images actually inspected: `.asset-image/gas-reactors-2026-11-14/renders/g1-v3/gas_reactor_g1-{front,reverse}.png`, `g2-v2/gas_reactor_g2-{front,reverse}.png`, `g3-v2/gas_reactor_g3-{front,reverse}.png`. The major silhouettes, low boundary fittings, black access and two G3 compressor stages are visibly retained. This is not final appearance closure while BS-07–10 remain.

Prepared `.asset-image/batches/modules-1/gas_reactor/reviewer-scratch/access_audit.py` for existing saved-source near-mesh starting-stance/top-exit obstruction checks. One attempt to run against G1 v3 exited139 during Blender startup before loading the file or executing the audit. No mesh-check success/failure is claimed from that crash; use a working Blender environment for the saved-source audit.

## Subsequent source closure and bounded audit evidence

Re-read source for staged G1 v5/G2 v4/G3 v4. BS-07–10 are corrected at their reported locations: G1 exchanger moves toZ2.17, deck levels2.2/4.1/6.05 and head feed runs north of the top walkway; G2 air routes around the ladder bay and cabinet moves east; G3 circulator receives a grounded pad and a separate discharge route; recuperator outlet gets a normal stub; G1 upper manway gets a dome neck. Detail passes now add real flange pairs, shell fasteners, instrument assemblies and supports; G2 catalyst lines move to separate visible east lanes. Appearance closure awaits corresponding renders.

Read actual coordinator-generated `access-audit.json` in `builds/g1-v5`, `g2-v3`, and `g3-v3`: all six starting-stance/top-exit tests pass in each saved source. This supersedes the earlier startup-crash limitation for those versions only; it is not a full navigation or pipe-support certification.

Latest source still has two specific G3 issues identified to the coordinator:

- **Major — circulator envelope:** `Loop_Recycle` rises atX-.25/Z1.96 through the newly grounded pad/foot, and `Feed_Compressed` drops atX-.30/Z1.78 through the circulator case/foot. Move both verticals outside the complete case/support volume, then connect through normal exposed nozzles.
- **Critical — stage2 bypass:** `Compression_Interstage` ends(-.72,1.05,1.78), while `Feed_Compressed` starts(-.72,1.11,1.78) on the same nozzle axis; tube envelopes overlap, joining intake/discharge around stage2. Provide separate gas inlet/outlet nozzles. Stage1 `Feed_Suction` currently enters the piston-rod/crosshead axis at(-1.45,.88,1.62); give it a separate gas inlet as part of the same correction.

Primary-reactor X-width can be a consistent ladder hero metric if the same pressure-body/closure/cladding inclusion rule is applied to all three grades and propagated to canonical brief, candidate and packet together. G2's regenerator should be explicitly auxiliary, not selectively removed without documenting the primary-reactor definition. This metric does not replace total silhouette/height review or justify selective geometry counting. Accent metrics should count real distinct instrument/actuator assemblies, not renamed fragments.

## Final source closure before G1 v6 / G2 v5 / G3 v6 renders

Both final G3 findings are **fixed in source**. Stage1 suction now enters a radial side nozzle at(-1.68,.88,1.78), clear of the mechanical rod entry. Interstage enters stage2 at its top(-.72,1.05,1.78); stage2 discharge leaves its distinct front head(-.72,.88,1.94), forward then upward. Compressed-feed drop isX.30, clear of the circulator; recycle rises atZ2.20 beyond the pad then approaches horizontally atY.85. Circulator discharge connects to the feed tee(.30,.46,2.40) without traversing its foot.

Rechecked all3 refreshed canonical entries, packet equality/source hashes and candidate hero/accent declarations. The primary-vessel X-width rule is consistently documented, G2 primary/auxiliary green courses have distinct prefixes, and accent selectors identify actual instrument/guard/actuator assemblies. **Zero remaining critical or major findings in this bounded source re-review.** Final render review remains pending for these corresponding versions; no Godot promotion or installation acceptance is inferred.
