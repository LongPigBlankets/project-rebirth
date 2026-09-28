# Carbon Source G1 — shared finishes

Dark forged/cast iron replaces the all-over rusty finish. Exposed working shafts use the shared machined steel finish. Brick supports, wood grips and coal retain their existing textures, UVs and weathering. The body remains unpainted early machinery; no new texture set was generated.

[Isometric comparison](http://127.0.0.1:8734/carbon-finishes/) · [Engineering and G2 preparation](ENGINEERING.md) · [Scoped contract](scoped-contract.json)

## Validation

Both saved Blender sources exactly match their installed predecessors in vertices, faces, transforms and moving groups across all LODs. Changed-surface guards preserve every untouched face's UVs, weathering and material. North supply and south 1.2 m carbon mouth are retained. All 182 Godot checks pass, including worker-driven cranks, counter-rotating gears, idle freeze, outlet opening, bounds and LODs. Author inspected isometric, reverse and game views; no independent reviewer.

| LOD | Triangles | Production triangle limit | Surfaces | Production surface limit |
|---|---:|---:|---:|---:|
| near | 13796 | 16000 | 10 | 8 |
| medium | 4788 | 8000 | 10 | 8 |
| far | 2704 | 4000 | 10 | 8 |

**Material consolidation remains open: 10 surfaces against the unchanged production limit of 8.** The explicit finish-study test allowance is 10; it does not approve live promotion. Runtime viewport draw delta is 53 in the paused game scene; frame intervals include vsync and are not isolated asset GPU time. Full measurements are in the manifest.

One build and two previews. The first preview failed six new material-role assertions because the test compared token IDs with factory material names. The test now resolves the registry token and the same GLB passes. Geometry was not repaired or weakened to pass. No image generation, child agents or invented token totals.

Pure Carbon Source G2 remains the next grade. Its existing brief is retained verbatim in scoped JSON; feed lifting, chemical purity versus sizing, power/inert-gas/drying provision and the taller upgrade envelope need explicit treatment before its geometry is built. No recipes or gameplay changed here.
