extends RefCounted
const Energy=preload("res://scripts/process_energy.gd")
const Casting=preload("res://scripts/refinery_casting.gd")
## Additional catalogue orders use the same worker clock and graded stock as
## authored recipes. Both the native and reference scheduler call this path
## for site claims, reusable equipment and variable batch yields.
const RetortGas=preload("res://scripts/retort_gas.gd")
const Fields=preload("res://scripts/underground_fields.gd")
const Ore=preload("res://scripts/ore_parcels.gd")
const Thermal=preload("res://scripts/thermal_pipes.gd")
const Inventory = preload("res://scripts/graded_inventory.gd")
const Carts = preload("res://scripts/cart_logistics.gd")
const Skills = preload("res://scripts/skill_progression.gd")
const Heat = preload("res://scripts/furnace_heat.gd")
const Coolant = preload("res://scripts/coolant.gd")
const Rest = preload("res://scripts/accommodation.gd")
const Catalog = preload("res://scripts/data/catalog.gd")
static var FLOWS: Array = ["electricity","mechanical_power","steam","hot_water","heat","compute",
	"supercritical_co2","polluted_exhaust","toxic_exhaust","molten_hematite","molten_glass","molten_steel","hot_cast_steel"] + Catalog.document("production").rules.phases.keys()

# Coverage is a renewable service. Overlapping centres do not stack.
static func maintenance_radius(world,centre) -> float:
	if centre.under_construction or not centre.enabled or centre.hp<=0: return 0.
	if centre.stats.get("coverage_until",0)<=world.elapsed: return 0.
	return centre.stats.get("coverage_radius",0.)

static func maintenance_at(world,target) -> float:
	var best:=0.
	for centre in world.buildings:
		if centre.kind not in Definitions.MAINTENANCE_CENTRES: continue
		var radius:=maintenance_radius(world,centre)
		if radius<=best: continue
		var offset:Vector3=target.world_position()-centre.world_position()
		if offset.x*offset.x+offset.z*offset.z<=radius*radius: best=radius
	return best

static func supply_power(world, amount:float) -> float:
	# Never turn unused generator output into a haulable item. Supply only
	# outstanding cycle demand, including simultaneous consumers.
	var demand:=0.0
	for cart in world.frontier.carts: demand+=Carts.charge_demand(world,cart)
	for building in world.buildings:
		demand+=Rest.power_demand(building)
		if building.kind==Definitions.SCRUBBER and Bays.Byproducts.request_power(world,building):
			demand+=Bays.Byproducts.DRAW_MWH
		if not building.enabled or building.under_construction or building.stats.get("derelict",false): continue
		var r:Dictionary=Definitions.RECIPES.get(building.current_recipe,{})
		if r.get("production",{}).is_empty(): continue
		if not Fields.site_issue(world,building,r.production).is_empty(): continue
		for t in Energy.inputs(world,building,r):
			if t.good=="electricity": demand+=t.qty
		if building.kind in Definitions.DUAL_JOB_SITES and building.stats.has("second_recipe"):
			for t in Energy.inputs(world,building,Definitions.cached_recipe(building.kind,building.stats.second_recipe)):
				if t.good=="electricity": demand+=t.qty
	var supplied:=minf(amount,maxf(0,demand-world.production_state.get("electricity",0.0)))
	if supplied>0: Inventory.add(world.production_state,"electricity",supplied)
	return supplied

# Refinery bays share their own graded ladles. Standalone production orders
# can still supply the core before the first TL4 bay is fitted.
static func melt_owner(world,b):
	if b.kind in Definitions.METAL_REFINERIES or b.kind in Definitions.METAL_ATTACHMENTS:
		var owner=preload("res://scripts/manufacturing_dispatch.gd").owner(world,b)
		if b.kind in Casting.HOT_BAYS and Casting.port(owner,b)=="": return null
		return owner
	return null

