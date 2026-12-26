extends RefCounted
## The original valley is home territory. The southern extension is a second region.
# Region IDs are stable array indices. Append new regions after the existing ones.
const REGIONS:=["Valley","Southwest"]
const REGION_ID:=1
const REGION:=Rect2i(-130,100,130,160)
const BILL:={"wire":150,"conductive_alloy":60,"steel":50,"electrical_components":30,
	"printed_circuit_board":8,"transformer":2}
const ROLES:=["mechanical","metallurgy","survival"]
const HOURS:=24
const DURATION:=HOURS*3600
const REPAIR:="RepairSubstation"
const DELIVERY:="SupplySubstation"
const Inventory=preload("res://scripts/graded_inventory.gd")
const Skills=preload("res://scripts/skill_progression.gd")
const Streets=preload("res://scripts/street_plan.gd")

const YARD:=Vector2i(22,14)
const APPROACH:=109
const HOME_X:=-39
# This wreck follows the saved station plot, outside the fixed ruin ID range.
const LORRY_ID:=-2
const SALVAGE:=preload("res://scripts/neighbourhood.gd").SALVAGE.lorry
const Factory=preload("res://scripts/factory_salvage.gd")

static func fresh() -> Dictionary:
	return {"lieutenant":-1,"x":HOME_X,"large":true,"delivered":{},"seconds":0.0,"repair_started":false,"modifiers":{},
		"lorry":{"stock":{"vehicle":SALVAGE.duplicate()},"surveyed":[],"dismantled":[]}}

static func region_label(id:int) -> String:
	return "Region %d · %s"%[id,REGIONS[id]]

static func claim_label(id:int=REGION_ID) -> String:
	return "Region %d claimed"%id

static func claimed(st:Dictionary,id:int=REGION_ID) -> bool:
	return id==0 or st.modifiers.has(claim_label(id))

static func appoint(world,id:int) -> Dictionary:
	var st:Dictionary=world.frontier.station
	if not claimed(st): return result(false,"Claim the Southwest first.")
	if id==-1:
		st.lieutenant=-1
		return result(true,"Lieutenant relieved.")
	var candidate=world.get_settler(id)
	if candidate==null or Skills.command_rate(candidate)<=1:
		return result(false,"Choose a living settler with Leadership L1 or higher.")
	st.lieutenant=id
	return result(true,"%s appointed lieutenant of the Southwest."%candidate.display_name)

static func regional_rate(world,tile:Vector2i) -> float:
	if not REGION.has_point(tile): return 1.0
	var st:Dictionary=world.frontier.station
	if st.lieutenant<0 or not claimed(st): return 1.0
	return Skills.command_rate(world.get_settler(st.lieutenant))

static func held_count(st:Dictionary) -> int:
	var held:=0
	for id in REGIONS.size():
		if claimed(st,id): held+=1
	return held

static func region_summary(st:Dictionary) -> String:
	var labels:=PackedStringArray()
	for id in REGIONS.size():
		labels.append(region_label(id)+(" · Held" if claimed(st,id) else " · Unclaimed"))
	return "\n".join(labels)

# A Survival settler clears the loose rubble while surveying the crash.
# The lorry itself leaves only when the final load is taken.
static func rubble_cleared(st:Dictionary) -> bool:
	return "vehicle" in st.lorry.surveyed

static func cleared(st:Dictionary) -> bool:
	return rubble_cleared(st) and Factory.total(st.lorry.stock)==0

static func lorry_site(st:Dictionary) -> Dictionary:
	# The tail faces the pavement. Collectors stand beside the vehicle,
	# leaving the separate delivery apron and the crew aisle accessible.
	var yard:=area(st)
	var access:=Vector2i(8 if st.large else 3,yard.size.y)
	return {"id":LORRY_ID,"station_lorry":true,"wreck":"lorry","name":"Clear debris · Crashed lorry",
		"title":"substation lorry","area":yard,"doors":{"vehicle":access},
		"dock":yard.position+access+Vector2i.DOWN,"titles":{"vehicle":"Vehicle"},
		"stock":{"vehicle":SALVAGE},"inventory":"stock","surveys":"surveyed"}

static func area(st:Dictionary) -> Rect2i:
	if not st.large: return Rect2i(st.x,118,10,5)
	return Rect2i(Vector2i(st.x,APPROACH),YARD)

static func centre(st:Dictionary) -> Vector3:
	var r:=area(st)
	var mid:=Vector2(r.position)+Vector2(r.size)*.5
	return Vector3(mid.x,0,mid.y)*Definitions.TILE_SIZE

