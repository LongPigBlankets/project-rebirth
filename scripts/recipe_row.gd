extends HBoxContainer
## Compact, read-only recipe equation: "10 [icon] + 2 [icon] = 1 [icon]", each good a 60 px icon with its name
## only on hover. Stock refreshes reuse cached icons/nodes.
const Icons=preload("res://scripts/good_icons.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Power=preload("res://scripts/power_network.gd")
const GREEN=Color("8cdb91")
const AMBER=Color("e5b66a")
var recipe_id: String=""
var indicator: Label
var equation: HBoxContainer
var terms: Array[Control]=[]
var quantities: Array[Label]=[]
var all_inputs_ready: bool=false

static func amount(value: float) -> String:
	return str(int(value)) if is_equal_approx(value,roundf(value)) else str(snappedf(value,0.001))

static func grade_text(entry: Dictionary,input: bool) -> String:
	var minimum:=int(DataSchema.number(entry.get("min_grade" if input else "grade"),1))
	var maximum:=int(DataSchema.number(entry.get("max_grade")))
	var label: String="G%d"%minimum if not input or maximum==minimum else ("G%d–%d"%[minimum,maximum] if maximum>0 else "G%d+"%minimum)
	if entry.get("good","") in ["iron","steel","molten_steel","hot_cast_steel"]:
		label+=" · "+Definitions.grade_name(entry.good,minimum)+(" or better" if input and maximum==0 else "")
	return label

static func availability(world,b,recipe: Dictionary) -> Dictionary:
	var pool: Dictionary=DataSchema.dictionary(world.stock).duplicate()
	var source: String="Storage"
	var batch:=DataSchema.dictionary(b.stats.get("industrial_batch"))
	if not batch.is_empty() and batch.get("recipe")==recipe.id:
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
		var matches:=Modules.port_matches(world,b)
		var port: String="molten" if b.kind=="casting_mould" else "casting"
		if matches.has(port):
			var upstream=world.get_building(int(matches[port].building))
			if upstream!=null and upstream.enabled and upstream.hp>0 and upstream.condition>0 and upstream.mode=="production":
					pool=DataSchema.dictionary(upstream.inventory_buffers).duplicate()
		if b.kind=="cooling":
			# Water comes from Storage, never from the Casting module's buffer.
			for token in pool.keys():
				if Inventory.good(token)=="water": pool.erase(token)
			for token in world.stock:
				if Inventory.good(token)=="water": pool[token]=world.stock[token]
	elif b.kind in Definitions.GARDENS:
		pool.water=DataSchema.number(pool.get("water"))+DataSchema.number(b.inventory_buffers.get("water"))
		source="Water inlet + storage"
	elif not Modules.is_module(b):
		# This intermediate is local to furnaces, never drawn from global stock.
		pool.molten_hematite=DataSchema.number(b.inventory_buffers.get("molten_hematite"))
	var required: Array=[]
	var inputs: Array=[]
	for e in DataSchema.array(recipe.get("consumes")):
		var optional: bool=e.get("optional")==true
		if not optional: required.append(e)
		var have:=Inventory.quantity(pool,e.good,int(e.get("min_grade",1)),int(e.get("max_grade",0)))
		var location: String=source
		if source!="Reserved for this batch":
			if b.kind=="cooling" and e.good=="water": location="Storage"
			if Definitions.building_only(e.good) and b.kind not in Power.TRANSMISSIONS and b.kind not in Power.CONSUMERS: location="Connected module buffer"
			elif e.good=="molten_hematite" and not Modules.is_module(b): location="Building buffer"
		inputs.append({"entry":e,"have":have,"need":e.qty,"ready":have>=e.qty,"optional":optional,"source":location})
	return {"inputs":inputs,"ready":Inventory.plan(pool,required).ok,"source":source}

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
	box.add_child(Icons.picture(entry.good))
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
	symbol("=")
	if recipe.id=="inspect_engine":
		var knowledge:=preload("res://scripts/hud_icons.gd").badge("knowledge",Icons.size())
		knowledge.tooltip_text="Knowledge · Ada inspects the engine to unlock Motorised Cart research. The engine stays in storage."
		equation.add_child(knowledge)
	elif outputs.is_empty(): symbol("∅")
	for i in range(outputs.size()):
		if i>0: symbol("+")
		term(outputs[i],false)

func refresh(world,b) -> void:
	if b==null: hide(); return
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	visible=not recipe.placeholder
	if not visible: return
	if recipe_id!=recipe.id: rebuild(recipe)
	var model:=availability(world,b,recipe)
	all_inputs_ready=model.ready
	indicator.add_theme_color_override("font_color",GREEN if all_inputs_ready else AMBER)
	var summary:=PackedStringArray()
	for i in range(model.inputs.size()):
		var item: Dictionary=model.inputs[i]
		var e: Dictionary=item.entry
		var text: String="%s %s — %s/%s\n%s%s"%[Definitions.GOODS.get(e.good,{}).get("name",str(e.good)),grade_text(e,true),amount(item.have),amount(item.need),item.source," · optional" if item.optional else ""]
		terms[i].tooltip_text=text
		quantities[i].add_theme_color_override("font_color",GREEN if item.ready else AMBER)
		summary.append(text)
	indicator.tooltip_text=("All required inputs available" if all_inputs_ready else "Missing recipe inputs")+"\n"+("No goods required" if summary.is_empty() else "\n".join(summary))+"\nInput readiness only; workers, research and connections may still be required."
