extends SceneTree
## Pictures of the repairable sites, their panels and a repaired works.
## AGENT_GODOT_WINDOW=1 godot --script tests/restoration_capture.gd -- <folder>
const Restoration=preload("res://scripts/restoration.gd")
var app
var folder:=""

func _init() -> void: run.call_deferred()

func shot(label:String) -> void:
	for i in 16: await process_frame
	RenderingServer.force_draw(false)
	if root.get_texture().get_image().save_png(folder.path_join(label+".png"))!=OK: quit(1)

func interface(on:bool) -> void:
	for c in app.get_children():
		if c is CanvasLayer: c.visible=on

func publish() -> void:
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people(1.,1.)

func run() -> void:
	folder=OS.get_cmdline_user_args()[0]
	root.mode=Window.MODE_WINDOWED
	root.size=Vector2i(1600,900)
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	var w:WorldState=app.simulation._world
	w.elapsed=11.*3600.
	publish()
	app.view.lighting.rain_override=0.
	app.view.update_lighting(1)
	interface(false)
	if "ruin_references" in OS.get_cmdline_user_args():
		for v in [[1,"bungalow",16.],[11,"mill",32.],[15,"refinery",78.]]:
			var p:=w.Frontier.ruin_center(v[0])
			app.camera_controller.survey(Vector2(p.x,p.z),.58,.75,v[2])
			await shot(v[1])
		quit()
		return
	if "valley_power" in OS.get_cmdline_user_args():
		var centre:=Restoration.centre("valley_power")
		for v in [["central_valley",0.,14.,.46,1.02,285.],["station",11.,0.,.51,.78,181.],["west_lot",-42.,-34.,-.28,.85,55.],
				["fallen_stack",27.,15.,-.78,1.3,62.],["hinge",9.,1.,1.99,.71,38.],
				["stack_plan",28.,14.,0.,1.43,72.],
				["hall",5.,-35.,.63,.76,31.],["boiler",3.,27.,.64,.54,37.],["switchyard",0.,-44.,1.99,.92,48.],["tank",8.,-15.,.95,.52,26.],
				["filter_hall",46.,-53.,1.98,1.05,59.],["cracked",9.,20.,.9,.97,83.]]:
			if "stack_only" in OS.get_cmdline_user_args() and v[0] not in ["fallen_stack","hinge","stack_plan"]: continue
			app.camera_controller.survey(Vector2(centre.x+v[1],centre.z+v[2]),v[3],v[4],v[5])
			await shot(v[0])
		interface(true)
		app._visit_yard("valley_power")
		await shot("valley_panel")
		quit()
		return
	for key in Restoration.SITES:
		var c:=Restoration.centre(key)
		for v in [["",.35,.62,62.],["_wide",-.6,.42,260.]]:
			app.camera_controller.survey(Vector2(c.x,c.z),v[1],v[2],v[3])
			await shot(key+v[0])
	# The mine with its shed searched, one repair under way and the panel open.
	w.frontier.yards.mine.found=true
	w.frontier.yards.mine.stores={"welding_equipment":2,"construction_equipment":1,"mining_equipment":2,"concrete_block":40,"steel":25,"wire":20}
	var mine:=Restoration.modules(w,"mine")
	Restoration.start(w,mine[0])
	mine[0].construction_progress=30000.
	mine[0].status="Repairing · 8.3 / 24 h"
	publish()
	interface(true)
	app._visit_yard("mine")
	await shot("panel_site")
	app._select("building",mine[0].id)
	await shot("panel_repairing")
	app._select("building",mine[1].id)
	await shot("panel_module")
	app._select("substation",0)
	await shot("panel_region")
	# The flats: derelict, then repaired with residents. Then the storehouse.
	app._visit_yard("apartments")
	var flats=Restoration.modules(w,"apartments")[0]
	app._select("building",flats.id)
	await shot("panel_flats")
	flats.stats.erase("derelict")
	flats.condition=1.
	flats.status="Repaired"
	for s in w.settlers.slice(3,9): Restoration.house(w,flats,[s])
	w.stock.insulation=60
	flats.stats.heating="wood"
	publish()
	app.view.refresh_buildings()
	app._select("building",flats.id)
	await shot("panel_residents")
	w.settlers[3].sleep_seconds=86400+30000
	Restoration.Rest.rise(w,w.settlers[3])
	publish()
	app._select("settler",w.settlers[3].id)
	await shot("panel_settler")
	var store:=preload("res://scripts/outskirt_sites.gd").STOREHOUSE
	w.frontier.store_83_surveyed.append_array(["dispatch","rubble"])
	publish()
	app._select("ruin",store)
	app.camera_target=w.Frontier.ruin_center(store)
	app.distance=34
	app._update_camera()
	await shot("panel_store")
	# The works restored and producing.
	interface(false)
	for b in Restoration.modules(w,"works"):
		b.stats.erase("derelict")
		b.condition=1.
		b.status="Producing"
	publish()
	app.view.refresh_buildings()
	app.view.update_people(1.,1.)
	var c:=Restoration.centre("works")
	app.camera_controller.survey(Vector2(c.x,c.z),.35,.62,62.)
	await shot("works_repaired")
	quit()
