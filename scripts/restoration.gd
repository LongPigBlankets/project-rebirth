extends RefCounted
## Recoverable yards: the mine, the apartments, the works, the valley gas station,
## and near the camp the Process Chamber of the first steelworks.
## Their modules are ordinary catalogue buildings that start damaged. Parts
## and equipment gather in the site's yard, then a crew of mechanics repairs
## one module at a time. Belts carry the work from one module to the next.
## Quantities and hours are provisional.
const Inventory:=preload("res://scripts/graded_inventory.gd")
const Skills:=preload("res://scripts/skill_progression.gd")
const Extent:=preload("res://scripts/world_extent.gd")
const Valley:=preload("res://scripts/valley_station.gd")
const Rest:=preload("res://scripts/accommodation.gd")
const DELIVERY:="SupplyYard"
const SEARCH:="SearchYard"
const JOBS:=[DELIVERY,SEARCH]
const CREW:=10
const MECHANICS:=3
const DAMAGED:=0.35
## A resident sleeps at home when this close to it, in metres.
const REACH:=600.0
const TRADES:={"mechanical":["Mechanics","mechanics"],"construction":["Construction","builders"]}
## Reusable equipment stays in the yard between repairs.
const KIT:={"welding_equipment":2,"construction_equipment":1}

## Belts list the module that feeds them, the first tile, the direction and
## the number of 4 m sections. "merges" names the sections that open onto a
## belt at their side. Tiles are relative to the area's corner.
static var SITES:Dictionary=_layout()

static func _tile(survey:Vector2,offset:Vector2i) -> Vector2i:
	return Vector2i((Extent.placed(survey)/Definitions.TILE_SIZE).floor())+offset

