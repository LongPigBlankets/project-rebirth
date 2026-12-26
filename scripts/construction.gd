extends RefCounted
## Paid sites with a two-person construction crew. Preview never mutates state.
const Catalogue=preload("res://scripts/data/catalog.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")

static func bill(kind:String) -> Array:
	return Catalogue.document("production").rules.module_bills.get(kind,[])

static func requirements(kind:String) -> Array:
	var left:=cost(kind)
	var result: Array=[]
	# A graded line replaces the corresponding quantity in the base bill.
	# If the chassis needs more, the remainder can be any grade.
	for line in bill(kind):
		if line.get("assignment",false): continue
		result.append(line)
		left[line.good]-=line.qty
	for good in left:
		if left[good]>0: result.append({"good":good,"qty":left[good],"min_grade":1})
	return result

static func equipment_grade(kind:String) -> int:
	for line in bill(kind):
		if line.get("assignment",false): return int(line.min_grade)
	return 0

static func installation_text(kind:String) -> String:
	var parts:=PackedStringArray()
	for item in bill(kind):
		if item.get("assignment",false):
			parts.append("Construction Equipment G%d+ on loan"%item.min_grade)
		else:
			var exact:bool=item.get("max_grade",0)==item.min_grade
			parts.append("%d × %s G%d%s"%[item.qty,Definitions.GOODS[item.good].name,item.min_grade,"" if exact else "+"])
	return ", ".join(parts)

static func duration(kind: String) -> float:
	return maxf(60,DataSchema.number(Definitions.BUILDING_TYPES.get(kind,{}).get("construction_hours"),48)*3600.0)

static func tick(world,b,delta: float) -> bool:
	if b.stats.has("yard"): return world.Restoration.work(world,b,delta)
	if not b.under_construction: return false
	if not b.enabled or b.hp<=0 or b.condition<=0:
		b.status="Construction paused · site disabled or damaged"; return true
	var builders: Array=world.workplace_candidates(b.id).filter(func(s): return s.workplace_id==b.id and s.job=="Work" and s.need_task.is_empty() and not s.eating and not s.combat.engaged and s.work_tile in b.work_tiles() and s.position.distance_to(Definitions.tile_center(s.work_tile))<1.2)
	if builders.size()<2:
		b.status="Construction needs 2 builders present · %d/2"%builders.size(); return true
	for s in builders:
		s.working=true; s.activity="Constructing "+b.display_name
	# Duration is elapsed active crew time, not the sum of both workers' hours.
	# A single starter crew shares its G1 kit. Other sites can be queued.
	if b.stats.get("starter_kit",false):
		for other in world.buildings:
			if other==b: break
			if other.under_construction and other.enabled and other.stats.get("starter_kit",false) and world.staff_counts(other).x>=2:
				b.status="Waiting for the starter construction kit"
				return true
	var crew_rate:=1.0
	for s in builders:
		world.Skills.record(world,s,"construction",delta)
		crew_rate=maxf(crew_rate,world.Skills.multiplier(s,"construction"))
	var command:float=world.Frontier.Station.regional_rate(world,b.tile)
	b.construction_progress=minf(duration(b.kind),b.construction_progress+delta*crew_rate*command)
	b.status="Constructing · %.1f / %.0f h · 2/2 builders"%[b.construction_progress/3600.0,duration(b.kind)/3600.0]
	if command>1.0: b.status+=" · Leadership +%d%%"%roundi(100*(command-1))
	if b.construction_progress>=duration(b.kind):
		if b.stats.has("equipment_loan"):
			var token:String=b.stats.equipment_loan
			Inventory.add(world.stock,Inventory.good(token),1,Inventory.grade(token))
			b.stats.erase("equipment_loan")
		b.stats.erase("starter_kit")
		b.under_construction=false; b.status="Construction complete"
		if b.kind in world.Skills.Manuals.SHOPS: world.Skills.Manuals.file_pending(world)
		for s in builders:
			s.working=false
			if Definitions.worker_slots(b.kind)==0: world.assign(s,"Idle")
		world.rebuild_navigation(); world._replan_paths()
		DebugLog.write("INFO","construction_completed",{"building":b.id,"kind":b.kind},world.elapsed)
	return true

static func cost(kind: String) -> Dictionary:
	var result: Dictionary={}
	for good in DataSchema.dictionary(Definitions.BUILDING_TYPES.get(kind,{}).get("construction_cost")):
		var amount:=maxi(0,int(DataSchema.number(Definitions.BUILDING_TYPES[kind].construction_cost[good])))
		if Definitions.GOODS.has(good) and amount>0: result[good]=amount
	for item in bill(kind):
		if not item.get("assignment",false):
			result[item.good]=maxi(int(result.get(item.good,0)),int(item.qty))
	return result
