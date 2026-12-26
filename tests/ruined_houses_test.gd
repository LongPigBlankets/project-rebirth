extends SceneTree
## Run with --headless for gameplay, or a renderer to capture the same five recoveries.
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
	var target: Vector3 = app.state.Frontier.ruin_center(id)
	target.y = [0, 2.25, 3.74, 1.64, 3.55, 3.37][id]
	camera.size = [0, 11.0, 13.35, 10.7, 12.2, 14.85][id]
	var distance: float = {"medium":65.0,"far":135.0}.get(tag,23.0)
	camera.position = target + Vector3(.45,.81,1).normalized() * distance
	camera.look_at(target)
	for i in 6: await process_frame
	RenderingServer.force_draw(false)
	var path := "res://test-results/house_%d_%s.jpg" % [id, tag]
	expect(root.get_texture().get_image().save_jpg(path,.94)==OK, "Save "+path)

func check_model(id: int, recovered: bool) -> void:
	var frontier = app.view.frontier_view
	var node: Node3D = frontier.get_node("RuinedHouse%d" % id)
	var body := node.find_children("*","StaticBody3D",true,false)
	expect(body.size()==1 and body[0].get_meta("entity_id")==id and body[0].get_meta("category")=="ruin","Selection %d"%id)
	var site: Dictionary = app.state.Frontier.RUINS[id]
	var limits := Vector2(site.area.size)*Definitions.TILE_SIZE*.5 + Vector2.ONE*.001
	var plants: Node3D = node.find_child("Overgrowth",true,false)
	expect(plants!=null and plants.visible==app.view.state.frontier.ruin_overgrowth.get(str(id),true),"Saved vegetation %d"%id)
	if not plants: return
	for detail in ["near","medium","far"]:
		var shell: MeshInstance3D = node.find_child("Shell_"+detail,true,false)
		var loot: MeshInstance3D = frontier.ruin_salvage[id].get_node("Salvage_"+detail)
		expect(shell.is_visible_in_tree() and loot.is_visible_in_tree()!=recovered,"Salvage visibility %d %s"%[id,detail])
		expect(shell.visibility_range_begin == loot.visibility_range_begin and shell.visibility_range_end == loot.visibility_range_end,"LOD ranges")
		var parts := [shell,loot]
		for group in ["Vines","Ledges","Understory","Meadow"]:
			expect(plants.has_node(group+"_"+detail), "House %d %s %s"%[id,group,detail])
		for part in plants.get_children():
			if not part.name.ends_with("_"+detail): continue
			expect(part.visibility_range_begin==shell.visibility_range_begin and part.visibility_range_end==shell.visibility_range_end,"Vegetation LOD "+part.name)
			expect(part.get_aabb().end.y<frontier.ruin_labels[id].position.y,"Clear house label")
			parts.append(part)
		for part in parts:
			var bounds: AABB = part.get_aabb()
			expect(bounds.position.x >= -limits.x and bounds.end.x <= limits.x and bounds.position.z >= -limits.y and bounds.end.z <= limits.y, "Bounds %d"%id)
	expect(frontier.ruin_labels[id].text.ends_with("SALVAGED" if recovered else "SURVIVAL"), "Status %d"%id)

func check_house_materials(house: Node3D, id: int) -> void:
	var finish_by_house := {
		1: ["clay","brick","plaster"],
		2: ["bond","slate","plaster","cloth"],
		3: ["bond","felt","cloth"],
		4: ["panel","alloy"],
		5: ["panel","felt","cloth"]
	}
	for level in ["near","medium","far"]:
		var surfaces := {}
		for group in ["Shell","Vines","Salvage"]:
			var mesh:=house.find_child(group+"_"+level,true,false) as MeshInstance3D
			for i in mesh.mesh.get_surface_count():
				var mat:=mesh.get_active_material(i) as StandardMaterial3D
				surfaces[mat.resource_name]=mat
				if mat.resource_name in ["House_wood","House_leaves","House_plaster","House_panel","House_felt","House_slate","House_bond"]:
					var colours: PackedColorArray=mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
					var varied:=false
					for c in colours:
						if c!=colours[0]:
							varied=true
							break
					expect(mat.vertex_color_use_as_albedo and varied,"Export retains "+mat.resource_name+" tint at "+level)
		expect(not surfaces.has("House_wall"),"House %d replaces generic masonry at %s"%[id,level])
		for finish in ["wood","concrete"]+finish_by_house[id]:
			var key: String="House_"+finish
			var mat:=surfaces.get(key) as StandardMaterial3D
			expect(mat!=null and mat.normal_enabled and mat.normal_texture!=null and mat.roughness_texture!=null,key+" has relief and roughness at "+level)
		if level=="near":
			expect(surfaces.has("House_iron") and surfaces.House_iron.metallic>.5,"Iron fittings reflect light")
			expect(surfaces.has("House_glass") and surfaces.House_glass.roughness<.35,"Glazing is smoother than plaster")

