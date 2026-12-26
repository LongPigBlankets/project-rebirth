extends RefCounted
const Rest:=preload("res://scripts/accommodation.gd")
## Ordered batches. The Rust ledger commits inputs and outputs together.
## Game-specific effects (irrigation, achievements and vehicle spawns) run
## in the returned order. Flush before another subsystem can observe stock.
const Inventory=preload("res://scripts/graded_inventory.gd")
const Skills=preload("res://scripts/skill_progression.gd")
enum Store { GLOBAL, WATER, MOLTEN, INSPECT, STEAM, HOT, EXTERNAL }
enum Worker { ASSIGNED=1, PRESENT=2, SERVICE=4, EATING=8, COMBAT=16, ADA=32, METALLURGY=64 }
var _ids:Dictionary={}
var _tokens:Array=[]
var _layout:Array=[]
var _specs:Dictionary={}
# Site identity stays stable when an order is skipped, promoted or moved
# across a flush. Rust owns the prepared order. This mirror detects edits
# by other gameplay systems, including direct changes to nested buffers.
class Site:
	var generation:=-1
	var spec:=-1
	var condition:=0.0
	var progress:=0.0
	var runs:=0
	var water:=0.0
	var molten:=0.0
	var steam:=INF
	var hot:=INF
	var inputs:CrewInputs
	var building:BuildingData
	var recipe:Dictionary
	var crew:Array
	var buffers:Dictionary
	var blocked:=""
	var working:=""
	var active_count:=-1

var _sites:Dictionary={}
var _generation:=0
var _order:=PackedInt64Array()
var _last_order:=PackedInt64Array()
var _visited:=0
var _retired:=PackedInt64Array()
var _expected:=PackedFloat64Array()
var _jobs:=PackedFloat64Array()
var _pending:Array[Site]=[]
var batching:=false
var research_dirty:=false
var _detail:RefCounted

# Status codes are shared with factory::evaluate. A negative code names
# the first unsatisfied capability by its one-based position in requires.
enum Gate { READY, EMPTY, CAPITAL, LABOUR, EMISSION, GOODS }
const BLOCKED:=["","Unconfigured recipe","Requires tooling, capital or utilities",
	"Requires skilled labour","Requires captured emission sink","Unsupported good or grade"]
class Plan:
	var special:=false
	var prototype:=""
	var recipe:Dictionary
	var gate:int=Gate.READY
	var status:=""
	var unlocked:=false
	var changes_research:=false
	var registration:Dictionary={}
	var catalogue:=-1

# Each distinct type and selection checks its catalogue inputs once per
# production pass. Rust retains the exact rules and decision across passes.
var _plans:Dictionary={}
# Keep one exact rules packet per recipe across passes. The Rust gate is
# authoritative. Comparing the packet also catches nested catalogue edits.
var _gates:Dictionary={}
var _catalogue_generation:=0

