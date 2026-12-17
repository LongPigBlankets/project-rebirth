extends SceneTree
## Icons installed in assets/goods/ as the game draws them: in the Resources panel and in a
## recipe row. Needs a window; saves captures to test-results/goods-icons/.
const Icons := preload("res://scripts/good_icons.gd")
const STARTER_ART := ["scrap","plastic","leather","blunt_weapons","medicine"]
const GOODS := ["scrap","wire","broken_glass","car"]
const FILES := ["mixed_scrap","broken_glass","car","e_waste","broken_electronics","stale_diesel","broken_car","wire","fastener","frame","insulator","moving_parts","sheet","tool","vessel"]
var app
var failures := 0

func expect(ok: bool,label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void: run.call_deferred()

func settle() -> void:
	for i in range(8): await process_frame

func capture(label: String) -> void:
	await settle()
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/goods-icons/"+label+".png")==OK,"Saved "+label)

func run() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results/goods-icons")
	for file in FILES+STARTER_ART:
		var icon: Texture2D = Icons.icon(file)
		expect(ResourceLoader.exists(Icons.INSTALLED%file) and icon!=null and icon.get_size()==Vector2(Icons.INSTALLED_SIZE,Icons.INSTALLED_SIZE),"Installed icon is used, scaled once: "+file)
		expect(Icons.icon(file)==icon,"Installed icon is cached: "+file)
	expect(Icons.installed("wood")==null and Icons.icon("wood").get_size()==Vector2(Icons.INSTALLED_SIZE,Icons.INSTALLED_SIZE),"A good with no installed icon keeps its silhouette")

	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	app.set_process(false)
	await process_frame
	var w: WorldState = app.simulation._world
	await check_starting_supplies(w)
	w.research.cheat_unlock_all = true
	w.needs_enabled = false
	w.elapsed = 12*3600
	for good in GOODS:
		expect(Definitions.GOODS.has(good),"The catalogue has the good: "+good)
		w.GoodsAccounting.record(w,good,5,0)
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_summary()
	app.food_button.pressed.emit()
	await process_frame
	var panel = app.food_popup
	for good in GOODS:
		expect(panel.rows[good].get_icon(0)==Icons.icon(good),"Resources row shows the installed icon: "+good)
	panel.search.text = "metal scrap"
	panel.search.text_changed.emit("scrap")
	expect(panel.rows.scrap.visible,"Metal Scrap is searchable by its new name")
	await capture("resources-scrap")
	panel.search.text = "glass"
	panel.search.text_changed.emit("glass")
	await capture("resources-glass")
	panel.search.text = "car"
	panel.search.text_changed.emit("car")
	await capture("resources-car")
	panel.search.text = ""
	panel.search.text_changed.emit("")
	await capture("resources-all")
	panel.find_child("CloseResources",true,false).pressed.emit()

	for r in w.resources:
		if Rect2i(34,25,25,25).has_point(r.cell): r.quantity = 0; r.exhausted = true
	for y in range(25,50):
		for x in range(34,59): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var b := w.place_building("workshop",Vector2i(40,35),0,true)
	expect(b!=null,"The workshop is placed: "+w.placement_error("workshop",Vector2i(40,35),0,-1,true))
	if b==null:
		quit(1)
		return
	w.set_recipe(b,"scrap_tools")
	app.simulation.publish()
	app._sync_snapshot()
	app.view.refresh_buildings()
	app.camera_target = b.world_position()
	app.distance = 38
	app._update_camera()
	app._select("building",b.id)
	await settle()
	expect(app.recipe_row.recipe_id=="scrap_tools","The recipe row shows tools from scrap")
	var term = app.recipe_row.equation.get_node_or_null("Input_scrap")
	expect(term!=null,"The recipe row has a scrap input")
	if term!=null:
		var shown: Array = term.find_children("*","TextureRect",true,false)
		expect(shown.size()>0 and shown[0].texture==Icons.icon("scrap"),"The recipe row shows the installed scrap icon")
	await capture("recipe-scrap-tools")
	await check_drops(w)
	print("GOODS_ICONS_INSTALLED_RENDER_TESTS: %d failures"%failures)
	app.queue_free()
	await process_frame
	quit(1 if failures else 0)

func check_starting_supplies(w:WorldState) -> void:
	var manifest:Dictionary=preload("res://scripts/data/catalog.gd").document("starting_supplies")
	expect(Icons.name_of("scrap")=="Metal Scrap" and Icons.name_of("alloy_scrap")=="Alloy Scrap","Metal and alloy scrap remain distinct")
	app.view.update_people()
	app.food_button.pressed.emit()
	for good in manifest:
		var row:TreeItem=app.food_popup.rows[good]
		expect(row.visible and row.get_icon(0)==Icons.icon(good) and row.get_text(1)==str(int(manifest[good])),"Starting inventory matches "+good)
	await capture("starting-inventory")
	app.food_button.pressed.emit()
	var checked:={}
	for s in w.settlers:
		var carry:Node3D=app.view.people_nodes[s.id].get_node("CarryVisual")
		if not s.carried_amount:
			expect(not carry.visible,"Empty hands have no sprite")
			continue
		var good:String=s.carried_good
		expect(carry.visible,"Carrying "+good)
		if good in STARTER_ART:
			var sprite:=carry.get_node_or_null("CargoSprite") as Sprite3D
			expect(sprite!=null and sprite.texture==Icons.icon(good),"Matching cargo sprite for "+good)
		else:
			expect(carry.get_child(0).mesh is CylinderMesh,"Keep existing log and empty bottle models")
		if checked.has(good): continue
		checked[good]=true
		app._select("settler",s.id)
		expect(app.settler_facts.carry.icon==Icons.icon(good) and app.carry_goods_control.icon==Icons.icon(good),"Inspector shows "+good)
	expect(checked.size()==manifest.size(),"All starting goods have carriers")
	app._close_left_panel()
	app.view.selection.hide()
	app.camera_target=Vector3(99,0,100)
	app.yaw=PI-0.2
	app.distance=13.0
	app._update_camera()
	await capture("starting-carriers")

func check_drops(w:WorldState) -> void:
	var first:=w.ground_goods.size()
	for i in STARTER_ART.size():
		w.drop_goods(STARTER_ART[i],5,Vector2i(44+i,44),true)
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	for i in STARTER_ART.size():
		var node:Node3D=app.view.ground_good_nodes[first+i]
		var sprite:=node.get_node_or_null("CargoSprite") as Sprite3D
		expect(sprite!=null and sprite.texture==Icons.icon(STARTER_ART[i]),"Matching dropped sprite for "+STARTER_ART[i])
	app._close_left_panel()
	app.view.selection.hide()
	app.camera_target=Vector3(93,0,89)
	app.yaw=0.0
	app.distance=9.0
	app._update_camera()
	await capture("starting-piles")
