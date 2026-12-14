extends SceneTree
## Run with --headless for gameplay, or a renderer to capture the same four recoveries.
var checks := 0
var failures := 0
var app
var camera: Camera3D

func _init() -> void:
	run.call_deferred()

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func capture(id: int, tag: String) -> void:
	if not camera: return
	for label in app.view.find_children("*","Label3D",true,false): label.visible = false
	app.view.selection.visible = false
	var index := id-6
	var target: Vector3 = app.state.Frontier.ruin_center(id)
	target.y = [2.8,2.25,2.84,3.93][index]
	camera.size = [17.7,21.3,28.0,32.3][index]
	var angle := Vector3(1,.86,.55) if id==7 else Vector3(.50,.86,1)
	camera.position = target + angle.normalized() * 34
	camera.look_at(target)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/warehouse_%d_%s.jpg" % [index+1, tag]
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK, "Save "+path)

func check_model(id: int, recovered: bool) -> void:
	var frontier = app.view.frontier_view
	var node: Node3D = frontier.get_node("RuinedWarehouse%d" % (id-5))
	var body := node.find_children("*","StaticBody3D",true,false)
	expect(body.size()==(2 if id==8 else 1),"Wing count")
	for part in body:
		expect(part.get_meta("entity_id")==id and part.get_meta("category")=="ruin","Selection %d"%id)
	var site: Dictionary = app.state.Frontier.RUINS[id]
	var limits := Vector2(site.area.size)*Definitions.TILE_SIZE*.5 + Vector2.ONE*.001
	for detail in ["near","medium","far"]:
		var shell: MeshInstance3D = node.find_child("Shell_"+detail,true,false)
		var loot: MeshInstance3D = frontier.ruin_salvage[id].get_node("Salvage_"+detail)
		var plants: Node3D = frontier.ruin_vegetation[id]
		expect(plants.visible==app.view.state.frontier.ruin_overgrowth.get(str(id),true),"Saved vegetation %d"%id)
		var parts := [shell,loot]
		for group in ["Vines","Ledges","Meadow","Understory"]:
			expect(plants.has_node(group+"_"+detail),"Foliage %d %s %s"%[id,group,detail])
		for layer in plants.get_children():
			if not layer.name.ends_with("_"+detail): continue
			parts.append(layer)
			expect(layer.visibility_range_begin==shell.visibility_range_begin and layer.visibility_range_end==shell.visibility_range_end,"Plant detail range")
			expect(layer.get_aabb().end.y<frontier.ruin_labels[id].position.y,"Clear label")
		if not recovered: check_materials(parts,id,detail)
		expect(shell.is_visible_in_tree() and loot.is_visible_in_tree()!=recovered,"Salvage visibility %d %s"%[id,detail])
		expect(shell.visibility_range_begin == loot.visibility_range_begin and shell.visibility_range_end == loot.visibility_range_end,"LOD ranges")
		for part in parts:
			var bounds: AABB = part.get_aabb()
			expect(bounds.position.x >= -limits.x and bounds.end.x <= limits.x and bounds.position.z >= -limits.y and bounds.end.z <= limits.y, "Bounds %d"%id)
	expect(frontier.ruin_labels[id].text.ends_with("SALVAGED" if recovered else "SURVIVAL"), "Status %d"%id)

func check_materials(parts: Array,id: int,level: String) -> void:
	var materials := {}
	for part in parts:
		for surface in part.mesh.get_surface_count():
			var mat := part.get_active_material(surface) as StandardMaterial3D
			materials[mat.resource_name]=mat
			var colors: PackedColorArray = part.mesh.surface_get_arrays(surface)[Mesh.ARRAY_COLOR]
			expect(mat.vertex_color_use_as_albedo and not colors.is_empty(),"Tint on "+mat.resource_name)
			if mat.resource_name=="Warehouse_bond":
				expect(colors[0].r>colors[0].b,"Warm brick tint at "+level)
	var required := {6:["bond","clay","enamel"],7:["sheet","scale","steel"],8:["bond","zinc","steel"],9:["sheet","yellow","steel"]}
	for key in ["wood","concrete","iron"]+required[id]:
		var mat:=materials.get("Warehouse_"+key) as StandardMaterial3D
		expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,"Relief and roughness %d %s %s"%[id,key,level])
	expect(materials.has("Warehouse_leaves") and materials.has("Warehouse_grass"),"Vegetation textures")
	expect(not materials.has("Warehouse_wall"),"No legacy wall map")