func _plan(w,b:BuildingData) -> Plan:
	var plan:=Plan.new()
	if b.kind==Definitions.SCRUBBER or b.kind in Definitions.POWER_ATTACHMENTS or b.kind=="pump" or b.kind in Definitions.PROCESS_EQUIPMENT or b.current_recipe.begins_with("order_") or w.support.handles(b.kind) or w.Industry.is_module(b) or b.kind=="digsite" or b.kind in ["furnace","kiln"]:
		plan.special=true
		return plan
	if preload("res://scripts/module_routes.gd").prototype(b.kind):
		plan.prototype="Processing not configured · %s prototype"%Definitions.BUILDINGS[b.kind].name
		return plan
	var r:=Definitions.cached_recipe(b.kind,b.current_recipe)
	plan.recipe=r
	plan.changes_research=b.kind=="kiln" or r.id=="inspect_engine"
	var rules:=PackedFloat64Array([int(r.placeholder),r.duration,r.produces.size(),int(r.id=="inspect_engine"),
		r.capital.size(),r.energy])
	for i in r.requires.size():
		var req:Dictionary=r.requires[i]
		var caps:Dictionary=Definitions.BUILDING_TYPES[b.kind].capabilities
		rules.append_array(PackedFloat64Array([-1-i,DataSchema.number(caps.get(req.capability)),req.min_level, int(not req.lining.is_empty())]))
	for need in r.labour:
		rules.append_array(PackedFloat64Array([Gate.LABOUR,int(need.role=="labourer"),need.min_skill,int(not need.domain.is_empty())]))
	for emission in r.emits:
		rules.append_array(PackedFloat64Array([Gate.EMISSION,int(emission.must_be_captured),0,0]))
	for entry in r.consumes+r.produces:
		rules.append_array(PackedFloat64Array([Gate.GOODS,int(Definitions.GOODS.has(entry.good)),0,0]))
	for output in r.produces:
		if output.good in ["tool","iron","steel"]: plan.changes_research=true
	if not _gates.has(b.kind): _gates[b.kind]={}
	var gates:Dictionary=_gates[b.kind]
	var prior:Array=gates.get(b.current_recipe,[])
	if not prior.is_empty() and prior[0]==rules:
		plan.gate=prior[1]
	else:
		var t:=Time.get_ticks_usec() if w._profile!=null else 0
		plan.gate=w._core.engine.recipe_eligibility(b.kind,b.current_recipe,rules)
		if w._profile!=null: w._profile.cross(&"eligibility",t,rules.size()*8,4)
		gates[b.current_recipe]=[rules,plan.gate]
	plan.status="Requires capability: "+r.requires[-1-plan.gate].capability if plan.gate<0 else BLOCKED[plan.gate]
	return plan

func visit_all(w:WorldState,ordered:Array) -> void:
	for b:BuildingData in ordered: visit(w,b)
	finish(w)

func visit(w:WorldState,b:BuildingData) -> void:
	if b.under_construction or b.stats.has("robot_grade") or b.stats.has("process_owner") or (w.industry.reservations!=null and w.industry.reservations.get(b.id,{}).has("owner")):
		w._production_tick(b)
		return
	if not _plans.has(b.kind): _plans[b.kind]={}
	var choices:Dictionary=_plans[b.kind]
	var plan:Plan=choices.get(b.current_recipe)
	if plan==null:
		plan=_plan(w,b)
		choices[b.current_recipe]=plan
	if plan.special:
		w._production_tick(b)
		return
	if not w.usable_building(b): b.status="Unavailable"; return
	if not plan.prototype.is_empty(): b.status=plan.prototype; return
	# Research unlocks are monotonic within this pass except for the
	# single-use engine inspection. A pending completion may open a gate.
	if not plan.unlocked:
		if not w.recipe_unlocked(b.current_recipe):
			if research_dirty: flush(w)
			if not w.recipe_unlocked(b.current_recipe): b.status="Research required"; return
		plan.unlocked=b.current_recipe!="inspect_engine"
	if plan.gate==Gate.EMPTY: b.status=plan.status; return
	if b.mode!="production": b.status="Research mode pending"; return
	if plan.gate!=Gate.READY: b.status=plan.status; return
	queue(w,b,plan.recipe,plan)

func owns_progress(key:int,value:float) -> bool:
	var site:Site=_sites.get(key)
	return site!=null and site.generation==_generation and site.progress==value

func _token(name:String) -> int:
	if not _ids.has(name):
		_ids[name]=_tokens.size()
		_tokens.append(name)
	return _ids[name]

func _catalogue(stock:Dictionary) -> void:
	var keys:=stock.keys()
	if _layout==keys: return
	_layout=keys
	_catalogue_generation+=1
	_specs.clear()

func begin(w) -> void:
	_plans.clear()
	_verify_workers=w._profile!=null and w._profile.get("verify_workers")==true
	_detail=w._profile.get("detail") if w._profile!=null else null
	_catalogue(w.stock)
	_generation+=1
	_visited=0
	batching=true

