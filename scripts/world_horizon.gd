extends Node3D
## Camera-centred grids keep the render cost independent of the world's area.
const Extent=preload("res://scripts/world_extent.gd")
const Swash=preload("res://scripts/swash.gd")
const APRON:=Rect2i(-270,-150,504,504)
const PATCH:=512
var land:=ShaderMaterial.new()
var sea:=ShaderMaterial.new()
var ground:MeshInstance3D
var water:MeshInstance3D
var swash:=Swash.new()
var edits:Dictionary={}
var scenery:=preload("res://scripts/outer_scenery.gd").new()
var origin:=Vector2i.MAX
var last_seconds:=-1.0
var elapsed_seconds:=0.0

func _surface(label:String,material:ShaderMaterial,steps:int) -> MeshInstance3D:
	var surface:=MeshInstance3D.new()
	var mesh:=PlaneMesh.new()
	mesh.size=Vector2(2.0,2.0)
	mesh.subdivide_width=steps-1
	mesh.subdivide_depth=steps-1
	surface.name=label
	surface.mesh=mesh
	surface.material_override=material
	surface.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Vertex shaders work directly in world coordinates.
	surface.custom_aabb=AABB(Vector3(-10000,-32,-15000),Vector3(20000,320,30000))
	add_child(surface)
	return surface

func build(heights:Dictionary) -> void:
	add_child(scenery)
	land.shader=preload("res://shaders/outer_land.gdshader")
	land.set_shader_parameter("edge_phase",Extent.phases)
	land.set_shader_parameter("grass",preload("res://assets/terrain/meadow_meadow_color.png"))
	land.set_shader_parameter("straw",preload("res://assets/terrain/meadow_dry_color.png"))
	land.set_shader_parameter("granite",preload("res://assets/terrain/rock_color.png"))
	land.set_shader_parameter("sand",preload("res://assets/terrain/riverbed_color.png"))
	ground=_surface("OuterTerrain",land,512)
	sea.shader=preload("res://shaders/western_sea.gdshader")
	sea.set_shader_parameter("ripples",preload("res://assets/water/water_normal.png"))
	sea.set_shader_parameter("foam",preload("res://assets/water/water_foam.png"))
	water=_surface("WesternSea",sea,352)
	water.visible=false
	set_edits(heights)

func set_edits(heights:Dictionary) -> void:
	edits.clear()
	for tile in heights:
		if not APRON.has_point(tile):
			edits[tile]=float(heights[tile])-Extent.level(tile)
	origin=Vector2i.MAX
	land.set_shader_parameter("delta_origin",Vector2(50000,50000))

func sync(elapsed:float) -> void:
	elapsed_seconds=elapsed
	if water==null or not water.visible: return
	var seconds:=elapsed/Definitions.GAME_SECONDS_PER_REAL_SECOND
	if seconds==last_seconds: return
	last_seconds=seconds
	var waves:=swash.sample(seconds)
	sea.set_shader_parameter("swell",waves)
	land.set_shader_parameter("primary",waves[0])
	sea.set_shader_parameter("drift",Vector2(fposmod(seconds*0.044,1.0),fposmod(seconds*0.009,1.0)))

# When all four rays stay inside the valley down to below the riverbed,
# skip drawing the entire outer grid, including its displacement work.
func _inside_apron(camera:Camera3D) -> bool:
	var area:=Rect2(Vector2(APRON.position)*2.0,Vector2(APRON.size)*2.0)
	var eye:=camera.global_position
	if not area.has_point(Vector2(eye.x,eye.z)): return false
	var screen:=camera.get_viewport().get_visible_rect()
	for i in 4:
		var screen_pos:=screen.position+screen.size*Vector2(i%2,i/2)
		var ray:=camera.project_ray_normal(screen_pos)
		if ray.y>=-0.001: return false
		var p:=eye-ray*((eye.y+16.0)/ray.y)
		if not area.has_point(Vector2(p.x,p.z)): return false
	return true

func _process(_delta:float) -> void:
	var camera:=get_viewport().get_camera_3d()
	if camera==null or water==null: return
	var p:=camera.global_position
	RenderingServer.global_shader_parameter_set("cloud_eye",p)
	# Aim the high-detail area slightly ahead of the lens for oblique views.
	var focus:=p-camera.global_basis.z*clampf(p.y/maxf(0.1,camera.global_basis.z.y),0.0,700.0)
	ground.visible=not _inside_apron(camera)
	scenery.visible=ground.visible
	if scenery.visible: scenery.follow(focus)
	water.visible=p.x-camera.far < -4340.0
	if water.visible: sync(elapsed_seconds)
	if edits.is_empty(): return
	# Only edited pads near the viewer need texels. The procedural base is
	# evaluated on the GPU, including under the bilinearly filtered deltas.
	var centre:=Vector2i(floori(focus.x/256.0),floori(focus.z/256.0))*128
	var corner:=centre-Vector2i(192,192)
	if origin==corner: return
	origin=corner
	var image:=Image.create(PATCH,PATCH,false,Image.FORMAT_RF)
	var area:=Rect2i(origin+Vector2i.ONE,Vector2i(PATCH-2,PATCH-2))
	for tile in edits:
		if area.has_point(tile):
			image.set_pixel(tile.x-origin.x,tile.y-origin.y,Color(edits[tile],0,0))
	land.set_shader_parameter("delta_origin",Vector2(origin)*2.0)
	land.set_shader_parameter("delta_map",ImageTexture.create_from_image(image))
