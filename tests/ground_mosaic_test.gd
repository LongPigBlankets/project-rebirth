extends SceneTree
const Finish=preload("res://scripts/building_finish.gd")
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-ground-mosaic/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func tint(node:Node,enabled:bool) -> void:
	if node is MeshInstance3D:
		if enabled: Finish.apply(node)
		else:
			for s in range(node.mesh.get_surface_count()): node.set_surface_override_material(s,null)
	for child in node.get_children(): tint(child,enabled)
func capture(label:String) -> Image:
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	var img:=root.get_texture().get_image()
	expect(img.save_png(OUT+label+".png")==OK,"Capture saved")
	print("GROUND_RENDER ",label," draws=",root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME))
	return img
func validate_materials(node:Node,seen:Dictionary) -> void:
	if node is MeshInstance3D:
		for i in range(node.mesh.get_surface_count()):
			var source:=node.mesh.surface_get_material(i) as StandardMaterial3D
			if source==null or not Finish.TINTS.has(source.resource_name): continue
			var actual:=node.get_active_material(i) as StandardMaterial3D
			expect(actual!=source,"Original imported material is untouched")
			expect(actual.albedo_color==source.albedo_color*Finish.TINTS[source.resource_name],"Tint is applied once")
			expect(actual.albedo_texture==source.albedo_texture and actual.normal_texture==source.normal_texture and actual.roughness_texture==source.roughness_texture,"Texture maps remain shared and unchanged")
			var key:=source.get_instance_id()
			if seen.has(key): expect(actual==seen[key],"Tint shared across LODs and instances")
			seen[key]=actual
	for child in node.get_children(): validate_materials(child,seen)
func run() -> void:
	# Everything here is judged from pictures, and there are none without a window.
	if DisplayServer.get_name()=="headless": print("GROUND_MOSAIC_TEST: skipped, needs a window (AGENT_GODOT_WINDOW=1)"); quit(); return
	DirAccess.make_dir_recursive_absolute(OUT)
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false
	var tent:=w.place_building("tent",Vector2i(54,49),0,true)
	var store:=w.place_building("storage",Vector2i(61,49),0,true)
	expect(tent!=null and store!=null,"Both building fixtures placed")
	if tent==null or store==null: quit(1); return
	w.elapsed=9*3600
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,25)
	app.camera_controller.input_blocked=true
	app.camera_target=Vector3(117,0,102); app.distance=25; app.yaw=0.28; app.tilt=0.53
	app._update_camera(); app.ui.hide()
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	var terrain=app.view.map_layer.get_node("Terrain")
	var ground:ShaderMaterial=terrain.get_node("Ground").material_override
	terrain.get_node("MeadowTufts").material_override.set_shader_parameter("motion_time",5.0)
	for id in ["ground_mosaic","dirt_color","dirt_surface"]:
		var texture:Texture2D=ground.get_shader_parameter(id)
		expect(texture!=null and texture.get_width()==512,"Bounded baked texture: "+id)
		expect(texture.get_image().has_mipmaps(),"Mipmaps preserved: "+id)
	var seen:Dictionary={}
	validate_materials(app.view.building_nodes[tent.id],seen); validate_materials(app.view.building_nodes[store.id],seen)
	var another:=preload("res://scripts/storage_factory.gd").create()
	validate_materials(another,seen); another.free()
	ground.set_shader_parameter("ground_detail_amount",0.0); tint(app.view.buildings_root,false)
	var before:=await capture("before")
	ground.set_shader_parameter("ground_detail_amount",1.0); tint(app.view.buildings_root,true)
	var after:=await capture("after")
	var pair:=Image.create(1920,2160,false,Image.FORMAT_RGBA8)
	before.convert(Image.FORMAT_RGBA8); after.convert(Image.FORMAT_RGBA8)
	pair.blit_rect(before,Rect2i(0,0,1920,1080),Vector2i.ZERO)
	pair.blit_rect(after,Rect2i(0,0,1920,1080),Vector2i(0,1080))
	pair.save_png(OUT+"before-after.png")
	# Check at meadow LOD and far terrain LOD, without changing the material mask.
	app.distance=70; app.tilt=0.72; app._update_camera(); await capture("mid")
	app.distance=145; app._update_camera(); await capture("far")
	# A close undergrowth view makes the new soil/gravel relief visible between blades.
	app.camera_target=Vector3(113,0,117); app.distance=14; app.tilt=0.64; app._update_camera()
	await capture("ground-close")
	# Diagnostic only: same surface with grass hidden to inspect material distribution.
	terrain.get_node("MeadowTufts").hide(); app.distance=55; app.tilt=1.1; app._update_camera()
	await capture("ground-distribution")
	print("GROUND_MOSAIC_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
