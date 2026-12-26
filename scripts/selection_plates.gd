extends Control
## The red oxide plates that stand around whatever is selected in the world: a building (its name,
## workers, job, facts and priority), a settler (job, needs, condition, skill and gear) or a site being
## placed (cost and placement keys). They follow the selection on screen, stay inside the free area and
## slide clear of each other. Everything longer lives in the details panel behind the ⓘ (main.gd).
const Oxide:=preload("res://scripts/oxide.gd")
const Portrait:=preload("res://scripts/oxide_portrait.gd")
const Gauge:=preload("res://scripts/oxide_gauge.gd")
const Icons:=preload("res://scripts/good_icons.gd")
const Row:=preload("res://scripts/recipe_row.gd")
const Skills:=preload("res://scripts/skill_progression.gd")
const Construction:=preload("res://scripts/construction.gd")
const Combat:=preload("res://scripts/combat_system.gd")
const Rest:=preload("res://scripts/accommodation.gd")
const GAP:=24.0
const STRIP:=7
var app
## "", "building", "settler" or "build".
var mode:=""
var subject:=-1
var site_kind:=""
## The candidate offered in the open workers plate, or -1.
var candidate:=-1
var assigning:=false
var choosing:=false
var search:=""
var strip_from:=0
## {plate, place: Callable(core, size) -> Vector2, link: which edge of the plate the line leaves}
var spots: Array=[]
var live: Dictionary={}
var signature:=""
var core:=Rect2()
var feet:=Vector2.ZERO
var filling:=0
var crew: Array=[]
var crew_of:=-1
var crew_state:=0

func setup(main) -> void:
	app=main
	name="SelectionPlates"
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_IGNORE
	hide()

func clear() -> void:
	mode=""; subject=-1; site_kind=""; signature=""
	close_lists()
	_drop()
	hide()
	_quiet()

## The selected building's own floating staff line and bar make way for its plates.
func _quiet() -> void:
	if is_instance_valid(app.view): app.view.plated_building=subject if mode=="building" else -1

func close_lists() -> bool:
	var open:=assigning or choosing
	assigning=false; choosing=false; candidate=-1; search=""
	return open

func _drop() -> void:
	filling+=1
	for spot in spots:
		remove_child(spot.plate); spot.plate.queue_free()
	spots.clear(); live.clear()

func show_building(b) -> void:
	if mode!="building" or subject!=b.id: close_lists()
	mode="building"; subject=b.id; signature=""
	show(); refresh(); _quiet()

func show_settler(s) -> void:
	if mode!="settler" or subject!=s.id: _reveal(s.id)
	mode="settler"; subject=s.id; signature=""; close_lists()
	show(); refresh(); _quiet()

func show_site(kind: String) -> void:
	mode="build"; site_kind=kind; subject=-1; signature=""; close_lists()
	show(); refresh(); _quiet()

## Rebuilds the plates when what they list has changed, and otherwise just updates their figures.
func refresh() -> void:
	if mode.is_empty() or app.state==null: return
	var now:=""
	match mode:
		"building":
			var b=app.state.get_building(subject)
			if b==null: clear(); return
			now=str([b.id,b.display_name,b.under_construction,b.current_recipe,_crew(b).map(func(s): return s.id),b.worker_capacity(),assigning,choosing,candidate,app.details_open,Icons.size()])
			if now!=signature: _drop(); signature=now; _building(b)
			_update_building(b)
		"settler":
			var s=app.state.get_settler(subject)
			if s==null: clear(); return
			now=str([s.id,s.display_name,s.workplace_id,s.job,s.skills,s.carried_good,s.carried_grade,s.carried_amount>0,s.combat.weapon,s.combat.weapon_grade,s.combat.armour_grade,strip_from,app.state.poses.size(),app.details_open,Icons.size()])
			if now!=signature: _drop(); signature=now; _settler(s)
			_update_settler(s)
		"build":
			now=str([site_kind,app.site_tile!=null,app.site_cost(),app.route_plan.get("pieces",[]).size(),app.route.size(),Icons.size()])
			if now!=signature: _drop(); signature=now; _site()
			_update_site()
	_arrange()

# ---------------------------------------------------------------- shared parts

func _plate(id: String,seed: int,place: Callable,link: String="",patches: Array=[],margin: float=10.0) -> PanelContainer:
	var plate:=PanelContainer.new()
	plate.name=id
	plate.add_theme_stylebox_override("panel",Oxide.plate(seed,margin,patches))
	plate.mouse_filter=Control.MOUSE_FILTER_STOP
	add_child(plate)
	spots.append({"plate":plate,"place":place,"link":link})
	return plate

static func plain_name(words: String) -> String:
	var expression:=RegEx.create_from_string("\\s*\\bG\\d\\b")
	return expression.sub(words,"",true).strip_edges()

func _name_line(parent: Node,grade: int,words: String,close: Callable) -> HBoxContainer:
	var line:=Oxide.row(parent,9)
	if grade>0: Oxide.badge(line,grade)
	var label:=Oxide.title(line,plain_name(words))
	label.custom_minimum_size.x=minf(label.get_combined_minimum_size().x,340)
	label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	label.tooltip_text=plain_name(words)
	return line

func _marks(line: Node,close: Callable) -> void:
	var details:=Oxide.mark(line,"info",app.hint_text(),app.toggle_details)
	details.name="DetailsMark"
	if app.details_open: details.add_theme_color_override("icon_normal_color",Oxide.MINT)
	Oxide.mark(line,"close","Close",close).name="CloseMark"

## A good on a card of chalk: its number at the top left, its picture at least 60 px, the grade in its
## black square when it is above I, and a red cross while it is missing. The name is on hover.
func _card(parent: Node,good: String,grade: int,count: String,hover: String,big: bool=false) -> Control:
	var side:=Icons.size(1.3 if big else 1.0)
	var card:=Panel.new()
	card.name="Card_"+good
	card.custom_minimum_size=Vector2(side+14,side+(22 if not count.is_empty() else 12))
	card.add_theme_stylebox_override("panel",Oxide.face(Oxide.PAPER,Color("b9b0a2")))
	card.tooltip_text=hover
	card.size_flags_vertical=Control.SIZE_SHRINK_CENTER
	parent.add_child(card)
	var picture: Control=app.HudIcons.badge("knowledge",side) if good=="knowledge" else Icons.process_picture(good,grade)
	picture.name="Picture"
	if picture is TextureRect:
		if "factor" in picture: picture.factor=1.3 if big else 1.0; picture.fit()
	picture.mouse_filter=Control.MOUSE_FILTER_IGNORE
	card.add_child(picture)
	picture.position=Vector2(7,card.custom_minimum_size.y-side-3)
	picture.size=Vector2(side,side)
	if picture is HBoxContainer: picture.scale=Vector2.ONE*side/maxf(side,picture.get_combined_minimum_size().x)
	if not count.is_empty():
		var number:=Oxide.text(card,count,17,Oxide.INK)
		number.name="Count"; number.position=Vector2(6,0); number.mouse_filter=Control.MOUSE_FILTER_IGNORE
	if grade>1:
		var badge:=Oxide.badge(card,grade,22)
		badge.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT,Control.PRESET_MODE_MINSIZE,3)
		badge.grow_horizontal=Control.GROW_DIRECTION_BEGIN; badge.grow_vertical=Control.GROW_DIRECTION_BEGIN
		badge.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var cross:=Oxide.symbol(card,"missing",26)
	cross.name="Missing"; cross.position=Vector2(card.custom_minimum_size.x-19,-7); cross.size=Vector2(26,26)
	cross.mouse_filter=Control.MOUSE_FILTER_IGNORE; cross.hide()
	return card

