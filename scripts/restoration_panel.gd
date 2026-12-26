extends VBoxContainer
## Repairs, deliveries and equipment for a derelict mine or factory.
const Restoration:=preload("res://scripts/restoration.gd")
const Skills:=preload("res://scripts/skill_progression.gd")
const Icons:=preload("res://scripts/good_icons.gd")
var ui
var key:String
var building:=-1
var summary:Label
var bill:HBoxContainer
var repair:Button
var crew:Button
var progress:ProgressBar
var modules:VBoxContainer
var search_box:VBoxContainer
var scouts:OptionButton
var delivery_box:VBoxContainer
var needed:HBoxContainer
var stored:HBoxContainer
var vehicles:OptionButton
var carriers:OptionButton
var seen:Dictionary={}

func order(action:String,args:Dictionary) -> void:
	args.yard=key
	var response:Dictionary=ui._command(action,args)
	ui.message(response.message)
	ui._refresh_summary()
	refresh()

func picker(parent:Node,label:String) -> OptionButton:
	var pick:=OptionButton.new()
	pick.name=label
	pick.fit_to_longest_item=false
	parent.add_child(pick)
	return pick

func section(label:String,heading:String) -> VBoxContainer:
	var box:=VBoxContainer.new()
	box.name=label
	box.add_theme_constant_override("separation",8)
	add_child(box)
	ui._label(box,heading,14,ui.GOLD)
	return box

func row(parent:Node) -> HBoxContainer:
	var line:=HBoxContainer.new()
	parent.add_child(line)
	return line

## Icons only, with the names on hover. Rebuilt when the amounts change.
func goods(line:HBoxContainer,amounts:Dictionary) -> void:
	if line.get_meta("amounts",{"":0})==amounts: return
	line.set_meta("amounts",amounts)
	for child in line.get_children():
		line.remove_child(child)
		child.queue_free()
	if amounts.is_empty(): return
	var icons:=Icons.sum(amounts,true)
	icons.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	line.add_child(icons)

func build(owner_ui,site:String,id:int=-1) -> void:
	ui=owner_ui
	key=site
	building=id
	name="Restoration"
	add_theme_constant_override("separation",10)
	var spec:Dictionary=Restoration.SITES[key]
	ui._label(self,spec.title.to_upper(),18,ui.GOLD)
	summary=ui._label(self,"",15)
	summary.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	ui.live_details=summary
	if spec.hours==0:
		ui._hint(self,"Bring the parts and 1 set of construction equipment here, then press Repair. The repair needs %s and is finished as soon as they arrive. The equipment stays in the yard."%Restoration.requirement(spec))
	elif spec.has("near"):
		ui._hint(self,"The repair needs %s, with 1 welding kit and 1 set of construction equipment on site. Search the equipment shed for both. The equipment returns to the yard afterwards. The crew camps here until the repair is done, with meals from Storage."%Restoration.requirement(spec))
		ui._hint(self,"This chamber comes with a small lance and a small flue: enough for 3 Molten Steel an hour. Ventilation with an Exhaust raises that to 6, and an Injection Lance with a Carbon Source lets it reach 12, given the iron of two furnaces.")
	else:
		ui._hint(self,"Each repair needs %s, with 2 welding kits and 1 set of construction equipment on site. Mine shafts and quarries also need mining equipment. Equipment returns to the yard afterwards. Crews and later operators take meals from Storage and camp on site overnight."%Restoration.requirement(spec))
	if building>=0:
		var box:=section("Module",ui.state.get_building(building).display_name.to_upper())
		bill=row(box)
		progress=ProgressBar.new()
		progress.name="RepairProgress"
		box.add_child(progress)
		repair=ui._button(box,"Repair",func(): order("restore_module",{"building":building}))
		repair.name="Repair"
		crew=ui._button(box,"Send nearest "+Restoration.hands(spec),func(): order("restore_crew",{"building":building}))
		crew.name="Crew"
	if spec.has("shed"):
		search_box=section("Shed","EQUIPMENT SHED")
		scouts=picker(search_box,"Scouts")
		ui._button(search_box,"Search for equipment",func(): order("yard_search",{"settler":scouts.get_selected_id()}))
	delivery_box=section("Deliveries","STILL NEEDED ON SITE")
	needed=row(delivery_box)
	vehicles=picker(delivery_box,"Vehicles")
	ui._button(delivery_box,"Deliver by vehicle",func(): order("yard_vehicle",{"cart":vehicles.get_selected_id()})).tooltip_text="Loads missing parts first if the vehicle is parked at Storage."
	carriers=picker(delivery_box,"Carriers")
	ui._button(delivery_box,"Deliver carried parts",func(): order("yard_delivery",{"settler":carriers.get_selected_id()}))
	var store:=section("Stores","IN THE YARD")
	stored=row(store)
	ui._button(store,"Load equipment onto vehicle",func(): order("yard_equipment",{"cart":vehicles.get_selected_id()})).tooltip_text="Moves idle equipment to a vehicle parked in the delivery bay."
	modules=section("Modules","MODULES")
	var parts:=Restoration.modules(ui.state,key)
	modules.visible=parts.size()>1 or building<0
	for b in parts:
		if b.id==building: continue
		var link:Button=ui._button(modules,"",func(): ui._select("building",b.id))
		link.set_meta("building",b.id)
	refresh()