static func _layout() -> Dictionary:
	var east:=Vector2i.RIGHT
	var south:=Vector2i.DOWN
	var result:={
		"mine":{
			"title":"Hillside mine","area":Rect2i(_tile(Vector2(-3820,8384),Vector2i(-12,-7)),Vector2i(25,15)),
			"skill":"mining","level":1,"hours":24,"dock":Vector2i(19,12),
			"shed":{"tile":Vector2i(12,9),"door":Vector2i(13,12),
				"goods":{"welding_equipment":2,"construction_equipment":1,"mining_equipment":2}},
			"modules":[
				{"kind":"shaft_development_g1","tile":Vector2i(0,1),"equipment":{"mining_equipment":1},
					"bill":{"concrete_block":20,"steel":15,"wire":20}},
				{"kind":"ore_sorter_g2","tile":Vector2i(7,2),
					"bill":{"concrete_block":10,"moving_parts":20,"motor":2}},
				{"kind":"concentrate_beneficiation_g1","tile":Vector2i(17,1),
					"bill":{"concrete_block":15,"piping":10,"motor":2,"hydraulic_equipment":1}},
				{"kind":"quarry_development_g1","tile":Vector2i(2,8),"equipment":{"mining_equipment":1},
					"bill":{"concrete_block":15,"steel":10,"wire":10}},
			],
			"belts":[
				{"from":0,"start":Vector2i(3,2),"along":east,"sections":2,"model":"flat_conveyor_g1_single"},
				{"from":1,"start":Vector2i(13,2),"along":east,"sections":2,"model":"flat_conveyor_g1_single"},
			]},
		"works":{
			"title":"Manufacturing works","area":Rect2i(_tile(Vector2(-2880,9800),Vector2i(-19,-21)),Vector2i(40,35)),
			"skill":"metallurgy","level":3,"hours":48,"dock":Vector2i(35,18),
			# The last belt runs into the west side of the collapsed storehouse.
			"storehouse":Vector2i(33,22),
			"modules":[
				{"kind":"furnace_g3","tile":Vector2i(0,0),
					"bill":{"concrete_block":20,"brick":20,"wire":40,"electrical_components":20,"vessel@2":4}},
				{"kind":"casting_mould_g2","tile":Vector2i(2,12),
					"bill":{"concrete_block":10,"steel":20,"moving_parts":10}},
				{"kind":"rolling_mill_g3","tile":Vector2i(7,17),
					"bill":{"concrete_block":15,"moving_parts@2":20,"motor@2":4,"hydraulic_equipment@2":1}},
				{"kind":"press_g3","tile":Vector2i(7,24),
					"bill":{"concrete_block":15,"steel":20,"motor@2":2,"hydraulic_equipment@2":2}},
				{"kind":"drawing_extrusion_g3","tile":Vector2i(7,31),
					"bill":{"concrete_block":15,"moving_parts@2":10,"motor@2":2,"hydraulic_equipment@2":1}},
				{"kind":"machine_tool_g4","tile":Vector2i(15,23),
					"bill":{"concrete_block":10,"tool@2":4,"motor@2":2,"electrical_components@2":10}},
				{"kind":"assembly_g3","tile":Vector2i(25,24),
					"bill":{"concrete_block":15,"moving_parts@2":10,"motor":4,"compressor":1,"wire":20}},
			],
			"belts":[
				{"from":1,"start":Vector2i(3,15),"along":south,"sections":9,"merges":[1,5,8],"model":"flat_conveyor_g2_double"},
				{"from":1,"start":Vector2i(5,18),"along":east,"sections":1,"model":"flat_conveyor_g2_single"},
				{"from":1,"start":Vector2i(5,25),"along":east,"sections":1,"model":"flat_conveyor_g2_single"},
				{"from":1,"start":Vector2i(5,32),"along":east,"sections":1,"model":"flat_conveyor_g2_single"},
				{"from":2,"start":Vector2i(13,18),"along":east,"sections":9,"model":"flat_conveyor_g3_single"},
				{"from":3,"start":Vector2i(13,25),"along":east,"sections":1,"model":"flat_conveyor_g3_single"},
				{"from":4,"start":Vector2i(13,32),"along":east,"sections":9,"model":"flat_conveyor_g3_single"},
				{"from":5,"start":Vector2i(23,25),"along":east,"sections":1,"model":"flat_conveyor_g3_single"},
				{"from":6,"start":Vector2i(31,25),"along":east,"sections":1,"model":"flat_conveyor_g3_single"},
			]},
		# Builders finish this one as soon as they and the parts are on site.
		"apartments":{
			"title":"Mine apartments","area":Rect2i(_tile(Vector2(-3775,8502),Vector2i(-6,-4)),Vector2i(13,10)),
			"crew":5,"trade":"construction","rank":3,"hours":0,"dock":Vector2i(10,8),"height":20.0,"hosts":"mine",
			"modules":[
				{"kind":"apartment_g1","tile":Vector2i(1,1),"kit":{"construction_equipment":1},
					"bill":{"concrete_block":60,"brick":80,"wire":40,"electrical_components":20,"window":24}},
			],
			"belts":[]},
		# Survey metres. Reserve access at the front, outside all four bay footprints.
		"valley_power":{
			"title":"Central Valley Gas Power Plant",
			"area":Rect2i(Valley.CENTRE-Vector2i(30,34),Vector2i(60,68)),
			"skill":"electrical_engineering","level":3,"hours":48,"height":55.0,
			"dock":Vector2i(30,66),"belts":[],
			"modules":[
				{"kind":"gas_power_plant_g1","tile":Vector2i(20,4),
					"bill":{"concrete_block":60,"steel":40,"wire":80,"electrical_components@2":20,"moving_parts@2":10,"piping@2":20}},
				{"kind":"exhaust_treatment","bay":"EN",
					"bill":{"concrete_block":20,"steel":15,"piping@2":16,"vessel@2":4,"motor@2":2}},
			]},
		# The first steelworks (owner, 2026-12-24). Its chamber comes with a small lance and a small flue, which serve until
		# the real modules stand (industrial_modules.gd). "near" the camp, so whoever works here later goes home at night.
		"steelworks":{
			"title":"Old steelworks","area":Rect2i(Vector2i(145,44),Vector2i(24,28)),"near":true,
			"crew":5,"rank":0,"skill":"mechanical","level":1,"hours":24,"dock":Vector2i(21,24),"height":26.0,
			"shed":{"tile":Vector2i(14,22),"door":Vector2i(15,25),"goods":{"welding_equipment":1,"construction_equipment":1}},
			"modules":[
				{"kind":"process_chamber","tile":Vector2i(0,0),"starter":["lance","flue"],
					"kit":{"welding_equipment":1,"construction_equipment":1},
					"bill":{"brick":10,"iron":5,"concrete_block":5}},
			],
			"belts":[]},
	}
	result.make_read_only()
	return result

