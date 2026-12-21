extends RefCounted
## New-game cargo, never a load-time grant. Same seed reproduces salvage contents/sites.
static func distribute(world) -> void:
	# Match the float quantities used by WorldState initialization and load.
	for token in world.stock: world.stock[token]=0.0
	var remaining:Dictionary=preload("res://scripts/data/catalog.gd").document("starting_supplies").duplicate()
	# Prioritise available storage and tent materials. Missing materials still require gathering or salvage.
	var priority:=preload("res://scripts/construction.gd").cost("storage")
	priority.merge(preload("res://scripts/construction.gd").cost("tent"))
	var index:=0
	while index<world.settlers.size():
		var before:=index
		var choices:Dictionary=priority if not priority.is_empty() else remaining
		for good in choices.keys():
			if index==world.settlers.size(): break
			var amount:=mini(int(remaining.get(good,0)),Definitions.units_that_fit(good,SettlerData.CARRY_CAPACITY))
			if amount>0:
				var s=world.settlers[index]
				s.carried_good=good
				s.carried_grade=1
				s.cheat_cargo=true
				s.carried_amount=amount
				s.activity="Carrying starting supplies"
				remaining[good]-=amount
				index+=1
			if priority.has(good):
				priority[good]-=amount
				if amount==0 or priority[good]<=0 or remaining.get(good,0)<=0: priority.erase(good)
		if index==before and choices==remaining: break
	# Place the remaining supplies on separate reachable tiles beside the founders.
	var tiles:Array[Vector2i]=[]
	for radius in range(1,6):
		for y in range(-radius,radius+1):
			for x in range(-radius,radius+1):
				if maxi(absi(x),absi(y))!=radius: continue
				var tile:Vector2i=world.depot+Vector2i(x,y)
				if not world.walkable(tile) or world.water_tiles.has(tile): continue
				if world.navigation.get_id_path(world.depot,tile).is_empty(): continue
				tiles.append(tile)
		if tiles.size()>=remaining.size(): break
	for good in remaining:
		if remaining[good]>0:
			world.drop_goods(good,int(remaining[good]),tiles.pop_front() if not tiles.is_empty() else world.depot,true)

static func seed_caches(world,seed_value: int) -> void:
	var rng:=RandomNumberGenerator.new(); rng.seed=seed_value
	# A starter kiln needs 15 bricks. Six modules need 60 concrete blocks, currently salvage-only.
	var goods: Array=["brick","brick","concrete_block","concrete_block","concrete_block","concrete_block","concrete_block","concrete_block"]
	var pool: Array=["wood","brick","iron","glass","berries","salvaged_plastic","leather","fabric","medicine","bottles","broken_tools","steel"]
	for i in range(16): goods.append(pool[rng.randi_range(0,pool.size()-1)])
	var region: Rect2i=world.navigation.region
	for i in range(goods.size()):
		var id: String="seeded_salvage_%02d"%i
		if world.caches.any(func(c): return c.id==id): continue
		for attempt in range(2000):
			# Starter brick stashes are on the camp side of the river, away from the base.
			var tile:=Vector2i(rng.randi_range(32,90),rng.randi_range(10,88)) if i<2 else Vector2i(rng.randi_range(region.position.x+2,region.end.x-3),rng.randi_range(region.position.y+2,region.end.y-3))
			if not Definitions.in_valley(tile) or tile.distance_to(world.depot)<14 or not world.walkable(tile): continue
			if world.navigation.get_id_path(world.depot,tile).is_empty(): continue
			if world.resources.any(func(r): return r.cell==tile and r.quantity>0): continue
			if world.caches.any(func(c): return DataSchema.vector2i_value(c.location).distance_to(tile)<8): continue
			world.caches.append(DataSchema.normalize("cache",{"id":id,"location":[tile.x,tile.y],"contents":[{"good":goods[i],"qty":10,"grade":1}],"discovered":false,"discovery_condition":{"skill":"exploration","radius":10}}))
			break
