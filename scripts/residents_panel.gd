extends VBoxContainer
## Who sleeps in a repaired apartment block.
const Restoration:=preload("res://scripts/restoration.gd")
const Rest:=preload("res://scripts/accommodation.gd")
var ui
var building:int
var heading:Label
var everyone:Button
var picker:OptionButton
var add:Button
var list:VBoxContainer
var heating:OptionButton
var warmth:Label
var insulate:Button
var shown:=[]
var choices:=[]

func order(action:String,args:Dictionary) -> void:
	args.building=building
	ui.message(ui._command(action,args).message)
	ui._refresh_summary()
	refresh()

func build(owner_ui,b) -> void:
	ui=owner_ui
	building=b.id
	name="Residents"
	add_theme_constant_override("separation",8)
	ui.inspector.add_child(self)
	ui._label(self,"REST",14,ui.GOLD)
	warmth=ui._label(self,"",14)
	warmth.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	heating=OptionButton.new()
	heating.name="Heating"
	heating.fit_to_longest_item=false
	heating.add_item("No heating")
	heating.set_item_metadata(0,"")
	for source in Rest.SOURCES:
		var rate:="%d kW"%roundi(Rest.SOURCES[source]*1000) if source=="electricity" else "%d per hour"%Rest.SOURCES[source]
		heating.add_item("%s · %s"%[Definitions.GOODS[source].name,rate])
		heating.set_item_metadata(heating.item_count-1,source)
	heating.item_selected.connect(func(i): order("heating",{"source":heating.get_item_metadata(i)}))
	add_child(heating)
	insulate=ui._button(self,"Insulate",func(): order("insulate",{}))
	insulate.name="Insulate"
	heading=ui._label(self,"",14,ui.GOLD)
	ui._hint(self,"Residents walk here at 22:00 and leave at 06:00. Meals come out of Storage. Anyone more than %d m away at night sleeps where they are."%int(Restoration.REACH))
	ui._hint(self,"Rest is hours slept × quality × heating. Insulation helps a little and heating a lot. Above 100% residents wake Well Rested and work 5% faster until the extra wears off. With more than 6 hours of it they work 10% faster instead, for 8 hours after waking. Fuel and power are only used while someone sleeps here.")
	everyone=ui._button(self,"Assign mine workers",func(): order("house_miners",{}))
	everyone.name="AssignMiners"
	picker=OptionButton.new()
	picker.name="Settlers"
	picker.fit_to_longest_item=false
	add_child(picker)
	add=ui._button(self,"Assign settler",func(): order("house",{"settler":picker.get_selected_id()}))
	list=VBoxContainer.new()
	list.name="List"
	add_child(list)
	refresh()

func refresh() -> void:
	var state=ui.state
	var b=state.get_building(building)
	if b==null: return
	var source:String=b.stats.get("heating","")
	for i in heating.item_count:
		if heating.get_item_metadata(i)==source and heating.selected!=i: heating.select(i)
	warmth.text="8 hours here restore %d%% of a day's rest"%roundi(100*Rest.night_share(state,b))
	if not source.is_empty() and not Rest.heated(state,b) and not b.stats.get("heat_short",false): warmth.text+=", or %d%% while heated"%roundi(100*Rest.quality(b)*Rest.SCALE*Rest.HEATED)
	if b.stats.get("heat_short",false): warmth.text+=" · no %s to heat with"%Definitions.GOODS[source].name.to_lower()
	insulate.visible=not b.stats.get("insulated",false)
	insulate.disabled=not Rest.Inventory.plan(state.stock,[{"good":"insulation","qty":Rest.INSULATION,"min_grade":1}]).ok
	insulate.tooltip_text="Takes %d insulation from Storage."%Rest.INSULATION
	var living:Array=Restoration.residents(state,b)
	var beds:int=state.Access.sleep_capacity(b)
	heading.text="RESIDENTS %d/%d"%[living.size(),beds]
	var waiting:=Restoration.miners(state,b).filter(func(s): return s.id not in living)
	everyone.text="Assign mine workers (%d)"%waiting.size() if not waiting.is_empty() else "Assign mine workers"
	everyone.disabled=waiting.is_empty() or living.size()>=beds
	everyone.tooltip_text="Every mine worker already lives here." if waiting.is_empty() else ""
	var others:Array=state.settlers.filter(func(s): return s.id not in living).map(func(s): return [s.id,"%s · %s"%[s.display_name,s.job]])
	if others!=choices:
		choices=others
		var previous:=picker.get_selected_id() if picker.selected>=0 else -1
		picker.clear()
		for entry in others: picker.add_item(entry[1],entry[0])
		if picker.get_item_index(previous)>=0: picker.select(picker.get_item_index(previous))
	add.disabled=others.is_empty() or living.size()>=beds
	if living==shown: return
	shown=living.duplicate()
	for child in list.get_children():
		list.remove_child(child)
		child.queue_free()
	for id in living:
		var s=state.get_settler(id)
		if s==null: continue
		var row:=HBoxContainer.new()
		list.add_child(row)
		var label:Label=ui._label(row,s.display_name,14)
		label.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		ui._button(row,"Move out",func(): order("evict",{"settler":id}))
