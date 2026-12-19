extends SceneTree
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w: WorldState=app.simulation._world
	app._set_build_panel(true)
	var menu=app.build_panel.get_node("BuildCatalogue")
	expect(menu.place_buttons.tent.goods_lines[0][1]=={"salvaged_plastic":5,"leather":5},"Tent cost is in the build hover panel")
	expect(menu.place_buttons.kiln.goods_lines[0][1].get("brick")==15,"Kiln hover panel shows bricks")
	var hover: Control=menu.place_buttons.tent._make_custom_tooltip(menu.place_buttons.tent.tooltip_text)
	expect(hover.find_child("Good_salvaged_plastic",true,false)!=null and hover.find_child("Good_leather",true,false)!=null,"Build hover panel draws the cost as good icons")
	expect(not menu.place_buttons.tent.tooltip_text.contains("Cost: "),"Build tooltip text no longer lists the cost as words")
	hover.free()
	app._select("settler",w.settlers[0].id)
	expect(app.carry_amount_control.max_value==2 and app.settler_facts.carry.text=="2/2","Two-unit founder cargo shown in inspector")
	var result: Dictionary=app._command("place_building",{"kind":"tent","tile":Vector2i(40,40)})
	expect(result.ok,"Construction command can spend founder cargo")
	app.view.refresh_buildings(); app._select("building",result.id)
	expect(app.building_facts.beds.text=="0/6","Tent shows six beds in inspector")
	var before:=w.buildings.size()
	result=app._command("place_building",{"kind":"kiln","tile":Vector2i(53,40)})
	expect(not result.ok and w.buildings.size()==before,"Command boundary rejects missing construction materials")
	expect(app.state.placement_error("kiln",Vector2i(53,40),0).contains("0/15"),"Snapshot preview shows current shortage")
	expect(app.state.goods_report.medicine.quantity==10 and app.state.goods_report.salvaged_plastic.quantity==15,"Goods table includes cargo and construction consumption")
	app._set_build_panel(true); menu.set_section("housing")
	for i in range(6): await process_frame
	RenderingServer.force_draw(false); root.get_texture().get_image().save_png("/private/tmp/rebirth-construction-ui.png")
	print("CONSTRUCTION_RENDER_TEST: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
