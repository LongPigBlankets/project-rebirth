extends RefCounted
const Casting=preload("res://scripts/refinery_casting.gd")
## Factory cassettes face +X in their authored pose. Turbine blocks face -X.
const Dispatch=preload("res://scripts/manufacturing_dispatch.gd")
const Bays=preload("res://scripts/gas_turbine_bays.gd")
const Skills=preload("res://scripts/skill_progression.gd")
const Construction=preload("res://scripts/construction.gd")

# The imported templates are both WN. Turning a template to face west
# also reverses its end. Mirror the depth on the other diagonal only.
static func mirror_depth(bay:String) -> bool:
	return bay in ["WS","EN"]

static func layout(core,bay:String) -> Dictionary:
	var site:=Bays.layout(core,bay)
	site.rotation=(site.rotation+2)%4
	return site

static func process_host(kind:String) -> String:
	if kind in Definitions.CHEMICAL_ATTACHMENTS: return "Chemical Plant"
	if kind in Definitions.POLYMER_ATTACHMENTS: return "Polymer Works"
	if kind in Definitions.REFINERY_ATTACHMENTS: return "Petroleum Refinery"
	return "Petrochemical Plant"

static func options(core_kind:String) -> Array:
	if core_kind in Definitions.CHEMICAL_PLANTS: return Definitions.CHEMICAL_ATTACHMENTS
	if core_kind in Definitions.POLYMER_WORKS: return Definitions.POLYMER_ATTACHMENTS
	if core_kind in Definitions.PETROLEUM_REFINERIES: return Definitions.REFINERY_ATTACHMENTS
	if core_kind in Definitions.PETROCHEMICAL_PLANTS: return Definitions.PETROCHEMICAL_ATTACHMENTS
	if core_kind in Definitions.METAL_REFINERIES: return Definitions.METAL_ATTACHMENTS
	if core_kind in Definitions.MANUFACTURING_CORES: return Definitions.FACTORY_ATTACHMENTS
	return []

static func recovery(world,core):
	if core==null or core.kind not in Definitions.POLYMER_WORKS: return null
	for b in world.buildings:
		if b.kind==Definitions.POLYMER_HEAT and b.stats.get("refinery_core",-1)==core.id: return b
	return null

static func mount(world,tile:Vector2i,rotation:int,kind:String) -> Dictionary:
	var metal:=kind in Definitions.METAL_ATTACHMENTS
	for core in world.buildings:
		if kind not in options(core.kind) or core.under_construction or core.stats.has("derelict"): continue
		if kind==Definitions.POLYMER_HEAT and recovery(world,core)!=null: continue
		for bay in Bays.BAYS:
			if metal and Definitions.Catalog.METAL_BAYS[bay]!=kind: continue
			var site:=layout(core,bay)
			if site.tile==tile and site.rotation==rotation:
				if metal or kind in Definitions.PROCESS_ATTACHMENTS: return {"refinery_core":core.id,"bay":bay}
				return {"manufacturing_core":core.id,"bay":bay}
	return {}

static func blocks(world,id:int) -> Dictionary:
	var result:={}
	for b in world.buildings:
		if b.kind in Definitions.JOB_ATTACHMENTS and b.stats.get("refinery_core",b.stats.get("manufacturing_core",-1))==id:
			result[b.stats.bay]=b
	return result

static func matches(recipe:Dictionary,kind:String) -> bool:
	if kind in Definitions.CHEMICAL_ATTACHMENTS: return recipe.production.get("chemical_specialist","")==kind
	if kind in Definitions.POLYMER_ATTACHMENTS: return recipe.production.get("polymer_specialist","")==kind
	if kind in Definitions.OIL_ATTACHMENTS: return recipe.production.get("specialist","")==kind
	var machine:String=recipe.building_type.get_slice("_g",0)
	if kind in Definitions.METAL_ATTACHMENTS or kind in Definitions.METAL_REFINERIES:
		return recipe.id in Definitions.BUILDING_TYPES[kind].allowed_recipes
	if kind==Definitions.FORMING_DRAWING: return machine in ["press","drawing_extrusion"]
	if kind==Definitions.MACHINING: return machine in ["machine_tool","joining"] and recipe.building_type!="machine_tool_g1" # That one saws logs.
	if machine!="assembly": return false
	if recipe.product_family in ["lighting","battery","electrical_components","transformer"]:
		return kind==Definitions.POWER_ELECTRICS
	if recipe.product_family in ["computers","personal_electronics","integrated_electronics"]:
		return kind==Definitions.ELECTRONICS_ASSEMBLY
	if recipe.product_family in ["industrial_robots","agri_forestry_robots","medical_robots","medical_imaging_equipment"]:
		return kind==Definitions.ROBOTICS_AUTOMATION
	return kind==Definitions.MECHANICAL_ASSEMBLY

static func select_second(world,b,id:String) -> bool:
	if b.kind not in Definitions.DUAL_JOB_SITES: return false
	if id!="" and (id not in Definitions.BUILDING_TYPES[b.kind].allowed_recipes or not world.recipe_unlocked(id)): return false
	if b.stats.get("second_recipe","")==id: return true
	b.stats.erase("second_progress")
	if id=="": b.stats.erase("second_recipe")
	else: b.stats.second_recipe=id
	return true

