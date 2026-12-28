extends HBoxContainer
## Compact, read-only recipe equation: "10 [icon] + 2 [icon] = 1 [icon]", each good a 60 px icon with its name
## only on hover. Stock refreshes reuse cached icons/nodes.
const Icons=preload("res://scripts/good_icons.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Power=preload("res://scripts/power_network.gd")
const Oxide:=preload("res://scripts/oxide.gd")
const GREEN=Color("8cdb91")
const AMBER=Color("e5b66a")
var recipe_id: String=""
var _equation_variant: String=""
var indicator: Label
var equation: HBoxContainer
var terms: Array[Control]=[]
var quantities: Array[Label]=[]
var all_inputs_ready: bool=false

static func amount(value: float) -> String:
	return str(int(value)) if is_equal_approx(value,roundf(value)) else str(snappedf(value,0.0001))

static func grade_text(entry: Dictionary,input: bool) -> String:
	var minimum:=int(DataSchema.number(entry.get("min_grade" if input else "grade"),1))
	var maximum:=int(DataSchema.number(entry.get("max_grade")))
	var label: String=Oxide.roman(minimum) if not input or maximum==minimum else ("%s–%s"%[Oxide.roman(minimum),Oxide.roman(maximum)] if maximum>0 else Oxide.roman(minimum)+"+")
	var grade_name:=Definitions.grade_name(entry.get("good",""),minimum)
	if grade_name not in ["","Standard","G%d"%minimum,Definitions.GOODS.get(entry.get("good",""),{}).get("name","")]:
		label+=" ("+grade_name+(" or better" if input and maximum==0 else "")+")"
	return label

static func availability(world,b,recipe: Dictionary) -> Dictionary:
	var pool: Dictionary=DataSchema.dictionary(world.stock).duplicate()
	var source: String="Storage"
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if not recipe.get("production",{}).is_empty() or b.stats.has("robot_grade"):
		pool=preload("res://scripts/production_orders.gd").pool_for(world,b,recipe)
		source="Fuel reserved for this hour" if b.stats.has("gas_charge") else "Production supply"
	elif not batch.is_empty() and batch.get("recipe")==recipe.id:
		pool=DataSchema.dictionary(batch.get("inputs")).duplicate()
		source="Reserved for this batch"
	elif b.kind in Power.TRANSMISSIONS or b.kind in Power.CONSUMERS:
		pool={"mechanical_power":DataSchema.number(b.stats.get("mechanical_kw"))/1000.0}
		source="Live shaft supply · MWh per hour (not inventory)"
	elif b.kind=="process_chamber":
		pool=Modules.input_pool(world,b)
	elif b.kind in ["casting_mould","cooling"]:
		pool={}
		source="Connected "+("Process Chamber" if b.kind=="casting_mould" else "Casting Mould")
		var port: String="molten" if b.kind=="casting_mould" else "casting"
		var matches:=DataSchema.dictionary(b.stats.get("connections")) # Follows a Molten Metal Channel to its far end.
		if matches.is_empty():
			var touching:=Modules.port_matches(world,b)
			for id in touching: matches[id]=touching[id].building
		if matches.has(port):
			var upstream=world.get_building(int(matches[port]))
			if upstream!=null and upstream.enabled and upstream.hp>0 and upstream.condition>0 and upstream.mode=="production":
					pool=DataSchema.dictionary(upstream.inventory_buffers).duplicate()
	elif Modules.Coolant.basin(b.kind)>0. and (b.kind!="heat_source" or Modules.boils(b)):
		pool.water=DataSchema.number(pool.get("water"))+DataSchema.number(b.inventory_buffers.get("water"))
		source="Water inlet + storage"
	elif not Modules.is_module(b):
		# This intermediate is local to furnaces, never drawn from global stock.
		pool.molten_hematite=DataSchema.number(b.inventory_buffers.get("molten_hematite"))
		if b.kind in ["furnace","kiln"]: pool.merge(Modules.Heat.pool(world,b),true)
	if b.kind in Definitions.GAS_POWER_PLANTS:
		var bays=preload("res://scripts/gas_turbine_bays.gd")
		var batch_plan:=bays.plan(world,b,b,recipe.consumes[0].qty)
		if batch_plan.ok:
			var fuels:=[]
			for token in batch_plan.items:
				var level:=Inventory.grade(token)
				var qty:float=batch_plan.items[token]
				var entry:={"good":Inventory.good(token),"min_grade":level,"max_grade":level,"qty":qty}
				fuels.append({"entry":entry,"have":pool[token],"need":qty,"ready":true,"optional":false,"source":source})
			return {"inputs":fuels,"ready":true,"source":source,"penalty":bays.penalty(batch_plan.items)}
		source=batch_plan.missing
	var required: Array=[]
	var inputs: Array=[]
	var lines:=preload("res://scripts/process_energy.gd").inputs(world,b,recipe).duplicate()
	if (recipe.get("product_family")=="steam" or lines.any(func(t): return t.good=="steam")) and not recipe.get("production",{}).is_empty():
		lines=Modules.Thermal.adjust_inputs(b,lines)
	if b.stats.has("robot_grade"): lines.append({"good":"compute","min_grade":1,"qty":1})
	for e in lines:
		var optional: bool=e.get("optional")==true
		if not optional: required.append(e)
		var have:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		var location: String="Connected retort buffer" if e.good=="retort_gas" else source
		if e.good=="heat" and not Modules.is_module(b): location="A module against it, or hot steam"
		if e.good=="hot_water": location="Local hot water inlet · "+Modules.Thermal.summary(b)
		if e.good=="steam": location="Local steam inlet · "+Modules.Thermal.summary(b)
		if e.good.begins_with("molten_") and (b.kind in Definitions.METAL_REFINERIES or b.kind in Definitions.METAL_ATTACHMENTS):
			location="Refinery ladle + standalone production"
		if source!="Reserved for this batch" and recipe.get("production",{}).is_empty():
			if Modules.connected_input(recipe,e.good,b) and b.kind not in Power.TRANSMISSIONS and b.kind not in Power.CONSUMERS: location="Connected module buffer"
			elif e.good=="molten_hematite" and not Modules.is_module(b): location="Building buffer"
		inputs.append({"entry":e,"have":have,"need":e.qty,"ready":have>=e.qty,"optional":optional,"source":location})
	var ready:bool=Inventory.plan(pool,required).ok
	if ready and (not recipe.get("production",{}).is_empty() or b.stats.has("robot_grade")):
		var order:=preload("res://scripts/production_orders.gd")
		ready=order.plan(world,b,recipe).ok
		ready=ready and order.Fields.site_issue(world,b,recipe.production).is_empty()
		if recipe.production.get("finite",false):
			ready=ready and world.production_state.get(recipe.production.reserve,0)<recipe.production.get("limit",1)
	if b.kind in Modules.Coolant.STATIONS: ready=ready and Modules.Coolant.issue(world,b).is_empty()
	if recipe.get("id")=="pump":
		ready=ready and preload("res://scripts/underground_fields.gd").fresh_water(world,b)
	return {"inputs":inputs,"ready":ready,"source":source}

func _init() -> void:
	name="RecipeRow"
	add_theme_constant_override("separation",8)
	custom_minimum_size.y=Icons.size()+4
	size_flags_horizontal=Control.SIZE_EXPAND_FILL
	indicator=Label.new(); indicator.name="InputsReady"; indicator.text="●"
	indicator.add_theme_font_size_override("font_size",17)
	indicator.mouse_filter=Control.MOUSE_FILTER_STOP
	var scroll:=ScrollContainer.new()
	scroll.name="EquationScroll"
	scroll.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	scroll.vertical_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_AUTO
	add_child(scroll)
	equation=HBoxContainer.new(); equation.name="Equation"
	equation.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	equation.add_theme_constant_override("separation",8)
	scroll.add_child(equation)
	equation.add_child(indicator)

func symbol(text: String) -> void:
	var label:=Label.new(); label.text=text
	label.add_theme_font_size_override("font_size",20)
	equation.add_child(label)

func term(entry: Dictionary,input: bool) -> void:
	var box:=HBoxContainer.new()
	box.name=("Input_" if input else "Output_")+str(entry.good)
	box.add_theme_constant_override("separation",3)
	box.mouse_filter=Control.MOUSE_FILTER_STOP
	equation.add_child(box)
	var qty:=Label.new(); qty.text=amount(entry.qty)
	qty.add_theme_font_size_override("font_size",18)
	qty.mouse_filter=Control.MOUSE_FILTER_IGNORE
	box.add_child(qty)
	var grade:=int(DataSchema.number(entry.get("min_grade" if input else "grade"),1))
	box.add_child(Icons.process_picture(entry.good,grade))
	if grade>1: Oxide.badge(box,grade,24).mouse_filter=Control.MOUSE_FILTER_IGNORE
	box.tooltip_text="%s %s · %s per cycle (base recipe)"%[Definitions.GOODS.get(entry.good,{}).get("name",str(entry.good)),grade_text(entry,input),amount(entry.qty)]
	if entry.good in ["mechanical_power","electricity"]: box.tooltip_text+="\nMWh per game-hour at full flow; continuous power, not stored stock."
	if input: terms.append(box); quantities.append(qty)

func rebuild(recipe: Dictionary) -> void:
	for child in equation.get_children():
		if child==indicator: continue
		equation.remove_child(child); child.queue_free()
	terms.clear(); quantities.clear()
	recipe_id=recipe.id
	var inputs: Array=DataSchema.array(recipe.get("consumes"))
	var outputs: Array=DataSchema.array(recipe.get("produces"))
	if inputs.is_empty(): symbol("∅")
	for i in range(inputs.size()):
		if i>0: symbol("+")
		term(inputs[i],true)
		if inputs[i].good=="electricity" and not recipe.get("production",{}).is_empty() and recipe.duration>0:
			quantities[-1].text=amount(inputs[i].qty*3600000./recipe.duration)+" kW"
	symbol("=")
	if recipe.id=="inspect_engine":
		var knowledge:=preload("res://scripts/hud_icons.gd").badge("knowledge",Icons.size())
		knowledge.tooltip_text="Knowledge · Ada inspects the engine to unlock Motorised Cart research. The engine stays in storage."
		equation.add_child(knowledge)
	elif outputs.is_empty(): symbol("∅")
	for i in range(outputs.size()):
		if i>0: symbol("+")
		term(outputs[i],false)
	for emission in recipe.get("emits",[]):
		if emission.field=="air" and not emission.must_be_captured:
			symbol("Emits")
			term(emission,false)
			equation.get_child(-1).tooltip_text="%s × %s released into the air per batch"%[amount(emission.qty),Definitions.GOODS[emission.good].name]

func refresh(world,b,order_id:String="") -> void:
	if b==null: hide(); return
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe if order_id.is_empty() else order_id)
	visible=not recipe.placeholder
	if not visible: return
	var model:=availability(world,b,recipe)
	var variant:=""
	if not recipe.production.is_empty() and not model.has("penalty") and not b.stats.has("robot_grade"):
		var effective:Array=model.inputs.map(func(item): return item.entry)
		if effective!=recipe.consumes:
			recipe.consumes=effective
			variant=str(effective)
	if model.has("penalty"):
		recipe=recipe.duplicate(true)
		recipe.consumes=model.inputs.map(func(item): return item.entry)
		recipe.produces[0].qty*=1.-model.penalty/100.
		variant=str(recipe.consumes)
	if b.stats.has("robot_grade") or b.kind in Definitions.IRRIGATED_SITES:
		var orders:=preload("res://scripts/production_orders.gd")
		if b.stats.has("robot_grade"): recipe.consumes.append({"good":"compute","min_grade":1,"qty":1})
		var factor:=orders.yield_factor(b,recipe)
		for product in recipe.produces: product.qty*=factor
	# What a furnace or Heat Source gives off besides: Toxic Exhaust, unless the recipe names a milder one itself.
	var fumes:=Modules.Exhaust.profile(b,recipe)
	if fumes.has("toxic"): recipe.produces.append({"good":"toxic_exhaust","grade":1,"qty":fumes.toxic*recipe.duration/3600.})
	if recipe_id!=recipe.id or _equation_variant!=variant:
		_equation_variant=variant
		rebuild(recipe)
	all_inputs_ready=model.ready
	indicator.add_theme_color_override("font_color",GREEN if all_inputs_ready else AMBER)
	var summary:=PackedStringArray()
	for i in range(model.inputs.size()):
		var item: Dictionary=model.inputs[i]
		var e: Dictionary=item.entry
		var text: String="%s %s — %s/%s\n%s%s"%[Definitions.GOODS.get(e.good,{}).get("name",str(e.good)),grade_text(e,true),amount(item.have),amount(item.need),item.source," · optional" if item.optional else ""]
		if e.good=="electricity" and recipe.duration>0:
			text+="\n%s MWh per batch · %s kW at base speed"%[amount(item.need),amount(item.need*3600000./recipe.duration)]
		terms[i].tooltip_text=text
		quantities[i].add_theme_color_override("font_color",GREEN if item.ready else AMBER)
		summary.append(text)
	if recipe.production.has("retort"):
		var issue:=preload("res://scripts/retort_gas.gd").issue(world,b,recipe)
		if not issue.is_empty():
			indicator.tooltip_text=issue+"\n"+"\n".join(summary)
			return
	indicator.tooltip_text=("All required inputs available" if all_inputs_ready else "Missing recipe inputs")+"\n"+("No goods required" if summary.is_empty() else "\n".join(summary))+"\nInput readiness only; workers, research and connections may still be required."
