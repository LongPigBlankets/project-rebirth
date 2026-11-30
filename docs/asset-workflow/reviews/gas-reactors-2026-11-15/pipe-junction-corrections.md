# Gas reactor pipe-junction correction — 2026-11-15

Owner feedback: “check the pipes joining the different structures. they dont merge right”. This revision corrects the staged Blender assets; it does not authorize installation.

The previous review missed several geometric issues. Tight route segments made the shared quadratic bend helper shrink its fillets below the pipe radius. Some flange discs sat inside those bends. Cooler entries approached the casing tangentially, sloped transfer valves stayed world-aligned, and a drain branch targeted a waypoint removed by rounding.

The family builder now uses explicit nozzle seats and flange faces, axial pipe approaches, and true circular tangent elbows for main pipes. The minimum centreline bend radius is 1.5 times the outside pipe radius. Each nozzle keeps at least 55 mm of straight pipe beyond its flange face before a bend. Routes that cannot fit these constraints fail the build. Small routing jogs were removed; global pipe helpers and other asset families were not changed.

G1 has four properly seated exchanger connections, distinct head entry clear of the manway, a vertical knockout takeoff, and drain/relief tees on straight headers. G2 has separated catalyst routes, valve bodies and collars aligned with their slopes, normal reactor/regenerator nozzles, and separate air/product/feed lanes. Its front support bay retains all four columns and uses portal ties and high knee braces around the regenerated-transfer nozzle; a separate mesh audit confirms clearance from the frame. G3 has normal cooler-header connections, seated recuperator and package nozzles, a relief lane clear of the closure and gantry, and separated low gas/liquid/recycle lines. Its existing grey trim-cooler enclosure is modestly taller to preserve the required close-view accent coverage (3.57%); the original red collar is retained.

The saved-source audit checks 45 equipment neck-to-shell joins, six intended tee joins, 140 constrained circular elbows, and unintended intersections between the checked process pipes and their flange/nozzle meshes. All 18 bounded ladder approach/exit checks also pass. These checks do not certify hidden flow bores, arbitrary plant clearances or a working pressure process. Godot validation and installation remain separate, pending steps.

See `blender-review.json` for exact sources, hashes, render paths and the independent focused review. The earlier 2026-11-14 appearance review is superseded for these junctions.
