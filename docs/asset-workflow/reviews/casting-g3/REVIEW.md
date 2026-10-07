# Casting G1–G3 review

[Open comparison and animation](http://127.0.0.1:8734/casting-g3/).

G1/G2 appearance approved. New G3 at TL5: twin independently clamped precision moulds, Cartesian transfer gantry and inspection arch. Reuses the approved fabricated G2 extraction hood. Same 6×6m site, north/south docks at 0.8m and G2’s 5.8m maximum height.

<table><tr><td>G1 · approved<br><img width="420" src="http://127.0.0.1:8734/casting-g3/g3-v6/g1-iso.png"></td><td>G2 · approved<br><img width="420" src="http://127.0.0.1:8734/casting-g3/g3-v6/g2-iso.png"></td><td>G3 · TL5 candidate<br><img width="420" src="http://127.0.0.1:8734/casting-g3/g3-v6/iso.png"></td></tr></table>

Identical camera, scale, lighting and floor.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 18,724 | 33 |
| medium | 10,196 | 33 |
| far | 7,964 | 33 |

Budgets: 45k / 25k / 13k triangles, 44 surfaces.

## Verification

- ASSET_CONTRACT_TEST: 32 checks, 0 failures
- CANDIDATE_ASSET_TEST: 49035 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures
- clearance: 6,006 checks passed. Sampled actual editable triangles: gantry, lift, jaws and payload versus stationary equipment; carriage/lift versus moving bridge structure. Designed guides, gripper, mould mating interfaces and the nonphysical output paint band excluded. Not a continuous or all-pairs collision proof.
- hood-checks: 45 checks passed. All LODs: service landing/ladder versus canopy, duct versus canopy panels, fan bracket versus casing; nine take-off and three discharge opening rays per LOD. Intended seams/fittings excluded. Not ventilation performance or all-pairs certification.
- feed-checks: 21 checks passed. All LODs: centreline rays above the descending launder floor through the tundish inlet and both metered branches. Valves and illustrative liquid surfaces excluded. Does not simulate fluid flow.
- Runtime visible draw delta: 165. Animation scene including receiving fixture maximum: 140 draws.
- Paused game frame p50/p95: 8.147/8.6 ms; includes scene/vsync, not isolated asset GPU cost.
- Full two-station cycle captured in 576 actual-pose frames at 24 fps.
- Brief, builder, kit, textures, tool versions and output hashes recorded. Token counts unavailable; no child agents or image API requests.

## Scope

- Staged asset only; no game installation or production recipes.
- 20-second production cycle plus four seconds of receiving transport; illustrative timing, no faster solidification or throughput claim.
- Inspection equipment is visual provision; no inspection decisions or utility accounting.
- Exhaust fan is static geometry; ventilation performance is not simulated.
- Receiving rollers and downstream payload continuation are review fixtures, not installed game transport.
- Sampled, scoped collision and opening checks; not continuous/all-pairs certification.
- Author review only; owner appearance approval pending. G1 production surface gate remains separate.

[Engineering rationale and references](ENGINEERING.md).
