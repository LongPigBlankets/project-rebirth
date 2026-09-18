extends RefCounted
## New-game cargo, never a load-time grant. Same seed reproduces salvage contents/sites.
static func distribute(world) -> void:
	for token in world.stock: world.stock[token]=0
	var index:=0
	var supplies: Dictionary=preload("res://scripts/data/catalog.gd").document("starting_supplies")
	for good in supplies:
		var left:=int(supplies[good])
		while left>0 and index<world.settlers.size():
			var s=world.settlers[index]; index+=1
			s.carried_good=good; s.carried_grade=1; s.cheat_cargo=true
			s.carried_amount=mini(left,SettlerData.CARRY_CAPACITY); left-=s.carried_amount
			s.activity="Carrying starting supplies"

static func seed_caches(world,seed_value: int) -> void:
	var rng:=RandomNumberGenerator.new(); rng.seed=seed_value
	# A starter kiln needs 15 bricks. Six modules need 60 concrete, currently salvage-only.
	var goods: Array=["brick","brick","concrete","concrete","concrete","concrete","concrete","concrete"]
	var pool: Array=["wood","brick","iron","glass","berries","plastic","leather","fabric","medicine","bottles","broken_tools","steel_parts"]
	for i in range(16): goods.append(pool[rng.randi_range(0,pool.size()-1)])
	var region: Rect2i=world.navigation.region
	for i in range(goods.size()):
		var id: String="seeded_salvage_%02d"%i
		if world.caches.any(func(c): return c.id==id): continue
		for attempt in range(2000):
			# Starter brick stashes are on the camp side of the river, away from the base.
			var tile:=Vector2i(rng.randi_range(32,90),rng.randi_range(10,88)) if i<2 else Vector2i(rng.randi_range(region.position.x+2,region.end.x-3),rng.randi_range(region.position.y+2,region.end.y-3))
			if tile.distance_to(world.depot)<14 or not world.walkable(tile): continue
			if world.navigation.get_id_path(world.depot,tile).is_empty(): continue
			if world.resources.any(func(r): return r.cell==tile and r.quantity>0): continue
			if world.caches.any(func(c): return DataSchema.vector2i_value(c.location).distance_to(tile)<8): continue
			world.caches.append(DataSchema.normalize("cache",{"id":id,"location":[tile.x,tile.y],"contents":[{"good":goods[i],"qty":10,"grade":1}],"discovered":false,"discovery_condition":{"skill":"exploration","radius":10}}))
			break