func fill(pick:OptionButton,entries:Array,empty:String) -> void:
	if seen.get(pick)==entries: return
	seen[pick]=entries
	var previous:=pick.get_selected_id() if pick.selected>=0 else -1
	pick.clear()
	for entry in entries: pick.add_item(entry[1],entry[0])
	if entries.is_empty():
		pick.add_item(empty,0)
		pick.set_item_disabled(0,true)
		pick.select(0)
	elif pick.get_item_index(previous)>=0: pick.select(pick.get_item_index(previous))
	# The button that uses the choice follows it.
	pick.get_parent().get_child(pick.get_index()+1).disabled=entries.is_empty()

func refresh() -> void:
	var state=ui.state
	var yard:Dictionary=state.frontier.yards[key]
	var parts:=Restoration.modules(state,key)
	var fixed:=parts.filter(func(b): return not Restoration.broken(b)).size()
	summary.text="%d of %d modules repaired"%[fixed,parts.size()] if parts.size()>1 else "Damaged" if fixed==0 else "Repaired"
	if building>=0:
		var b=state.get_building(building)
		if b==null: return
		var waiting:=Restoration.derelict(b)
		if not waiting: summary.text=b.status
		var amounts:Dictionary=Restoration.module(b).bill.duplicate()
		amounts.merge(Restoration.equipment(Restoration.module(b)))
		goods(bill,amounts)
		progress.visible=not waiting
		progress.max_value=Restoration.duration(b)
		progress.value=b.construction_progress
		var short:=Restoration.shortfall(state,key,building)
		repair.visible=waiting
		var spec:Dictionary=Restoration.SITES[key]
		var able:=Restoration.candidates(state,spec)
		var gaps:=short.map(func(line): return "%d %s"%[line.qty,Icons.name_of(Restoration.Inventory.key(line.good,line.min_grade))])
		if spec.hours==0 and able<Restoration.crew_size(spec): gaps.append("%s (you have %d)"%[Restoration.requirement(spec),able])
		repair.disabled=not gaps.is_empty()
		repair.tooltip_text="Missing: "+", ".join(gaps) if repair.disabled else "Uses the parts and borrows the equipment."
		crew.visible=not waiting
	if search_box!=null:
		search_box.visible=not yard.found
		fill(scouts,state.settlers.filter(func(s): return Skills.level(s,"survival")>0 and s.cart_id<0).map(func(s): return [s.id,"%s · %s"%[s.display_name,s.job]]),"No settler with Survival")
	var missing:={}
	for line in Restoration.shortfall(state,key): missing[Restoration.Inventory.key(line.good,line.min_grade)]=line.qty
	delivery_box.visible=not missing.is_empty()
	goods(needed,missing)
	goods(stored,yard.stores.duplicate())
	stored.get_parent().visible=not yard.stores.is_empty()
	fill(vehicles,state.frontier.carts.filter(func(c): return Restoration._staffed(c)).map(func(c): return [int(c.id),"%s · %d kg"%[state.Carts.display_name(c),roundi(state.Carts.weight(c))]]),"No vehicle with a driver")
	fill(carriers,state.settlers.filter(func(s): return s.carried_amount>0 and Restoration.room(Restoration.shortfall(state,key),Restoration.Inventory.key(s.carried_good,s.carried_grade))>0).map(func(s): return [s.id,s.display_name]),"Nobody carries a missing part")
	for link in modules.get_children():
		if not link.has_meta("building"): continue
		var b=state.get_building(link.get_meta("building"))
		var status:="Derelict" if Restoration.derelict(b) else ("%d%%"%int(100*b.construction_progress/Restoration.duration(b)) if b.under_construction else "Repaired")
		link.text="%s · %s"%[b.display_name,status]