static func pool_for(world,b,recipe:Dictionary={}) -> Dictionary:
	if b.kind in Definitions.GAS_POWER_PLANTS and b.stats.has("gas_charge"):
		return b.stats.gas_charge.duplicate()
	var pool:Dictionary=world.stock.duplicate()
	var core=melt_owner(world,b)
	if core!=null:
		# A stock entry is never a valid ladle. Only count actual production flows.
		for token in pool.keys():
			if token.begins_with("molten_"): pool.erase(token)
	for token in world.production_state:
		if Inventory.good(token) in FLOWS and Inventory.good(token)!="heat":
			if token=="compute" and world.elapsed>=world.production_state.get("compute_expires",INF): continue
			pool[token]=world.production_state[token]
	if core!=null:
		for token in core.inventory_buffers:
			if token.begins_with("molten_"):
				pool[token]=pool.get(token,0.)+core.inventory_buffers[token]
	if recipe.get("consumes",[]).any(func(t): return t.good=="heat"): pool.merge(Heat.pool(world,b),true)
	# Both thermal fluids must actually reach the machine. Neither settlement
	# stock nor the global utility ledger can supply a disconnected inlet.
	for item in recipe.get("consumes",[]):
		if item.good not in ["steam","hot_water"]: continue
		for token in pool.keys():
			if Inventory.good(token)==item.good: pool.erase(token)
		for token in b.inventory_buffers:
			if Inventory.good(token)==item.good: pool[token]=b.inventory_buffers[token]
	if recipe.get("production",{}).get("retort","") in ["burn","condense"]:
		# Never substitute global stock or another machine's gas.
		pool.retort_gas=RetortGas.amount(RetortGas.source(world,b))
	if b.kind in Definitions.IRRIGATED_SITES:
		Inventory.add(pool,"water",b.inventory_buffers.get("water",0.0))
	# Built vehicles are never in Storage. Refits take one parked empty.
	if Definitions.RECIPES.get(b.current_recipe,{}).get("consumes",[]).any(func(t): return t.good in Carts.FLEET):
		for cart in world.frontier.carts:
			if Carts.spare(world,cart): Inventory.add(pool,Carts.fleet_good(cart),1,maxi(1,int(cart.get("grade",1))))
	return pool

const REPAIR_SITES := ["workshop","advanced_workshop","modern_workshop","advanced_workshop_g4","maintenance_g2","maintenance_g3"]

static func _take_vehicles(world,token:String,amount:int) -> void:
	for cart in world.frontier.carts.duplicate():
		if amount<=0: return
		if Carts.fleet_token(cart)!=token or not Carts.spare(world,cart): continue
		world.frontier.carts.erase(cart)
		amount-=1

static func fit_attachment(world,b) -> bool:
	if b==null or b.kind not in REPAIR_SITES or not world.usable_building(b): return false
	if int(b.stats.get("repair_attachment",0))>=2: return false
	var tools:=Inventory.plan(world.stock,[{"good":"tool","qty":1,"min_grade":2}])
	if not tools.ok: return false
	spend(world,b,tools.items)
	b.stats.repair_attachment=Inventory.grade(tools.items.keys()[0])
	return true

const Bays=preload("res://scripts/gas_turbine_bays.gd")
const Lines=preload("res://scripts/process_lines.gd")

static func line_owner(world,b):
	var owner:int=Lines.reservation(world,b).get("owner",-1)
	return world.get_building(owner) if owner>=0 and owner!=b.id else null

static func qualification(world,b,recipe:Dictionary,workers:Array) -> String:
	var spec:Dictionary=recipe.production
	if spec.get("action")=="discharge" and outfall(world,b)==Vector2i(-9999,-9999):
		return "Requires a water-facing outlet"
	var issue:=Fields.site_issue(world,b,spec)
	if issue.is_empty() and b.kind in Coolant.STATIONS: issue=Coolant.issue(world,b)
	if not issue.is_empty(): return issue
	if spec.get("finite",false) and world.production_state.get(spec.reserve,0)>=spec.get("limit",1):
		return "Depleted · "+str(spec.source)
	if spec.has("line"):
		var claim:=Lines.reservation(world,b)
		if claim.get("owner")!=b.id: return claim.get("reason","Production line unavailable")
	if spec.get("repair",false):
		var rule:Dictionary=Catalog.document("production").rules.repairRule
		if b.kind not in REPAIR_SITES: return "Workshop required"
		if int(b.stats.get("repair_attachment",0))>=rule.attachment: return ""
		for s in workers:
			if Skills.level(s,"mechanical")>=rule.mechanic: return ""
		return "Requires G2+ attachment or L3+ Mechanic"
	return ""

static func required(recipe:Dictionary,b,world=null) -> Array:
	var entries:Array=(Energy.inputs(world,b,recipe) if world!=null else recipe.consumes).duplicate()
	if b.stats.has("robot_grade"):
		entries.append({"good":"compute","min_grade":1,"qty":1})
	var spec:Dictionary=recipe.production
	if not b.stats.get("equipped",{}).has(recipe.id):
		entries.append_array(spec.get("installed",[]))
	# Resolve narrow grade windows first when a recipe has multiple lines for one good.
	entries.sort_custom(func(a,c):
		var top_a:int=a.get("max_grade",0)
		var top_c:int=c.get("max_grade",0)
		if top_a==0: top_a=999
		if top_c==0: top_c=999
		if top_a==top_c: return a.min_grade>c.min_grade
		return top_a<top_c)
	return entries