func run() -> void:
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
	expect(not w.frontier.recover_ruin(w,w.settlers[0],1), "Survival required")
	for excluded in [0,99]:
		expect(not app._command("ruin_overgrowth",{"ruin":excluded,"enabled":false}).ok,"Unsupported ruin")
	for id in range(1,6):
		var site: Dictionary = w.Frontier.RUINS[id]
		var area: Rect2i = site.area
		var tile := w.Frontier.ruin_approach(id)
		for x in range(area.position.x,area.end.x):
			for y in range(area.position.y,area.end.y):
				expect(not w.walkable(Vector2i(x,y)), "Ruin blocks movement")
		expect(w.walkable(tile), "Clear approach")
		expect(not w.frontier.placement_error(w,"tent",area.position,0,-1).is_empty(), "Protected footprint")
		app._select("ruin",id)
		check_model(id,false)
		check_house_materials(app.view.frontier_view.get_node("RuinedHouse%d"%id),id)
		for good in site.goods:
			expect(app.live_details.text.contains(Definitions.GOODS[good].name), "Listed "+good)
			expect(mira.can_carry(good), "Carry "+good)
		var toggle:=app.inspector.get_node_or_null("Overgrowth") as CheckButton
		expect(toggle!=null and toggle.button_pressed,"House starts overgrown")
		if not toggle: continue
		var plants: Node3D=app.view.frontier_view.ruin_vegetation[id]
		await capture(id,"intact")
		await capture(id,"medium")
		await capture(id,"far")
		toggle.button_pressed=false
		expect(not plants.visible and app.view.frontier_view.ruin_salvage[id].visible,"Bare ruin retains goods")
		await capture(id,"bare")
		toggle.button_pressed=true
		expect(plants.visible,"Restored overgrowth")
		var order: Dictionary = app._command("recover_ruin",{"settler":mira.id,"ruin":id})
		expect(order.ok and mira.work_tile==tile, "Routed to %d"%id)
		w.frontier.tick(w)
		expect(id not in w.frontier.recovered_houses, "No remote salvage")
		if id == 2:
			var mid := "res://test-results/houses_en_route.json"
			expect(w.save_to(mid)==OK,"Save during travel")
			var resumed := WorldState.load_from(mid)
			if resumed:
				var traveller := resumed.settlers[2]
				expect(traveller.work_tile==tile and not traveller.path.is_empty(),"Restored destination")
				traveller.move_for(86400)
				resumed.frontier.tick(resumed)
				expect(resumed.frontier.recovered_houses == [1,2], "Recovered correct house after loading")
			else:
				expect(false, "Restore during travel")
			DirAccess.remove_absolute(mid)
		for i in range(240):
			w.advance(Definitions.TICK)
			if id in w.frontier.recovered_houses: break
		expect(id in w.frontier.recovered_houses, "Settler arrived at %d"%id)
		expect(not w.frontier.recover_ruin(w,mira,id),"No duplicate recovery")
		expect(not w.frontier.ruin_recovered and not w.recipe_unlocked("inspect_engine"),"Garage progression separate")
		for good in site.goods:
			var quantity := 0.0
			for pile in w.ground_goods:
				if pile.cell==tile and pile.good==good:
					quantity += pile.quantity
					if good=="silk": expect(pile.grade==(2 if id==2 else 3),"Recovered silk keeps its grade")
			expect(quantity==site.goods[good], "Drop "+good+" at %s"%tile)
		app.simulation.publish()
		app._sync_snapshot()
		app.view.update_people()
		app._select("ruin",id)
		expect(app.live_details.text.contains("Salvaged"),"Inspector refresh")
		for other in range(1,6): check_model(other,other<=id)
		expect(plants.visible,"Salvage leaves vegetation in place")
		await capture(id,"salvaged")
		if id%2==0:
			app.inspector.get_node("Overgrowth").button_pressed=false
			expect(not plants.visible and not app.view.frontier_view.ruin_salvage[id].visible,"Bare recovered house stays empty")
		print("House ",id," · ",tile," · ",site.goods)
	var path := "res://test-results/ruined_houses_save.json"
	expect(w.save_to(path)==OK,"Saved houses")
	var loaded := WorldState.load_from(path)
	expect(loaded!=null and loaded.frontier.recovered_houses.size()==5, "Restore all five")
	if loaded:
		await process_frame
		app.view.state = WorldSnapshot.new(loaded)
		app.view.frontier_view.free()
		app.view.frontier_view = preload("res://scripts/frontier_view.gd").new()
		app.view.add_child(app.view.frontier_view)
		app.view.frontier_view.build(app.view)
		for id in range(1,6):
			check_model(id,true)
			expect(app.view.frontier_view.ruin_vegetation[id].visible==(id%2==1),"Each house saves its switch")
		var legacy: Dictionary=loaded.frontier.to_dict().duplicate(true)
		legacy.erase("ruin_overgrowth")
		var original=loaded.Frontier.new()
		original.restore(legacy)
		expect(original.ruin_overgrowth.is_empty(),"Older saves use default vegetation")
		for id in range(1,6):
			expect(not loaded.frontier.recover_ruin(loaded,loaded.settlers[2],id),"Already recovered after load")
		expect(loaded.frontier.recover_ruin(loaded,loaded.settlers[2]),"Original garage remains accessible")
		loaded.settlers[0].position = loaded.Frontier.ruin_center(2)
		loaded.buildings[0].tile = loaded.Frontier.RUINS[4].area.position
		loaded.caches.append({"discovered":false,"location":[-12,52]})
		loaded.frontier.preserve_occupied_sites(loaded)
		expect(1 in loaded.frontier.omitted_houses, "Legacy cache is preserved")
		var old_state = loaded.Frontier.new()
		old_state.restore(JSON.parse_string(JSON.stringify(loaded.frontier.to_dict())))
		expect(old_state.omitted_houses == loaded.frontier.omitted_houses, "Occupied sites remain excluded")
		expect(4 in loaded.frontier.omitted_houses, "Legacy building is preserved")
		expect(2 in loaded.frontier.omitted_houses, "Legacy site with a settler is skipped")
	DirAccess.remove_absolute(path)
	await process_frame
	await process_frame
	if camera: camera.queue_free()
	app.queue_free()
	for i in 8: await process_frame
	print("RUINED_HOUSES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
