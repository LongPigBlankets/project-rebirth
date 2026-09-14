extends SceneTree
const BASE=preload("res://scripts/steel_factory.gd")
const OUT="/private/tmp/rebirth-octagonal-heat/"
var app
var original:Node3D
var pilot:Node3D
var label:Label
var failures:=0
var checks:=0
var timings:Array=[]
var texture_bytes:=0
var captured_primitives:Dictionary={}
func legacy() -> Node3D:
	var model:Node3D=load("res://assets/buildings/steelworks/heat_source.glb").instantiate()
	BASE.configure(model)
	return model
func expect(ok:bool,message:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(message)
func _init() -> void: run.call_deferred()
func variant(use_pilot:bool) -> void:
	original.visible=not use_pilot; pilot.visible=use_pilot
	label.text="B · OCTAGONAL SOOT VAULT" if use_pilot else "A · PREVIOUS HEAT SOURCE"
func capture(name:String) -> void:
	var images:Array[Image]=[]
	for use_pilot in [false,true]:
		variant(use_pilot)
		for i in range(12): await process_frame
		# Explicit draw also works if macOS temporarily occludes the test window.
		RenderingServer.force_draw(false)
		var img:Image=root.get_texture().get_image()
		if name=="front": captured_primitives[use_pilot]=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
		expect(img.save_png(OUT+name+("-B.png" if use_pilot else "-A.png"))==OK,"Saved render "+name)
		images.append(img)
	var pair:=Image.create(images[0].get_width()*2,images[0].get_height(),false,images[0].get_format())
	pair.blit_rect(images[0],Rect2i(Vector2i.ZERO,images[0].get_size()),Vector2i.ZERO)
	pair.blit_rect(images[1],Rect2i(Vector2i.ZERO,images[1].get_size()),Vector2i(images[0].get_width(),0))
	expect(pair.save_png(OUT+name+"-comparison.png")==OK,"Saved direct side-by-side "+name)
func benchmark(use_pilot:bool,pass_id:int) -> void:
	variant(use_pilot); label.hide()
	for i in range(100):
		await process_frame
		RenderingServer.force_draw(false)
	var values:Array[float]=[]
	var last:int=Time.get_ticks_usec()
	for i in range(240):
		await process_frame
		RenderingServer.force_draw(false)
		var now:int=Time.get_ticks_usec(); values.append((now-last)/1000.0); last=now
	values.sort(); var sum:=0.0
	for value in values: sum+=value
	var result={"variant":"B" if use_pilot else "A","pass":pass_id,"frames":values.size(),"mean_frame_ms":sum/values.size(),"median_frame_ms":values[values.size()/2],"p95_frame_ms":values[int(values.size()*.95)],"draw_calls":root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),"primitives":root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)}
	timings.append(result); print("HEAT_BENCH ",JSON.stringify(result)); label.show()
	var expected:int=captured_primitives[use_pilot]
	expect(result.primitives==expected,"Benchmark rendered correct variant (not stale occluded-window stats)")
