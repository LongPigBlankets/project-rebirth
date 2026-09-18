extends Node3D
## Five authored 3D frames, one rendered flame mesh, independent of sim speed.
const MODEL=preload("res://assets/buildings/campfire/campfire.glb")
const FRAME_SECONDS=0.12
const FRAME_COUNT=5
const RANGES={"Campfire_near":Vector2(0,30),"Campfire_medium":Vector2(30,75),"Campfire_far":Vector2(75,0)}
const INTENSITY=[1.0,1.05,1.10,1.02,.96]
static var stone:StandardMaterial3D
static var timber:StandardMaterial3D
static var flame_material:ShaderMaterial
var frames:Array[Mesh]=[]
var flame:=MeshInstance3D.new()
var glow:=OmniLight3D.new()
var frame_index:int=-1
var phase:float=0
var burning:=true
var on_screen:=false

static func rock_material() -> StandardMaterial3D:
	if stone!=null: return stone
	stone=StandardMaterial3D.new(); stone.resource_name="Campfire_Stone"
	stone.albedo_texture=preload("res://assets/terrain/rock_color.png")
	stone.albedo_color=Color(.68,.66,.62); stone.roughness=.98
	stone.vertex_color_use_as_albedo=true
	stone.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return stone
static func wood_material() -> StandardMaterial3D:
	if timber!=null: return timber
	timber=preload("res://scripts/workshop_factory.gd").wood_material().duplicate()
	timber.resource_name="Campfire_Wood"; timber.albedo_color=Color(.40,.34,.28)
	return timber
static func fire_material() -> ShaderMaterial:
	if flame_material==null:
		flame_material=ShaderMaterial.new(); flame_material.shader=preload("res://shaders/campfire_flame.gdshader")
	return flame_material
func _init(seed:int=0) -> void:
	name="DetailedCampfire"
	var imported:Node3D=MODEL.instantiate(); imported.name="Firepit"; add_child(imported)
	frames.resize(FRAME_COUNT)
	for mesh:MeshInstance3D in imported.find_children("*","MeshInstance3D",true,false):
		if str(mesh.name).begins_with("Flame_frame_"):
			var index:=int(str(mesh.name).trim_prefix("Flame_frame_"))
			frames[index]=mesh.mesh
			mesh.get_parent().remove_child(mesh); mesh.free()
		else:
			for i in range(mesh.mesh.get_surface_count()):
				match mesh.mesh.surface_get_material(i).resource_name:
					"Campfire_Stone": mesh.set_surface_override_material(i,rock_material())
					"Campfire_Wood": mesh.set_surface_override_material(i,wood_material())
			var limits:Vector2=RANGES[str(mesh.name)]
			mesh.visibility_range_begin=limits.x; mesh.visibility_range_end=limits.y
			mesh.visibility_range_begin_margin=2 if limits.x>0 else 0
			mesh.visibility_range_end_margin=2 if limits.y>0 else 0
	flame.name="Flame"; flame.material_override=fire_material()
	flame.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(flame)
	glow.name="Firelight"; glow.position=Vector3(0,.85,0)
	glow.light_color=Color("ffac55"); glow.omni_range=Definitions.CAMPFIRE_RADIUS
	glow.shadow_enabled=false; flame.add_child(glow)
	var notifier:=VisibleOnScreenNotifier3D.new(); notifier.name="AnimationVisibility"
	notifier.aabb=AABB(Vector3(-1,0,-1),Vector3(2,1.5,2)); add_child(notifier)
	notifier.screen_entered.connect(func(): on_screen=true; set_process(burning))
	notifier.screen_exited.connect(func(): on_screen=false; set_process(false))
	phase=posmod(seed,FRAME_COUNT)*FRAME_SECONDS
	show_frame(posmod(seed,FRAME_COUNT)); set_process(false)
func set_burning(value:bool) -> void:
	if burning==value: return
	burning=value; flame.visible=value
	set_process(burning and on_screen)
func show_frame(index:int) -> void:
	index=posmod(index,FRAME_COUNT)
	if index==frame_index: return
	frame_index=index; flame.mesh=frames[index]; glow.light_energy=1.3*INTENSITY[index]
func advance_animation(delta:float) -> void:
	if not burning or delta<=0: return
	phase=fposmod(phase+delta,FRAME_COUNT*FRAME_SECONDS)
	show_frame(floori((phase+0.0000001)/FRAME_SECONDS))
func _process(delta:float) -> void:
	advance_animation(delta)