func finish(w) -> void:
	flush(w)
	# Every retained site was observed on the common path.
	if _visited!=_sites.size():
		for key in _sites.keys():
			if _sites[key].generation!=_generation:
				_sites.erase(key)
				_retired.append(key)
	_detail=null
	batching=false

func _register(w,b:BuildingData,r:Dictionary) -> Dictionary:
	var key:=[b.kind,r.id]
	var prev:Dictionary=_specs.get(key,{})
	if not prev.is_empty() and is_same(prev.source,r): return prev
	var header:=PackedFloat64Array([r.duration,int(b.kind=="garden_g4"),r.tooling_min_grade,
		r.remembered_yield,r.learning_runs if r.remembered else 0])
	var curve:Array=r.efficiency_curve.duplicate()
	curve.sort_custom(func(a,b): return a.runs<b.runs)
	for point in curve:
		header.append(point.runs)
		header.append(point.multiplier)
	var inputs:=PackedFloat64Array()
	var lines:=PackedFloat64Array()
	var outputs:=PackedFloat64Array()
	var goods:={}
	for e in r.consumes:
		if not goods.has(e.good): goods[e.good]=goods.size()
		lines.append_array(PackedFloat64Array([goods[e.good],e.get("min_grade",1),e.get("max_grade",0),e.qty,
			int(e.optional),e.get("optional_penalty",1.0)]))
	var sorted:=_layout.duplicate()
	if not sorted.has("molten_hematite"): sorted.append("molten_hematite")
	sorted.sort_custom(func(a,b): return Inventory.grade(a)<Inventory.grade(b))
	for name in sorted:
		var good:=Inventory.good(name)
		if not goods.has(good): continue
		var source:=Store.GLOBAL
		if good=="water": source=Store.WATER
		elif name=="molten_hematite": source=Store.MOLTEN
		elif good=="engine" and r.id=="inspect_engine": source=Store.INSPECT
		inputs.append_array(PackedFloat64Array([_token(name),goods[good],Inventory.grade(name),source]))
	for e in r.produces:
		var target:=Store.GLOBAL
		match e.good:
			"steam": target=Store.STEAM
			"hot_water": target=Store.HOT
			"molten_hematite","motorised_cart","wheelbarrow": target=Store.EXTERNAL
			"water": if b.kind=="pump": target=Store.EXTERNAL
		outputs.append_array(PackedFloat64Array([_token(Inventory.key(e.good,e.grade)),e.qty,target]))
	var labour:=PackedFloat64Array([1 if r.id=="inspect_engine" else (2 if r.id in ["preheat_hematite","cast_hematite"] else 0)])
	var domains:Array[String]=[]
	for need in r.labour:
		if need.min_skill<=0 or need.domain.is_empty(): continue
		domains.append(need.domain)
		labour.append(need.min_skill)
	var t:=Time.get_ticks_usec() if w._profile!=null else 0
	var id:int=w._core.engine.register_recipe(header,inputs,lines,outputs,labour)
	if w._profile!=null: w._profile.cross(&"register_recipe",t,8*(header.size()+inputs.size()+lines.size()+outputs.size()+labour.size()),4)
	assert(id>=0)
	var registered:={"source":r,"id":id,"domains":domains,"metallurgy":labour[0]==2}
	_specs[key]=registered
	return registered

