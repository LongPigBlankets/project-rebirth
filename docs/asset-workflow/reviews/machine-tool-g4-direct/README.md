# Machine Tool G4 — CNC and EDM cell

G4 g4-10 is **approved** by the owner and remains staged separately, **not installed**. Built directly by the primary assistant, without subagents or new image generation. Branch: `asset-pilot/machine-tool-g4-direct`.

[Open gallery](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/index.html) · [Editable Blender](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/artifacts/machine_tool_g4.blend) · [GLB](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/artifacts/machine_tool_g4.glb) · [Scoped JSON brief](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/concepts/brief.json)

| G1 · approved | G2 · approved | G3 · approved | G4 · approved |
|---|---|---|---|
| ![G1](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/reflections-g1/g1-iso.png) | ![G2](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/reflections-g2/g2-iso.png) | ![G3](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/reflections-g3/g3-iso.png) | ![G4](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/render-10/g4-iso.png) |

All four grades use matching camera, scale, light and industry tint. The existing [OpenAI reference](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/concepts/reference.png) guides the composition. G1/G2/G3 remain frozen; all 42 shared and earlier-grade builder functions are unchanged.

The updated G4 mixes finishes by function. Clean orange enamel replaces grunge on the painted casings; four neutral PBR finishes separate the machinery. These reusable finish tokens are allowed at TL3–TL5; this revision applies them to G4 only. G1–G3 retain their approved materials.

| Finish | Application | Mean roughness |
|---|---|---:|
| Satin steel | Structural metal and general machine hardware | 0.56 |
| Dark alloy | Robot joints, tool changer and heavy cast machinery; subtle directional grain | 0.43 |
| Polished metal | Ducts, rollers, spindle, tools and precision surfaces | 0.14 |
| Rough grey sheet | Cabinets, casings, roofs and kick panels | 0.76 |

The five finishes use portable 512px albedo, roughness and normal maps, embedded in the GLB and packed into Blender. UV scale and reduced neutral weathering keep surface detail fine. The factory preserves these authored roughness values instead of applying its usual shared-metal gloss clamp. [Material integration checks](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/material-finish-test.json) verify the actual exported map channels after factory configuration.

The Blender gallery now uses broad bright and dark reflection regions at the same average environment intensity as before. The game's existing procedural sky receives a small shared cloud-cover texture, faded out at night. This changes the shared scene reflection environment, including existing assets; it does not add per-building reflection probes. A probe trial was rejected after black initial reflections and ground-lighting artifacts in the Compatibility renderer. [Same-lighting material comparison](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/material-mix) separates the new finishes from the lighting change.

G4 adds an enclosed CNC with open glazed doors, visible trunnion and spindle, a side tool magazine, and a separate wire EDM tank. A central orange robot serves nearby handoffs. The eight-pallet rack has a screw lift and indexing shuttle; the robot does not need to reach the far end of the rack. The cell includes metrology, separate cutting-fluid and dielectric circuits, filtration, a chip conveyor and briquetter, powered covered waste transfers, and a supported mist stack with beacon and LED strip. Guard panels have actual glazing and frames rather than opaque backing walls.

| Measure | G4 | Limit |
|---|---:|---:|
| Near triangles | 22,584 | 32,000 |
| Medium triangles | 9,980 | 16,000 |
| Far triangles | 6,756 | 8,000 |
| Surfaces per LOD | 23 | 24 |
| Visible draw-call delta | 115 | 128 |
| Height | 5.983 m | 6.0 m |
| Camera-average paint | 9.00% | 8–25% |
| Camera-average accent | 7.43% | 12% maximum |

G4 passes strict source/export, triangle, surface, coverage, connector, runtime and scoped legibility checks. Full-ladder contract checks: 22 passed; candidate checks: 1,010 passed; ladder checks: 38 passed. G3→G4 silhouette difference is 24.7% against the unchanged 20% minimum. Material era and seven accent assemblies provide the two required progression cues; the maximum-dimension hero-growth cue is False.

**The combined preview is not fully green:** frozen G2 fails ground contrast in this capture (0.09 versus 0.10). The original failed [full report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/preview-report.json) is retained. [G4-only legibility](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/g4-legibility.json) passes on the same captured pixels and unchanged rules. Shared palette and same-industry mean-colour warnings remain. Source `.blend` imports also emit texture-path errors in the disposable preview project; the runtime candidate GLBs embed their textures, all four captures succeed, and the editable source passes a fresh Blender reopen with 30 packed images. No threshold or approved earlier asset was changed to hide these issues.

The saved-mesh self-review passes 33 checks across all three LODs, covering 425,013 selected pair/seam evaluations. It samples the trunnion from −60° to +60° in 5° increments and the changer through a half-turn in 10° increments; it also checks parked robot/wire/chain/shuttle geometry, product and waste routes, duct supports and cell furniture. The residue receiving boot matches the open tunnel roof boundary within 1 mm. Exact mounting faces, wire process connections, the chain inside its trough, and the robot's flexible umbilical attachment are documented exceptions.

These are selected surface-crossing checks at discrete poses, not exhaustive containment, continuous sweep, robot IK or a working production-cycle proof. The GLB contains articulated groups but **no operating animation**. The shuttle, transfer drives and waste motors are visible mechanisms; internal conveyor chains/screws, interlocks and process simulation remain unimplemented. The runtime numbers are paused-scene observations on Apple M5 Pro / gl_compatibility, including shadows and vsync; they are not isolated GPU timings.

[Design decisions](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/design-decisions.json) record component/layout adjustments, simplified tool-magazine capacity and the powered waste route replacing the brief's impractical long gravity chute. Manufacturer references were [Haas UMC](https://www.haascnc.com/machines/vertical-mills/universal-machine/models/umc-500.html) and [Sodick wire EDM](https://sales.sodick.com/products/wire-edm/alc600g), for mechanism guidance rather than exact replicas.

The [usage ledger](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/usage.jsonl) retains 10 build attempts and preview outcomes. Geometry audits prompted clearance and junction repairs; a late layout review added the pallet shuttle. Builder/reviewer token counts are unavailable and recorded as null, not zero. No child agents were used. [Provenance](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/provenance.json) links the exact outputs, brief, reference, builder, kit, textures, tool versions and review evidence.

Evidence: [mesh audit](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/audit-g4-10.json), [G3→G4 comparison](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/ladder-pair.json), [runtime](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/runtime.json), [source manifest](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/artifacts/source-manifest.json), [G1 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/g1-approval.json), [G2 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/g2-approval.json), [G3 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/g3-approval.json).

Owner approved g4-10 on 26 September 2026. [Approval record](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/approval.json). [TL3+ rollout review](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/tl3-rollout/REVIEW.md).
