# Water Pumps G1–G3 — Blender review

All three owner-approved tall concepts are built as editable Blender sources, with corrected pipe routing and usable maintenance access. They are staged for owner render review; the installed G1 and gameplay files remain unchanged.

| Asset | Actual height | Near / medium / far triangles | Near surfaces | Access checks |
|---|---:|---:|---:|---:|
| G1 (`pump`) | 10.50 m | 9320 / 6152 / 4812 | 4 | 559 passed |
| G2 (`pump_g2`) | 11.00 m | 15404 / 8752 / 6012 | 12 | 604 passed |
| G3 (`pump_g3`) | 10.98 m | 25690 / 12980 / 8196 | 16 | 647 passed |

## Corrections implemented

- **G1:** square planked high header, ground force-pump mechanism, separate pressure riser and gravity downcomer, open low spout and reachable trough stopcock. Two parallel hand levers retain the two-operator layout.
- **G2:** submerged-pump story retained beneath the ground head; the sealed surge vessel branches after the check valve. Fill and gravity delivery are physically separate. Relief/charging controls face a real elevated service position; the ground isolation wheel faces a reachable exterior stance.
- **G3:** real stacked process stages, honeycomb rotor media, opposite-face regeneration connections and separate air/refrigerant/water circuits. Hollow air-break funnels and open outlets replace capped cylinders. The public tap branch clears mineral/UV service positions.
- **All grades:** staggered ladders have through-exits, handholds and supported landings, with a walking bypass around the next flight. Body, head, shoe-support and actual-hardware reach checks use the saved source meshes. Fixed hardware stays inside the 4×4 m plot.

## Validation

Strict candidate contracts, three-LOD bounds/budgets/materials, colour coverage, fresh-process editable-source reopen and source provenance pass for all three. Independent review found no unresolved major findings; **1,810 access checks passed**. G1/G2 final provenance rebuilds produced byte-identical GLBs to those used for the inspected renders.

The source groups are articulated rest poses, not working animation. Godot preview, runtime ladder/legibility tests and installation are a later stage; no new recipes, inventory, source rules or water-quality behavior were introduced.

[Independent geometry review](geometry-review.md) · [Exact artifact manifest](build-manifest.json) · [Implementation handoff](implementation-handoff.md)

## Renders and editable sources

### G1 — 10.50 m

![G1 Blender render](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump/pump-iso.png>)

[Blender source](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump-v6/pump.blend>) · [GLB](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump-v6/pump.glb>) · [Reverse view](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump/pump-ne.png>) · [Access side detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump/pump-east.png>) · [Top detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump/pump-top.png>)

### G2 — 11.00 m

![G2 Blender render](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g2/pump_g2-iso.png>)

[Blender source](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump_g2-v4/pump_g2.blend>) · [GLB](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump_g2-v4/pump_g2.glb>) · [Reverse view](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g2/pump_g2-ne.png>) · [Access side detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g2/pump_g2-east.png>) · [Top detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g2/pump_g2-top.png>)

### G3 — 10.98 m

![G3 Blender render](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g3/pump_g3-iso.png>)

[Blender source](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump_g3-v4/pump_g3.blend>) · [GLB](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/builds/pump_g3-v4/pump_g3.glb>) · [Reverse view](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g3/pump_g3-ne.png>) · [Access side detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g3/pump_g3-east.png>) · [Top detail](</Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/worktree/.asset-image/water-pumps-2026-11-08/renders/final/pump_g3/pump_g3-top.png>)

## History

[Approved tall concepts](concept-batch-tall-v2.json) · [Original planning history](planning-history.md). All prior prompts, images, failed build attempts and request receipts are preserved. No paid image requests were made during modelling.