static func fresh() -> Dictionary:
	var state:={}
	for key in SITES: state[key]={"stores":{},"found":not SITES[key].has("shed"),"residents":[]}
	return state

static func restore(value:Variant) -> Dictionary:
	var state:=fresh()
	var saved:=DataSchema.dictionary(value)
	for key in state:
		var entry:=DataSchema.dictionary(saved.get(key))
		state[key].found=state[key].found or entry.get("found")==true
		var stores:=DataSchema.dictionary(entry.get("stores"))
		for token in stores:
			var amount:=int(DataSchema.number(stores[token]))
			if Definitions.GOODS.has(Inventory.good(token)) and amount>0: state[key].stores[token]=amount
		for id in DataSchema.array(entry.get("residents")): state[key].residents.append(int(DataSchema.number(id,-1)))
	return state

static func populate(world) -> void:
	for key in SITES:
		var site:Dictionary=SITES[key]
		var core:BuildingData
		for index in site.modules.size():
			var spec:Dictionary=site.modules[index]
			var b:=BuildingData.new()
			b.id=world.next_id
			world.next_id+=1
			b.kind=spec.kind
			b.current_recipe=Definitions.recipe_for(b.kind).id
			b.hp=DataSchema.normalize("building_type",Definitions.BUILDING_TYPES[b.kind]).max_hp
			b.display_name=Definitions.BUILDINGS[b.kind].name
			b.condition=0.0
			b.stats={"yard":key,"module":index,"derelict":true}
			if spec.has("starter"): b.stats.starter=spec.starter.duplicate()
			if spec.has("bay"):
				var mount:Dictionary=world.TurbineBays.layout(core,spec.bay)
				b.tile=mount.tile
				b.quarter_turns=mount.rotation
				b.stats.merge({"power_core":core.id,"bay":spec.bay})
			else:
				b.tile=site.area.position+spec.tile
				if b.kind in Definitions.GAS_POWER_PLANTS: core=b
			b.status="Derelict"
			world.buildings.append(b)
			if core!=null: world._flatten_site(b)
		if core!=null: world.TurbineBays.reset(world,core)
	world.rebuild_navigation()

static func derelict(b) -> bool:
	return b!=null and b.stats.get("derelict",false)

## Not yet repaired, including a repair under way.
static func broken(b) -> bool:
	return b!=null and b.stats.has("yard") and (derelict(b) or b.under_construction)

static func module(b) -> Dictionary:
	return SITES[b.stats.yard].modules[int(b.stats.module)]

static func modules(world,key:String) -> Array:
	return world.buildings.filter(func(b): return b.stats.get("yard","")==key)

static func duration(b) -> float:
	return maxf(Definitions.TICK,SITES[b.stats.yard].hours*3600.0)

static func dock(key:String) -> Vector2i:
	return SITES[key].area.position+SITES[key].dock

static func shed_door(key:String) -> Vector2i:
	return SITES[key].area.position+SITES[key].shed.door

static func centre(key:String) -> Vector3:
	var r:Rect2i=SITES[key].area
	var mid:=(Vector2(r.position)+Vector2(r.size)*.5)*Definitions.TILE_SIZE
	return Vector3(mid.x,0,mid.y)

## Solid ground besides the modules themselves.
static func blocks(key:String) -> Array[Rect2i]:
	var site:Dictionary=SITES[key]
	var result:Array[Rect2i]=[]
	for belt in site.belts:
		var width:=2 if "double" in belt.model else 1
		var span:Vector2i=belt.along*belt.sections*2+Vector2i(belt.along.y,belt.along.x)*width
		result.append(Rect2i(site.area.position+belt.start,span))
	if site.has("shed"): result.append(Rect2i(site.area.position+site.shed.tile,Vector2i(3,3)))
	return result

