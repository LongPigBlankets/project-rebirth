# Gas Reactors G1–G3 finish revision — self-review

Owner requested finish revisions to meet terrain contrast, followed by new renders. No installation performed.

Final candidates: `.asset-image/gas-reactors-2026-11-15/builds/g1-contrast-v2`, `g2-contrast-v2`, `g3-contrast-v2`. Full paths, source/export/render hashes and builder snapshots are in `finish-review.json`.

Family-local satin, concrete, lagging and G1 weathered plate maps brighten the approved surfaces. Green chemistry markings, black access structures, yellow rails, red pressure collar and original PBR roughness/normal maps remain. Explicit sRGB decoding and encoding preserves subtle texture variation; shared texture files remain unchanged. The discarded v1 trial clipped satin detail.

All 8,085 mesh names, world transforms, vertices and polygon indices exactly match the previously approved saved sources. Existing pipe joins, ladder approaches, ports and footprint corrections are retained. This is a finish review, not a new whole-plant engineering certification.

The isolated Godot preview `runtime-contrast-v2` passes import/capture and all four test groups: 36 contract, 582 candidate, 18 legibility and 28 ladder checks. Strategy terrain contrast is approximately G1 0.13, G2 0.14, G3 0.11 against the 0.10 target. Lighting, terrain, masks and thresholds were not modified. Advisory mean-colour separation warnings remain because all three share the chemistry palette.

Strict builds pass. Triangle counts near/medium/far: G1 55,056 / 27,400 / 15,448; G2 80,732 / 42,304 / 23,712; G3 93,294 / 54,922 / 32,666. Budgets remain 145,000 / 85,000 / 42,000.

Inspected front/reverse studio renders and game lineups. Bright silver surfaces retain curvature and the dark structures/rails stay readable. Nine final Blender renders are saved under `renders/gN-contrast-v2`. Independent review is in `finish-review.md`.

Status: ready for owner appearance review. New finishes not installed. No paid image requests.
