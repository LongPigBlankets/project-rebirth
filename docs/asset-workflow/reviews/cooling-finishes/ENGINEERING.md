# Cooling station G1 — shared finish revision

The active G1 visual is `cooling_spray`, the manually cranked spray cooler loaded by the steel factory. This pass changes component finishes, not the cooling recipe, spray shader, handling geometry or its seven animation groups. It retains the 6×6m footprint and north/south product connections at 0.8m.

| Components | Finish | Reason |
|---|---|---|
| Foundations and tank feet | Shared FineConcrete | Structural concrete must not reuse the furnace's refractory texture. Same maps and world-scale mapping as the other revised modules. |
| Chassis, legs, braces, pump mount, unpainted cast hardware and water pipes | Shared ForgedIron | Restrained dark early ferrous machinery, matching machining G1 and casting G1. Roughness and surface pits stay distinct from contact steel. |
| Contact rollers, drive shaft, connecting rod, piston rod and eccentric pin | Shared WorkingSteel | Exposed worked contact/bearing surfaces read smoother and brighter than their cast supports. |
| Supply tank, splash guards, bearing housings and pump/gearbox casing | Retained metallurgy-blue coating | Existing protective painted surfaces retain their early-grade wear and category colour. |
| Water, spray, and hot/cooled billet | Existing special materials and runtime shader | These express process state; a structural finish pass must not overwrite them. |

These are educated component-role assignments based on the existing mechanism. No new finish textures or advanced stainless/chrome treatment were introduced at TL2. The reuse helper produces per-object decisions and asserts that assignment does not alter mesh positions, topology, assembly transforms or UVs/weathering on retained faces.

The current shared geometry helper produces 11,696 near triangles versus 11,692 in the installed historical asset; medium/far remain 4,740/2,820. The material assignment itself changes no triangles. No shape rebuild or new pipe routing is claimed.

The appearance candidate has 13/12/12 material surfaces. The existing production gate stays at 11; this is explicitly a 13-surface review study. Consolidation or a deliberate surface-budget decision remains required before promotion. There is no live installation.

Review uses identical Godot camera, lighting and cooling progress for the before/after pair, plus actual existing pump/spray/bar poses over a ten-second illustrative cycle. Recipe durations are unchanged. Verification covers imported finish maps, material roughness, animation/footprint/ports and water-dependent production. This is author visual review, not independent or continuous collision certification; no comprehensive engineering rebuild was requested.
