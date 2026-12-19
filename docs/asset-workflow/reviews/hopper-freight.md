# Loose pickup and hopper loads

Builder self-review of seven materials using the approved silicon hopper. Run
`./tools/asset-build hematite_freight --output .asset-image/builds/hematite-review --execute`
with a fresh output directory. Substitute any ID below for `hematite`. Each editable scene
contains both vehicles' four fill meshes. Only the full lorry layer is visible initially.

| Good ID | Identifying features |
|---|---|
| hematite | Red oxide faces, dark seams and ochre chips |
| slag | Pitted charcoal clinker with blue-green glass and amber flecks |
| ferrochrome | Angular silver fractures over blue-grey faces |
| ferromanganese | Muted violet-grey briquettes with rounded edges |
| scrap | Oxidised torn sheets, flanged sections and hollow pipe |
| alloy_scrap | Machined collars, gear segments and cut billets in steel and brass |
| broken_glass | Thin pointed aqua shards with frosted highlights |

## Fit and appearance

The pickup uses the measured bed centre and wheel arch profile. All exported
vertices cleared the arches and stayed inside the sloped hopper walls at each
quarter. The lorry reuses the silicon frame, cable connections and wheel positions.
Loads use the existing payload fractions, with no density calculation or change to
the 60 kg and 1,000 kg capacities. Hand, ground and small cart models are unchanged.

Reviewed the pickup exports in background Blender and compared both vehicles at
four levels in Godot. At low fills the hopper rim obscures part of the load.
Removed oversized bottle necks that resembled alloy collars and reduced the
brightness and frequency of the brass rings. Glass uses opaque coloured faces
to avoid sorting overlapping shards. The starting camp render shows a full pickup
and a half-full lorry carrying metal scrap.

## Runtime checks

One vertex-coloured surface per fill with automatic mesh LOD. The authored
pickup fills use 4,194–8,094 triangles and the lorry fills 12,670–24,240.
The active fill loads on demand. Frame time and packaged builds were not tested.
Freight, catalogue validation, goods accounting and installed goods render tests
passed, including mixed grades, visibility of the flatbed at all three distances,
switching to wool, unloading and wrecks.
