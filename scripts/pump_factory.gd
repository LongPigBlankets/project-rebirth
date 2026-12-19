extends RefCounted
## Shared opaque body and moving-part LODs. Trough water is visual only, never an inventory buffer.
const MODEL=preload("res://assets/buildings/pump/hand_water_pump.glb")
const RANGES={"Pump_near":Vector2(0,35),"Pump_medium":Vector2(35,85),"Pump_far":Vector2(85,0)}
const GRIP_HEIGHT=1.08
const GRIP_DIAMETER=0.065
static var paint:ShaderMaterial
static func paint_material() -> ShaderMaterial:
	if paint!=null: return paint
	paint=ShaderMaterial.new(); paint.resource_name="Pump_Painted_Timber"
	paint.shader=preload("res://shaders/painted_timber.gdshader")
	paint.set_shader_parameter("timber_color",preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Color.png"))
	paint.set_shader_parameter("timber_normal",preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Normal.png"))
	paint.set_shader_parameter("timber_roughness",preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Roughness.png"))
	return paint
static func create() -> Node3D:
	var pump:Node3D=MODEL.instantiate()
	pump.name="DetailedWaterPump"
	configure(pump)
	var outlet:=Marker3D.new()
	outlet.name="Port_water_out"
	outlet.position=Vector3(2,.35,1)
	pump.add_child(outlet)
	return pump
static func configure(node:Node) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			match node.mesh.surface_get_material(i).resource_name:
				"Pump_Timber": node.set_surface_override_material(i,preload("res://scripts/workshop_factory.gd").wood_material())
				"Pump_Painted_Timber": node.set_surface_override_material(i,paint_material())
		var limits:Vector2=RANGES["Pump_" + str(node.name).get_slice("_", 1)]
		node.visibility_range_begin=limits.x; node.visibility_range_end=limits.y
		node.visibility_range_begin_margin=2 if limits.x>0 else 0
		node.visibility_range_end_margin=2 if limits.y>0 else 0
		node.visibility_range_fade_mode=GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	for child in node.get_children(): configure(child)