static func tick(world,b) -> void:
	b.operation_working=false
	if b.kind in Definitions.METAL_REFINERIES: b.stats.erase("casting_lanes")
	if b.kind in Casting.HOT_BAYS:
		b.stats.erase("returning_metal")
		b.stats.erase("iron_feed")
	if not world.usable_building(b) or b.mode!="production":
		b.status="Unavailable"
		return
	var core=Dispatch.owner(world,b)
	if not world.usable_building(core) or core.mode!="production" or core.stats.has("derelict"):
		if b.kind in Definitions.PROCESS_ATTACHMENTS:
			b.status="Waiting for the "+process_host(b.kind)
			return
		b.status="Waiting for the metal refinery" if b.kind in Definitions.METAL_ATTACHMENTS else "Waiting for the manufacturing core"
		return
	if b.kind in Casting.HOT_BAYS and Casting.port(core,b)=="":
		b.status="Molten return disconnected"
		return
	var destination:=Dispatch.target(world,b,core)
	if destination.has("blocked"):
		b.status=destination.blocked+" blocked"
		return
	var jobs:=[Definitions.cached_recipe(b.kind,b.current_recipe)]
	if b.kind in Definitions.DUAL_JOB_SITES and b.stats.has("second_recipe"): jobs.append(Definitions.cached_recipe(b.kind,b.stats.second_recipe))
	var ready:=[]
	var crews:=[[],[]]
	var status:=[]
	for r in jobs:
		var ok:bool=not r.placeholder and world.recipe_unlocked(r.id)
		var issue:="Research required" if not ok else ""
		if ok and jobs.size()>1:
			var plan:Dictionary=world.Production.plan(world,b,r)
			if not plan.ok: issue="Needs "+str(plan.missing)
		ready.append(issue.is_empty())
		status.append(issue)
	# A settler can operate one line only. A blocked job releases its crew.
	for s in world.workplace_candidates(b.id):
		if s.workplace_id!=b.id or not s.need_task.is_empty() or s.eating or s.combat.engaged or not world.at_building(s,b): continue
		var slot:=-1
		for i in jobs.size():
			if ready[i] and Skills.qualified(s,jobs[i]) and (slot<0 or crews[i].size()<crews[slot].size()): slot=i
		if slot>=0: crews[slot].append(s)
	for i in jobs.size():
		if not ready[i]: continue
		# The TL5 tray has its own 100 crude/h rating on either host grade.
		var rate:=1.0 if b.kind==Definitions.FRACTIONATING_TRAY else float(Definitions.BUILDING_TYPES[core.kind].grade)
		if matches(jobs[i],b.kind): rate*=1.5
		# Re-plan at dispatch so two simultaneous completions cannot spend the same stock.
		world.Production.run_order(world,b,jobs[i],crews[i],rate,i==1)
		status[i]=b.status
	b.status=status[0] if jobs.size()==1 else "1 · %s  /  2 · %s"%status

static func melt_summary(world,b) -> String:
	var core=Dispatch.owner(world,b)
	if core==null: return "Refinery disconnected"
	var stored:=PackedStringArray()
	for token in core.inventory_buffers:
		var good:String=world.Inventory.good(token)
		if not good.begins_with("molten_") or core.inventory_buffers[token]<=0: continue
		stored.append("%s G%d × %s"%[Definitions.GOODS[good].name,world.Inventory.grade(token),str(core.inventory_buffers[token])])
	var fitted:=Casting.links(world,core)
	var feed:=PackedStringArray()
	for bay in fitted: feed.append(Definitions.BUILDINGS[Definitions.Catalog.METAL_BAYS[bay]].name)
	var layout:="Casting chambers and cooling baths · "+" + ".join(feed) if not feed.is_empty() else "Standard refinery · fit Smelting or Alloying to open the casting wing"
	return layout+"\nLiquid metal in this refinery · "+("Empty" if stored.is_empty() else "  /  ".join(stored))

