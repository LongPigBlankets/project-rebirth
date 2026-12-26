extends RefCounted
## Physical visits: shared sanitation, patient care, and equipment collection.
const TASKS=["latrine","medical","equip"]
# Travellers already own a slot. Derive reservations from the saved task so removed
# settlers and interrupted visits never leave stale IDs on a building.
static func reserved(world,b) -> int:
	var used := 0
	for person in world.settlers:
		if person.need_task=="latrine" and int(person.combat.service_building)==b.id:
			used += 1
	return used

## Patients on their way to this clinic or in one of its beds.
static func patients(world,b) -> Array:
	return world.settlers.filter(func(s): return s.need_task=="medical" and int(s.combat.service_building)==b.id)

static func cared_today(world,s) -> bool:
	return int(s.combat.last_care_day)>=world.day_index()

static func treated_today(world,b) -> int:
	return int(b.stats.get("care_count",0)) if int(b.stats.get("care_day",-1))==world.day_index() else 0

## Why this clinic can't take one more patient now, or "" if it can. A visit
## uses one Medicine, which covers that settler until midnight.
static func care_block(world,b,s=null) -> String:
	var here:=patients(world,b)
	if here.size()>=Definitions.care_beds(b.kind): return "All beds taken"
	if s!=null and cared_today(world,s): return ""
	var unpaid:=func(p): return not p.combat.in_latrine and not cared_today(world,p)
	var limit:=Definitions.care_limit(b.kind)
	if treated_today(world,b)+here.filter(unpaid).size()>=limit: return "Daily limit of %d reached"%limit
	var promised:int=world.settlers.filter(func(p): return p.need_task=="medical" and unpaid.call(p)).size()
	if world.Inventory.quantity(world.stock,"medicine")<promised+1: return "Needs Medicine in Storage"
	return ""

## Spend the Medicine on arrival. Returning the same day costs nothing.
static func admit(world,b,s) -> bool:
	if s.combat.in_latrine or cared_today(world,s): return true
	var limit:=Definitions.care_limit(b.kind)
	if treated_today(world,b)>=limit or world.Inventory.quantity(world.stock,"medicine")<1: return false
	world.stock.medicine-=1
	world.GoodsAccounting.record(world,"medicine",0,1)
	b.stats.care_count=treated_today(world,b)+1
	b.stats.care_day=world.day_index()
	s.combat.last_care_day=world.day_index()
	return true

static func waste_space(b) -> int:
	return int(Definitions.BUILDING_TYPES[b.kind].storage_capacity) - int(b.inventory_buffers.get("biowaste",0))

func cancel(world,s) -> void:
	s.changed_data()
	if s.combat.in_latrine and s.inside_building>=0:
		if not world.Access.exit_tent(world,s,true): s.inside_building=-1
	s.combat.in_latrine=false; s.combat.visit_seconds=0; s.combat.service_building=-1
func finish(world,s) -> void:
	var b=world.get_building(int(s.combat.service_building))
	var doors:Array=[] if b==null else b.entry_tiles()
	cancel(world,s)
	world.Needs.resume(world,s)
	world.Needs.leave_access(world,s,doors)
func available(world,b) -> bool:
	var slots := Definitions.visitor_slots(b.kind)
	if slots>0:
		return reserved(world,b) < mini(slots,waste_space(b))
	return patients(world,b).size()<Definitions.care_beds(b.kind)
func visit(world,s,b,task: String) -> bool:
	s.changed_data()
	if not world.usable_building(b) or not s.need_task.is_empty() or s.combat.engaged or s.inside_building>=0: return false
	if task=="latrine" and (Definitions.visitor_slots(b.kind)==0 or int(s.combat.last_latrine_day)>=world.day_index()): return false
	if task=="latrine" and not available(world,b): return false
	if task=="medical" and not care_block(world,b,s).is_empty(): return false
	var entrances: Array[Vector2i] = b.entry_tiles()
	if task=="latrine" and entrances.size()>1:
		var queues := {}
		for other in world.settlers:
			if other.need_task=="latrine" and int(other.combat.service_building)==b.id and not other.combat.in_latrine:
				queues[other.need_target]=int(queues.get(other.need_target,0))+1
		entrances.sort_custom(func(a,c): return int(queues.get(a,0))<int(queues.get(c,0)))
	var target: Vector2i=world.Access.available(world,s,entrances)
	if target==Vector2i(-1,-1): return false
	world.Needs.interrupt(world,s,task)
	s.combat.service_building=b.id; s.combat.visit_seconds=0
	s.need_target=target
	world.command_move(s,target,false); s.activity="Going to "+b.display_name
	return true
func request_equipment(world,s,good: String,grade: int) -> bool:
	if not good.is_empty() and grade not in world.Combat.equipment_grades(good): return false
	if not good.is_empty() and world.Inventory.quantity(world.stock,good,grade,grade)<1: return false
	for b in world.buildings:
		if Definitions.ARMOURY_HEIGHTS.has(b.kind) and visit(world,s,b,"equip"):
			s.combat.equipment_request={"good":good,"grade":grade}
			return true
	return false
func auto_visit(world,s) -> void:
	if not world.needs_enabled or not s.need_task.is_empty() or s.inside_building>=0 or s.combat.engaged or s.manual_wait or s.hold_seconds>0: return
	if s.combat.hp<100:
		for b in world.prioritized_buildings():
			if b.kind in Definitions.MEDICAL_STATIONS and b.mode=="production" and world.combat.staff(world,b).any(func(medic): return medic.id!=s.id) and visit(world,s,b,"medical"): return
	if int(s.combat.last_latrine_day)>=world.day_index(): return
	var options: Array=world._lookup.sanitation if world._lookup.sites_ready else world.buildings
	for b in options:
		if Definitions.visitor_slots(b.kind)>0 and visit(world,s,b,"latrine"): return
