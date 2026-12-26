extends RefCounted
## Section surveys, dock access and finite inventory for the ruined factories.
## Each site binds a distinct pair of stock and survey keys in Frontier and saves.

const Dismantling:=preload("res://scripts/dismantling.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")

# Building inventories are legacy Frontier fields. Vehicle records are
# nested by persistent ID so adding a wreck needs no new save fields.
static func record(site:Dictionary,frontier):
	if site.has("station_lorry"): return frontier.station.lorry
	if site.has("wreck"): return frontier.wrecks[str(site.id)]
	return frontier

static func surveys(site:Dictionary,frontier) -> Array:
	return record(site,frontier)[site.surveys]

static func dismantled(site:Dictionary,frontier) -> Array:
	return frontier.dismantled.get(str(site.id),[]) if not site.has("station_lorry") else frontier.station.lorry.dismantled

# Installed equipment stays put until a crew takes the section apart.
static func locked(site:Dictionary,frontier,section:String,token:String) -> bool:
	return Dismantling.fitted(token) and section not in dismantled(site,frontier)

static func total(stock: Dictionary) -> int:
	var n := 0
	for contents in stock.values():
		for amount in contents.values(): n += int(amount)
	return n

# The legacy save field foundation_bricks stores quantities per section.
# Keeping it preserves depleted piles when a tower changes to concrete blocks.
static func foundation_good(site: Dictionary) -> String:
	return site.get("foundation_good","brick")

static func foundation_limit(site: Dictionary, section: String) -> int:
	var size: Vector2i = site.area.size
	var share := ceili(2.0*(size.x+size.y)*Definitions.TILE_SIZE/site.stock.size())
	return site.stock[section].get(foundation_good(site),share)

static func available(site: Dictionary, frontier) -> Dictionary:
	var stock: Dictionary = record(site,frontier)[site.inventory]
	if site.has("wreck"): return stock
	var id := str(site.id)
	if frontier.factory_damage.get(id,0)!=2: return stock
	var piles: Dictionary = frontier.foundation_bricks.get(id,{})
	var result_stock := {}
	var material := foundation_good(site)
	for key in site.stock:
		var n: int = stock[key].get(material,piles.get(key,foundation_limit(site,key)))
		result_stock[key]={material:0 if site.id in frontier.recovered_houses else n}
	return result_stock

static func restore(site: Dictionary, frontier, data: Dictionary) -> void:
	var state=record(site,frontier)
	state[site.surveys].clear()
	state[site.inventory] = site.stock.duplicate(true)
	var saved := DataSchema.dictionary(data.get(site.inventory))
	var piles := DataSchema.dictionary(DataSchema.dictionary(data.get("foundation_bricks")).get(str(site.id)))
	var remaining_piles := {}
	for section in site.stock:
		var contents := DataSchema.dictionary(saved.get(section))
		if not site.stock[section].has(foundation_good(site)) and piles.has(section):
			var limit := foundation_limit(site,section)
			remaining_piles[section] = clampi(int(DataSchema.number(piles[section],limit)),0,limit)
		var stripped:bool=section in DataSchema.array(DataSchema.dictionary(data.get("dismantled")).get(str(site.id)))
		if stripped: frontier.dismantled.get_or_add(str(site.id),[]).append(section)
		state[site.inventory][section]=restore_section(site.stock[section],contents,stripped)
		if site.id in frontier.recovered_houses:
			for good in state[site.inventory][section]: state[site.inventory][section][good]=0
		if section in DataSchema.array(data.get(site.surveys)):
			state[site.surveys].append(section)
	if not remaining_piles.is_empty(): frontier.foundation_bricks[str(site.id)] = remaining_piles
	if total(state[site.inventory])==0 and site.id not in frontier.recovered_houses:
		frontier.recovered_houses.append(site.id)

# A dismantled section also holds scrap, up to the amount an unskilled crew makes.
static func restore_section(initial:Dictionary,contents:Dictionary,stripped:bool) -> Dictionary:
	var limits:=initial.duplicate()
	if stripped:
		limits.merge(Dismantling.strip(initial,0),true)
		for good in initial: limits[good]=maxi(limits[good],initial[good])
	var result:={}
	for good in limits:
		var n:=clampi(int(DataSchema.number(contents.get(good),initial.get(good,0))),0,limits[good])
		if n>0 or initial.has(good): result[good]=n
	return result

static func door(site: Dictionary, section: String) -> Vector2i:
	var point = site.doors[section]
	if point is Vector2i: return site.area.position + point
	return Vector2i(site.area.position.x+point,site.area.end.y)

static func _near_side(points:Array,position:Vector3) -> Vector2i:
	var tile:=Definitions.world_tile(position)
	return points[0] if tile.distance_squared_to(points[0])<=tile.distance_squared_to(points[1]) else points[1]

static func work_position(site:Dictionary,section:String,position:Vector3) -> Vector2i:
	if site.has("blockade"): return _near_side(site.blockade.doors,position)
	return door(site,section)