# The native order owns the qualified worker indices and rate. This
# adapter remembers which inputs produced it, so stationary crews skip
# stand lookups, skill normalization and tool checks on subsequent ticks.
class CrewInputs:
	var building:int
	var revision:int
	var spec:int
	var walls:Array
	var workers:Array=[]
	var values:Array=[]

	func matches(b:BuildingData,id:int,crew:Array) -> bool:
		if id!=spec or building!=b.get_instance_id() or revision!=b._snapshot_revision or walls!=b.walled_out or workers.size()!=crew.size(): return false
		for i in crew.size():
			var s:SettlerData=crew[i]
			var prior:Array=workers[i]
			# Assignment, ID, job, service, eating, indoors and tools all
			# bump the scalar revision. Nested and motion inputs need guards.
			if prior[0]!=s.get_instance_id() or prior[1]!=s._snapshot_revision or prior[2]!=s.health or prior[7]!=s.starving or prior[8]!=Rest.speed(s) \
					or prior[3]!=s.position or prior[4]!=s.path.is_empty() or prior[5]!=s.combat.engaged or prior[6]!=s.skills: return false
		return true

	func _init(b:BuildingData,id:int,crew:Array,inputs:Array) -> void:
		building=b.get_instance_id()
		revision=b._snapshot_revision
		spec=id
		walls=b.walled_out.duplicate()
		for s:SettlerData in crew:
			workers.append([s.get_instance_id(),s._snapshot_revision,s.health,s.position,s.path.is_empty(),s.combat.engaged,s.skills.duplicate(true),s.starving,Rest.speed(s)])
		values=inputs

var _verify_workers:=false

func _worker_inputs(w,b:BuildingData,r:Dictionary,spec:Dictionary,crew:Array) -> Array:
	var row:=[]
	for s:SettlerData in crew:
		var facts:=0
		if s.workplace_id==b.id: facts|=Worker.ASSIGNED
		if not s.need_task.is_empty(): facts|=Worker.SERVICE
		if s.eating: facts|=Worker.EATING
		if s.combat.engaged: facts|=Worker.COMBAT
		if s.id==1: facts|=Worker.ADA
		if facts&Worker.ASSIGNED and not (facts&(Worker.SERVICE|Worker.EATING|Worker.COMBAT)) and w.at_building(s,b):
			facts|=Worker.PRESENT
			if spec.metallurgy and DataSchema.number(s.skills.get("metallurgy"))>=1: facts|=Worker.METALLURGY
		row.append(facts)
		row.append(s.tool_grade if s.basic_tool else 0)
		# Pass the full rank-adjusted speed. Leave the legacy binary boost bit clear.
		row.append(Skills.speed(s,r.knowledge_domain))
		for domain in spec.domains: row.append(Skills.level(s,domain))
	return row

func queue(w:WorldState,b:BuildingData,r:Dictionary,plan:Plan=null) -> void:
	if _detail!=null: _detail.production(&"order_inputs")
	if not batching: _catalogue(w.stock)
	var spec:Dictionary
	if plan==null: spec=_register(w,b,r)
	else:
		if plan.catalogue!=_catalogue_generation:
			plan.registration=_register(w,b,r)
			plan.catalogue=_catalogue_generation
		spec=plan.registration
	var crew:Array=w.workplace_candidates(b.id)
	var key:=b.get_instance_id()
	var site:Site=_sites.get(key)
	if site==null:
		site=Site.new()
		_sites[key]=site
	if site.generation!=_generation: _visited+=1
	site.generation=_generation
	if _detail!=null:
		_detail.queued+=1
		_detail.candidates+=crew.size()
		_detail.production(&"attendance_and_skills")
	var same_crew:bool=site.spec==spec.id
	if crew.is_empty():
		same_crew=same_crew and site.inputs==null
		site.inputs=null
	elif same_crew and site.inputs!=null and site.inputs.matches(b,spec.id,crew):
		if _verify_workers: assert(site.inputs.values==_worker_inputs(w,b,r,spec,crew),"Stale worker input at site %s"%b.id)
		if _detail!=null: _detail.reused_workers+=crew.size()
	else:
		var inputs:=_worker_inputs(w,b,r,spec,crew)
		same_crew=same_crew and site.inputs!=null and site.inputs.values==inputs
		site.inputs=CrewInputs.new(b,spec.id,crew,inputs)
	if _detail!=null: _detail.production(&"compare_and_pack")
	# Keep the site and its qualified indices across frames. Compare mutable
	# counters and nested buffers even if their containing object is unchanged.
	var counts:Variant=b.stats.get("recipe_runs")
	var completed:=int(DataSchema.number(counts.get(r.id))) if counts is Dictionary else 0
	if not same_crew or site.progress!=b.progress or site.condition!=b.condition or site.runs!=completed or site.buffers!=b.inventory_buffers or b.kind=="boiler":
		_refresh_order(b,site,spec,crew,same_crew,completed)
	site.building=b
	site.recipe=r
	site.crew=crew
	# Restore a status overwritten by a script, a temporary closure or a
	# previous order. Rust may omit this site if the block still holds.
	if not site.blocked.is_empty() and b.status!=site.blocked: b.status=site.blocked
	_order.append(key)
	_pending.append(site)
	if plan!=null:
		if plan.changes_research: research_dirty=true
	else:
		if b.kind=="kiln" or r.id=="inspect_engine": research_dirty=true
		for output in r.produces:
			if output.good in ["tool","iron","steel"]: research_dirty=true
	if _detail!=null: _detail.production(&"site_checks_and_special_cases")
	# Connected pumps can replenish another site's local input this minute.
	if not batching or r.id=="inspect_engine" or (b.kind=="pump" and (w.industry.dirty or not w.industry.links.get(b.id,{}).is_empty())):
		flush(w)

