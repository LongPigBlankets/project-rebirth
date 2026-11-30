# Fractionating Tray G3 · TL4 · Floating valves

| G1 · approved | G2 · approved | G3 · for review |
|---|---|---|
| ![G1 · TL3 · Bubble caps](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/g1-iso.png) | ![G2 · TL4 · Sieve trays](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/g2-iso.png) | ![G3 · TL4 · Floating valves](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/iso.png) |
| ![G1 · Three decks](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/g1-cutaway.png) | ![G2 · Five decks](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/g2-cutaway.png) | ![G3 · Six decks](http://127.0.0.1:8734/fractionating-tray-g3/g3-v4/cutaway.png) |

G3 · TL4: six floating-valve decks, six domed perimeter pillars, staggered level chambers and six red-rimmed inspection hatches. Same column mount, 2.6m height, flanges and east side-draw location as G1/G2.

Review-stage mounted section. The mixed G2/G3 fixture demonstrates mechanical fit. Valve close-ups demonstrate seated and 9mm lifted poses; full column hydraulics, individual valve control, service animation, recipes and game installation remain pending.

| LOD | Triangles | Surfaces |
|---|---:|---:|
| near | 506,716 | 50 |
| medium | 419,538 | 50 |
| far | 171,682 | 50 |

21,895 scoped Blender checks; 84 Godot checks passed.
Visible draw-call delta 100; scene p50 6.89ms / p95 7.30ms, including vsync. Not isolated GPU timing.

All LODs retain 379 valves per deck across six decks. Far LOD omits tiny retaining legs. Near/medium preserve the disc, three legs and bent travel stops. No new texture family is introduced. G1 comparison images reuse the approved capture under the same review setup.

[Engineering and references](ENGINEERING.md) · [Scoped JSON](scoped-contract.json) · [Blender + GLB](source-and-glb.zip)
