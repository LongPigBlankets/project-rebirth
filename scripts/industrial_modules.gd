extends RefCounted
## Value-only industrial network. Geometry is rebuilt only when placement changes.
const Contract=preload("res://scripts/asset_contract.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const DIRECTIONS={"north":Vector2i.UP,"east":Vector2i.RIGHT,"south":Vector2i.DOWN,"west":Vector2i.LEFT}
const VENTILATION_GRADES := ["rudimentary_ventilation", "ventilation_g2", "ventilation_g3"]
const VENTILATION_HOSTS := ["furnace", "furnace_g2", "furnace_g3", "exhaust_tower", "exhaust_chimneys"]
var dirty:=true
var links: Dictionary={}
var direct: Dictionary={} # Opposing port IDs for flush, face-to-face joints.
var reservations: Variant=null # Per scheduler pass, never serialized.
var flowing_water:Dictionary={} # Rebuilt with topology, not every simulation minute.
static func is_module(b) -> bool: return b!=null and Definitions.BUILDING_TYPES.get(b.kind,{}).get("module",false)
static func is_connectable(b) -> bool: return b!=null and (is_module(b) or not Contract.ports(Definitions.BUILDING_TYPES.get(b.kind,{})).is_empty())
static func ports_match(p: Dictionary,q: Dictionary) -> bool:
	# Banked stubs require an individually routed connection; touching a neighbour cannot join the bank.
	if p.get("connection_mode")=="routed" or q.get("connection_mode")=="routed": return false
	# Only industrial ventilation can dock with a furnace or an exhaust stack.
	if p.get("owner_kind") in VENTILATION_HOSTS and q.get("owner_kind") not in VENTILATION_GRADES: return false
	if q.get("owner_kind") in VENTILATION_HOSTS and p.get("owner_kind") not in VENTILATION_GRADES: return false
	# Two-way ports (shafts now, pipes and cables later) carry a flow either way, so they pair
	# with inlets, outlets and each other. Connections must also meet at the same height.
	var polarity: bool=(p.kind=="in" and q.kind=="out") or (p.kind=="out" and q.kind=="in") or (p.kind=="two_way" and q.kind in ["in","out","two_way"]) or (q.kind=="two_way" and p.kind in ["in","out"])
	var level: bool=absf(float(p.get("height",-1.0))-float(q.get("height",-1.0)))<.02
	return p.cell+p.direction==q.cell and p.direction==-q.direction and p.transport==q.transport and polarity and level
static func port_matches(world,b) -> Dictionary:
	var result: Dictionary={}
	for other in world.buildings:
		if other.id==b.id or not is_connectable(other): continue
		for p in ports(b):
			for q in ports(other):
				if ports_match(p,q): result[p.id]={"building":other.id,"port":q}
	return result
static func workers(world,b) -> Array:
	return world.workplace_candidates(b.id).filter(func(s): return s.job=="Work" and s.workplace_id==b.id and s.need_task.is_empty() and not s.eating and not s.combat.engaged and world.at_building(s,b))
static func staffed(world,b) -> bool:
	return b!=null and world.usable_building(b) and b.mode=="production" and (workers(world,b).size()>=1 or (b.kind=="rudimentary_ventilation" and engine_installed(b)))
static func input_pool(world,b) -> Dictionary:
	var pool: Dictionary=world.stock.duplicate()
	for token in pool.keys():
		var good_id:=Inventory.good(token)
		if Definitions.building_only(good_id) or (good_id=="carbon" and b!=null and b.kind=="process_chamber"):
			pool.erase(token)
	# Never accept remote stock or unrelated buffers for these local utilities.
	pool.heat=0.0
	if b==null or b.kind!="process_chamber": return pool
	pool.carbon=0.0
	var matches:=port_matches(world,b)
	for good in ["heat","carbon"]:
		if not matches.has(good): continue
		var source=world.get_building(int(matches[good].building))
		if source!=null and world.usable_building(source) and source.mode=="production":
			for token in source.inventory_buffers:
				if Inventory.good(token)==good: pool[token]=source.inventory_buffers[token]
	return pool
static func connected_input(recipe:Dictionary,good:String) -> bool:
	return Definitions.building_only(good) or recipe.get("route_inputs",{}).get(good,"self")!="self"

static func input_feedback(world,b) -> String:
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	var lines:=PackedStringArray()
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	var pool:=input_pool(world,b)
	for e in recipe.consumes:
		var available:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		var reserved:=Inventory.quantity(DataSchema.dictionary(batch.get("inputs")),e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		lines.append("%s G%d+: %.0f / %.0f in %s · %.0f reserved"%[Definitions.GOODS[e.good].name,e.get("min_grade",1),available,e.qty,"connected module" if connected_input(recipe,e.good) else "storage",reserved])
	return "\n".join(lines)
static func missing_inputs(world,recipe: Dictionary,b=null) -> String:
	var missing:=PackedStringArray()
	var pool:=input_pool(world,b)
	for e in recipe.consumes:
		var amount:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		if amount<e.qty: missing.append("%s G%d (%.0f/%.0f)"%[Definitions.GOODS[e.good].name,e.get("min_grade",1),amount,e.qty])
	return ", ".join(missing)
static func rotate(point: Vector2i, turns: int, size: Vector2i=Vector2i.ZERO) -> Vector2i:
	for i in range(posmod(turns,4)):
		point=Vector2i(size.y-1-point.y,point.x) if size!=Vector2i.ZERO else Vector2i(-point.y,point.x)
		size=Vector2i(size.y,size.x)
	return point
static func ports(b) -> Array:
	var result: Array=[]
	var type: Dictionary=Definitions.BUILDING_TYPES[b.kind]
	var base_size:Vector2i=DataSchema.vector2i_value(type.footprint)
	var compact:bool=b.kind=="furnace" and b.furnace_layout==1
	if compact: base_size=Vector2i(3,3)
	for p in Contract.ports(type):
		var offset:Vector2i=Vector2i(2,1) if compact else DataSchema.vector2i_value(p.offset)
		var endpoint:Dictionary=p.duplicate(true)
		endpoint.merge({"id":p.id,"cell":b.tile+rotate(offset,b.quarter_turns,base_size),"direction":rotate(DIRECTIONS[p.direction],b.quarter_turns),"kind":p.kind,"transport":p.transport_class,"height":float(p.height),"owner_kind":b.kind},true)
		var direction:Vector2i=endpoint.direction
		var reach:=1.0-float(p.get("inset_m",0))
		var sideways:=Vector3(-direction.y,0,direction.x)*float(p.get("lateral_m",0))
		endpoint["position"]=Definitions.tile_center(endpoint.cell)+Vector3(direction.x*reach,float(p.height),direction.y*reach)+sideways
		result.append(endpoint)
	return result
static func outlet(b, id: String) -> Vector2i:
	for p in ports(b):
		if p.id==id: return p.cell+p.direction
	return b.entrance_tile()
static func placement_error(world,b,ignore_id: int) -> String:
	var needed: Array[Vector2i]=[]
	if b.kind=="furnace" or b.kind=="pump" or b.kind in Definitions.IRRIGATED_SITES: needed.append_array(b.entry_tiles())
	if b.kind=="cooling": needed.append(outlet(b,"steel"))
	for tile in needed:
		if not Definitions.Extent.usable(tile) or world.navigation.apron.has(tile) or world.water_tiles.has(tile): return "Keep worker access and the steel outlet clear."
		for r in world.resources:
			if r.cell==tile and r.quantity>=1: return "Clear resources from module access."
		for other in world.buildings:
			if other.id!=ignore_id and Rect2i(other.tile,other.footprint()).has_point(tile): return "A building blocks module access."
	# Existing worker stands/outlets may not be swallowed by a new module.
	var footprint:=Rect2i(b.tile,b.footprint())
	for other in world.buildings:
		if other.id==ignore_id or not is_connectable(other): continue
		var keep: Array=other.entry_tiles() if other.kind in ["furnace","pump"] or other.kind in Definitions.IRRIGATED_SITES else []
		if other.kind=="cooling": keep.append(outlet(other,"steel"))
		for tile in keep:
			if footprint.has_point(tile): return "Keep worker access and outlets clear."
	# Reserve enough alternative perimeter access, not every candidate stand:
	# adjacent modules must still be able to connect at their ports.
	var modules: Array=[b]
	for other in world.buildings:
		if other.id!=ignore_id and is_connectable(other): modules.append(other)
	for module in modules:
		var free:=0
		for tile in module.work_tiles():
			if not Definitions.Extent.usable(tile) or world.navigation.apron.has(tile) or world.water_tiles.has(tile): continue
			var blocked:=false
			for other in world.buildings+[b]:
				if other!=b and other.id==ignore_id: continue
				if Rect2i(other.tile,other.footprint()).has_point(tile): blocked=true; break
			for r in world.resources:
				if r.cell==tile and r.quantity>=1: blocked=true; break
			if not blocked: free+=1
		if module.worker_capacity()>0 and free<2: return "Keep two worker stands accessible at "+module.display_name+"."
	return ""
func rebuild(world) -> void:
	links.clear()
	direct.clear()
	flowing_water=preload("res://scripts/power_network.gd").flowing_cells(world) if world.buildings.any(func(b): return b.kind=="water_wheel") else {}
	var at_cell:Dictionary={}
	for b in world.buildings:
		if not is_connectable(b): continue
		links[b.id]={}
		direct[b.id]={}
		for p in ports(b):
			p.site_id=b.id
			for q in at_cell.get(p.cell+p.direction,[]):
				if q.site_id==b.id or not ports_match(p,q): continue
				links[b.id][p.id]=q.site_id
				links[q.site_id][q.id]=b.id
				if p.position.distance_to(q.position)<.001:
					direct[b.id][p.id]=q.id
					direct[q.site_id][q.id]=p.id
			if not at_cell.has(p.cell): at_cell[p.cell]=[]
			at_cell[p.cell].append(p)
	dirty=false
func connected(world,b,id: String,kind: String=""):
	var other=world.get_building(int(links.get(b.id,{}).get(id,-1)))
	return other if world.usable_building(other) and other.mode=="production" and (kind.is_empty() or other.kind==kind) else null
# Follow a single continuous run. Each pipe has two reversible ends.
# The inlet holds one harvest. Return overflow to the pump's normal haul pile.
func irrigate(world,pump,amount: float) -> float:
	if dirty: rebuild(world)
	var previous = pump
	var next = connected(world,pump,"water_out")
	var visited := {}
	while next!=null and next.kind in Definitions.COLD_WATER_PIPES:
		if visited.has(next.id): return amount
		visited[next.id]=true
		var away := "b" if links[next.id].get("a")==previous.id else "a"
		previous=next
		next=connected(world,previous,away)
	if next==null or next.kind not in Definitions.IRRIGATED_SITES: return amount
	var capacity: float=Definitions.BUILDING_TYPES[next.kind].ports[0].storage_capacity
	var stored:=DataSchema.number(next.inventory_buffers.get("water"))
	var delivered:=minf(amount,maxf(0,capacity-stored))
	next.inventory_buffers.water=stored+delivered
	return amount-delivered

# Each segment holds one batch, shared between its two reversible ports.
# Charge the far end first and leave all excess in the boiler.
func _fill_hot_line(world,boiler) -> void:
	var available:=DataSchema.number(boiler.inventory_buffers.get("hot_water"))
	if available<=0 or not world.usable_building(boiler) or boiler.mode!="production": return
	var previous=boiler
	var next=connected(world,boiler,"hot_water_out")
	var line: Array=[]
	var seen: Dictionary={}
	while next!=null and next.kind in Definitions.HOT_WATER_PIPES and not seen.has(next.id):
		seen[next.id]=true
		line.append(next)
		var away := "b" if links[next.id].get("a")==previous.id else "a"
		previous=next
		next=connected(world,previous,away)
	line.reverse()
	for segment in line:
		var capacity:float=Definitions.BUILDING_TYPES[segment.kind].ports[0].storage_capacity
		var free:=maxf(0,capacity-Inventory.quantity(segment.inventory_buffers,"hot_water"))
		var sent:=minf(available,free)
		if sent<=0: continue
		Inventory.add(segment.inventory_buffers,"hot_water",sent)
		available-=sent
		boiler.inventory_buffers.hot_water=available
		if available<=0: break

static func engine_installed(b) -> bool:
	return Inventory.quantity(b.inventory_buffers,"engine")>=1

static func install_engine(world,b,install: bool) -> bool:
	if b==null or b.kind!="rudimentary_ventilation": return false
	if install==engine_installed(b): return false
	var source:Dictionary=world.stock if install else b.inventory_buffers
	var target:Dictionary=b.inventory_buffers if install else world.stock
	var selected:=Inventory.plan(source,[{"good":"engine","qty":1}])
	if not selected.ok: return false
	Inventory.take(source,selected.items)
	for token in selected.items:
		Inventory.add(target,"engine",selected.items[token],Inventory.grade(token))
	return true

func tick(world) -> void:
	if dirty: rebuild(world)
	var previous: Dictionary={}
	for b in world.buildings:
		if b.kind=="boiler":
			_fill_hot_line(world,b)
		if b.kind=="furnace":
			b.stats.connections=links.get(b.id,{}).duplicate()
			b.stats.ventilation_airflow=0.0
			continue # Normal recipe production owns furnace status, progress and skills.
		if not is_module(b) or b.under_construction or b.stats.has("derelict"): continue
		if b.stats.has("process_owner") or b.current_recipe.begins_with("order_"):
			b.stats.connections=links.get(b.id,{}).duplicate()
			b.stats.workers_present=workers(world,b).size()
			continue
		previous[b.id]=b.status
		b.stats.connections=links.get(b.id,{}).duplicate()
		b.status="Unavailable" if not world.usable_building(b) else "Waiting for connected production"
		b.stats.workers_present=workers(world,b).size()
		if world.usable_building(b) and not staffed(world,b): b.status="This building doesn't need workers" if b.worker_capacity()==0 else "Needs 1 worker present"
		if b.kind in Definitions.WATER_PIPES:
			if world.usable_building(b): b.status="Pipe connected" if b.stats.connections.size()==2 else "Open pipe end"
			continue
		if b.kind in preload("res://scripts/retort_factory.gd").RETORTS or b.kind in preload("res://scripts/power_factory.gd").PROTOTYPES or preload("res://scripts/module_routes.gd").prototype(b.kind):
			if world.usable_building(b): b.status="Processing not configured · %s prototype"%Definitions.BUILDINGS[b.kind].name
			continue
		if b.kind in ["condenser", "coolant_valve"]:
			if world.usable_building(b):
				if b.kind=="condenser" and connected(world,b,"gas_in")==null:
					b.status="Connect gas inlet to Retort · processing not configured"
				elif b.kind=="condenser" and connected(world,b,"coolant_in")==null:
					b.status="Connect coolant inlet to Coolant Valve · processing not configured"
				elif b.kind=="coolant_valve" and connected(world,b,"coolant_out")==null:
					b.status="Connect coolant outlet to Condenser · processing not configured"
				else:
					b.status="Ports connected · processing not configured"
			continue
		if b.kind!="rudimentary_ventilation": continue
		b.stats.airflow=0.0
		if not world.usable_building(b) or b.mode!="production": continue
		var chamber=connected(world,b,"air")
		if chamber!=null and chamber.kind not in ["process_chamber","furnace"]: chamber=null
		if chamber==null: b.status="Connect air outlet to Process Chamber or Basic Furnace"; continue
		var power:=0.0
		if engine_installed(b):
			power=6.0
		else:
			if not staffed(world,b): continue
			power=world.Skills.crew_speed(workers(world,b),"mechanical")
			for s in workers(world,b):
				s.working=true; s.activity="Turning ventilation crank"
				world.Skills.record(world,s,"mechanical",Definitions.TICK)
		b.stats.airflow=minf(6,power)*b.condition
		b.status="Engine-powered · 6 worker equivalent" if engine_installed(b) else "Manual airflow %.1f / 6"%b.stats.airflow
	for b in world.buildings:
		if b.kind!="furnace" or not world.usable_building(b): continue
		var vent=connected(world,b,"air","rudimentary_ventilation")
		b.stats.ventilation_airflow=DataSchema.number(vent.stats.get("airflow")) if vent!=null else 0.0
	var ordered: Array=world.prioritized_buildings()
	for b in ordered:
		if b.kind in ["heat_source","carbon_feeder"] and world.usable_building(b) and b.mode=="production": supply(world,b)
	for b in ordered:
		if b.kind=="process_chamber" and not b.current_recipe.begins_with("order_") and world.usable_building(b) and b.mode=="production": smelt(world,b)
	# Casting and cooling choose the incoming grade automatically, not the inspector selection.
	for kind in ["casting_mould","cooling"]:
		for b in ordered:
			if b.kind==kind and not b.current_recipe.begins_with("order_") and world.usable_building(b) and b.mode=="production": finish_stage(world,b)
	preload("res://scripts/power_network.gd").tick(world,self)
	preload("res://scripts/exhaust_network.gd").tick(world,self)
	for b in world.buildings:
		if previous.has(b.id) and previous[b.id]!=b.status:
			DebugLog.write("INFO","building_status",{"building":b.id,"previous":previous[b.id],"status":b.status,"workers_present":b.stats.workers_present},world.elapsed)
func operate(world,b,domain: String) -> void:
	for s in workers(world,b):
		s.working=true; s.activity="Operating "+b.display_name
		world.Skills.record(world,s,domain,Definitions.TICK)
func supply(world,b) -> void:
	if not staffed(world,b): return
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if recipe.placeholder or not world.recipe_unlocked(recipe.id): b.status="Research required"; return
	var output: Dictionary=recipe.produces[0]
	if Inventory.quantity(b.inventory_buffers,output.good)+output.qty>Definitions.BUILDING_TYPES[b.kind].storage_capacity:
		b.status="%s buffer full — waiting for connected chamber"%Definitions.GOODS[output.good].name; return
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		var plan:=Inventory.plan(world.stock,recipe.consumes)
		if not plan.ok: b.status="Needs "+plan.missing+" — select an available fuel recipe"; return
		Inventory.take(world.stock,plan.items)
		for token in plan.items: Inventory.add(b.inventory_buffers,Inventory.good(token),plan.items[token],Inventory.grade(token))
		batch={"recipe":recipe.id,"inputs":plan.items}; b.stats.industrial_batch=batch
	var power: float=world.Skills.crew_speed(workers(world,b),"metallurgy")
	operate(world,b,"metallurgy")
	b.status="Producing "+Definitions.GOODS[output.good].name
	b.note_recipe_work()
	b.progress+=Definitions.TICK*power*b.condition
	if b.progress<recipe.duration: return
	Inventory.take(b.inventory_buffers,batch.inputs)
	for token in batch.inputs: world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	Inventory.add(b.inventory_buffers,output.good,output.qty,output.grade)
	world.record_product(output.good,output.qty,output.grade)
	# The primary utility stays in the connected module. Recover solid byproducts in stock.
	for i in range(1,recipe.produces.size()):
		var residue:Dictionary=recipe.produces[i]
		Inventory.add(world.stock,residue.good,residue.qty,residue.grade)
		world.record_product(residue.good,residue.qty,residue.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
	DebugLog.write("INFO","production_batch",{"building":b.id,"kind":b.kind,"inputs":batch.inputs,"outputs":recipe.produces},world.elapsed)
func smelt(world,b) -> void:
	var heat=connected(world,b,"heat","heat_source")
	var carbon=connected(world,b,"carbon","carbon_feeder")
	var vent=connected(world,b,"air","rudimentary_ventilation")
	var mould=connected(world,b,"molten","casting_mould")
	if heat==null: b.status="Connect Heat Source to heat port"; return
	if carbon==null: b.status="Connect Carbon Source to carbon port"; return
	if vent==null: b.status="Connect Rudimentary Ventilation to air port"; return
	if mould==null or connected(world,mould,"casting","cooling")==null: b.status="Connect Casting Mould and Cooling"; return
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if not world.recipe_unlocked(recipe.id): b.status="Research required"; return
	var blockers:=PackedStringArray()
	# Source staff make utilities, but are not needed to use buffered outputs.
	for module in [b,vent]:
		if not staffed(world,module): blockers.append("%s: needs 1 worker present"%module.display_name)
	if DataSchema.dictionary(b.stats.get("industrial_batch")).is_empty():
		var missing:=missing_inputs(world,recipe,b)
		if not missing.is_empty(): blockers.append("Missing "+missing)
	if not blockers.is_empty(): b.status="Blocked · "+"; ".join(blockers); return
	var airflow:=DataSchema.number(vent.stats.get("airflow"))
	if airflow<=0: b.status="Needs ventilation workers or Engine"; return
	var stored:=Inventory.quantity(b.inventory_buffers,"molten_steel")
	var output_size:=0.0
	for entry in recipe.produces: output_size+=entry.qty
	if stored+output_size>Definitions.BUILDING_TYPES[b.kind].storage_capacity: b.status="Molten buffer full — clear casting / cooling"; return
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		var plan:=Inventory.plan(input_pool(world,b),recipe.consumes)
		if not plan.ok: b.status="Needs "+plan.missing; return
		var routes: Dictionary={}
		for token in plan.items:
			var id:=Inventory.good(token)
			var route: String=recipe.route_inputs.get(id,"self")
			var owner=b if route=="self" else heat if route=="heat" else carbon
			routes[token]=b.id
			# Fuel was already consumed to make utilities. Reserve those actual
			# outputs locally, rather than burning the original fuel twice.
			Inventory.take(world.stock if owner==b else owner.inventory_buffers,{token:plan.items[token]})
			Inventory.add(b.inventory_buffers,id,plan.items[token],Inventory.grade(token))
		batch={"recipe":recipe.id,"inputs":plan.items,"routes":routes,"heat":heat.id,"carbon":carbon.id}
		b.stats.industrial_batch=batch
	if int(batch.heat)!=heat.id or int(batch.carbon)!=carbon.id: b.status="Reconnect the original batch's Heat / Carbon Source"; return
	operate(world,b,"metallurgy")
	b.status="Processing · airflow %.1f / 6"%airflow
	# Air supply limits chamber throughput; do not multiply staffing bonuses
	# across modules. A powered vent can cover the chamber's full crew rate.
	b.note_recipe_work()
	b.progress+=Definitions.TICK*minf(airflow,world.Skills.crew_speed(workers(world,b),"metallurgy"))*b.condition
	if b.progress<recipe.duration: return
	for token in batch.inputs:
		var owner=world.get_building(int(batch.routes[token]))
		Inventory.take(owner.inventory_buffers,{token:batch.inputs[token]})
		world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	for entry in recipe.produces:
		Inventory.add(b.inventory_buffers,entry.good,entry.qty,entry.grade)
		world.record_product(entry.good,entry.qty,entry.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
static func cooling_water_entries(recipe:Dictionary) -> Array:
	return DataSchema.array(recipe.get("consumes")).filter(func(e): return e.good=="water")

static func reserve_cooling_water(world,b,batch:Dictionary,recipe:Dictionary) -> bool:
	# Old saves may contain a partly completed cooling batch without Water.
	# Reserve the deficit once, retaining its existing steel and progress.
	var missing:Array=[]
	var inputs:=DataSchema.dictionary(batch.get("inputs")).duplicate()
	for entry in cooling_water_entries(recipe):
		var need:float=maxf(0,entry.qty-Inventory.quantity(inputs,"water",int(entry.get("min_grade",1))))
		if need>0:
			var copy:Dictionary=entry.duplicate(); copy.qty=need; missing.append(copy)
	var plan:=Inventory.plan(world.stock,missing)
	if not plan.ok:
		b.status="Needs Water from Storage for spray cooling"; return false
	Inventory.take(world.stock,plan.items)
	for token in plan.items:
		Inventory.add(inputs,"water",plan.items[token],Inventory.grade(token))
		Inventory.add(b.inventory_buffers,"water",plan.items[token],Inventory.grade(token))
	batch.inputs=inputs; b.stats.industrial_batch=batch
	return true

func finish_stage(world,b) -> void:
	if not staffed(world,b): b.status="Needs 1 worker present"; return
	var casting: bool=b.kind=="casting_mould"
	var source=connected(world,b,"molten" if casting else "casting","process_chamber" if casting else "casting_mould")
	if source==null: b.status="Connect upstream "+("Process Chamber" if casting else "Casting Mould"); return
	if casting and connected(world,b,"casting","cooling")==null: b.status="Connect Cooling to casting outlet"; return
	var input_good: String="molten_steel" if casting else "hot_cast_steel"
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if batch.is_empty():
		var selected: Dictionary={}
		for id in Definitions.BUILDING_TYPES[b.kind].allowed_recipes:
			if id.begins_with("order_"): continue
			var recipe: Dictionary=Definitions.RECIPES[id]
			var upstream_entries:Array=recipe.consumes if casting else recipe.consumes.filter(func(e): return e.good!="water")
			var plan:=Inventory.plan(source.inventory_buffers,upstream_entries)
			if not plan.ok: continue
			if not casting and not Inventory.plan(world.stock,cooling_water_entries(recipe)).ok:
				b.status="Needs Water from Storage for spray cooling"; return
			var output_size:=0.0
			for entry in recipe.produces: output_size+=entry.qty
			if casting and Inventory.quantity(b.inventory_buffers,"hot_cast_steel")+output_size>Definitions.BUILDING_TYPES[b.kind].storage_capacity:
				b.status="Cast buffer full — clear Cooling"; return
			Inventory.take(source.inventory_buffers,plan.items)
			for token in plan.items: Inventory.add(b.inventory_buffers,Inventory.good(token),plan.items[token],Inventory.grade(token))
			selected={"recipe":id,"inputs":plan.items}; break
		if selected.is_empty(): b.status="Waiting for "+input_good.replace("_"," "); return
		batch=selected; b.stats.industrial_batch=batch; b.current_recipe=batch.recipe
	var recipe: Dictionary=Definitions.RECIPES[batch.recipe]
	if not casting and not reserve_cooling_water(world,b,batch,recipe): return
	if not casting and not world.walkable(outlet(b,"steel")): b.status="Clear the Steel outlet"; return
	b.status="Casting" if casting else "Cooling steel"
	operate(world,b,"metallurgy")
	b.note_recipe_work()
	b.progress+=Definitions.TICK*world.Skills.crew_speed(workers(world,b),"metallurgy")*b.condition
	if b.progress<recipe.duration: return
	Inventory.take(b.inventory_buffers,batch.inputs)
	for token in batch.inputs: world.GoodsAccounting.record(world,Inventory.good(token),0,batch.inputs[token],Inventory.grade(token))
	for entry in recipe.produces:
		if casting: Inventory.add(b.inventory_buffers,entry.good,entry.qty,entry.grade)
		else: world.drop_goods(entry.good,int(entry.qty),outlet(b,"steel"),false,entry.grade)
		world.record_product(entry.good,entry.qty,entry.grade)
	b.progress=0; b.batches+=1; b.stats.industrial_batch={}
