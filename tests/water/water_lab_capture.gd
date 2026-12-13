extends SceneTree
const Lab = preload("res://scripts/water/water_lab.gd")
const Scenarios = preload("res://scripts/water/water_scenarios.gd")
var lab
var viewport: SubViewport
var output := "res://../review/water-system"
var metrics: Array = []
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	lab.refresh_now()
	await process_frame; await process_frame
	RenderingServer.force_draw()
	var path := ProjectSettings.globalize_path(output+"/"+name+".png")
	viewport.get_texture().get_image().save_png(path)
	print("CAPTURED ",name)
	metrics.append({"name":name,"elapsed_s":lab.sim.elapsed,"volume_m3":lab.sim.volume(),"balance_m3":lab.sim.balance_error(),"wet_cells":lab.view.wet_count,"water_triangles":lab.view.triangle_count,"sediment_balance_kg":lab.sim.quality.balance_error(),"sediment_kg":lab.sim.quality.mass(),"step_ms":lab.sim.last_step_usec/1000.0,"mesh_ms":lab.view.last_mesh_usec/1000.0})
func run() -> void:
	root.mode = Window.MODE_WINDOWED
	root.size = Vector2i(1500,1000)
	viewport = SubViewport.new(); viewport.size = Vector2i(1500,1000); viewport.own_world_3d = true; viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	root.add_child(viewport)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	lab = Lab.new(); lab.save_path = "user://water-lab-capture.json"; viewport.add_child(lab); lab.paused = true
	lab.sim.advance(50,1000); await capture("01-river")
	Scenarios.dam(lab.sim,0,2); lab.sim.advance(100,1000); await capture("02-dammed")
	Scenarios.breach(lab.sim,0); lab.sim.advance(80,1000); await capture("03-diversion")
	# Exercise the real UI save/load code and invalid load preservation.
	lab.save_test(); var volume: float = lab.sim.volume(); lab.sim.advance(1,10); lab.load_test()
	if absf(lab.sim.volume()-volume)>1e-8:
		push_error("UI save/load failed: "+lab.notice); quit(1); return
	# Exercise grade limits, rainfall controls and player terrain picking.
	lab.grade.item_selected.emit(2); assert(lab.crest.max_value == 10)
	lab.rain.value = 25; assert(absf(lab.sim.rain_mps-25.0/3600000)<1e-15)
	var at := Vector3(43,lab.sim.surface(lab.sim.index(21,27)),55)
	var before_bed: float = lab.sim.bed[lab.sim.index(21,27)]
	lab.edit_mode = 1; lab.pick(lab.camera.unproject_position(at))
	assert(lab.sim.bed[lab.sim.index(21,27)] < before_bed)
	var current = lab.sim
	var invalid := FileAccess.open(lab.save_path,FileAccess.WRITE); invalid.store_string('{"version":1,"scenario":0,"water":{}}'); invalid.close()
	lab.load_test(); assert(lab.sim == current)
	lab.edit_mode = 0; lab.grade.select(0); lab.grade.item_selected.emit(0)
	lab.reset_scenario(1); lab.sim.advance(80,1000); await capture("04-branches")
	for x in range(20): lab.sim.set_barrier(x,35,false,6)
	lab.sim.advance(100,1000); await capture("05-branch-blocked")
	lab.reset_scenario(2); await capture("06-lake-start")
	lab.sim.advance(600,4000); await capture("07-rain-lake")
	Scenarios.breach(lab.sim,2); lab.sim.advance(140,1000); await capture("08-lake-breach")
	lab.reset_scenario(1); lab.sim.advance(60,1000); await capture("09-current-split")
	lab.reset_scenario(0); lab.sim.advance(30,1000); lab.set_outlet(true); lab.sim.advance(15,1000); await capture("10-outlet-plume")
	var file := FileAccess.open(output+"/metrics.json",FileAccess.WRITE); file.store_string(JSON.stringify(metrics,"  ")); file.close()
	print("WATER_LAB_CAPTURE: ten rendered states; UI save/load, malformed-save preservation, rain, grade and terrain-edit controls passed")
	lab.free(); quit()
