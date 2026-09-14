# Exhaust variants

The original brick-and-brown-metal model is now **Rudimentary Exhaust**. Its
`exhaust_tower` type ID remains stable for saves; only the old default display
name is migrated. Player-assigned custom names are preserved.

**Exhaust Chimneys** (`exhaust_chimneys`) is a separate Production-menu building,
unlocked with Steelmaking. Three aligned, flared steel stacks ascend left to
right at 9.4, 10.3 and 11.2 m,
versus about 7 m for the rudimentary variant. Clean silver PBR metal, subtle
welds, bolted feet, small anchor pads, service hatches, rear ladder and open,
sooted mouths replace masonry and brown weathered shells. Matte charcoal soot
fades into polished steel over the upper 0.95 m using small cylindrical bakes,
not a hard painted band. Base radius flares to 0.705 m versus 0.43 m at the tips.
The welded intake header turns into both outer stacks through smooth elbows;
a round-to-square transition meets the unchanged Ventilation flange.

Both variants use the same single south exhaust inlet at local (0, 3.2, 3),
which connects **only to Ventilation**. Neither has side ports. Smoke, Steam
and Other exhausts are routed through that connection. Both remain passive
12 nominal duct-load units/hour outlets, reduced by condition, with no
filtration or production bonus. Unconnected/unavailable/overflow exhaust vents
locally. This is a visual variation, not a hidden balance upgrade: construction
cost and time remain the existing modular-building defaults (10 bricks,
10 iron, 10 concrete; 48 hours). Future refinery/chemical uses are not new
production systems in this change.

Rebuild using `tools/blender/exhaust_chimneys_builder.py` with Blender's
`--background --python … -- --kind exhaust_chimneys --output DIR --project REPO`.
The editable Blender source and metrics are under `art_source/steelworks/exhaust`.
Three opaque, shared-mesh LODs use the existing 40/100 m transitions and engine
culling. No extra per-frame logic, lights, particles or reflection probes.
Final mesh budgets: 9,824 / 4,996 / 2,160 triangles (near / medium / far),
five opaque materials per LOD. Two shared 512×256 soot maps (colour and packed
roughness/metallic) retain mipmaps and anisotropic filtering. The close mesh is
lighter than the previous revision; no procedural shader runs in-game.

Tests: `exhaust_chimneys_test.gd`, `steel_asset_test.gd`, `metal_specs_test.gd`
and `exhaust_chimneys_render_test.gd` (actual game lighting, close/medium/far,
both variants and inspector).
