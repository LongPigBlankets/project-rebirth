# Validation and integration gates

Validated in the isolated PR branch against `asset-pilot/pre-water-finishes` (`d607d88`), with Godot 4.6.2 and Blender 5.2.0 LTS.

- Asset Python unit tests: 56 passed.
- Catalog/spec validation: 0 errors, 71 catalog warnings.
- Four new-grade GLBs: 296,865 candidate checks, 0 failures.
- G2 rack spray: 1,176 checks, 0 failures. Active only while the basket is seated; stopped states remain dry; phase repeats deterministically.
- Asset contracts: 32 checks, 0 failures.
- Installed carbon/casting/cooling and cooling production: 152 / 1,070 / 266 / 31 checks, 0 failures.
- Approved revised casting G1: 1,118 checks, 0 failures under the explicitly named finish-study surface allowance.
- Cooling G2: 7,560 sampled actual-mesh clearance checks across all LODs, 0 intersections. Deliberate bearings, immersion and rack/roller contact are excluded; this is not continuous or exhaustive collision certification.
- Archived source/artifact and review-media hashes verified. No GLB/Blender regeneration was performed for this PR.

The isolated branch exposed a mismatch between the revised casting animation and the installed original crane. The factory now selects the driver using the imported crane rest-height contract: the original 3.04 m rig retains its original motion; the approved 3.39 m rig uses the revised sweep. Both are tested. Shared concrete roughness mipmap generation is enabled to match the other concrete maps.

## Reproduce

From the repository root:

```sh
PYTHONPATH=tools python3 -m unittest discover -s tools -p 'test_asset_*.py'
python3 tools/validate_specs.py
python3 tools/check_carbon_casting_cooling.py --godot /path/to/godot
blender --background --python tools/check_cooling_g2_clearance.py -- --stage "$PWD/art_source/review_candidates/cooling_g2" --project "$PWD"
```

The Godot runner imports copies under ignored `test-results/pr-approved-assets/`; it does not replace live catalog assets. Results and logs are written there. The Blender command rewrites the deterministic clearance receipt in the archive. Historical receipts in the module folders record the earlier build/visual review. Current results are in `validation-results.json`; `integration-source-hashes.json` records the PR-only compatibility changes separately from historical artifact provenance.

## Remaining gates

Visual approval is recorded; gameplay promotion remains separate. The G1 finish studies retain explicit production surface overruns: carbon 10 versus 8, casting 22 versus 18, cooling 13 versus 11. No production threshold was waived.

The newer grades still need gameplay recipes, utility connections and upgrade integration. Carbon G2 adds electricity/nitrogen and 8.2 m headroom. Casting G2/G3 use the scoped 5.8 m headroom. Cooling G2 retains its 6×6 m footprint and product docks but adds coolant supply/return, pit excavation and 5.6 m headroom. Its oil route is animated; the polymer bath is alternate-process provision. The receiving rollers and review animation do not implement inventory handoff.

The archived source manifests describe the original builds, including their original workspace paths and then-current approval status. Exact output hashes and the separate approval receipts identify the approved candidates. Token usage was unavailable and is recorded as unavailable rather than estimated.

Godot emits a macOS system-certificate diagnostic in this environment after successful tests. An initial sandbox launch also failed at the user log directory; the repeatable runner uses workspace logs. Blender clearance validation required a normal host launch because the sandboxed Blender process crashed before reading the asset.
