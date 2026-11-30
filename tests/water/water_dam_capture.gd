extends SceneTree
const Fixture=preload("res://tests/water/water_gameplay_test.gd")
var viewport:SubViewport
var app
func _init():run.call_deferred()
func capture(name:String):
	app.simulation.publish();app._sync_snapshot();app.view.refresh_buildings();app.view.update_people()
	for i in 6:await process_frame
	RenderingServer.force_draw();viewport.get_texture().get_image().save_png("res://../review/water-system/"+name+".png")
	print("CAPTURED ",name)
func run():
	root.mode=Window.MODE_WINDOWED;root.size=Vector2i(1500,1000)
	viewport=SubViewport.new();viewport.size=Vector2i(1500,1000);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
	app=load("res://scenes/main.tscn").instantiate();viewport.add_child(app);app.speed=0;app.set_process(false);app.set_physics_process(false)
	var w=Fixture.fixture();w.elapsed=9*3600
	var D=preload("res://scripts/water/river_dams.gd")
	var problem:String=D.place(w,{"tile":Vector2i(23,21),"east":true,"widths":[1,1,2,2],"grade":2,"height":4})
	if not problem.is_empty():push_error(problem);quit(1);return
	var b=w.place_building("hydro_turbine",Vector2i(24,21),0,true)
	if b==null:push_error(w.placement_error("hydro_turbine",Vector2i(24,21),0,-1,true));quit(1);return
	for i in 8:w.GameWater.advance(w,120);w.industry.tick(w)
	app.simulation=SimulationSession.new(w);app.simulation.publish();app._sync_snapshot()
	app._create_view()
	app.view.update_lighting(2);app.camera_controller.input_blocked=true;app.camera_controller.height_sampler=Callable();app.ui.hide();app.view.selection.hide()
	app.camera_target=b.world_position()+Vector3(-2,0,0);app.distance=28;app.yaw=1.0;app.tilt=.65;app._update_camera()
	print("G2 power ",b.stats)
	await capture("14-dam-g2")
	problem=preload("res://scripts/water/hydro_power.gd").upgrade(w,b)
	if not problem.is_empty():push_error(problem);quit(1);return
	for i in 4:w.GameWater.advance(w,120);w.industry.tick(w)
	await capture("15-dam-kaplan")
	app.ui.show();app._refresh_summary();app._show_overview();app.water_panel=preload("res://scripts/water/game_water_panel.gd").new();app.water_panel.game=app;app.ui.add_child(app.water_panel)
	app.water_panel._process(1)
	app.water_panel.get_child(0).get_child(1).current_tab=1
	await capture("16-dam-controls")
	print("DAM_CAPTURE: actual placed G2/G3; water balance ",w.surface_water.balance_error())
	app.free();quit()
