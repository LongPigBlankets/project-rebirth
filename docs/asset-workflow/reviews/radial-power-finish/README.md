# Radial sCO₂: power paint and concrete floor

The floor was black because the finish policy mapped Base_plinth's DurableAlloy_Base token to DarkAlloy unless its name contained “concrete”. The plinth now explicitly uses FineConcrete. The earlier radial design also lacked paintable power enclosures.

Six cool enclosure components now use shared CleanEnamel: epicyclic gear housing, generator gear case, gear inspection cover, local control panel, lube oil tank and lube pump motor. The game factory applies the exact shared power colour. Hot casings, pressure pipes, flanges, insulation, shafts, gauges and screens retain their separate materials. Existing surface-only UV/weathering guards apply.

Validation: 148 preview checks and 89 runtime finish checks pass, including the exact power tint, separate concrete/enamel roles and portable material maps. Near/medium/far triangles remain 18,316 / 8,356 / 3,876. Counted surfaces are 8 / 8 / 7 within the existing cap of 10. Visible draw delta is 45 (previously 40) on Apple M5 Pro, GL compatibility, 1600×900. Frame p50/p95 is 8.44 / 8.558 ms for the whole scene with vsync; this is not per-asset GPU time. Existing report-only accent/port warnings remain. No geometry or motion-clearance approval is implied.

Reviewed by the primary assistant in Blender isometric/reverse and actual Godot views. No child agents or image API calls; assistant token counts unavailable. This is a staged visual correction, not a game installation or owner approval. Editable Blender and GLB downloads are on the HTML page.

The preceding ladder gallery now displays this radial correction. Other ladder artifacts retain their original source hashes, pinned to commit 268168a; they were not rebuilt in this pass. The earlier full-ladder test report applies to that earlier snapshot. The focused report here applies to the corrected radial export.
