extends "res://tests/pit_sorter_connection_test.gd"

const Yard := "mine_waste_handling_g1"
const Jig := "concentrate_beneficiation_g1"
const Inlets := {Sorter:"rock_reject_in", Jig:"tailings_in"}
const Outlets := {Sorter:"reject_out", Jig:"tailings_out"}

func port(b, id: String) -> Dictionary:
	for p in Industry.ports(b):
		if p.id == id: return p
	return {}

func run() -> void:
	check(Yard in preload("res://scripts/build_catalog.gd").grouped_buildings().extraction,"Waste yard in Extraction")
	var models := {}
	for kind in [Yard,Sorter,Jig]:
		var model := Factory.create(kind)
		if model == null:
			check(false,"Runtime model missing: "+kind)
			quit(1)
			return
		root.add_child(model)
		models[kind]=model
	var layouts := 0
	for turn in range(4):
		var tiles := {Yard:Vector2i(28,28)}
		for kind in Inlets:
			var receiver := port(building(Yard,tiles[Yard],turn),Inlets[kind])
			var source := port(building(kind,Vector2i.ZERO,turn),Outlets[kind])
			tiles[kind]=receiver.cell+receiver.direction-source.cell
		for order in [[Yard,Sorter,Jig],[Yard,Jig,Sorter],[Sorter,Yard,Jig],[Sorter,Jig,Yard],[Jig,Yard,Sorter],[Jig,Sorter,Yard]]:
			var world := WorldState.new()
			var placed := {}
			for kind in order:
				placed[kind]=world.place_building(kind,tiles[kind],turn,true)
			check(not placed.values().has(null),"Place all three in order "+str(order))
			if placed.values().has(null): continue
			layouts+=1
			world.advance(Definitions.TICK)
			var yard: BuildingData=placed[Yard]
			for kind in order:
				models[kind].position=placed[kind].world_position()
				models[kind].rotation.y=-turn*PI/2
			for p in Industry.ports(yard):
				var marker=models[Yard].get_node_or_null("Port_"+p.id)
				check(marker!=null and marker.global_position.distance_to(p.position)<.001,"Installed mouth for "+p.id)
			var preview:=Industry.port_matches(world,yard)
			for kind in Inlets:
				check(preview.get(Inlets[kind],{}).get("building")==placed[kind].id,"Placement preview selects "+kind)
				check(world.industry.connected(world,yard,Inlets[kind])==placed[kind] and world.industry.connected(world,placed[kind],Outlets[kind])==yard,"Two-way network "+kind)
				var inlet:Vector3=models[Yard].get_node("Port_"+Inlets[kind]).global_position
				var outlet:Vector3=models[kind].get_node("Port_"+Outlets[kind]).global_position
				check(inlet.distance_to(outlet)<.001 and absf(inlet.y-(.8 if kind==Sorter else -.28))<.001,"Physical handoff "+kind)
			check(world.industry.connected(world,placed[Sorter],"primary_ore_out")==null,"Primary ore outlet stays free")
			check(world.industry.connected(world,placed[Jig],"concentrate_out")==null,"Concentrate outlet stays free")
			var reject:=port(placed[Sorter],"reject_out")
			var dry:=port(yard,"rock_reject_in")
			var wrong:=reject.duplicate()
			wrong.id="primary_ore_out"
			check(not Industry.ports_match(dry,wrong),"Dry bay excludes primary ore at the same mouth")
			var slurry:=port(yard,"tailings_in")
			var off_centre:=port(placed[Jig],"tailings_out")
			off_centre.lateral_m+=.25
			check(not Industry.ports_match(slurry,off_centre),"Slurry channels cannot connect across a lateral offset")
			for x in range(yard.tile.x,yard.tile.x+yard.footprint().x):
				for z in range(yard.tile.y,yard.tile.y+yard.footprint().y):
					world.terrain_heights[Vector2i(x,z)]=.5
			world.industry.rebuild(world)
			for key in Inlets.values():
				check(world.industry.connected(world,yard,key)==null,"Raised bench breaks "+key)
			world.terrain_heights.clear()
			var shift:Vector2i=tiles[Sorter]+dry.direction
			check(world.relocate_building(placed[Sorter],shift,turn).is_empty(),"Move sorter away")
			world.advance(Definitions.TICK)
			check(world.industry.connected(world,yard,"rock_reject_in")==null and world.industry.connected(world,yard,"tailings_in")==placed[Jig],"Dry gap leaves wet route connected")
	for m in models.values(): m.free()
	print("Waste yard: ",layouts," simultaneous three-building layouts, failures: ",failures)
	quit(1 if failures else 0)
