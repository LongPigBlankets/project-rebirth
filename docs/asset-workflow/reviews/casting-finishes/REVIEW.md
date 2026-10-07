# Casting G1 — material review

[Open before/after and animation](http://127.0.0.1:8734/casting-finishes/?v=3).

Shared dark ForgedIron on moulds and machinery, WorkingSteel on contact/drive surfaces, FineConcrete on foundations and ballast. Existing metallurgy-blue frame and hot-face refractory retained. The footprint remains 3×3 game cells / 6×6 m; ports and animation group names are unchanged. The raised crane and wider press frame provide overhead clearance.

| LOD | Triangles (unchanged) | Surfaces |
|---|---:|---:|
| near | 11,668 | 22 |
| medium | 5,660 | 22 |
| far | 3,976 | 22 |

**Appearance study only:** 22 surfaces against the unchanged production cap of 18. Consolidation or a deliberate budget revision is still required before promotion.

## Verification

- 1,117 casting checks passed, covering all slots, phase interpolation, crane pickup, blocked/pause states, saved progress, Cooling handoff and textured mipmaps.
- Transfer gets 48% of the cycle instead of 8.3% (5.76× duration). Existing smooth easing is retained; recipe time and goods output are unchanged. The comparison keeps the same playback rate.
- Game snapshot/save/blocking integration: 91 checks passed.
- Cable, grab and billet: zero sampled mesh intersections in 43,011 checks across 1,803 actual runtime poses and all three LODs. The same check reproduces the previous collision. Hoist raised 0.35 m; rails widened and drive screw shifted rearward; original footprint, ports and under-4-m height contract retained.
- Finish guards preserve UVs/weathering on untouched surfaces. FineConcrete roughness mipmaps are now enabled, matching its colour/normal maps.
- Actual runtime poses captured in 288 frames at 24 fps. Cooling is disconnected in this isolated clip; the hot bar remains on the module roller bed. This samples the model, without advancing gameplay simulation.
- Isometric/reverse renders and pour/press/transfer stills inspected. Author review, not independent review or all-pairs swept collision certification.
- Real paused scene draw delta: 88; isolated animation scene maximum: 42 draws. These include rendering passes and are not counts of unique material surfaces.
- Real scene frame p50/p95: 8.0/8.274 ms including vsync, not isolated asset GPU cost.
- Source/kit/texture/tool hashes retained, with extra hashes for the brief, review tools and corrected import setting. Token use unavailable; no child agents or image API requests.

The existing rapid cast/press sequence is a game abstraction; this material revision makes no new solidification-physics claim.

<table><tr><td>Before<br><img width="460" src="http://127.0.0.1:8734/casting-finishes/before/godot-pour.png"></td><td>Revised G1<br><img width="460" src="http://127.0.0.1:8734/casting-finishes/g1-v6/pour.png"></td></tr></table>
