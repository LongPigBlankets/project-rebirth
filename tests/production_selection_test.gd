extends SceneTree
var failures:=0
func expect(ok:bool,label:String) -> void:
	if not ok: failures+=1;push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	var shop:=w.place_building("workshop",Vector2i(10,10),0,true)
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=Definitions.tile_center(shop.work_tiles()[0])
	w.settlers.append(s)
	expect(w.assign(s,"Work",shop.id),"Staff workshop")
	s.position=Definitions.tile_center(s.work_tile)
	s.path.clear()
	var app:=preload("res://scripts/main.gd").new()
	app.simulation=SimulationSession.new(w)
	app.simulation.publish()
	app.inspector=VBoxContainer.new()
	root.add_child(app.inspector)
	app._recipe_controls(app.state.get_building(shop.id))
	var search:=app.inspector.get_node("RecipeSearch") as LineEdit
	var picker:=app.inspector.get_node("RecipePicker") as OptionButton
	search.text_changed.emit("locomotive G1 recover")
	expect(picker.item_count==1,"Find the abandoned depot order")
	var selected:String=picker.get_item_metadata(0)
	expect(app.simulation.submit("recipe",{"building":shop.id,"recipe":selected}).ok,"Accept selection")
	shop.progress=Definitions.RECIPES[selected].duration-1
	w.advance(Definitions.TICK)
	expect(w.stock.locomotive==1,"Working crew completes the field order on the normal clock")
	app.simulation.publish()
	var spec:Dictionary=Definitions.RECIPES[selected].production
	expect(app.state.production_state.get(spec.reserve)==1,"Spent site visible in snapshot")
	var building=app.state.get_building(shop.id)
	var ready:Dictionary=preload("res://scripts/recipe_row.gd").availability(app.state,building,Definitions.RECIPES[selected])
	expect(not ready.ready,"Depleted site blocks a second claim")
	w.save_to("user://production-selection-test.json")
	var loaded:=WorldState.load_from("user://production-selection-test.json")
	expect(loaded.production_state.get(spec.reserve)==1 and loaded.stock.locomotive==1,"Save retains the wreck and depletion")
	var lines:=OptionButton.new()
	app._fill_recipe_picker(lines,Definitions.BUILDING_TYPES.flow_heater_g1.allowed_recipes,"","cryogenic","flow_heater_g1")
	expect(lines.item_count==1 and lines.get_item_metadata(0)=="order_olefins_2_6289d6061530","Find order by supporting module")
	var guide:String=lines.get_popup().get_item_tooltip(0)
	expect(guide.contains("Heat Exchanger") and guide.contains("Condenser G3") and guide.contains("Process Column"),"Tooltip lists every stage")
	lines.free()
	app.inspector.free()
	app.camera_controller.camera.free()
	app.camera_controller.free()
	app.free()
	print("PRODUCTION_SELECTION_TEST: %d failures"%failures)
	quit(1 if failures else 0)
