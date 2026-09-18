extends SceneTree
var app
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	await process_frame
	await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-"+name+".png")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	await process_frame
	var w: WorldState=app.simulation._world
	w.needs_enabled=false
	w.elapsed=12*3600
	w.drop_goods("hematite",3,Vector2i(52,51))
	w.GoodsAccounting.record(w,"hematite",3,0)
	w.GoodsAccounting.record(w,"glass",4,3)
	w.GoodsAccounting.record(w,"bottles",1,0)
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	app.view.update_people()
	app.view.update_lighting(1)
	app.ui.find_child("CloseLeftPanel",true,false).pressed.emit()
	expect(not app.founders_panel.visible and not app.build_panel.visible,"Close hides entire left panel")
	app.metrics.pressed.emit()
	expect(app.founders_panel.visible and app.roster.entries.get_parent().visible,"Top-left settlers count reopens accordion")
	app._close_left_panel()
	app.build_toggle.pressed.emit()
	expect(app.build_panel.visible and not app.founders_panel.visible,"Build reopens its panel from fully closed state")
	app._close_left_panel()
	app.food_button.pressed.emit()
	await process_frame
	var panel=app.food_popup
	expect(panel.visible and panel.rows.size()==Definitions.GOODS.size(),"Resource button opens every good, including zero stock")
	expect(panel.rows.has("hematite") and panel.rows.has("cooked_mushrooms"),"Ore and all food variations have independent rows")
	for good in panel.rows:
		expect(panel.rows[good].get_icon(0)!=null,"Parent icon exists: "+good)
		expect(panel.grade_rows[good]["1"].get_icon(0)==null,"No repeated grade icon: "+good)
	expect(panel.rows.hematite.get_text(1)=="3" and panel.rows.hematite.get_text(2)=="3" and panel.rows.hematite.get_text(4)=="+3","Ore quantity and daily net are visible immediately")
	panel.rows.hematite.collapsed=false
	panel.rows.bottles.collapsed=false
	panel.rows.glass.collapsed=false
	panel.refresh(app.state.goods_report)
	expect(not panel.rows.hematite.collapsed,"Live refresh preserves accordion state")
	await capture("resources-panel")
	expect(app.top_bar.size==Vector2(1920,80),"Expanded resource text keeps top bar at 80px")
	expect(app.menu_button.get_global_rect().end.x<=1920,"Top bar controls remain on screen")
	panel.search.text="hematite"
	panel.search.text_changed.emit("hematite")
	expect(panel.rows.hematite.visible and not panel.rows.wood.visible,"Search filters parent and child rows together")
	panel.search.text=""
	panel.search.text_changed.emit("")
	var esc:=InputEventKey.new()
	esc.pressed=true
	esc.physical_keycode=KEY_ESCAPE
	app._input(esc)
	expect(not panel.visible and not app.game_menu.visible,"Escape closes inventory before opening pause menu")
	var click:=InputEventMouseButton.new()
	click.button_index=MOUSE_BUTTON_LEFT
	click.pressed=true
	app.stock_label.gui_input.emit(click)
	expect(panel.visible,"Clicking non-food resources also opens inventory")
	panel.find_child("CloseResources",true,false).pressed.emit()
	expect(not panel.visible,"Inventory close button works")
	app.camera_target=Definitions.tile_center(Vector2i(52,51))
	app.distance=24
	app._update_camera()
	await capture("hematite-ore")
	print("RESOURCES_PANEL_RENDER_TESTS: %d checks, %d failures"%[checks,failures])
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)
