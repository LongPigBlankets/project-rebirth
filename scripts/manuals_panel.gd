extends VBoxContainer
const Books=preload("res://scripts/workshop_manuals.gd")
var picker:=OptionButton.new()
var details:Label
var move:Button
var network:Label
var displayed:Dictionary={}

func build(ui,b) -> void:
	name="WorkshopManuals"
	ui.inspector.add_child(self)
	ui._label(self,"TRAINING MANUALS",13,ui.GOLD)
	network=ui._paragraph(self,"")
	picker.fit_to_longest_item=false
	for domain in Books.SUBJECTS:
		picker.add_item(Books.subject(domain))
	picker.select(Books.SUBJECTS.find("mechanical"))
	add_child(picker)
	details=ui._paragraph(self,"")
	var id:int=b.id
	move=ui._button(self,"Host this subject here",func():
		var result:Dictionary=ui._command("host_manuals",{"building":id,"domain":Books.SUBJECTS[picker.selected]})
		ui.message(result.message)
		refresh(ui.state,ui.state.get_building(id)))
	picker.item_selected.connect(func(_index): refresh(ui.state,ui.state.get_building(id)))
	refresh(ui.state,b)

func refresh(world,b) -> void:
	if b==null: return
	network.text="Complete a level’s set for 40%% less training time within %d m. "%Books.RADIUS
	if Books.shared(world):
		network.text+="Sharing active across workshops."
	else:
		network.text+="Share across workshops at %d/%d G3+ Communications Equipment produced."%[world.production_state.get("manual_comms",0),Books.TARGET]
	var books:=Books.library(world)
	if displayed!=books:
		for index in Books.SUBJECTS.size():
			var key:String=Books.SUBJECTS[index]
			picker.set_item_text(index,"%s · %d/15"%[Books.subject(key),Books.count(books.get(key,{}))])
		displayed=books
	var domain:String=Books.SUBJECTS[picker.selected]
	var entry:Dictionary=books.get(domain,{})
	var host=world.get_building(int(entry.get("host",-1)))
	var lines:=PackedStringArray()
	for group in Books.SOURCES:
		if domain in group[0]: lines.append("Search "+group[2]+".")
	if not entry.is_empty():
		if host==null: lines.append("Awaiting a workshop")
		else:
			lines.append("Hosted here" if b.id==host.id else "Hosted at %s #%d"%[host.display_name,host.id])
			if not Books.active(host) and not Books.shared(world): lines.append("Host offline · training bonus paused")
	for rank in range(1,6):
		var missing:=PackedStringArray()
		for volume in range(1,rank+1):
			if not (int(entry.get(str(rank),0)) & (1<<(volume-1))): missing.append(str(volume))
		lines.append("L%d · %s"%[rank,"Complete" if missing.is_empty() else "Missing vol. "+", ".join(missing)])
	details.text="\n".join(lines)
	move.visible=not entry.is_empty() and (host==null or b.id!=host.id)
	move.disabled=not Books.active(b)

static func cache_label(ui,id:int) -> void:
	var found:=PackedStringArray()
	for domain in Books.SUBJECTS:
		var index:=Books.sites(ui.state,domain).find(id)
		if index<0: continue
		var entries:=Books.volumes(index)
		for rank in entries:
			found.append("%s Manual · L%s · Volume %d"%[Books.subject(domain),rank,entries[rank]])
	if found.is_empty(): return
	var label:Label=ui._paragraph(ui.inspector,"",ui.GOLD)
	label.name="ManualCache"
	label.set_meta("contents","Manuals recovered\n"+"\n".join(found))
