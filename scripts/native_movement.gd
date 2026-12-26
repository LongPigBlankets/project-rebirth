extends RefCounted
## Packed adapter for the ordered solver in native/src/movement.rs.
## Rust shares one index for overlap repair, travel and validated pedestrian exits.
const Bridge=preload("res://scripts/bridge_layout.gd")
# Keep flag values and row layout aligned with native/src/lib.rs and movement.rs.
enum Flags { INDOORS=1, EATING=2, DRIVING=4, WEAR=8, MOTOR=16, ENGAGED=32, HEAVY=64 }
enum Mirror { OWNER, PATH, ID, POSITION, SPEED, FLAGS, RETRY, DISTANCE, FUEL, DRIVEN }
enum Patch { POSE=1, PARAMETERS=2, VEHICLE=4, ROUTE=8 }
const OUTPUT_SIZE:=7

# People excluded from avoidance and unattached wheelbarrows can still
# occupy a bridge. Rust counts every other load while building the grid.
static func passive_load(world,loads:Dictionary,point:Vector3) -> void:
	if world.bridge_tiles.is_empty(): return
	var deck=world.bridge_tiles.get(Definitions.world_tile(point))
	if deck!=null: loads[deck]=loads.get(deck,0)+1

static func advance(world:WorldState,people:Array[SettlerData],delta:float,now:float=-1.0) -> bool:
	var nav=world.navigation
	if delta>60.0 or nav.graph==null or nav.cell_size!=Vector2(2,2) or not nav._overlay.is_empty(): return false
	var core:WorldState.NativeWorld=world.native_world()
	if core==null: return false
	var map:RefCounted=nav.native_map()
	if map==null: return false
	var actors:Array[SettlerData]=[]
	var roster_slots:=PackedInt32Array()
	var driven_carts:={}
	var loads:={}
	for slot in people.size():
		var s:=people[slot]
		if world.stationed_at_work(s):
			passive_load(world,loads,s.position)
			continue
		actors.append(s)
		roster_slots.append(slot)
		if s.driving: driven_carts[s.cart_id]=true
	var parked:=PackedVector3Array()
	for cart in world.frontier.carts:
		if driven_carts.has(int(cart.id)): continue
		var point:Vector3=world.Carts.position(cart)
		if world.Carts.hand_pushed(cart): passive_load(world,loads,point)
		else: parked.append(point)
	if core.audit!=null: core.audit.mark(&"movement_native")
	var detail:RefCounted=core.audit.get("detail") if core.audit!=null else null
	var started:=Time.get_ticks_usec() if detail!=null else 0
	var data:=PackedFloat64Array()
	var order:=PackedInt32Array()
	order.resize(actors.size())
	var next:=[]
	next.resize(actors.size())
	var paths:=PackedVector3Array()
	for i in actors.size():
		var s:SettlerData=actors[i]
		if s.position.y!=0 or not s.position.is_finite(): return false
		var speed:=s.walking_speed()
		var flags:=0
		if s.inside_building>=0: flags|=Flags.INDOORS
		if s.eating: flags|=Flags.EATING
		if s.driving: flags|=Flags.DRIVING
		if not world.combat.enemies.has(s) and float(world.trip_lengths.get(s.id,INF))>=world.SHORT_TRIP: flags|=Flags.WEAR
		var cart:Dictionary
		if s.driving:
			cart=world.get_cart(s.cart_id)
			if not s.pushing: flags|=Flags.MOTOR
			if cart.get("vehicle_kind")=="lorry": flags|=Flags.HEAVY
		if s.combat.engaged: flags|=Flags.ENGAGED
		var fuel:=0.0
		var driven:=0.0
		if not s.path.is_empty() and s.driving and not s.eating:
			if cart.is_empty() or cart.get("broken",false) or s.pushing!=world.Carts.hand_pushed(cart): return false
			fuel=DataSchema.number(cart.get("fuel_metres"))
			driven=DataSchema.number(cart.get("distance_driven"))
			# Refuelling can take inventory in actor order. Fall back before
			# any movement if a driver could exhaust the tank this step.
			if not s.pushing and fuel<=speed*delta+0.01: return false
		# Commands and legacy services can edit a path or teleport a person in
		# place. Reuse a native slot only if it still matches its last output.
		var owner:=s.get_instance_id()
		var slot:=s._motion_slot
		s._motion_slot=i
		var prior:Array=core.motion[slot] if slot>=0 and slot<core.motion.size() else []
		var mask:=0
		if prior.is_empty() or prior[Mirror.OWNER]!=owner or prior[Mirror.ID]!=s.id:
			order[i]=-1
			data.append(s.id)
			mask=Patch.POSE|Patch.PARAMETERS|Patch.VEHICLE|Patch.ROUTE
		else:
			if prior[Mirror.POSITION]!=s.position or prior[Mirror.RETRY]!=s.avoidance_retry or prior[Mirror.DISTANCE]!=s.animation_distance: mask|=Patch.POSE
			if prior[Mirror.SPEED]!=speed or prior[Mirror.FLAGS]!=flags: mask|=Patch.PARAMETERS
			if prior[Mirror.FUEL]!=fuel or prior[Mirror.DRIVEN]!=driven: mask|=Patch.VEHICLE
			if prior[Mirror.PATH]!=s.path: mask|=Patch.ROUTE
			if mask==0:
				order[i]=slot
				next[i]=prior
				continue
			order[i]=-2-slot
			data.append(mask)
		if mask&Patch.POSE:
			data.append(s.position.x)
			data.append(s.position.z)
			data.append(s.avoidance_retry)
			data.append(s.animation_distance)
		if mask&Patch.PARAMETERS:
			data.append(speed)
			data.append(flags)
		if mask&Patch.VEHICLE:
			data.append(fuel)
			data.append(driven)
		if mask&Patch.ROUTE:
			data.append(s.path.size())
			paths.append_array(s.path)
		next[i]=[owner,s.path.duplicate() if mask&Patch.ROUTE else prior[Mirror.PATH],s.id,s.position,speed,flags,
			s.avoidance_retry,s.animation_distance,fuel,driven]
	var layout:=bridge_layout(world,loads)
	var bridges:PackedFloat64Array=layout[0]
	var decks:PackedInt32Array=layout[1]
	var wear:=Rect2i(Vector2i(world.TRAFFIC_ORIGIN),world.TRAFFIC_CELLS)
	if detail!=null: detail.script_time(&"movement_input",started)
	var packet:Array=core.clock_inputs(world,now,true) if now>=0 else []
	var t:=Time.get_ticks_usec() if core.audit!=null else 0
	var output:Array=core.engine.advance_step(map,delta,SettlerData.EMPTY_SPEED*5.0,parked,order,roster_slots,data,paths,bridges,decks,wear,core.audit!=null,packet)
	if output.is_empty():
		if now>=0: core._ids.clear()
		return false
	if now>=0:
		core.stepped=true
		core._prior=output[5]
		core.arrivals=output[6]
	nav.record_detours(output[3])
	var changed:PackedFloat64Array=output[0]
	var remaining:Array=output[1]
	var vehicles:PackedFloat64Array=output[4]
	if core.audit!=null:
		var sent:=parked.size()*12+order.size()*8+data.size()*8+paths.size()*12+bridges.size()*8+decks.size()*4+33
		var received:int=(changed.size()+vehicles.size())*8+output[2].size()*4+40
		for path in remaining: received+=path.size()*12
		if now>=0:
			sent+=18+packet[0].size()+8*(packet[1].size()+packet[2].size())
			received+=8*core._prior.size()+4*core.arrivals.size()
		core.audit.cross(&"actor_step" if now>=0 else &"movement",t,sent,received)
		core.audit.mark(&"movement_apply")
	# The packed output belongs to this generation. No extra pose transfer.
	core.pose_rows=changed
	core.pose_offsets.resize(world.settlers.size())
	core.pose_offsets.fill(-1)
	var reroutes:=0
	for i in range(changed.size()/OUTPUT_SIZE):
		var p:=i*OUTPUT_SIZE
		var s:SettlerData=actors[int(changed[p])]
		var roster_slot:=roster_slots[int(changed[p])]
		if roster_slot<core.pose_offsets.size(): core.pose_offsets[roster_slot]=p
		s.position=Vector3(changed[p+1],0,changed[p+2])
		s.avoidance_retry=changed[p+3]
		s.animation_distance=changed[p+4]
		if now<0: s.uphill_seconds=changed[p+5]
		var consumed:=int(changed[p+6])
		if consumed<0:
			s.path=remaining[reroutes]
			reroutes+=1
		elif consumed>0: s.path=s.path.slice(consumed)
		var state:Array=next[int(changed[p])]
		state[Mirror.POSITION]=s.position
		state[Mirror.RETRY]=s.avoidance_retry
		state[Mirror.DISTANCE]=s.animation_distance
		if consumed!=0: state[Mirror.PATH]=s.path.duplicate()
	for p in range(0,vehicles.size(),3):
		var index:=int(vehicles[p])
		var s:SettlerData=actors[index]
		var cart:Dictionary=world.get_cart(s.cart_id)
		next[index][Mirror.FUEL]=vehicles[p+1]
		next[index][Mirror.DRIVEN]=vehicles[p+2]
		cart.fuel_metres=vehicles[p+1]
		cart.distance_driven=vehicles[p+2]
		cart.position=[s.position.x,0,s.position.z]
	core.motion=next
	apply_treads(world,output[2])
	nav.native_steps+=1
	return true

