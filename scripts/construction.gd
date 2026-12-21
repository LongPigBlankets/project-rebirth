extends RefCounted
## Paid sites with a two-person construction crew. Preview never mutates state.
static func duration(kind: String) -> float:
	return maxf(60,DataSchema.number(Definitions.BUILDING_TYPES.get(kind,{}).get("construction_hours"),48)*3600.0)

static func tick(world,b,delta: float) -> bool:
	if not b.under_construction: return false
	if not b.enabled or b.hp<=0 or b.condition<=0:
		b.status="Construction paused · site disabled or damaged"; return true
	var builders: Array=world.workplace_candidates(b.id).filter(func(s): return s.workplace_id==b.id and s.job=="Work" and s.need_task.is_empty() and not s.eating and not s.combat.engaged and s.work_tile in b.work_tiles() and s.position.distance_to(Definitions.tile_center(s.work_tile))<1.2)
	if builders.size()<2:
		b.status="Construction needs 2 builders present · %d/2"%builders.size(); return true
	for s in builders:
		s.working=true; s.activity="Constructing "+b.display_name
	# Duration is elapsed active crew time, not the sum of both workers' hours.
	b.construction_progress=minf(duration(b.kind),b.construction_progress+delta)
	b.status="Constructing · %.1f / %.0f h · 2/2 builders"%[b.construction_progress/3600.0,duration(b.kind)/3600.0]
	if b.construction_progress>=duration(b.kind):
		b.under_construction=false; b.status="Construction complete"
		for s in builders:
			s.working=false
			if b.worker_capacity()==0: world.assign(s,"Idle")
		world.rebuild_navigation(); world._replan_paths()
		DebugLog.write("INFO","construction_completed",{"building":b.id,"kind":b.kind},world.elapsed)
	return true

static func cost(kind: String) -> Dictionary:
	var result: Dictionary={}
	for good in DataSchema.dictionary(Definitions.BUILDING_TYPES.get(kind,{}).get("construction_cost")):
		var amount:=maxi(0,int(DataSchema.number(Definitions.BUILDING_TYPES[kind].construction_cost[good])))
		if Definitions.GOODS.has(good) and amount>0: result[good]=amount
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
	return plan_for(world,cost(kind))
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
	return shortage_for(world,cost(kind))
static func shortage_for(world,amounts: Dictionary) -> String:
	var inventory:=available(world); var missing:=PackedStringArray()
	for good in amounts:
		var amount: float=world.Inventory.quantity(inventory,good)
		if amount<amounts[good]: missing.append("%s %.0f/%d"%[Definitions.GOODS[good].name,amount,amounts[good]])
	return "Need construction materials: "+", ".join(missing)+" (Storage or carried loads)." if not missing.is_empty() else ""
static func pay(world,kind: String) -> bool:
	return pay_for(world,cost(kind))
static func pay_for(world,amounts: Dictionary) -> bool:
	var selected:=plan_for(world,amounts)
	if not selected.ok: return false
	for token in selected.items:
		var left:=int(selected.items[token]); var stored:=mini(left,int(maxf(0,DataSchema.number(world.stock.get(token)))))
		world.Inventory.take(world.stock,{token:stored}); left-=stored
		for s in world.settlers:
			if left<=0: break
			if world.Inventory.key(s.carried_good,s.carried_grade)!=token: continue
			var taken:=mini(left,free_load(s)); s.carried_amount-=taken; left-=taken
			if s.carried_amount==0: s.cheat_cargo=false
		world.GoodsAccounting.record(world,world.Inventory.good(token),0,selected.items[token],world.Inventory.grade(token))
	return true
## Returns a bill of materials to storage, as grade-1 goods (a hall taken down). Not
## recorded as production: research milestones count goods made, not goods returned.
static func refund(world,amounts: Dictionary) -> void:
	for good in amounts: world.Inventory.add(world.stock,good,int(amounts[good]),1)
