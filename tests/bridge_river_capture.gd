extends SceneTree
const Rivers = preload("res://scripts/outer_rivers.gd")
func _init() -> void: run.call_deferred()
func run() -> void:
	var w := WorldState.new()
	w.create_map(505)
	w.elapsed = 11.75 * Definitions.SECONDS_PER_HOUR
	w.research.cheat_unlock_all = true
	var crossings = []
	var arrivals := []
	for entry in [["bridge_g3",Rivers.NORTH,1],["bridge_g4",Rivers.WEST,0]]:
		var b = w.place_building(entry[0],entry[1],entry[2],true)
		if b == null:
			print("FAIL ",entry[0]," ",w.placement_error(entry[0],entry[1],entry[2],-1,true))
			quit(1)
			return
		print(b.kind," ",b.tile," ",b.world_position()," ",b.footprint()," ",b.bridge_span())
		crossings.append(b)
		var north: bool = entry[2]==1
		var vehicles = [[-16,2],[0,6],[16,-2],[-6,-6]] if north else [[-37,2],[-4,6],[18,10],[39,-6],[5,-2],[-16,-10]]
		# Dispatch one vehicle per lane at staggered times, then capture
		# them mid-crossing. The A* routes and movement use actual banks.
		var along := Vector2i.DOWN if north else Vector2i.RIGHT
		var across := Vector2i.RIGHT if north else Vector2i.DOWN
		for v in vehicles:
			var dir := 1 if v[1]>0 else -1
			var start: Vector2i = b.tile + across * floori((v[1]+(8 if north else 12))/2.0)
			if dir<0: start += along * (w.BridgeLayout.deck_tiles(b)+1)
			var from := start - along*dir*2
			var to: Vector2i = from + along*dir*(w.BridgeLayout.deck_tiles(b)+5)
			var kind := "lorry" if v[1]==6 or (not north and v[1]==-10) else "pickup"
			# Travel time includes the uphill speed penalty to this station.
			var station: float = w.BridgeLayout.ramp_foot(b)+v[0]*dir
			var metres: float = w.BridgeLayout.deck_tiles(b)+5.2+v[0]*dir+clampf(station,0.0,w.BridgeLayout.ramp_run(b))
			arrivals.append([metres,from,to,kind])
	arrivals.sort_custom(func(a,b): return a[0]>b[0])
	var remaining: float = arrivals[0][0]
	var movement = preload("res://scripts/settler_movement.gd")
	for i in arrivals.size():
		var trip = arrivals[i]
		movement.advance(w,(remaining-trip[0])/(SettlerData.EMPTY_SPEED*5.0))
		remaining = trip[0]
		var person := w.settlers[i]
		person.position = Definitions.tile_center(trip[1])
		var cart = w.Carts.create(w,trip[1],trip[3])
		person.cart_id = cart.id
		person.driving = true
		cart.driver = person.id
		cart.fuel_metres = 500
		if not w.command_move(person,trip[2],false):
			push_error("No route for "+str(trip))
			quit(1)
			return
	movement.advance(w,remaining/(SettlerData.EMPTY_SPEED*5.0))
	for i in arrivals.size():
		var person := w.settlers[i]
		print("On deck ",person.position)
		if not w.bridge_tiles.has(Definitions.world_tile(person.position)):
			push_error("Missed crossing")
			quit(1)
			return
	# The standard map has no straight four-metre crossing. Add a short
	# tributary to this review world only, without changing the map generator.
	for y in range(-75,-51):
		for x in range(94,96): w.water_tiles[Vector2i(x,y)] = true
	for deposit in w.resources:
		if deposit.good=="wood" and Rect2i(87,-75,16,24).has_point(deposit.cell):
			deposit.quantity = 0
			deposit.exhausted = true
	w.rebuild_navigation()
	var timber := w.place_building("bridge",Vector2i(93,-67),0,true)
	if timber==null:
		push_error("No timber bridge in review scene")
		quit(1)
		return
	if DisplayServer.get_name()=="headless":
		quit()
		return
	DirAccess.make_dir_recursive_absolute("res://test-results")
	# Clear a sightline in this review scene only.
	for bridge in crossings:
		var clearing := Rect2i(bridge.tile,bridge.footprint()).grow(18)
		for deposit in w.resources:
			if deposit.good=="wood" and clearing.has_point(deposit.cell):
				deposit.quantity = 0
				deposit.exhausted = true
	root.content_scale_size = Vector2i.ZERO
	root.size = Vector2i(1680,1040)
	var view := WorldView.new()
	root.add_child(view)
	view.build(WorldSnapshot.new(w))
	view.update_people()
	view.update_lighting(1)
	for label in view.find_children("*","Label3D",true,false): label.visible=false
	var camera := Camera3D.new()
	root.add_child(camera)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.current = true
	crossings.append(w.buildings[0])
	crossings.append(timber)
	for i in range(4):
		var target: Vector3 = crossings[i].world_position()+Vector3.UP*[3.5,7.3,0.75,0.48][i]
		camera.size = [41.5,86.0,14.5,7.4][i]
		camera.position=target+[Vector3(-1,.57,-.32),Vector3(.14,.53,1),Vector3(.36,.40,1),Vector3(-.45,.61,1)][i].normalized()*[55,101,22,17][i]
		camera.look_at(target)
		for j in 12: await process_frame
		RenderingServer.force_draw(false)
		root.get_texture().get_image().save_jpg("res://test-results/bridge_g%d_banks.jpg"%([3,4,2,1][i]),.97)
	view.free()
	quit()