static func bridge_layout(world,loads:Dictionary={}) -> Array:
	var nav=world.navigation
	var decks:=PackedInt32Array()
	var bridges:=PackedFloat64Array()
	var seen:Dictionary={}
	for tile in world.bridge_tiles:
		var b=world.bridge_tiles[tile]
		if not seen.has(b):
			var vertical:bool=b.quarter_turns%2!=0
			var origin:int=b.tile.y if vertical else b.tile.x
			var plan:=Bridge.spec(b.kind)
			var centre:float=(origin+(Bridge.deck_tiles(b)+2)*0.5)*Definitions.TILE_SIZE
			seen[b]=seen.size()
			bridges.append_array(PackedFloat64Array([int(vertical),centre,
				Bridge.outer_edge(b) if b.kind=="bridge" else Bridge.ramp_foot(b),
				Bridge.ramp_run(b),plan.get("ramp_rise_m",0),0 if b.kind=="bridge" else plan.ramp_run_m,
				plan.pedestrian_capacity,loads.get(b,0),b.tile.x,b.tile.y,Bridge.deck_tiles(b)+1]))
		decks.append(nav._id(tile))
		decks.append(seen[b])
	return [bridges,decks]

static func align_vehicle(world,s:SettlerData) -> void:
	var nav=world.navigation
	if nav._native==null or nav.cell_size!=Vector2(2,2):
		Bridge.align_vehicles(world.bridge_tiles,s.path,s.position)
		world.Frontier.District.Streets.align_vehicles(s.path,world)
		return
	var layout:=bridge_layout(world)
	var t:=Time.get_ticks_usec() if world._profile!=null else 0
	var count:=s.path.size()
	s.path=nav._native.align_lanes(s.position,s.path,layout[0],layout[1])
	if world._profile!=null: world._profile.cross(&"align_lanes",t,12+count*12+layout[0].size()*8+layout[1].size()*4,s.path.size()*12)

static func apply_treads(w:WorldState,treads:PackedInt32Array) -> void:
	if treads.is_empty(): return
	if w.foot_traffic.is_empty(): w.foot_traffic.resize(w.TRAFFIC_CELLS.x*w.TRAFFIC_CELLS.y)
	if w.hour_wear.is_empty(): w.hour_wear.resize(w.TRAFFIC_CELLS.x*w.TRAFFIC_CELLS.y)
	for i in treads:
		var old:=w.hour_wear[i]
		if old>=w.HOURLY_WEAR: continue
		if old==0: w.hour_cells.append(i)
		w.hour_wear[i]=old+1
		var worn:=w.foot_traffic[i]
		if worn==0: w.worn_cells.append(i)
		if worn<255: w.foot_traffic[i]=worn+1
		w.foot_traffic_changed=true