# The long flatbed needs its centre further back from the wall.
static func dock(site: Dictionary, cart: Dictionary) -> Vector2i:
	if site.has("blockade"):
		var p:=preload("res://scripts/cart_logistics.gd").position(cart)
		return _near_side(site.blockade.docks,p)
	if site.has("wreck"): return site.dock
	var depth := 4 if cart.get("vehicle_kind")=="lorry" else 2 if cart.get("vehicle_kind")=="pickup" else 1
	return Vector2i(site.lane.position)+Vector2i.DOWN*depth

static func next_section(site: Dictionary, world, requested: String) -> String:
	for key in site.stock:
		if (requested!="" and key!=requested) or key in surveys(site,world.frontier): continue
		var tile := door(site,key)
		var doors:Array=site.blockade.doors if site.has("blockade") else [tile]
		if world.settlers.any(func(p): return p.job=="ExploreRuin" and p.work_tile in doors): continue
		return key
	return ""

static func finish_survey(site: Dictionary, world, tile: Vector2i) -> bool:
	for key in site.stock:
		if door(site,key)!=tile and (not site.has("blockade") or tile not in site.blockade.doors): continue
		if site.id not in world.frontier.omitted_houses and key not in surveys(site,world.frontier):
			if surveys(site,world.frontier).is_empty() and not site.has("wreck") and not site.has("station_lorry"):
				preload("res://scripts/workshop_manuals.gd").collect(world,site.id)
			surveys(site,world.frontier).append(key)
		return true
	return false

static func parked(site: Dictionary, world, cart: Dictionary) -> bool:
	if cart.is_empty() or cart.get("broken",false) or cart.mode=="unload": return false
	var here: Vector2i = Definitions.world_tile(world.Carts.position(cart))
	if here != dock(site,cart): return false
	for driver in world.settlers:
		if driver.id==int(cart.driver):
			return driver.driving and driver.path.is_empty() and driver.need_task.is_empty() and driver.cart_id==int(cart.id)
	return false

static func can_collect(site: Dictionary, person, section: String) -> bool:
	return person!=null and person.cart_id<0 and person.inside_building<0 and person.job=="Idle" and person.need_task.is_empty() and person.path.is_empty() and Definitions.world_tile(person.position)==work_position(site,section,person.position)

static func result(site: Dictionary, amount: int, message: String) -> Dictionary:
	return {"ok":amount>0,"message":message,"amount":amount,"id":site.id}

# One crew takes a surveyed section apart, once. Anyone can carry the results.
static func dismantle(site:Dictionary,world,section:String,person) -> Dictionary:
	var f=world.frontier
	if site.id in f.omitted_houses or site.id in f.recovered_houses: return result(site,0,"There is no stock here.")
	var stock:=available(site,f)
	if not stock.has(section) or section not in surveys(site,f): return result(site,0,"Survey this section first.")
	var before:=Dismantling.equipment(stock[section])
	if before==0 or section in dismantled(site,f): return result(site,0,"There is no equipment to dismantle here.")
	if not can_collect(site,person,section): return result(site,0,"Send an idle settler to this section first.")
	var expert=Dismantling.best(Dismantling.crew(world,person.position))
	var rank:=Dismantling.level(expert)
	var stripped:=Dismantling.strip(stock[section],rank)
	record(site,f)[site.inventory][section]=stripped
	if site.has("station_lorry"): f.station.lorry.dismantled.append(section)
	else: f.dismantled.get_or_add(str(site.id),[]).append(section)
	var kept:=Dismantling.equipment(stripped)
	if rank==0: return result(site,before,"No mechanic present. All %d parts became scrap."%before)
	return result(site,before,"%s (Mechanics L%d) recovered %d of %d parts intact."%[expert.display_name,rank,kept,before])

