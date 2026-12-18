# Loose silicon and removable ore hopper

Builder self-review of the approved concept. Rebuild with
`./tools/asset-build silicon_freight --output .asset-image/builds/silicon-review --execute`
using a new output directory. The goods exporter also regenerates the loose ground and hand prop by itself.

## Fit and appearance

The hopper sits on the standard deck at 1.492 m. Its 2.526 × 11.414 m envelope includes the rim, mounts and rear hinge pins. The narrow floor sits 0.14 m above the deck. The pickup uses the ordinary bed with no additional sides. Checks against the measured arch profile and flared inner walls found no protruding load vertices at any of the four levels. Neither vehicle needs changes to its chassis or collision. The gate is static.

Reviewed the bare hopper in Blender and both vehicles in Godot from the side, rear and above at close range and strategy distances. Reduced the density of silver highlights, rounded the smallest pickup pile and varied fragment sizes to match the concept. The high walls can obscure a quarter load at low camera angles. At strategy distance the rim and shape remain visible. Load levels represent fractions of gameplay capacity, with no density simulation.

## Runtime and checks

Each mesh has one vertex-coloured surface and no textures. Ground mesh triangle counts are 606, 174 and 116. The hopper uses 4,404 triangles. The selected load adds 5,000–5,088 triangles on pickups or 16,968–17,134 on lorries before Godot mesh LOD. No frame-time benchmark was run.

Godot import and the headless freight, catalogue validation and goods accounting suites passed. Coverage includes four load steps, mixed grades, tapered wall clearance, changing to wool, unloading and wrecks. Capacities remain 60 kg and 1,000 kg. The original bagged pallet is recoverable from the previous revision.
