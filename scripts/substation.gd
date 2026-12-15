extends RefCounted
## The original valley is home territory. The southern extension is a second region.
const REGION:=Rect2i(-130,100,130,160)
const BILL:={"wire":150,"conductive_alloy":60,"steel_parts":50,"electrical_components":30,
	"printed_circuit_board":8,"transformer":2}
const ROLES:=["mechanical","metallurgy","survival"]
const HOURS:=24
const DURATION:=HOURS*3600
const REPAIR:="RepairSubstation"
const DELIVERY:="SupplySubstation"
const Inventory=preload("res://scripts/graded_inventory.gd")
const Skills=preload("res://scripts/skill_progression.gd")
const Streets=preload("res://scripts/street_plan.gd")

static func fresh() -> Dictionary:
	return {"x":-38,"delivered":{},"seconds":0.0,"claimed":false}

static func area(st:Dictionary) -> Rect2i:
	return Rect2i(st.x,118,10,5)

static func centre(st:Dictionary) -> Vector3:
	return Vector3(st.x*2+10,0,241)

static func dock(st:Dictionary) -> Vector2i:
	return Vector2i(st.x+8,124)

static func work_tile(st:Dictionary,index:int) -> Vector2i:
	return Vector2i(st.x+1+2*index,123)

static func ready(st:Dictionary) -> bool:
	for good in BILL:
		if st.delivered.get(good,0)<BILL[good]: return false
	return true

static func restore(data:Variant) -> Dictionary:
	var st:=fresh()
	var saved:=DataSchema.dictionary(data)
	st.x=clampi(int(DataSchema.number(saved.get("x"),-38)),-128,-28)
	var delivered:=DataSchema.dictionary(saved.get("delivered"))
	for good in BILL:
		st.delivered[good]=clampi(int(DataSchema.number(delivered.get(good))),0,BILL[good])
	if ready(st):
		st.seconds=clampf(DataSchema.number(saved.get("seconds")),0,DURATION)
		st.claimed=st.seconds>=DURATION and saved.get("claimed")==true
	return st

## Find a clear plot along the northern approach, including on pre-station saves.
static func site(world) -> void:
	var st:Dictionary=world.frontier.station
	for x in [-38]+range(-28,-129,-1):
		st.x=x
		var r:=area(st).grow(1)
		if world.water_tiles.keys().any(func(tile): return r.has_point(tile)): continue
		if Streets.overlaps(r) or world.Frontier.overlaps_ruin(r,world.frontier.omitted_houses): continue
		if world.resources.any(func(res): return res.quantity>0 and r.has_point(res.cell)): continue
		if world.buildings.any(func(b): return r.intersects(Rect2i(b.tile,b.footprint()))): continue
		if world.enclosures.any(func(h): return r.intersects(world.Enclosures.rect(h))): continue
		if world.settlers.any(func(s): return r.has_point(Definitions.world_tile(s.position))): continue
		if world.ground_goods.any(func(p): return r.has_point(p.cell)): continue
		if world.frontier.carts.any(func(c): return r.has_point(Definitions.world_tile(world.Carts.position(c)))): continue
		return
	push_error("No unoccupied substation site on the northern approach.")

static func placement_error(st:Dictionary,kind:String,r:Rect2i) -> String:
	if not REGION.intersects(r): return ""
	if r.intersects(area(st).grow(1)) or r.has_point(dock(st)): return "Keep the substation and delivery bay clear."
	if not st.claimed and kind not in ["tent","campfire"]:
		return "Repair the southwest substation and claim the neighbourhood first. Only tents and campfires are temporary."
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
	var space:int=world.Carts.capacity(cart)-world.Carts.count(cart)
	var useful:=false
	for token in cart.cargo:
		if int(cart.cargo[token])>0 and missing(st,Inventory.good(token))>0: useful=true
	if space>0 and not useful and world.buildings.any(func(b): return b.kind=="storage" and world.usable_building(b) and p.distance_to(Definitions.tile_center(b.entrance_tile()))<3.0):
		for good in BILL:
			var left:=missing(st,good)-int(Inventory.quantity(cart.cargo,good))
			var n:=mini(space,mini(left,int(Inventory.quantity(world.stock,good))))
			if n<=0: continue
			var plan:=Inventory.plan(world.stock,[{"good":good,"qty":n}])
			if not plan.ok: continue
			pickup.merge(plan.items)
			space-=n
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

static func claim(st:Dictionary) -> Dictionary:
	if st.claimed: return result(false,"The neighbourhood is already yours.")
	if st.seconds<DURATION or not ready(st): return result(false,"Finish substation repairs before claiming the neighbourhood.")
	st.claimed=true
	return result(true,"Southwest claimed. Permanent construction is now available.")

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
		s.activity="Waiting for crew" if ready(st) else "Waiting for substation supplies"
		for i in ROLES.size():
			if present(st,s,i): crew[i]=s
	if crew.size()!=ROLES.size() or not ready(st) or st.seconds>=DURATION: return
	st.seconds=minf(DURATION,st.seconds+seconds)
	for i in crew:
		var s=crew[i]
		s.working=true
		s.activity="Repairing substation"
		if st.seconds>=DURATION:
			world.assign(s,"Idle")
			s.manual_wait=true
			s.activity="Substation ready to claim"
