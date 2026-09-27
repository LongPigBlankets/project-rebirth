# Condenser G2 review

Appearance candidate; owner acceptance pending. Existing assets retained.

| Grade | Triangles near / medium / far | Surfaces near / medium / far | Visible draw delta |
|---|---|---|---|
| G1 · Passive condenser | 16344 / 8708 / 3488 | 3 / 3 / 3 | 15 |
| G2 · Electric condenser | 37024 / 18160 / 10956 | 15 / 15 / 15 | 75 |

G2 limits: 38,000 / 22,000 / 11,000 triangles, strict (no overshoot); 16 total surfaces including port bands and articulated groups. The tiny sensing capillary and oil-return tube are omitted only at far LOD. Runtime counts are from an isolated real scene, Apple M5 Pro / Compatibility, 1600×900, 60 samples. Frame intervals include vsync and are not per-asset GPU time. No many-building cost test is claimed.

## Checks

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 226 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures
- SHARED_CONCRETE_TEST: 25 checks, 0 failures
- LADDER_TEST: 12 checks, 0 failures
- Authoritative brief / candidate / ladder agreement, bounds, fitting accessibility, three LOD budgets, material eligibility and paint/accent coverage passed.
- Selected pipe routes are checked against all authored meshes at all LODs; named intentional nozzle, valve and support contacts are recorded separately. Straight axial entry is asserted at all four user-reviewed end-cover connections.
- Fixed fan/coupling envelopes have analytical clearance checks. This is articulated geometry, not a working-animation claim.
- Both isometric views and three detail views checked by the author. Passing numerical checks does not replace owner visual acceptance.
- Agent token counts unavailable; no child agents or image API requests. Source/brief/kit/texture/tool-version hashes accompany the artifacts. Failed builds remain listed in the manifest.

See [engineering decisions](ENGINEERING.md) for interface changes and unresolved gameplay work.

<table><tr><td>G1 · Passive condenser<br><img width="450" src="http://127.0.0.1:8734/condenser-g2/condenser/condenser-iso.png"></td><td>G2 · Electric condenser<br><img width="450" src="http://127.0.0.1:8734/condenser-g2/condenser_g2/condenser_g2-iso.png"></td></tr></table>
