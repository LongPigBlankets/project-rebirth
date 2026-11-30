extends SceneTree
const Study=preload("res://scripts/water/water_visual_lab.gd")
func _init() -> void: run.call_deferred()
func run() -> void:
	root.mode=Window.MODE_WINDOWED;root.size=Vector2i(1280,800)
	var viewport:=SubViewport.new();viewport.size=Vector2i(1280,800);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;viewport.msaa_3d=Viewport.MSAA_4X;root.add_child(viewport)
	var study=Study.new();viewport.add_child(study);study.paused=true;study.controls_panel.hide();study.lab.view.set_process(false)
	for kind in [0,2,5]:
		study.reset(kind);study.lab.sim.advance(32,200);study.lab.refresh_now();study.lab.view.waves.advance(2.0)
		study.lab.camera_target=Vector3(18,0,29);study.lab.camera.size=46 if kind!=2 else 62;study.lab.update_camera()
		for warmup in 32:await process_frame
		var output:="/tmp/rebirth-water-motion-%d"%kind;DirAccess.make_dir_recursive_absolute(output)
		var durations:Array=[]
		for frame in 144:
			var started:=Time.get_ticks_usec()
			study.lab.sim.advance(1.0/24,4);study.lab.refresh_now()
			study.lab.view.waves.advance(1.0/24)
			study.lab.view.wave_time=study.lab.sim.elapsed+study.lab.sim.pending
			study.lab.view.water_material.set_shader_parameter("simulation_time",study.lab.view.wave_time)
			await process_frame;RenderingServer.force_draw()
			durations.append((Time.get_ticks_usec()-started)/1000.0)
			viewport.get_texture().get_image().save_png(output+"/frame-%04d.png"%frame)
		durations.sort()
		print("MOTION %d: 144 frames at 24 fps, capture render+refresh p50 %.2f ms / p95 %.2f ms (excludes PNG write; not a gameplay FPS benchmark)"%[kind,durations[72],durations[136]])
	study.free();quit()