func _lacking(card: Control,lacking: bool) -> void:
	if card.get_node("Missing").visible==lacking: return
	card.get_node("Missing").visible=lacking
	card.get_node("Picture").modulate=Color(0.55,0.5,0.48,0.75) if lacking else Color.WHITE
	card.add_theme_stylebox_override("panel",Oxide.face(Color("80736c") if lacking else Oxide.PAPER,Color("d9d0c4") if lacking else Color("b9b0a2")))

func _fact(parent: Node,icon: String,words: String,hover: String) -> Label:
	var cell:=Oxide.column(parent,2)
	cell.alignment=BoxContainer.ALIGNMENT_CENTER
	cell.tooltip_text=hover
	var symbol:=Oxide.symbol(cell,icon,26)
	symbol.size_flags_horizontal=Control.SIZE_SHRINK_CENTER
	symbol.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var label:=Oxide.text(cell,words,15)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.custom_minimum_size.x=58
	label.mouse_filter=Control.MOUSE_FILTER_IGNORE
	return label

# ---------------------------------------------------------------- a building

## Everyone assigned to this building, also while they are away eating or asleep. Read once per
## snapshot: full settler records are only made on request.
func _crew(b) -> Array:
	if crew_state!=app.state.get_instance_id() or crew_of!=b.id:
		crew_state=app.state.get_instance_id(); crew_of=b.id
		crew=app.state.settlers.filter(func(s): return app.state.assigned_to(s,b.id))
	return crew

func _domain(b) -> String:
	if b.under_construction: return "mechanical" if b.stats.has("yard") else "construction"
	return str(Definitions.cached_recipe(b.kind,b.current_recipe).knowledge_domain)

func _building(b) -> void:
	var definition: Dictionary=Definitions.BUILDING_TYPES[b.kind]
	var heading:=_plate("NamePlate",3,func(c,s): return Vector2(c.get_center().x-s.x*0.5,c.position.y-GAP-s.y),"bottom",[],7)
	_marks(_name_line(heading,maxi(1,int(DataSchema.number(definition.get("grade"),1))),b.display_name,Callable()),app.deselect)
	if b.worker_capacity()>0: _workers(b)
	if not definition.allowed_recipes.is_empty() or b.under_construction: _job(b)
	var facts:=_plate("FactsPlate",4,func(c,s): return Vector2(c.get_center().x-s.x*0.5,c.end.y+GAP),"top",[],9)
	var stack:=Oxide.column(facts,4)
	var line:=Oxide.row(stack,14)
	line.alignment=BoxContainer.ALIGNMENT_CENTER
	var size: Vector2i=b.footprint()
	_fact(line,"grid","%d×%d"%[size.x,size.y],"Footprint · %d × %d tiles (1 tile = 2 m)"%[size.x,size.y])
	if not _domain(b).is_empty() and b.worker_capacity()>0:
		_fact(line,"star",Skills.Manuals.subject(_domain(b)),"The skill this work uses and teaches")
	live.condition=_fact(line,"wrench","","")
	# The other figures are the ones the details panel keeps (main.gd, _refresh_facts).
	for pair in [["beds","cot"],["rest","sleep"],["power","bolt"]]:
		if app.building_facts.has(pair[0]): live[pair[0]]=_fact(line,pair[1],"","")
	if not live.has("job_status"):
		live.job_status=Oxide.text(stack,"",14,Oxide.AMBER)
		live.job_status.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
		live.job_status.custom_minimum_size.x=200
		live.job_status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	var facts_plate:=facts
	var control:=_plate("PriorityPlate",6,func(c,s): return Vector2(c.get_center().x-s.x*0.5,c.end.y+GAP+facts_plate.size.y+9),"",[],10)
	var keys:=Oxide.row(control,14)
	live.steps=Gauge.make(keys,"steps",b.priority,Vector2(247,30))
	live.steps.name="PrioritySteps"
	live.steps.picked.connect(func(value): app._edit_building(b.id,"priority",value); app.building_panel.priority=value; app.building_panel.refresh_priority(); live.steps.value=value)
	var bar:=ColorRect.new(); bar.color=Color(Oxide.CHALK,0.5); bar.custom_minimum_size=Vector2(1.5,28); keys.add_child(bar)
	live.switch=Gauge.make(keys,"switch",1 if b.enabled else 0,Vector2(54,28))
	live.switch.name="EnabledSwitch"
	live.switch.picked.connect(func(value): app._edit_building(b.id,"enabled",value>0); live.switch.value=value)

func _workers(b) -> void:
	var plate:=_plate("WorkersPlate",5,func(c,s): return Vector2(c.position.x-GAP*1.4-s.x,c.get_center().y-(80.0 if assigning else s.y*0.5)),"right")
	var stack:=Oxide.column(plate,7)
	var here:=_crew(b)
	var top:=Oxide.row(stack,8)
	Oxide.symbol(top,"person",26,"Workers here now, of the places it has")
	live.staff=Oxide.text(top,"",18)
	if not b.under_construction and Definitions.keeper_slots(b.kind)>0:
		Oxide.stretch(top)
		var Keepers:=preload("res://scripts/store_keepers.gd")
		for duty in [[Keepers.FILL,"store_in","Keep it full"],[Keepers.GIVE,"store_out","Give out what it holds"]]:
			var key:=Oxide.key(top,duty[1],duty[2],func(): app._command("store_duty",{"building":subject,"duty":duty[0],"good":Keepers.gives(b) if not Keepers.Loose.is_store(b.kind) else ""}); _rebind(),Vector2(40,34),Keepers.duty(b)==duty[0])
			key.name="Duty_"+duty[0]
	var grid:=GridContainer.new()
	grid.columns=4
	grid.add_theme_constant_override("h_separation",9); grid.add_theme_constant_override("v_separation",7)
	stack.add_child(grid)
	for s in here: _worker_cell(grid,s,b,"")
	var free: int=maxi(0,b.worker_capacity()-here.size())
	# Parts of a longer process line take their crew from its first building.
	if b.stats.has("process_owner"): free=0
	if assigning and free>0 and candidate>=0:
		var person=app.state.get_pose(candidate)
		if person!=null: _worker_cell(grid,person,b,"preview"); free-=1
	for i in mini(free,maxi(1,8-here.size())):
		var add:=Oxide.key(grid,"plus","Assign a worker",func(): toggle_assign(),Vector2(58,58))
		add.name="AddWorker%d"%i
		add.size_flags_vertical=Control.SIZE_SHRINK_BEGIN
	if assigning: _candidates(stack,b)

