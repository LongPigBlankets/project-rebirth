# Crude & Vacuum Distillation · TL4 concept

This Petroleum Refinery attachment specialises in five crude cuts and vacuum separation. Both refinery grades use the same bay. Two working orders gain 50% speed when matched. Keep recipe yields and grades unchanged. The bare refinery retains all six jobs.

## Process and scale

The [EIA process description](https://www.eia.gov/todayinenergy/detail.php?id=9130) explains why the heavy atmospheric bottoms enter the vacuum column. Route crude through the exchanger train and fired heater to the slender atmospheric column. Return reflux from its overhead receiver. Carry heavy bottoms through a reheating coil to the wider vacuum vessel. Route its overhead to [steam ejectors and intercondensers](https://graham-mfg.com/wp-content/uploads/2023/02/operating_vacuum_distillation_ejector_system.pdf). Keep steam and cooling services distinct from the product rack.

- Use the same rectangular 40 × 60 m slab (2,400 m², 20 × 30 tiles), centred origin, grade at Z 0, maximum height 40 m including overheads. Front faces −Y. The outer side is −X.
- Reserve four operator positions, access from the front aisle, valve handles around 1.1 m, and clear paths under racks. Give elevated platforms stairs or caged ladders and railings.
- Reuse the existing 4 × 6 m covered station at +X, five flush service connections centred at X 20 m, Z 1.52 m, Y −2.114, −1.057, 0, 1.057 and 2.114 m. Pipe radius 0.296 m. Mirror by placement rotation. These represent core services, not extra player inputs.
- Insulated shell courses, satin silver heads, restrained teal bands, graphite steelwork, oxide heater panels, yellow guardrails, aged concrete and drains. Support pipes, skirts and exchanger saddles. Open plant with no office windows or enclosed hall. Drain the corrugated station canopy away from the flanges.
- Plan running fan rotors, feed pump couplings and burner glow. Keep the six-fan cooler, material channels and grouped meshes within the Cracking & Coking model budget. Verify the four sockets, LODs, port heights and coverage in Blender and Godot after concept selection.
- Reference the approved sibling [Cracking & Coking](../../../../../../../art_source/industrial_cores/large/oil_bays/cracking_coking.png). Exclude coke cutting frames, kilns and gas reforming cells.

Two owner-requested built-in ImageGen studies from the same elevated front-right three-quarter camera. A places the two columns abreast behind the exchangers. B staggers the towers along a central raised pipe rack. Layout B selected. The [colour revision](layout-b-green.png) is the current reference for modelling.

## Colour revision

Use dark forest green on both cylindrical tiers of the vacuum tower with one yellow stripe above the stepped shoulder and two below it. Keep the silver head and shoulder, charcoal skirt and yellow rails. Reverse the colours on the rear horizontal drum and front-right pair of exchanger shells. Leave the bolted caps silver and retain the pale atmospheric column with teal bands.

## Blender review

The editable [G1 attachment](../../../../../../../art_source/industrial_cores/large/oil_bays/distillation.blend) follows the approved B layout. Its 519,000 source triangles fit within 40 × 60 × 39.2635 m. The model adds braces for the overhead lines and raised condenser, service galleries by the exchangers and a separate view of the heater. The front-right camera retains the reference angle.

The four-second preview loops frames 1–96 at 24 fps. The six cooler rotors and four pump couplings moved and returned to their initial transforms at frame 97. The burner ports have a separate glow track.

The [staged Godot views](index.html#fit) use the core's existing 20 × 30 tile attachment layout. The five flange face centres matched the service markers and aligned with both grades at every socket and quarter-turn. Maximum placement error was 0.037 mm rounded up. The installed model passed production, recipe speed, animation and port alignment checks on both core grades.
