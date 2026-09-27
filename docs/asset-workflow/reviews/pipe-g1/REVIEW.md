# Pipe material ladder and G2 routing review

Status: candidate for owner review. The former G1 iron label was incorrect and is superseded: the routing kit is now G2 copper with iron fittings and supports. G1 remains a bounded lead-lined clay sample; its complete fitting kit is not yet built. Built directly following the owner's 2026-09-27 request, using the existing shared industrial finishes. No image API requests. Author self-review, not independent review.

## Delivered

- Straight, corner, tee, cross and the mechanical-transmission-style branching scenario; a separate unconnected crossing.
- 0.5 m, 1 m and 2 m straight components; risers terminating at each 1–5 m tier; five reusable support heights; a curved saddle, external riser ties, valve, end cap and exact 1.05→1.25 m offset.
- Continuous circular elbows; Boolean-unioned and bored tee/cross bodies. Flanges contain real openings. Pipe wall OD 180 mm, bore 148 mm, usual bend centreline radius 400 mm. These are provisional game dimensions.
- Individually spaced six-pipe connector bank. Its rack braces are on the outside faces, clear of the middle lower pipe.
- 48 data-driven contents indicators, including every current catalogue liquid and gas. Single liquid bands, paired gas bands. Gases/chemical colours are visual identifiers, not service-compatibility declarations; steam simulation remains deferred.
- Markings enlarged by 50%: 27 cm liquid bands; gas pairs use 9 cm stripes and a 9 cm gap. Repeat spacing remains 1 m.
- A 5 m clear-width crossing with end towers only. The truss underside is 4.5 m above ground; pipe centreline is 5 m. Overall width is 6 m. Vehicle clearance must be checked against these dimensions.
- G1 uneven brown clay shell (nominal 90–79 mm radius) with continuous lead lining (79–74 mm radius) and clay sockets for gravity drainage. Contents use 27 cm woven cloth wraps with tied compact knots and tucked ends, separate from the shell; no painted bands. Baked clay grain and cloth weave are embedded in the GLB. Runtime recolouring affects the cloth only; G2 copper bodies with iron backing flanges and supports, plus a brazed copper socket study. G3 machined necks and regular welds; G4+ / TL4–5 chamfered satin flanges, gasket lands and washers, and exactly three black ribs per section at quarter arc-length spacing. Higher-tech coupons establish reusable joint styles, not complete higher-grade ladders.
- Procedural underground tubes preserve route depth and use rounded bends. Grey surfaces emit light and have a subtle halo; separate contents surfaces do not emit, and halo geometry stops at each painted band.
- Shared forged iron, working steel, satin steel and fine-concrete helpers, with the explicit `pipes` family allowance. Colour changes affect the contents surface only.
- 41 GLBs, three LODs per component, one editable Blender file with separate scenes, source/texture/artifact hashes, 75 Godot captures and Blender comparisons.

## Grade authority

The owner clarified the module visual ladder on 2026-09-27. `docs/design/buildings-and-modules.md` now records it. The old black-iron G1 statement in the linear-asset roadmap is superseded. `docs/design/goods-recipes-catalogue.md` and `data/catalog/grades.json` separately define production-good Piping grades: G1 clay/lead, G2 steel/thermoplastic, G3 copper, G4 high-temperature alloy. Recipe grades are unchanged. Do not infer a module grade or fluid compatibility from those input-good numbers.

## Validation and repairs

64,476 checks probe the **exported** near-LOD fluid paths, fitting envelopes, rotations, tier ground contact and LOD counts. 1793 Godot checks cover catalogue indicator completeness, phase patterns, all-LOD assignment, independent instances and invalid-content rejection. All pass.

Fixed a real lower-bank pipe/brace collision by relocating bracing outside the bundle. Enlarged the valve flange and bolt circle to clear its larger housing. Added lateral clamps to the 5 m riser. Limited axial subdivisions to band boundaries. External weld detail increases mesh cost; per-asset LOD triangles are recorded in the build manifest. Actual scene surface/draw counts are in capture-metrics.json; these are isolated render measurements, not a whole-game FPS claim.

All height labels refer to the pipe centreline, so the standard flange envelope reaches height + 0.145 m. Ground runs use a 0.65 m centreline. The separated crossing has 0.17 m wall clearance; bank flanges have 0.31 m clearance horizontally and vertically. Colour alone cannot distinguish all 48 contents reliably, so the review names every fluid and the visual contract retains its goods ID.

Surface and underground contents rings have a triangular point on top in the authored flow direction. Review routes have assigned flow; live reversal and no-flow states remain hydraulic integration work. G1 cloth uses the same pointed silhouette.

## Remaining integration work

Game placement, underground excavation/reveal controls, finite source withdrawal, pump head and losses, sharing flow between branches, storage, fluid compatibility and save/load remain separate work. These visuals do not deliver water uphill. The valve is a static open-state representation; it does not claim an actuated gate or a working animation. Exact adapters to smaller individual liquid/gas port diameters remain necessary before connecting those buildings; the built upper-row offset preserves height, not a different bore standard. No replacement is promoted into the live catalogue.

The audit is not all-pairs collision proof or structural certification. Visual reviews include both directions for the tee, riser and bank. Curves, support contacts, bores, flange mating and handwheel access were inspected. Intended overlaps include welded flange collars and structural joints; pipes remain clear inside.

## Review package

[Interactive review](http://127.0.0.1:8734/pipes-g1/) includes the isometric rows, contents selector, raw GLBs and editable Blender source.
