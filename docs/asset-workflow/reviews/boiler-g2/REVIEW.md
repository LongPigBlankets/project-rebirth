> Latest result: [horizontal asset build v7 completed and validated](ASSET.md), ready for owner model review. Earlier concept/revision notes below are retained as history.

# Boiler G2 — preparation review

- Reviewer: Codex, self-review; not independent.
- Files: BRIEF.md and ENGINEERING.md against the modules-2 Boiler G2 brief and current Boiler G1 contract.
- Findings: corrected conflicting shell dimensions; proposed feasible access arrangement; separated jet and immersed mechanisms; retained three fluid ports and eight-unit steam buffer; selected updated material roles.
- Engineering evidence: linked manufacturer sources. No pressure-system compliance claim.
- Concept rendered: `.asset-image/boiler-g2/concept-v1.png`, 1536×1024. Blender source, model geometry, access/rotation checks, triangle/surface totals and texture memory are not yet available or verified.
- Paid request: owner approved one low-quality 1536×1024 concept and G1 convention continuity, then explicitly approved sending the brief, style guide and G1 image to api.openai.com after automatic review requested that consent. One request completed successfully. No additional requests or retries were made. Prompt, reference hash, settings and usage are preserved in `.asset-image/boiler-g2/concept-v1.png.json`.
- G1 convention check: passed against catalogue and Blender builder marker definitions; footprint, workers, fluid port classes/directions/coordinates, steam buffer and operator face recorded in g1-conventions-check.json. Generated geometry is not yet available.
- Decision: concept awaiting owner review of the overall visual direction. The corrections below remain mandatory for modelling; image approval does not certify dimensions or port placement. No Blender build or installation approval implied.


## Concept v1 visual review

Positive continuity with G1: grounded rectangular slab, distinct supported piping, round white-faced gauges, readable metal joints and separate water circuitry. G2 is visibly differentiated by the vertical insulated shell, restrained red cladding, electrical cabinet, pump and upper access.

Corrections to carry into Blender after owner approval:

1. Neither the raised west steam outlet nor both low water interfaces is unambiguously depicted at the required edge locations. Author the exact G1 marker coordinates from g1-conventions-check.json; image geometry does not override them.
2. The platform appears too low to service the crown actuator, and the ladder/landing opening is unclear. Use the proposed 4.2 m service level and validate reach and guarded access within the footprint.
3. Bushings and terminal hardware appear exposed at the crown. Enclose electrical terminations and ensure a supported cable route, retaining the electrode-head silhouette.
4. The upper right exchanger is shown higher than the proposed north-side low calorifier; restore its planned location and complete its internal water supply, condensate return and maintenance clearance.
5. Do not model the inset G1 reference. The generator added a reference inset despite the single-object instruction; it is presentation only.
6. Check separate relief routing and structural support rather than copying ambiguous joints. The concept has no active plume, which is appropriate for normal operation.

No new image call is needed for these explicit modelling corrections. The image establishes appearance; the checked brief and geometry tests govern scale and connections.


## Owner horizontal revision — v2

The owner rejected the upright main tank and requested it sideways. REVISION-v2.md and ENGINEERING-v2.md supersede the vertical layout with a horizontal, east–west electric immersion-heater vessel on saddles, preserving G1's fluid contract and G2's updated materials. The original concept and records are retained.

The low-quality 1536×1024 edit dry run passed. Automatic approval review blocked execution before process creation, requiring explicit approval for the additional paid request and upload of the prior concept, G1 reference, revision instructions and style guide to api.openai.com. No v2 API request ran. No retry or workaround attempted.


## Horizontal concept generated

The owner subsequently authorized generation of the sideways revision. One low-quality 1536×1024 edit completed successfully, producing `.asset-image/boiler-g2/concept-v2-horizontal.png` and its request record. No extra iterations ran.

Visual self-review: the main vessel is horizontal on two saddle supports, with a round west operator face, raised supported steam header, modern insulation/enamel, enclosed electrical connections and a side cabinet. The tall electrode tower, platform and G1 inset are gone. These satisfy the requested silhouette change.

Required modelling corrections: the generated roof outlet resembles a combustion chimney; replace it with the specified slim, independently routed safety-relief pipe. The small exchanger appears on the near side and the low fluid fittings are ambiguous; enforce the checked north/south G1 coordinates and actual connected circuits. Check cabinet/pump maintenance access, bound the header at the footprint edge, and measure all supports and clearances. Concept imagery is not evidence of exact geometry.

Status: horizontal concept ready for owner review; no Blender source or installation yet. REVISION-v2.md governs the design, with these corrections.