static func panel(ui,b) -> void:
	Dispatch.panel(ui,b)
	if b.kind==Definitions.FRACTIONATING_TRAY:
		ui._hint(ui.inspector,"One target at a time. Both refinery grades process 100 crude per hour at base speed. Each batch uses 0.3 MWh. Recover sulphur and ammonia from the sour water.")
		ui._button(ui.inspector,"Inspect Petroleum Refinery",ui._select.bind("building",int(b.stats.refinery_core)))
		return
	if b.kind in Definitions.PETROLEUM_REFINERIES:
		ui._hint(ui.inspector,"Standard bays run two jobs with a 50% specialist bonus. Each TL5 Advanced Fractionating Tray runs one exclusive loop instead. Choose heavy, medium or light.")
	elif b.kind in Definitions.POLYMER_WORKS:
		ui._hint(ui.inspector,"Production bays add two jobs each. Specialists run 50% faster. One Heat Recovery bay can cut plant heat and electricity by 25% instead.")
	elif b.kind in Definitions.PROCESS_CORES:
		ui._hint(ui.inspector,"Each attachment adds two jobs. Matching jobs run 50% faster in that attachment. You can fit the same type more than once.")
	if b.kind in Definitions.METAL_REFINERIES or b.kind in Definitions.METAL_ATTACHMENTS:
		ui.building_facts.melt=ui._paragraph(ui.inspector,melt_summary(ui.state,b))
		if b.kind in Definitions.METAL_REFINERIES:
			ui._hint(ui.inspector,"Choose a cast and cool job for each solid output. Leave molten iron uncast to feed the Alloying Chamber directly.")
	var allowed:Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
	var selected:String=b.stats.get("second_recipe","")
	ui._label(ui.inspector,"JOB 2",13,ui.GOLD)
	ui._hint(ui.inspector,"Workers split between active jobs. Each job needs its own operator.")
	var search:=LineEdit.new()
	search.name="SecondRecipeSearch"
	search.placeholder_text="Search second job"
	search.clear_button_enabled=true
	ui.inspector.add_child(search)
	var picker:=OptionButton.new()
	picker.name="SecondRecipePicker"
	picker.fit_to_longest_item=false
	picker.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	ui.inspector.add_child(picker)
	search.text_changed.connect(func(query:String): ui._fill_recipe_picker(picker,allowed,selected,query,b.kind))
	ui._fill_recipe_picker(picker,allowed,selected,"",b.kind)
	picker.item_selected.connect(func(index:int): change(ui,b.id,picker.get_item_metadata(index)))
	if selected!="":
		var row:=preload("res://scripts/recipe_row.gd").new()
		ui.inspector.add_child(row)
		row.refresh(ui.state,b,selected)
		ui.building_facts.second_equation=row
		ui.building_facts.second_job=ui._paragraph(ui.inspector,"")
		ui._button(ui.inspector,"Clear second job",change.bind(ui,b.id,""))
	if b.kind in Definitions.PROCESS_ATTACHMENTS:
		var title:=process_host(b.kind)
		ui._button(ui.inspector,"Inspect "+title,ui._select.bind("building",int(b.stats.refinery_core)))
		return
	if b.kind in Definitions.METAL_ATTACHMENTS:
		ui._button(ui.inspector,"Inspect metal refinery",ui._select.bind("building",int(b.stats.refinery_core)))
		return
	if b.kind in Definitions.FACTORY_ATTACHMENTS:
		ui._button(ui.inspector,"Inspect manufacturing core",ui._select.bind("building",int(b.stats.manufacturing_core)))
		return
	var fitted:=blocks(ui.state,b.id)
	var metal:bool=b.kind in Definitions.METAL_REFINERIES
	var category:="Refinery" if metal else "Manufacturing"
	if b.kind in Definitions.CHEMICAL_PLANTS: category="Chemical Plant"
	elif b.kind in Definitions.POLYMER_WORKS: category="Polymer Works"
	elif b.kind in Definitions.OIL_CORES: category="Refinery" if b.kind in Definitions.PETROLEUM_REFINERIES else "Petrochemical"
	var available:=options(b.kind).duplicate()
	if recovery(ui.state,b)!=null: available.erase(Definitions.POLYMER_HEAT)
	ui._label(ui.inspector,"%s attachments  ·  %d / 4"%[category,fitted.size()],15,ui.GOLD)
	if fitted.size()<4:
		for kind in available:
			if metal and fitted.has(Definitions.Catalog.METAL_BAYS.find_key(kind)): continue
			ui._goods_line(Definitions.BUILDINGS[kind].name,Construction.cost(kind))
	for bay in Bays.BAYS:
		var label:String=Bays.BAYS[bay]
		if fitted.has(bay):
			var block=fitted[bay]
			ui._button(ui.inspector,label+" · "+Definitions.BUILDINGS[block.kind].name+(" (building)" if block.under_construction else ""),ui._select.bind("building",block.id))
		else:
			for kind in ([Definitions.Catalog.METAL_BAYS[bay]] if metal else available):
				ui._button(ui.inspector,label+" · "+Definitions.BUILDINGS[kind].name+" · TL%d"%int(Definitions.BUILDING_TYPES[kind].tech_level),install.bind(ui,b.id,bay,kind))

static func change(ui,id:int,recipe:String) -> void:
	if not ui._command("second_recipe",{"building":id,"recipe":recipe}).ok: ui.message("Second job unavailable.")
	ui._show_building.call_deferred(ui.state.get_building(id))

static func install(ui,id:int,bay:String,kind:String) -> void:
	var core=ui.state.get_building(id)
	if core==null: return
	var site:=layout(core,bay)
	site.kind=kind
	var error:String=ui.state.placement_error(site.kind,site.tile,site.rotation)
	if not error.is_empty():
		ui.message(error)
		return
	var result:Dictionary=ui._command("place_building",site)
	if result.ok:
		ui.view.refresh_buildings()
		ui._select("building",result.id)
	else: ui.message("Cannot build the selected workshop here.")