static func dock(st:Dictionary) -> Vector2i:
	if not st.large: return Vector2i(st.x+8,124)
	return area(st).position+Vector2i(17,11)

static func work_tile(st:Dictionary,index:int) -> Vector2i:
	if not st.large: return Vector2i(st.x+1+2*index,123)
	return area(st).position+Vector2i(9+2*index,10)

static func reserve(nav,st:Dictionary) -> void:
	var r:=area(st)
	nav.fill_solid_region(r,true)
	if not st.large: return
	# The switch cabinets face the crew aisle. The delivery stacks separate
	# it from the apron so trucks always enter via the wide gate.
	nav.fill_solid_region(Rect2i(r.position+Vector2i(8,10),Vector2i(6,3)),false)
	nav.set_point_solid(r.position+Vector2i(9,13),false)
	nav.fill_solid_region(Rect2i(r.position+Vector2i(16,10),Vector2i(4,3)),false)
	nav.fill_solid_region(Rect2i(r.position+Vector2i(16,13),Vector2i(3,1)),false)

static func ready(st:Dictionary) -> bool:
	for good in BILL:
		if st.delivered.get(good,0)<BILL[good]: return false
	return true

static func restore(data:Variant) -> Dictionary:
	var st:=fresh()
	var saved:=DataSchema.dictionary(data)
	st.large=saved.get("large",true)==true
	var x:=int(DataSchema.number(saved.get("x"),HOME_X))
	st.x=clampi(x,-40,-38) if st.large and saved.has("large") else clampi(x,-128,-28)
	var delivered:=DataSchema.dictionary(saved.get("delivered"))
	for good in BILL:
		st.delivered[good]=clampi(int(DataSchema.number(delivered.get(good))),0,BILL[good])
	var lorry:=DataSchema.dictionary(saved.get("lorry"))
	var contents:=DataSchema.dictionary(DataSchema.dictionary(lorry.get("stock")).get("vehicle"))
	# Older saves with repairs already underway have already passed this step.
	var legacy_clear:=not saved.has("lorry") and ready(st) and DataSchema.number(saved.get("seconds"))>0
	if "vehicle" in DataSchema.array(lorry.get("dismantled")): st.lorry.dismantled.append("vehicle")
	st.lorry.stock.vehicle=Factory.restore_section(SALVAGE,contents,not st.lorry.dismantled.is_empty())
	if legacy_clear:
		for good in st.lorry.stock.vehicle: st.lorry.stock.vehicle[good]=0
	if "vehicle" in DataSchema.array(lorry.get("surveyed")) or Factory.total(st.lorry.stock)==0:
		st.lorry.surveyed.append("vehicle")
	# Rebuild the empty modifier from verified progress, including old saves
	# which finished repairs but had not yet pressed the manual claim button.
	if cleared(st):
		st.repair_started=saved.get("repair_started",DataSchema.number(saved.get("seconds"))>0)==true
		if ready(st) and st.repair_started:
			st.seconds=clampf(DataSchema.number(saved.get("seconds")),0,DURATION)
			if st.seconds>=DURATION:
				st.modifiers[claim_label()]={}
				st.lieutenant=int(DataSchema.number(saved.get("lieutenant"),-1))
	return st

## Prefer the plot facing the approach road. Move idle trees to the belt
## behind it only once every other occupancy check has passed.
static func site(world) -> void:
	var st:Dictionary=world.frontier.station
	var old_x:int=st.x
	for large in [true,false]:
		st.large=large
		var candidates:=[HOME_X,-38,-40] if large else [old_x]+range(-28,-129,-1)
		for x in candidates:
			st.x=x
			var r:=area(st).grow(1)
			if world.water_tiles.keys().any(func(tile): return r.has_point(tile)): continue
			if Streets.overlaps(r) or world.Frontier.overlaps_ruin(r,world.frontier.omitted_houses): continue
			if world.buildings.any(func(b): return r.intersects(Rect2i(b.tile,b.footprint()))): continue
			if world.enclosures.any(func(h): return r.intersects(world.Enclosures.rect(h))): continue
			if world.settlers.any(func(s): return area(st).has_point(Definitions.world_tile(s.position))): continue
			if world.ground_goods.any(func(p): return r.has_point(p.cell)): continue
			if world.caches.any(func(c): return area(st).has_point(DataSchema.vector2i_value(c.location))): continue
			if world.frontier.carts.any(func(c): return area(st).has_point(Definitions.world_tile(world.Carts.position(c)))): continue
			if not world.Frontier.Factory.clear_trees(world,r,Rect2i(-40,100,23,8)): continue
			return
	push_error("No unoccupied substation site on the northern approach.")

