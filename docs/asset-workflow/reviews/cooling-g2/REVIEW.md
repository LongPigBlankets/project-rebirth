# Cooling G1–G2 review

[Open comparison and animation](http://127.0.0.1:8734/cooling-g2/).

G1 spray cooling → G2 TL4 controlled quench cell: independent oil/polymer baths and heat exchangers, overhead basket handling, spray-wash rack and rim extraction. Shared concrete, restrained blue enamel, satin/working steel and dark alloy finishes.

<table><tr><td>G1 · approved appearance<br><img width="520" src="http://127.0.0.1:8734/cooling-g2/g2-v7/g1-iso.png"></td><td>G2 · TL4 candidate<br><img width="520" src="http://127.0.0.1:8734/cooling-g2/g2-v7/iso.png"></td></tr></table>

Identical camera, scale, lighting and floor.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 27,048 | 41 |
| medium | 12,288 | 41 |
| far | 9,688 | 41 |

Budgets: 48k / 27k / 15k triangles, 48 surfaces.

## Verification

- ASSET_CONTRACT_TEST: 32 checks, 0 failures
- CANDIDATE_ASSET_TEST: 82860 checks, 0 failures
- LEGIBILITY_TEST: 7 checks, 0 failures
- COOLING_G2_SPRAY_TEST: 1176 checks, 0 failures
- 7,560 clearance checks passed. All-LOD sampled actual meshes: gantry/crab/ropes/block/basket/load versus stationary equipment; crab/block/ropes versus bridge; basket versus agitators. Bath immersion and designed bearing/rack/roller contact excluded. Not continuous or all-pairs certification.
- Runtime visible draw delta: 200. Animation scene maximum: 81 draws.
- Paused game frame p50/p95: 8.048/8.6 ms; includes scene/vsync, not isolated asset GPU cost.
- 480 actual pose-contract frames at 24 fps.
- Brief, builder, kit, texture, tool-version and output hashes recorded. Token counts unavailable; no child agents or image API requests.

## Scope

- Staged candidate; no game installation or production recipe changes.
- Same 6×6m site and north/south product docks at 0.8m. New west coolant supply/return, approximately 0.65m pit excavation and 5.6m headroom require future upgrade checks.
- Animation demonstrates the oil-bath route; polymer bath is alternate-process provision, not an implemented second recipe.
- Illustrative 20-second handling cycle; no thermal, fluid, vapour, ventilation or throughput simulation.
- Hot/cooled geometry switches while submerged; basket and load remain full-size. Basket rests on output rollers at the end; inventory transfer is not implemented.
- Scoped sampled mesh checks, not continuous/all-pairs certification. Author review only; owner appearance approval pending.
- G1 material-study surface count remains above its separate production gate (13 versus 11); this packet does not approve installation of the ladder.
- Focused cooling_g2 specification validation passes with no warnings. Repository-wide validation still reports four unrelated Kaplan water-port contract errors.

[Engineering rationale and references](ENGINEERING.md).
