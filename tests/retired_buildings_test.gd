extends SceneTree
var failures := 0

func expect(ok: bool, label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	var w := WorldState.new()
	var menu := preload("res://scripts/build_catalog.gd").grouped_buildings()
	for kind in ["crucible","palisade"]:
		expect(not Definitions.BUILDINGS.has(kind) and not Definitions.BUILDING_TYPES.has(kind),kind+" retired")
		expect(not w.placement_error(kind,Vector2i(20,20),0,-1,true).is_empty(),kind+" cannot be placed")
		for group in menu.values(): expect(not group.has(kind),kind+" removed from menu")
	expect(not w.research.TOPICS.has("crucible"),"Obsolete research removed")
	expect(Definitions.BUILDINGS.has("process_chamber") and menu.defence.has("trap"),"Other buildings retained")
	# Exercise both older kind-only saves and the current building_type format.
	var path := "res://test-results/retired_buildings.json"
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var builder := SettlerData.new()
	builder.id = 1
	builder.job = "Work"
	builder.workplace_id = 12
	builder.position = Definitions.tile_center(Vector2i(30,30))
	var data := {"version":DataSchema.VERSION, "outer_rivers":true, "settlers":[builder.to_dict()],
		"buildings":[
			{"kind":"palisade","tile":[20,20],"name":"Palisade","id":10,"hp":62},
			{"building_type":"palisade","position":[21,20],"name":"Gate","id":11,"hp":0},
			{"building_type":"crucible","position":[26,20],"id":12,"stats":{"source":13,"destination":14}},
			{"building_type":"furnace","position":[32,20],"id":13,"inventory_buffers":{"molten_hematite":2}},
			{"building_type":"furnace","position":[44,20],"id":14,"inventory_buffers":{"molten_hematite":1}}]}
	var file := FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()
	for i in 2:
		var saved := WorldState.load_from(path)
		if saved == null:
			push_error("Failed to load save")
			quit(1)
			return
		expect(saved.buildings.size()==4 and saved.get_building(12)==null,"Link removed without spawning a tent")
		var wall := saved.get_building(10)
		expect(wall.kind=="fortification" and wall.display_name==Definitions.BUILDINGS.fortification.name and wall.hp==62,"Same footprint and saved hit points")
		expect(not saved.walkable(wall.tile) and saved.walkable(Vector2i(21,20)) and saved.walkable(Vector2i(26,20)),"Navigation restored")
		expect(saved.get_building(11).display_name=="Gate","Custom name retained")
		expect(saved.settlers[0].workplace_id==-1 and saved.settlers[0].job=="Idle","Retired site releases its builder")
		for tick in 60: saved.frontier.tick(saved)
		expect(saved.get_building(13).inventory_buffers.molten_hematite==2 and saved.get_building(14).inventory_buffers.molten_hematite==1,"Furnace stocks preserved independently")
		if i==0: expect(saved.save_to(path)==OK,"Save migrated world")
	print("RETIRED_BUILDINGS_TEST: %d failures"%failures)
	quit(1 if failures else 0)