static func fallen_stack(buildings:Array) -> bool:
	for b in buildings:
		if b.kind in Definitions.GAS_POWER_PLANTS and b.stats.get("yard","")=="valley_power": return broken(b)
	return false

static func reserve(nav,buildings:Array) -> void:
	if fallen_stack(buildings):
		for r in Valley.debris: nav.fill_solid_region(r,true)
	for key in SITES:
		for r in blocks(key): nav.fill_solid_region(r,true)

static func placement_error(rect:Rect2i,buildings:Array) -> String:
	if SITES.valley_power.area.grow(8).intersects(rect):
		for r in Valley.ring():
			if rect.intersects(r): return "Keep the power station road clear."
		if fallen_stack(buildings):
			for r in Valley.debris:
				if rect.intersects(r): return "Repair the power plant to clear the fallen chimney."
	for key in SITES:
		if not SITES[key].area.intersects(rect): continue
		for r in blocks(key):
			if r.intersects(rect): return "Keep the %s clear."%SITES[key].title.to_lower()
		if Rect2i(dock(key),Vector2i.ONE).grow(1).intersects(rect): return "Keep the delivery bay clear."
	return ""

static func result(ok:bool,message:String) -> Dictionary:
	return {"ok":ok,"id":-1,"message":message}

static func equipment(spec:Dictionary) -> Dictionary:
	var tools:Dictionary=spec.get("kit",KIT).duplicate()
	tools.merge(spec.get("equipment",{}))
	return tools

static func lines(amounts:Dictionary) -> Array:
	var entries:=[]
	for token in amounts:
		entries.append({"good":Inventory.good(token),"min_grade":Inventory.grade(token),"qty":amounts[token]})
	return entries

## Everything the remaining modules still need, less what the yard holds.
## Shared equipment is counted once. High grades cover the strictest lines first.
static func shortfall(world,key:String,only:int=-1) -> Array:
	var need:={}
	var tools:={}
	for b in modules(world,key):
		if not derelict(b) or (only>=0 and b.id!=only): continue
		var spec:=module(b)
		for token in spec.bill: need[token]=need.get(token,0)+spec.bill[token]
		var kit:=equipment(spec)
		for good in kit: tools[good]=maxi(tools.get(good,0),kit[good])
	# A kit in use returns to the yard, so another one is not needed.
	for b in modules(world,key):
		var loan:Dictionary=b.stats.get("loan",{})
		for token in loan:
			var good:=Inventory.good(token)
			if tools.has(good): tools[good]=maxi(0,tools[good]-int(loan[token]))
	need.merge(tools)
	var entries:=lines(need)
	entries.sort_custom(func(a,b): return a.min_grade>b.min_grade)
	var left:Dictionary=world.frontier.yards[key].stores.duplicate()
	for line in entries:
		var tokens:Array=left.keys()
		tokens.sort_custom(func(a,b): return Inventory.grade(a)>Inventory.grade(b))
		for token in tokens:
			if Inventory.good(token)!=line.good or Inventory.grade(token)<line.min_grade: continue
			var used:=mini(int(line.qty),int(left[token]))
			line.qty-=used
			left[token]-=used
	return entries.filter(func(line): return line.qty>0)

static func room(missing:Array,token:String) -> int:
	var n:=0
	for line in missing:
		if line.good==Inventory.good(token) and Inventory.grade(token)>=line.min_grade: n+=int(line.qty)
	return n

static func accept(world,key:String,token:String,amount:int) -> int:
	var used:=mini(amount,room(shortfall(world,key),token))
	if used>0: _store(world,key,token,used)
	return used

static func _store(world,key:String,token:String,amount:int) -> void:
	var stores:Dictionary=world.frontier.yards[key].stores
	stores[token]=int(stores.get(token,0))+amount

static func _parked(world,key:String,cart:Dictionary) -> bool:
	return world.Carts.position(cart).distance_to(Definitions.tile_center(dock(key)))<=1.5

static func _staffed(cart:Dictionary) -> bool:
	return not cart.is_empty() and not cart.get("broken",false) and int(cart.driver)>=0