static func free_load(s) -> int:
	if s.job=="DeliverCart" or s.suspended_task.get("job")=="DeliverCart": return 0
	return maxi(0,s.carried_amount-s.incoming_units)

static func available(world) -> Dictionary:
	var inventory: Dictionary={}
	for token in world.stock: inventory[token]=floorf(maxf(0,DataSchema.number(world.stock[token])))
	for s in world.settlers:
		if s.carried_amount>0: world.Inventory.add(inventory,s.carried_good,free_load(s),s.carried_grade)
	return inventory
static func plan(world,kind: String) -> Dictionary:
	var pool:=available(world)
	var lines:=requirements(kind)
	var result:=Inventory.plan(pool,lines)
	if not result.ok: return result
	var grade:=equipment_grade(kind)
	if grade==0: return result
	Inventory.take(pool,result.items)
	var loan:=Inventory.plan(pool,[{"good":"construction_equipment","qty":1,"min_grade":grade}])
	if loan.ok:
		result.loan=loan.items.keys()[0]
	elif grade==1:
		result.starter=true
	else: return loan
	return result
## The same for any bill of materials (good -> quantity), such as a hall's (enclosures.gd).
static func plan_for(world,amounts: Dictionary) -> Dictionary:
	var entries: Array=[]
	for good in amounts: entries.append({"good":good,"qty":amounts[good],"min_grade":1})
	return world.Inventory.plan(available(world),entries)
static func description(kind: String) -> String:
	return describe(cost(kind))
static func describe(amounts: Dictionary) -> String:
	var parts:=PackedStringArray()
	for good in amounts: parts.append("%d %s"%[amounts[good],Definitions.GOODS[good].name])
	return " + ".join(parts) if not parts.is_empty() else "No materials"
static func shortage(world,kind: String) -> String:
	var selected:=plan(world,kind)
	if selected.ok: return ""
	var missing:String=selected.missing
	var good:=missing.get_slice(" ",0)
	var shortage_text:=shortage_for(world,cost(kind))
	if not shortage_text.is_empty(): return shortage_text
	return "Requires "+missing.replace(good,Definitions.GOODS[good].name)+" · "+installation_text(kind)
static func shortage_for(world,amounts: Dictionary) -> String:
	var inventory:=available(world); var missing:=PackedStringArray()
	for good in amounts:
		var amount: float=world.Inventory.quantity(inventory,good)
		if amount<amounts[good]: missing.append("%s %.0f/%d"%[Definitions.GOODS[good].name,amount,amounts[good]])
	return "Need construction materials: "+", ".join(missing)+" (Storage or carried loads)." if not missing.is_empty() else ""
static func pay(world,kind: String,site=null) -> bool:
	var selected:=plan(world,kind)
	if not selected.ok: return false
	if site!=null:
		for token in selected.items:
			if Inventory.good(token) in ["industrial_robots","agri_forestry_robots"]:
				site.stats.robot_grade=Inventory.grade(token)
		if selected.has("loan"):
			site.stats.equipment_loan=selected.loan
			selected.items[selected.loan]=selected.items.get(selected.loan,0)+1
		elif selected.get("starter",false): site.stats.starter_kit=true
	return withdraw(world,selected.items,selected.get("loan","") if site!=null else "")
static func pay_for(world,amounts: Dictionary) -> bool:
	var selected:=plan_for(world,amounts)
	if not selected.ok: return false
	return withdraw(world,selected.items)

static func withdraw(world,items:Dictionary,loan:String="") -> bool:
	for token in items:
		var left:=int(items[token]); var stored:=mini(left,int(maxf(0,DataSchema.number(world.stock.get(token)))))
		world.Inventory.take(world.stock,{token:stored}); left-=stored
		for s in world.settlers:
			if left<=0: break
			if world.Inventory.key(s.carried_good,s.carried_grade)!=token: continue
			var taken:=mini(left,free_load(s)); s.carried_amount-=taken; left-=taken
			if s.carried_amount==0: s.cheat_cargo=false
		if token!=loan: world.GoodsAccounting.record(world,world.Inventory.good(token),0,items[token],world.Inventory.grade(token))
	return true
## Returns a bill of materials to storage, as grade-1 goods (a hall taken down). Not
## recorded as production: research milestones count goods made, not goods returned.
static func refund(world,amounts: Dictionary) -> void:
	for good in amounts: world.Inventory.add(world.stock,good,int(amounts[good]),1)