func run() -> void:
	# Keep the legacy hangar plot in the works yard free of random starter caches.
	seed(241214)
	DirAccess.make_dir_recursive_absolute("res://test-results")
	app = load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed = 0
	app.set_process(false)
	app.ui.hide()
	await process_frame
	var w: WorldState = app.simulation._world
	w.needs_enabled = false
	w.elapsed = 10.25 * Definitions.SECONDS_PER_HOUR
	var mira := w.settlers[2]
	app.simulation.publish()
	app._sync_snapshot()
	app.view.update_people()
	if DisplayServer.get_name() != "headless":
		app.view.update_lighting(1)
		camera = Camera3D.new()
		root.add_child(camera)
		camera.projection = Camera3D.PROJECTION_ORTHOGONAL
		camera.current = true
	expect(not w.frontier.recover_ruin(w,mira,99), "Unknown ruins rejected")
	expect(not w.frontier.recover_ruin(w,w.settlers[0],6), "Survival required")
	for id in range(6,10):
		var site: Dictionary = w.Frontier.RUINS[id]
		var area: Rect2i = site.area
		var tile := w.Frontier.ruin_approach(id)
		var yard := Rect2i(99,41,9,7)
		for x in range(area.position.x,area.end.x):
			for y in range(area.position.y,area.end.y):
				var open := id==8 and yard.has_point(Vector2i(x,y))
				expect(w.walkable(Vector2i(x,y)) == open, "Movement at %d,%d"%[x,y])
		expect(w.walkable(tile), "Clear approach")
		expect(not w.frontier.placement_error(w,"tent",area.position,0,-1).is_empty(), "Protected footprint")
		app._select("ruin",id)
		check_model(id,false)
		expect(app.view.selection.get_child_count()==(6 if id==8 else 4), "Selection outline")
		for good in site.goods:
			expect(app.live_details.text.contains(Definitions.GOODS[good].name), "Listed "+good)
			expect(mira.can_carry(good), "Carry "+good)
			for other in range(6,id):
				expect(not w.Frontier.RUINS[other].goods.has(good),"Distinct "+good)
		await capture(id,"intact")
		var toggle:=app.inspector.get_node_or_null("Overgrowth") as CheckButton
		expect(toggle!=null and toggle.button_pressed,"Warehouse starts overgrown")
		if toggle:
			toggle.button_pressed=false
			expect(not app.view.frontier_view.ruin_vegetation[id].visible and app.view.frontier_view.ruin_salvage[id].visible,"Clearing preserves goods")
			await capture(id,"bare")
			toggle.button_pressed=id%2==0
		var order: Dictionary = app._command("recover_ruin",{"settler":mira.id,"ruin":id})
		expect(order.ok and mira.work_tile==tile, "Routed to %d"%id)
		w.frontier.tick(w)
		expect(id not in w.frontier.recovered_houses, "No remote salvage")
		if id == 7:
			var mid := "res://test-results/warehouses_en_route.json"
			expect(w.save_to(mid)==OK,"Save during travel")
			var resumed := WorldState.load_from(mid)
			if resumed:
				var traveller := resumed.settlers[2]
				expect(traveller.work_tile==tile and not traveller.path.is_empty(),"Restored destination")
				traveller.move_for(86400)
				resumed.frontier.tick(resumed)
				expect(resumed.frontier.recovered_houses == [6,7], "Recovered correct warehouse after loading")
			else:
				expect(false, "Restore during travel")
			DirAccess.remove_absolute(mid)
		for i in range(600):
			w.advance(Definitions.TICK)
			if id in w.frontier.recovered_houses: break
		expect(id in w.frontier.recovered_houses, "Settler arrived at %d"%id)
		expect(not w.frontier.recover_ruin(w,mira,id),"No duplicate recovery")
		expect(not w.frontier.ruin_recovered and not w.recipe_unlocked("inspect_engine"),"Garage progression separate")
		for good in site.goods:
			var quantity := 0.0
			for pile in w.ground_goods:
				if pile.cell==tile and pile.good==good: quantity += pile.quantity
			expect(quantity==site.goods[good], "Drop "+good+" at %s"%tile)
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people()
		app._select("ruin",id)
		expect(app.live_details.text.contains("Salvaged"),"Inspector refresh")
		for other in range(6,10): check_model(other,other<=id)
		await capture(id,"salvaged")
		print("Warehouse ",id," · ",tile," · ",site.goods)
	var path := "res://test-results/ruined_warehouses_save.json"
	expect(w.save_to(path)==OK,"Saved warehouses")
	var loaded := WorldState.load_from(path)
	expect(loaded!=null and loaded.frontier.recovered_houses == [6,7,8,9], "Restore all four")
	if loaded:
		await process_frame
		app.view.state = WorldSnapshot.new(loaded)
		app.view.frontier_view.free()
		app.view.frontier_view = preload("res://scripts/frontier_view.gd").new()
		app.view.add_child(app.view.frontier_view)
		app.view.frontier_view.build(app.view)
		for id in range(6,10):
			expect(loaded.frontier.ruin_overgrowth.get(str(id),true)==(id%2==0),"Independent warehouse planting survives reload")
			check_model(id,true)
		for id in range(6,10):
			expect(not loaded.frontier.recover_ruin(loaded,loaded.settlers[2],id),"Already recovered after load")
		var start := Vector2i(102,49)
		var yard := Vector2i(102,43)
		var driver := loaded.settlers[0]
		driver.position = Definitions.tile_center(start)
		var cart := loaded.Carts.create(loaded,start,"pickup")
		cart.fuel_metres = 500
		expect(loaded.Carts.assign_driver(loaded,cart,driver),"Board pickup")
		loaded.Carts.tick(loaded)
		expect(loaded.Carts.order(loaded,cart,yard,false),"Drive through open yard")
		for i in 12: loaded.advance(Definitions.TICK)
		expect(Definitions.world_tile(loaded.Carts.position(cart))==yard,"Pickup reaches yard")
	# Simulate a save from the house release, before these four plots were reserved.
	w.settlers[0].position = w.Frontier.ruin_center(6)
	w.frontier.recovered_houses.assign([1])
	expect(w.save_to(path)==OK,"Write legacy fixture")
	var legacy: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	legacy.frontier.erase("ruin_count")
	var file := FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	var old := WorldState.load_from(path)
	expect(old!=null and old.frontier.recovered_houses==[1],"House save preserved")
	if old:
		expect(6 in old.frontier.omitted_houses, "Skip occupied depot")
		expect(8 in old.frontier.omitted_houses, "Protect loose goods in the old yard")
		expect(7 not in old.frontier.omitted_houses and 9 not in old.frontier.omitted_houses,"Keep free sites")
		expect(old.walkable(Vector2i(47,86)),"Existing occupier stays reachable")
		expect(not old.frontier.recover_ruin(old,old.settlers[2],6),"Omitted warehouse unavailable")
		expect(old.save_to(path)==OK,"Persist exclusions")
		var again := WorldState.load_from(path)
		expect(again!=null and again.frontier.omitted_houses==old.frontier.omitted_houses,"Restore exclusions")
	DirAccess.remove_absolute(path)
	await process_frame
	await process_frame
	if camera: camera.queue_free()
	app.queue_free()
	for i in 8: await process_frame
	print("RUINED_WAREHOUSES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
