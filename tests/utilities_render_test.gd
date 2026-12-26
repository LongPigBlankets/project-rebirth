extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func settle() -> void:
	for i in range(8): await process_frame
func capture(name: String) -> void:
	await settle(); RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-utilities-"+name+".png")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0; app.set_process(false)
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true; w.needs_enabled=false
	for r in w.resources:
		if Rect2i(50,100,30,20).has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(100,120):
		for x in range(50,80): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var heat:=w.place_building("heat_source",Vector2i(54,106),0,true)
	var carbon:=w.place_building("carbon_feeder",Vector2i(66,106),0,true)
	expect(heat!=null and carbon!=null,"Both stand")
	if heat==null or carbon==null: quit(1); return
	w.stock.coal=3; w.stock.charcoal=2
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.camera_target=heat.world_position(); app.distance=38; app._update_camera()
	app._select("building",heat.id); await settle()
	expect(app.recipe_row.equation.has_node("Input_coal") and app.recipe_row.equation.has_node("Output_heat"),"Heat Source shows real output equation")
	expect(app.recipe_row.all_inputs_ready,"Coal input readiness")
	var picker: OptionButton=app.inspector.find_child("RecipePicker",true,false)
	for i in range(picker.item_count):
		if picker.get_item_metadata(i)=="heat_charcoal": picker.select(i); picker.item_selected.emit(i); break
	await settle()
	expect(app.recipe_row.equation.has_node("Input_charcoal") and app.recipe_row.equation.has_node("Output_heat"),"Heat Source accepts charcoal via dropdown")
	await capture("heat-source")
	app._select("building",carbon.id); await settle()
	expect(app.recipe_row.equation.has_node("Input_coal") and app.recipe_row.equation.has_node("Output_carbon"),"Carbon Source accepts coal and shows Carbon output")
	await capture("carbon-source")
	var count:=w.settlers.size()
	app.debug_terminal.command_entered.emit("spawn settler 10")
	await settle(); app._refresh_roster()
	expect(w.settlers.size()==count+10 and app.state.settlers.size()==count+10,"Terminal publishes ten new settlers")
	expect(app.view.people_nodes.size()==w.settlers.size(),"Every spawned settler has a visible/selectable actor")
	app._close_left_panel(); app._toggle_overlay("goods"); app.goods_graph.focus_good("heat")
	expect(app.goods_graph.recipes.has("heat_coal") and app.goods_graph.recipes.has("heat_charcoal"),"Goods graph includes both heat recipes")
	await capture("heat-graph")
	app._close_overlays(); app._toggle_resources()
	expect(app.food_popup.rows.has("heat") and app.food_popup.rows.has("carbon"),"Resource table includes both local goods")
	print("UTILITIES_RENDER: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
