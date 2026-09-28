extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var app
var failures:=0
var checks:=0
var kind:="heat_source"
const OUT="/private/tmp/rebirth-steel/"
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func visible_surfaces(model:Node3D,level:String,with_engine:bool=false) -> int:
	var count:=0
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not str(mesh.name).ends_with("_"+level): continue
		if not with_engine and str(mesh.get_parent().name)=="MountedEngine": continue
		if str(mesh.get_parent().name)=="ChamberHot" and not mesh.get_parent().visible: continue
		if kind in ["casting_mould","cooling"] and not mesh.is_visible_in_tree(): continue
		count+=mesh.mesh.get_surface_count()
	return count
func capture(label:String,markers:bool=false) -> void:
	for node in app.view.people_nodes.values(): node.hide()
	app.view.selection.hide()
	if not markers: app.view.show_access_markers(-1)
	for node in app.view.building_nodes.values():
		for i in range(1,node.get_child_count()):
			if node.get_child(i) is Node3D and not markers: node.get_child(i).hide()
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png(OUT+kind+"-"+label+".png")==OK,"Capture saved")
func run() -> void:
	DirAccess.make_dir_recursive_absolute(OUT)
	if OS.get_cmdline_user_args().size()>0: kind=OS.get_cmdline_user_args()[0]
	var model:=Factory.create(kind); var camera:=Camera3D.new()
	root.add_child(model); root.add_child(camera); camera.current=true
	var draw_counts:Array[int]=[]
	var powered_draw_counts:Array[int]=[]
	for level in ["near","medium","far"]:
		var count:=visible_surfaces(model,level)
		if count not in draw_counts: draw_counts.append(count)
		var powered:=visible_surfaces(model,level,true)
		if powered not in powered_draw_counts: powered_draw_counts.append(powered)
	for distance in [20,39,40,41,43,70,99,100,101,103,130,101,97,41,37]:
		camera.position=Vector3(0,1.2,distance); camera.look_at(Vector3(0,1.2,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME) in draw_counts,"One LOD draws at "+str(distance))
	model.queue_free(); camera.queue_free(); await process_frame
	# Cold-start directly inside former hysteresis gaps, including an oblique view.
	for distance in [39,40,41,99,100,101]:
		model=Factory.create(kind); camera=Camera3D.new(); root.add_child(model); root.add_child(camera); camera.current=true
		camera.position=Vector3(0,distance*.7,distance*.7141428); camera.look_at(Vector3(0,1.2,0))
		for i in range(4): await process_frame
		RenderingServer.force_draw(false)
		expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME) in draw_counts,"Cold-start one LOD at "+str(distance))
		model.queue_free(); camera.queue_free(); await process_frame
	if kind=="rudimentary_ventilation":
		for distance in [39,40,41,99,100,101]:
			model=Factory.create(kind); model.find_child("MountedEngine",true,false).show()
			camera=Camera3D.new(); root.add_child(model); root.add_child(camera); camera.current=true
			camera.position=Vector3(0,distance*.7,distance*.7141428); camera.look_at(Vector3(0,1.2,0))
			for i in range(4): await process_frame
			RenderingServer.force_draw(false)
			expect(root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_OBJECTS_IN_FRAME) in powered_draw_counts,"Installed-engine cold-start LOD "+str(distance))
			model.queue_free(); camera.queue_free(); await process_frame
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app)
	app.speed=0; app.set_process(false); app.set_physics_process(false)
	root.content_scale_size=Vector2i(1920,1080); root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
	var w:WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var region:=Rect2i(34,25,24,22)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var b:BuildingData=w.place_building(kind,Vector2i(40,30),0,true)
	expect(b!=null,"Completed model fixture placed"); if b==null: quit(1); return
	w.elapsed=9*3600; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app.view.update_lighting(1)
	app.shadow_settings.lighting_look="balanced"; app.shadow_settings.apply_to(app.view,30)
	app.ui.hide(); app.camera_controller.input_blocked=true
	for node in app.view.resource_nodes.values(): node.hide()
	for node in app.view.ground_good_nodes.values(): node.hide()
	app.view.map_layer.get_node("Terrain/MeadowTufts").material_override.set_shader_parameter("motion_time",5.)
	var visual:Node3D=app.view.building_nodes[b.id].get_child(0)
	expect(visual.find_child("DetailedSteel_"+kind,true,false)!=null,"Detailed module in actual game")
	expect(b.worker_capacity()==2,"Two staffing slots preserved")
	var reference:=Node3D.new(); app.view.add_child(reference); app.view._settler_rig(reference,Definitions.SETTLER_COLORS[0])
	reference.position=b.world_position()+Vector3(1.29,0,-2.70); reference.position.y=app.view.building_nodes[b.id].position.y+.24
	reference.rotation.y=PI
	if kind=="process_chamber": reference.position=b.world_position()+Vector3(1.20,.24,2.70); reference.position.y+=app.view.building_nodes[b.id].position.y
	if kind=="rudimentary_ventilation": reference.position=b.world_position()+Vector3(3.28,0,-.90); reference.position.y+=app.view.building_nodes[b.id].position.y; reference.rotation.y=PI*.5
	if kind=="carbon_feeder": reference.position=b.world_position()+Vector3(2.38,0,-.8); reference.position.y+=app.view.building_nodes[b.id].position.y; reference.rotation.y=PI*.5
	if kind=="casting_mould": reference.position=b.world_position()+Vector3(2.22,.24,1.2); reference.position.y+=app.view.building_nodes[b.id].position.y; reference.rotation.y=PI*.5
	if kind=="cooling": reference.position=b.world_position()+Vector3(-1.3,0,.25); reference.position.y+=app.view.building_nodes[b.id].position.y; reference.rotation.y=-PI*.5
	app.camera_target=b.world_position()+Vector3(0,1.05,0); app.distance=13 if kind!="process_chamber" else 19
	app.yaw=2.50; app.tilt=.48; app._update_camera(); await capture("front")
	app.yaw=-.65; app._update_camera(); await capture("back")
	if kind=="rudimentary_ventilation":
		app.yaw=1.05; app.tilt=.40; app._update_camera(); await capture("drive-side")
		var crank:Node3D=visual.find_child("VentilationCrank",true,false)
		var engine:Node3D=visual.find_child("MountedEngine",true,false)
		expect(crank!=null and engine!=null,"Existing animation and engine hooks preserved")
		expect(not engine.visible,"No engine visible before installation")
		b.inventory_buffers.car_engine=1; b.stats.airflow=6; w.elapsed+=1
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(engine.visible,"Installed engine visible")
		expect(is_equal_approx(crank.rotation.x,fposmod(w.elapsed*.03,TAU)),"Existing airflow-driven crank animation preserved")
		var pinion:Node3D=visual.find_child("VentilationPinion",true,false)
		if pinion!=null:
			expect(is_equal_approx(pinion.rotation.x,-crank.rotation.x*1.5),"Gear pair counter-rotates at 1.5x")
			var coupling:Node3D=visual.find_child("VentilationCoupling",true,false)
			expect(is_equal_approx(coupling.rotation.x,crank.rotation.x),"Engine drive coupling synchronized")
		await capture("engine")
		b.inventory_buffers.car_engine=0; b.stats.airflow=0
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(not engine.visible,"Removing engine hides assembly")
		var stopped_phase:float=crank.rotation.x
		w.elapsed+=30; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(is_equal_approx(crank.rotation.x,stopped_phase),"Crank stops with no airflow")
		app.yaw=1.05; app.tilt=1.25; app._update_camera(); await capture("mount-top")
		app.yaw=1.05; app.tilt=.4; app._update_camera()
		w.elapsed=15*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
		await capture("afternoon")
		b.inventory_buffers.car_engine=1; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		await capture("afternoon-engine")
		b.inventory_buffers.car_engine=0; w.elapsed=9*3600
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people(); app.view.update_lighting(1)
	if kind=="carbon_feeder":
		var carbon:Node3D=visual.find_child("DetailedSteel_carbon_feeder",true,false)
		var loading:Node3D=carbon.find_child("CarbonLoaderCrank",true,false)
		var grinding:Node3D=carbon.find_child("CarbonGrinderCrank",true,false)
		b.stats.workers_present=1; b.status="Producing Carbon"; b.progress=100; b.batches=0
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(absf(loading.rotation.x)>0.01 and is_zero_approx(grinding.rotation.x),"Solo worker loads before grinding")
		b.progress=10000; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		var loader_phase:float=loading.rotation.x
		var grinder_phase:float=grinding.rotation.x
		b.progress=10100; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(is_equal_approx(loader_phase,loading.rotation.x) and not is_equal_approx(grinder_phase,grinding.rotation.x),"Solo worker switches to grinder")
		b.status="Needs Coal"; grinder_phase=grinding.rotation.x; b.progress=10300
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(is_equal_approx(grinder_phase,grinding.rotation.x),"Blocked production stops drive")
		b.status="Producing Carbon"; b.stats.workers_present=2; b.progress=10400
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(not is_equal_approx(loader_phase,loading.rotation.x) and not is_equal_approx(grinder_phase,grinding.rotation.x),"Two workers can assist both drives")
		b.status="Waiting"; app.simulation.publish(); app._sync_snapshot()
		reference.hide()
		app.yaw=PI*.5; app.tilt=.47; app._update_camera(); await capture("drives")
		w.elapsed=15*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
		await capture("afternoon")
	if kind=="process_chamber":
		var chamber:Node3D=visual.find_child("DetailedSteel_process_chamber",true,false)
		if chamber.has_method("sync_state"):
			var lid:Node3D=chamber.find_child("ChamberLid",true,false)
			var hot:Node3D=chamber.find_child("ChamberHot",true,false)
			b.status="Waiting"; b.inventory_buffers={}
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(lid.rotation.x<0 and not hot.visible,"Snapshot cold chamber presentation")
			reference.hide(); app.yaw=-.65; app.tilt=.65; app._update_camera(); await capture("idle")
			b.status="Processing · airflow 1.0 / 6"
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(is_zero_approx(lid.rotation.x) and hot.visible,"Processing status closes lid and activates heat")
			await capture("processing")
			b.status="Blocked"; b.inventory_buffers={"molten_steel":1}
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(hot.visible and is_zero_approx(lid.rotation.x),"Buffered molten metal remains covered")
			b.inventory_buffers={}; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(not hot.visible,"Blocked empty chamber stops glowing")
			w.elapsed=15*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
			await capture("afternoon")
	if kind=="casting_mould":
		var casting:Node3D=visual.find_child("DetailedSteel_casting_mould",true,false)
		var cooling:BuildingData=w.place_building("cooling",b.tile+Vector2i(0,3),0,true)
		expect(cooling!=null,"Connected Cooling supports the extended roller exit")
		app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual=app.view.building_nodes[b.id].get_child(0)
		casting=visual.find_child("DetailedSteel_casting_mould",true,false)
		reference.hide(); app.yaw=-.65; app.tilt=.65; app._update_camera()
		b.current_recipe="cast_steel_g1"; b.mode="production"
		b.stats.industrial_batch={"recipe":"cast_steel_g1","inputs":{"molten_steel":2}}
		b.inventory_buffers={"molten_steel":2}; b.status="Casting"
		for slot in range(3):
			for pose in range(12):
				b.batches=slot; b.progress=casting.phase_progress(pose,.5)*3600
				app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
				expect(casting.active_slot==slot and casting.pose_index==pose,"Snapshot drives slot %d pose %d"%[slot,pose])
				if slot==1: await capture("pose-%d"%pose)
			b.progress=casting.phase_progress(7,.5)*3600
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			await capture("pickup-slot-%d"%(slot+1))
		var ram:Vector3=casting.parts.PressRam.position
		var bar:Vector3=casting.parts.CastingBar.position
		b.status="Needs 1 worker present"; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(casting.parts.PressRam.position==ram and casting.parts.CastingBar.position==bar and not casting.parts.CastingStream.visible,"Blocked snapshot freezes pose and stops pouring")
		var loaded:=BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
		var replacement:=Factory.create(kind)
		replacement.sync_cycle(loaded.progress/3600,loaded.batches,false,not DataSchema.dictionary(loaded.stats.get("industrial_batch")).is_empty(),0,true)
		expect(replacement.parts.PressRam.position==ram and replacement.parts.CastingBar.position==bar,"JSON save roundtrip reconstructs active slot and pose")
		replacement.free()
		if "--casting-preview" in OS.get_cmdline_user_args():
			DirAccess.make_dir_recursive_absolute(OUT+"rollout")
			root.content_scale_size=Vector2i(1280,720)
			b.status="Casting"
			for slot in range(3):
				for sample in range(144):
					b.batches=slot; b.progress=float(sample)/143*3599.99
					app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
					for i in range(2): await process_frame
					RenderingServer.force_draw(false)
					root.get_texture().get_image().save_png(OUT+"rollout/%03d.png"%(slot*144+sample))
			root.content_scale_size=Vector2i(1920,1080)
		b.progress=0; b.batches=3; b.stats.industrial_batch={}; b.inventory_buffers={"hot_cast_steel":2}; b.status="Waiting"
		app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
		expect(casting.parts.OutputBar.visible and not casting.parts.CastingBar.visible,"Completed hot output remains on rollers")
		await capture("hot-output")
	if kind=="cooling":
		var cooler:Node3D=visual.find_child("DetailedSteel_cooling",true,false)
		if cooler.has_method("sync_cooling"):
			reference.hide(); app.yaw=-.65; app.tilt=.48; app._update_camera()
			b.current_recipe="cool_steel_g1"; b.mode="production"; b.status="Cooling steel"
			b.stats.industrial_batch={"recipe":"cool_steel_g1","inputs":{"hot_cast_steel":2,"water":2}}
			b.inventory_buffers={"hot_cast_steel":2,"water":2}
			for p in [.0,.15,.45,.8,1.0]:
				b.progress=p*3600; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
				expect(cooler.spraying==(p>=.18 and p<.78),"Snapshot water/spray phase "+str(p))
				await capture("phase-"+str(int(p*100)))
			b.progress=1800; b.status="Needs 1 worker present"
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			var pose:Vector3=cooler.parts.PumpPiston.position
			expect(not cooler.spraying,"Unstaffed snapshot stops spraying")
			b.status="Cooling steel"; b.stats.industrial_batch.inputs.erase("water")
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(not cooler.spraying and cooler.parts.PumpPiston.position==pose,"Legacy waterless batch has no decorative spray")
			b.stats.industrial_batch.inputs.water=2
			app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			expect(cooler.spraying,"Reserved water enables spray")
			if "--cooling-preview" in OS.get_cmdline_user_args():
				DirAccess.make_dir_recursive_absolute(OUT+"cooling-animation")
				for sample in range(120):
					b.progress=float(sample)/119*3599.99
					app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
					for i in range(2): await process_frame
					RenderingServer.force_draw(false)
					root.get_texture().get_image().save_png(OUT+"cooling-animation/%03d.png"%sample)
			b.progress=1800; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
			var upstream=w.place_building("casting_mould",b.tile+Vector2i(0,-3),0,true)
			expect(upstream!=null,"UI fixture has connected hot-steel source")
			if upstream!=null:
				upstream.inventory_buffers={"hot_cast_steel":2}
				b.stats.industrial_batch={}; b.progress=0; b.inventory_buffers={}; w.stock.water=0
				var operator:=SettlerData.new(); operator.id=w.next_id; w.next_id+=1; w.settlers.append(operator)
				operator.position=Definitions.tile_center(Vector2i(65,55)); w.assign(operator,"Work",b.id)
				operator.path.clear(); operator.position=Definitions.tile_center(operator.work_tile)
				w.industry.tick(w)
				expect(b.status.contains("Needs Water"),"Actual staffed cooler reports missing Water")
				app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
				app.ui.show(); app._select("building",b.id); app._refresh_live_details()
				expect(not app.recipe_row.all_inputs_ready,"Actual inspector shows missing water")
				expect(app.recipe_row.terms[1].tooltip_text.contains("0/2") and app.recipe_row.terms[1].tooltip_text.contains("Storage"),"Water hover displays real Storage quantity")
				await capture("water-inspector")
				w.stock.water=2; w.industry.tick(w); app.simulation.publish(); app._sync_snapshot(); app._refresh_live_details()
				expect(app.recipe_row.all_inputs_ready,"Actual inspector turns green after Water delivery")
				app.ui.hide()
			visual=app.view.building_nodes[b.id].get_child(0)
	# Forced medium at the same framing reveals material/silhouette discontinuities.
	var detail:Node3D=visual.find_child("DetailedSteel_"+kind,true,false)
	for lod in detail.find_children("*","MeshInstance3D",true,false):
		lod.visibility_range_begin=0; lod.visibility_range_end=0; lod.visible=str(lod.name).ends_with("_medium")
	await capture("medium-close")
	for lod in detail.find_children("*","MeshInstance3D",true,false): lod.visible=true
	Factory.configure(detail)
	app.distance=60; app.yaw=2.50; app._update_camera(); await capture("medium")
	app.distance=120; app._update_camera(); await capture("far")
	for turn in range(4):
		b.quarter_turns=turn; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
		visual=app.view.building_nodes[b.id].get_child(0)
		expect(is_equal_approx(visual.rotation.y,-turn*PI*.5),"Module rotates with footprint")
	b.quarter_turns=0; b.under_construction=true; app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	expect(app.view.building_nodes[b.id].find_child("DetailedSteel_"+kind,true,false)==null,"Construction still uses scaffold")
	b.under_construction=false; app.simulation.publish(); app._sync_snapshot(); app.view.update_people()
	expect(app.view.building_nodes[b.id].find_child("DetailedSteel_"+kind,true,false)!=null,"Completion reveals detailed module")
	print("STEEL_RENDER_TEST ",kind,": %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
