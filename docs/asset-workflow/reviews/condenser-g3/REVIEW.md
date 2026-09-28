# Condenser G3 review

Terminal appearance candidate; G3 owner acceptance pending. G2 accepted and preserved. No live asset replacement.

| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |
|---|---|---|---|
| G1 · Passive condenser | 16344 / 8708 / 3488 | 3 / 3 / 3 | 15 |
| G2 · Electric condenser | 37024 / 18160 / 10956 | 15 / 15 / 15 | 75 |
| G3 · Cryogenic condenser | 26156 / 12672 / 9008 | 11 / 11 / 11 | 55 |

G3 strict limits: 44,000 / 24,000 / 11,000 triangles, 14 total surfaces, visible draw delta ≤70. Measured in an isolated real scene, Apple M5 Pro / Compatibility, 1600×900, 60 samples. Frame intervals include vsync and are not asset GPU time. No many-building cost test is claimed.

## Checks

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 416 checks, 0 failures
- LEGIBILITY_TEST: 5 checks, 0 failures
- SHARED_CONCRETE_TEST: 25 checks, 0 failures
- LADDER_TEST: 18 checks, 0 failures
- G2/G3 port, footprint and height contracts are asserted identical. Builder checks bounds, fittings, three LOD budgets, material eligibility and paint/accent coverage.
- Selected pipe routes pass all-mesh intersection checks at every LOD, with named intended joints. Elbows retain a positive inside radius; the separator drain uses an actual skirt opening.
- Isometric and reverse views, component details and game captures reviewed by the author. Static sealed machinery; no animation or thermal-operation claim.
- No independent reviewer or child agent; token counts are unavailable, not zero. No image API requests. Source/brief/kit/texture/tool-version hashes accompany artifacts; failed attempts remain recorded.

See [engineering decisions](ENGINEERING.md) for process boundaries and primary references.

<table><tr><td>G1 · Passive condenser<br><img width="450" src="http://127.0.0.1:8734/condenser-g3/condenser/condenser-iso.png"></td><td>G2 · Electric condenser<br><img width="450" src="http://127.0.0.1:8734/condenser-g3/condenser_g2/condenser_g2-iso.png"></td><td>G3 · Cryogenic condenser<br><img width="450" src="http://127.0.0.1:8734/condenser-g3/condenser_g3/condenser_g3-iso.png"></td></tr></table>

## Measured silhouette and remaining warnings

- LEGIBILITY condenser_g3 strategy: 85103 px, mean #616d64, luminance 0.41, ground 0.28, chemistry hue 12.6 %
- LEGIBILITY condenser_g2 strategy: 86107 px, mean #606d60, luminance 0.41, ground 0.28, chemistry hue 17.9 %
- LEGIBILITY condenser_g3 and condenser_g2 differ by dE 2.6 in mean colour (target 12)
- LEGIBILITY industry paints manufacturing and chemistry are closer than the token thresholds
- LEGIBILITY industry paints chemistry and power are closer than the token thresholds
- LADDER condenser condenser -> condenser_g2: silhouettes differ by 59 %
- LADDER unmeasured design cues: condenser_g3; overall height is not hero size
- LADDER condenser condenser_g2 -> condenser_g3: silhouettes differ by 24 %

G3 now records bounds for its named vessel assemblies. The G2 baseline and accent-count comparison remain incomplete, so this is not a fully measured hero-growth claim. Visual judgement remains part of acceptance.