static func unload(world,key:String,cart:Dictionary) -> int:
	var moved:=0
	for token in cart.cargo.keys():
		var used:=accept(world,key,token,int(cart.cargo[token]))
		moved+=used
		cart.cargo[token]-=used
		if cart.cargo[token]==0: cart.cargo.erase(token)
	return moved

## Send a vehicle with parts, first filling it up if it stands at Storage.
static func dispatch(world,key:String,cart:Dictionary) -> Dictionary:
	if not SITES.has(key): return result(false,"Choose a site.")
	if not _staffed(cart): return result(false,"Choose a working vehicle with a driver.")
	var missing:=shortfall(world,key)
	if missing.is_empty(): return result(false,"All materials are on site.")
	var useful:bool=cart.cargo.keys().any(func(token): return int(cart.cargo[token])>0 and room(missing,token)>0)
	var pickup:={}
	if not useful:
		if world.Carts.single_good(cart) and world.Carts.count(cart)>0: return result(false,world.Carts.UNLOAD_FIRST)
		var place:Vector3=world.Carts.position(cart)
		if world.buildings.any(func(b): return Definitions.general_store(b.kind) and world.usable_building(b) and place.distance_to(Definitions.tile_center(b.entrance_tile()))<3.0):
			pickup=_pick(world,cart,missing)
		if pickup.is_empty(): return result(false,"Load required parts, or park at Storage that has some.")
	if not world.Carts.order(world,cart,dock(key),true): return result(false,"No route to the site.")
	for token in pickup:
		var amount:int=world.Carts.load_cargo(cart,token,int(pickup[token]))
		Inventory.take(world.stock,{token:amount})
	cart.mode="yard"
	cart.yard=key
	return result(true,"Delivering to the %s."%SITES[key].title.to_lower())

static func _pick(world,cart:Dictionary,missing:Array) -> Dictionary:
	var chosen:={}
	var space:float=world.Carts.capacity(cart)-world.Carts.weight(cart)
	for line in missing:
		if not world.Carts.compatible(cart,line.good): continue
		var limit:=mini(world.Carts.room_for(cart,line.good),Definitions.units_that_fit(line.good,space))
		var have:=0
		for token in world.stock:
			if Inventory.good(token)==line.good and Inventory.grade(token)>=line.min_grade:
				have+=int(world.stock[token])-int(chosen.get(token,0))
		var n:=mini(limit,mini(int(line.qty),have))
		if n<=0: continue
		var pool:Dictionary=world.stock.duplicate()
		Inventory.take(pool,chosen)
		var plan:=Inventory.plan(pool,[{"good":line.good,"qty":n,"min_grade":line.min_grade}])
		if not plan.ok: continue
		for token in plan.items: chosen[token]=int(chosen.get(token,0))+int(plan.items[token])
		space-=n*Definitions.unit_weight(line.good)
		if world.Carts.single_good(cart): break
	return chosen

## Take idle equipment away, for example to the other site.
static func load_equipment(world,key:String,cart:Dictionary) -> Dictionary:
	if not SITES.has(key) or not _staffed(cart) or not _parked(world,key,cart):
		return result(false,"Park a staffed vehicle in the delivery bay first.")
	var stores:Dictionary=world.frontier.yards[key].stores
	var moved:=0
	for token in stores.keys():
		var good:=Inventory.good(token)
		if not KIT.has(good) and good!="mining_equipment": continue
		if not world.Carts.compatible(cart,good): continue
		var n:int=world.Carts.load_cargo(cart,token,int(stores[token]))
		stores[token]-=n
		if stores[token]==0: stores.erase(token)
		moved+=n
	return result(moved>0,"Loaded %d pieces of equipment."%moved if moved>0 else "No equipment to load, or no room for it.")