# Commands run serially. Check capacity and deduct the amount accepted in one command.
# No outstanding reservations or uncollectable piles, even if two orders arrive in one tick.
static func collect(site: Dictionary, world, args: Dictionary, person, cart: Dictionary) -> Dictionary:
	var f = world.frontier
	var section := str(args.get("section",""))
	var item := str(args.get("good",""))
	if site.id in f.omitted_houses or site.id in f.recovered_houses:
		return result(site,0,"There is no stock here.")
	# Use exactly the same filtered stock for manual, selected and automatic loads.
	var stock := available(site,f)
	if not stock.has(section) or section not in surveys(site,f):
		return result(site,0,"Survey this section first.")
	if item!="" and not stock[section].has(item):
		return result(site,0,"Choose goods from this section.")
	if item!="" and locked(site,f,section,item):
		return result(site,0,"Dismantle this section first.")
	var by_vehicle := args.has("cart")
	var item_good:=Inventory.good(item)
	if by_vehicle:
		if not parked(site,world,cart): return result(site,0,"Send a staffed vehicle to the loading bay first.")
		if item!="" and not world.Carts.compatible(cart,item_good): return result(site,0,world.Carts.UNLOAD_FIRST)
		if item!="" and world.Carts.room_for(cart,item_good)==0:
			if world.Carts.deck_full(cart): return result(site,0,"No space left on the cargo bed.")
			return result(site,0,"Insufficient capacity. Each %s weighs %s."%[Definitions.GOODS[item_good].name,Definitions.format_weight(Definitions.unit_weight(item_good))])
	elif not can_collect(site,person,section):
		return result(site,0,"Send an idle settler to this section first.")
	var sections := [section]
	if by_vehicle and item=="" and args.get("all")==true:
		for other in surveys(site,f):
			if other!=section: sections.append(other)
	var moved := 0
	var waiting:=false
	for key in sections:
		for token in stock[key]:
			if item!="" and token!=item: continue
			var remaining: int = stock[key][token]
			if remaining>0 and locked(site,f,key,token):
				waiting=true
				continue
			var good:=Inventory.good(token)
			var grade:=Inventory.grade(token)
			if by_vehicle and args.get("substation")==true:
				var needed:int=world.Frontier.Station.missing(f.station,good)
				remaining=mini(remaining,needed-int(world.Inventory.quantity(cart.cargo,good)))
			if remaining<=0: continue
			var accepted := 0
			if by_vehicle:
				if not Definitions.can_transport(good,"cart"): continue
				accepted = world.Carts.load_cargo(cart,token,remaining)
			else:
				if person.carried_amount>0 and (person.carried_good!=good or person.carried_grade!=grade or person.cheat_cargo): continue
				accepted = mini(remaining,maxi(0,person.carry_capacity(good,grade)-person.carried_amount))
				if accepted>0:
					person.carried_good = good
					person.carried_grade = grade
					person.cheat_cargo = false
					person.carried_amount += accepted
					person.manual_wait = true
			if accepted==0: continue
			if good==foundation_good(site) and not site.stock[key].has(good):
				var id := str(site.id)
				if not f.foundation_bricks.has(id): f.foundation_bricks[id]={}
				f.foundation_bricks[id][key]=remaining-accepted
			else:
				record(site,f)[site.inventory][key][token] -= accepted
			moved += accepted
	if moved==0:
		if waiting and (not by_vehicle or world.Carts.count(cart)==0): return result(site,0,"Dismantle the remaining equipment first.")
		if by_vehicle and world.Carts.single_good(cart) and world.Carts.count(cart)>0:
			return result(site,0,"No more of this good can be loaded here. Unload before switching goods.")
		return result(site,0,"No space or stock left." if by_vehicle else "Check stock and free hands. Heavy equipment needs a vehicle.")
	var left := total(available(site,f))
	# Clearing the last pile finishes this site just like a regular recovery.
	# Never let an appearance change or a reload respawn a cleared factory.
	if left==0 and site.has("station_lorry"):
		return result(site,moved,"Debris cleared. Select Repair substation to begin.")
	if left==0:
		f.recovered_houses.append(site.id)
		for contents in record(site,f)[site.inventory].values():
			for good in contents: contents[good]=0
		if site.has("wreck"): world.rebuild_navigation()
		if site.has("blockade"): return result(site,moved,"Wreckage removed. The pass is open.")
	return result(site,moved,"Loaded %d units. %d remain in the %s." % [moved,left,site.title])

# Move only idle trees and keep their IDs, quantities and generation order.
# Plan the entire relocation before moving any resource in an older settlement.
static func clear_trees(world, area: Rect2i, woodland: Rect2i, lane := Rect2i()) -> bool:
	var trees := []
	var used := {}
	for resource in world.resources:
		used[resource.cell] = true
		if (area.has_point(resource.cell) or lane.has_point(resource.cell)) and resource.quantity>0:
			if resource.good!="wood": return false
			trees.append(resource)
	if trees.is_empty(): return true
	for person in world.settlers:
		if trees.any(func(tree): return tree.id==person.resource_id): return false
		used[Definitions.world_tile(person.position)] = true
	for cache in world.caches: used[DataSchema.vector2i_value(cache.location)] = true
	for pile in world.ground_goods: used[pile.cell] = true
	for cart in world.frontier.carts: used[Definitions.world_tile(world.Carts.position(cart))] = true
	var spots := []
	for y in range(woodland.position.y,woodland.end.y):
		for x in range(woodland.position.x,woodland.end.x):
			var tile := Vector2i(x,y)
			if used.has(tile) or world.water_tiles.has(tile): continue
			if world.Frontier.overlaps_ruin(Rect2i(tile,Vector2i.ONE).grow(1),world.frontier.omitted_houses): continue
			# Keep paths and the existing cache approach free.
			if x%4==0 or y%4==0 or tile.distance_to(Vector2i(115,-15))<4: continue
			if world.buildings.any(func(b): return Rect2i(b.tile,b.footprint()).grow(1).has_point(tile)): continue
			if world.enclosures.any(func(h): return world.Enclosures.rect(h).grow(1).has_point(tile)): continue
			spots.append(tile)
	if spots.size()<trees.size(): return false
	# Disperse the moved trees without advancing the map generation RNG.
	spots.sort_custom(func(a,b): return hash(a)<hash(b))
	for i in trees.size(): trees[i].cell=spots[i]
	return true
