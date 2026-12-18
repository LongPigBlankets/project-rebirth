extends Node3D
## Real-time recipe-start effects. Each active building draws one cutout with a shared atlas.
const FRAMES = preload("res://assets/effects/operation_frames.png")
const SHADER = preload("res://shaders/operation_frames.gdshader")
const DURATION := 3.5
const PISTON_THROW := .26
enum {SMOKE, STEAM, DUST, COAL, EMBERS, WATER, SHAVINGS, TOOL, ORE}

# Atlas row, local emission point, width/height in metres. The origin is the lower edge.
const KITCHEN_SMOKE := [SMOKE, Vector3(-.83,3.60,-.6), Vector2(1.3,1.8)]
const PROFILES = {
	"kiln": [SMOKE, Vector3(0,3.88,0), Vector2(1.7,2.3)],
	"improvised_kitchen": KITCHEN_SMOKE,
	"kitchen": KITCHEN_SMOKE,
	"food_hall": KITCHEN_SMOKE,
	"boiler": [SMOKE, Vector3(1.98,3.92,.52), Vector2(1.8,2.4)],
	"coking_furnace": [SMOKE, Vector3(-2.7,5.07,-1.05), Vector2(2,2.7)],
	"furnace": [EMBERS, Vector3(2,.58,1.85), Vector2(1.35,1.3)],
	"heat_source": [EMBERS, Vector3(0,.83,-2.02), Vector2(1.1,1.15)],
	"process_chamber": [SMOKE, Vector3(2.05,3.91,-2.05), Vector2(1.9,2.5)],
	"carbon_feeder": [COAL, Vector3(0,3.30,0), Vector2(1.8,1.65)],
	"casting_mould": [EMBERS, Vector3(0,.43,.27), Vector2(.95,.95)],
	"cooling": [STEAM, Vector3(0,.95,-1.95), Vector2(1.25,1.65)],
	"pump": [WATER, Vector3(0,.48,.82), Vector2(.74,.60)],
	"workshop": [TOOL, Vector3(-2.25,1.09,2.45), Vector2(.86,.88)],
	"advanced_workshop": [TOOL, Vector3(-1.75,1.33,-.25), Vector2(.86,.88)],
	"digsite": [DUST, Vector3.ZERO, Vector2(1.6,1.5)],
}

var seen: Dictionary = {}
var active: Dictionary = {}

func sync(b, visual: Node3D, delta: float) -> void:
	var serial: int = b.operation_starts
	if serial != int(seen.get(b.id, 0)):
		seen[b.id] = serial
		stop(b.id)
		if b.operation_working and PROFILES.has(b.kind) and b.current_recipe!="butcher_wild_game":
			start(b, visual)
	if not active.has(b.id): return
	if not b.operation_working or not b.enabled or b.mode != "production" or b.hp <= 0 or b.condition <= 0 or b.under_construction:
		stop(b.id)
		return
	var clip: Dictionary = active[b.id]
	clip.age = minf(DURATION, float(clip.age) + delta)
	if clip.age >= DURATION:
		stop(b.id)
		return
	if clip.visual_id != visual.get_instance_id():
		# Construction or a layout change can rebuild every building mesh mid-stroke.
		bind_parts(clip, visual, b.kind)
	var pose: float = 19.0 * clip.age / DURATION
	clip.material.set_shader_parameter("pose", pose)
	if not clip.parts.is_empty():
		apply_stroke(clip, lerpf(stroke(floorf(pose)/19.), stroke(ceilf(pose)/19.), pose - floorf(pose)))

func start(b, visual: Node3D) -> void:
	var profile: Array = PROFILES[b.kind]
	var row: int = profile[0]
	var anchor: Vector3 = profile[1]
	if b.kind in Definitions.KITCHENS:
		anchor.x += Definitions.kitchen_hearths(b.kind)[0]
	elif b.kind == "boiler":
		var stack := visual.find_child("Chimney_tip", true, false) as Node3D
		if stack != null: anchor = visual.to_local(stack.global_position)
	elif b.kind == "casting_mould":
		anchor.x = preload("res://scripts/casting_model.gd").SLOT_X[posmod(b.operation_batch,3)]
	elif b.kind == "furnace" and b.furnace_layout == 1:
		anchor.x = 0
	elif row == TOOL:
		if b.current_recipe == "bottle_water":
			row = WATER
		elif b.current_recipe == "tan_leather":
			row = SHAVINGS
	var quad := QuadMesh.new()
	quad.size = profile[2]
	quad.center_offset.y = quad.size.y * .5
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("frames", FRAMES)
	material.set_shader_parameter("row", row)
	material.set_shader_parameter("ember_light", .9 if row == EMBERS else 0.)
	var sprite := MeshInstance3D.new()
	sprite.mesh = quad
	sprite.material_override = material
	sprite.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sprite.extra_cull_margin = quad.size.x
	add_child(sprite)
	sprite.global_position = visual.to_global(anchor)
	if b.kind == "digsite":
		var plot: int = b.operation_plot
		var patch: Rect2 = preload("res://scripts/frontier.gd").PATCH
		sprite.global_position = Vector3(patch.position.x + .5 + plot % 10, b.operation_floor, patch.position.y + .5 + floori(plot / 10.0))
	var clip := {"sprite": sprite, "material": material, "age": 0.0}
	bind_parts(clip, visual, b.kind)
	active[b.id] = clip

static func stroke(phase: float) -> float:
	# Two excursions through the authored rest pose, sampled at the atlas frame rate.
	return pow(sin(phase * TAU), 2)

func bind_parts(clip: Dictionary, visual: Node3D, kind: String) -> void:
	clip.visual_id = visual.get_instance_id()
	clip.parts = {}
	var names: Array = ["LeverAssembly", "Piston"] if kind == "pump" else []
	for part_name: String in names:
		var part := visual.find_child(part_name, true, false) as Node3D
		if part != null:
			clip.parts[part_name] = {"node": part, "rest": part.transform}

func apply_stroke(clip: Dictionary, amount: float) -> void:
	for part_name in clip.parts:
		var part: Dictionary = clip.parts[part_name]
		if not is_instance_valid(part.node): continue
		var pose: Transform3D = part.rest
		match part_name:
			"LeverAssembly":
				pose.basis = pose.basis.rotated(Vector3.RIGHT, deg_to_rad(17.) * amount)
			"Piston":
				pose.origin.y -= sin(deg_to_rad(17.) * amount) * PISTON_THROW
		part.node.transform = pose

func stop(id: int) -> void:
	if active.has(id):
		apply_stroke(active[id], 0.)
		active[id].sprite.hide()
		active[id].sprite.queue_free()
		active.erase(id)

func prune(buildings: Dictionary) -> void:
	for id in seen.keys():
		if not buildings.has(id):
			stop(id)
			seen.erase(id)