func _worker_cell(parent: Node,s,b,frame: String) -> void:
	var cell:=Oxide.column(parent,2)
	var face:=Portrait.make(cell,s.id,58,s.display_name if not frame.is_empty() else s.display_name+"\nClick to select · right-click to send away")
	face.name="Worker%d"%s.id
	face.frame=frame
	var label:=Oxide.text(cell,s.display_name,15,Oxide.MINT if frame=="preview" else Oxide.CHALK)
	label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label.custom_minimum_size.x=58
	label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	if not frame.is_empty(): return
	face.mouse_filter=Control.MOUSE_FILTER_STOP
	face.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
	var leave:=Oxide.key(face,"cross","Send "+s.display_name+" away",func(): unassign(s.id),Vector2(20,20))
	leave.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT); leave.position=Vector2(38,0); leave.size=Vector2(20,20)
	leave.hide()
	face.mouse_entered.connect(leave.show)
	face.mouse_exited.connect(func(): if not face.get_global_rect().has_point(face.get_global_mouse_position()): leave.hide())
	leave.mouse_exited.connect(func(): if not face.get_global_rect().has_point(face.get_global_mouse_position()): leave.hide())
	face.gui_input.connect(func(event):
		if event is InputEventMouseButton and event.pressed:
			if event.button_index==MOUSE_BUTTON_LEFT: app._select.call_deferred("settler",s.id)
			elif event.button_index==MOUSE_BUTTON_RIGHT: unassign.call_deferred(s.id)
			face.accept_event())

func unassign(id: int) -> void:
	app._command("assign",{"settler":id,"job":"Idle"})
	_rebind()

func _rebind() -> void:
	var b=app.state.get_building(subject)
	if b!=null: app._show_building(b)

## Everyone who could work here: free hands first, then the most skilled, then the nearest.
func candidates(b) -> Array:
	var domain:=_domain(b)
	var people: Array=app.state.settlers.filter(func(s): return not app.state.assigned_to(s,b.id) and s.cart_id<0)
	var at: Vector3=b.world_position()
	people.sort_custom(func(one,two):
		var busy:=[_busy(one),_busy(two)]
		if busy[0]!=busy[1]: return two.id!=one.id and busy[1]
		var skill:=[Skills.level(one,domain),Skills.level(two,domain)]
		if skill[0]!=skill[1]: return skill[0]>skill[1]
		var away:=[one.position.distance_squared_to(at),two.position.distance_squared_to(at)]
		return away[0]<away[1] if away[0]!=away[1] else one.id<two.id)
	return people

static func _busy(s) -> bool: return s.job not in ["Idle","Rest"]

func toggle_assign() -> void:
	var opening:=not assigning
	close_lists()
	assigning=opening
	var b=app.state.get_building(subject)
	if opening and b!=null:
		var people:=candidates(b)
		if not people.is_empty(): candidate=people[0].id
	refresh()

func _candidates(parent: Node,b) -> void:
	var people:=candidates(b)
	var domain:=_domain(b)
	var scroll:=ScrollContainer.new()
	scroll.name="Candidates"
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size=Vector2(284,mini(5,people.size())*40-4)
	parent.add_child(scroll)
	var list:=Oxide.column(scroll,4)
	list.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	for s in people:
		var busy:=_busy(s)
		var entry:=Button.new()
		entry.name="Candidate%d"%s.id
		entry.custom_minimum_size=Vector2(270,36)
		entry.focus_mode=Control.FOCUS_NONE
		Oxide.dress(entry)
		if s.id==candidate: entry.add_theme_stylebox_override("normal",_outlined())
		entry.tooltip_text="%s · %s"%[s.display_name,s.job if s.job!="Work" else "working"]
		list.add_child(entry)
		var line:=Oxide.row(entry,9)
		line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); line.offset_left=4; line.offset_right=-7
		line.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var face:=Portrait.make(line,s.id,29); face.dim=busy; face.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var label:=Oxide.text(line,s.display_name,16,Color("a39087") if busy else Oxide.CHALK)
		label.custom_minimum_size.x=84; label.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS; label.mouse_filter=Control.MOUSE_FILTER_IGNORE
		var pips:=Gauge.make(line,"pips",Skills.level(s,domain),Vector2(78,15)); pips.faded=busy; pips.mouse_filter=Control.MOUSE_FILTER_IGNORE
		Oxide.stretch(line)
		if busy:
			var place=app.state.get_building(s.workplace_id) if s.workplace_id>=0 else null
			var where:=Oxide.building(place.kind) if place!=null else null
			var mark:=Oxide.picture(line,where if where!=null else app.HudIcons.icon("pick"),Vector2(38,28) if where!=null else Vector2(20,20))
			mark.modulate=Color(1,1,1,0.7); mark.mouse_filter=Control.MOUSE_FILTER_IGNORE
			if place!=null: entry.tooltip_text="%s · works at %s"%[s.display_name,place.display_name]
		entry.pressed.connect(func():
			if candidate==s.id: assign_candidate()
			else: candidate=s.id; refresh())
	var go:=Button.new()
	go.name="AssignButton"
	go.text="ASSIGN"
	go.custom_minimum_size=Vector2(126,36)
	go.focus_mode=Control.FOCUS_NONE
	go.size_flags_horizontal=Control.SIZE_SHRINK_CENTER
	go.add_theme_font_size_override("font_size",18)
	Oxide.dress(go,Vector2(10,4),true)
	go.disabled=candidate<0 or _crew(b).size()>=b.worker_capacity()
	go.pressed.connect(assign_candidate)
	parent.add_child(go)

static func _outlined() -> StyleBoxFlat:
	var made: StyleBoxFlat=Oxide.face(Oxide.DARK,Oxide.MINT)
	made.set_border_width_all(2)
	return made

func assign_candidate() -> void:
	var b=app.state.get_building(subject)
	if b==null or candidate<0: return
	var result: Dictionary=app._command("assign",{"settler":candidate,"job":"Keep" if Definitions.keeper_slots(b.kind)>0 and not b.under_construction else "Work","building":b.id})
	if not result.ok:
		app.message(result.message if not str(result.message).is_empty() else "Workplace is full or unreachable.")
		return
	b=app.state.get_building(subject)
	candidate=-1
	if _crew(b).size()>=b.worker_capacity(): assigning=false
	else:
		var people:=candidates(b)
		if people.is_empty(): assigning=false
		else: candidate=people[0].id
	_rebind()

func _recipe(b) -> Dictionary:
	var recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if b.stats.has("robot_grade") or b.kind in Definitions.IRRIGATED_SITES:
		var orders:=preload("res://scripts/production_orders.gd")
		if b.stats.has("robot_grade"): recipe.consumes.append({"good":"compute","min_grade":1,"qty":1})
		var factor:=orders.yield_factor(b,recipe)
		for product in recipe.produces: product.qty*=factor
	return recipe

