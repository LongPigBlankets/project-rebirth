extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	for i in range(10): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-industry-"+name+".png")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true; w.needs_enabled=false
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20),"cooling":Vector2i(-21,20)}
	# Stage an unobstructed industrial test area without changing shipped map content.
	var region:=Rect2i(46,98,32,38)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var n: Dictionary={}
	for kind in offsets:
		var tile: Vector2i=Vector2i(60,114)+offsets[kind]
		var error:=w.placement_error(kind,tile,0)
		expect(error.is_empty(),"Render placement "+kind+": "+error)
		n[kind]=w.place_building(kind,tile,3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0)
	w.stock.engine=1; w.Industry.install_engine(w,n.rudimentary_ventilation,true)
	w.stock["iron@2"]=12; w.stock.charcoal=6; w.stock.coal=12
	for i in range(80): w.industry.tick(w)
	w.stock["tool@2"]=3; w.stock["tool@3"]=2
	w.stock.steel=4; w.stock["steel@2"]=2
	w.advance(60)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.camera_target=Vector3(140,0,256); app.distance=95; app.tilt=0.85; app._update_camera()
	app._select("building",n.process_chamber.id)
	await capture("modules")
	expect(app.live_details.text.contains("Connected"),"Inspector shows actual module connections")
	app._select("building",n.rudimentary_ventilation.id)
	await capture("ventilation")
	app._close_left_panel(); app._toggle_overlay("research")
	await capture("research")
	expect(app.research_panel.cards.size()==w.research.TOPICS.size()+1,"Every JSON research topic is visible")
	for card in app.research_panel.cards.values(): expect(app.research_panel.graph.get_global_rect().encloses(card.get_global_rect()),"Fit tree includes "+str(card.name))
	app._close_overlays(); app._toggle_overlay("goods")
	app.goods_graph.focus_good("tool")
	await capture("tools")
	app._close_overlays()
	app._toggle_resources()
	app.food_popup.search.text="Tools"
	app.food_popup.search.text_changed.emit("Tools")
	for row in app.food_popup.rows.values(): row.collapsed=false
	await capture("inventory")
	expect(app.food_popup.grade_rows.tool.size()==6,"Inventory exposes all six tool grades")
	expect(app.food_popup.rows.has("steel") and app.food_popup.rows.has("broken_weapons"),"JSON goods appear in resource table")
	app.food_popup.hide()
	app.camera_target=Vector3(231,0,-29); app.distance=50; app.tilt=0.83; app._update_camera()
	await capture("northeast")
	expect(app.view.building_nodes.size()==w.buildings.size(),"Every new module has a rendered building")
	print("INDUSTRY_RENDER_TEST: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
