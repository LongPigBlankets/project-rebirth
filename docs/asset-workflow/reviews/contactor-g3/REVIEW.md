# Contactor G3 · TL4 · Regenerating contactor

| G2 · approved | G3 · regeneration |
|---|---|
| ![G2](http://127.0.0.1:8734/contactor-g3/g3-rails-v2/g2-comparison.png) | ![G3](http://127.0.0.1:8734/contactor-g3/g3-rails-v2/iso.png) |

Twin clad towers, a lean-rich exchanger, heat-fed reboiler and two direct-coupled pumps. Fourteen absorber trays and eight regenerator trays. 6×6m plot, 10.4m height envelope, all four approved G2 connections preserved, plus the north-centre heat inlet.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 172,052 | 53 |
| medium | 112,816 | 53 |
| far | 82,952 | 53 |

9,270 scoped Blender checks; 135 Godot checks passed.
Visible draw-call delta: 104; scene frame p50 6.90ms / p95 7.06ms. Compatibility scene with vsync; not isolated GPU cost.

Static standalone appearance candidate. The cutaway is explanatory; normal operation uses a closed shell. Targeted pipe/shell/frame/access checks passed, but no operating animation or fluid simulation is installed. Tray apertures and alternate downcomers are modelled; hydraulic sizing and heat duties are not simulated. Liquid-only spent recovery is illustrative; dry acid-gas export and touching burner routing remain integration questions. Column placement uses the agreed generic v2-8m enclosure, not an automatic shrink of this tower. Author review; token telemetry unavailable.
