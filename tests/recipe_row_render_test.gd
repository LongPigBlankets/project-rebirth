extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func settle() -> void:
	for i in range(8): await process_frame
func publish(w) -> void:
	app.simulation.publish(); app._sync_snapshot(); app._refresh_live_details()
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	app.set_process(false)
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true; w.needs_enabled=false
	for r in w.resources:
		if Rect2i(34,25,25,25).has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(25,50):
		for x in range(34,59): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var b:=w.place_building("workshop",Vector2i(40,35),0,true)
	w.set_recipe(b,"make_bottles"); w.stock.glass=2
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.camera_target=b.world_position(); app.distance=38; app._update_camera()
	app._select("building",b.id); app.toggle_details(); await settle()
	expect(app.recipe_row.recipe_id=="make_bottles","Initial dropdown equation")
	expect(not app.recipe_row.all_inputs_ready,"Missing glass amber dot")
	expect(app.recipe_row.terms[0].tooltip_text.contains("2/3"),"Hover available/required")
	w.stock.glass=3; publish(w); await settle()
	expect(app.recipe_row.all_inputs_ready,"Dot turns green when inputs arrive")
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-recipe-row-bottles.png")
	var picker: OptionButton=app.inspector.find_child("RecipePicker",true,false)
	for i in range(picker.item_count):
		if picker.get_item_metadata(i)=="bottle_water":
			picker.select(i); picker.item_selected.emit(i); break
	await settle()
	expect(app.recipe_row.recipe_id=="bottle_water","Dropdown replaces equation immediately")
	expect(app.recipe_row.equation.has_node("Input_bottles") and app.recipe_row.equation.has_node("Input_water") and app.recipe_row.equation.has_node("Output_bottled_water"),"Quantity icons on both sides of equals")
	var chamber:=w.place_building("process_chamber",Vector2i(48,35),0,true)
	w.set_recipe(chamber,"steel_g2")
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings(); app._select("building",chamber.id)
	await settle()
	var y: float=-1
	for item in app.recipe_row.equation.get_children():
		var center: float=item.position.y+item.size.y*0.5
		if y<0: y=center
		expect(absf(center-y)<1,"Equation remains one horizontal row")
	expect(absf(app.recipe_row.indicator.get_global_rect().get_center().y-app.recipe_row.equation.get_global_rect().get_center().y)<1,"Readiness dot aligned with equation")
	expect(app.inspector.size.x<600,"Equation does not expand inspector width")
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-recipe-row-steel.png")
	expect(app.recipe_row.terms[0].tooltip_text.contains("II+"),"Grade requirement in hover")
	w.set_recipe(chamber,"steel_g1")
	chamber.stats.industrial_batch={"recipe":"steel_g1","inputs":{"molten_hematite":12,"carbon":2}}
	publish(w)
	picker=app.inspector.find_child("RecipePicker",true,false)
	for i in range(picker.item_count):
		if picker.get_item_metadata(i)=="steel_g2": picker.select(i); picker.item_selected.emit(i); break
	await settle()
	expect(app.recipe_row.recipe_id=="steel_g1","Rejected change retains actual batch equation")
	expect(app.recipe_row.all_inputs_ready,"Reserved inputs count as available in inspector")
	print("RECIPE_ROW_RENDER: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