static func errand(world,key:String,s,job:String) -> Dictionary:
	if s==null or not SITES.has(key) or s.cart_id>=0 or not s.need_task.is_empty() or s.combat.engaged:
		return result(false,"Choose an available settler.")
	var tile:=dock(key)+Vector2i.LEFT
	if job==SEARCH:
		if world.frontier.yards[key].found: return result(false,"The equipment shed is already searched.")
		if Skills.level(s,"survival")<1: return result(false,"Requires a settler with Survival.")
		tile=shed_door(key)
	elif s.carried_amount<=0 or room(shortfall(world,key),Inventory.key(s.carried_good,s.carried_grade))<=0:
		return result(false,"Carry a required part first.")
	if not world.assign(s,job): return result(false,"Worker unavailable.")
	if not world.command_move(s,tile,false):
		world.assign(s,"Idle")
		return result(false,"No route to the site.")
	s.work_tile=tile
	return result(true,"%s is heading to the %s."%[s.display_name,SITES[key].title.to_lower()])

## Pay the parts from the yard, lend the equipment and open the work site.
static func start(world,b) -> Dictionary:
	if not derelict(b): return result(false,"Nothing to repair here.")
	var site:Dictionary=SITES[b.stats.yard]
	var able:=candidates(world,site)
	if site.hours==0 and able<crew_size(site): return result(false,"Needs %s. You have %d."%[requirement(site),able])
	var stores:Dictionary=world.frontier.yards[b.stats.yard].stores
	var spec:=module(b)
	var parts:=lines(spec.bill)
	parts.sort_custom(func(a,c): return a.min_grade>c.min_grade)
	var paid:=Inventory.plan(stores,parts)
	var tools:=Inventory.plan(stores,lines(equipment(spec)))
	if not paid.ok or not tools.ok:
		var missing:String=(paid if not paid.ok else tools).missing
		var good:=missing.get_slice(" ",0)
		return result(false,"The yard needs more %s."%missing.replace(good,Definitions.GOODS[good].name))
	for items in [paid.items,tools.items]:
		Inventory.take(stores,items)
		for token in items:
			stores[token]=int(stores[token])
			if stores[token]<=0: stores.erase(token)
	for token in paid.items: world.GoodsAccounting.record(world,Inventory.good(token),0,paid.items[token],Inventory.grade(token))
	b.stats.loan=tools.items
	b.stats.erase("derelict")
	b.condition=DAMAGED
	b.construction_progress=0.0
	b.under_construction=true
	b.status="Waiting for the repair crew"
	if site.hours==0:
		send_crew(world,b)
		return result(true,"%d of %d builders on their way."%[world.settlers.filter(func(s): return world.assigned_to(s,b.id)).size(),crew_size(site)])
	return result(true,"Repairs ordered. Send %d %s."%[crew_size(site),hands(site)])
## What a crew of this site is called.
static func hands(site:Dictionary) -> String:
	return trade(site)[1] if rank(site)>0 else "settlers"

static func crew_size(site:Dictionary) -> int:
	return site.get("crew",CREW)

## How many people work here at once until the module is repaired.
static func places(b) -> int:
	return crew_size(SITES[b.stats.yard])

static func trade(site:Dictionary) -> Array:
	return TRADES[site.get("trade","mechanical")]

static func rank(site:Dictionary) -> int:
	return site.get("rank",MECHANICS)

static func qualified(site:Dictionary,s) -> bool:
	return Skills.level(s,site.get("trade","mechanical"))>=rank(site)

static func specialist(site:Dictionary,s) -> bool:
	return not site.has("skill") or Skills.level(s,site.skill)>=site.level

static func candidates(world,site:Dictionary) -> int:
	return world.settlers.filter(func(s): return s.combat.hp>0 and qualified(site,s)).size()

## Fill the free places with the nearest idle qualified settlers, specialist first.
static func send_crew(world,b) -> Dictionary:
	if not broken(b) or derelict(b): return result(false,"Order the repair first.")
	var site:Dictionary=SITES[b.stats.yard]
	var here:Array=world.settlers.filter(func(s): return world.assigned_to(s,b.id))
	var free:Array=world.settlers.filter(func(s): return s.job=="Idle" and s.cart_id<0 and s.need_task.is_empty() and s.combat.hp>0 and qualified(site,s))
	var covered:=here.any(func(s): return specialist(site,s))
	var place:Vector3=b.world_position()
	free.sort_custom(func(p,q):
		if not covered and specialist(site,p)!=specialist(site,q): return specialist(site,p)
		return p.position.distance_squared_to(place)<q.position.distance_squared_to(place))
	var sent:=0
	for s in free:
		if here.size()+sent>=crew_size(site): break
		if world.assign(s,"Work",b.id): sent+=1
	if sent==0: return result(false,"No idle settler with %s L%d."%[trade(site)[0],rank(site)] if rank(site)>0 else "No idle settler.")
	return result(true,"%d %s sent. Crew %d/%d."%[sent,hands(site),here.size()+sent,crew_size(site)])

