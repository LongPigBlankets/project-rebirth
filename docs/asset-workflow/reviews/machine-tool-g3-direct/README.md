# Machine Tool G3 — direct precision-grinder build

G3 g3-09 is user-approved for game integration. See [approval](approval.json). G1 g1-08 and G2 g2-13 are user-approved and frozen; G2 approval was recorded before starting G3. Built and self-reviewed by the primary assistant without subagents. No live game assets were replaced. Branch: `asset-pilot/machine-tool-g3-direct`.

[Open gallery](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/index.html) | [Blender source](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/artifacts/machine_tool_g3.blend) | [GLB](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/artifacts/machine_tool_g3.glb)

| G1 · approved | G2 · approved | G3 · approved |
|---|---|---|
| ![G1](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/approved-g1/g1-iso.png) | ![G2](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/approved-g2/g2-iso.png) | ![G3](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/render-09/g3-iso.png) |

All three models were rendered at the same camera, lighting, industry tint and scale. The wider framing includes the complete G3 stack. The existing [OpenAI reference](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/concepts/reference.png) guided the build; there was no new image generation. The original Sol G3 remains preserved in the earlier trial.

G3 replaces the overhead line shaft and crane with electric/hydraulic grinding equipment: a 2.80 m cylindrical-grinder bed, a separate surface grinder, coolant filtration with magnetic separator and paper band, twin extraction hoses into a supported 0.40 m mist duct, and an open rain cowl with stack light. The cast machines have visible workholding, separate abrasive wheels, bored spindle supports and open guards. The cell also has a wheel store and balancing stand, a washer with a framed glazed opening and basket, a granite inspection bench with gauges and lamp, and a gauge cabinet with open shelves. The covered solids route has supported powered sections and a corner gearbox before its downhill final chute. The two main-duct posts are now 0.13 m in diameter (previously 0.08 m), with 0.38 m square feet and curved 120-degree saddles following the underside of the 0.40 m duct. The right outfeed now extends 1.78 m inward behind the washer, which has moved 0.24 m south for clearance. The sludge transfer now turns into its downhill outlet through a single continuous hollow tunnel with a matching open collar, replacing the awkward round-pipe/chute junction.

| Measure | G3 | Limit |
|---|---:|---:|
| Near triangles | 27,914 | 28,000 |
| Medium triangles | 10,630 | 14,000 |
| Far triangles | 5,974 | 7,000 |
| Surfaces per LOD | 24 | 24 |
| Visible draw-call delta | 120 | 128 |
| Overall height | 4.982 m | 5.0 m |

Strict source/export, colour coverage, triangle, surface, connector and runtime checks pass. The combined G1–G3 Godot run passes 22 contract, 741 candidate and 17 legibility checks. G2→G3 strategy silhouette difference is 29.3% against the unchanged 20% minimum. Material era and four accent groups supply the required progression cues; the maximum-dimension hero-growth check is False. G1 and G2 measure 90 and 95 additional draws in the same run. These are paused-scene observations on Apple M5 Pro/gl_compatibility, not isolated GPU timings. The 24-surface budget has no headroom. Shared industry-palette separation warnings remain.

The saved-mesh self-audit passes 24 checks across all three LODs, totaling 862,725 evaluated pairs across sampled poses. Each LOD checks the cylindrical table at 25 positions across ±0.60 m, surface table at 23 positions across ±0.275 m, cylindrical wheel at 18 angles and separator drum at 18 angles. It also checks inspection lamp/cable paths, flood pipes against machines, the solids route against furniture and the outfeed, and the extended outfeed against machines and services. Intentional exclusions are exact wheel/workpiece and scraper process contacts, sliding ways/bellows, and the lamp's bench attachment. Wheel guards and housings are not exempted. Editable collections are explicitly enabled before evaluation so hidden lower-detail objects retain their correct world transforms.

These checks test selected surface intersections at discrete poses. They do not certify continuous swept motion, containment, every static joint, simultaneous cycles or a working machine. This is an articulated geometry candidate; runtime animation, deforming hoses and operating process simulation remain unimplemented. Visual approval has been received; internal auger geometry and working animation remain outside this acceptance.

Engineering dispositions are recorded in [design decisions](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/design-decisions.json). The cylindrical wheelhead drive sits east of the wheel so its west face is readable, and its spindle stays parallel to the workpiece. The surface wheel uses a transverse spindle and is parked 2 mm above the workpiece. Minor furniture and services move within their bays to retain clear work zones and exact connector coordinates. The scoped brief and unchanged fixed contracts remain attached. Mechanism references were the manufacturer's [cylindrical-grinder construction notes](https://atulmachine.com/products/mechanical-cylindrical-grinding-machine-manufacturers/) and [paper-band coolant-filter description](https://innovationfilter.com/products/paper-band-coolant-filtration-system); these inform the interpretation, not a claim to replicate a particular historical model.

The ledger records 9 builds, including 3 failed gates: one surface-count failure and two paint-coverage failures. Geometry review led to bounded pipe, cable and hydraulic-unit repairs; the conveyor/chute revision also corrected tunnel frame orientation, washer clearance and lower-brace clearance before the final candidate. Builder/reviewer token totals are unavailable; no agent-efficiency conclusion is claimed. Source manifests retain builder, kit, texture and tool-version hashes; [provenance](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/provenance.json) links them to the exact reviewed artifacts.

Evidence: [scoped JSON](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/concepts/brief.json), [reference](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/concepts/reference.png), [mesh audit](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/audit-g3-09.json), [G2/G3 comparison](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/ladder-pair.json), [Godot report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/worktree/.asset-image/direct/previews/g1-g3-09/preview-report.json), [runtime measurement](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/worktree/.asset-image/direct/previews/g1-g3-09/captures/runtime.json), [G1 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/g1-approval.json), [G2 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/g2-approval.json).

## Game integration

G3 is installed on `asset-pilot/machine-tool-g3-direct` in `/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/worktree`. It is a placeable prototype with provisional costs/research, no recipe and no working animation. The internal auger remains unmodeled as disclosed before approval. G1/G2 were used as approved comparison references; G4 is deferred. The main checkout is unchanged.

The G1–G3 preview passes 813 checks, including 33 prefix-ladder checks. All five promotion suites and the real catalog/factory placement capture pass. The 27 Python promotion/preview regression tests pass. The source rebuild is byte-identical to the approved GLB; installation externalizes textures. See [integration evidence](integration.json) and the [installed game capture](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/installed-game/machine_tool_g3-sw.png).

[Why the Sol runs struggled](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g3-direct/review/sol-retrospective/REVIEW.md).