func _refresh_order(b:BuildingData,site:Site,spec:Dictionary,crew:Array,same_crew:bool,completed:int) -> void:
	var steam:=INF
	var hot:=INF
	if b.kind=="boiler":
		for port in Definitions.BUILDING_TYPES.boiler.ports:
			if port.id=="steam_out": steam=port.storage_capacity-Inventory.quantity(b.inventory_buffers,"steam")
			if port.id=="hot_water_out": hot=port.storage_capacity-Inventory.quantity(b.inventory_buffers,"hot_water")
	var water:=DataSchema.number(b.inventory_buffers.get("water")) if b.kind in Definitions.GARDENS else 0.0
	var molten:=DataSchema.number(b.inventory_buffers.get("molten_hematite"))
	if site.buffers!=b.inventory_buffers: site.buffers=b.inventory_buffers.duplicate(true)
	if not same_crew or site.progress!=b.progress or site.condition!=b.condition or site.runs!=completed or site.water!=water or site.molten!=molten or site.steam!=steam or site.hot!=hot:
		if _detail!=null:
			_detail.changed_orders+=1
			if same_crew: _detail.header_edits+=1
		_jobs.append(-1-_order.size() if same_crew else _order.size())
		_jobs.append_array(PackedFloat64Array([spec.id,b.condition,b.progress,completed,_token("water"),water,molten,steam,hot,crew.size()]))
		if not same_crew and site.inputs!=null: _jobs.append_array(PackedFloat64Array(site.inputs.values))
		if site.spec!=spec.id: site.active_count=-1
		site.spec=spec.id
		site.condition=b.condition
		site.runs=completed
		site.water=water
		site.molten=molten
		site.steam=steam
		site.hot=hot