func _job(b) -> void:
	var plate:=_plate("JobPlate",8,func(c,s): return Vector2(c.end.x+GAP*1.4,c.get_center().y-(105.0 if choosing else s.y*0.5)),"left")
	var stack:=Oxide.column(plate,10)
	if choosing: _recipes(stack,b); return
	var recipe:=_recipe(b)
	live.cards=[]
	if not b.under_construction and not recipe.placeholder:
		var line:=Oxide.row(stack,12)
		line.name="Recipe"
		var goods:=GridContainer.new()
		goods.columns=5
		goods.add_theme_constant_override("h_separation",6); goods.add_theme_constant_override("v_separation",6)
		goods.size_flags_vertical=Control.SIZE_SHRINK_CENTER
		line.add_child(goods)
		for entry in recipe.consumes: live.cards.append(_card(goods,entry.good,int(entry.get("min_grade",1)),Row.amount(entry.qty),""))
		if not recipe.consumes.is_empty(): Oxide.symbol(line,"arrow",36)
		else: goods.hide()
		var made:=Oxide.row(line,6)
		if recipe.id=="inspect_engine": _card(made,"knowledge",1,"","Knowledge · unlocks Motorised Cart research. The engine stays in storage.",true)
		for i in recipe.produces.size():
			var entry: Dictionary=recipe.produces[i]
			_card(made,entry.good,int(entry.get("grade",1)),Row.amount(entry.qty),"%s %s · %s per batch"%[Icons.name_of(entry.good),Oxide.roman(int(entry.get("grade",1))),Row.amount(entry.qty)],i==0)
	var foot:=Oxide.row(stack,12)
	if assigning and candidate>=0 and not b.stats.has("process_owner"):
		var people:=_crew(b).map(func(s): return app.state.get_settler(s.id))
		var domain:=_domain(b)
		Oxide.text(foot,"%d%%"%roundi(100*Skills.site_speed(b,people,domain)),20).tooltip_text="Work speed now"
		Oxide.symbol(foot,"arrow",32)
		people.append(app.state.get_settler(candidate))
		var after:=Oxide.text(foot,"%d%%"%roundi(100*Skills.site_speed(b,people,domain)),24,Oxide.MINT)
		after.name="SpeedPreview"; after.tooltip_text="Work speed with this settler as well"
	else:
		if b.under_construction: Oxide.symbol(foot,"hammer",24,"Under construction")
		live.progress=Gauge.make(foot,"bar",0,Vector2(280,24))
		live.progress.name="Progress"
		live.progress.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		live.percent=Oxide.text(foot,"",20)
		live.percent.custom_minimum_size.x=54
	if not b.under_construction and Definitions.BUILDING_TYPES[b.kind].allowed_recipes.size()>1 and not b.stats.has("process_owner"):
		Oxide.stretch(foot)
		Oxide.key(foot,"loop","Change the job",toggle_jobs,Vector2(44,42)).name="ChangeJob"
	live.job_status=Oxide.text(stack,"",15,Oxide.AMBER)
	live.job_status.name="Status"
	live.job_status.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS

func toggle_jobs() -> void:
	var opening:=not choosing
	close_lists()
	choosing=opening
	refresh()

## Every job this building can do, as pictures; its name is on hover.
func _recipes(parent: Node,b) -> void:
	var allowed: Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
	var head:=Oxide.row(parent,10)
	Oxide.symbol(head,"loop",26,"Choose the job")
	var list:=VBoxContainer.new()
	if allowed.size()>8:
		var field:=LineEdit.new()
		field.name="JobSearch"
		field.placeholder_text="Search goods or jobs"
		field.clear_button_enabled=true
		field.text=search
		field.size_flags_horizontal=Control.SIZE_EXPAND_FILL
		head.add_child(field)
		field.text_changed.connect(func(words): search=words; _fill_jobs(list,b))
	else: Oxide.stretch(head)
	Oxide.mark(head,"close","Keep the current job",toggle_jobs)
	var scroll:=ScrollContainer.new()
	scroll.name="Jobs"
	scroll.horizontal_scroll_mode=ScrollContainer.SCROLL_MODE_DISABLED
	scroll.custom_minimum_size=Vector2(520,mini(5,allowed.size())*(Icons.size()+16)-6)
	parent.add_child(scroll)
	list.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation",6)
	scroll.add_child(list)
	_fill_jobs(list,b)

func _fill_jobs(list: VBoxContainer,b) -> void:
	filling+=1
	var turn:=filling
	for child in list.get_children(): list.remove_child(child); child.queue_free()
	var type: Dictionary=Definitions.BUILDING_TYPES[b.kind]
	var terms:=search.to_lower().split(" ",false)
	var made:=0
	for id in type.allowed_recipes:
		if not app.recipe_matches(id,terms): continue
		# Pictures load as they are first shown, so a long list fills in over a few frames.
		if made>0 and made%6==0 and is_inside_tree():
			await get_tree().process_frame
			if turn!=filling or not is_instance_valid(list): return
		made+=1
		_job_entry(list,b,id,id in type.half_speed)
	if made==0: Oxide.text(list,"No matching job",15,Oxide.DUSTY)

func _job_entry(list: VBoxContainer,b,id: String,slow: bool) -> void:
	var recipe: Dictionary=Definitions.RECIPES[id]
	var open: bool=app.state.recipe_unlocked(id)
	var entry:=Button.new()
	entry.name="Job_"+id
	entry.custom_minimum_size.y=Icons.size()+10
	entry.focus_mode=Control.FOCUS_NONE
	entry.disabled=not open
	entry.tooltip_text=str(recipe.name)+("\nHalf speed here. Full speed at "+Definitions.BUILDINGS[recipe.building_type].name+"." if slow else "")+("" if open else "\nResearch required")
	Oxide.dress(entry)
	if id==Definitions.cached_recipe(b.kind,b.current_recipe).id: entry.add_theme_stylebox_override("normal",_outlined())
	list.add_child(entry)
	var line:=Oxide.row(entry,6)
	line.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); line.offset_left=10; line.offset_right=-10
	line.mouse_filter=Control.MOUSE_FILTER_IGNORE
	if not open: line.modulate=Color(1,1,1,0.4)
	var first:=true
	for entries in [recipe.consumes,recipe.produces]:
		if not first: Oxide.symbol(line,"arrow",26).mouse_filter=Control.MOUSE_FILTER_IGNORE
		first=false
		for i in entries.size():
			var e: Dictionary=entries[i]
			if i>0: Oxide.text(line,"+",18).mouse_filter=Control.MOUSE_FILTER_IGNORE
			Oxide.text(line,Row.amount(e.qty),17).mouse_filter=Control.MOUSE_FILTER_IGNORE
			var grade:=int(e.get("min_grade",e.get("grade",1)))
			line.add_child(Icons.process_picture(e.good,grade))
			if grade>1: Oxide.badge(line,grade,22).mouse_filter=Control.MOUSE_FILTER_IGNORE
	if recipe.produces.is_empty(): Oxide.text(line,str(recipe.name),15).mouse_filter=Control.MOUSE_FILTER_IGNORE
	Oxide.stretch(line)
	if slow: Oxide.text(line,"½×",17,Oxide.AMBER).mouse_filter=Control.MOUSE_FILTER_IGNORE
	if not open: Oxide.symbol(line,"padlock",24).mouse_filter=Control.MOUSE_FILTER_IGNORE
	entry.pressed.connect(func(): choose_job(id))