func run() -> void:
	print("HEAT_PILOT_STAGE asset checks")
	DirAccess.make_dir_recursive_absolute(OUT)
	# Geometry and connector identity are hard gates, independent of appearance.
	original=legacy(); pilot=BASE.create("heat_source")
	for name in ["fuel","heat_e","heat_s","heat_w"]:
		var a:Node3D=original.find_child("Port_"+name,true,false)
		var b:Node3D=pilot.find_child("Port_"+name,true,false)
		expect(a!=null and b!=null and a.position.distance_to(b.position)<.001,"Identical connector "+name)
	var previous:=16000
	var texture_ids:Dictionary={}
	for level in ["near","medium","far"]:
		var mesh:MeshInstance3D=pilot.find_child("Steel_"+level,true,false)
		var count:int=mesh.mesh.get_faces().size()/3
		expect(count<previous,"Decreasing triangle budget "+level); previous=count
		expect(mesh.mesh.get_surface_count()<=6,"At most baseline material count "+level)
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-3.001 and bounds.end.x<=3.001 and bounds.position.z>=-3.001 and bounds.end.z<=3.001 and bounds.position.y>=-.001 and bounds.end.y<4,"Footprint and selection bounds "+level)
		expect(is_equal_approx(bounds.end.y,3.08),"Flat roof height "+level)
		var faces:PackedVector3Array=mesh.mesh.get_faces()
		for direction in [Vector3.RIGHT,Vector3.BACK,Vector3.LEFT]:
			for lateral in [-.45,0,.45]:
				for height in [.70,1.05,1.40]:
					var blocked:=false
					var origin:Vector3=direction*3.1+Vector3.UP*height+Vector3(-direction.z,0,direction.x)*lateral
					for i in range(0,faces.size(),3):
						var hit=Geometry3D.ray_intersects_triangle(origin,-direction,mesh.transform*faces[i],mesh.transform*faces[i+1],mesh.transform*faces[i+2])
						if hit!=null and origin.distance_to(hit)<1.36: blocked=true; break
					expect(not blocked,"Full existing inlet clearance "+str(direction)+" "+level)
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.get_active_material(i)
			var arrays:Array=mesh.mesh.surface_get_arrays(i)
			var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			var channel_vertices:=false
			for vertex in vertices:
				var p:Vector3=mesh.transform*vertex
				if absf(p.x)>2 or p.z>2: channel_vertices=true
			if channel_vertices: expect(mat.resource_name in ["Vault_Brick","Vault_Stone"],"No metal on ground channels "+level)
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque surface")
			for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
				if tex!=null:
					expect(tex.get_image().has_mipmaps(),"Baked maps retain mipmaps")
					if not texture_ids.has(tex.get_rid()):
						texture_ids[tex.get_rid()]=true; texture_bytes+=tex.get_image().get_data_size()
	root.add_child(pilot); var camera:=Camera3D.new(); root.add_child(camera); camera.current=true
	for distance in [20,39,40,41,99,100,101,130]:
		camera.position=Vector3(0,1.2,distance); camera.look_at(Vector3(0,1.2,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME)==5,"One visible LOD at "+str(distance))
	root.remove_child(pilot); camera.queue_free(); original.free(); await process_frame
	print("HEAT_PILOT_STAGE game fixture")
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.mode=Window.MODE_WINDOWED; root.size=Vector2i(1920,1080)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	Engine.max_fps=0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	OS.low_processor_usage_mode=false
	# Own the draw schedule so macOS window occlusion cannot skip benchmark draws.
	if RenderingServer.has_method("set_render_loop_enabled"):
		RenderingServer.call("set_render_loop_enabled",false)
		print("HEAT_PILOT manual render loop enabled")
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(34,25,24,22)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var building:BuildingData=w.place_building("heat_source",Vector2i(40,30),0,true)
	expect(building!=null,"Completed fixture placed")
	if building==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for nodes in [app.view.resource_nodes,app.view.ground_good_nodes,app.view.people_nodes]:
		for node in nodes.values(): node.hide()
	app.view.selection.hide(); app.view.show_access_markers(-1)
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D: node.get_child(i).hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[building.id].get_child(0)
	var installed:Node3D=visual.find_child("DetailedSteel_heat_source",true,false)
	expect(installed.find_child("Steel_near",true,false).mesh==pilot.find_child("Steel_near",true,false).mesh,"New model is default in actual game")
	original=legacy(); var parent:Node=installed.get_parent(); parent.remove_child(installed); installed.free(); parent.add_child(original); parent.add_child(pilot)
	var reference:=Node3D.new(); app.view.add_child(reference); app.view._settler_rig(reference,Definitions.SETTLER_COLORS[0])
	reference.position=building.world_position()+Vector3(1.45,0,-2.80); reference.position.y=app.view.building_nodes[building.id].position.y+.02; reference.rotation.y=PI
	var overlay:=CanvasLayer.new(); root.add_child(overlay); label=Label.new(); overlay.add_child(label)
	label.position=Vector2(36,28); label.add_theme_font_size_override("font_size",28); label.add_theme_color_override("font_shadow_color",Color.BLACK); label.add_theme_constant_override("shadow_offset_x",2); label.add_theme_constant_override("shadow_offset_y",2)
	app.camera_target=building.world_position()+Vector3(0,1.20,0); app.distance=13; app.yaw=-2.5; app.tilt=.48; app._update_camera()
	print("HEAT_PILOT_STAGE captures")
	await capture("front")
	# ABBA ordering reduces warm-up and thermal bias. Frame times are not GPU timestamps.
	for entry in [[false,1],[true,1],[true,2],[false,2]]: await benchmark(entry[0],entry[1])
	app.yaw=-.65; app._update_camera(); await capture("back")
	app.tilt=1.45; app.yaw=PI; app._update_camera(); await capture("top")
	app.tilt=.48; app.yaw=-.65; app._update_camera()
	for model in [original,pilot]:
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			mesh.visibility_range_begin=0; mesh.visibility_range_end=0; mesh.visible=str(mesh.name).ends_with("_medium")
	await capture("medium-close")
	for model in [original,pilot]:
		for mesh in model.find_children("*","MeshInstance3D",true,false): mesh.visible=true
		BASE.configure(model)
	app.yaw=2.5; app.distance=60; app._update_camera(); await capture("medium")
	app.distance=120; app._update_camera(); await capture("far")
	app.distance=13; app._update_camera()
	w.elapsed=23*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1); await capture("night")
	var file:=FileAccess.open(OUT+"benchmark.json",FileAccess.WRITE)
	file.store_string(JSON.stringify({"renderer":RenderingServer.get_current_rendering_method(),"gpu":RenderingServer.get_video_adapter_name(),"render_resolution":root.get_texture().get_size(),"window_size":root.size,"pilot_unique_texture_bytes_including_mips":texture_bytes,"vsync":"disabled","timing":"wall-clock intervals between rendered process frames, NOT isolated GPU time","simulation":"paused; identical full game environment; one asset toggled","passes":timings,"checks":checks,"failures":failures},"\t")); file.close()
	print("HEAT_PILOT_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
