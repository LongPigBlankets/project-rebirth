# Loose pickup and hopper loads, second set

Builder self-review of twelve materials using the existing hopper and pickup.
To rebuild one material in a fresh directory, run
`./tools/asset-build coal_freight --output .asset-image/builds/coal-review --execute`.
Replace `coal` with any ID below. Each editable scene supplies one small pile
and four load levels per vehicle.

| Good ID | Identifying features |
|---|---|
| coal | Metallurgical Coal with warm dark lumps with dull shale seams |
| fuel_coal | Blue-black fractured faces and sharp highlights |
| charcoal | Long, splintered pieces of charred wood |
| coke | Pitted grey lumps with lighter rims |
| limestone | Chunky cream and ochre blocks |
| bog_iron_oxide | Rust-coloured nodules with dark cavities |
| dirt | Continuous soil mounds with mottled shading and fine grains |
| clay | Terracotta flakes and broken chunks |
| spoil | Broken grey rock mixed with earth |
| sand | Soft golden ridges with scattered grains |
| gypsum | Long, pale crystalline blades |
| waste_metal | Thin curled shavings in mixed metallic shades |

## Fit and appearance

Reviewed full pickups in background Blender and the installed loads in Godot.
All 96 vehicle meshes clear the pickup wheel arches or the sloping hopper walls
at their respective fill levels. Low loads are easiest to see from above.
The camp capture pairs a pickup carrying coal with a lorry carrying clay.

Ground piles scale with the cube root of quantity, capped at 27 units like silicon.
Hands and small carts reuse the small pile. The vehicle meshes represent quarters
of the existing 60 kg and 1,000 kg payloads. Grades share the same meshes.
The displayed volumes do not simulate material density.

## Checks

The small piles use 378–2,074 triangles, pickup loads 3,624–9,364 and lorry
loads 10,998–26,306 before automatic LOD. Freight, catalogue validation,
goods accounting and installed goods render tests passed. Frame time and
packaged builds were outside this review.
