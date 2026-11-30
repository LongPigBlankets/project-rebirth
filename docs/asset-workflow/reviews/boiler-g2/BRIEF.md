> Historical upright brief. See [horizontal revision](REVISION-v2.md) and [completed asset](ASSET.md) for the current owner-approved direction and built result.

# Boiler G2 — electric electrode boiler, concept v1

Prepared 2026-11-03. Owner selected this module next. This is a proposed correction of the modules-2 brief, not an approved model or installation.

- **Purpose:** TL4 power-industry sidegrade consuming electricity and water to supply steam and hot water. Retain the Boiler G1 3×2 tile footprint and three fluid connection positions. No fuel inlet. Recipe balance, upgrade migration and research implementation remain separate from this visual proposal.
- **Mechanism:** jet-type electrode boiler, using the ACME CEJS circulation and motorized control-sleeve principle. The electrical current heats conductive water inside the pressure vessel. See ENGINEERING.md for primary sources and the distinction from PARAT's immersed-electrode design.
- **Bounds:** 6 m east–west × 4 m north–south, maximum 6.6 m. Ground-centred pivot; Godot X east, Y up, Z south. Foundation 5.6×3.6×0.35 m. All supports, cable trunks, access and equipment stay inside these bounds.
- **Hero:** central vertical vessel, 2.4 m finished outer diameter; 2.8 m straight barrel plus two 0.6 m-deep ellipsoidal heads. Total shell envelope 4.0 m, from Y=1.0 to 5.0 m. Skirt from slab to bottom head. Upper enclosure/dome reaches 5.6 m, actuator to 5.9 m. Rounded surfaces, credible seams and flanged joints; no faceted cylinder silhouette.
- **Human scale:** retain two-worker planning assumption from G1. West/south-west operating gauges at about 1.4–1.6 m, preserving G1’s west operator face; south maintenance manway at 1.6 m; valve reach rod ends at 1.4 m. Proposed east service platform at 4.2 m with a north-east fixed access ladder and gated landing; electrical isolation before servicing. Reserve a clear ground-level passage beside the cabinet. Final clearances require geometry checks.

## Fixed fluid contract

Positions below are Godot metres relative to footprint centre. Model runs stop at the candidate kit's port backs; use its standard fittings and class bands.

| Port | Tile | Direction | Class | X, Y, Z | Notes |
|---|---|---|---|---|---|
| water_in | [2,1] | south | liquid | 2, 1.05, 2 | Feed, strainer, check valve and regulator |
| steam_out | [0,0] | west | steam | -3, 3.08, -1 | Preserve storage_capacity 8 |
| hot_water_out | [1,0] | north | hot_water | 0, 1.05, -2 | Separate water side of calorifier |

Retain the proposed water/ultrapure_water compatibility; depict internal conductivity monitoring/conditioning. Do not turn this visual pass into a mandatory filter upgrade. Electricity follows the game's existing power abstraction; no invented external electricity port.

## Visible assemblies

1. Concrete slab, skirt with inspection openings, shallow south drain channel and supported south-east blowdown pot. Keep the water connection approach clear.
2. Insulated vertical shell, south bolted manway, sheet cladding seams and restrained banding.
3. Enclosed electrode head with three insulated entries, grounded cable enclosure, motorized sleeve actuator and visible position indicator. No exposed live contacts.
4. Supported circulation pump on the east side, lower-shell suction, valves and a connected riser. Internal jets are not visible through the opaque pressure shell.
5. South-east feed assembly, conductivity instrument and accessible shutoff/regulator.
6. West-side horizontal separator drum, about 0.9 m diameter × 2 m long, on structural saddles beside the shell. Lagged steam line drops to the exact west fitting, with expansion allowance, low-point drip leg and trap.
7. Two plain metal safety-valve bodies with small red easing levers; a separately supported slim relief-discharge pipe rises at the north-west to 6.6 m. Clear discharge above personnel, drained base. This is not a combustion chimney.
8. North-side calorifier, approximately 0.4 m diameter × 1.6 m long, with supports, steam branch, condensate trap and internal return. Incoming service water splits to its separate water side; hot water leaves through the north fitting. No missing external district-return connection.
9. Grey control/switch cabinet beneath the east platform, black secured cable trunk to the head. Do not label this small cabinet as a complete high-voltage transformer. Keep its opening and maintenance path clear.
10. East platform and north-east ladder with guarded landing, modest safety-yellow upper rails and toe plates; west/south-west gauges and three-lamp status stack. No south wraparound balcony. Check yellow clearance against all three port mouths.

## Materials and motion

Use the updated shared industrial finish appearance: FineConcrete foundation; InsulationLagging off-white lower shell and thermal pipe covers; restrained power dark-red CleanEnamel upper shell and separator cladding; SatinSteel fittings; DarkAlloy pump/structural hardware; CoatedCabinet grey enclosure. Use WorkingSteel only on appropriate exposed machined parts. Preserve glass, black cable, coloured status lenses and semantic safety/port accents. Extend boiler-family eligibility explicitly during implementation; do not bypass finish guards. No brick, soot, copper blanket, heavy rust or uniform dark paint.

Separate future animation groups for the sleeve indicator/actuator, guarded pump coupling and relief valve. Idle: pump stopped, no steam plume. Running: circulation and load indication, green status, relief closed. Blocked: unload/stop and fault status; relief/plume only for an actual overpressure event, not every blocked output.

## Concept request and acceptance

- Requested view: one complete south-west three-quarter view, slightly elevated, soft neutral daylight, neutral ground/background, enough space around the 6.6 m top. Show the west steam fitting, south manway/feed and upper head clearly. No labels, workers, adjacent buildings, cutaway or collage.
- Approved G1 context: `/Users/crisu/Documents/ChatGPT/Project Rebirth/boiler-entry-pass/previews/boiler-review.png`. Supply this approved G1 sheet as the reference: preserve its scale, grounded slab, legible pipe routes, supported raised west header, round white-faced gauges on the west operator side and separate lower water circuit. Evolve the machinery to the specified electric vertical vessel and updated finishes; do not copy its firebox, chimney, old rust or two-panel presentation.
- Owner-authorized request on 2026-11-03: **one low-quality 1536×1024 concept, no automatic retries or further paid iterations**. Owner additionally requires continuity with G1 conventions. Include the G1 reference image.
- Proposed modelling budgets, to record in a candidate spec after concept approval: near 24,000 / medium 12,000 / far 6,000 triangles; at most 18 material surfaces per LOD across all articulation groups, standard port-band exclusion only. Reuse shared finish maps; no new unique texture set planned. These are targets, not measured results.
- Model review requires bounds, supported connections, access, collision/intersection inspection, ports in four rotations, LOD/material measurements, and Blender plus Godot close/medium/far captures.
- Approval: brief prepared; one paid image request authorized; concept pending; Blender source not yet created; integration pending.
