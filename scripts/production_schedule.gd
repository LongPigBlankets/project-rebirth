extends RefCounted
## A recipe's input decision stays valid until one of its inputs changes.
## Jobs share the decision, never the inputs. Stock is read again in priority
## order so a batch finishing earlier in this minute can block or enable another.
const Inventory=preload("res://scripts/graded_inventory.gd")
var _keys: Array=[]
var _grades: Dictionary={}
var _decisions: Dictionary={}
var _active:=false
var _runs:Dictionary={}

# Reference scheduler. The native path uses a single ordered transaction.
func due(b:BuildingData,recipe:Dictionary,workers:Array,automated:bool,now:float,process_speed:float=1.0,secondary:bool=false) -> bool:
	var progress:float=b.stats.get("second_progress",0.) if secondary else b.progress
	var slot:int=~b.id if secondary else b.id
	var key:=[b.condition,automated,process_speed,recipe.duration,recipe.knowledge_domain]
	for s:SettlerData in workers:
		key.append([s.id,s.working_speed,s.basic_tool,Skills.level(s,recipe.knowledge_domain)])
	var run:Dictionary=_runs.get(slot,{})
	if run.is_empty() or not is_same(run.recipe,recipe) or run.key!=key or run.next!=now or run.progress!=progress:
		var rate:=1.0 if automated else Skills.crew_speed(workers,recipe.knowledge_domain)
		var increment:=Definitions.TICK*rate*b.condition*process_speed
		if increment<=0: return false
		var ticks:=maxi(1,ceili((recipe.duration-0.000001-progress)/increment))
		run={"key":key,"recipe":recipe,"step":increment,"end":now+(ticks-1)*Definitions.TICK}
		_runs[slot]=run
	progress+=run.step
	if secondary: b.stats.second_progress=progress
	else: b.progress=progress
	run.progress=progress
	run.next=now+Definitions.TICK
	if now<run.end and progress<recipe.duration-0.000001: return false
	_runs.erase(slot)
	return progress>=recipe.duration-0.000001

const Skills=preload("res://scripts/skill_progression.gd")

func begin(stock: Dictionary) -> void:
	_active=true
	_refresh_grades(stock)

func _refresh_grades(stock:Dictionary) -> void:
	var keys:=stock.keys()
	if _keys==keys: return
	_keys=keys
	_grades.clear()
	_decisions.clear()
	var tokens:=keys.duplicate()
	if not stock.has("molten_hematite"): tokens.append("molten_hematite")
	# Same tie order as Inventory.plan, including legacy aliases.
	tokens.sort_custom(func(a,b): return Inventory.grade(str(a))<Inventory.grade(str(b)))
	for token in tokens:
		var good:=Inventory.good(str(token))
		if not _grades.has(good): _grades[good]=[]
		_grades[good].append(token)

func finish() -> void:
	_active=false

func inputs(stock: Dictionary,recipe: Dictionary,piped: float,molten: float) -> Dictionary:
	var standalone:=not _active
	if standalone or _keys.size()!=stock.size(): _refresh_grades(stock)
	var available: Dictionary={}
	for entry in recipe.consumes:
		for token in _grades.get(entry.good,[]):
			if token=="molten_hematite": available[token]=molten
			elif token=="water": available[token]=stock[token]+piped
			else: available[token]=stock[token]
	var last: Dictionary=_decisions.get(recipe.id,{})
	if not last.is_empty() and is_same(last.recipe,recipe) and last.stock==available:
		return last.plan
	var required: Array=[]
	var multiplier:=1.0
	for entry in recipe.consumes:
		if not entry.optional: required.append(entry)
	for entry in recipe.consumes:
		if not entry.optional: continue
		var trial:=required.duplicate()
		trial.append(entry)
		if Inventory.plan(available,trial,_grades).ok: required.append(entry)
		else: multiplier*=entry.optional_penalty
	var chosen:=Inventory.plan(available,required,_grades)
	chosen.multiplier=multiplier
	_decisions[recipe.id]={"recipe":recipe,"stock":available,"plan":chosen}
	return chosen
