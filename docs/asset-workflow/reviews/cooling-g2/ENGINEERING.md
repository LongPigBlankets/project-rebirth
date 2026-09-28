# Cooling G2 — TL4 controlled quench cell

The candidate preserves G1's 6×6m site and north/south product docks at 0.8m. It adds separate west coolant supply and return at 0.65m. Product neighbours remain compatible, but this is not a free in-place upgrade: the brief's recessed tanks require excavation to approximately 0.65m, a prepared foundation and 5.6m clear headroom. Terrain excavation and upgrade validation are not implemented here.

Oil and aqueous-polymer quenchants have independent tanks, pumps and plate packs. Only service water is common; no pipe mixes the media. A drip collection pot receives drained liquid separately. The original brief incorrectly returned service water through an inlet and branched oil into the polymer bath; this candidate corrects those contracts.

Three individually pivoted oil agitators occupy a narrow west service bridge, leaving a clear basket well. The polymer drive has its own rim-supported bracket. Side extraction stays below the lifting field. Two runways, a bridge, a cross-travel crab, variable-length rope falls and an independent hook block provide three-axis handling. Basket and load remain full-size; only ropes change length. The hot and cooled render meshes switch while submerged, an illustrative thermal cue rather than simulated heat treatment. The demonstrated route is charge → oil bath → drip rack top → outlet. The basket rests at the outlet at the end; no shrinking or invented transport integration.

The polymer bath is alternate-process provision. Its agitation is visible geometry with a separate axis; selecting a polymer recipe, basket washing between incompatible media, residence time, ventilation flow, vapour, fluid motion and oil/fire safeguards need later gameplay/process work. The rack's lower shelves are manually accessible staging space; the hoist places on the open upper shelf. No throughput or universal hardening claim is made. This asset is neither a certified quench installation nor a containment-capacity calculation.

Materials: FineConcrete foundations/kerbs, restrained metallurgy-blue CleanEnamel on oil tank and upper stack, SatinSteel wet hardware and polymer lining, WorkingSteel contact rollers, PolishedMetal shaft/guide surfaces, DarkAlloy gantry, SheetGrey instrument cabinet/hoods, yellow guards and black cables. Two labelled nonmetallic free-surface materials identify the separate baths. Existing shared texture sets are reused.

## References and design inference

[L&L's QT quench tank](https://llfurnace.com/series/qt/) describes agitated tanks and quenchant/material considerations. Its [custom oil-quench installation](https://llfurnace.com/blog/customized-quench-tank-for-oil-quenching-of-multiple-metal-stamping-tools/) includes oil agitation and an oil-to-water heat exchanger. [Ipsen's SuperQuench discussion](https://ipsenglobal.com/knowledge-center/ipsen-superquench-higher-quenching-performance-more-flexibility/) distinguishes load heat capacity and quench performance. These support the component functions; this compact twin-bath layout, dimensions and game animation are design inferences, not a manufacturer's installation drawing.

## Review scope

All three LODs, actual pose-contract animation, scoped triangle clearances, strict material/coverage and footprint budgets, plus measured game draw cost. Fitted bearing contact, basket/rack/roller contact and immersion through a liquid surface are deliberate exclusions. No continuous/all-pairs collision proof or independent review. Candidate only; G1 is unchanged and no production recipes or new utility accounting are installed.

## Validation runtime

The imported-model checker now caches exact mesh/transform bounds results within a single candidate check. Pose sampling changes transforms and visibility, not vertices or allowance rules. All 375 phases, five states and mesh assertions remain. On the same v4 artifact, the original and cached validators both reported 67,864 checks with zero failures; a temporary basket pose 10m outside the site was correctly rejected (3,210 failed assertions). Final v5 is checked again with the same thresholds.

## Rack wash revision

The rack now performs a post-quench spray wash rather than an unexplained handling pause. Six side nozzles spray inward/down onto the seated casting during phases 0.65–0.76, then shut off for draining before the hoist lifts at 0.79. Three low splash shields and a tray keep runoff on the rack. A separate pump and manually filled sump recirculate the wash liquid; neither the quench baths nor the clean service-water return receives it. No overhead manifold obstructs loading.

[AFC-Holcroft’s post-quench washer](https://www.afc-holcroft.com/systems-and-components/universal-batch-spray-dunk-washer-ubw-) supports washing residual quench oil after heat treatment. This open rack is a compact game interpretation, not that enclosed machine. Cleaning chemistry, wash temperature, oil separation and waste servicing are not simulated.

The twenty-second review cycle includes a 2.2-second spray. Water fans reuse the G1 progress-driven shader, with UVs preserved separately from material finishing. Spray is off in idle, blocked, disabled and construction states. The dedicated test checks timing, seated basket position, all-LOD shader assignment and deterministic droplet phase.

The new spray hardware exposed collisions in the previous 2.10m basket transfer height. Loaded travel now raises the basket bottom to 2.38m, clearing the manifolds before descending vertically onto the rack. The hook and rope lengths follow the same lift contract; the site and 5.6m headroom are unchanged.
