extends "res://tests/pit_sorter_connection_test.gd"

const Grades := ["concentrate_beneficiation_g1","concentrate_beneficiation_g2","concentrate_beneficiation_g3"]

func port(b, id: String) -> Dictionary:
	for candidate in Industry.ports(b):
		if candidate.id == id: return candidate
	return {}

func run() -> void:
	for grade in Grades:
		check_grade(grade)
	print("Checked three beneficiation grades, four rotations and both build orders. Failures: ", failures)
	quit(1 if failures else 0)

func check_grade(grade: String) -> void:
	check(grade in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction, "Extraction menu")
	var jig_model := Factory.create(grade)
	var sorter_model := Factory.create(Sorter)
	if jig_model == null or sorter_model == null:
		check(false, "Both approved GLBs import through the production factory")
		return
	root.add_child(jig_model)
	root.add_child(sorter_model)
	check(jig_model.get_node("AnimationPlayer").has_animation("JigStroke" if grade==Grades[0] else "PlantMaintenance"), grade+" machinery animation imports")
	var first := Vector2i(40,40)
	for turn in range(4):
		var outlet := port(building(Sorter,first,turn), "primary_ore_out")
		var jig_tile: Vector2i = outlet.cell + outlet.direction - port(building(grade,Vector2i.ZERO,turn),"sorted_ore_in").cell
		for jig_first in [true,false]:
			var w := WorldState.new()
			var sorter: BuildingData
			var jig: BuildingData
			if jig_first:
				jig = w.place_building(grade,jig_tile,turn,true)
				sorter = w.place_building(Sorter,first,turn,true)
			else:
				sorter = w.place_building(Sorter,first,turn,true)
				jig = w.place_building(grade,jig_tile,turn,true)
			check(sorter != null and jig != null,"Both placements accepted")
			if sorter == null or jig == null: continue
			check(Industry.port_matches(w,jig).get("sorted_ore_in",{}).get("building") == sorter.id,"Placement preview finds primary feed")
			w.advance(Definitions.TICK)
			check(w.industry.connected(w,sorter,"primary_ore_out") == jig and w.industry.connected(w,jig,"sorted_ore_in") == sorter,"Bidirectional discovery")
			check(w.industry.connected(w,sorter,"reject_out") == null,"Sorter waste outlet remains available")
			jig_model.position = jig.world_position()
			sorter_model.position = sorter.world_position()
			jig_model.rotation.y = -turn * PI / 2
			sorter_model.rotation.y = jig_model.rotation.y
			var mouth: Vector3 = sorter_model.get_node("Port_primary_ore_out").global_position
			check(absf(mouth.y-.8)<.001 and mouth.distance_to(jig_model.get_node("Port_sorted_ore_in").global_position)<.001,"Installed mouths coincide at 0.80 m")
			for p in Industry.ports(jig):
				check(jig_model.get_node("Port_"+p.id).global_position.distance_to(p.position)<.001,"Imported marker matches catalog: "+p.id)
			# A level but higher bench cannot receive a direct gravity handoff.
			for x in range(jig.tile.x,jig.tile.x+jig.footprint().x):
				for y in range(jig.tile.y,jig.tile.y+jig.footprint().y):
					w.terrain_heights[Vector2i(x,y)] = 0.5
			w.industry.rebuild(w)
			check(w.industry.connected(w,sorter,"primary_ore_out")==null and not Industry.port_matches(w,jig).has("sorted_ore_in"),grade+" raised bench disconnects")
			w.terrain_heights.clear()
			w.industry.rebuild(w)
			check(w.industry.connected(w,sorter,"primary_ore_out")==jig,grade+" level bench restores the handoff")
			var shifted: Vector2i = jig_tile+outlet.direction
			check(w.relocate_building(jig,shifted,turn).is_empty(),"Move the jig one tile away")
			w.advance(Definitions.TICK)
			check(w.industry.connected(w,sorter,"primary_ore_out")==null,"Gap disconnects the sorter")
		# A reject chute can face the feed tray at exactly the right elevation and still carry the wrong stream.
		var reject := port(building(Sorter,first,turn),"reject_out")
		var reject_turn := posmod(turn-1,4)
		var near_tile: Vector2i = reject.cell+reject.direction-port(building(grade,Vector2i.ZERO,reject_turn),"sorted_ore_in").cell
		var wrong_feed := port(building(grade,near_tile,reject_turn),"sorted_ore_in")
		check(reject.position.distance_to(wrong_feed.position)<.001 and not Industry.ports_match(reject,wrong_feed),"Reject chute cannot feed the jig")
	jig_model.free()
	sorter_model.free()
