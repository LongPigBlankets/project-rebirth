extends "res://tests/shaft_cart_handoff_test.gd"
const Depth := "shaft_depth_works_g1"

# Align the target's socket with the next cell beyond the source's socket.
func adjacent(source, out_id: String, target: String, in_id: String, turn: int) -> Vector2i:
	var start := cart_port(source,out_id)
	return start.cell + start.direction - cart_port(building(target,Vector2i.ZERO,turn),in_id).cell

func run() -> void:
	var sm: Node3D = Factory.create(Shaft)
	var dm: Node3D = Factory.create(Depth)
	root.add_child(sm)
	root.add_child(dm)
	var max_gap := 0.0
	for turn in range(4):
		var d_tile := Vector2i(40,40)
		var s_turn := (turn+3)%4
		var s_tile := adjacent(building(Depth,d_tile,turn),"hoist_out",Shaft,"hoist_in",s_turn)
		var p_tile := adjacent(building(Shaft,s_tile,s_turn),"goods_cart_out",Pit,"goods_cart_in",turn)
		for depth_first in [false,true]:
			var w := WorldState.new()
			var depth: BuildingData
			var shaft: BuildingData
			if depth_first:
				depth=w.place_building(Depth,d_tile,turn,true)
				shaft=w.place_building(Shaft,s_tile,s_turn,true)
			else:
				shaft=w.place_building(Shaft,s_tile,s_turn,true)
				depth=w.place_building(Depth,d_tile,turn,true)
			var pit=w.place_building(Pit,p_tile,turn,true)
			check(depth!=null and shaft!=null and pit!=null,"Place winding house, shaft and receiver")
			if depth==null or shaft==null or pit==null: continue
			dm.position=depth.world_position()
			dm.rotation.y=-turn*PI/2
			sm.position=shaft.world_position()
			sm.rotation.y=-s_turn*PI/2
			check(dm.get_node("Port_hoist_out").global_position.distance_to(sm.get_node("Port_hoist_in").global_position)<.001,"Grid sockets meet")
			# Engage during an actual loaded trip, then disable while the cart is returning.
			depth.enabled=false
			Inventory.add(shaft.inventory_buffers,"coal",12,2)
			w.industry.tick(w)
			check(shaft.stats.hoist_driver_id==shaft.id and shaft.stats.cart_step==1,"Starter reaches first landing")
			depth.enabled=true
			for step in [2,3,4,5]:
				w.industry.tick(w)
				check(depth.stats.served_shaft_id==shaft.id and shaft.stats.hoist_driver_id==depth.id and shaft.stats.cart_step==step,"One powered advance per tick")
				Cart.pose(sm,step,true,true)
				Cart.powered_pose(dm,step,true)
				var fall: MeshInstance3D=dm.get_node("PoweredFall")
				var bounds := fall.get_aabb()
				var end := bounds.get_center()
				end.y=bounds.position.y
				max_gap=maxf(max_gap,fall.to_global(end).distance_to(sm.get_node("CageEye").global_position))
				check(sm.get_node("Station").visible and sm.get_node("Cage").visible and not sm.get_node("Headgear").visible and not sm.get_node("HoistFall").visible and fall.visible,"Only powered hoist serves original cage and rails")
			check(pit.inventory_buffers.get("coal@2")==10 and shaft.inventory_buffers.get("coal@2")==2,"One graded load received")
			depth.enabled=false
			w.industry.tick(w)
			check(shaft.stats.hoist_driver_id==shaft.id and shaft.stats.cart_step==6,"Starter resumes mid-return")
			depth.enabled=true
			w.relocate_building(depth,d_tile+Vector2i(12,12),turn)
			w.industry.tick(w)
			check(shaft.stats.hoist_driver_id==shaft.id and depth.stats.served_shaft_id==-1,"Disconnected house releases cage")
			for t in range(5): w.industry.tick(w)
			check(pit.inventory_buffers.get("coal@2")==12,"Remaining load delivered by starter")
			Cart.pose(sm,0,false,false)
			Cart.powered_pose(dm,0,false)
			check(sm.get_node("Headgear").visible and sm.get_node("HoistFall").visible and not dm.get_node("Jib").visible and not dm.get_node("PoweredFall").visible,"Standalone articulation restored")
	check(max_gap<.002,"Actual imported rope end meets cage eye throughout takeover")
	print("Depth works takeover, four rotations and both orders. Maximum rope-to-eye gap in metres: ",max_gap,". Failures: ",failures)
	sm.free()
	dm.free()
	quit(1 if failures else 0)