static func plan(world,b,recipe:Dictionary) -> Dictionary:
	if b.kind in Casting.HOT_BAYS and melt_owner(world,b)==null:
		return {"ok":false,"missing":"molten return","items":{},"site_issue":"Molten return disconnected"}
	if b.kind in Definitions.GAS_POWER_PLANTS:
		return Bays.plan(world,b,b,recipe.consumes[0].qty)
	if recipe.production.has("retort"):
		var issue:=RetortGas.issue(world,b,recipe)
		if not issue.is_empty(): return {"ok":false,"missing":issue,"items":{},"site_issue":issue}
	var pool:=pool_for(world,b,recipe)
	var inputs:=required(recipe,b,world)
	if b.kind in Thermal.BOILERS and recipe.product_family in ["steam","hot_water"]:
		if Inventory.quantity(b.inventory_buffers,recipe.product_family)+recipe.produces[0].qty>8.:
			return {"ok":false,"items":{},"missing":"output space","site_issue":"Output full · check the pipe"}
	if recipe.product_family=="heat" and Inventory.quantity(b.inventory_buffers,"heat")>=Heat.FULL*recipe.produces[0].qty:
		return {"ok":false,"items":{},"missing":"output space","site_issue":"Hot enough · waiting for a module against it to take the heat"}
	if recipe.product_family=="steam" or inputs.any(func(t): return t.good=="steam"):
		inputs=Thermal.adjust_inputs(b,inputs)
	var cut:Dictionary={}
	if recipe.production.get("separation",false) and world.production_state.has("ore_parcels"):
		cut=Ore.separate(world,b,recipe)
		if cut.is_empty(): return {"ok":false,"missing":"suitable mixed ore · try another target","items":{}}
		inputs=inputs.duplicate(true)
		for line in inputs:
			if line.good=="mixed_ore": line.qty=cut.mass
	var choice:=Inventory.plan(pool,inputs)
	if not cut.is_empty(): choice.cut=cut
	if choice.ok and recipe.production.has("catalyst"):
		Inventory.take(pool,choice.items)
		var catalyst:=Inventory.plan(pool,[recipe.production.catalyst])
		if not catalyst.ok: return catalyst
	return choice

static func outputs(world,recipe:Dictionary) -> Array:
	var spec:Dictionary=recipe.production
	if not (spec.has("chance") or spec.has("pool") or spec.has("randomMix")): return recipe.produces
	# Settlement-wide batch counters persist on save and cannot be rerolled
	# by moving a job to another workshop or switching away and back.
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash([int(world.cache_seed),recipe.id,int(world.production_state.get(recipe.id,0))])
	if spec.has("chance"):
		return recipe.produces if rng.randf()*100.0<spec.chance.percent else spec.chance.otherwise
	var result:Array=recipe.produces.duplicate(true)
	var rubbish:=spec.has("randomMix")
	var count:int=result.size() if rubbish else spec.pool.goods.size()
	var step:float=spec.randomMix.stepGrams/1000.0 if rubbish else 1.0
	var total:float=spec.randomMix.totalKg if rubbish else spec.pool.total
	var units:=roundi(total/step)
	var cuts:Array=[0,units]
	while cuts.size()<count+1:
		var cut:=rng.randi_range(1,units-1)
		if cut not in cuts: cuts.append(cut)
	cuts.sort()
	for i in count: result[i].qty=(cuts[i+1]-cuts[i])*step
	return result

static func outfall(world,b) -> Vector2i:
	if b.kind in Definitions.LIQUID_VALVES:
		var tile:Vector2i=b.valve_tile(2,Definitions.BUILDINGS[b.kind].size.y-1)
		if world.water_tiles.has(tile): return tile
	return Vector2i(-9999,-9999)

