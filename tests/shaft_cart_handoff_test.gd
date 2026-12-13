extends "res://tests/pit_sorter_connection_test.gd"
const Shaft := "shaft_development_g1"
const Cart := preload("res://scripts/mine_cart.gd")
const Inventory := preload("res://scripts/graded_inventory.gd")

func cart_port(b, id: String) -> Dictionary:
	for port in Industry.ports(b):
		if port.id == id: return port
	return {}

func run() -> void:
	var shaft_model = Factory.create(Shaft)
	var pit_model = Factory.create(Pit)
	root.add_child(shaft_model)
	root.add_child(pit_model)
	for turn in range(4):
		var shaft_tile := Vector2i(30,30)
		var pit_turn := (turn+1)%4
		var outlet := cart_port(building(Shaft,shaft_tile,turn),"goods_cart_out")
		var pit_tile: Vector2i = outlet.cell + outlet.direction - cart_port(building(Pit,Vector2i.ZERO,pit_turn),"goods_cart_in").cell
		for shaft_first in [true,false]:
			var world := WorldState.new()
			var pit: BuildingData
			var shaft: BuildingData
			if shaft_first:
				shaft = world.place_building(Shaft,shaft_tile,turn,true)
				pit = world.place_building(Pit,pit_tile,pit_turn,true)
			else:
				pit = world.place_building(Pit,pit_tile,pit_turn,true)
				shaft = world.place_building(Shaft,shaft_tile,turn,true)
			check(pit != null and shaft != null,"Both modules place on the grid")
			if pit == null or shaft == null: continue
			world.industry.rebuild(world)
			check(world.industry.connected(world,shaft,"goods_cart_out")==pit,"Shaft finds receiver")
			check(world.industry.connected(world,pit,"goods_cart_in")==shaft,"Pit finds cart")
			shaft_model.position = shaft.world_position()
			shaft_model.rotation.y = -turn*PI/2
			pit_model.position = pit.world_position()
			pit_model.rotation.y = -pit_turn*PI/2
			var a: Vector3 = shaft_model.get_node("Port_goods_cart_out").global_position
			var b: Vector3 = pit_model.get_node("Port_goods_cart_in").global_position
			check(a.distance_to(b)<.001 and a.distance_to(outlet.position)<.001,"Imported rail ends meet at 0.80 m")
			Inventory.add(shaft.inventory_buffers,"coal",12,2)
			for t in range(4):
				world.industry.tick(world)
				Cart.pose(shaft_model,int(shaft.stats.cart_step),true)
			check(shaft.stats.cart_step==4 and not shaft_model.get_node("Charge").visible,"Cart tips and unloads")
			check(is_equal_approx(shaft_model.get_node("Wheels").position.x,2.93),"Cart wheels travel onto receiving rails")
			check(shaft.inventory_buffers["coal@2"]==2 and pit.inventory_buffers["coal@2"]==10,"G2 load conserved at tip")
			for t in range(8): world.industry.tick(world)
			check(shaft.inventory_buffers["coal@2"]==0 and pit.inventory_buffers["coal@2"]==12,"Partial second load transferred once")
			var restored := BuildingData.from_dict(shaft.to_dict())
			check(restored.stats.cart_step==shaft.stats.cart_step and restored.inventory_buffers==shaft.inventory_buffers,"Saved transfer phase and stock")
			Inventory.add(pit.inventory_buffers,"coal",28)
			Inventory.add(shaft.inventory_buffers,"coal",8)
			for t in range(12): world.industry.tick(world)
			check(pit.inventory_buffers.coal==28 and shaft.inventory_buffers.coal==8,"Full receiver leaves cargo in shaft")
			var sorter_in := cart_port(building(Sorter,Vector2i.ZERO,turn),"mixed_in")
			sorter_in.cell = outlet.cell+outlet.direction
			check(not Industry.ports_match(outlet,sorter_in),"Belt cannot receive a wheeled cart")
			world.terrain_heights[Definitions.world_tile(shaft.world_position())]=1.0
			world.industry.rebuild(world)
			check(world.industry.connected(world,shaft,"goods_cart_out")==null,"Different bench elevations break rail contact")
			world.terrain_heights.clear()
			pit.tile += outlet.direction
			world.industry.rebuild(world)
			world.industry.tick(world)
			check(world.industry.connected(world,shaft,"goods_cart_out")==null and shaft.stats.cart_step==0,"Gap breaks the cart connection")
	shaft_model.free()
	pit_model.free()
	print("Shaft cart, four rotations, both placement orders, graded payload, full receiver and disconnect. Failures: ",failures)
	quit(1 if failures else 0)