func service(world,s,delta: float) -> void:
	s.changed_data()
	if s.need_task not in TASKS: return
	var b=world.get_building(int(s.combat.service_building))
	if not world.usable_building(b): finish(world,s); return
	if s.need_task=="latrine" and (Definitions.visitor_slots(b.kind)==0 or waste_space(b)<=0):
		finish(world,s); return
	if not s.combat.in_latrine and s.position.distance_to(Definitions.tile_center(s.need_target))>=1.5:
		if s.path.is_empty(): world.command_move(s,s.need_target,false)
		return
	s.clear_path(); s.eating=true
	match s.need_task:
		"latrine":
			# Once inside, the visitor no longer blocks the approach tile.
			s.inside_building=b.id
			s.combat.in_latrine=true
			s.activity="Using "+b.display_name+" · 30 minutes"
			s.combat.visit_seconds+=delta
			if s.combat.visit_seconds<1800: return
			if not world.Access.exit_tent(world,s,true):
				s.activity="Waiting for a clear exit"
				return
			b.inventory_buffers.biowaste=DataSchema.number(b.inventory_buffers.get("biowaste"))+1
			world.GoodsAccounting.record(world,"biowaste",1,0)
			s.combat.last_latrine_day=world.day_index()
			finish(world,s)
		"medical":
			var people: Array=world.combat.staff(world,b)
			if people.is_empty() or b.mode!="production" or not admit(world,b,s): finish(world,s); return
			# Patients lie inside, so the door stays clear for the next one.
			s.activity="Receiving medical care"
			s.inside_building=b.id
			s.combat.in_latrine=true
			var total:=0.0; var lead:=0.0
			for medic in people:
				var rate: float=(30.0 if world.Skills.level(medic,"medical")>=1 else 10.0)*medic.working_speed
				total+=rate; lead=maxf(lead,rate)
			s.combat.hp=minf(100,float(s.combat.hp)+(lead+(total-lead)*0.25)*delta/3600.0*b.condition)
			if s.combat.hp<100 and s.food_seconds>0 and s.water_seconds>0: return
			if not world.Access.exit_tent(world,s,true):
				s.activity="Waiting for a clear exit"
				return
			finish(world,s)
		"equip":
			var request: Dictionary=s.combat.equipment_request
			var good: String=request.get("good",""); var grade:=int(request.get("grade",1))
			if good.is_empty():
				if not s.combat.weapon.is_empty(): world.Inventory.add(world.stock,s.combat.weapon,1,int(s.combat.weapon_grade))
				if s.combat.armour_grade>0: world.Inventory.add(world.stock,"armour",1,int(s.combat.armour_grade))
				s.combat.weapon=""; s.combat.armour_grade=0
			elif world.Inventory.quantity(world.stock,good,grade,grade)>=1:
				world.Inventory.take(world.stock,{world.Inventory.key(good,grade):1})
				if good=="armour":
					if s.combat.armour_grade>0: world.Inventory.add(world.stock,"armour",1,int(s.combat.armour_grade))
					s.combat.armour_grade=grade
				else:
					if not s.combat.weapon.is_empty(): world.Inventory.add(world.stock,s.combat.weapon,1,int(s.combat.weapon_grade))
					s.combat.weapon=good; s.combat.weapon_grade=grade
			else: DebugLog.write("WARN","equipment_unavailable",{"settler":s.id,"good":good},world.elapsed)
			s.combat.equipment_request={}; finish(world,s)
static func handles(kind:String) -> bool:
	return Definitions.visitor_slots(kind)!=0 or kind in Definitions.MEDICAL_STATIONS or kind in Definitions.WATCHTOWERS or Definitions.ARMOURY_HEIGHTS.has(kind) or Definitions.is_field_defence(kind)

## Medics gain practice from patients, whatever else the clinic is making.
func care(world,b) -> int:
	if b.mode!="production": return 0
	var inside:int=patients(world,b).filter(func(s): return s.combat.in_latrine).size()
	if inside>0:
		for s in world.combat.staff(world,b): s.working=true; s.activity="Treating injured settlers"; world.Skills.record(world,s,"medical",Definitions.TICK)
	return inside

static func care_status(world,b,inside:int) -> String:
	if inside>0: return "Healing %d patient%s"%[inside,"" if inside==1 else "s"]
	var block:=care_block(world,b)
	return "Ready for patients" if block.is_empty() else block

func building_tick(world,b) -> bool:
	if not handles(b.kind): return false
	if not world.usable_building(b): b.status="Destroyed / unavailable"; return true
	match b.kind:
		"medical_station", "medical_station_g2", "medical_station_g3":
			var people: Array=world.combat.staff(world,b)
			var inside:=care(world,b)
			b.status="Needs 1 worker present" if people.is_empty() else care_status(world,b,inside)
		_ when b.kind in Definitions.WATCHTOWERS: pass # Combat system updates staff and attraction timer once/tick.
		"latrine", "public_toilets", "public_toilets_g3":
			var slots := Definitions.visitor_slots(b.kind)
			var used := reserved(world,b)
			var state := "Available"
			if waste_space(b)<=0: state="Waste storage full"
			elif used>=slots: state="All slots reserved"
			elif used>=waste_space(b): state="Waste capacity reserved"
			b.status="%s · %d/%d slots reserved" % [state,used,slots]
		"armoury", "armoury_g2", "armoury_g3", "armoury_g4": b.status="Equipment collection · no workers needed"
		"trap","trap_g2": b.status="Sprung — re-arm" if b.stats.get("sprung",false) else "Armed · 10 damage"
		_: b.status="Defensive barrier · %.0f HP"%b.hp
	return true
