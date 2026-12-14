extends SceneTree
const Cover=preload("res://scripts/ground_cover.gd")
const Meadow=preload("res://scripts/meadow_details.gd")
const Latrine=preload("res://scripts/latrine_factory.gd")
var app
var checks:=0
var failures:=0
const OUT="/private/tmp/rebirth-grass-latrine/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(label:String) -> void:
	if DisplayServer.get_name()=="headless": return
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+label+".png")==OK,"Saved "+label)
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	for pair in [[Color(0,0,0),1.0],[Color(1,0,0),0.55],[Color(0,1,0),0.10],[Color(0,0,1),0.03]]:
		expect(is_equal_approx(Cover.retention(pair[0],0,110),pair[1]),"Retention agrees with material type")
	var accepted:=Vector3i.ZERO
	var valid_ranks:=true
	for x in range(-100,100):
		for z in range(-100,100):
			var rank:=Cover.rank(x,z,1)
			valid_ranks=valid_ranks and rank>=0 and rank<1
			if rank<0.55: accepted.x+=1
			if rank<0.10: accepted.y+=1
			if rank<0.03: accepted.z+=1
	var fractions:=Vector3(accepted)/40000.0
	expect(valid_ranks,"Deterministic ranks are valid probabilities")
	expect(absf(fractions.x-0.55)<0.015 and absf(fractions.y-0.10)<0.01 and absf(fractions.z-0.03)<0.005,"Spatial thinning preserves requested proportions")
	var a:=Latrine.create(); var b:=Latrine.create()
	var first:=a.find_child("SanitationG1_near",true,false) as MeshInstance3D
	var second:=b.find_child("SanitationG1_near",true,false) as MeshInstance3D
	expect(first.mesh==second.mesh,"Latrines share one cached mesh")
	expect(first.mesh.get_surface_count()==2,"Latrine has only two material surfaces")
	expect(first.mesh.get_faces().size()/3<1200,"Latrine triangle budget below 1200")
	var bounds:=first.get_aabb()
	expect(bounds.position.x>=-1 and bounds.end.x<=1 and bounds.position.z>=-1 and bounds.end.z<=1,"Latrine fits existing 2m footprint")
	expect(bounds.position.y>=0 and bounds.end.y<3,"Latrine is grounded and fits collider")
	var timber := false
	for i in first.mesh.get_surface_count():
		var mat := first.mesh.surface_get_material(i) as StandardMaterial3D
		if mat.resource_name=="Sanitation_wood": timber = mat.albedo_texture!=null and mat.normal_enabled
	expect(timber,"Textured timber with normal map")
	a.free(); b.free()
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false
	var tent:=w.place_building("tent",Vector2i(54,49),0,true)
	var storage:=w.place_building("storage",Vector2i(61,49),0,true)
	var latrine:=w.place_building("latrine",Vector2i(60,54),0,true)
	expect(tent!=null and storage!=null and latrine!=null,"Fixture buildings placeable")
	if tent==null or storage==null or latrine==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,26)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.people_nodes.values(): node.hide()
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	var terrain=app.view.map_layer.get_node("Terrain")
	var grass=terrain.get_node("MeadowTufts")
	grass.material_override.set_shader_parameter("motion_time",5.0)
	var full:=Meadow.grass_positions(terrain,false)
	var thinned:=Meadow.grass_positions(terrain)
	expect(thinned.size()<full.size()*0.98 and thinned.size()>full.size()*0.70,"Thinning reduces actual submitted instance count")
	expect(thinned.size()==grass.total_instances,"Renderer uses terrain-thinned instances")
	# Membership proves filtering did not reshuffle or shrink the remaining tufts.
	var candidates:Dictionary={}
	for item in full: candidates[item.origin]=item
	var intact:=true
	for item in thinned:
		if not candidates.has(item.origin) or candidates[item.origin]!=item: intact=false; break
	expect(intact,"Survivors retain original position, scale and rotation")
	expect(terrain.get_node("FieldRocks").total_instances==1069,"Existing rock scatter unchanged")
	print("GRASS_REDUCTION full=",full.size()," thinned=",thinned.size()," removed=",full.size()-thinned.size())
	var visual:Node3D=app.view.building_nodes[latrine.id].get_child(0)
	expect(visual.get_child_count()==1 and visual.get_child(0).name=="DarkTimberLatrine","Latrine replaces old shapes and base")
	app.camera_target=Vector3(117,0,105); app.distance=28; app.yaw=0.28; app.tilt=0.56; app._update_camera()
	await capture("camp")
	app.camera_target=latrine.world_position()+Vector3(0,1.2,0); app.distance=9; app.yaw=0.60; app.tilt=0.45; app._update_camera()
	await capture("latrine")
	app.camera_target=storage.world_position(); app.distance=16; app.yaw=0.65; app.tilt=0.55; app._update_camera()
	await capture("storage")
	app.camera_target=Vector3(113,0,117); app.distance=14; app.tilt=0.64; app.yaw=0.28; app._update_camera()
	await capture("ground")
	app.camera_target=Vector3(117,0,105); app.distance=145; app.tilt=0.72; app._update_camera()
	await capture("far")
	# Construction state must still gate the finished outhouse.
	latrine.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[latrine.id].find_child("DarkTimberLatrine",true,false)==null,"Unfinished latrine shows construction, not finished model")
	latrine.under_construction=false; latrine.quarter_turns=1
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	visual=app.view.building_nodes[latrine.id].get_child(0)
	expect(visual.get_child(0).name=="DarkTimberLatrine" and is_equal_approx(visual.rotation.y,-PI*0.5),"Completion and rotation remain correct")
	print("GRASS_LATRINE_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
