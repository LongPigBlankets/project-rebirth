extends RefCounted
## Sparse rolling event ledger. Transfers/equipment are not production or use.
static func record(world, good: String, produced: float, consumed: float, grade: int = 1) -> void:
	if not Definitions.GOODS.has(good): return
	if not is_finite(produced) or not is_finite(consumed): return
	produced=maxf(0,produced)
	consumed=maxf(0,consumed)
	if produced+consumed<=0: return
	prune(world)
	var key: String=good+":"+str(maxi(1,grade))
	var totals: Array=world.goods_totals.get(key,[0.0,0.0])
	totals[0]+=produced
	totals[1]+=consumed
	world.goods_totals[key]=totals
	# Coalesce simultaneous workers without rounding event times across the cutoff.
	for i in range(world.goods_history.size()-1,-1,-1):
		var event: Array=world.goods_history[i]
		if event[0]!=world.elapsed: break
		if event[1]==key:
			event[2]+=produced
			event[3]+=consumed
			return
	world.goods_history.append([world.elapsed,key,produced,consumed])

static func prune(world) -> void:
	while not world.goods_history.is_empty() and world.goods_history[0][0]<=world.elapsed-Definitions.DAY_SECONDS:
		var event: Array=world.goods_history.pop_front()
		var totals: Array=world.goods_totals.get(event[1],[0.0,0.0])
		totals[0]=maxf(0,totals[0]-event[2])
		totals[1]=maxf(0,totals[1]-event[3])
		world.goods_totals[event[1]]=totals

static func restore(world, value: Variant) -> void:
	world.goods_history.clear()
	world.goods_totals.clear()
	var now: float=world.elapsed
	var valid: Array=[]
	for entry in DataSchema.array(value):
		if not entry is Array or entry.size()!=4: continue
		var time: float=DataSchema.number(entry[0],-1)
		var key: PackedStringArray=str(entry[1]).split(":")
		if key.size()!=2 or time<0 or time<=now-Definitions.DAY_SECONDS or time>now: continue
		valid.append([time,key,DataSchema.number(entry[2]),DataSchema.number(entry[3])])
	valid.sort_custom(func(a,b): return a[0]<b[0])
	for entry in valid:
		world.elapsed=entry[0]
		record(world,entry[1][0],entry[2],entry[3],int(entry[1][1]))
	world.elapsed=now

static func add_quantity(report: Dictionary, good: String, amount: float, location: String, grade: int = 1) -> void:
	if not report.has(good) or not is_finite(amount) or amount<=0: return
	var row: Dictionary=report[good]
	var key:=str(maxi(1,grade))
	if not row.grades.has(key): row.grades[key]={"quantity":0.0,"produced":0.0,"consumed":0.0}
	row.quantity+=amount
	row.grades[key].quantity+=amount
	row.locations[location]=DataSchema.number(row.locations.get(location))+amount

static func report(world) -> Dictionary:
	var result: Dictionary={}
	for good in Definitions.GOODS:
		result[good]={"quantity":0.0,"produced":0.0,"consumed":0.0,"locations":{},"grades":{"1":{"quantity":0.0,"produced":0.0,"consumed":0.0}}}
	for grade in Definitions.GOOD_GRADES:
		if not grade is Dictionary or not result.has(grade.get("good_id","")): continue
		result[grade.good_id].grades[str(maxi(1,int(DataSchema.number(grade.get("level"),1))))]={"quantity":0.0,"produced":0.0,"consumed":0.0}
	for token in world.stock: add_quantity(result,world.Inventory.good(token),DataSchema.number(world.stock[token]),"Storage / supplies",world.Inventory.grade(token))
	for pile in world.ground_goods: add_quantity(result,str(pile.good),DataSchema.number(pile.quantity),"Loose on ground",int(pile.get("grade",1)))
	for s in world.settlers:
		if not s.meal_good.is_empty(): add_quantity(result,world.Inventory.good(s.meal_good),1,"Reserved meals",world.Inventory.grade(s.meal_good))
		add_quantity(result,s.carried_good,s.carried_amount,"Carried",s.carried_grade)
		if s.basic_tool: add_quantity(result,"tool",1,"Equipped",s.tool_grade)
		if not s.bottle.is_empty(): add_quantity(result,s.bottle,1,"Equipped")
		if not s.combat.weapon.is_empty(): add_quantity(result,s.combat.weapon,1,"Equipped",int(s.combat.weapon_grade))
		if s.combat.armour_grade>0: add_quantity(result,"armour",1,"Equipped",int(s.combat.armour_grade))
	for b in world.buildings:
		# Storage water buffers mirror communal stock; never count both.
		if b.kind=="storage": continue
		for token in b.inventory_buffers: add_quantity(result,world.Inventory.good(token),DataSchema.number(b.inventory_buffers[token]),"Building buffers",world.Inventory.grade(token))
	for cart in world.frontier.carts:
		var good: String = {"pickup": "pickup_truck", "lorry": "truck", "wheelbarrow": "wheelbarrow"}.get(cart.get("vehicle_kind"), "motorised_cart")
		add_quantity(result, good, 1, "Deployed")
		for token in cart.cargo: add_quantity(result,world.Inventory.good(token),DataSchema.number(cart.cargo[token]),"Cart cargo",world.Inventory.grade(token))
	for key in world.goods_totals:
		var parts: PackedStringArray=str(key).split(":")
		if parts.size()!=2 or not result.has(parts[0]): continue
		var row: Dictionary=result[parts[0]]
		if not row.grades.has(parts[1]): row.grades[parts[1]]={"quantity":0.0,"produced":0.0,"consumed":0.0}
		var totals: Array=world.goods_totals[key]
		row.produced+=totals[0]
		row.consumed+=totals[1]
		row.grades[parts[1]].produced=totals[0]
		row.grades[parts[1]].consumed=totals[1]
	return result
