# Machine Tool G2 - direct reference build

G1 g1-08 is user-approved and frozen; its approval is recorded with artifact hashes. G2 g2-08 is ready for visual review, built by the primary assistant without subagents. The previous Sol G2 is preserved. No live game assets are replaced.

[Open gallery](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/index.html) | [Blender source](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/artifacts/machine_tool_g2.blend) | [GLB](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/artifacts/machine_tool_g2.glb)

| Approved G1 | New G2 |
|---|---|
| ![G1](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/approved-g1/g1-iso.png) | ![G2](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/render-08/g2-iso.png) |

| G2 reference | Preserved Sol G2 | Direct G2 |
|---|---|---|
| ![Reference](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/concepts/reference.png) | ![Sol](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/sol/g2-iso.png) | ![Direct](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/render-08/g2-iso.png) |

The upright mill has a cast column, knee and saddle, a slotted moving table, bored arbor supports, a toothed cutter, indexing fixture and tailstock. A separate crank shaper has an open ram guide and tool/vice work zone. The line shaft drives two countershafts in separate belt planes. Orange guards clear the belts; the coolant pump, grinder and lamps carry the three electrical accent assemblies. An open rack, vice bench, stillage and positively driven swarf lift complete the working layout. Iron retains the shared dark, weathered finish; this is not a photoreal reproduction of the concept.

| Measure | Sol G2 | Direct G2 | Limit |
|---|---:|---:|---:|
| Near triangles | 17,604 | 23,390 | 24,000 |
| Medium triangles | 9,752 | 11,170 | 12,000 |
| Far triangles | 5,816 | 5,994 | 6,000 |
| Near surfaces | 21 | 19 | 24 |
| Visible draw-call delta | 105 in prior trial | 95 in current capture | 128 |

The direct candidate uses about 33% more near triangles than Sol G2, with fewer material surfaces. Far LOD has only six triangles of headroom. Runtime deltas are observed in this paused scene on Apple M5 Pro/gl_compatibility, not a general performance guarantee or isolated GPU timing. G1 measured 90 draw calls in the same capture run. Eight build attempts included four failures (one cutter transform and three budget failures). Token totals are unavailable.

Strict source/export, material coverage, triangle and surface checks pass. The joint Godot preview passes 22 contract, 482 candidate and 10 legibility checks. Strategy silhouette XOR is 22.3% versus G1, above the unchanged 20% threshold, using the exact image functions from ladder_test.gd. Material era and accent-assembly count provide the two progression cues; the mill is taller but its measured maximum hero dimension is smaller than G1's long lathe. This is a G1/G2 pair comparison, not approval of the whole four-rung ladder. Shared industry-palette separation warnings remain.

Saved-mesh self-review: 19 mill-table poses across 0.90 m, 19 shaper-ram poses across 0.45 m, 18 mill-arbor rotations, 18 line-shaft rotations, 15 jib poses over the restricted 20-160 degree sector, 21 unloaded trolley positions along the parked beam, and 192 belt/guard pairs across all LODs. All selected surface-intersection checks are clear. Workpiece/cutting-tool and belt/pulley contact are intentional exclusions. Checks are discrete and do not prove absence of containment, between-sample collision or every possible static overlap. Working animation, simultaneous machine cycles, trolley/hoist actuation, loaded crane sweeps and hose deformation are not implemented or certified.

Engineering layout decisions: the mill and shaper plinths are 0.32 m and 0.22 m high above the raft (compact interpretations of the 0.40 m prose dimension); the mill table remains 1.30 x 0.28 m with its rail tops at 1.07 m, and the column tops out at 2.60 m. the shaper body is centred at (1.50, 0.62) in X/Z; its table pick point is (2.69, 0.62), and the outfeed begins at X=3.06 to clear it. The line shaft is at Y=3.30, Z=-2.12. The approved earlier jib correction called for a north-central post and approximately 3.3 m arm; the final post is (0.25, -1.62) and the arm is 3.50 m to reach the actual table, with top at 4.43 m. Pick radii are 3.235 m (infeed), 2.027 m (mill), and 3.312 m (shaper), within a 3.34 m trolley-centre limit and the 3.50 m arm with 0.15 m radial payload allowance. These are reach checks, not a loaded handling-cycle proof. All five fixed connector coordinates and the 5x3 footprint are retained. G1 and G3/G4 builder functions are unchanged.

The column/overarm/yoke construction was checked against Brown & Sharpe's original [overarm patent US1653846A](https://patents.google.com/patent/US1653846A/en); the game layout and axis choices follow the scoped brief, rather than reproducing a specific machine model.

Evidence: [scoped JSON](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/concepts/brief.json), [mesh audit](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/audit-g2-08.json), [pair comparison](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/review/ladder-pair.json), [Godot report](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/worktree/.asset-image/direct/previews/g1-g2-08/preview-report.json), [provenance](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/provenance.json), [G1 approval](/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g2-direct/g1-approval.json). Builder, kit, texture and tool hashes are retained in the build/source manifests. Branch: `asset-pilot/machine-tool-g2-direct`.