static func requirement(site:Dictionary) -> String:
	var text:="%d settlers"%crew_size(site)
	if rank(site)>0: text+=" with %s L%d"%[trade(site)[0],rank(site)]
	return text+", one of them with %s L%d"%[skill_name(site),site.level] if site.has("skill") else text
static func skill_name(site:Dictionary) -> String:
	return TRADES[site.skill][0] if TRADES.has(site.skill) else site.skill.capitalize()

## Repair crews and later operators carry rations and bed down on site, since
## the walk from camp takes most of a day. Meals still come out of Storage.
static func encamped(world,s) -> bool:
	if s.job!="Work" or not s.need_task.is_empty() or s.workplace_id<0: return false
	var b=world.get_building(s.workplace_id)
	return b!=null and b.stats.has("yard") and not derelict(b) and (b.under_construction or not SITES[b.stats.yard].has("near"))

static func night(world) -> bool:
	return world.needs_enabled and (world.hour_of_day()>=22.0 or world.hour_of_day()<6.0)

static func provision(world,s) -> void:
	if s.water_seconds<3600.0:
		s.water_seconds=s.water_capacity
		s.water_credit=s.need_drain
		s.changed_data()
		s.health_components.water=1.0
	if s.food_seconds<3600.0 and world.Needs.reserve_meal(world,s):
		world.GoodsAccounting.record(world,Inventory.good(s.meal_good),0,1,Inventory.grade(s.meal_good))
		s.meal_good=""
		s.food_seconds=Definitions.DAY_SECONDS
		s.food_access=1.0
		s.last_eaten_day=world.day_index()
		s.starving=false
		s.changed_data()
		s.health_components.food=1.0
	# Residents leave for their own bed instead (settler_needs.gd).
	if home(world,s)!=null:
		if s.need_task.is_empty() and s.eating: s.eating=false
		return
	# Stop for the night wherever they are, with the little rest the open ground gives.
	# As in a tent, the stationary flag keeps a sleeper in place.
	var asleep:=night(world)
	if asleep:
		# The waking drain goes on outdoors, so cancel it first.
		s.sleep_seconds+=Definitions.TICK
		s.sleep_seconds=Rest.refill(world,s,null,Definitions.TICK)
		Rest.adjust(world,s,null)
		s.slept_at=world.elapsed
	if asleep==s.eating: return
	s.eating=asleep
	s.activity="Camping for the night" if asleep else ("Resting at workplace" if s.path.is_empty() else "Walking")

static func housing(b) -> bool:
	return b!=null and b.stats.has("yard") and Definitions.BUILDING_TYPES[b.kind].get("sleep_capacity",0)>0

static func residents(world,b) -> Array:
	return world.frontier.yards[b.stats.yard].residents

## Where this settler sleeps, if that is repaired and within reach tonight.
static func home(world,s) -> BuildingData:
	for key in world.frontier.yards:
		if s.id not in world.frontier.yards[key].residents: continue
		for b in modules(world,key):
			if world.usable_building(b) and s.position.distance_to(b.world_position())<=REACH: return b
	return null

static func house(world,b,people:Array) -> Dictionary:
	if not housing(b) or not world.usable_building(b): return result(false,"Repair the building first.")
	var living:=residents(world,b)
	var beds:int=world.Access.sleep_capacity(b)
	var added:=0
	for s in people:
		if s==null or s.id in living or living.size()>=beds: continue
		living.append(s.id)
		s.changed_data()
		added+=1
	if added==0: return result(false,"All %d beds are taken."%beds if living.size()>=beds else "Everyone chosen already lives here.")
	return result(true,"%s now sleeps here."%people[0].display_name if people.size()==1 else "%d settlers now sleep here. %d of %d beds taken."%[added,living.size(),beds])