func choose_job(id: String) -> void:
	var result: Dictionary=app._command("recipe",{"building":subject,"recipe":id})
	app.message("Recipe changed; work progress restarted." if result.ok else "Recipe unavailable or a batch is already in progress.")
	if result.ok: close_lists()
	_rebind()

func _update_building(b) -> void:
	var count: Vector2i=app.state.staff_counts(b)
	if live.has("staff"):
		var planned:=_crew(b).size()+(1 if assigning and candidate>=0 and _crew(b).size()<b.worker_capacity() else 0)
		live.staff.text="%d/%d"%[planned,b.worker_capacity()]
		live.staff.tooltip_text="Assigned %d / %d · %d working now"%[_crew(b).size(),b.worker_capacity(),count.y]
	live.condition.text="%d%%"%roundi(b.condition*100)
	live.condition.tooltip_text="Condition"
	live.condition.add_theme_color_override("font_color",Oxide.AMBER if b.condition<0.5 else Oxide.CHALK)
	for id in ["beds","rest","power"]:
		if live.has(id) and app.building_facts.has(id) and is_instance_valid(app.building_facts[id]):
			live[id].text=app.building_facts[id].text
			live[id].get_parent().tooltip_text=app.building_facts[id].tooltip_text
	live.steps.value=b.priority
	live.steps.tooltip_text=app.building_panel.priority_text(b.priority)+"\n"+app.building_panel.PRIORITY_HINT
	live.switch.value=1 if b.enabled else 0
	live.switch.tooltip_text="Working" if b.enabled else "Stopped"
	if live.has("progress"):
		var done: float=clampf(app.state.recipe_progress(b),0,1)
		live.progress.value=done
		live.progress.tooltip_text=Oxide.grades(b.status)
		live.percent.text="%d%%"%floori(done*100+0.001)
		if b.under_construction: live.percent.tooltip_text="%.1f of %.0f hours"%[b.construction_progress/3600.0,Construction.duration(b.kind)/3600.0]
	if live.has("cards") and not live.cards.is_empty():
		var model:=Row.availability(app.state,b,_recipe(b))
		for i in mini(live.cards.size(),model.inputs.size()):
			var item: Dictionary=model.inputs[i]
			_lacking(live.cards[i],not item.ready and not item.optional)
			live.cards[i].tooltip_text="%s %s\n%s of %s · %s%s"%[Icons.name_of(item.entry.good),Oxide.roman(int(item.entry.get("min_grade",1))),Row.amount(item.have),Row.amount(item.need),item.source," · optional" if item.optional else ""]
	if live.has("job_status"):
		# Only what holds the work up is worth a line; the rest is on hover.
		var trouble: bool=not b.enabled or _stuck(b.status)
		live.job_status.text=Oxide.grades(b.status.get_slice("\n",0)) if trouble else ""
		live.job_status.visible=trouble
		live.job_status.tooltip_text=Oxide.grades(b.status)

static func _stuck(status: String) -> bool:
	for start in ["Need","Wait","Connect","Require","No ","Unavailable","Research","Construction needs","Construction paused","Destroyed","The crew","Repairs need","Repairs paused","Intake dry","Sprung","Expose","Place","Molten buffer","Power stopped","Unconfigured","Unsupported","Reconnect","Steam buffer"]:
		if status.begins_with(start): return true
	return false

# ---------------------------------------------------------------- a settler

func _settler(s) -> void:
	var heading:=_plate("SettlerPlate",9,func(c,z): return Vector2(c.position.x-GAP-z.x,c.end.y-z.y-108),"right")
	var line:=Oxide.row(heading,11)
	Portrait.make(line,s.id,72,s.display_name)
	var side:=Oxide.column(line,4)
	var top:=Oxide.row(side,7)
	Oxide.title(top,s.display_name,23)
	Oxide.text(top,"%03d"%s.id,15,Oxide.DUSTY)
	Oxide.stretch(top)
	_marks(top,app.deselect)
	var work:=Oxide.row(side,8)
	var place=app.state.get_building(s.workplace_id) if s.workplace_id>=0 else null
	if place!=null and Oxide.building(place.kind)!=null:
		var picture:=Oxide.picture(work,Oxide.building(place.kind),Vector2(52,36))
		picture.name="Workplace"
		picture.tooltip_text=place.display_name
		picture.mouse_filter=Control.MOUSE_FILTER_STOP
		picture.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		picture.gui_input.connect(func(event): if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT: app._select.call_deferred("building",place.id))
	live.activity=Oxide.text(work,"",15)
	live.activity.custom_minimum_size.x=118
	live.activity.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	live.activity.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
	Oxide.key(work,"prev","Previous settler",func(): step(-1),Vector2(30,28)).name="PreviousSettler"
	Oxide.key(work,"next","Next settler",func(): step(1),Vector2(30,28)).name="NextSettler"
	var needs:=_plate("NeedsPlate",10,func(c,z): return Vector2(c.position.x-GAP-z.x,c.end.y-z.y+2),"right")
	var figures:=Oxide.row(needs,11)
	for pair in [["food","food"],["water","water"],["sleep","sleep"],["warmth","warmth"]]:
		var cell:=Oxide.column(figures,3)
		var symbol:=Oxide.symbol(cell,pair[1],30); symbol.size_flags_horizontal=Control.SIZE_SHRINK_CENTER
		var label:=Oxide.text(cell,"",16); label.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER; label.custom_minimum_size.x=66
		live[pair[0]]={"label":label,"bar":Gauge.make(cell,"bar",0,Vector2(66,8)),"cell":cell}
	var condition:=_plate("ConditionPlate",2,func(c,z): return Vector2(c.get_center().x+110-z.x,c.end.y+58),"")
	var state:=Oxide.row(condition,13)
	for pair in [["bed","cot"],["work","cog"],["health","needs"]]: live[pair[0]]=_fact(state,pair[1],"","")
	live.carry=Oxide.text(state,"",16)
	if s.carried_amount>0 and not s.carried_good.is_empty():
		_card(state,s.carried_good,int(s.carried_grade),"","%s %s"%[Icons.name_of(s.carried_good),Oxide.roman(int(s.carried_grade))])
	else: Oxide.symbol(state,"box",26,"Carrying nothing")
	var skill:=_plate("SkillPlate",7,func(c,z): return Vector2(c.get_center().x+134,c.end.y+58),"corner")
	var stack:=Oxide.column(skill,9)
	for row in _skills(s):
		var entry:=Oxide.row(stack,9)
		Oxide.symbol(entry,"star",26)
		var label:=Oxide.text(entry,Skills.Manuals.subject(row[0]),17)
		label.custom_minimum_size.x=112
		Gauge.make(entry,"pips",row[1],Vector2(92,17),"%s · level %d of 5\n%d%% of the usual speed"%[Skills.Manuals.subject(row[0]),row[1],roundi(100*Skills.multiplier(s,row[0]))])
	var gear:=Oxide.row(stack,10)
	_gear(gear,s,"weapon")
	_gear(gear,s,"armour")
	_strip()

