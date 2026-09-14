extends RefCounted
## Physical visits: exclusive latrines, patient care, and equipment collection.
const TASKS=["latrine","medical","equip"]
func cancel(world,s) -> void:
	var b=world.get_building(int(s.combat.service_building))
	if b!=null and int(b.stats.get("visitor",-1))==s.id: b.stats.visitor=-1
	s.combat.in_latrine=false; s.combat.visit_seconds=0; s.combat.service_building=-1
func finish(world,s) -> void:
	cancel(world,s)
	world.Needs.resume(world,s)
	world.Needs.leave_access(world,s)
func available(world,b) -> bool:
	var id:=int(b.stats.get("visitor",-1))
	return not world.settlers.any(func(s): return s.id==id and s.need_task in TASKS and int(s.combat.service_building)==b.id)
func visit(world,s,b,task: String) -> bool:
	if not world.usable_building(b) or not s.need_task.is_empty() or s.combat.engaged or s.inside_building>=0: return false
	if task!="equip" and not available(world,b): return false
	var target: Vector2i=world.Access.available(world,s,b.entry_tiles())
	if target==Vector2i(-1,-1): return false
	world.Needs.interrupt(world,s,task)
	s.combat.service_building=b.id; s.combat.visit_seconds=0
	s.need_target=target
	if task!="equip": b.stats.visitor=s.id
	world.command_move(s,target,false); s.activity="Going to "+b.display_name
	return true
func request_equipment(world,s,good: String,grade: int) -> bool:
	if good not in ["blunt_weapons","ranged_weapons","weapons","armour",""] or grade<1 or grade>3: return false
	if not good.is_empty() and world.Inventory.quantity(world.stock,good,grade,grade)<1: return false
	for b in world.buildings:
		if b.kind=="armoury" and visit(world,s,b,"equip"):
			s.combat.equipment_request={"good":good,"grade":grade}
			return true
	return false
func auto_visit(world,s) -> void:
	if not world.needs_enabled or not s.need_task.is_empty() or s.inside_building>=0 or s.combat.engaged or s.manual_wait or s.hold_seconds>0: return
	if s.combat.hp<100:
		for b in world.prioritized_buildings():
			if b.kind=="medical_station" and b.mode=="production" and world.combat.staff(world,b).any(func(medic): return medic.id!=s.id) and visit(world,s,b,"medical"): return
	if int(s.combat.last_latrine_day)>=world.day_index(): return
	for b in world.buildings:
		if b.kind=="latrine" and DataSchema.number(b.inventory_buffers.get("biowaste"))<1000 and visit(world,s,b,"latrine"): return
func service(world,s,delta: float) -> void:
	if s.need_task not in TASKS: return
	var b=world.get_building(int(s.combat.service_building))
	if not world.usable_building(b): finish(world,s); return
	if s.need_task=="latrine" and DataSchema.number(b.inventory_buffers.get("biowaste"))>=1000:
		finish(world,s); return
	if s.position.distance_to(Definitions.tile_center(s.need_target))>=1.5:
		if s.path.is_empty(): world.command_move(s,s.need_target,false)
		return
	s.path.clear(); s.eating=true
	match s.need_task:
		"latrine":
			s.combat.in_latrine=true; s.activity="Using latrine · 30 minutes"
			s.combat.visit_seconds+=delta
			if s.combat.visit_seconds<1800: return
			b.inventory_buffers.biowaste=DataSchema.number(b.inventory_buffers.get("biowaste"))+1
			world.GoodsAccounting.record(world,"biowaste",1,0)
			s.combat.last_latrine_day=world.day_index()
			finish(world,s)
		"medical":
			s.activity="Receiving medical care"
			var people: Array=world.combat.staff(world,b)
			if people.is_empty() or b.mode!="production": finish(world,s); return
			var total:=0.0; var lead:=0.0
			for medic in people:
				var rate: float=(30.0 if world.Skills.level(medic,"medical")>=1 else 10.0)*medic.working_speed
				total+=rate; lead=maxf(lead,rate)
			s.combat.hp=minf(100,float(s.combat.hp)+(lead+(total-lead)*0.25)*delta/3600.0*b.condition)
			if s.combat.hp>=100 or s.food_seconds<=0 or s.water_seconds<=0: finish(world,s)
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
func building_tick(world,b) -> bool:
	if b.kind not in ["medical_station","watchtower","latrine","armoury","trap","palisade","fortification"]: return false
	if not world.usable_building(b): b.status="Destroyed / unavailable"; return true
	match b.kind:
		"medical_station":
			var people: Array=world.combat.staff(world,b)
			b.status="Needs 1 worker present" if people.is_empty() else "Ready for patients" if available(world,b) else "Healing patient"
			var patient=null
			for person in world.settlers:
				if person.id==int(b.stats.get("visitor",-1)): patient=person; break
			if b.mode=="production" and patient!=null and patient.need_task=="medical" and patient.position.distance_to(Definitions.tile_center(patient.need_target))<1.5:
				for s in people: s.working=true; s.activity="Treating injured settler"; world.Skills.record(world,s,"medical",Definitions.TICK)
		"watchtower": pass # Combat system updates staff and attraction timer once/tick.
		"latrine": b.status="Full — cannot be used" if DataSchema.number(b.inventory_buffers.get("biowaste"))>=1000 else "Available · daily 30-minute visits" if available(world,b) else "Occupied · one visitor"
		"armoury": b.status="Equipment collection · no workers needed"
		"trap": b.status="Sprung — re-arm" if b.stats.get("sprung",false) else "Armed · 10 damage"
		_: b.status="Defensive barrier · %.0f HP"%b.hp
	return true