## A previous save can have a crew at the old fence and a truck en route.
## Keep its compact plot if the surrounding land has already been built on.
static func migrate(world,saved:Dictionary) -> void:
	if saved.has("large"): return
	var st:Dictionary=world.frontier.station
	var previous:=st.duplicate()
	previous.large=false
	site(world)
	if saved.is_empty(): return
	for s in world.settlers:
		var job:String=s.suspended_task.get("job",s.job)
		if job==REPAIR:
			for i in ROLES.size():
				if s.work_tile==work_tile(previous,i):
					s.work_tile=work_tile(st,i)
					break
		elif job==DELIVERY: s.work_tile=dock(st)+Vector2i.UP
		else: continue
		if s.job==job: s.clear_path()
		else:
			s.changed_data()
			s.suspended_task.erase("destination")
	for cart in world.frontier.carts:
		if cart.mode!="substation": continue
		var tile:=dock(st)
		cart.site=[tile.x,tile.y]
		for s in world.settlers:
			if s.id==cart.driver and s.driving and s.need_task.is_empty(): s.clear_path()

static func placement_error(st:Dictionary,kind:String,r:Rect2i) -> String:
	if not REGION.intersects(r): return ""
	if r.intersects(area(st).grow(1)) or r.has_point(dock(st)): return "Keep the substation and delivery bay clear."
	if not claimed(st) and kind not in ["tent","campfire"]:
		return "Repair the southwest substation to claim the neighbourhood. Only tents and campfires are temporary."
	return ""

static func missing(st:Dictionary,good:String) -> int:
	return int(BILL.get(good,0))-int(st.delivered.get(good,0))

static func accept(world,token:String,amount:int) -> int:
	var st:Dictionary=world.frontier.station
	var good:=Inventory.good(token)
	var used:=mini(amount,missing(st,good))
	if used<=0: return 0
	st.delivered[good]=int(st.delivered.get(good,0))+used
	world.GoodsAccounting.record(world,good,0,used,Inventory.grade(token))
	return used

static func transfer(world,cart:Dictionary) -> int:
	if cart.is_empty() or cart.get("broken",false) or world.Carts.position(cart).distance_to(Definitions.tile_center(dock(world.frontier.station)))>1.5: return 0
	var moved:=0
	for token in cart.cargo.keys():
		var used:=accept(world,token,int(cart.cargo[token]))
		if used==0: continue
		moved+=used
		cart.cargo[token]-=used
		if cart.cargo[token]==0: cart.cargo.erase(token)
	return moved

static func result(ok:bool,message:String) -> Dictionary:
	return {"ok":ok,"id":-1,"message":message}

static func dispatch(world,cart:Dictionary) -> Dictionary:
	var st:Dictionary=world.frontier.station
	if cart.is_empty() or cart.get("broken",false) or int(cart.driver)<0:
		return result(false,"Choose a working vehicle with a driver.")
	if ready(st): return result(false,"All materials are on site.")
	var bay:=dock(st)
	var pickup:={}
	# Storage can supply a parked vehicle. Never debit remote stock.
	var p:Vector3=world.Carts.position(cart)
	var space:float=world.Carts.capacity(cart)-world.Carts.weight(cart)
	var useful:=false
	for token in cart.cargo:
		if int(cart.cargo[token])>0 and missing(st,Inventory.good(token))>0: useful=true
	if space>0 and not useful and world.buildings.any(func(b): return Definitions.general_store(b.kind) and world.usable_building(b) and p.distance_to(Definitions.tile_center(b.entrance_tile()))<3.0):
		for good in BILL:
			if not world.Carts.compatible(cart,good): continue
			var left:=missing(st,good)-int(Inventory.quantity(cart.cargo,good))
			var room:=mini(world.Carts.room_for(cart,good),Definitions.units_that_fit(good,space))
			var n:=mini(room,mini(left,int(Inventory.quantity(world.stock,good))))
			if n<=0: continue
			var plan:=Inventory.plan(world.stock,[{"good":good,"qty":n}])
			if not plan.ok: continue
			pickup.merge(plan.items)
			space-=n*Definitions.unit_weight(good)
			if world.Carts.single_good(cart): break
	if not useful and world.Carts.single_good(cart) and world.Carts.count(cart)>0:
		return result(false,world.Carts.UNLOAD_FIRST)
	if not useful and pickup.is_empty(): return result(false,"Load required parts at a salvage site or park at stocked Storage.")
	if not world.Carts.order(world,cart,bay,true): return result(false,"No route to the substation bay.")
	for token in pickup:
		var amount:int=world.Carts.load_cargo(cart,token,int(pickup[token]))
		Inventory.take(world.stock,{token:amount})
	cart.mode="substation"
	return result(true,"Delivering to the southwest substation.")

