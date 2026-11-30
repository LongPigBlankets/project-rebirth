extends "res://tests/pit_sorter_connection_test.gd"

const Yard := "rehabilitation_yard_g1"

func staff(world, site) -> SettlerData:
	var person := SettlerData.new()
	person.id = world.next_id
	world.next_id += 1
	person.basic_tool = true
	person.position = Definitions.tile_center(site.work_tiles()[0])
	world.settlers.append(person)
	check(world.assign(person, "Work", site.id), "Worker can be assigned")
	person.position = Definitions.tile_center(person.work_tile)
	person.path.clear()
	return person

func run() -> void:
	check(Yard in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction, "Extraction menu")
	var model := Factory.create(Yard)
	check(model != null, "Godot imports the yard")
	if model == null:
		quit(1)
		return
	for part in ["Winch","Headframe","ShaftCollar","AccessLanding","SalvageStores","ToolBench"]:
		check(model.has_node(part), "Runtime model includes " + part)
	model.free()
	var w := WorldState.new()
	w.needs_enabled = false
	w.research.cheat_unlock_all = true
	var session := SimulationSession.new(w)
	w.stock.merge({"wood":25, "iron":10, "brick":10}, true)
	var placed := session.submit("place_building", {"kind":Yard, "tile":Vector2i(76,48)})
	check(placed.ok, "Paid yard placement")
	if not placed.ok:
		quit(1)
		return
	var yard := w.get_building(placed.id)
	var order := {"building":yard.id}
	check(yard.footprint() == Vector2i(8,8), "Eight-by-eight tile reservation")
	check(not session.submit("clear_east_working", order).ok, "Incomplete yard cannot accept the order")
	var builders := [staff(w,yard), staff(w,yard)]
	w.Construction.tick(w, yard, w.Construction.duration(Yard))
	check(not yard.under_construction, "Both builders complete the yard")
	for builder in builders: w.assign(builder, "Idle")
	var distant := w.place_building(Yard, Vector2i(26,36), 0, true)
	check(not session.submit("clear_east_working", {"building":distant.id}).ok, "Distant yard cannot clear the seam")
	var dig := w.place_building("digsite", Vector2i(69,56), 0, true)
	staff(w,dig)
	w.set_recipe(dig,"mine_hematite")
	# A collapse can close a previously developed and partially worked ore block.
	w.frontier.depths[39] = 3
	w.frontier.hematite_mined[39] = 4
	w.frontier.focus_plot(39)
	dig.progress = Definitions.WORK_CYCLE_SECONDS
	w.advance(Definitions.TICK)
	check(dig.batches == 0 and w.frontier.ore_remaining(39) == 6, "Blocked seam cannot yield ore")
	check(session.submit("clear_east_working",order).ok, "Player assigns the blocked working")
	w.advance(Definitions.TICK)
	check(w.frontier.clearance_seconds == -1, "Order waits for crew")
	staff(w,yard)
	w.advance(Definitions.TICK)
	check(w.frontier.clearance_seconds == -1, "Crew waits for supplies")
	w.stock["wood@2"] = 5
	w.stock.iron = 5
	for i in range(10): w.advance(Definitions.TICK)
	check(w.frontier.clearance_seconds == 600 and w.stock["wood@2"] == 0 and w.stock.iron == 0, "Shoring issued once and ten minutes worked")
	yard.enabled = false
	w.advance(Definitions.TICK)
	check(w.frontier.clearance_seconds == 600, "Disabled yard pauses")
	yard.enabled = true
	var path := OS.get_temp_dir().path_join("rebirth-rehabilitation-%d.json" % OS.get_process_id())
	check(w.save_to(path) == OK, "Save mid-clearance")
	w = WorldState.load_from(path)
	DirAccess.remove_absolute(path)
	yard = w.get_building(yard.id)
	dig = w.get_building(dig.id)
	check(w.frontier.clearance_yard_id == yard.id and w.frontier.clearance_seconds == 600, "Assignment and progress survive reload")
	for i in range(50): w.advance(Definitions.TICK)
	check(not w.frontier.east_working_blocked and yard.batches == 1, "Single completed order opens the seam")
	w.advance(Definitions.TICK)
	check(dig.batches == 1 and w.frontier.ore_remaining(39) == 5 and w.frontier.depths[39] == 3, "Miner resumes the same block and takes one ore")
	check(w.ground_goods.any(func(p): return p.good == "hematite" and p.quantity == 1), "Digsite produces one physical hematite")
	check(not SimulationSession.new(w).submit("clear_east_working",order).ok, "Reopening cannot be paid for twice")
	var legacy := w.frontier.to_dict().duplicate(true)
	legacy.erase("east_working_blocked")
	w.frontier.restore(legacy)
	check(not w.frontier.east_working_blocked, "Older developed working keeps its access")
	print("Rehabilitation Yard G1: placed, blocked extraction, paid clearance, pause, save/load, reopening and physical ore delivery. Failures: ", failures)
	quit(1 if failures else 0)
