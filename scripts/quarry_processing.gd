extends RefCounted
## The breaker sizes a whole block. Only the sorter separates its constituent masses.
const Collection=preload("res://scripts/quarry_collection.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const BREAK_MINUTES:=45
const SORT_MINUTES:=30
const Optical=preload("res://scripts/optical_sorter.gd")
const REJECT:="waste_rock"

static func running(world,b) -> bool:
	if not world.usable_building(b) or b.mode!="production":
		b.status="Stopped"
		return false
	if int(b.stats.workers_present)==0:
		b.status="Waiting for an operator"
		return false
	return true

static func break_block(world,network,b) -> void:
	if not running(world,b): return
	if b.stats.has("mixed_feed"):
		var sorter=network.connected_sorter(world,b,"mixed_out")
		if sorter==null or sorter.stats.has("mixed_feed"):
			b.status="Mixed feed ready · waiting for sorter intake"
			return
		sorter.stats.mixed_feed=b.stats.mixed_feed
		b.stats.erase("mixed_feed")
		b.status="Mixed feed delivered to sorter"
	elif Inventory.quantity(b.inventory_buffers,Collection.GOOD)>0:
		network.operate(world,b,"mechanical")
		var minute:=int(b.stats.get("break_minutes",0))+1
		b.stats.break_minutes=minute
		b.status=("Splitting the block on the bed" if minute<16 else "Breaking and sizing stone to 50 mm") + " · %d/%d" % [minute,BREAK_MINUTES]
		if minute==BREAK_MINUTES:
			Inventory.take(b.inventory_buffers,{Collection.GOOD:1})
			b.stats.mixed_feed=b.stats.block_contents
			b.stats.erase("block_contents")
			b.stats.erase("break_minutes")
			b.batches+=1
	else:
		Collection.receive_from_cradle(world,network,b,network.connected(world,b,"cradle_in","block_handling_g1"))

static func sort_feed(world,network,b) -> void:
	if not running(world,b): return
	# The outlet bins can be emptied independently. Keep blocked goods local.
	for token in b.inventory_buffers.keys():
		var amount:=float(b.inventory_buffers[token])
		if amount<=0: continue
		if token==REJECT and b.stats.has("iron_reject"):
			if not preload("res://scripts/iron_pit.gd").pass_reject(world,network,b,int(amount)):continue
		elif token==REJECT:
			var tip=network.connected(world,b,"reject_out","mine_waste_handling_g1")
			if tip==null: continue
			Inventory.add(tip.inventory_buffers,REJECT,amount)
		else:
			var outlet: String=b.stats.get("ore_chutes",{}).get(token,"primary_ore_out")
			if not preload("res://scripts/iron_pit.gd").to_yard(world,network,b,outlet,token,amount):continue
		b.inventory_buffers.erase(token)
	if not b.inventory_buffers.is_empty():
		b.status="Sorted material waiting at the outlets"
		return
	if not b.stats.has("mixed_feed"):
		b.stats.erase("ore_chutes")
		b.status="Waiting for mixed feed"
		return
	network.operate(world,b,"mechanical")
	var minute:=int(b.stats.get("screen_minutes",0))+1
	if b.kind=="ore_sorter_g3":
		if minute==1: Optical.assign_chutes(world,network,b)
		Optical.meter(b,minute)
	b.stats.screen_minutes=minute
	b.status="Screening and picking mixed feed · %d/%d" % [minute,SORT_MINUTES]
	if minute<SORT_MINUTES: return
	var blend: Dictionary=b.stats.get("optical_sorted",{}) if b.kind=="ore_sorter_g3" else b.stats.mixed_feed
	b.stats.erase("optical_sorted")
	for token in blend:
		Inventory.add(b.inventory_buffers,Inventory.good(token),float(blend[token]),Inventory.grade(token))
	b.stats.erase("mixed_feed")
	b.stats.erase("screen_minutes")
	if b.stats.has("iron_feed"):
		b.stats.iron_reject=b.stats.iron_feed
		b.stats.erase("iron_feed")
	b.batches+=1
	b.status="Sorted material ready at the outlets"

static func pose(model: Node3D,b) -> void:
	var minutes:=int(b.stats.get("break_minutes",0))
	var whole:=Inventory.quantity(b.inventory_buffers,Collection.GOOD)>0
	var stone: Node3D=model.get_node_or_null("Consignment")
	if whole and stone==null:
		stone=Collection.stone_mesh()
		model.add_child(stone)
		stone.position=Collection.BREAKER_DOCK+Vector3.RIGHT*9
	if stone!=null: stone.visible=whole and minutes<16
	model.get_node("SplitStones").visible=whole and minutes>=16
	model.get_node("SizedFeed").visible=b.stats.has("mixed_feed") or (whole and minutes>25)
	model.get_node("Flywheels").rotation.z=-maxi(minutes-15,0)*.57