static func spend(world,b,items:Dictionary) -> void:
	var core=melt_owner(world,b)
	for token in items:
		var good:=Inventory.good(token)
		var grade:=Inventory.grade(token)
		var amount:float=items[token]
		if core!=null and good.begins_with("molten_"):
			var local:=minf(amount,core.inventory_buffers.get(token,0.))
			if local>0: Inventory.take(core.inventory_buffers,{token:local})
			if amount>local: Inventory.take(world.production_state,{token:amount-local})
			world.GoodsAccounting.record(world,good,0,amount,grade)
		elif good in ["steam","hot_water"]:
			Thermal.take(b,token,amount)
			world.GoodsAccounting.record(world,good,0,amount,grade)
		elif good=="heat":
			Heat.draw(world,b,token,amount)
			world.GoodsAccounting.record(world,good,0,amount,grade)
		elif good=="retort_gas":
			var source=RetortGas.source(world,b)
			Inventory.take(source.inventory_buffers,{token:amount})
			world.GoodsAccounting.record(world,good,0,amount,grade)
		elif good=="water" and grade==1:
			var piped:=minf(amount,b.inventory_buffers.get("water",0.0)) if b.kind in Definitions.IRRIGATED_SITES or b.kind==Definitions.HEAT_RECOVERY else 0.0
			if piped>0:
				b.inventory_buffers.water-=piped
				world.GoodsAccounting.record(world,good,0,piped)
			if amount>piped: world.Water.consume_stock(world,amount-piped)
		else:
			var flow:bool=good in FLOWS and world.production_state.has(token)
			if good in Carts.FLEET:
				_take_vehicles(world,token,ceili(amount-DataSchema.number(world.stock.get(token))))
			Inventory.take(world.production_state if flow else world.stock,{token:amount})
			world.GoodsAccounting.record(world,good,0,amount,grade)

# One harvest in the review is a G2 plot. Scale the dressing and
# coproduct with the installed growing area, retaining G1 food quality.
static func yield_factor(b,recipe:Dictionary) -> float:
	var factor:=1.0
	if b.kind in Definitions.GARDENS and recipe.production.get("label","") in ["Base harvest","Organic dressing","Chemical dressing","Advanced dressing"]:
		factor=[0.25,1.0,4.0,25.0][Definitions.GARDENS.find(b.kind)]
	return factor*(1.0+0.25*(int(b.stats.get("robot_grade",1))-1))

## A building one grade below the recipe's own works at half speed. A batch
## takes twice as long, so ingredients per item stay the same.
const LOWER_GRADE_PACE:=0.5
static func pace(kind:String,recipe_id:String) -> float:
	return LOWER_GRADE_PACE if recipe_id in Definitions.BUILDING_TYPES[kind].half_speed else 1.0

static func generate(world,b,kw:float) -> float:
	var energy:float=kw*Definitions.TICK/3600000.0
	b.stats.electrical_kw=kw
	b.stats.generated_mwh=DataSchema.number(b.stats.get("generated_mwh"))+energy
	var supplied:=supply_power(world,energy)
	world.GoodsAccounting.record(world,"electricity",energy,energy-supplied)
	return supplied

static func _gas_power(world,b,recipe:Dictionary,workers:Array) -> void:
	# Pay for each operating hour up front. A partial charge survives pauses
	# and saves. The electricity is supplied continuously, never as a batch.
	var qty:float=recipe.consumes[0].qty
	if not Bays.charge(world,b,b,qty): return
	for s in workers: world._work_recipe(s,b,recipe)
	b.note_recipe_work()
	b.stats.power_running=true
	var kw:float=recipe.produces[0].qty*3600000.0/recipe.duration*clampf(b.condition,0.,1.)
	kw=Bays.run(world,b,kw,qty)
	var supplied:=generate(world,b,kw)
	b.status="Generating %.0f kW"%kw+(" · supplying demand" if supplied>0 else " · no outstanding demand")
	b.status+=" · "+Bays.summary(b.stats.fuel_blend)
	b.progress+=Definitions.TICK
	if b.progress>=recipe.duration:
		b.progress=0.
		var runs:=int(b.stats.get("recipe_runs",{}).get(recipe.id,0))
		world._finish_batch(b,recipe,runs,b.stats.gas_charge)
		b.stats.erase("gas_charge")

static func tick(world,b,recipe:Dictionary) -> void:
	var workers:Array=[]
	for s in world.workplace_candidates(b.id):
		if s.workplace_id!=b.id or not s.need_task.is_empty() or s.eating or s.combat.engaged: continue
		if world.at_building(s,b) and Skills.qualified(s,recipe): workers.append(s)
	run_order(world,b,recipe,workers)

