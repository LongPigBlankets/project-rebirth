# Casting G1–G2 review

[Open comparison and animation](http://127.0.0.1:8734/casting-g2/).

G1 and G2 appearance approved. G2 adds six indexed precision mould carriers, guided hydraulic extraction and a fume hood. Both use a 6×6m site and north/south docks at 0.8m. G2 needs 5.8m clear headroom.

Same camera, scale, lighting and floor:

<table><tr><td>Approved G1<br><img width="480" src="http://127.0.0.1:8734/casting-g2/g2-v14/g1-iso.png"></td><td>G2 candidate<br><img width="480" src="http://127.0.0.1:8734/casting-g2/g2-v14/iso.png"></td></tr></table>

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 22,452 | 40 |
| medium | 13,268 | 40 |
| far | 9,612 | 40 |

G2 budgets: 38k / 22k / 11k triangles, 44 surfaces. Strict style, port and legibility checks pass; G1’s separate production surface gate remains unchanged.

## Verification

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 164752 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures
- 9,861 sampled mesh-clearance checks, all three LODs: zero intersections in the documented scope.
- 45 targeted hood checks passed: platform access, duct/canopy separation, open take-off and discharge across all LODs.
- Lift, transfer, set-down and index phase renders reviewed; 240 actual-pose frames captured at 24 fps.
- Runtime visible draw delta: 200. Isolated animation scene maximum: 82 draws.
- Paused game frame p50/p95: 8.016/8.539 ms; includes scene/vsync, not isolated asset GPU cost.
- Source, brief, kit, texture, tool, GLB and Blender hashes recorded. Token counts unavailable; no child agents or image API requests.

## Scope

- Illustrative 10-second playback per 60-degree index; recipe timing not installed
- No new casting recipes, insert accounting, solidification model, spray or trim-press operation
- Fan is static visual geometry; airflow, filtration and fan power demand are not simulated
- Mesh sampling excludes designed fitted contacts and is not continuous/all-pairs certification
- Author review only. Not installed; owner appearance approved for this artifact.

[Engineering rationale and sources](ENGINEERING.md).
