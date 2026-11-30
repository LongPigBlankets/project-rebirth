# G3 pipe variations — candidate for review

Full route kit uses machined WorkingSteel alloy bodies and necks, regular narrow welds, dark iron supports and shared concrete foundations. Existing connector positions, port normals, diameter and routing envelopes match G2 exactly. No G4 black ribs.

Built from the previously reviewed G3 joint study; no new image-generation request. New staging only; installed G2 remains unchanged.

## Delivered

- 36 G3 kit/scenario GLBs plus five legacy material/joint comparison coupons (41 total); editable `pipe_g3_sources.blend` with three LODs per standalone component.
- 0.5/1/2m straights, continuous elbow, truly bored tee/cross, valve, endcap, 1–5m risers and supports, upper-row adapter, bank rack, riser braces, isolated crossing, upward feed and 5m clear-width crossing.
- 0.65m base centreline, 180mm OD / 148mm bore. Six-pipe bank preserves 0.6m pitch and 0.65/1.25m height rows. Clear-span headroom remains 4.5m.
- All 48 contents identifiers. Gas gaps now use the actual alloy finish instead of copper. G3 arrow geometry follows the swept shell frame continuously around vertical elbows.

## Review and limits

All reported tests pass. Exported geometry probes inspect bore clearance, support/vehicle envelopes, LOD counts and ports. Contract comparison verifies unchanged route dimensions and port positions. Targeted runtime tests verify alloy contents material and unchanged G2 behavior. These checks are not an all-pairs collision proof or a structural certification.

Godot views include front/reverse, contents variants and near/medium/far LODs. Blender provides both-side branching views with the shared reflection environment. Static valve only; no actuated shutoff. No hydraulic simulation, gameplay placement or new chemical-service approval. Grade samples other than G3 are comparison coupons, not newly completed grade kits.

Build v1 exposed inherited upright-arrow frame discontinuities and a copper gas-band fallback. Build v2 corrects both. Review imagery comes from final build v2.
