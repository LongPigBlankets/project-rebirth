extends SceneTree
## Standalone feasibility probe. Run against an imported Project Rebirth checkout.
## It never enlarges the game's map or creates a full-size navigation graph.

const Navigation = preload("res://scripts/terrain_navigation.gd")
const CameraRig = preload("res://scenes/camera_rig.tscn")
const Weather = preload("res://scripts/weather.gd")
const WIDTH := 10000
const LENGTH := 20000
const CHUNK := 128
const SEA_INSET := 500.0
const SAMPLE_SEED := 42

func _init() -> void:
	run.call_deferred()

func run() -> void:
	var rig = CameraRig.instantiate()
	root.add_child(rig)
	await process_frame
	var top_center := Vector2(root.get_visible_rect().size.x * 0.5, 0)
	for tilt in [rig.tilt, 0.4]:
		rig.tilt = tilt
		rig.update_camera()
		var ray: Vector3 = rig.camera.project_ray_normal(top_center)
		print("Camera tilt %.2f rad, top-centre elevation %.3f degrees" % [tilt, rad_to_deg(asin(ray.y))])
	rig.free()
	var region := Definitions.valley_region()
	var on_map := region.get_area() - Definitions.NORTHWEST_GAP.get_area() - Definitions.SOUTHEAST_GAP.get_area()
	print("Map bounds %s, %d on-map tiles, %.0f proposed gross tiles" % [
		region, on_map, WIDTH * LENGTH / pow(Definitions.TILE_SIZE, 2)])
	for size in [Vector2i(64,64), Vector2i(128,128), region.size, Vector2i(384,384)]:
		var trials := []
		for trial in range(3):
			trials.append(measure_navigation(size))
		trials.sort_custom(func(a,b): return a.ms < b.ms)
		var median: Dictionary = trials[1]
		print("%s | %.2f ms | %.2f MiB | %.1f bytes/point" % [
			size, median.ms, median.bytes / 1048576.0, float(median.bytes) / (size.x * size.y)])
	var passed := check_edges() and check_weather()
	quit(0 if passed else 1)

func measure_navigation(size: Vector2i) -> Dictionary:
	var before := OS.get_static_memory_usage()
	var start := Time.get_ticks_usec()
	var nav = Navigation.new()
	nav.region = Rect2i(Vector2i.ZERO, size)
	nav.cell_size = Vector2.ONE * Definitions.TILE_SIZE
	nav.update()
	# A single traversable half-step activates the real elevation graph.
	nav.configure({Vector2i(4,6): 0.5})
	var ms := (Time.get_ticks_usec() - start) / 1000.0
	var bytes := OS.get_static_memory_usage() - before
	return {"ms": ms, "bytes": bytes}

# Coordinates below are metres from the proposed northwest corner, east and south
# positive. Translate to these coordinates for sampling only. Keep existing tile IDs.
func phases(seed_value: int, edge: int) -> Array[float]:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value * 101 + edge
	return [rng.randf() * TAU, rng.randf() * TAU, rng.randf() * TAU]

func width(s: float, p: Array[float]) -> float:
	return 125.0 + 46.0 * sin(TAU*s/1720.0+p[0]) + 21.0 * sin(TAU*s/673.0+p[1]) + 8.0 * sin(TAU*s/229.0+p[2])

func shore(z: float) -> float:
	return SEA_INSET + 90.0 * sin(TAU*z/4800.0) + 35.0 * sin(TAU*z/1650.0) + 15.0 * sin(TAU*z/460.0)

func ridge_weight(x: float, z: float, p: Array) -> float:
	# A single 0..1 rise, even in the two eastern corners. Fade out at the sea.
	var north := 1.0 - smoothstep(0.0, width(x,p[0]), z)
	var east := 1.0 - smoothstep(0.0, width(z,p[1]), WIDTH-x)
	var south := 1.0 - smoothstep(0.0, width(x,p[2]), LENGTH-z)
	return maxf(north, maxf(east, south)) * smoothstep(0.0, 350.0, x-shore(z))

func check_edges() -> bool:
	for seed_value in [SAMPLE_SEED, 43, 44, 45, 46, 47, 48, 49]:
		var p := [phases(seed_value, 0), phases(seed_value, 1), phases(seed_value, 2)]
		var lo := INF
		var hi := -INF
		for edge in range(3):
			var span := LENGTH if edge == 1 else WIDTH
			var repeat := phases(seed_value, edge)
			for s in range(span+1):
				var w := width(s, p[edge])
				lo = minf(lo, w)
				hi = maxf(hi, w)
				if w < 50.0 or w > 200.0 or w != width(s, repeat):
					push_error("Width range or seed replay failed.")
					return false
		for z in range(0,LENGTH+1,2):
			if ridge_weight(shore(z), z, p) != 0.0 or ridge_weight(WIDTH, z, p) != 1.0:
				push_error("Coast or eastern corner check failed.")
				return false
		# Reconstruct each shared north-edge sample from adjacent chunk origins.
		for boundary in range(CHUNK, WIDTH, CHUNK):
			for z in range(0,202,2):
				var left := ridge_weight((boundary-CHUNK)+CHUNK, z, p)
				var right := ridge_weight(boundary+0, z, p)
				if left != right or left < 0.0 or left > 1.0:
					push_error("Inconsistent shared sample.")
					return false
		print("Seed %d | %.2f to %.2f m | phases %s" % [seed_value, lo, hi, JSON.stringify(p)])
	return true

func check_weather() -> bool:
	var samples := 0
	var wet_samples := 0
	for seed_value in [0, 5, 42, 123456]:
		for tick in range(35*24*4):
			var hours := tick * 0.25
			var cover := Weather.cover(hours, seed_value)
			var rain := Weather.rain(hours, seed_value)
			var wetness := Weather.wetness(hours, seed_value)
			if minf(cover,minf(rain,wetness)) < 0.0 or maxf(cover,maxf(rain,wetness)) > 1.0 or (rain > 0 and cover < 1.0):
				push_error("Invalid weather input at %.2f h" % hours)
				return false
			samples += 1
			if rain > 0: wet_samples += 1
	print("Weather inputs | %d samples | %d rainy, all under full cover" % [samples, wet_samples])
	return true
