# Contactor G4 · TL5 · Catalytic converter

| G3 · approved | G4 · catalytic conversion |
|---|---|
| ![G3](http://127.0.0.1:8734/contactor-g4/g4-rails-v2/g3-comparison.png) | ![G4](http://127.0.0.1:8734/contactor-g4/g4-rails-v2/iso.png) |

Single converter with two catalyst beds, interbed quench, a feed-effluent exchanger and heat-fed preheater. Clean cladding, green upper shell and dome, teal viewing ports, yellow stairs and a loading davit. 6×6m plot, 11.8m envelope; all five G3 connection positions preserved.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 186,610 | 67 |
| medium | 96,638 | 67 |
| far | 79,330 | 67 |

7,431 scoped Blender checks; 143 Godot checks passed.
Visible draw-call delta: 130; scene frame p50 6.90ms / p95 6.93ms. Compatibility scene with vsync; not isolated GPU cost.

Static standalone appearance candidate. The cutaway is explanatory; normal operation uses a closed shell. Targeted pipe/shell/frame/access checks passed, but no operating animation or fluid simulation is installed. Catalyst beds are a bulk proxy with enlarged surface grains. Viewing ports and LEDs are gameplay readability concessions. Quench compatibility, heat duties, recipe eligibility and connected burner placement are not validated by this appearance build. Column placement uses the agreed generic v2-8m enclosure, not an automatic shrink of this tower. Author review; token telemetry unavailable.
