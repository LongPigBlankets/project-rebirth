# Fractionating Tray G1 · TL3 · Bubble cap

| Closed shell | Internal cutaway | Mechanical stack |
|---|---|---|
| ![G1 · TL3 · Closed shell](http://127.0.0.1:8734/fractionating-tray-g1/g1-v4/iso.png) | ![G1 · Three internal trays](http://127.0.0.1:8734/fractionating-tray-g1/g1-v4/cutaway.png) | ![Two-slot mounting fixture](http://127.0.0.1:8734/fractionating-tray-g1/g1-v4/stack-fixture.png) |

A 2.4m-diameter, 2.6m-tall bubble-cap section for the process column. Three trays, 125 caps per tray, separate alternating downcomers, brass-framed level gauges and a fixed east side-draw nozzle.

Mounted section only. The two-section fixture demonstrates mechanical fit; it is not the finished column. Host liquid redistribution, operating animation, recipes and gameplay installation remain pending. Cutaway and removed-cover views are for inspection.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 200,733 | 29 |
| medium | 111,365 | 29 |
| far | 49,666 | 29 |

3,327 scoped Blender checks; 59 Godot checks passed.
Visible draw-call delta 58; scene p50 6.90ms / p95 7.23ms, including vsync. Not isolated GPU timing.

The near mesh preserves 375 detailed cap assemblies and real deck holes. These counts remain substantial; LOD cost is explicit, and no new texture family is introduced.

[Engineering and references](ENGINEERING.md) · [Scoped JSON](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)
