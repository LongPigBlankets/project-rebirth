# Current material and module candidates

Open [the portable ladder review](index.html) in a browser. Exact editable Blender sources, GLBs, metrics and provenance are preserved under [art_source/review_candidates](../../../../art_source/review_candidates/manifest.json), outside game imports. Earlier attempts remain in the per-family review ledgers.

These candidates are not promoted to the live catalogue. Existing production material-surface gates and the remaining runtime/animation work described in each family review still apply. G3 rolling mill appearance is approved against its exact GLB hash.

River simulation, new hydro gameplay integration and Forward+ rendering changes are excluded. The branch uses the existing GL Compatibility renderer.

## Validation

The isolated PR checkout passed 54 asset-tool unit tests, the coolant upgrade-contract test, Blender finish guards, and eight Godot suites (4,880 checks total). See [validation.json](validation.json) and [the scope audit](pr-scope.json). All 362 archived artifact hashes were verified.

Run the asset-tool tests with `PYTHONPATH=tools python3 -m unittest discover -s tools -p "test_asset_*.py"`. After Godot imports, run the archived pipe checks with `Godot --headless --path . --script res://tests/pipes/pipe_visual_test.gd`. Candidates remain excluded from automatic Godot imports by `.gdignore`.
