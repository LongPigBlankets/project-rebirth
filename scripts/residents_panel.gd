extends VBoxContainer
## Who sleeps in a repaired apartment block.
const Restoration:=preload("res://scripts/restoration.gd")
var ui
var building:int
var heading:Label
var everyone:Button
var picker:OptionButton
var add:Button
var list:VBoxContainer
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
	heading=ui._label(self,"",14,ui.GOLD)
	ui._hint(self,"Residents walk here at 22:00 and leave at 06:00. Meals come out of Storage. Anyone more than %d m away at night sleeps where they are."%int(Restoration.REACH))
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
