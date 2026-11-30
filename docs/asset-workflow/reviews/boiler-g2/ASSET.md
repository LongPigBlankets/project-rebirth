# Boiler G2 — completed horizontal asset

The owner approved build v11 on 7 November 2026, including the secondary standing tank, and it is now installed. See [INSTALLATION.md](INSTALLATION.md) for the exact runtime files, checks and the unrelated baseline test failure. [REVISION-v3.md](REVISION-v3.md) records the new tank and explicit geometry-budget change.

- Editable source: `.asset-image/boiler-g2/build-v11/boiler_g2.blend`, with three editable LOD collections and packed textures.
- Runtime export: `.asset-image/boiler-g2/build-v11/boiler_g2.glb`.
- Godot review: `.asset-image/boiler-g2/preview-v11/review-sheet.png`, with separate SW, NE, strategy and G1 comparison captures.
- Builder: `tools/blender/electric_boiler_builder.py`; candidate: `tools/candidates/boilers.json`.
- Exact artifact hashes and reports: [manifest.json](manifest.json).

The source uses the approved horizontal shell and G1's 3×2 footprint, west operator face, three exact fluid anchors and eight-unit steam buffer contract. Shared industrial finishes distinguish enamel, lagging, metal, electrical boxes and concrete. Side-mounted immersion-heater terminals have supported conduits and enclosed connections. The relief pipe is slim, open and independent of the raised product-steam header.

The additional standing feedwater receiver rises behind the eastern end, with its own level gauge, vent, overflow and low drain. It supplies the existing pump. The horizontal main tank, three external fluid docks and gameplay contract are retained. Its red cap and white shell remain visible at strategy zoom and in the G1 comparison.

Measured near/medium/far geometry: **27,320 / 11,888 / 7,388 triangles**, **15 / 14 / 14 surfaces**. All stay within the revised 28,000 / 14,000 / 8,000 triangle and unchanged 18-surface limits. Actual height is 4.105 m. Standard connector tolerance covers the 5 mm near-LOD edge detail.

Validation passed: specification; strict geometry, material and colour-coverage checks; fresh Blender source reopen; selected pipe-contact audit with zero unexpected intersections; Godot contracts 36/36, candidate checks 190/190 and legibility 7/7. Total: **233 Godot checks, zero failures**.

Visual review is the builder's self-review, not independent approval. This revision was inspected in Blender SW/NE/top views and the actual Godot strategy/G1 lineup. New supply, suction, overflow and drain routes were corrected after contact checks; the final route audit reports zero unexpected intersections. The saved build's source provenance matches the current files. The earlier build-v7 receipt is preserved separately.

The cabinet opens north. Heater banks withdraw south into temporary off-pad space during maintenance, superseding the earlier east-terminal service proposal. FeedPump and SafetyValve remain separate articulated groups; runtime animation, recipes and upgrade migration are not implemented by this source asset. The route audit is scoped to selected pipe surface contacts and does not constitute a complete mechanical collision proof. The full ladder-progression test and crowded-scene performance certification remain separate.

Current state: **owner-approved and installed as a placeable prototype**. Editable source remains in build-v11. Processing is not configured by this art installation. The horizontal revision and this completed-asset record supersede the historical upright brief.
