extends SceneTree
## Pictures of built vehicles and the half-speed recipe panel.
## AGENT_GODOT_WINDOW=1 godot --script tests/vehicle_capture.gd -- <folder>
var app
var folder:=""

func _init() -> void: run.call_deferred()

func shot(label:String) -> void:
	for i in 16: await process_frame
	RenderingServer.force_draw(false)
	if root.get_texture().get_image().save_png(folder.path_join(label+".png"))!=OK: quit(1)

func publish() -> void:
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.view.update_people(1.,1.)

func order(good:String,grade:int,label:String) -> String:
	for r in preload("res://scripts/data/catalog.gd").document("production").recipes:
		if r.product_family==good and int(r.produces[0].grade)==grade and r.production.label==label: return r.id
	return ""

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
	w.research.cheat_unlock_all=true
	var works=null
	for radius in range(8,40):
		for x in range(-radius,radius+1):
			if works==null: works=w.place_building("assembly_g2",w.depot+Vector2i(x,radius),0,true)
	var tools=null
	for radius in range(8,40):
		for x in range(-radius,radius+1):
			if tools==null: tools=w.place_building("machine_tool_g4",w.depot+Vector2i(x,-radius),0,true)
	if works==null or tools==null:
		push_error("No room"); quit(1); return
	for token in ["car@2","pickup_truck@2","truck","motorised_cart","wheelbarrow","car@4"]: w.Carts.build(w,works,token,1)
	publish()
	app.view.lighting.rain_override=0.
	app.view.update_lighting(1)
	var at:=Definitions.tile_center(works.entrance_tile())
	for c in app.get_children():
		if c is CanvasLayer: c.visible=false
	app.camera_controller.survey(Vector2(at.x,at.z),.5,.75,42.)
	await shot("fleet")
	# Side by side on open ground, facing the same way.
	var row:Array=w.frontier.carts.filter(func(c): return c.vehicle_kind in ["car","pickup"] and not c.get("broken",false))
	for i in row.size():
		var place:Vector3=Definitions.tile_center(w.depot)+Vector3(8+4*i,0,6)
		row[i].position=[place.x,0,place.z]
	publish()
	var line:=Definitions.tile_center(w.depot)+Vector3(14,0,6)
	app.camera_controller.survey(Vector2(line.x,line.z),.5,.45,20.)
	await shot("cars")
	for c in app.get_children():
		if c is CanvasLayer: c.visible=true
	for cart in w.frontier.carts:
		if w.Carts.electric(cart): app._select("cart",int(cart.id))
	await shot("panel_electric_car")
	w.set_recipe(tools,order("tool",6,"Workshop / machine tool"))
	publish()
	app._select("building",tools.id)
	await shot("panel_half_speed")
	w.set_recipe(works,order("pickup_truck",2,"Garage"))
	publish()
	app._select("building",works.id)
	await shot("panel_pickup")
	var clinic=null
	for radius in range(8,40):
		for x in range(-radius,radius+1):
			if clinic==null: clinic=w.place_building("medical_station_g2",w.depot+Vector2i(radius,x),0,true)
	if clinic!=null:
		clinic.stats.care_day=w.day_index()
		clinic.stats.care_count=7
		publish()
		app._select("building",clinic.id)
		await shot("panel_clinic")
	for cart in w.frontier.carts:
		if cart.vehicle_kind=="lorry":
			cart.fuel_metres=91000.
			publish()
			app._select("cart",int(cart.id))
	await shot("panel_lorry")
	quit()