static func assigned(st:Dictionary,person,index:int) -> bool:
	return person.work_tile==work_tile(st,index) and (person.job==REPAIR or (person.job=="Needs" and person.suspended_task.get("job")==REPAIR))

static func present(st:Dictionary,person,index:int) -> bool:
	return assigned(st,person,index) and person.job==REPAIR and person.need_task.is_empty() and not person.eating and not person.combat.engaged and person.path.is_empty() and person.position.distance_to(Definitions.tile_center(person.work_tile))<1.2 and Skills.level(person,ROLES[index])>=1

static func send(world,s,index:int) -> Dictionary:
	var st:Dictionary=world.frontier.station
	if s==null or s.cart_id>=0 or not s.need_task.is_empty() or s.combat.engaged:
		return result(false,"Choose an available settler.")
	var tile:=dock(st)+Vector2i.UP
	if index==-1:
		if s.carried_amount<=0 or missing(st,s.carried_good)<=0: return result(false,"Carry a required material first.")
	else:
		if index<0 or index>=ROLES.size() or Skills.level(s,ROLES[index])<1:
			return result(false,"Choose a settler with the required skill.")
		if st.seconds>=DURATION: return result(false,"Repairs are complete.")
		if not cleared(st): return result(false,"Clear the debris and salvage the lorry first.")
		if not st.repair_started: return result(false,"Select Repair substation before assigning the crew.")
		if world.settlers.any(func(p): return assigned(st,p,index) or (p.id==s.id and p.job==REPAIR)):
			return result(false,"This role or worker is already assigned.")
		tile=work_tile(st,index)
	if not world.walkable(tile) or world.navigation.get_id_path(Definitions.world_tile(s.position),tile).is_empty():
		return result(false,"No route to the substation.")
	if not world.assign(s,DELIVERY if index==-1 else REPAIR): return result(false,"Worker unavailable.")
	if not world.command_move(s,tile,false):
		world.assign(s,"Idle")
		return result(false,"No route to the substation.")
	s.work_tile=tile
	return result(true,s.display_name+" is heading to the substation.")

static func start_repair(st:Dictionary) -> Dictionary:
	if not cleared(st): return result(false,"Clear the debris and salvage the lorry first.")
	if st.repair_started: return result(false,"Repairs already ordered.")
	st.repair_started=true
	return result(true,"Repair order placed. Bring the listed parts and assign all three specialists.")

static func tick(world,seconds:float) -> void:
	var st:Dictionary=world.frontier.station
	var crew:={}
	for s in world.settlers:
		if s.job not in [REPAIR,DELIVERY] or not s.need_task.is_empty() or s.combat.engaged or s.eating: continue
		if not s.path.is_empty(): continue
		if s.position.distance_to(Definitions.tile_center(s.work_tile))>=1.2:
			world.command_move(s,s.work_tile,false)
			continue
		if s.job==DELIVERY:
			if s.work_tile==dock(st)+Vector2i.UP:
				s.carried_amount-=accept(world,Inventory.key(s.carried_good,s.carried_grade),s.carried_amount)
				if s.carried_amount==0: world._empty_hands(s)
			world.assign(s,"Idle")
			s.manual_wait=true
			continue
		if not cleared(st) or not st.repair_started:
			s.activity="Waiting for clearance" if not cleared(st) else "Waiting for repair order"
			continue
		s.activity="Waiting for crew" if ready(st) else "Waiting for substation supplies"
		for i in ROLES.size():
			if present(st,s,i): crew[i]=s
	if crew.size()!=ROLES.size() or not ready(st) or st.seconds>=DURATION: return
	st.seconds=minf(DURATION,st.seconds+seconds)
	if st.seconds>=DURATION:
		st.modifiers[claim_label()]={}
	for i in crew:
		var s=crew[i]
		s.working=true
		s.activity="Repairing substation"
		if st.seconds>=DURATION:
			world.assign(s,"Idle")
			s.manual_wait=true
			s.activity=claim_label()