## Everyone working at the site this block belongs to, on shift or asleep.
static func miners(world,b) -> Array:
	var places_of_work:=modules(world,SITES[b.stats.yard].hosts).map(func(m): return m.id)
	return world.settlers.filter(func(s): return int(s.suspended_task.get("workplace",s.workplace_id)) in places_of_work)

static func evict(world,b,id:int) -> Dictionary:
	if not housing(b) or id not in residents(world,b): return result(false,"Nobody to move out.")
	residents(world,b).erase(id)
	var s=world.get_settler(id)
	if s!=null: s.changed_data()
	return result(true,"The bed is free.")

## Called from the construction clock. True while the module cannot operate.
static func work(world,b,delta:float) -> bool:
	if derelict(b):
		b.status="Derelict"
		return true
	if not b.under_construction: return false
	if not b.enabled or b.hp<=0 or b.condition<=0:
		b.status="Repairs paused · site disabled or damaged"
		return true
	if night(world):
		b.status="Crew camps until 06:00"
		return true
	var site:Dictionary=SITES[b.stats.yard]
	var stands:Array=b.work_tiles()
	var crew:Array=world.workplace_candidates(b.id).filter(func(s): return s.workplace_id==b.id and s.job=="Work" \
		and s.need_task.is_empty() and not s.eating and not s.combat.engaged and s.path.is_empty() \
		and s.work_tile in stands and s.position.distance_to(Definitions.tile_center(s.work_tile))<1.2 and qualified(site,s))
	var needed:=crew_size(site)
	if crew.size()<needed:
		b.status="Repairs need %d %s present · %d/%d"%[needed,hands(site),crew.size(),needed]
		return true
	if not crew.any(func(s): return specialist(site,s)):
		b.status="The crew needs %s L%d"%[skill_name(site),site.level]
		return true
	for s in crew:
		s.working=true
		s.activity="Repairing "+b.display_name
		Skills.record(world,s,site.get("trade","mechanical"),delta)
	b.construction_progress=minf(duration(b),b.construction_progress+delta)
	b.status="Repairing · %.1f / %d h"%[b.construction_progress/3600.0,site.hours]
	if b.construction_progress<duration(b): return true
	for token in b.stats.loan: _store(world,b.stats.yard,token,int(b.stats.loan[token]))
	b.stats.erase("loan")
	b.condition=1.0
	b.under_construction=false
	b.status="Repaired"
	for s in crew:
		s.working=false
		world.assign(s,"Idle")
	world.rebuild_navigation()
	world._replan_paths()
	DebugLog.write("INFO","module_restored",{"building":b.id,"kind":b.kind},world.elapsed)
	return true

static func tick(world) -> void:
	Rest.tick(world)
	for key in world.frontier.yards:
		var living:Array=world.frontier.yards[key].residents
		for i in range(living.size()-1,-1,-1):
			if world.get_settler(living[i])==null: living.remove_at(i)
	for s in world.settlers:
		if world.needs_enabled and (encamped(world,s) or (s.need_task in ["","sleep"] and home(world,s)!=null)): provision(world,s)
		if s.job not in JOBS or not s.need_task.is_empty() or s.combat.engaged or s.eating or not s.path.is_empty(): continue
		if s.position.distance_to(Definitions.tile_center(s.work_tile))>=1.2:
			world.command_move(s,s.work_tile,false)
			continue
		for key in SITES:
			if s.job==SEARCH:
				if not SITES[key].has("shed") or s.work_tile!=shed_door(key) or world.frontier.yards[key].found: continue
				world.frontier.yards[key].found=true
				for good in SITES[key].shed.goods: _store(world,key,good,SITES[key].shed.goods[good])
			elif s.work_tile==dock(key)+Vector2i.LEFT:
				s.carried_amount-=accept(world,key,Inventory.key(s.carried_good,s.carried_grade),s.carried_amount)
				if s.carried_amount==0: world._empty_hands(s)
		world.assign(s,"Idle")
		s.manual_wait=true
