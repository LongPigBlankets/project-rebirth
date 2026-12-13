extends SceneTree
## Exercise the installed models and the same port graph that placement uses.
const Yard = "haulage_loadout_g1"
const Sorter = "ore_sorter_g1"
const Industry = preload("res://scripts/industrial_modules.gd")
const Factory = preload("res://scripts/power_factory.gd")
var failures := 0
var max_gap_m := 0.0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _init() -> void:
	run.call_deferred()

func planned(kind: String, tile: Vector2i, turn: int) -> BuildingData:
	var b := BuildingData.new()
	b.kind = kind
	b.tile = tile
	b.quarter_turns = turn
	return b

func port(b: BuildingData, id: String) -> Dictionary:
	for p in Industry.ports(b):
		if p.id == id: return p
	return {}

func run() -> void:
	var menu = preload("res://scripts/build_catalog.gd").grouped_buildings()
	check(menu.extraction.count(Yard) == 1, "Loadout in Extraction")
	var yard_model = Factory.create(Yard)
	var sorter_model = Factory.create(Sorter)
	if yard_model == null or sorter_model == null:
		push_error("Installed model missing")
		quit(1)
		return
	root.add_child(yard_model)
	root.add_child(sorter_model)
	var anchor := Vector2i(40, 38)
	for turn in range(4):
		var candidate := planned(Yard, anchor, turn)
		var inputs := Industry.ports(candidate).filter(func(p): return p.transport=="bulk")
		check(inputs.size() == 3,"Exactly three inlets")
		var output := port(planned(Sorter, Vector2i.ZERO, turn),"primary_ore_out")
		for yard_first in [true,false]:
			var world := WorldState.new()
			var yard: BuildingData
			var sorters: Array[BuildingData] = []
			if yard_first: yard = world.place_building(Yard,anchor,turn,true)
			for p in inputs:
				var tile: Vector2i = p.cell + p.direction - output.cell
				sorters.append(world.place_building(Sorter,tile,turn,true))
			if not yard_first: yard = world.place_building(Yard,anchor,turn,true)
			check(yard != null and not sorters.has(null),"Four modules placed")
			if yard == null or sorters.has(null): continue
			world.industry.rebuild(world)
			yard_model.position = yard.world_position()
			yard_model.rotation.y = -turn*PI/2
			for i in inputs.size():
				var p = inputs[i]
				var sorter := sorters[i]
				check(p.kind == "in" and p.transport == "bulk" and is_equal_approx(p.height,.8),"Bulk inlet at 0.80 m")
				check(world.industry.connected(world,yard,p.id) == sorter,"Matching sorter for "+p.id)
				check(world.industry.connected(world,sorter,"primary_ore_out") == yard,"Reciprocal link")
				sorter_model.position = sorter.world_position()
				sorter_model.rotation.y = yard_model.rotation.y
				var a = yard_model.find_child("Port_"+p.id,true,false).global_position
				var b = sorter_model.find_child("Port_primary_ore_out",true,false).global_position
				max_gap_m = maxf(max_gap_m,a.distance_to(b))
				check(a.distance_to(b)<.001 and a.distance_to(p.position)<.001,"Imported geometry at the snapped port")
			# A disconnected middle line must leave the outside lines intact.
			sorters[1].tile += inputs[1].direction
			world.industry.rebuild(world)
			for i in inputs.size():
				check(world.industry.connected(world,yard,inputs[i].id) == (null if i==1 else sorters[i]),"Independent connections")
	print("Three separate sorter outputs at four rotations and in both placement orders. Maximum mesh marker gap: ",max_gap_m," m. Failures: ",failures)
	yard_model.free()
	sorter_model.free()
	quit(1 if failures else 0)