## The skill at work first, then the best of the others.
func _skills(s) -> Array:
	var now: String=Skills.active_domain(app.state,s)
	var rows: Array=[]
	for domain in s.skills:
		var key:=str(domain).to_lower()
		if key!=now and Skills.level(s,key)>0: rows.append([key,Skills.level(s,key)])
	rows.sort_custom(func(one,two): return one[1]>two[1])
	if not now.is_empty(): rows.push_front([now,Skills.level(s,now)])
	return rows.slice(0,2)

func _gear(parent: Node,s,slot: String) -> void:
	var good: String=s.combat.weapon if slot=="weapon" else ("armour" if int(s.combat.armour_grade)>0 else "")
	var grade:=int(s.combat.weapon_grade if slot=="weapon" else s.combat.armour_grade)
	var hover:="Weapon" if slot=="weapon" else "Armour"
	var open:=func(): _gear_menu(slot)
	if not good.is_empty():
		var card:=_card(parent,good,grade,"","%s · %s %s\nClick to change"%[hover,Icons.name_of(good),Oxide.roman(grade)])
		card.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		card.gui_input.connect(func(event): if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT: open.call())
		return
	var key:=Oxide.key(parent,"plus","No "+hover.to_lower()+" · click to collect one at the Armoury",open,Vector2(54,54))
	key.name="Add"+hover
	# The slot's own symbol, faint, with a small plus over it.
	key.icon=null
	var ghost:=Oxide.symbol(key,"club" if slot=="weapon" else "vest",38)
	ghost.set_anchors_preset(Control.PRESET_FULL_RECT)
	ghost.modulate=Color(1,1,1,0.4); ghost.mouse_filter=Control.MOUSE_FILTER_IGNORE
	var plus:=Oxide.symbol(key,"plus",18)
	plus.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT,Control.PRESET_MODE_MINSIZE,3)
	plus.grow_horizontal=Control.GROW_DIRECTION_BEGIN
	plus.mouse_filter=Control.MOUSE_FILTER_IGNORE

func _gear_menu(slot: String) -> void:
	var menu:=PopupMenu.new()
	menu.name="GearMenu"
	var offers: Array=[]
	for good in (["melee_weapons","ranged_weapons"] if slot=="weapon" else ["armour"]):
		for grade in Combat.equipment_grades(good):
			var count: float=app.state.Inventory.quantity(app.state.stock,good,grade,grade)
			if count<1: continue
			menu.add_icon_item(Icons.icon(good),"%s · %d"%[Oxide.roman(grade),int(count)])
			menu.set_item_tooltip(menu.item_count-1,Icons.name_of(good)+" "+Oxide.roman(grade))
			menu.set_item_icon_max_width(menu.item_count-1,Icons.size())
			offers.append({"good":good,"grade":grade})
	if offers.is_empty(): menu.add_item("None in storage"); menu.set_item_disabled(0,true)
	var s=app.state.get_settler(subject)
	if s!=null and (not s.combat.weapon.is_empty() or int(s.combat.armour_grade)>0):
		menu.add_item("Put all gear away"); offers.append({"good":"","grade":1})
	var id:=subject
	menu.index_pressed.connect(func(index):
		if index>=offers.size(): return
		var request: Dictionary=offers[index].duplicate(); request.settler=id
		app.message(app._command("equip_combat",request).message))
	menu.popup_hide.connect(menu.queue_free)
	add_child(menu)
	menu.position=Vector2i(get_viewport().get_screen_transform()*get_global_mouse_position())
	menu.popup()

func step(by: int) -> void:
	var people: Array=app.state.poses
	for i in people.size():
		if people[i].id==subject:
			pick(people[posmod(i+by,people.size())].id)
			return

func pick(id: int) -> void:
	var person=app.state.get_pose(id)
	if person==null: return
	app._select("settler",id)
	app.camera_target=person.position

func _reveal(id: int) -> void:
	for i in app.state.poses.size():
		if app.state.poses[i].id==id and (i<strip_from or i>=strip_from+STRIP): strip_from=clampi(i-STRIP/2,0,maxi(0,app.state.poses.size()-STRIP))

func _strip() -> void:
	var plate:=_plate("PeopleStrip",11,func(_c,z): return Vector2((size.x-z.x)*0.5,size.y-78-z.y),"",[],9)
	spots[-1].fixed=true
	var line:=Oxide.row(plate,6)
	Oxide.symbol(line,"person",26,"Settlers")
	Oxide.text(line,str(app.state.poses.size()),18).custom_minimum_size.x=30
	var last: int=maxi(0,app.state.poses.size()-STRIP)
	var back:=Oxide.key(line,"prev","Earlier settlers",func(): strip_from=maxi(0,strip_from-STRIP); refresh(),Vector2(26,32))
	back.disabled=strip_from<=0
	for s in app.state.poses.slice(strip_from,strip_from+STRIP):
		var face:=Portrait.make(line,s.id,46,s.display_name+(" · idle" if s.job=="Idle" else ""))
		face.name="Person%d"%s.id
		if s.id==subject: face.frame="chosen"
		face.mouse_filter=Control.MOUSE_FILTER_STOP
		face.mouse_default_cursor_shape=Control.CURSOR_POINTING_HAND
		face.gui_input.connect(func(event): if event is InputEventMouseButton and event.pressed and event.button_index==MOUSE_BUTTON_LEFT: pick.call_deferred(s.id))
	var on:=Oxide.key(line,"next","Later settlers",func(): strip_from=mini(last,strip_from+STRIP); refresh(),Vector2(26,32))
	on.disabled=strip_from>=last

func _update_settler(s) -> void:
	var doing: String="Working" if s.working else ("Idle" if s.job=="Idle" and s.path.is_empty() else str(s.activity))
	live.activity.text=doing.to_upper()
	live.activity.tooltip_text=s.activity+(" · STARVING" if s.starving else "")
	var facts: Dictionary=app.settler_facts
	var warm: float=s.warmth_seconds/3600.0
	for row in [["food",s.food_seconds/3600.0,24.0],["water",s.water_seconds/3600.0,s.water_capacity/3600.0],["sleep",s.sleep_seconds/3600.0,24.0],["warmth",warm,12.0]]:
		var cell: Dictionary=live[row[0]]
		var share: float=row[1]/maxf(0.01,row[2])
		cell.label.text="%d/12 h"%floori(row[1]) if row[0]=="warmth" else "%d h"%roundi(row[1])
		var short: bool=share<0.2 and (row[0]!="warmth" or DataSchema.number(s.health_components.get("warmth",1.0))<1.0 or warm<1.0)
		cell.label.add_theme_color_override("font_color",Oxide.AMBER if short else Oxide.CHALK)
		cell.bar.value=share; cell.bar.low=short
		if facts.has(row[0]) and is_instance_valid(facts[row[0]]): cell.cell.tooltip_text=facts[row[0]].tooltip_text
	live.bed.text="×%.1f"%maxf(lerpf(1.0,Rest.TENT_BONUS,s.tent_novelty),lerpf(1.0,Rest.HOUSING_BONUS,s.housing_novelty))
	live.work.text="%d%%"%roundi(s.working_speed*100)
	live.health.text=str(roundi(s.combat.hp))
	live.health.add_theme_color_override("font_color",Oxide.AMBER if s.combat.hp<50 else Oxide.CHALK)
	live.health.get_parent().tooltip_text="Health %.0f / 100"%s.combat.hp
	for id in ["bed","work"]:
		if facts.has(id) and is_instance_valid(facts[id]): live[id].get_parent().tooltip_text=facts[id].tooltip_text
	live.carry.text="%d/%d"%[s.carried_amount,s.cargo_capacity()]
	if facts.has("carry") and is_instance_valid(facts.carry): live.carry.tooltip_text=facts.carry.tooltip_text

