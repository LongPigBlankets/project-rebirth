# Loose silicon and removable ore hopper

Builder self-review of the approved concept. Rebuild with
`./tools/asset-build silicon_freight --output .asset-image/builds/silicon-review --execute`
using a new output directory. The goods exporter also regenerates the loose ground and hand prop by itself.

## Fit and appearance

The hopper replaces the platform, headboard and underframe for all three lorry mesh tiers. Its own frame uses the existing cab, fifth wheel and three rear wheel pairs. The 1.37 m mounts put the floor at 1.51 m. Both the inside floor width (1.716 m) and the upper wall width (2.508 m) grew by 10%. The outside rim is 2.778 m across.

The original three sockets were attached to the flatbed headboard. A braced bar on the front crossmember now receives the existing coils at vehicle-local X coordinates −0.25, −0.06 and 0.13 m, Y 1.555 m and Z −3.741 m. Close-up views from above and either side confirmed the cable ends enter the angled sleeves. The lines and cab share the existing fixed vehicle pose.

The pickup uses the ordinary bed with no additional sides. Checks against the measured arch profile and flared inner walls found no protruding load vertices at any of the four levels. Neither vehicle needs changes to its chassis or collision. The gate is static.

Reviewed the bare hopper in Blender and both vehicles in Godot from the side, rear and above at close range and strategy distances. Reduced the density of silver highlights, rounded the smallest pickup pile and varied fragment sizes to match the concept. The high walls can obscure a quarter load at low camera angles. At strategy distance the rim and shape remain visible. Load levels represent fractions of gameplay capacity, with no density simulation.

## Runtime and checks

Each mesh has one vertex-coloured surface and no textures. Ground mesh triangle counts are 606, 174 and 116. The hopper and frame use 7,952 triangles. The selected load adds 5,000–5,088 triangles on pickups or 18,240–18,508 on lorries before Godot mesh LOD. No frame-time benchmark was run.

Godot import and the headless freight, catalogue validation and goods accounting suites passed. Coverage includes four load steps, mixed grades, tapered wall clearance, flatbed visibility at all three distances, changing to wool, unloading and wrecks. Capacities remain 60 kg and 1,000 kg. The original bagged pallet is recoverable from the previous revision.
