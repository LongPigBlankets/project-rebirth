# Gas Reactor G1–G3 independent concept-image review

Verdict: **revise the geometry interpretation before Blender construction**. The three existing images are suitable for owner **style and silhouette review with the corrections below**; no additional image generation is recommended. This does not authorise modelling or installation.

Open concept-to-build findings: **1 critical, 4 major, 1 minor**. A critical finding describes geometry that must not be copied literally, not a verified operating plant or an installed asset.

Image directory: `.asset-image/gas-reactors-2026-11-14/concepts/`.

## Findings

| ID | Severity | Lens | Visible evidence and uncertainty | Required Blender correction |
|---|---|---|---|---|
| CI-01 | Critical | Circuit separation | `gas_reactor_g2-v1.png`, upper centre/right: the tall reactor’s head gooseneck/downcomer visibly branches sideways into the short regenerator’s crown. Read literally, this joins product gas and regeneration gas. Far-right capped upright duct also reads as an atmospheric stack; its complete lower routing is hidden. | Build reactor product → independent east downcomer → cooler/knockout → product port. Build regenerator head → separate flue → north-east exhaust port at3.2m, without a tee into product. Blower discharge goes only to regenerator air plenum. Keep any intake visibly connected only to blower suction; do not copy the apparent open exhaust stack. Model the two downhill catalyst transfers separately in their reserved lanes; only one clear diagonal transfer is legible in this view, so the second must be verified in reverse renders rather than assumed absent. |
| CI-02 | Major | Game interface | All three images: orange heat throat is lifted with the heater; especially G2 at the first elevated deck and G3 beside the lower deck. G1/G3 right-facing gas flanges are also substantially elevated above the slab rather than shown as low edge connections. Exact heights cannot be measured from these perspective images. | Use the unchanged port markers and actual fitting volumes as authoritative: feed north .45m, heat west1.05m with1.1m aperture, product east .45m, liquid south .65m, plus G2 exhaust north-east3.2m. Route visible drops/rises from machinery to these connectors. Do not reproduce elevated concept flanges as boundary ports or end the liquid line vertically into the slab. |
| CI-03 | Major | Human access | G1 central ladder passes successive small decks; rails/gates appear across the climb or exit at the low and middle landings. G2 presents a nearly continuous cage through several railed decks rather than unambiguously staged forward exits. G3 upper ladder opens toward a rail; lower access is obscured behind heater/compressor/pipework. Hidden routes are not proved blocked by this single view. | Construct each flight with a grounded start, aligned climb face, open forward landing and continuous walkable route. Stop rails at exits; use actual clear openings, not closed decorative gates. Reserve the specified ground approach and control standing boxes before adding pipes. Verify front/reverse and actual mesh clearance, especially G3 northwest ladder access and south compressor/cabinet service space. Preserve .525/.265m walkway rails and1.05m ladder handholds from the reviewed prompt, rather than estimating them from image proportions. |
| CI-04 | Major | G1 heat-recovery topology | `gas_reactor_g1-v1.png`, lower vessel/base: a large branch appears to pass directly from converter base into the knockout crown, while the horizontal exchanger separately enters the same pot low on its side. This makes a bypass of heat recovery appear likely, but the occluded rear exchanger connections cannot be traced conclusively. | Make the hot path explicitly vessel base → exchanger hot-side inlet/outlet → knockout. Keep the cold path feed → exchanger cold side → heater → head completely separate. Show four distinguishable exchanger nozzles and supported routes; remove the apparent direct base-to-knockout bypass unless a real, separately valved bypass is deliberately specified. No such bypass is required here. |
| CI-05 | Major | G3 mechanism / equipment space | `gas_reactor_g3-v1.png`, front foreground: the compressor resembles one rounded rotary casing with a motor; two reciprocating stages and crosshead housings are not legible. The dense pipes above/beside it and cabinet close to the left edge leave service clearance unproven. The main raised foundation is largely hidden. | Model the specified two-stage reciprocating package with identifiable cylinders/crosshead housings, guarded drive and intercooler, while preserving the dedicated loop-circulation connection. Keep the reviewed foundation and equipment coordinates; validate actual cabinet stance, compressor access, separator appendages, cooler feet and low port pipes. Do not add detail by filling every remaining gap. |
| CI-06 | Minor | Owner material convention | `gas_reactor_g3-v1.png`, left staged ladder: rungs/rails carry prominent yellow lengths although the brief requests black ladders. All images use more yellow on some vertical posts than the restrained rail-cap treatment. | Keep complete ladder assemblies black; reserve yellow for walkway caps/toe accents and purposeful guards. Maintain the existing chemistry-green and metal palette. |

## Hidden or uncertain items: resolve in geometry, not another paid concept

- G2 local steam receiver/pump/vaporizer and aqueous recovery are not fully traceable from the image. The small upper-left utility vessel is not evidence that the complete circuit exists. Implement the reviewed local utility, separate water/hydrocarbon draws and abstracted maintenance makeup; do not invent an external steam port.
- G3 image cannot prove cooler → separator → independent recycle/purge/liquid letdown order, nor the enclosed trim-cooling unit. Use the reviewed circuit order and reverse-side/mesh checks. No claim that air alone condenses every recipe.
- Closed shells hide catalyst, annulus and exchanger internals intentionally. No transparent shells or external decorative coils are needed to prove them.
- Footprint, shell diameters, height limits, foundation contact, stage clearances, port docking volumes and terrain/silhouette metrics remain unmeasured until actual Blender/Godot assets exist.
- G3 parked head-service frame remains appropriate; no image demonstrates or authorises full basket extraction. Keep the off-module maintenance limitation.

## Prior design review status

GR-01 closed G1 hatch/davit is visually retained. GR-02 blower/ladder separation reads better but is not measurable here. GR-03 standpipe separation is not established by the concept and remains a build check. GR-04 foundation/ground-service clearance is hidden and remains a build check. GR-05 wider forged G3, broad head frame and absence of external spiral are visibly retained; bore/basket sizes remain hidden. GR-06 cooling/separation order and GR-07 local steam circuit are not visually traceable and must follow the corrected prompts. GR-08 parked lifting frame remains compatible, but recycle routing is hidden. The corrected **written** design review remains closed; the images do not supersede its engineering constraints.

## Checks actually performed

Inspected all three full-resolution concept images, re-read their corresponding `gas_reactor_g1-brief.txt`, `gas_reactor_g2-brief.txt`, `gas_reactor_g3-brief.txt`, and the final `docs/asset-workflow/reviews/gas-reactors-2026-11-14/design-review.md`. Traced visible branches, compared access and equipment shapes against those prompts, and explicitly separated visible deviations from obscured routes. No geometry, builds, simulations, new generation or measured clearance tests were performed.

## Preserve

G1’s riveted elevated converter, refractory receiver, brass instruments and low exchanger establish TL3 clearly.
G2’s unequal clad towers, catalyst-transfer mass, blower and analog cabinet are a strong TL4 progression.
G3’s wider forged shell, dark-red stud collar, parked head frame and dense compressor/cooling package read distinctly.
All three have strong detail density, bolted connections, grounded steelwork and coherent chemistry-green identity.
Use these images for appearance direction while implementing the reviewed circuits and interfaces accurately.
