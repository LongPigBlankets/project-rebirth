# Water appearance and obstacle study

The shared game/lab renderer now reconstructs irregular banks from the authoritative height field, shows the bed through shallow water, and uses current-driven ripple normals, depth absorption, local froth and scene reflection probes. Lakes and impounded water retain only small wind ripples when measured currents are low. A fine residual surface-wave simulation now displaces the mesh as well as shading it. It does not change conserved hydraulic volume or dam head.

Run `./tools/water-lab --appearance` for the interactive study. Choose a river, reservoir, rain-fed lake or imaginary outlet. Orbit and zoom, toggle measured-current arrows, and stop/resume effluent while clean outlet water continues flushing. The HTML comparison contains actual Godot captures and motion clips, not concept images.

## Geometry and rendering boundaries

Natural shoreline reconstruction interpolates within half a cell and adds bounded lateral variation (14% of cell width). Gameplay uses the original cell depths and wet/dry threshold. Steep cell-to-cell cliffs (over 2.5 m), dam faces and building foundations keep their discrete elevations; smoothing does not cross structural barriers. The review river uses 1 m cells, the game corridor 2 m cells. This is presentation refinement, not extra simulation resolution.

Water uses opaque screen-colour refraction with a foreground-depth guard, depth-dependent transmission, and one regional reflection probe excluding the water itself. A single probe avoids visible boundaries between reflection zones on continuous water. Sky is visible to the probe. The probe recaptures on terrain changes and periodically, rather than rerendering the entire world every frame. It provides approximate local reflections, not exact planar mirrors or ray tracing. Small wave normals and displaced geometry animate between hydraulic updates and stop when simulation time stops. Reflection-probe ambient lighting is disabled so probe bounds do not change surrounding terrain brightness.

Godot Compatibility supports reflection probes but not screen-space reflections: [Godot renderer documentation](https://docs.godotengine.org/en/4.6/tutorials/rendering/renderers.html). No renderer switch is required.

## Obstacles and pollution

The review river's three boulders occupy raised bed cells. Its fallen branch jam occupies five one-metre barrier faces with a crest matching the piled wood; water can divert around or overtop it. This models a lodged jam, not a floating branch or resolved flow through individual twigs. The solver supplies the changed currents and local shear; foam shading consumes that mixing signal. The existing solver does not resolve turbulent vortices or full momentum advection.

The imaginary outlet adds **150 L/s** to the water budget. Separate comparison runs inject 0.10, 0.22 or 0.65 kg/m³ of the conserved pollutant tracer, respectively labelled polluted water, wastewater and red mud. These are illustrative loads and colour presets, not measured industrial discharge specifications. Mass advects through the same donor-limited fluxes as water and leaves through drains or extraction. Source rates, concentration and pollutant budgets survive save/load; old saves load with no effluent source.

The three outlet runs each use one tracer. Species mixing, wastewater treatment, toxicity, red-mud settling/rheology and persistent deposits are not implemented here. The game uses the shared water renderer and existing pollution transport; these imaginary sources and obstacle arrangements are isolated review fixtures, not new factory emissions or world-generation content.

Natural sediment remains visually subtle, with haze starting at 150 mg/L. Strong olive/grey/orange-red colours are reserved for pollution.

## Verification

Targeted checks cover source mass and water accounting, advection, stopping emissions, deterministic save/load, malformed sources, old-save migration, bounded shoreline reconstruction, clipping, obstacle routing, calm basins and all three declared outlet loads. Existing water, quality, game and gameplay suites are also rerun. The appearance validation receipt records captures, timings and source hashes.

Mesh rebuild and simulation-step timings in the review are CPU timings on the local machine. The motion log reports capture render/refresh timings separately; it is not a general gameplay FPS benchmark. The game still needs profiling at wider map coverage and more machinery before increasing the simulated region.

## River motion revision

`water_surface_motion.gd` runs a damped wave equation on a grid with twice the hydraulic resolution (0.5 m in the study, 1 m in the game corridor). Current shear excites wave packets; closed barrier faces and dry banks reflect them. Residual heights are bounded to 9 cm and 16% of local depth, and fade out at the shoreline. The surface mesh is subdivided to support displacement. Shorter current-advected ripples add reflection and refraction detail without changing hydraulic head.

Foam is now a persistent coverage field, carried by measured velocity, renewed in turbulent areas and decaying over several seconds. It no longer consists only of noise appearing independently in each frame. The surface layer has a bounded per-frame step budget and retains its backlog. Cached input fields and meshes avoid resampling or rebuilding unchanged hydraulic state.

This remains a small-wave presentation simulation driven by the conservative hydraulic solver. Wave motion does not feed back into turbine power or model breaking-wave momentum, boat wakes or splashes as three-dimensional liquid. The review videos now use 24 fps and include the same clear river, calm lake and polluted outlet at simulated speed. New checks verify propagation, damping, downstream foam transport, dam blocking, drying, calm-water amplitude, pause and retained time.