static func run_order(world,b,recipe:Dictionary,workers:Array,speed:float=-1.,secondary:bool=false) -> void:
	var automated:bool=b.kind in ["garden_g4","industrial_farm_g2"]
	var reason:=qualification(world,b,recipe,workers)
	if not reason.is_empty(): b.status=reason; return
	if workers.is_empty() and not automated: b.status="Waiting for workers"; return
	if b.kind in Definitions.GAS_POWER_PLANTS:
		_gas_power(world,b,recipe,workers)
		return
	var chosen:=plan(world,b,recipe)
	if not chosen.ok: b.status=chosen.get("site_issue","Needs "+chosen.missing); return
	var flow:=Coolant.draw(world,b) if b.kind in Coolant.STATIONS else 1.
	if flow<=0.: b.status="Its Coolant Tank already gives all it can"; return
	for s in workers: world._work_recipe(s,b,recipe)
	b.note_recipe_work()
	var device=Energy.recovery(world,b)
	if device!=null: device.operation_working=true
	Casting.note_work(b,recipe,secondary)
	if speed<0.: speed=Lines.rate(world,b,recipe.production)
	speed*=flow
	# An order takes its carbon from Storage, so a chamber's worker shovels it in.
	if b.kind.begins_with("process_chamber"): speed=minf(speed,world.Industry.feed_limit(recipe,"hand")/maxf(.01,Skills.crew_speed(workers,recipe.knowledge_domain)))
	b.status="Producing · "+recipe.name
	speed*=pace(b.kind,recipe.id)
	# Batches an hour, as gas is measured by the hour.
	var share:=Lines.gas_share(world,b,recipe,speed*b.condition*(1. if automated else Skills.crew_speed(workers,recipe.knowledge_domain))*3600./recipe.duration)
	if share<.999: b.status+=" · Gas Pipe full, %.0f%% speed"%(share*100.)
	if not world._schedule.due(b,recipe,workers,automated,world.elapsed,speed*share,secondary): return
	if secondary: b.stats.second_progress-=recipe.duration
	else: b.progress-=recipe.duration
	var spec:Dictionary=recipe.production
	var results:=outputs(world,recipe)
	if chosen.has("cut"):
		results=chosen.cut.products
		Ore.commit(world,chosen.cut)
	var factor:=yield_factor(b,recipe)
	if factor!=1.0:
		results=results.duplicate(true)
		for product in results: product.qty*=factor
	spend(world,b,chosen.items)
	if spec.get("action")=="discharge":
		var tile:=outfall(world,b)
		var cell=world.get_cell(tile)
		cell.pollution_fields.surface_water=cell.pollution_fields.get("surface_water",0.0)+recipe.consumes[0].qty
		world.cells[tile]=cell
	if spec.has("installed"):
		if not b.stats.has("equipped"): b.stats.equipped={}
		b.stats.equipped[recipe.id]=true
	if spec.has("deposit"):
		Fields.draw(world,b)
	elif recipe.product_family=="mixed_ore":
		Ore.extract(world)
	elif spec.get("finite",false):
		world.production_state[spec.reserve]=world.production_state.get(spec.reserve,0)+1
	if spec.has("chance") or spec.has("pool") or spec.has("randomMix"):
		world.production_state[recipe.id]=world.production_state.get(recipe.id,0)+1
	for product in results:
		if product.good in ["steam","hot_water"] and b.kind in Thermal.BOILERS:
			var heat:=Thermal.heat_used(chosen.items) if product.good=="steam" else 0
			Thermal.add(b,Inventory.key(product.good,product.grade),product.qty,heat*Thermal.STEP)
			world.record_product(product.good,product.qty,product.grade)
		elif product.good in ["retort_gas","heat"]:
			Inventory.add(b.inventory_buffers,product.good,product.qty,product.grade)
			world.record_product(product.good,product.qty,product.grade)
		elif product.good in FLOWS:
			if product.good=="compute":
				if world.production_state.get("compute_expires",-1)<=world.elapsed:
					world.production_state.compute=0
				world.production_state.compute_expires=world.elapsed+recipe.duration
			var core=melt_owner(world,b) if product.good.begins_with("molten_") else null
			Inventory.add(core.inventory_buffers if core!=null else world.production_state,product.good,product.qty,product.grade)
			world.record_product(product.good,product.qty,product.grade)
		elif product.good=="maintenance":
			b.stats.coverage_radius=spec.get("radius",0)
			b.stats.coverage_until=world.elapsed+recipe.duration
			world.record_product(product.good,product.qty,product.grade)
		else:
			world._deliver_product(b,product,product.qty)
	var completed:=int(b.stats.get("recipe_runs",{}).get(recipe.id,0))
	var actual:=recipe.duplicate()
	actual.produces=results
	world._finish_batch(b,actual,completed,chosen.items)
