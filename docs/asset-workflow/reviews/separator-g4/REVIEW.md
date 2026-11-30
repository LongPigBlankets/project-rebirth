# Separator G4 · TL5 · Froth flotation and filtration

| G1 · TL1–2 | G2 · TL3 | G3 · TL4 | G4 · TL5 |
|---|---|---|---|
| ![G1 · TL1–2](http://127.0.0.1:8734/separator-g4/g4-v6/g1-comparison.png) | ![G2 · TL3](http://127.0.0.1:8734/separator-g4/g4-v6/g2-comparison.png) | ![G3 · TL4](http://127.0.0.1:8734/separator-g4/g4-v6/g3-comparison.png) | ![G4 · TL5](http://127.0.0.1:8734/separator-g4/g4-v6/iso.png) |

Four mechanical flotation cells, conditioning tower, twin pressure-filter presses and powered cake conveyors. 8×10m footprint: unchanged 8m width, two extra 2m tiles of length. Growth is northward.

Both bulk product chutes and the wastewater outlet retain their G3 world positions, heights and identities. The side water inlet also stays fixed. The feed inlet moves 4m north and requires reconnection. The extra northern rows must be clear before upgrading; gameplay enforcement remains pending.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 61,046 | 38 |
| medium | 38,688 | 37 |
| far | 27,478 | 37 |

13,366 scoped Blender checks; 97 Godot checks passed. Upgrade contract tested at all four rotations.
Visible draw-call delta 76; scene p50 6.90ms / p95 7.26ms, including vsync. Not isolated GPU cost.

Staged static appearance review. Operating animation, recipe switching, process-column slot form and gameplay integration remain pending. The pressure-filter pose is closed; batch plate opening and cake release are not animated. Author review only.

[Engineering](ENGINEERING.md) · [Scoped contract](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)
