extends RefCounted
## Burner production (owner, 2026-09-18: "the Burner is the generalist"). A Burner burns any fuel to heat, and every
## rung keeps the fuels of the rung below: G1 fires solids, G2 adds gas fuels under forced draught, G3 recovers flue
## heat into its combustion air, G4 burns in oxygen. Output follows the doubling ladder (heat 1/2/4/8 and fuel
## 1/1.5/2.25/3.375 per eight hours, provisional). Solid fuels come from settlement storage, as the Heat Source's do;
## gas fuels and oxygen are pipe-only goods and come from the building docked on the fuel or oxygen pipe. Heat fills
## the Burner's own buffer, which a docked Process Chamber or a Process Heat Recovery draws from.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Routes=preload("res://scripts/module_routes.gd")

static func is_burner(b) -> bool:
	return b!=null and str(Routes.row(b.kind).get("ladder",""))=="burner"

static func pipe_only(good:String) -> bool:
	return "pipe_only" in DataSchema.array(Definitions.GOODS.get(good,{}).get("tags"))

static func pipe_port(good:String) -> String:
	return "oxygen_in" if good=="oxygen" else "fuel_in"

## Forced draught from G2: the air inlet needs a docked air supply that is blowing. G1 draws its air naturally, and
## G4 burns in oxygen instead of air.
static func needs_forced_air(b) -> bool:
	if int(Routes.row(b.kind).get("grade",1))<2: return false
	for port in Contract.ports(Definitions.BUILDING_TYPES[b.kind]):
		if str(port.id)=="air_in": return true
	return false

static func heat_per_hour(recipe:Dictionary) -> float:
	var heat:=0.0
	for entry in recipe.produces: if str(entry.good)=="heat": heat+=float(entry.qty)
	return heat*3600.0/maxf(1.0,float(recipe.duration))

static func fire(world,industry,b) -> void:
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if recipe.placeholder or recipe.consumes.is_empty(): b.status="Choose a fuel in the recipe menu"; return
	if not world.recipe_unlocked(recipe.id): b.status="Research required"; return
	var output:Dictionary=recipe.produces[0]
	var capacity:=float(Definitions.BUILDING_TYPES[b.kind].storage_capacity)
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty() and Inventory.quantity(b.inventory_buffers,"heat")+float(output.qty)>capacity:
		b.status="Heat buffer full (%.0f) · dock a consumer on the heat outlet or connect a Process Heat Recovery"%Inventory.quantity(b.inventory_buffers,"heat"); return
	if needs_forced_air(b):
		var air=industry.connected(world,b,"air_in")
		if air==null or DataSchema.number(air.stats.get("airflow"))<=0:
			b.status="Forced draught: dock a Ventilation with airflow on the air inlet"; return
	if batch.is_empty():
		var from_stock:=[]; var from_pipes:={}
		for entry in recipe.consumes:
			if pipe_only(str(entry.good)): from_pipes[pipe_port(str(entry.good))]=from_pipes.get(pipe_port(str(entry.good)),[])+[entry]
			else: from_stock.append(entry)
		var stock_plan:=Inventory.plan(world.stock,from_stock)
		if not stock_plan.ok: b.status="Needs "+stock_plan.missing+" in storage"; return
		var pipe_plans:={}
		for port in from_pipes:
			var supplier=industry.connected(world,b,port)
			var plan:=Inventory.plan(supplier.inventory_buffers,from_pipes[port]) if supplier!=null else {"ok":false}
			if not plan.ok:
				b.status="Needs %s through the %s pipe"%[", ".join(from_pipes[port].map(func(e): return Definitions.GOODS[e.good].name)),"oxygen" if port=="oxygen_in" else "fuel"]; return
			pipe_plans[supplier.id]=plan.items
		var inputs:Dictionary=stock_plan.items.duplicate()
		Inventory.take(world.stock,stock_plan.items)
		for id in pipe_plans:
			Inventory.take(world.get_building(int(id)).inventory_buffers,pipe_plans[id])
			for token in pipe_plans[id]: inputs[token]=float(inputs.get(token,0.0))+float(pipe_plans[id][token])
		for token in inputs: Inventory.add(b.inventory_buffers,Inventory.good(token),inputs[token],Inventory.grade(token))
		batch={"recipe":recipe.id,"inputs":inputs}; b.stats.industrial_batch=batch
	b.status="Firing %s · %.0f heat per 8 h"%[Definitions.GOODS[recipe.consumes[0].good].name,heat_per_hour(recipe)*8.0]
	b.progress+=Definitions.TICK*b.condition
	if b.progress<recipe.duration: return
	Inventory.take(b.inventory_buffers,batch.inputs)
	for token in batch.inputs: world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	for entry in recipe.produces:
		Inventory.add(b.inventory_buffers,entry.good,entry.qty,entry.grade)
		world.record_product(entry.good,entry.qty,entry.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
	DebugLog.write("INFO","production_batch",{"building":b.id,"kind":b.kind,"inputs":batch.inputs,"outputs":recipe.produces},world.elapsed)
