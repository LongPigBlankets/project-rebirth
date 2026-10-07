# Carbon Source G1 → Pure Carbon Source G2

G1 appearance approved; G2 staged for visual review. Both grades retain the 6×6 m footprint, north 0.8 m bulk intake and south 1.2 m carbon output. G2 adds explicit electricity and nitrogen ports and requires 8.2 m headroom. No live installation or new recipes in this pass.

[Open the comparison](http://127.0.0.1:8734/carbon-finishes/?v=4).

| LOD | Triangles | Total surfaces |
|---|---:|---:|
| near | 26,968 | 13 |
| medium | 15,002 | 13 |
| far | 10,800 | 13 |

G2 strict budgets: 44,000 / 24,000 / 11,000 triangles, 14 surfaces. Actual visible draw delta: **65** against a cap of 70, in the real paused scene. Frame p50 / p95: 7.939 / 10.959 ms, including scene work and vsync; not isolated asset GPU cost.

## Verification

- ASSET_CONTRACT_TEST: 22 checks, 0 failures
- CANDIDATE_ASSET_TEST: 188 checks, 0 failures
- LEGIBILITY_TEST: 3 checks, 0 failures
- CARBON_ASSET_TEST: 430 checks, 0 failures
- LADDER_TEST: 12 checks, 0 failures
- 18 positive neck-to-equipment contact checks (six joints in each LOD).
- 54 exported-mesh ray probes confirm inlet and outlet passages at all three LODs.
- All selected process routes checked against authored meshes at each LOD; no unexpected surface intersections. Intended nozzles, branches and brackets are named. This is not full containment, all-pairs or swept-motion certification.
- Positive inside elbow radius, bounds, fixed material docks, utility contract, source hashes, material eligibility, scoped finish guards and strict colour coverage passed.
- Isometric, reverse and top views reviewed, plus actual Godot close and strategy captures. Both grade-row images use identical camera, lighting and scale.
- G2 is static exterior geometry. The closed dust collector replaces G1’s open dust effect; internal motion and gameplay utilities remain separate work.
- G1’s existing approved appearance study still has 10 surfaces against its unchanged production cap of 8. Its explicit study flag was used; G2 received no such waiver.
- Author review only. Tokens are unavailable, not zero; no subagents or image-generation calls.

## Remaining visual warnings

- WARNING: LEGIBILITY industry paints manufacturing and chemistry are closer than the token thresholds
- WARNING: LEGIBILITY industry paints chemistry and power are closer than the token thresholds
- WARNING: LADDER carbon_feeder_g2 is named 'Pure Carbon Source'; the ladder pattern is 'Carbon Source G2 · Pure carbon preparation plant'

The broader industry-colour warnings do not invalidate the measured G2 paint/contrast pass. G1 lacks modern hero-geometry metrics; this review does not treat overall height as a measured hero-growth score.

<table><tr><td>G1 · Approved<br><img width="460" src="http://127.0.0.1:8734/carbon-finishes/g1-ladder/carbon_grinder-iso.png"></td><td>G2 · Review<br><img width="460" src="http://127.0.0.1:8734/carbon-finishes/g2-v14/carbon_feeder_g2-iso.png"></td></tr></table>
