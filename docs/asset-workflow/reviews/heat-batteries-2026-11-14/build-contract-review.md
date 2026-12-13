# Heat Battery build-contract review — 2026-11-14

**Contract verdict: ready for geometry. No unresolved critical or major contract finding.** Two major implementation findings in the incomplete builder were separately sent to the owner; these must close before a saved-model pass. The accompanying JSON binds the exact reviewed files and 16 passing brief/spec comparisons.

The revised authoritative entries, candidates and ladder agree on the common 4×4-tile / 8×8 m envelope. Heat is an adjacency interface with no inventory good: east aperture centre `(4,1.05,-1)`, not an elevated sill. G4 adds only the north argon connector `(-1,1.05,-4)`. `new:argon` remains an explicit future catalog dependency; staged model authoring does not authorize ordinary air substitution or gameplay installation.

| Grade | Final store casing | Maximum height | Strict progression evidence planned |
|---|---|---|---|
| G1 | OD3.6, casing Y1.0–4.4 | 7.2 | TL3 baseline |
| G2 | 3.8×3.8, casing Y1.1–5.5; separate plenum5.5–6.1 | 8.4 | Casing height +29.4%; TL3→4 |
| G3 | OD2.2/2.0, both casing Y1.0–6.6 | 10.2 | Casing height +27.3%; functional accents3→4 |
| G4 | 3.2×3.2, casing Y1.8–5.2 | 11.4 | TL4→5; functional accents4→5; no hero-growth claim |

The hero selector must measure the casing itself, excluding mast, access, nozzles and unrelated service equipment. Outer dimensions include insulation; external bands, tile thickness and frame projections still need bounds checks. Accent selectors must represent the declared working assemblies, rather than newly named repetitions. Full rendered silhouette/coverage/legibility gates remain outstanding.

G1/G2 now have distinct blower-to-bed and cold-bypass paths meeting the discharge mixer, plus connected normal-closed relief. G2 specifies a closed valve-service cooling circuit. G3 correctly separates cold tank→heater→hot tank from hot tank→exchanger→cold tank, and keeps exchanger air separate from salt. Both roof service stations have a flat supported approach; the old inter-tank shortcut and worker frame squeezed between vessels are superseded. Separate freely breathing ullage paths and freeze protection remain required; no unsupported storage-capacity or higher-temperature claim is made.

G4 correctly separates regulated argon core, evacuated insulation annulus, gas-tight receiver air tubes and closed external-service coolant. Radiation crosses the internal shutter to the receiver; ambient discharge air does not enter the graphite core. Coolant expansion and the protected flow indicator must connect to the actual loop. The approved v2 image was inspected: off-white tiles with charcoal joints and retained red crown are consistent with the ceramic token. Its old roof blower, yellow roof ladder and high outlet are explicitly superseded by the reconciled build requirements. The tile grid must fit around the closed hatch and penetrations without filling them.

The family-local tokens preserve pale cladding/ceramic, dark structural access and restrained yellow safety details. `HeatBatteryAccess` is correctly classified as base iron, not cable accent. G4's ceramic token is TL5-only. No shared family material or acceptance threshold change is required by this review.

## Implementation findings sent before source freeze

- **HB-B01 — major:** draft `access()` places continuous `NorthRestGuard` at Z2.55 across the G1/G2 middle-floor hatch/door approach. Split top rail, midrail and toeplate around a genuinely clear ≥0.9 m opening; preserve support below it.
- **HB-B02 — major:** G2 upper `EastGuard` crosses the `Top_ActuatorSpur` join. Current Z1.82–2.15 overlap is only0.33 m. Widen the joining overlap to ≥0.9 m and remove every barrier member from the crossing.

These are observed draft-source defects, not contradictions in the repaired contract. The owner also identified the G1 curved-cap hot-air termination and service-handle positions for correction.

Before model approval, independently reopen each final source and test all LODs: continuous ground→middle→upper traversal, bypass around the next ladder, sideways exit behind stiles, supported feet, no rung/deck/head collisions, open bridge joins, and reachable hatch/valve/heater positions. Test real pipe endpoints, receiving nozzles, pump/supply/return continuity and load paths. Prove G4's distinct circuits and G3's two salt paths rather than counting component names. This report certifies neither manufactured performance nor dynamic operation, and does not approve installation.
