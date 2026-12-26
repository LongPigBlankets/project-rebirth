extends VBoxContainer
const Field=preload("res://scripts/field_expeditions.gd")
const Skills=preload("res://scripts/skill_progression.gd")
var ui
var region:int
var roster:=MenuButton.new()
var selected:=[]
var details:Label
var send:Button
var cancel:Button
var join:Button
var cache:Button
var focus:Button

func build(screen,id:int) -> void:
	ui=screen
	region=id
	name="Expedition"
	ui.inspector.add_child(self)
	ui._label(self,"EXPEDITION · SOUTHWEST",13,ui.GOLD)
	details=ui._paragraph(self,"")
	roster.text="Choose party"
	roster.get_popup().hide_on_checkable_item_selection=false
	roster.about_to_popup.connect(_populate)
	roster.get_popup().index_pressed.connect(_toggle)
	add_child(roster)
	send=ui._button(self,"Send expedition",func(): submit("send_expedition"))
	cancel=ui._button(self,"Stand down party",func(): submit("cancel_expedition"))
	join=ui._button(self,"Invite to settlement",func(): submit("field_talk","join"))
	cache=ui._button(self,"Ask about a secret cache",func(): submit("field_talk","cache"))
	focus=ui._button(self,"Focus on revealed cache",func():
		var trip:Dictionary=ui.state.frontier.expeditions[str(region)]
		ui.camera_target=Definitions.tile_center(DataSchema.vector2i_value(trip.cache_tile))
		ui.distance=35)
	refresh()

func _populate() -> void:
	var popup:=roster.get_popup()
	popup.clear()
	for s in ui.state.settlers:
		var label:="%s · Survival %d · Leadership %d · Negotiation %d"%[s.display_name,Skills.level(s,"survival"),Skills.level(s,"leadership"),Skills.level(s,"negotiation")]
		popup.add_check_item(label,s.id)
		var i:=popup.item_count-1
		popup.set_item_checked(i,s.id in selected)
		popup.set_item_disabled(i,s.id not in selected and not Field.available(ui.state,s))

func _toggle(i:int) -> void:
	var popup:=roster.get_popup()
	var id:=popup.get_item_id(i)
	if id in selected: selected.erase(id)
	else: selected.append(id)
	popup.set_item_checked(i,id in selected)
	refresh()

func submit(command:String,action:String="") -> void:
	var reply:Dictionary=ui._command(command,{"region":region,"members":selected,"action":action})
	ui.message(reply.message)
	if reply.ok: selected.clear()
	refresh()

func refresh() -> void:
	var w=ui.state
	var trip:Dictionary=w.frontier.expeditions.get(str(region),{})
	var arrived:bool=trip.get("arrived",false)
	var open:bool=arrived and not trip.has("outcome")
	roster.visible=trip.is_empty()
	send.visible=roster.visible
	cancel.visible=not trip.get("members",[]).is_empty() and not trip.has("outcome")
	join.visible=open
	cache.visible=join.visible
	focus.visible=trip.has("cache_tile")
	if trip.is_empty():
		send.disabled=selected.is_empty()
		roster.text="Choose party" if selected.is_empty() else "Party · %d selected"%selected.size()
		details.text="Send free settlers from the Valley into the Southwest. The first party to arrive earns one Negotiation success each. Bring higher-ranked companions to teach Survival and Leadership."
	elif not arrived:
		details.text="Travelling · %d members. Keep the party together until everyone reaches the Southwest."%trip.members.size()
	elif not open:
		details.text=trip.outcome
	else:
		var speaker=Field.speaker_for(w,Field.location(trip))
		details.text="Wild refugee · Expedition complete\n"
		join.disabled=speaker==null
		cache.disabled=speaker==null or Field.hidden_cache(w).is_empty()
		if speaker==null: details.text+="Bring a negotiator within 10 m."
		else:
			details.text+="%s · Negotiation L%d"%[speaker.display_name,Skills.level(speaker,"negotiation")]
			details.text+=" · %s chance\nOne request per refugee."%Skills.cooperation_label(speaker)
			if cache.disabled: details.text+=" All caches discovered."
