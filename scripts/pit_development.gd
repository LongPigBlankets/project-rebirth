extends RefCounted

const Elevation = preload("res://scripts/terrain_elevation.gd")

static func deck_height(heights: Dictionary, pit) -> float:
	var orientation := Basis(Vector3.UP, -pit.quarter_turns * PI / 2)
	return Elevation.height_at(heights, pit.world_position() + orientation * Vector3(3, 0, 3))

static func site(heights: Dictionary, pit) -> Dictionary:
	var center: Vector3 = pit.world_position()
	var orientation := Basis(Vector3.UP, -pit.quarter_turns * PI / 2)
	# The east outlet and the receiving tile share this bench datum.
	var deck := deck_height(heights,pit)
	var hillside := false
	var error := ""
	# Leave the house, working strips and southeast outlet above the ground.
	# The taller north and east cut faces can surround a rising hillside.
	for ix in range(-6, 7):
		for iz in range(-8, 9):
			var x := ix * 0.5
			var z := iz * 0.5
			var h := Elevation.height_at(heights, center + orientation * Vector3(x, 0, z)) - deck
			var rim := maxf(x - 2.33, -z - 2.34)
			var cover := smoothstep(0.0, 0.43, rim) * maxf(0.0, 1.72 + .30*x - .40*z)
			if z > 1.75: cover = 0.0
			if h > cover + .025 or h < -.45:
				error = "Keep the cart lane and bulk outlet on a level bench; turn the cut faces uphill."
			if absf(h) > .04: hillside = true
	return {"deck_y": deck, "slope": hillside, "error": error}