# ---------------------------------------------------------------- a site being placed

func _site() -> void:
	var definition: Dictionary=Definitions.BUILDINGS[site_kind]
	var plate:=_plate("SitePlate",12,func(c,z):
		var right:=Vector2(c.end.x+GAP*1.6,c.get_center().y-z.y*0.62)
		return right if right.x+z.x<size.x-14 else Vector2(c.position.x-GAP*1.6-z.x,right.y),"side")
	var stack:=Oxide.column(plate,8)
	var top:=_name_line(stack,maxi(1,int(DataSchema.number(Definitions.BUILDING_TYPES[site_kind].get("grade"),1))),definition.name,Callable())
	Oxide.stretch(top)
	var about: String=str(definition.description)
	for more in [Construction.installation_text(site_kind),str(preload("res://scripts/data/catalog.gd").document("production_warnings").get("site/"+site_kind,""))]:
		if not more.is_empty(): about+="\n\n"+more
	var info:=preload("res://scripts/hint_button.gd").new()
	info.text=""; info.icon=app.HudIcons.icon("info"); info.add_theme_constant_override("icon_max_width",27)
	info.custom_minimum_size=Vector2(30,30)
	for state in ["normal","hover","pressed"]: info.add_theme_stylebox_override(state,StyleBoxEmpty.new())
	info.add_note(about)
	top.add_child(info)
	Oxide.mark(top,"close","Stop placing",app._cancel_build).name="CloseMark"
	var price: Dictionary=app.site_cost()
	if not price.is_empty():
		var paper:=PanelContainer.new()
		paper.name="Cost"
		paper.add_theme_stylebox_override("panel",Oxide.face(Oxide.PAPER,Color("b9b0a2"),Vector2(10,4)))
		paper.size_flags_horizontal=Control.SIZE_SHRINK_BEGIN
		stack.add_child(paper)
		var lines:=Oxide.column(paper,4)
		var line: HBoxContainer=null
		live.price=[]
		for good in price:
			if line==null or line.get_meta("goods")>=4: line=Oxide.row(lines,7); line.set_meta("goods",0)
			elif line.get_meta("goods")>0: Oxide.text(line,"+",19,Oxide.INK)
			line.set_meta("goods",line.get_meta("goods")+1)
			var need: float=price[good]
			var number:=Oxide.text(line,Row.amount(need),19,Oxide.INK)
			var picture:=Icons.picture(good)
			picture.mouse_filter=Control.MOUSE_FILTER_PASS
			line.add_child(picture)
			live.price.append([number,picture,good,need])
	var facts:=Oxide.row(stack,7)
	var area: Vector2i=definition.size
	var pieces: Array=app.route_plan.get("pieces",[])
	var laid:=pieces.size()>1
	if laid:
		var turns:=pieces.filter(func(piece): return piece.kind.ends_with("_corner")).size()
		Oxide.symbol(facts,"grid",20,"Sections to build"); Oxide.text(facts,"%d%s  "%[pieces.size()," · %d bend%s"%[turns,"" if turns==1 else "s"] if turns>0 else ""],16)
	else: Oxide.symbol(facts,"grid",20,"Footprint"); Oxide.text(facts,"%d×%d  "%[area.x,area.y],16)
	if definition.workers>0: Oxide.symbol(facts,"person",20,"Workers"); Oxide.text(facts,"%d  "%definition.workers,16)
	Oxide.symbol(facts,"clock",20,"Building time with two builders"); Oxide.text(facts,"%.0f h"%(app.ConveyorRoute.hours(pieces) if laid else Construction.duration(site_kind)/3600.0),16)
	live.trouble=Oxide.text(stack,"",15,Oxide.AMBER)
	live.trouble.name="Trouble"
	live.trouble.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	live.trouble.custom_minimum_size.x=280
	if app.site_tile==null:
		# While the ghost follows the pointer, its plate must never catch the pointer.
		plate.mouse_behavior_recursive=Control.MOUSE_BEHAVIOR_DISABLED
		return
	var control:=_plate("PlacementPlate",14,func(c,z): return Vector2(c.get_center().x-z.x*0.5,c.end.y+GAP*0.6),"top",[],9)
	var keys:=Oxide.row(control,9)
	Oxide.key(keys,"loop","Bend the other way · R" if laid else "Turn · R",app.rotate_site,Vector2(46,42)).name="RotateSite"
	Oxide.key(keys,"red_cross","Take back the last point · right-click" if app.routing() else "Pick it up again · right-click stops",app.unpin_site,Vector2(46,42)).name="CancelSite"
	live.confirm=Oxide.key(keys,"check","Build here · Enter",app.confirm_site,Vector2(46,42),true)
	live.confirm.name="ConfirmSite"

func _update_site() -> void:
	live.trouble.text=app.site_error
	live.trouble.visible=not app.site_error.is_empty()
	if live.has("confirm"): live.confirm.disabled=not app.site_error.is_empty()
	for row in live.get("price",[]):
		var have: float=app.state.Inventory.quantity(app.state.stock,app.state.Inventory.good(row[2]),1)
		row[0].add_theme_color_override("font_color",Oxide.BAD if have<row[3] else Oxide.INK)
		row[1].tooltip_text="%s · %s in storage"%[Icons.name_of(app.state.Inventory.good(row[2])),Row.amount(snappedf(have,0.1))]

# ---------------------------------------------------------------- standing around the selection

func _process(_delta: float) -> void:
	if mode.is_empty(): return
	if mode=="build": refresh()
	else: _arrange()

