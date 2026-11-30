extends SceneTree
const Study=preload("res://scripts/water/water_visual_lab.gd")
var study
var viewport:SubViewport
var metrics:Array=[]
var output:="res://../review/water-system/appearance"
func _init() -> void: run.call_deferred()
func capture(name:String) -> void:
	study.lab.refresh_now();study.lab.view.waves.advance(2.0)
	# UPDATE_ONCE cube probes render their six faces across frames.
	for frame in 32: await process_frame
	RenderingServer.force_draw()
	viewport.get_texture().get_image().save_png(ProjectSettings.globalize_path(output+"/"+name+".png"))
	var sim=study.lab.sim
	metrics.append({"name":name,"elapsed":sim.elapsed,"water_error":sim.balance_error(),"pollutant_error":sim.quality.pollution_balance(),"pollutant_added_kg":sim.quality.pollution_added,"water_triangles":study.lab.view.triangle_count,"mesh_ms":study.lab.view.last_mesh_usec/1000.0,"wave_peak_m":maxf(absf(Array(study.lab.view.waves.elevation).min()),absf(Array(study.lab.view.waves.elevation).max())),"foam_peak":Array(study.lab.view.waves.foam).max(),"step_ms":sim.last_step_usec/1000.0})
	print("CAPTURED ",name)
func run() -> void:
	root.mode=Window.MODE_WINDOWED;root.size=Vector2i(1600,1000)
	viewport=SubViewport.new();viewport.size=Vector2i(1600,1000);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;viewport.msaa_3d=Viewport.MSAA_4X;root.add_child(viewport)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(output))
	study=Study.new();viewport.add_child(study);study.paused=true
	for kind in ([0] if "--quick" in OS.get_cmdline_user_args() else range(6)):
		study.reset(kind);study.lab.sim.advance(32,200)
		await capture(["01-clear-river","02-reservoir","03-rain-lake","04-polluted-water","05-wastewater","06-red-mud"][kind])
	study.reset(0);study.lab.sim.advance(32,200)
	study.lab.camera_target=Vector3(18,0,28);study.lab.camera.size=37;study.lab.update_camera()
	await capture("07-obstacles-close")
	study.lab.show_arrows=true;await capture("08-measured-currents")
	var file:=FileAccess.open(output+"/metrics.json",FileAccess.WRITE);file.store_string(JSON.stringify(metrics,"  "));file.close()
	print("WATER_VISUAL_CAPTURE: %d actual renderer states"%metrics.size());study.free();quit()
