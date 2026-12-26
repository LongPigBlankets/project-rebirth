extends SceneTree
## Photographs every placeable building's own model on a clear background for the construction strip
## (scripts/build_catalog.gd), as assets/ui/buildings/<kind>.webp. Needs a window:
##   AGENT_GODOT_WINDOW=1 godot --path . -s tools/building_pictures.gd [-- kind kind ...]
## then `godot --headless --import`. Run it again after a building's model changes.
const OUT:="res://assets/ui/buildings/"
const SIZE:=Vector2i(300,200)
const BATCH:=24
var app
var stage:SubViewport
var camera:Camera3D
func _init() -> void: run.call_deferred()
func run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(640,400)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	build_stage()
	var kinds:Array=OS.get_cmdline_user_args()
	if kinds.is_empty():
		for kind in Definitions.BUILDINGS:
			if Definitions.BUILDING_TYPES[kind].get("placeable",true): kinds.append(kind)
	var w:WorldState=app.simulation._world
	var empty:Array=[]
	for start in range(0,kinds.size(),BATCH):
		var batch:Array=kinds.slice(start,start+BATCH)
		# Straight into the list: nothing here has to be a legal site.
		w.buildings.clear()
		for i in batch.size():
			var b:=BuildingData.new()
			b.id=5000+start+i; b.kind=batch[i]; b.tile=Vector2i(40+(i%6)*9,40+(i/6)*9)
			w.buildings.append(b)
		app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		for i in batch.size():
			var node:Node3D=app.view.building_nodes.get(5000+start+i)
			if node==null: empty.append(batch[i]); continue
			var model:Node3D=node.get_child(0)
			model.reparent(stage,false); model.position=Vector3.ZERO
			if not await photograph(model,batch[i]): empty.append(batch[i])
			model.free()
	print("BUILDING_PICTURES %d taken, none for %s"%[kinds.size()-empty.size(),empty])
	quit()
func build_stage() -> void:
	stage=SubViewport.new(); stage.own_world_3d=true; stage.transparent_bg=true
	stage.size=SIZE*3; stage.msaa_3d=Viewport.MSAA_4X; stage.render_target_update_mode=SubViewport.UPDATE_ALWAYS
	root.add_child(stage)
	var sky:=WorldEnvironment.new(); sky.environment=Environment.new()
	sky.environment.background_mode=Environment.BG_CLEAR_COLOR
	sky.environment.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	sky.environment.ambient_light_color=Color("c9d4dc"); sky.environment.ambient_light_energy=.75
	sky.environment.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	# Polished metal needs a sky to mirror, or it turns black.
	var mirrored:=ProceduralSkyMaterial.new(); mirrored.sky_top_color=Color("789caf"); mirrored.sky_horizon_color=Color("ced7d7"); mirrored.ground_horizon_color=Color("b3b9b4"); mirrored.ground_bottom_color=Color("3b403a"); mirrored.sky_energy_multiplier=1.45; mirrored.ground_energy_multiplier=1.4
	sky.environment.sky=Sky.new(); sky.environment.sky.sky_material=mirrored; sky.environment.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	stage.add_child(sky)
	for lamp in [[Vector3(-48,-38,0),1.5,true],[Vector3(-25,120,0),.45,false]]:
		var sun:=DirectionalLight3D.new(); sun.rotation_degrees=lamp[0]; sun.light_energy=lamp[1]
		sun.light_color=Color("fff1dc"); sun.shadow_enabled=lamp[2]; stage.add_child(sun)
	camera=Camera3D.new(); camera.projection=Camera3D.PROJECTION_ORTHOGONAL; camera.far=600.; stage.add_child(camera)
func photograph(model:Node3D,kind:String) -> bool:
	for extra in model.find_children("*","Label3D",true,false): extra.hide()
	for metal in model.find_children("metal_*","MeshInstance3D",true,false): metal.show()
	for extra in model.find_children("*","GPUParticles3D",true,false): extra.hide()
	for extra in model.find_children("*","CPUParticles3D",true,false): extra.hide()
	for i in 3: await process_frame
	camera.basis=Basis.from_euler(Vector3(-.56,.62,0))
	var span:=AABB(); var first:=true
	var view:=camera.basis.inverse()
	for mesh in model.find_children("*","VisualInstance3D",true,false):
		if mesh is Light3D or not mesh.is_visible_in_tree() or mesh is GPUParticles3D or mesh is CPUParticles3D: continue
		var local:AABB=mesh.get_aabb()
		if local.size.length()<.001 or local.size.length()>400.: continue
		for i in 8:
			var at:Vector3=view*(mesh.global_transform*local.get_endpoint(i))
			if first: span=AABB(at,Vector3.ZERO); first=false
			else: span=span.expand(at)
	if first: return false
	var middle:=span.get_center()
	camera.size=maxf(span.size.y,span.size.x*SIZE.y/SIZE.x)*1.06
	camera.position=camera.basis*Vector3(middle.x,middle.y,span.end.z+60.)
	for i in 2: await process_frame
	RenderingServer.force_draw(false)
	var image:=stage.get_texture().get_image()
	if image.get_used_rect().size.x<8: return false
	image.convert(Image.FORMAT_RGBA8)
	image.fix_alpha_edges()
	image.resize(SIZE.x,SIZE.y,Image.INTERPOLATE_LANCZOS)
	return image.save_webp(OUT+kind+".webp",true,.88)==OK
