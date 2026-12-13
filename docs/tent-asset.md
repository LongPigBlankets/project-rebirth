# Communal Tent

The installed Low-density Housing G1 shelter sleeps ten settlers on five bedrolls per side of a central aisle. The pegged fly, entrance and threshold fit the 12 × 8 m plot. In Godot, beds are reserved while settlers approach.

The editable source is `art_source/tent/communal_tent.blend`. Rebuild it with `blender -b --factory-startup --python tools/blender/communal_tent_g1_candidate.py -- --output <staging-dir>`. The runtime file is `assets/buildings/tent/communal_tent.glb`.

| Detail level | Camera distance | Triangles |
|---|---|---:|
| Near | Under 45 m | 21,684 |
| Medium | 45–110 m | 4,772 |
| Far | Beyond 110 m | 2,104 |

The live project passes `tent_asset_test.gd` and `site_access_test.gd`, including ten occupants, reservation limits and sleep across save/load.