## The selection's box on screen; empty when it is out of view.
func _measure() -> Rect2:
	var camera: Camera3D=app.camera
	var middle:=Vector3.ZERO
	var half:=Vector3.ONE
	match mode:
		"building":
			var b=app.state.get_building(subject)
			if b==null: return Rect2()
			var f: Vector2i=b.footprint()
			var tall: float=clampf(preload("res://scripts/building_height.gd").of(b.kind),2.0,16.0)
			var node: Node3D=app.view.building_nodes.get(b.id)
			middle=(node.global_position if node!=null else b.world_position())+Vector3.UP*tall*0.5
			half=Vector3(f.x,tall*0.5,f.y)
		"settler":
			var node: Node3D=app.view.people_nodes.get(subject)
			if node==null: return Rect2()
			if camera.is_position_behind(node.global_position): return Rect2()
			feet=camera.unproject_position(node.global_position)
			return Rect2(feet-Vector2(34,64),Vector2(68,78))
		"build":
			if not app.view.preview.visible: return Rect2()
			var f: Vector2i=Definitions.BUILDINGS[site_kind].size
			if app.build_rotation%2==1: f=Vector2i(f.y,f.x)
			middle=app.view.preview.global_position+Vector3.UP*1.4
			# A route's plates keep to its last anchor, where the pointer can reach them.
			if not app.route.is_empty():
				var at:=Definitions.tile_center(app.route[-1][-1])
				middle=Vector3(at.x,app.state.walking_surface_height(at)+1.4,at.z)
			half=Vector3(f.x,1.4,f.y)
	if camera.is_position_behind(middle): return Rect2()
	var box:=Rect2(camera.unproject_position(middle),Vector2.ZERO)
	for i in 8:
		var corner:=middle+half*Vector3(1 if i&1 else -1,1 if i&2 else -1,1 if i&4 else -1)
		if camera.is_position_behind(corner): return Rect2()
		box=box.expand(camera.unproject_position(corner))
	return box

func free_area() -> Rect2:
	var top: float=app.top_bar.get_rect().end.y+12
	var bottom:=size.y-74.0
	if mode=="settler": bottom-=72
	if mode=="build" and app.build_panel.visible: bottom=app.build_panel.get_global_rect().position.y-10
	var left:=14.0
	for panel in [app.building_panel,app.founders_panel]:
		if panel.visible: left=maxf(left,panel.get_rect().end.x+14)
	return Rect2(left,top,size.x-left-14,bottom-top)

func _arrange() -> void:
	if spots.is_empty(): return
	var seen:=_measure()
	var area:=free_area()
	visible=seen.size.x>0 and area.grow(260).intersects(seen) and app.ui.visible
	if not visible: return
	# A building that fills the view keeps its plates near the middle of the screen.
	var limit:=Vector2(minf(seen.size.x,area.size.x*0.34),minf(seen.size.y,area.size.y*0.42))
	core=Rect2(seen.get_center()-limit*0.5,limit)
	var taken: Array[Rect2]=[]
	for spot in spots:
		var plate: PanelContainer=spot.plate
		plate.size=plate.get_combined_minimum_size()
		var want: Vector2=spot.place.call(core,plate.size)
		if spot.get("fixed",false): plate.position=want; continue
		plate.position=_clear_spot(want,plate.size,area,taken).round()
		taken.append(Rect2(plate.position,plate.size).grow(4))
	queue_redraw()

static func _held(at: Vector2,extent: Vector2,area: Rect2) -> Vector2:
	return Vector2(clampf(at.x,area.position.x,maxf(area.position.x,area.end.x-extent.x)),clampf(at.y,area.position.y,maxf(area.position.y,area.end.y-extent.y)))

## The nearest place to `want` inside the area that covers no plate already standing.
static func _clear_spot(want: Vector2,extent: Vector2,area: Rect2,taken: Array[Rect2]) -> Vector2:
	var start:=_held(want,extent,area)
	var tries: Array[Vector2]=[start]
	for other in taken:
		for at in [Vector2(start.x,other.end.y+5),Vector2(start.x,other.position.y-extent.y-5),Vector2(other.end.x+5,start.y),Vector2(other.position.x-extent.x-5,start.y)]: tries.append(at)
		for next in taken:
			tries.append(Vector2(other.end.x+5,next.end.y+5)); tries.append(Vector2(other.position.x-extent.x-5,next.end.y+5))
			tries.append(Vector2(other.end.x+5,next.position.y-extent.y-5)); tries.append(Vector2(other.position.x-extent.x-5,next.position.y-extent.y-5))
	var best:=start
	var nearest:=INF
	for at in tries:
		if not at.is_equal_approx(_held(at,extent,area)): continue
		var there:=Rect2(at,extent)
		if taken.any(func(other): return other.intersects(there)): continue
		var away:=at.distance_squared_to(want)
		if away<nearest: nearest=away; best=at
	return best

func _draw() -> void:
	if mode.is_empty() or spots.is_empty(): return
	var line:=Color(Oxide.MINT,0.9)
	var centre:=core.get_center()
	for spot in spots:
		var box:=Rect2(spot.plate.position,spot.plate.size)
		var from:=Vector2.ZERO
		var to:=Vector2.ZERO
		match spot.link:
			"bottom": from=Vector2(clampf(centre.x,box.position.x+12,box.end.x-12),box.end.y); to=Vector2(centre.x,core.position.y+core.size.y*0.06)
			"top": from=Vector2(clampf(centre.x,box.position.x+12,box.end.x-12),box.position.y); to=Vector2(centre.x,core.end.y-core.size.y*0.06)
			"right": from=Vector2(box.end.x,clampf(centre.y,box.position.y+10,box.end.y-10)); to=Vector2(core.position.x+core.size.x*0.07,centre.y)
			"left": from=Vector2(box.position.x,clampf(centre.y,box.position.y+10,box.end.y-10)); to=Vector2(core.end.x-core.size.x*0.07,centre.y)
			"side":
				var after:=box.position.x>centre.x
				from=Vector2(box.position.x if after else box.end.x,clampf(centre.y,box.position.y+10,box.end.y-10)); to=Vector2(core.end.x-6 if after else core.position.x+6,centre.y)
			"corner": from=box.position+Vector2(2,2); to=centre
			_: continue
		if mode=="settler": to=feet+(from-feet).normalized()*Vector2(30,13)
		if from.distance_to(to)>5 and not box.has_point(to): draw_line(from,to,line,1.6,true)
	if mode=="settler":
		var s=app.state.get_pose(subject)
		if s!=null and s.workplace_id>=0: _tie(s.workplace_id,feet,false)
	if mode=="building" and assigning and candidate>=0:
		var node: Node3D=app.view.people_nodes.get(candidate)
		if node!=null and node.visible and not app.camera.is_position_behind(node.global_position):
			var at: Vector2=app.camera.unproject_position(node.global_position)
			var ring:=PackedVector2Array()
			for i in 33: ring.append(at+Vector2(cos(TAU*i/32.0)*26,sin(TAU*i/32.0)*11))
			draw_polyline(ring,Oxide.MINT,3.0,true)
			draw_dashed_line(at,centre+(at-centre).limit_length(minf(core.size.x,core.size.y)*0.3),Oxide.MINT,2.4,9.0,true,true)

func _tie(building: int,from: Vector2,dashed: bool) -> void:
	var node: Node3D=app.view.building_nodes.get(building)
	if node==null or app.camera.is_position_behind(node.global_position): return
	var to: Vector2=app.camera.unproject_position(node.global_position+Vector3.UP)
	if from.distance_to(to)<20: return
	if dashed: draw_dashed_line(from,to,Oxide.MINT,2.0,9.0)
	else: draw_line(from,to,Color(Oxide.MINT,0.8),1.4,true)