func flush(w:WorldState) -> void:
	if _pending.is_empty(): return
	if _detail!=null: _detail.production(&"stock_reconciliation")
	var balances:=PackedFloat64Array()
	# Rust carries committed balances forward. Reconcile external producers,
	# commands and withdrawals once, at the same ordered flush boundary.
	for token in _tokens.size():
		var actual:=DataSchema.number(w.stock.get(_tokens[token]))
		if token==_expected.size(): _expected.append(actual)
		elif _expected[token]==actual: continue
		else: _expected[token]=actual
		balances.append(token)
		balances.append(actual)
	# Exact comparison covers reorders, priority changes and partial flushes.
	var sequence:=PackedInt64Array()
	if _last_order!=_order:
		_last_order=_order
		sequence=_order
	var t:=Time.get_ticks_usec() if w._profile!=null else 0
	if _detail!=null: _detail.production(&"native_ledger")
	var result:PackedFloat64Array=w._core.engine.advance_sites(Definitions.TICK,sequence,balances,_jobs,_retired)
	if _detail!=null: _detail.production(&"apply_workers_and_status")
	if w._profile!=null: w._profile.cross(&"produce",t,8+8*(sequence.size()+balances.size()+_jobs.size()+_retired.size()),8*result.size())
	var i:=0
	var cursor:=0
	while cursor<_pending.size():
		var status:=int(result[i])
		i+=1
		if status>5:
			cursor+=status-5
			continue
		var site:=_pending[cursor]
		cursor+=1
		var b:=site.building
		var recipe:=site.recipe
		if status==1 or status==2:
			site.progress=result[i]
		b.progress=site.progress
		if status<=0:
			if status==0: b.status=w._worker_status(recipe)
			else:
				var missing:Dictionary=recipe.consumes[-status-1]
				b.status="Needs "+str(missing.good)+" G"+str(missing.get("min_grade",1))
			site.blocked=b.status
			continue
		if status>=3:
			b.status="Steam buffer full · select hot water" if status==3 else "Hot water buffer full · extend the hot water pipe or select steam"
			site.blocked=b.status
			continue
		site.blocked=""
		var count:=int(result[i+1])
		i+=2
		for j in count:
			var worker:SettlerData=site.crew[int(result[i])]
			i+=1
			w._work_recipe(worker,b,recipe)
		b.note_recipe_work()
		if b.kind=="kiln": w.research.record("kiln_seconds",int(Definitions.TICK))
		if site.active_count!=count:
			site.working="Producing · automated" if b.kind=="garden_g4" else "Producing · %d worker%s"%[count,"s" if count>1 else ""]
			site.active_count=count
		b.status=site.working
		if status==1: continue
		if _detail!=null:
			_detail.completions+=1
			_detail.production(&"apply_completions")
		var previous_runs:=site.runs
		site.runs+=1
		var inputs:={}
		var piped:=site.water
		var deductions:=int(result[i])
		i+=1
		for j in deductions:
			var index:=int(result[i])
			var token:String=_tokens[index]
			var amount:=result[i+1]
			var local:=result[i+2]
			var after:=result[i+3]
			i+=4
			inputs[token]=amount
			var good:=Inventory.good(token)
			if good=="engine" and recipe.id=="inspect_engine": continue
			if good=="water":
				if local>0:
					piped-=local
					b.inventory_buffers.water=piped
					w.GoodsAccounting.record(w,good,0,local)
				if amount>local:
					w.Water.consume_stock(w,amount-local,after)
					_expected[_ids.water]=after
			else:
				if good=="molten_hematite": b.inventory_buffers[token]=after
				else:
					w.stock[token]=after
					_expected[index]=after
				w.GoodsAccounting.record(w,good,0,amount,Inventory.grade(token))
		if recipe.id=="inspect_engine": w.research.record("engines_inspected",1)
		for entry in recipe.produces:
			w._deliver_product(b,entry,result[i],result[i+1])
			if entry.good not in ["steam","hot_water","molten_hematite","motorised_cart","wheelbarrow"] and not (entry.good=="water" and b.kind=="pump"):
				_expected[_ids[Inventory.key(entry.good,entry.grade)]]=result[i+1]
			i+=2
		w._finish_batch(b,recipe,previous_runs,inputs)
		if _detail!=null: _detail.production(&"apply_workers_and_status")
	assert(i==result.size() and cursor==_pending.size())
	_pending.clear()
	_order=PackedInt64Array()
	_retired.clear()
	_jobs.clear()
	research_dirty=false
	if _layout.size()!=w.stock.size(): _catalogue(w.stock)
	if _detail!=null: _detail.production(&"site_checks_and_special_cases")
