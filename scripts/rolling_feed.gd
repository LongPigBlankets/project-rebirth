extends RefCounted
## What a Rolling Mill rolls (owner, 2026-12-28): ingots that still glow, first from the Casting Mould at its inlet, then from any mould in
## the settlement that casts to order. Grades 2 and 3 have a furnace, so they also take cold metal from Storage. Grade 1 has none: only
## lead, which is soft enough, and the zinc for a coat go in cold.
const Inventory:=preload("res://scripts/graded_inventory.gd")
const HOT:="hot_cast_"
const COLD:=["lead","zinc"]
const WHEEL:="casting_mould"
const INLET:="casting_in"

static func cast(good:String) -> bool: return Definitions.GOODS.has(HOT+good)
static func furnace(b) -> bool: return b.kind!=Definitions.ROLLING_MILLS[0]
## The casting wheels that hand their ingots to this mill. The view's copy of the world has no network, so it looks at the ports.
static func wheels(world,b) -> Array:
	if "industry" in world: return world.industry.reached(world,b,INLET,WHEEL)
	var match_:Dictionary=load("res://scripts/industrial_modules.gd").port_matches(world,b).get(INLET,{}); var wheel=world.get_building(int(match_.get("building",-1)))
	return [wheel] if wheel!=null and wheel.kind==WHEEL and world.usable_building(wheel) and wheel.mode=="production" else []
static func sources(world,b) -> Array: return wheels(world,b).map(func(wheel): return wheel.inventory_buffers)+[world.production_state]

## Leaves in `pool` only what this mill can take, and counts glowing ingots as the metal they are of.
static func fill(world,b,pool:Dictionary) -> void:
	if not furnace(b):
		for token in pool.keys():
			if cast(Inventory.good(token)) and Inventory.good(token) not in COLD: pool.erase(token)
	for source in sources(world,b):
		for token in source:
			var good:=Inventory.good(token)
			if good.begins_with(HOT): Inventory.add(pool,good.trim_prefix(HOT),DataSchema.number(source[token]),Inventory.grade(token))

## Takes one metal while it is hot, and returns how much is still to come from Storage.
static func take(world,b,token:String,amount:float) -> float:
	var good:=HOT+Inventory.good(token); var level:=Inventory.grade(token); var key:=Inventory.key(good,level)
	if not cast(Inventory.good(token)): return amount
	for source in sources(world,b):
		var share:=minf(amount,maxf(0.,DataSchema.number(source.get(key))))
		if share<=0.: continue
		Inventory.take(source,{key:share}); world.GoodsAccounting.record(world,good,0,share,level); amount-=share
	return amount

## Why there is nothing to roll.
static func issue(world,b,missing:String) -> String:
	var good:=missing.get_slice(" G",0)
	if not cast(good) or good in COLD: return "Needs "+missing
	var metal:String=Definitions.GOODS[good].name; var there:=not wheels(world,b).is_empty()
	if furnace(b): return "Needs %s · glowing from a Casting Mould or cold from Storage"%metal
	return "Waiting for glowing ingots of %s"%metal+("" if there else " · put a Casting Mould against the inlet, or cast %s to order"%metal)
