extends Node3D
const Station=preload("res://scripts/substation.gd")
const RidgeSpurs=preload("res://scripts/ridge_spurs.gd")
const BridgeLayout = preload("res://scripts/bridge_layout.gd")

const Accordion = preload("res://scripts/settler_accordion.gd")
const CameraRig = preload("res://scenes/camera_rig.tscn")
const GoodsGraph = preload("res://scripts/goods_graph.gd")
const ResearchPanel = preload("res://scripts/research_panel.gd")
const GameMenu=preload("res://scripts/game_menu.gd")
const ShadowSettings=preload("res://scripts/shadow_settings.gd")
const Oxide:=preload("res://scripts/oxide.gd")
var shadow_settings=ShadowSettings.new()
var game_menu: GameMenu
var menu_button: Button
var menu_previous_speed: float=Definitions.DEFAULT_SPEED
var debug_terminal: PanelContainer
var terminal_previous_speed: float=Definitions.DEFAULT_SPEED
var skills_label: Label
var building_progress_bar: ProgressBar
var building_panel: PanelContainer
## The plates around the selection (scripts/selection_plates.gd). The full panels are their details,
## open only while details_open; without a selection the settlement panel shows while settlers_open.
var plates: Control
var details_open := false
var settlers_open := false
var speed_keys: Dictionary = {}
var shown_speed := -1.0
## Where a building being placed was set down; null while it follows the pointer.
var site_tile: Variant = null
var site_error := ""
var settler_inspector: VBoxContainer
var save_manager=preload("res://scripts/save_manager.gd").new()
var save_panel: PanelContainer

const SAVE_PATH: String = "user://settlement.json"
const CREAM = Color("f1ebe0")
const MUTED = Color("c3b2a7")
const GOLD = Color("a9cdb8")
var simulation=preload("res://scripts/simulation_session.gd").new()
var state:WorldSnapshot:
	get: return simulation.snapshot

func _command(kind:String,args:Dictionary={}) -> Dictionary:
	var result:Dictionary=simulation.submit(kind,args)
	_sync_snapshot()
	return result

func _sync_snapshot() -> void:
	if is_instance_valid(view):
		if view.state!=null and Station.claimed(state.frontier.station) and not Station.claimed(view.state.frontier.station):
			message(Station.claim_label()+" · Permanent construction unlocked")
		if view.state!=null and is_instance_valid(notice):
			for key in state.frontier.expeditions:
				var trip:Dictionary=state.frontier.expeditions[key]
				if trip.arrived and not view.state.frontier.expeditions.get(key,{}).get("arrived",false):
					message("Expedition reached the Southwest · Open Regions to talk to a refugee")
					break
			var books=preload("res://scripts/workshop_manuals.gd")
			if books.shared(state) and not books.shared(view.state):
				message("Manual sharing unlocked · all workshops now share their libraries")
			elif books.library(state)!=books.library(view.state) and books.library(state).size()>0:
				for domain in books.library(state):
					var entry:Dictionary=books.library(state)[domain]
					var old:Dictionary=books.library(view.state).get(domain,{})
					if books.count(entry)>books.count(old):
						message("Training manuals recovered · check the ruin for volumes or a workshop for sets")
						break
		view.state=state
	if is_instance_valid(research_panel): research_panel.model=state.research
	if is_instance_valid(goods_graph): goods_graph.model=state
	if state!=null and int(state.combat_alert_revision)>combat_alert_seen:
		combat_alert_seen=int(state.combat_alert_revision)
		# An enemy sighting drops fast-forward to the slowest level.
		var slowest: float=Definitions.SPEED_LEVELS[0]
		if speed>0: speed=slowest
		previous_speed=slowest; menu_previous_speed=slowest; terminal_previous_speed=slowest
		if is_instance_valid(notice): message(state.combat_alert_text)

func _edit_settler(id:int,field:String,value:Variant) -> void:
	_command("edit_settler",{"settler":id,"field":field,"value":value})

func _edit_building(id:int,field:String,value:Variant) -> void:
	_command("edit_building",{"building":id,"field":field,"value":value})
var view: WorldView
var camera_controller = CameraRig.instantiate()
# Compatibility accessors for selection/focus callers. Camera state belongs to the rig.
var camera: Camera3D:
	get: return camera_controller.camera
var camera_target: Vector3:
	get: return camera_controller.target
	set(value): camera_controller.target = value
var yaw: float:
	get: return camera_controller.yaw
	set(value): camera_controller.yaw = value
var tilt: float:
	get: return camera_controller.tilt
	set(value): camera_controller.tilt = value
var distance: float:
	get: return camera_controller.distance
	set(value): camera_controller.distance = value
var combat_alert_seen:=0
var speed: float = Definitions.DEFAULT_SPEED
var previous_speed: float = Definitions.DEFAULT_SPEED
var selected_kind: String = ""
var selected_id: int = -1
const RetortGas=preload("res://scripts/retort_gas.gd")
const Fields=preload("res://scripts/underground_fields.gd")
var build_kind: String = ""
var build_rotation: int = 0
var retort_preview:BuildingData
var last_preview: String = ""
const ConveyorRoute = preload("res://scripts/conveyor_route.gd")
const Enclosures = preload("res://scripts/enclosures.gd")
## Goods show as 60 px icons, named only on hover (owner, 10 December 2026).
const Icons = preload("res://scripts/good_icons.gd")
## Drawing a hall (enclosures.gd): its kind, and the corner tile the drag began on.
## A conveyor being laid (conveyor_route.gd): for each anchor set so far, the turning points up to it.
var route: Array = []
## Take the other way round where two are open.
var route_other := false
## What is shown now: {points, error, pieces, key, at}.
var route_plan: Dictionary = {}
## Section -> [why it cannot stand there or "", when that was found].
var route_checks: Dictionary = {}
const ROUTE_CHECK_LASTS := 3000
var enclosure_kind: String = ""
var enclosure_anchor: Variant = null
## Hanging a poster on a hall: the halls stay closed while it is chosen.
var poster_tool: bool = false
## What the world shows (the view menu, the eye at the bottom left): halls keep their
## roofs (H toggles it; while roofs are hidden, every hall is cut away), and trees.
var roofs_shown: bool = true
var trees_shown: bool = true
var view_menu: PanelContainer
var ui: Control
var inspector: VBoxContainer
var roster: Accordion
var goods_graph: GoodsGraph
var research_panel: ResearchPanel
var food_button: Button
var food_popup: PanelContainer
var metrics: Button
var clock_label: Label
var notice: Label
var build_hint: Label
var live_details: Label
var recipe_row: HBoxContainer
var top_bar: PanelContainer
## The top-right cluster, and the corner figures (owner, 11 December 2026).
var top_right: PanelContainer
var food_stat: Button
var water_stat: Button
var needs_stat: Button
var power_stat: Button
var region_stat: Button
var loyalty_stat: Button
var pause_button: Button
## The selected building's fact chips: icon, figure, meaning on hover (staff, build, beds, size, power).
var building_facts: Dictionary = {}
## The selected settler's fact chips (food, water, sleep, warmth, carrying, work, walking).
var settler_facts: Dictionary = {}
const HudIcons = preload("res://scripts/hud_icons.gd")
const Power = preload("res://scripts/power_network.gd")
const AMBER = Color("e5b66a")
const WELL = Color("9fd08a")
var happy_slider: HSlider
var health_slider: HSlider
var access_sliders: Dictionary = {}
var component_sliders: Dictionary = {}
var carry_amount_control: SpinBox
var carry_goods_control: OptionButton
var ui_timer: float = 0
var notice_time: float = 0
var founders_panel: Control
var build_panel: PanelContainer
var build_scroll: ScrollContainer
var build_toggle: Button
var log_panel: PanelContainer
var log_text: TextEdit
var log_revision: int = -1

func _ready() -> void:
	var log_error = DebugLog.start()
	if log_error != OK: push_warning("Could not open diagnostic log: " + error_string(log_error))
	if "--neighbourhood" in OS.get_cmdline_user_args():
		camera_target=Vector3(-130,0,360)
		distance=195
	simulation.create_map()
	shadow_settings.load_preferences()
	_create_view()
	camera_controller.height_sampler=func(point: Vector3) -> float:
		return RidgeSpurs.surface(point,state.walking_surface_height(point))
	add_child(camera_controller)
	_update_camera()
	_create_ui()
	game_menu=GameMenu.new()
	game_menu.preferences=shadow_settings
	ui.add_child(game_menu)
	save_panel=preload("res://scripts/save_panel.gd").new()
	save_panel.manager=save_manager
	save_panel.session=simulation
	ui.add_child(save_panel)
	save_panel.closed.connect(func(): save_panel.hide(); game_menu.menu_panel.show())
	save_panel.saved.connect(func(_path): message("Settlement saved."))
	save_panel.loaded.connect(func(_path):
		save_panel.hide(); game_menu.close_menu(); _restore_loaded_view())
	game_menu.save_requested.connect(func(): _open_saves("save"))
	game_menu.load_requested.connect(func(): _open_saves("load"))
	debug_terminal=preload("res://scripts/debug_terminal.gd").new()
	ui.add_child(debug_terminal)
	debug_terminal.closed.connect(_close_terminal)
	debug_terminal.command_entered.connect(func(command: String) -> void:
		var count: int = state.buildings.size()
		debug_terminal.append_line(_command("cheat",{"command":command}).message)
		if state.buildings.size() != count: view.refresh_buildings()
		research_panel.refresh())
	game_menu.resumed.connect(func() -> void:
		speed=menu_previous_speed
		camera_controller.input_blocked=false)
	game_menu.settings_applied.connect(func() -> void:
		shadow_settings.apply_to(view,distance)
		message("Graphics settings applied."))
	_refresh_roster()
	_refresh_summary()
	_show_overview()
	if "--smoke-test" in OS.get_cmdline_user_args():
		_smoke_test.call_deferred()

func _exit_tree() -> void:
	DebugLog.close()

func _create_view() -> void:
	if view != null:
		remove_child(view)
		view.queue_free()
	view = WorldView.new()
	add_child(view)
	view.build(state)
	shadow_settings.apply_to(view,distance)
	view.set_trees_shown(trees_shown)

func _physics_process(delta: float) -> void:
	if speed > 0:
		simulation.advance_real_seconds(delta, speed)
		_sync_snapshot()
	view.update_people(delta if speed > 0 else 0.0,speed)
	if not game_menu.visible: view.update_lighting(speed,simulation.water_clock())
	shadow_settings.update_distance(view,distance)
	if selected_kind == "settler":
		var s = _selected_settler()
		if s != null:
			view.selection.position = s.position + Vector3.UP * state.walking_surface_height(s.position)

func _process(delta: float) -> void:
	_update_preview()
	_update_halls()
	build_hint.get_parent().visible = not build_hint.text.is_empty() and build_kind.is_empty()
	ui_timer += delta
	if ui_timer >= 0.2:
		ui_timer = 0
		DebugLog.flush_engine_errors()
		if log_panel.visible and log_revision != DebugLog.revision:
			log_revision = DebugLog.revision
			log_text.text = DebugLog.tail()
			log_text.scroll_vertical = log_text.get_line_count()
		_refresh_summary()
		if research_panel.visible: research_panel.refresh()
		_refresh_live_details()
		view.show_path(_selected_settler())
	if notice_time > 0:
		notice_time -= delta
		if notice_time <= 0: notice.text = ""

func _update_camera() -> void:
	camera_controller.update_camera()

func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode==KEY_F12:
			_toggle_terminal()
			get_viewport().set_input_as_handled()
			return
		if debug_terminal!=null and debug_terminal.visible:
			if event.keycode==KEY_ESCAPE:
				_close_terminal()
				get_viewport().set_input_as_handled()
			return
	if event is InputEventKey and event.pressed and not event.echo and (event.physical_keycode==KEY_ESCAPE or event.keycode==KEY_ESCAPE):
		if food_popup!=null and food_popup.visible:
			food_popup.hide()
			get_viewport().set_input_as_handled()
			return
		if view_menu!=null and view_menu.visible:
			view_menu.set_open(false)
			get_viewport().set_input_as_handled()
			return
		if save_panel.visible:
			if save_panel.confirmation.visible: save_panel.confirmation.hide()
			else: save_panel.hide(); game_menu.menu_panel.show()
		elif goods_graph.visible or research_panel.visible: _close_overlays()
		elif game_menu.visible: game_menu.escape()
		elif plates.close_lists(): plates.refresh()
		else: _open_menu()
		get_viewport().set_input_as_handled()
		return
	if game_menu.visible:
		return
	if view_menu!=null and view_menu.visible and event is InputEventMouseButton and event.pressed:
		view_menu.close_unless_on(ui.get_global_mouse_position())
	if food_popup!=null and food_popup.visible:
		if event is InputEventMouseButton and event.pressed:
			var point=ui.get_global_mouse_position()
			if not food_popup.get_global_rect().has_point(point) and not food_button.get_global_rect().has_point(point): food_popup.hide()
		elif event is InputEventKey and event.pressed and event.physical_keycode==KEY_ESCAPE:
			food_popup.hide()
			get_viewport().set_input_as_handled()
			return
	if not event is InputEventKey or not event.pressed or event.echo: return
	var focus = get_viewport().gui_get_focus_owner()
	if focus is LineEdit or focus is TextEdit: return
	match event.physical_keycode:
		KEY_T:
			_toggle_overlay("research")
			get_viewport().set_input_as_handled()
		KEY_G:
			_toggle_overlay("goods")
			get_viewport().set_input_as_handled()
		KEY_ESCAPE:
			if goods_graph.visible or research_panel.visible:
				_close_overlays()
				get_viewport().set_input_as_handled()

func _close_overlays() -> void:
	goods_graph.hide()
	research_panel.hide()
	camera_controller.input_blocked = false

func _toggle_terminal() -> void:
	if debug_terminal.visible:
		_close_terminal()
		return
	if game_menu.visible: return
	_close_overlays()
	_set_build_panel(false)
	log_panel.hide()
	food_popup.hide()
	terminal_previous_speed=speed
	speed=0
	camera_controller.input_blocked=true
	ui.move_child(debug_terminal,-1)
	debug_terminal.open()

func _close_terminal() -> void:
	debug_terminal.hide()
	debug_terminal.command.release_focus()
	speed=terminal_previous_speed
	camera_controller.input_blocked=false

func _open_menu() -> void:
	if debug_terminal.visible: _close_terminal()
	if game_menu.visible:
		game_menu.escape()
		return
	_close_overlays()
	_cancel_build()
	_set_build_panel(false)
	log_panel.hide()
	food_popup.hide()
	menu_previous_speed=speed
	speed=0
	camera_controller.input_blocked=true
	ui.move_child(game_menu,-1)
	game_menu.open_menu()

func _toggle_overlay(kind: String) -> void:
	food_popup.hide()
	var panel = goods_graph if kind == "goods" else research_panel
	var opening: bool = not panel.visible
	_close_overlays()
	if opening:
		_cancel_build()
		panel.show()
		if kind == "goods": goods_graph.show_all(state)
		else: research_panel.refresh()
		camera_controller.input_blocked = true

func _unhandled_input(event: InputEvent) -> void:
	if debug_terminal.visible: return
	if game_menu.visible: return
	if goods_graph.visible or research_panel.visible: return
	camera_controller.handle_input(event)
	if event is InputEventMouseButton and not event.pressed and event.button_index == MOUSE_BUTTON_LEFT and enclosure_anchor != null:
		_finish_enclosure(event.position)
	if event is InputEventMouseButton and event.pressed:
		match event.button_index:
			MOUSE_BUTTON_LEFT:
				if event.meta_pressed or event.ctrl_pressed:
					_context_order(event.position, event.shift_pressed)
				elif poster_tool:
					_place_poster(event.position)
				elif not enclosure_kind.is_empty():
					var corner: Variant = _ground_point(event.position)
					if corner != null:
						enclosure_anchor = Definitions.world_tile(corner)
						last_preview = ""
				elif not build_kind.is_empty():
					_click_site(event)
				else:
					_pick(event.position)
			MOUSE_BUTTON_RIGHT:
				if not route.is_empty():
					step_back_route()
				elif not build_kind.is_empty() or not enclosure_kind.is_empty() or poster_tool:
					_cancel_build()
				else:
					_context_order(event.position, event.shift_pressed)
	if event is InputEventKey and event.pressed and not event.echo:
		match event.physical_keycode:
			KEY_F11:
				DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN else DisplayServer.WINDOW_MODE_FULLSCREEN)
			KEY_ESCAPE:
				if log_panel.visible: log_panel.hide()
				elif not build_kind.is_empty() or not enclosure_kind.is_empty() or poster_tool: _cancel_build()
				else: _set_build_panel(false)
			KEY_B: _set_build_panel(not build_panel.visible)
			KEY_R:
				rotate_site()
			KEY_ENTER, KEY_KP_ENTER: confirm_site()
			KEY_SPACE: _toggle_pause()
			KEY_F: _focus_selected()
			KEY_HOME: camera_controller.survey(Vector2(100,99),0.3,0.85,90)
			KEY_C: camera_controller.survey(Vector2(2320,Definitions.Extent.shore(2320)+2),0.88,0.16,86)
			KEY_V: camera_controller.survey(Definitions.Extent.placed(Vector2(1450,-8450)),0.04,0.56,815)
			KEY_P: _survey_blockade()
			KEY_J: _survey_plateau(Definitions.Extent.placed(Vector2(-3190,10490)),2.78,.53,810)
			KEY_U: _survey_plateau(Definitions.Extent.placed(Vector2(40,10290)),-.67,.84,735)
			KEY_K: _survey_plateau(Definitions.Extent.placed(Vector2(2320,-3860)),.43,.35,815)
			KEY_L: camera_controller.survey(Definitions.Extent.placed(Vector2(2300,9990)),3.34,0.32,820)
			KEY_N: _survey_climb()
			KEY_I: _survey_fork()
			KEY_O: _survey_pass(event.shift_pressed)
			KEY_Y:
				if event.shift_pressed: _survey_wall()
				else: _survey_bay()
			KEY_M: camera_controller.survey(Definitions.Extent.placed(Vector2(4860,120)),-1.08,0.15,540)
			KEY_H: _set_roofs(not roofs_shown)
			KEY_F5: _save()
			KEY_F9: _load()

var next_climb:=0
var next_fork:=0
var next_pass:=0

func _survey_fork() -> void:
	for i in RidgeSpurs.Trails.sites.size():
		var site:Dictionary=RidgeSpurs.Trails.sites[next_fork]
		next_fork=(next_fork+1)%RidgeSpurs.Trails.sites.size()
		var fork:Dictionary=site.fork
		if fork.is_empty(): continue
		var centre:Vector2=fork.junction.lerp(Vector2(fork.goal),.5)
		camera_controller.survey(centre,RidgeSpurs.Trails.bearing(site),.8,170.)
		message("%s · Footpath from %s · %.0f m" % [fork.name,site.name,fork.level])
		return

var next_blockade:=0

func _survey_blockade() -> void:
	var sites:=Definitions.Extent.blockades.values()
	var gate:Dictionary=sites[next_blockade]
	next_blockade=(next_blockade+1)%sites.size()
	camera_controller.survey(gate.centre,atan2(gate.direction.x,gate.direction.y)+.27,1.13,clampf(gate.spine.size()*9.,98.,230.))
	var kind:="Low saddle" if gate.road<0 else "Paved pass"
	var status:="Open" if gate.id in state.frontier.recovered_houses else "Survey and salvage the wreckage to reopen"
	if gate.id not in state.frontier.recovered_houses: kind+=" · %d vehicles"%gate.vehicles.size()
	message("%s · %s · P for next crossing"%[kind,status])

var next_wall:=0

func _survey_wall() -> void:
	# Visit one representative section per road, then each low saddle.
	var walls:Dictionary=RidgeSpurs.Trails.ROADS.get_meta("walls")
	var crossings:=range(Definitions.Extent.passes.size())
	for gate in Definitions.Extent.blockades.values():
		if gate.road<0: crossings.append(-gate.id)
	for step in crossings.size():
		var id:int=crossings[next_wall]
		next_wall=(next_wall+1)%crossings.size()
		for patch in walls.values():
			for wall in patch:
				if wall.road!=id: continue
				var rows:PackedFloat32Array=wall.rows
				var i:=(rows.size()/7/2)*7
				var angle:=atan2(-rows[i+4],-rows[i+5])
				camera_controller.survey(Vector2(rows[i],rows[i+2]),angle+.92,.61,53.)
				message("Retaining wall · Shift+Y for next crossing")
				return

var next_bay:=0

func _survey_bay() -> void:
	const Land=Definitions.Extent
	for i in Land.passes.size():
		var road:Dictionary=Land.passes[next_bay]
		next_bay=(next_bay+1)%Land.passes.size()
		if road.bays.is_empty(): continue
		var point:Vector2=road.bays[road.bays.size()/2]
		var axis:Vector2=Vector2(road.goal-road.start)
		camera_controller.survey(point,atan2(axis.x,axis.y)+.45,.94,100.)
		message("%s – %s · %d passing bays" % [Land.REGIONS[road.regions[0]],Land.REGIONS[road.regions[1]],road.bays.size()])
		return

func _survey_pass(bends:bool=false) -> void:
	const Land=Definitions.Extent
	var road:Dictionary=Land.passes[next_pass]
	next_pass=(next_pass+1)%Land.passes.size()
	var dir:Vector2=road.facing if bends else road.bearing
	if bends:
		camera_controller.survey(road.bend,atan2(dir.x,dir.y)+.25,.99,235.)
	else:
		camera_controller.survey(Vector2(road.crest),atan2(dir.x,dir.y)+.28,.59,185.)
	var kind:="Single-track dirt" if road.lanes==1 else "%d lanes · Paved"%road.lanes
	if road.gate!=-1 and road.gate not in state.frontier.recovered_houses: kind+=" · Blocked"
	message("%s – %s · %s · %d%% · %.0f m" % [Land.REGIONS[road.regions[0]],Land.REGIONS[road.regions[1]],kind,road.fraction*100.,road.level])

func _survey_climb() -> void:
	var site:Dictionary=RidgeSpurs.Trails.sites[next_climb]
	next_climb=(next_climb+1)%RidgeSpurs.Trails.sites.size()
	camera_controller.survey(Vector2(site.origin)+Vector2.ONE*160.,RidgeSpurs.Trails.bearing(site),.59,285.)
	message("%s · %s · %.0f m ascent" % [site.name,"Pickup track" if site.pickup else "Footpath",site.level-site.base])

func _survey_plateau(at:Vector2,bearing:float,angle:float,zoom:float) -> void:
	camera_controller.survey(at,bearing,angle,zoom)
	var region:=Definitions.Extent.region_name(Definitions.world_tile(camera_target))
	message("%s · %.0f m" % [region,camera_target.y])

func _ground_point(screen: Vector2) -> Variant:
	return preload("res://scripts/terrain_elevation.gd").raycast(state.terrain_heights,camera.project_ray_origin(screen),camera.project_ray_normal(screen),RidgeSpurs.surface)

func _context_order(screen: Vector2, force_move: bool = false) -> void:
	var s = _selected_settler()
	var target: Dictionary = {}
	var origin = camera.project_ray_origin(screen)
	var query = PhysicsRayQueryParameters3D.create(origin, origin + camera.project_ray_normal(screen) * camera.far)
	var hit = get_world_3d().direct_space_state.intersect_ray(query)
	if not force_move and not hit.is_empty():
		var collider: Object = hit.collider
		var category: String = str(collider.get_meta("category", ""))
		if category in ["building", "resource", "ground_good", "cart", "ruin", "excavation", "substation", "yard"]:
			target = {"kind": category, "id": int(collider.get_meta("entity_id", -1))}
	var point: Variant = _ground_point(screen)
	if not hit.is_empty() and hit.collider.has_meta("bridge_deck"):
		point = hit.position
	if not force_move and target.is_empty() and point != null:
		target = state.nearby_work_target(point)
	if selected_kind=="cart":
		var cart=state.Carts.get_cart(state,selected_id)
		if point==null or cart.is_empty(): return
		var tile=Definitions.world_tile(point)
		if target.get("kind")=="ground_good":
			var accepted:bool=_command("pickup",{"settler":int(cart.driver),"pile":int(target.id)}).ok
			message("Driver dispatched to load goods." if accepted else "Needs a boarded driver, compatible cargo, free capacity and a reachable load.")
			return
		var yard:=_yard_of(target)
		if not yard.is_empty():
			message(_command("yard_vehicle",{"cart":selected_id,"yard":yard}).message)
			return
		if target.get("kind")=="substation":
			message(_command("station_vehicle",{"cart":selected_id}).message)
			return
		if target.get("kind")=="building":
			var building=state.get_building(int(target.id))
			if not BridgeLayout.supports(building.kind): tile=building.entrance_tile()
			if state.Industry.Loose.is_store(building.kind) and state.Carts.single_good(cart):
				message(_command("load_vehicle",{"cart":selected_id,"building":building.id}).message)
				return
			if Definitions.general_store(building.kind):
				_command("cart_unload",{"cart":selected_id})
				return
		elif target.get("kind")=="resource":
			for candidate in state.Access.resource_tiles(state.resources[int(target.id)].cell):
				if state.walkable(candidate):
					tile=candidate
					break
		if target.get("kind")=="ruin":
			var site:=state.Frontier.salvage_site(target.id,state.frontier.station)
			if not site.is_empty(): tile=state.Frontier.Factory.dock(site,cart)
		if not Definitions.Extent.permits(tile,state.Carts.access(cart)):
			var track:=Definitions.Extent.trails[tile]
			if track.y&Definitions.Extent.PASS:
				message("Lorries need a paved pass. This dirt road only fits a pickup.")
				return
			if track.y&Definitions.Extent.FORK:
				message("Footpath only beyond the junction.")
				return
			var site:Dictionary=RidgeSpurs.Trails.sites[track.z]
			if not site.pickup: message("Footpath only. People and wheelbarrows can climb here.")
			elif cart.get("vehicle_kind")=="lorry": message("This track is too narrow for lorries.")
			else: message("Choose the centre of the track or landing to clear the wall.")
			return
		message("Cart destination assigned." if _command("cart_order",{"cart":selected_id,"tile":tile,"site":not target.is_empty()}).ok else "Assign a driver and choose a reachable destination.")
		return
	if not target.is_empty():
		if target.kind=="enemy":
			if s!=null: message("Attacking." if _command("attack",{"settler":s.id,"enemy":int(target.id)}).ok else "Cannot attack this target.")
			return
		var yard:=_yard_of(target)
		if not yard.is_empty() and (target.kind=="yard" or (s!=null and s.carried_amount>0)):
			if s!=null and s.carried_amount>0: message(_command("yard_delivery",{"settler":s.id,"yard":yard}).message)
			else: _select("yard",target.id)
			return
		if target.kind=="substation":
			if s!=null and s.carried_amount>0: message(_command("station_delivery",{"settler":s.id}).message)
			else: _select("substation",0)
			return
		if target.kind=="cart":
			if s!=null:
				var cart=state.Carts.get_cart(state,int(target.id))
				if cart.get("broken",false): message(_command("cart_salvage",{"cart":int(target.id),"settler":s.id}).message)
				elif s.carried_amount>0: message(_command("cart_deliver",{"cart":int(target.id),"settler":s.id}).message)
				else: message("Driver assigned." if _command("cart_driver",{"cart":int(target.id),"settler":s.id}).ok else "Cart already staffed or unreachable.")
			return
		if target.kind=="ruin":
			if s != null:
				var order = _command("recover_ruin", {"settler":s.id,"ruin":target.id})
				if target.id==Station.LORRY_ID or state.Frontier.RUINS[target.id].has("wreck"):
					message("Surveying the wreck." if order.ok else "Select the wreck to collect surveyed goods or assign a Survival settler.")
					return
				if state.Frontier.SALVAGE_SITES.has(target.id):
					message("Surveying the %s." % state.Frontier.SALVAGE_SITES[target.id].title if order.ok else "Select the ruin to check sections and assign a free Survival settler.")
					return
				message("Exploring the %s." % state.Frontier.RUINS[target.id].name.to_lower() if order.ok else "Requires Survival and an accessible, unsalvaged ruin.")
			return
		if target.kind=="excavation":
			message("Build a Digsite within 5m of this patch and assign workers to it.")
			return
		if target.kind=="ground_good":
			if s!=null:
				message(s.display_name+" will pick up these goods and wait." if _command("pickup",{"settler":s.id,"pile":int(target.id)}).ok else "Cannot pick up: full hands, unsupported goods, or no route.")
			return
		if target.kind == "resource" and not state.can_recover(state.resources[int(target.id)].good):
			message("Our settlers don't know how to recover this. They might need better tools.")
			return
		if s == null: return
		if target.kind == "building" and BridgeLayout.supports(state.get_building(int(target.id)).kind) and not state.get_building(int(target.id)).under_construction:
			if point != null and _command("move",{"settler":s.id,"tile":Definitions.world_tile(point)}).ok:
				message(s.display_name + " is walking onto the bridge.")
			else: message("That bridge crossing is unavailable.")
			return
		var accepted: bool = false
		var rejection: String = "Cannot assign: no worker slot, exhausted resource, or unreachable target."
		if target.kind == "building":
			var result:=_command("assign",{"settler":s.id,"job":"Work","building":int(target.id)})
			accepted=result.ok
			if not result.message.is_empty(): rejection=result.message
		else:
			accepted = _command("assign_resource",{"settler":s.id,"resource":int(target.id)}).ok
		DebugLog.write("INFO" if accepted else "WARN", "context_assignment", {"settler": s.id, "target": target, "accepted": accepted}, state.elapsed)
		message("%s assigned to %s." % [s.display_name, state.get_building(target.id).display_name if target.kind == "building" else Definitions.RESOURCE_TYPES[state.resources[target.id].good].name] if accepted else rejection)
		_show_settler(s)
		return
	if point != null and s != null:
		if _command("move",{"settler":s.id,"tile":Definitions.world_tile(point)}).ok:
			message("%s is walking at %.2f m/game-s." % [s.display_name, s.walking_speed()])
			_show_settler(s)
		else: message("That destination is blocked or unreachable.")

## The repairable site a click landed on, unless that module already works.
func _yard_of(target:Dictionary) -> String:
	if target.get("kind")=="yard": return state.Restoration.SITES.keys()[int(target.id)]
	if target.get("kind")!="building": return ""
	var b=state.get_building(int(target.id))
	return b.stats.yard if state.Restoration.broken(b) else ""

func _visit_yard(key:String) -> void:
	camera_target=state.Restoration.centre(key)
	distance=maxf(70.,state.Restoration.SITES[key].area.size.y*2.5)
	_update_camera()
	_select("yard",state.Restoration.SITES.keys().find(key))

func _show_yard(key:String,building:int=-1) -> void:
	_clear_inspector()
	var panel:=preload("res://scripts/restoration_panel.gd").new()
	inspector.add_child(panel)
	building_panel.priority_button.hide()
	panel.build(self,key,building)

func _pick(screen: Vector2) -> void:
	var origin = camera.project_ray_origin(screen)
	var query = PhysicsRayQueryParameters3D.create(origin, origin + camera.project_ray_normal(screen) * camera.far)
	var hit = get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		selected_kind = ""
		selected_id = -1
		view.selection.visible = false
		view.show_access_markers()
		roster.deselect_all()
		details_open = false
		_show_overview()
		return
	var collider: Object = hit.collider
	_select(str(collider.get_meta("category", "")), int(collider.get_meta("entity_id", -1)))

func _select(kind: String, id: int) -> void:
	_set_build_panel(false)
	selected_kind = kind
	selected_id = id
	view.show_access_markers(id if kind=="building" else -1)
	if kind != "settler": roster.deselect_all()
	match kind:
		"enemy":
			preload("res://scripts/defence_panel.gd").show_enemy(self,id)
			for enemy in state.enemies:
				if enemy.id==id: view.select_at(enemy.position,Vector2(1.3,1.3))
		"yard":
			var key:String=state.Restoration.SITES.keys()[id]
			view.select_at(state.Restoration.centre(key),Vector2(state.Restoration.SITES[key].area.size)*Definitions.TILE_SIZE)
			var parts:Array=state.Restoration.modules(state,key)
			# Once a lone module is repaired, its yard matters only while equipment lies there.
			if parts.size()==1 and (state.Restoration.broken(parts[0]) or state.frontier.yards[key].stores.is_empty()): _select("building",parts[0].id)
			else: _show_yard(key)
		"substation":
			view.select_at(Station.centre(state.frontier.station),Vector2(Station.area(state.frontier.station).size)*Definitions.TILE_SIZE)
			_clear_inspector()
			_label(inspector,"REPAIRABLE SITES",14,GOLD)
			for key in state.Restoration.SITES:
				var away:float=state.Restoration.centre(key).distance_to(Definitions.tile_center(state.depot))
				_button(inspector,"%s · %.1f km"%[state.Restoration.SITES[key].title,away/1000.],_visit_yard.bind(key)).name=key.to_pascal_case()
			var panel:=preload("res://scripts/substation_panel.gd").new()
			panel.name="Substation"
			inspector.add_child(panel)
			panel.build(self)
			preload("res://scripts/expedition_panel.gd").new().build(self,Station.REGION_ID)
		"cart", "ruin", "excavation":
			if kind=="ruin" and id==Station.LORRY_ID:
				view.frontier_view.station.select_lorry(view)
				preload("res://scripts/frontier_panel.gd").show_panel(self,kind,id)
				return
			var point=Vector3(143,0,105)
			if kind=="cart": point=state.Carts.position(state.Carts.get_cart(state,id))
			elif kind=="ruin": point=state.Frontier.ruin_center(id,state.frontier.omitted_houses)
			var size := Vector2(2,3) if kind=="cart" else Vector2(10,10)
			if kind=="ruin": size = Vector2(state.Frontier.RUINS[id].area.size) * Definitions.TILE_SIZE
			if kind=="ruin" and state.Frontier.RUINS[id].has("blockade"):
				view.frontier_view.select_blockade(id)
			elif kind=="ruin" and state.Frontier.RUINS[id].has("wing"):
				view.frontier_view.select_wings(point,size,state.Frontier.RUINS[id].wing*Definitions.TILE_SIZE,state.Frontier.RUINS[id].get("east",false))
			else:
				view.select_at(point,size)
			preload("res://scripts/frontier_panel.gd").show_panel(self,kind,id)
		"settler":
			var s = _selected_settler()
			if s == null: return
			if s.cart_id>=0:
				_select("cart",s.cart_id)
				return
			view.select_at(s.position, Vector2(1.3, 1.3))
			_show_settler(s)
			roster.select_id(id)
		"building":
			var b = state.get_building(id)
			view.select_at(b.world_position(), Vector2(b.footprint()) * 2, b)
			_show_building(b)
		"enclosure":
			var hall: Dictionary = Enclosures.get_hall(state, id)
			if hall.is_empty(): return
			var r: Rect2i = Enclosures.rect(hall)
			view.select_at(_hall_centre(r), Vector2(r.size) * Definitions.TILE_SIZE)
			_show_enclosure(hall)
		"resource":
			var r: Dictionary = state.resources[id]
			view.select_at(Definitions.tile_center(r.cell), Vector2(2, 2))
			_show_resource(r)
		"ground_good":
			var pile: Dictionary = state.ground_goods[id]
			view.select_at(Definitions.tile_center(pile.cell),Vector2(1.4,1.4))
			_clear_inspector()
			_label(inspector,"LOOSE GOODS",13,GOLD)
			inspector.add_child(Icons.term(str(pile.good)))
			live_details=_label(inspector,"",14,MUTED)
			_hint(inspector,"Select a settler, then secondary-click this pile to pick it up and wait. Secondary-click Storage to deliver carried goods.")
			_refresh_live_details()

func _selected_settler() :
	if selected_kind != "settler": return null
	return state.get_settler(selected_id)

func _update_preview() -> void:
	if poster_tool:
		_update_poster_preview(get_viewport().get_mouse_position())
		return
	if not enclosure_kind.is_empty():
		_update_enclosure_preview(get_viewport().get_mouse_position())
		return
	if build_kind.is_empty():
		view.preview.visible = false
		return
	if not route.is_empty():
		_update_route_preview(_route_target())
		return
	var tile: Vector2i
	if retort_preview!=null: tile = retort_preview.tile
	elif site_tile != null: tile = site_tile
	else:
		# Over the interface the building waits where it was, rather than jumping under a plate.
		if get_viewport().gui_get_hovered_control() != null and not last_preview.is_empty(): return
		var point: Variant = _ground_point(get_viewport().get_mouse_position())
		if point == null: return
		tile = Definitions.world_tile(point)
	var error: String = state.placement_error(build_kind, tile, build_rotation)
	var survey:=Fields.placement_hint(state,build_kind,tile) if Fields.supports(build_kind) else ""
	var key: String = "%s:%s:%d:%s:%s" % [build_kind, tile, build_rotation, error, survey]
	if key != last_preview:
		last_preview = key
		view.show_preview(build_kind, tile, build_rotation, error.is_empty())
		site_error = error if survey.is_empty() else (error + " · " + survey).trim_prefix(" · ")
		site_error = Oxide.grades(site_error)
		build_hint.text = site_error if retort_preview==null or not error.is_empty() else "Click the highlighted site to build · Right-click to cancel"

## A click sets the building down to look at and turn; ✓, Enter or a second click on it builds.
## A double click builds at once.
func _click_site(event: InputEventMouseButton) -> void:
	var point: Variant = _ground_point(event.position)
	if point == null: return
	var tile: Vector2i = Definitions.world_tile(point)
	if retort_preview!=null:
		_place_tile(tile)
		return
	if routing():
		_click_route(tile)
		return
	if site_tile != null:
		var size: Vector2i = Definitions.BUILDINGS[build_kind].size
		if build_rotation % 2 == 1: size = Vector2i(size.y, size.x)
		if event.double_click or Rect2i(site_tile, size).has_point(tile):
			confirm_site()
			return
	site_tile = tile
	last_preview = ""
	_update_preview()

func confirm_site() -> void:
	if retort_preview!=null:
		_place_tile(retort_preview.tile)
		return
	if route_plan.get("points", []).size() > 1 or not state.conveyor_pieces(build_kind, route_plan.get("points", [])).is_empty():
		_place_route()
		return
	if site_tile != null and not build_kind.is_empty(): _place_tile(site_tile)

func unpin_site() -> void:
	if not route.is_empty():
		step_back_route()
		return
	site_tile = null
	last_preview = ""

func rotate_site() -> void:
	if retort_preview!=null: return
	if route_plan.get("points", []).size() > 1:
		route_other = not route_other
		route_plan = {}
		return
	if not build_kind.is_empty(): build_rotation = (build_rotation + 1) % 4

## Conveyors are laid from anchor to anchor, and bend by themselves on the way.
func routing() -> bool:
	return not build_kind.is_empty() and ConveyorRoute.supports(build_kind)

## The first click sets where the belt starts and each one after it fixes the way so far.
## Clicking the last anchor again, or a double click, builds.
func _click_route(tile: Vector2i) -> void:
	if route.is_empty():
		route = [[tile]]
	elif _on_last_anchor(tile):
		_update_route_preview(route[-1][-1])
		confirm_site()
		return
	else:
		_update_route_preview(tile)
		if route_plan.error.is_empty(): _check_route(route_plan.pieces.size())
		if not route_plan.error.is_empty():
			message(route_plan.error)
			return
		route.append(route_plan.points)
	site_tile = route[-1][-1]
	route_other = false
	route_plan = {}
	_update_route_preview(site_tile)

func _on_last_anchor(tile: Vector2i) -> bool:
	return Rect2i(route[-1][-1], Vector2i.ONE * ConveyorRoute.width(build_kind)).has_point(tile)

## Takes back the last anchor; with none left the belt follows the pointer again.
func step_back_route() -> void:
	route.pop_back()
	route_other = false
	route_plan = {}
	last_preview = ""
	site_tile = null if route.is_empty() else route[-1][-1]

## Where the belt should reach: the tile under the pointer, or the last anchor while the pointer is on the interface.
func _route_target() -> Vector2i:
	if get_viewport().gui_get_hovered_control() == null:
		var point: Variant = _ground_point(get_viewport().get_mouse_position())
		if point != null and not _on_last_anchor(Definitions.world_tile(point)): return Definitions.world_tile(point)
	return route[-1][-1]

func _update_route_preview(to: Vector2i) -> void:
	var key := [to, route.size(), route_other, build_rotation]
	var now := Time.get_ticks_msec()
	# The world moves on under a waiting plan: people cross, stores run down.
	if route_plan.get("key") == key and now - route_plan.at < 500:
		if route_plan.points.size() > 1: _check_route(1)
		return
	var plan: Dictionary = state.conveyor_plan(build_kind, route[-1], to, route_other)
	var pieces: Array = state.conveyor_pieces(build_kind, plan.points)
	if plan.points.size() < 2 and pieces.is_empty():
		plan.error = state.placement_error(build_kind, to, build_rotation)
		pieces = [{"kind": build_kind, "tile": to, "turn": build_rotation}]
	elif plan.error.is_empty():
		plan.error = _route_trouble(pieces, 0)
	var changed: bool = route_plan.get("pieces") != pieces or route_plan.get("error", "").is_empty() != plan.error.is_empty()
	route_plan = {"points": plan.points, "error": plan.error, "pieces": pieces, "key": key, "at": now}
	if changed: view.show_route(pieces, plan.error.is_empty())
	site_error = plan.error
	build_hint.text = site_error

## Looks at the sites of up to `count` more sections of the route on show, and turns it red if one cannot stand.
func _check_route(count: int) -> void:
	var trouble := _route_trouble(route_plan.pieces, count)
	if trouble.is_empty() or trouble == route_plan.error: return
	route_plan.error = trouble
	site_error = trouble
	build_hint.text = trouble
	view.show_route(route_plan.pieces, false)

## Why the first section known not to stand cannot, or "". A full look at one site takes milliseconds, so only
## `count` are looked at now: new ones, and those last looked at a while ago. The rest go by what was found before.
func _route_trouble(pieces: Array, count: int) -> String:
	var now := Time.get_ticks_msec()
	var trouble := ""
	for piece in pieces:
		var found: Array = route_checks.get(piece, [])
		if count > 0 and (found.is_empty() or now - found[1] > ROUTE_CHECK_LASTS):
			count -= 1
			found = [state.placement_error(piece.kind, piece.tile, piece.turn), now]
			route_checks[piece] = found
		if trouble.is_empty() and not found.is_empty(): trouble = found[0]
	return trouble

func _place_route() -> void:
	if not route_plan.error.is_empty():
		message(route_plan.error)
		return
	var laid := _command("build_conveyor", {"kind": build_kind, "points": route_plan.points})
	if not laid.ok:
		message(laid.message)
		return
	view.refresh_buildings()
	message("%s laid: %d sections." % [{"channel": "Channel", "pipe": "Pipe"}.get(ConveyorRoute.noun(build_kind), "Conveyor"), route_plan.pieces.size()])
	_select("building", laid.id)

## The materials of what is being placed: a whole route's while one is drawn.
func site_cost() -> Dictionary:
	return ConveyorRoute.cost(route_plan.pieces) if route_plan.has("pieces") else ConveyorRoute.Construction.cost(build_kind)

func _place_at(screen: Vector2) -> void:
	var point: Variant = _ground_point(screen)
	if point != null: _place_tile(Definitions.world_tile(point))

func _place_tile(tile: Vector2i) -> void:
	if retort_preview!=null:
		if not Rect2i(retort_preview.tile,retort_preview.footprint()).has_point(tile):
			message("Click the highlighted site or right-click to cancel.")
			return
		tile=retort_preview.tile
	var error = state.placement_error(build_kind, tile, build_rotation)
	if not error.is_empty():
		DebugLog.write("WARN", "placement_rejected", {"kind": build_kind, "tile": str(tile), "reason": error}, state.elapsed)
		message(error)
		return
	var placed=_command("place_building",{"kind":build_kind,"tile":tile,"rotation":build_rotation})
	if not placed.ok: return
	if retort_preview!=null and build_kind in RetortGas.BURNERS:
		_command("recipe",{"building":placed.id,"recipe":"order_burn_retort_gas"})
	var b=state.get_building(placed.id)
	view.refresh_buildings()
	message("%s placed." % b.display_name)
	_select("building", b.id)

func _cancel_build() -> void:
	retort_preview=null
	build_kind = ""
	enclosure_kind = ""
	enclosure_anchor = null
	poster_tool = false
	site_tile = null
	site_error = ""
	last_preview = ""
	_drop_route()
	view.preview.visible = false
	if build_hint != null: build_hint.text = ""
	if plates != null and plates.mode == "build": plates.clear()
	if build_panel != null: build_panel.get_node("BuildCatalogue").choose("")

func _begin_build(kind: String) -> void:
	retort_preview=null
	view.show_access_markers()
	enclosure_kind = ""
	enclosure_anchor = null
	poster_tool = false
	build_kind = kind
	build_rotation = 0
	site_tile = null
	site_error = ""
	last_preview = ""
	_drop_route()
	if build_panel!=null: build_panel.get_node("BuildCatalogue").choose(kind)
	if plates!=null: plates.show_site(kind)
	if routing(): message("Click where the %s starts, then where it should go. It finds its way and bends by itself." % ConveyorRoute.noun(build_kind))

func _drop_route() -> void:
	route_checks = {}
	route = []
	route_other = false
	route_plan = {}

func _focus_selected() -> void:
	var s = _selected_settler()
	if s != null:
		camera_target = s.position
	elif selected_kind == "enclosure" and not Enclosures.get_hall(state, selected_id).is_empty():
		camera_target = _hall_centre(Enclosures.rect(Enclosures.get_hall(state, selected_id)))
	elif selected_kind == "building":
		camera_target = state.get_building(selected_id).world_position()
	elif selected_kind == "yard":
		camera_target = state.Restoration.centre(state.Restoration.SITES.keys()[selected_id])
	elif selected_kind == "resource":
		camera_target = Definitions.tile_center(state.resources[selected_id].cell)
	elif selected_kind == "ground_good":
		camera_target = Definitions.tile_center(state.ground_goods[selected_id].cell)
	distance = 35

## Starts drawing a hall of this kind: press on one corner, drag to the other, release.
func _begin_enclosure(kind: String) -> void:
	view.show_access_markers()
	build_kind = ""
	poster_tool = false
	enclosure_kind = kind
	enclosure_anchor = null
	last_preview = ""
	if plates.mode == "build": plates.clear()
	build_panel.get_node("BuildCatalogue").choose(kind)
	message("Drag a rectangle round what the %s should shelter. Tall chimneys and towers stay outside its walls." % str(Enclosures.kit(kind).get("name", "hall")).to_lower())

static func _drag_rect(a: Vector2i, b: Vector2i) -> Rect2i:
	return Rect2i(Vector2i(mini(a.x, b.x), mini(a.y, b.y)), Vector2i(absi(a.x - b.x) + 1, absi(a.y - b.y) + 1))

func _hall_centre(r: Rect2i) -> Vector3:
	return Vector3(r.position.x + r.size.x * 0.5, 0, r.position.y + r.size.y * 0.5) * Definitions.TILE_SIZE

## The hall being drawn, its far corner under the pointer at `screen`.
func _update_enclosure_preview(screen: Vector2) -> void:
	var point: Variant = _ground_point(screen)
	if point == null: return
	var tile: Vector2i = Definitions.world_tile(point)
	var kit: Dictionary = Enclosures.kit(enclosure_kind)
	if enclosure_anchor == null:
		var hover: String = "hover:%s" % tile
		if hover == last_preview: return
		last_preview = hover
		view.show_enclosure_preview(Rect2i(tile, Vector2i.ONE), [], [], true)
		build_hint.text = "%s · drag from corner to corner" % kit.get("name", "Hall")
		return
	var r: Rect2i = _drag_rect(enclosure_anchor, tile)
	var error: String = state.enclosure_error(enclosure_kind, r)
	var key: String = "%s:%s:%s" % [enclosure_kind, r, error]
	if key == last_preview: return
	last_preview = key
	var doors: Array = []
	for d in Enclosures.choose_doors(state, r): doors.append([Vector2i(d[0], d[1]), Vector2i(d[2], d[3])])
	view.show_enclosure_preview(r, doors, Enclosures.openings(state, r), error.is_empty())
	var cost: String = preload("res://scripts/construction.gd").describe(Enclosures.cost(enclosure_kind, r))
	build_hint.text = "%s · %d × %d tiles · %d doors · %s · release to build" % [kit.get("name", "Hall"), r.size.x, r.size.y, doors.size(), cost] if error.is_empty() else "%d × %d tiles · %s" % [r.size.x, r.size.y, error]

func _finish_enclosure(screen: Vector2) -> void:
	var anchor: Variant = enclosure_anchor
	enclosure_anchor = null
	last_preview = ""
	var point: Variant = _ground_point(screen)
	if point == null or anchor == null or enclosure_kind.is_empty(): return
	var r: Rect2i = _drag_rect(anchor, Definitions.world_tile(point))
	var result: Dictionary = _command("build_enclosure", {"kind": enclosure_kind, "rect": [r.position.x, r.position.y, r.size.x, r.size.y]})
	if not result.ok:
		DebugLog.write("WARN", "enclosure_rejected", {"kind": enclosure_kind, "rect": str(r), "reason": result.message}, state.elapsed)
		message(result.message if not result.message.is_empty() else "The hall could not be built here.")
		return
	view.refresh_buildings()
	var hall: Dictionary = Enclosures.get_hall(state, int(result.id))
	message("%s raised: %d × %d tiles, %d doors. Its roof lifts away while it or anything inside is selected; Show roofs in the view menu (or H) opens every hall." % [hall.name, r.size.x, r.size.y, hall.doors.size()])
	_select("enclosure", int(result.id))

func _show_enclosure(hall: Dictionary) -> void:
	_clear_inspector()
	var r: Rect2i = Enclosures.rect(hall)
	var kit: Dictionary = Enclosures.kit(hall.kind)
	_label(inspector, "HALL  /  %03d" % int(hall.id), 13, GOLD)
	_label(inspector, str(hall.name), 20)
	_hint(inspector, str(kit.get("description", "")))
	_paragraph(inspector, "%d × %d tiles (%d × %d m) · %d doors · eaves %.1f m" % [r.size.x, r.size.y, r.size.x * 2, r.size.y * 2, hall.doors.size(), float(kit.get("eave_height", 5.6))])
	var sheltered := PackedStringArray()
	for b in state.buildings:
		if Enclosures.holder(state, b) == int(hall.id): sheltered.append(b.display_name)
	_paragraph(inspector, "Shelters: " + (", ".join(sheltered) if not sheltered.is_empty() else "nothing yet"))
	var through := PackedStringArray()
	for o in Enclosures.openings(state, r): through.append(str(o.transport).capitalize())
	if not through.is_empty(): _paragraph(inspector, "Openings in the walls for: " + ", ".join(through))
	_goods_line("Cost", Enclosures.cost(hall.kind, r))
	_hint(inspector, "Refunded in full when taken down." if hall.get("paid", false) else "Raised free, so nothing is refunded.")
	_hint(inspector, "Its roof lifts away while it, or anything inside, is selected. Untick Show roofs in the view menu (the eye, bottom left), or press H, to open every hall.")
	_label(inspector, "POSTERS", 13, GOLD)
	var made: Array = Enclosures.products(state, hall).slice(0, 3)
	var posters: Array = hall.get("posters", [])
	if posters.is_empty():
		_paragraph(inspector, "None yet.")
		_hint(inspector, "A poster is a 2 × 2-tile board for the roof or a wall that shows what the hall makes.")
	for i in range(posters.size()):
		var row := _row(inspector)
		_label(row, Enclosures.poster_place(posters[i]).capitalize() + ("" if not made.is_empty() else " · nothing made yet"), 13)
		for good in made: row.add_child(Icons.term(str(good)))
		var gap := Control.new(); gap.size_flags_horizontal = Control.SIZE_EXPAND_FILL; row.add_child(gap)
		_button(row, "Remove poster", func() -> void:
			if _command("remove_poster", {"hall": int(hall.id), "index": i}).ok:
				view.refresh_buildings()
				_show_enclosure(Enclosures.get_hall(state, int(hall.id))))
	_button(inspector, "Hang a poster", _begin_poster)
	_button(inspector, "Focus on hall · F", _focus_selected)
	_button(inspector, "Take down", func() -> void:
		var result: Dictionary = _command("remove_enclosure", {"id": int(hall.id)})
		if not result.ok:
			message("This hall is already gone.")
			return
		view.refresh_buildings()
		message("%s taken down." % hall.name + (" Its materials are back in storage." if hall.get("paid", false) else ""))
		selected_kind = ""
		selected_id = -1
		view.selection.visible = false
		_show_overview())

## Starts hanging a poster: point at a hall's roof or wall, click to hang it there.
func _begin_poster() -> void:
	view.show_access_markers()
	build_kind = ""
	enclosure_kind = ""
	enclosure_anchor = null
	poster_tool = true
	last_preview = ""
	if plates.mode == "build": plates.clear()
	build_panel.get_node("BuildCatalogue").choose("poster")
	message("Point at a hall's roof or one of its walls and click to hang a poster there. It shows what the hall makes.")

## The poster slot under the pointer: the nearest hall face it meets, as {hall, face, side,
## at, frame}; {} over no hall.
func _poster_at(screen: Vector2) -> Dictionary:
	var origin: Vector3 = camera.project_ray_origin(screen)
	var ray: Vector3 = camera.project_ray_normal(screen)
	var best: Dictionary = {}
	for id in view.enclosure_view.halls:
		var frame: Dictionary = view.enclosure_view.halls[id].frame
		var hit: Dictionary = preload("res://scripts/enclosure_builder.gd").poster_hit(frame, origin, ray)
		if not hit.is_empty() and (best.is_empty() or hit.distance < best.distance):
			best = hit
			best.hall = int(id)
			best.frame = frame
	return best

func _update_poster_preview(screen: Vector2) -> void:
	var hit: Dictionary = _poster_at(screen)
	if hit.is_empty():
		if last_preview != "none":
			last_preview = "none"
			view.preview.visible = false
			build_hint.text = "Poster · point at a hall's roof or wall"
		return
	var poster: Dictionary = {"face": hit.face, "side": hit.side, "at": hit.at}
	var error: String = state.poster_error(hit.hall, poster)
	var key: String = "poster:%d:%s:%s" % [hit.hall, str(poster), error]
	if key == last_preview: return
	last_preview = key
	view.show_poster_preview(preload("res://scripts/enclosure_builder.gd").poster_transform(hit.frame, poster), error.is_empty())
	var text: String = Enclosures.poster_text(state, Enclosures.get_hall(state, hit.hall)).replace("\n", " · ")
	build_hint.text = "Poster on the %s · shows %s · click to hang it" % [Enclosures.poster_place(poster), text if not text.is_empty() else "nothing yet"] if error.is_empty() else error

func _place_poster(screen: Vector2) -> void:
	var hit: Dictionary = _poster_at(screen)
	if hit.is_empty(): return
	var result: Dictionary = _command("place_poster", {"hall": hit.hall, "face": hit.face, "side": hit.side, "at": hit.at})
	if not result.ok:
		message(result.message)
		return
	view.refresh_buildings()
	message("Poster hung on the %s." % Enclosures.poster_place({"face": hit.face, "side": hit.side}))
	_select("enclosure", hit.hall)

## Shows or hides every hall's roof (the view menu's Show roofs, or H).
func _set_roofs(shown: bool) -> void:
	roofs_shown = shown
	if view_menu != null: view_menu.roofs.set_pressed_no_signal(shown)

## Shows or hides every tree (the view menu's Show trees).
func _set_trees(shown: bool) -> void:
	trees_shown = shown
	if view_menu != null: view_menu.trees.set_pressed_no_signal(shown)
	if is_instance_valid(view): view.set_trees_shown(shown)

## Cuts away the halls the player is working in: the one selected, the one holding the
## selected building or settler, and all of them while placing or while roofs are hidden.
func _update_halls() -> void:
	if view == null or view.enclosure_view == null or state == null: return
	var open: Dictionary = {}
	if poster_tool: pass
	elif not roofs_shown or not build_kind.is_empty() or not enclosure_kind.is_empty():
		for hall in state.enclosures: open[int(hall.id)] = true
	else:
		var inside: int = -1
		match selected_kind:
			"enclosure": inside = selected_id
			"building":
				var b = state.get_building(selected_id)
				if b != null: inside = Enclosures.holder(state, b)
			"settler":
				var s = _selected_settler()
				if s != null: inside = Enclosures.hall_at(state, Definitions.world_tile(s.position))
		if inside >= 0: open[inside] = true
	view.enclosure_view.set_open(open)

func _toggle_pause() -> void:
	if speed > 0:
		previous_speed = speed
		speed = 0
	else:
		speed = previous_speed

func _style(color: Color, radius: int = 10) -> StyleBoxFlat:
	var style = StyleBoxFlat.new()
	style.bg_color = color
	style.corner_radius_top_left = radius
	style.corner_radius_top_right = radius
	style.corner_radius_bottom_left = radius
	style.corner_radius_bottom_right = radius
	style.content_margin_left = 14
	style.content_margin_right = 14
	style.content_margin_top = 10
	style.content_margin_bottom = 10
	return style

func _label(parent: Node, text: String, size: int = 15, color: Color = CREAM) -> Label:
	var label = Label.new()
	label.text = Oxide.grades(text)
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	parent.add_child(label)
	return label

static func _bare(margin: Vector2) -> StyleBoxEmpty:
	var style := StyleBoxEmpty.new()
	style.content_margin_left = margin.x; style.content_margin_right = margin.x
	style.content_margin_top = margin.y; style.content_margin_bottom = margin.y
	return style

func _paragraph(parent: Node, text: String, color: Color = MUTED) -> Label:
	var label = _label(parent, text, 14, color)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label

func _button(parent: Node, text: String, callback: Callable) -> Button:
	var button = Button.new()
	button.text = Oxide.grades(text)
	button.custom_minimum_size.y = 34
	button.pressed.connect(func() -> void:
		DebugLog.write("DEBUG", "ui_action", {"button": text, "selected_kind": selected_kind, "selected_id": selected_id}, state.elapsed)
		callback.call())
	button.focus_mode = Control.FOCUS_NONE
	parent.add_child(button)
	return button

## A labelled line of goods in the inspector: "Construction  5 [icon] + 5 [icon]".
func _goods_line(heading: String, amounts: Dictionary) -> HBoxContainer:
	var row := _row(inspector)
	row.name = heading.to_pascal_case() + "Goods"
	var label := _label(row, heading, 14, MUTED)
	label.custom_minimum_size.y = Icons.size()
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	label.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	var goods := Icons.sum(amounts, true)
	goods.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(goods)
	return row

## A good in a drop-down: its 60 px icon, with the name only on hover.
func _good_item(picker: OptionButton, good: String) -> void:
	picker.add_icon_item(Icons.icon(good), "")
	picker.set_item_metadata(picker.item_count - 1, good)
	picker.get_popup().set_item_tooltip(picker.item_count - 1, Icons.name_of(good))
	picker.add_theme_constant_override("icon_max_width", Icons.size())
	picker.get_popup().add_theme_constant_override("icon_max_width", Icons.size())

## A corner cluster: a panel at the top left or top right, holding one row of icon buttons.
func _corner(right: bool) -> PanelContainer:
	var panel := PanelContainer.new()
	panel.name = "TopRight" if right else "TopLeft"
	panel.add_theme_stylebox_override("panel", Oxide.plate(5 if right else 4, 5, [Vector4(0, 1, 34, 16)] if right else [Vector4(1, 0.5, 64, 40)]))
	if right:
		panel.anchor_left = 1.0; panel.anchor_right = 1.0
		panel.grow_horizontal = Control.GROW_DIRECTION_BEGIN
		panel.offset_right = -14; panel.offset_left = -14
	else:
		panel.offset_left = 14
	panel.offset_top = 12
	ui.add_child(panel)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 4)
	panel.add_child(row)
	return panel

## A corner button: an icon and its figure; what it means is on hover.
func _stat(parent: Node, icon: String, callback: Callable) -> Button:
	var button := Button.new()
	button.name = icon.capitalize() + "Stat"
	button.icon = HudIcons.icon(icon)
	button.add_theme_constant_override("icon_max_width", HudIcons.SIZE)
	button.add_theme_constant_override("h_separation", 8)
	button.add_theme_font_size_override("font_size", 18)
	button.custom_minimum_size = Vector2(46, 40)
	Oxide.dress(button, Vector2(8, 3))
	for face in ["normal", "pressed", "hover_pressed"]: button.add_theme_stylebox_override(face, _bare(Vector2(8, 3)))
	for face in ["font_pressed_color", "font_hover_pressed_color"]: button.add_theme_color_override(face, CREAM)
	for face in ["icon_pressed_color", "icon_hover_pressed_color"]: button.add_theme_color_override(face, Color.WHITE)
	button.focus_mode = Control.FOCUS_NONE
	if callback.is_valid(): button.pressed.connect(callback)
	else: button.mouse_default_cursor_shape = Control.CURSOR_ARROW
	parent.add_child(button)
	return button

## A bottom-bar tool: an icon only, its name on hover.
func _tool(parent: Node, icon: String, tooltip: String, callback: Callable) -> Button:
	var button := _button(parent, "", callback)
	button.name = icon.capitalize() + "Tool"
	button.icon = HudIcons.icon(icon)
	button.add_theme_constant_override("icon_max_width", 28)
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.custom_minimum_size = Vector2(45, 41)
	button.tooltip_text = tooltip
	Oxide.dress(button, Vector2(5, 4))
	return button

## Explanations and how-tos go behind one ⓘ under the panel's title, shown on hover (owner, 11 December
## 2026: less text, less tutorial). Status and warnings stay as visible lines.
func _hint(parent: Node, text: String) -> Button:
	text = Oxide.grades(text)
	var hint: Button = parent.find_child("Hints", true, false)
	if hint == null:
		hint = preload("res://scripts/hint_button.gd").new()
		hint.add_theme_font_size_override("font_size", 16)
		hint.custom_minimum_size = Vector2(28, 0)
		# Beside the panel's heading (its first label), not on a line of its own.
		var heading: Label = null
		for child in parent.get_children():
			if child is Label: heading = child; break
		if heading == null:
			parent.add_child(hint)
			parent.move_child(hint, 0)
		else:
			var row := HBoxContainer.new()
			row.name = "HeadingRow"
			row.add_theme_constant_override("separation", 6)
			parent.add_child(row)
			parent.move_child(row, heading.get_index())
			heading.reparent(row)
			heading.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			row.add_child(hint)
	hint.add_note(text)
	return hint

func _row(parent: Node) -> HBoxContainer:
	var row = HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	parent.add_child(row)
	return row

func _panel(rect: Rect2) -> VBoxContainer:
	var panel = PanelContainer.new()
	panel.position = rect.position
	panel.size = rect.size
	panel.add_theme_stylebox_override("panel", Oxide.plate(2, 13, [Vector4(1, 1, 60, 34), Vector4(0, 0, 34, 16)]))
	ui.add_child(panel)
	var content = VBoxContainer.new()
	content.add_theme_constant_override("separation", 10)
	panel.add_child(content)
	return content

func _create_ui() -> void:
	var layer = CanvasLayer.new()
	add_child(layer)
	ui = Control.new()
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(ui)
	ui.theme = Oxide.theme()
	# No full-width bar (owner, 11 December 2026): two corner clusters of icon buttons, each with one
	# figure; the details are on hover.
	top_bar = _corner(false)
	var people_row: HBoxContainer = top_bar.get_child(0)
	metrics = _stat(people_row, "people", _show_settlers_panel)
	metrics.name = "SettlersSummaryButton"
	food_stat = _stat(people_row, "food", _toggle_resources)
	water_stat = _stat(people_row, "water", _toggle_resources)
	needs_stat = _stat(people_row, "needs", _show_settlers_panel)
	top_right = _corner(true)
	var state_row: HBoxContainer = top_right.get_child(0)
	power_stat = _stat(state_row, "power", Callable())
	region_stat = _stat(state_row, "region", func():
		camera_target=Station.centre(state.frontier.station)
		if state.frontier.station.large:
			# Leave room for the left inspector and the rear towers.
			camera_target-=Vector3(cos(yaw),0,-sin(yaw))*10.0+Vector3(sin(yaw),0,cos(yaw))*5.0
		distance=71.0 if state.frontier.station.large else 42.0
		_update_camera()
		_select("substation",0))
	loyalty_stat = _stat(state_row, "loyalty", _show_settlers_panel)
	menu_button = _stat(state_row, "menu", _open_menu)
	menu_button.name = "MenuButton"
	menu_button.tooltip_text = "Menu · Esc"
	food_popup=preload("res://scripts/resources_panel.gd").new()
	food_popup.add_theme_stylebox_override("panel",Oxide.plate(3,13,[Vector4(1,1,60,34)]))
	ui.add_child(food_popup)
	food_popup.hide()
	var left = _panel(Rect2(14, 76, 340, 812))
	founders_panel = left.get_parent()
	founders_panel.anchor_bottom = 1.0
	founders_panel.offset_bottom = -80.0
	var left_heading=_row(left)
	var left_title=_label(left_heading,"SETTLEMENT",14,GOLD)
	left_title.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	var close_left=_button(left_heading,"Close ×",_close_left_panel)
	close_left.name="CloseLeftPanel"
	roster = Accordion.new()
	roster.settler_selected.connect(func(id: int) -> void:
		_select("settler", id)
		_focus_selected())
	left.add_child(roster)
	var saves = _row(left)
	_button(saves, "Save…", func(): _open_saves("save"))
	_button(saves, "Load…", func(): _open_saves("load"))
	var scroll = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left.add_child(scroll)
	inspector = VBoxContainer.new()
	inspector.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	inspector.add_theme_constant_override("separation", 9)
	scroll.add_child(inspector)
	settler_inspector=inspector
	settler_inspector.name="SettlerInspector"
	building_panel=preload("res://scripts/building_inspector.gd").new()
	building_panel.add_theme_stylebox_override("panel",Oxide.plate(2,13,[Vector4(1,1,60,34),Vector4(0,0,34,16)]))
	ui.add_child(building_panel)
	building_panel.closed.connect(_close_left_panel)
	building_panel.priority_changed.connect(func(id,value): _edit_building(id,"priority",value))
	notice = _label(ui, "", 15, GOLD)
	# Between the two corners, clear of the plates and the construction strip.
	notice.anchor_left = 0.5
	notice.anchor_right = 0.5
	notice.offset_left = -480.0
	notice.offset_top = 14.0
	notice.offset_right = 480.0
	notice.offset_bottom = 58.0
	notice.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	notice.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	notice.add_theme_constant_override("outline_size", 6)
	notice.add_theme_color_override("font_outline_color", Oxide.INK)
	notice.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	notice.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var bottom_panel:=PanelContainer.new()
	bottom_panel.name="BottomBar"
	bottom_panel.anchor_left=0.5
	bottom_panel.anchor_right=0.5
	bottom_panel.anchor_top=1.0
	bottom_panel.anchor_bottom=1.0
	bottom_panel.grow_horizontal=Control.GROW_DIRECTION_BOTH
	bottom_panel.grow_vertical=Control.GROW_DIRECTION_BEGIN
	bottom_panel.offset_top=-13
	bottom_panel.offset_bottom=-13
	bottom_panel.add_theme_stylebox_override("panel",Oxide.plate(6,6,[Vector4(0.2,0.5,58,44),Vector4(1,1,22,14)]))
	bottom_panel.tooltip_text="C coast · M mountains · Home settlement · Shift + WASD fast pan · pinch zoom · Shift + two fingers orbit/tilt · right-click or Command-click assign/move · WASD pan · F focus · Space pause · F11 fullscreen"
	ui.add_child(bottom_panel)
	var actions:=HBoxContainer.new()
	actions.add_theme_constant_override("separation",13)
	bottom_panel.add_child(actions)
	build_toggle = _tool(actions, "hammer", "Build · B", func() -> void: _set_build_panel(not build_panel.visible))
	build_toggle.toggle_mode = true
	build_toggle.action_mode = BaseButton.ACTION_MODE_BUTTON_PRESS
	food_button = _tool(actions, "box", "Resources · all goods, grades and 24 h activity", _toggle_resources)
	food_button.name = "FoodBreakdownButton"
	_tool(actions, "links", "Goods graph · G", func() -> void: _toggle_overlay("goods"))
	_tool(actions, "flask", "Research · T", func() -> void: _toggle_overlay("research"))
	_tool(actions, "notes", "Debug log", func() -> void: log_panel.visible = not log_panel.visible)
	_tool(actions, "prompt", "Terminal · F12", _toggle_terminal)
	view_menu = preload("res://scripts/view_menu.gd").new()
	ui.add_child(view_menu)
	view_menu.populate(self, actions)
	view_menu.roofs_toggled.connect(_set_roofs)
	view_menu.trees_toggled.connect(_set_trees)
	# What a hall or poster needs, while drawing one; a building says it on its own plate.
	var hint_plate:=PanelContainer.new()
	hint_plate.name="HintPlate"
	hint_plate.add_theme_stylebox_override("panel",Oxide.plate(1,9))
	hint_plate.anchor_left=0.5; hint_plate.anchor_right=0.5
	hint_plate.grow_horizontal=Control.GROW_DIRECTION_BOTH
	hint_plate.offset_top=66
	hint_plate.mouse_filter=Control.MOUSE_FILTER_IGNORE
	ui.add_child(hint_plate)
	build_hint=_label(hint_plate,"",15,GOLD)
	build_hint.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	hint_plate.hide()
	# Time, bottom right: day and hour, pause and the three speeds.
	var clock:=PanelContainer.new()
	clock.name="ClockBar"
	clock.anchor_left=1.0; clock.anchor_right=1.0; clock.anchor_top=1.0; clock.anchor_bottom=1.0
	clock.grow_horizontal=Control.GROW_DIRECTION_BEGIN; clock.grow_vertical=Control.GROW_DIRECTION_BEGIN
	clock.offset_left=-14; clock.offset_right=-14; clock.offset_top=-13; clock.offset_bottom=-13
	clock.add_theme_stylebox_override("panel",Oxide.plate(8,6,[Vector4(0.42,0.5,44,40)]))
	ui.add_child(clock)
	var times:=HBoxContainer.new()
	times.add_theme_constant_override("separation",7)
	clock.add_child(times)
	clock_label = _label(times, "", 15, CREAM)
	clock_label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	clock_label.custom_minimum_size.x = 124
	clock_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	pause_button = _tool(times, "pause", "Pause / play · Space", _toggle_pause)
	for rate in Definitions.SPEED_LEVELS:
		var speed_button := _button(times, "%d×"%int(rate), func() -> void: speed = rate; previous_speed = rate; _refresh_clock())
		speed_button.custom_minimum_size = Vector2(45, 41)
		speed_button.tooltip_text = "%d× speed" % int(rate)
		speed_button.add_theme_font_size_override("font_size", 16)
		speed_keys[rate] = speed_button
	plates = preload("res://scripts/selection_plates.gd").new()
	ui.add_child(plates)
	ui.move_child(plates, 0)
	plates.setup(self)
	_create_build_panel()
	_create_log_panel()
	goods_graph = GoodsGraph.new()
	goods_graph.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	goods_graph.closed.connect(_close_overlays)
	ui.add_child(goods_graph)
	goods_graph.hide()
	research_panel = ResearchPanel.new()
	research_panel.model = state.research
	research_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	research_panel.add_theme_stylebox_override("panel", _style(Color("1c2b29")))
	research_panel.closed.connect(_close_overlays)
	ui.add_child(research_panel)
	research_panel.hide()

func _create_build_panel() -> void:
	build_panel=PanelContainer.new()
	build_panel.name="HorizontalBuildMenu"
	build_panel.anchor_left=0.5
	build_panel.anchor_right=0.5
	build_panel.anchor_top=1.0
	build_panel.anchor_bottom=1.0
	build_panel.offset_top=-82
	build_panel.offset_bottom=-82
	build_panel.grow_vertical=Control.GROW_DIRECTION_BEGIN
	build_panel.mouse_filter=Control.MOUSE_FILTER_STOP
	build_panel.add_theme_stylebox_override("panel",Oxide.plate(12,12,[Vector4(0,0,34,15),Vector4(1,1,20,60)]))
	ui.add_child(build_panel)
	var catalog=preload("res://scripts/build_catalog.gd").new()
	build_panel.add_child(catalog)
	catalog.populate(self)
	build_scroll=catalog.building_scroll
	ui.resized.connect(_layout_build_menu)
	_layout_build_menu()
	build_panel.hide()

func _layout_build_menu() -> void:
	var width:=minf(1080,maxf(0,ui.size.x-36))
	build_panel.offset_left=-width/2
	build_panel.offset_right=width/2

func _uses_building_panel() -> bool:
	return selected_kind in ["building","substation","yard"] or (selected_kind=="ruin" and selected_id==Station.LORRY_ID)

## Which side panel shows: the details of a plated selection only when asked for with ⓘ, any other
## selection's panel always, and the settlement's when the people button opened it.
func _sync_panels() -> void:
	if plates == null or not is_instance_valid(building_panel): return
	var plated: bool = plates.mode in ["building", "settler"]
	var wanted: bool = not build_panel.visible and (details_open if plated else (not selected_kind.is_empty() or settlers_open))
	building_panel.visible = wanted and _uses_building_panel()
	founders_panel.visible = wanted and not _uses_building_panel()

func toggle_details() -> void:
	details_open = not details_open
	_sync_panels()
	plates.refresh()

## The explanations kept behind the panel's own ⓘ, for hovering the plate's.
func hint_text() -> String:
	var hints := inspector.find_child("Hints", true, false)
	return ("" if hints == null else hints.tooltip_text + "\n\n") + "Click for all details"

func deselect() -> void:
	selected_kind = ""
	selected_id = -1
	details_open = false
	view.selection.visible = false
	view.show_access_markers()
	roster.deselect_all()
	_show_overview()

func _set_build_panel(open: bool) -> void:
	build_panel.visible = open
	build_toggle.tooltip_text = "Close build · B" if open else "Build · B"
	build_toggle.button_pressed = open
	if open:
		plates.clear()
		build_panel.get_node("BuildCatalogue").refresh_locks()
	else:
		_cancel_build()
		# A selection made before building gets its plates back.
		if selected_kind == "building" and state.get_building(selected_id) != null:
			if not state.Restoration.broken(state.get_building(selected_id)): plates.show_building(state.get_building(selected_id))
		elif selected_kind == "settler" and _selected_settler() != null: plates.show_settler(_selected_settler())
	_sync_panels()
	DebugLog.write("DEBUG", "build_panel", {"open": open}, state.elapsed)

func _close_left_panel() -> void:
	details_open = false
	settlers_open = false
	if build_panel.visible: _set_build_panel(false)
	if plates.mode not in ["building", "settler"] and not selected_kind.is_empty(): deselect()
	_sync_panels()
	plates.refresh()

func _show_settlers_panel() -> void:
	settlers_open = true
	_set_build_panel(false)
	deselect()
	roster.entries.get_parent().show()
	roster.toggle.text="▾ Settlers"

func _toggle_resources() -> void:
	var opening: bool=not food_popup.visible
	_close_overlays()
	food_popup.visible=opening
	if opening:
		_cancel_build()
		food_popup.refresh(state.goods_report)
		ui.move_child(food_popup,-1)

func _create_log_panel() -> void:
	log_panel = PanelContainer.new()
	log_panel.anchor_left = 0.5
	log_panel.anchor_top = 0.5
	log_panel.position = Vector2(-375, -280)
	log_panel.size = Vector2(750, 560)
	log_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	log_panel.add_theme_stylebox_override("panel", Oxide.plate(9, 14))
	ui.add_child(log_panel)
	var column = VBoxContainer.new()
	log_panel.add_child(column)
	var heading = _row(column)
	var title = _label(heading, "SESSION LOG", 18, GOLD)
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(heading, "Close", func() -> void: log_panel.hide())
	var location = _paragraph(column, ProjectSettings.globalize_path(DebugLog.path), CREAM)
	location.tooltip_text = location.text
	log_text = TextEdit.new()
	log_text.editable = false
	log_text.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	log_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	log_text.add_theme_font_size_override("font_size", 12)
	log_text.add_theme_color_override("font_readonly_color", CREAM)
	column.add_child(log_text)
	_label(column, "Local JSONL · latest 150 events shown · files flushed after every event", 12)
	log_panel.hide()

func _clear_inspector() -> void:
	if is_instance_valid(building_panel):
		var operations:=_uses_building_panel()
		inspector=building_panel.content if operations else settler_inspector
		building_panel.priority_button.visible=selected_kind=="building"
		if selected_kind not in ["building","settler"]: plates.clear()
		_sync_panels()
	skills_label=null
	building_facts={}
	settler_facts={}
	building_progress_bar=null
	recipe_row=null
	happy_slider = null
	health_slider = null
	access_sliders.clear()
	component_sliders.clear()
	carry_amount_control = null
	carry_goods_control = null
	live_details = null
	for child in inspector.get_children():
		inspector.remove_child(child)
		child.queue_free()

func _show_overview() -> void:
	_clear_inspector()
	_hint(inspector, "Select a settler, building or deposit to inspect it. Open Build (B) to make camp. Open Regions to send an expedition to the Southwest.")

func _name_field(value: String, callback: Callable) -> void:
	var edit = LineEdit.new()
	edit.text = value
	edit.placeholder_text = "Name"
	edit.max_length = 40
	inspector.add_child(edit)
	edit.text_changed.connect(func(value: String) -> void:
		callback.call(value)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": selected_kind, "id": selected_id, "attribute": "name", "value": value}, state.elapsed))

func _spin(parent: Node, value: float, minimum: float, maximum: float, step: float = 1) -> SpinBox:
	var control = SpinBox.new()
	control.min_value = minimum
	control.max_value = maximum
	control.step = step
	control.update_on_text_changed = true
	control.value = value
	control.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	parent.add_child(control)
	return control

func _slider(title: String, value: float, minimum: float, maximum: float, callback: Callable) -> HSlider:
	var heading = _row(inspector)
	var label = _label(heading, title, 13)
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var number = _label(heading, "%+.1f" % value, 13, GOLD)
	var slider = HSlider.new()
	slider.min_value = minimum
	slider.max_value = maximum
	slider.step = 0.1
	slider.value = value
	slider.custom_minimum_size.y = 18
	inspector.add_child(slider)
	slider.value_changed.connect(func(v: float) -> void:
		number.text = "%+.1f" % v
		callback.call(v)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": selected_kind, "id": selected_id, "attribute": title, "value": v}, state.elapsed))
	slider.set_meta("value_label", number)
	return slider

func _show_settler(s) -> void:
	_clear_inspector()
	_label(inspector, "SETTLER  /  %03d" % s.id, 13, GOLD)
	s=state.get_settler(s.id)
	_name_field(s.display_name, func(value: String) -> void: _edit_settler(s.id,"display_name",value); _refresh_roster())
	# The settler's state as icon chips instead of a block of text (owner, 11 December 2026).
	var facts := HFlowContainer.new()
	facts.name = "SettlerFacts"
	facts.add_theme_constant_override("h_separation", 4)
	facts.add_theme_constant_override("v_separation", 4)
	inspector.add_child(facts)
	for id in ["food", "water", "sleep", "bed", "warmth", "carry", "work", "walk"]:
		settler_facts[id] = _fact(facts, "resources" if id == "carry" else id)
	live_details = _label(inspector, "", 13, MUTED)
	live_details.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	preload("res://scripts/defence_panel.gd").person(self,s)
	var dispute:=_button(inspector,"Negotiate",func():
		var reply:=_command("settle_dispute",{"settler":s.id})
		message(reply.message)
		_refresh_live_details())
	dispute.name="SettlementTalk"
	skills_label=_paragraph(inspector,"",GOLD)
	for component in ["food","water","sleep"]:
		var meter=_slider(component.capitalize(),s.health_components[component],0,1,func(_v: float) -> void: pass)
		meter.editable=false
		meter.step=0.001
		component_sliders[component]=meter
	var fear_slider = _slider("Fear",0,0,100,func(_v: float) -> void: pass)
	fear_slider.editable=false
	fear_slider.get_meta("value_label").text="0%"
	inspector.move_child(skills_label,-1)
	_hint(inspector, preload("res://scripts/skill_progression.gd").NOTES)
	_button(inspector, "Focus on settler · F", _focus_selected)
	_button(inspector,"Drink water · river / storage",func() -> void:
		message(_command("drink",{"settler":s.id}).message))
	_label(inspector, "ASSIGNMENT", 13, GOLD)
	var jobs = OptionButton.new()
	jobs.add_item("Unassigned / rest")
	jobs.set_item_metadata(0, {"job": "Idle", "id": -1})
	for good in Definitions.RESOURCE_TYPES:
		if not s.can_carry(good): continue
		jobs.add_item("Gather · " + Definitions.RESOURCE_TYPES[good].name)
		jobs.set_item_metadata(jobs.item_count - 1, {"job": good, "id": -1})
	for b in state.buildings:
		if int(Definitions.worker_slots(b.kind, b.current_recipe)) > 0:
			jobs.add_item("Work · " + b.display_name)
			jobs.set_item_metadata(jobs.item_count - 1, {"job": "Work", "id": b.id})
		jobs.add_item("Rest · " + b.display_name)
		jobs.set_item_metadata(jobs.item_count - 1, {"job": "Rest", "id": b.id})
	for index in range(jobs.item_count):
		var data: Dictionary = jobs.get_item_metadata(index)
		if data.job == s.job and int(data.id) == (s.resting_building_id if s.job == "Rest" else s.workplace_id): jobs.select(index)
	jobs.item_selected.connect(func(index: int) -> void:
		var data: Dictionary = jobs.get_item_metadata(index)
		if _command("assign",{"settler":s.id,"job":data.job,"building":int(data.id)}).ok:
			message("Assignment updated for " + s.display_name)
		else:
			message("Workplace is full or unreachable.")
			_show_settler.call_deferred(s))
	inspector.add_child(jobs)
	_label(inspector, "WELLBEING  /  EDITABLE", 13, GOLD)
	happy_slider = _slider("Happiness", s.happiness, -10, 10, func(v: float) -> void: _edit_settler(s.id,"happiness",v))
	health_slider = _slider("Health", s.health, -10, 10, func(v: float) -> void: _edit_settler(s.id,"health",v))
	_label(inspector, "HEALTH & NEEDS  /  PERCENT", 13, GOLD)
	for component in ["warmth", "pollution", "disease"]:
		component_sliders[component] = _slider(component.capitalize(), s.health_components[component], 0, 1, func(v: float) -> void: _edit_settler(s.id,component,v))
		if component in ["food","water","sleep"]: component_sliders[component].editable=false
	access_sliders["hot_water_access"] = _slider("Hot water comfort", s.hot_water_access, 0, 1, func(v: float) -> void: _edit_settler(s.id,"hot_water_access",v))
	access_sliders["entertainment_access"] = _slider("Entertainment access", s.entertainment_access, 0, 1, func(v: float) -> void: _edit_settler(s.id,"entertainment_access",v))
	_hint(inspector, "Food lasts 24h, water 6h (24h bottled), rest 24h awake. Normal sleep is 22:00–06:00 inside a tent. Below 20% rest, settlers return for 8h recovery sleep. Move orders hold for 6h after arrival unless rest falls below 20%. Rowan has Exploration: search the far northwest within 10m to reveal a hidden cache. Repairing tools requires Mechanical skill.")
	_label(inspector, "CARRIED GOODS", 13, GOLD)
	var carry_row = _row(inspector)
	var goods = OptionButton.new()
	carry_goods_control = goods
	goods.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	for good in state.stock:
		if not s.can_carry(good) and not (s.carried_good==good and (s.cheat_cargo or s.carried_grade>1)): continue
		_good_item(goods, good)
		if s.carried_good == good: goods.select(goods.item_count - 1); goods.tooltip_text = Icons.name_of(good)
	carry_row.add_child(goods)
	goods.item_selected.connect(func(index: int) -> void:
		_edit_settler(s.id,"carried_good",goods.get_item_metadata(index))
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "settler", "id": s.id, "attribute": "carried_good", "value": s.carried_good}, state.elapsed))
	var amount = _spin(carry_row, s.carried_amount, 0, Definitions.units_that_fit(s.carried_good,SettlerData.CARRY_CAPACITY))
	carry_amount_control = amount
	amount.value_changed.connect(func(value: float) -> void:
		_edit_settler(s.id,"carried_amount",int(value))
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "settler", "id": s.id, "attribute": "carried_amount", "value": s.carried_amount}, state.elapsed))
	_label(inspector, "POSITION  /  METRES", 13, GOLD)
	var pos_row = _row(inspector)
	_label(pos_row, "X", 12)
	var x = _spin(pos_row, s.position.x, -99.99, 249.99, 0.1)
	_label(pos_row, "Z", 12)
	var z = _spin(pos_row, s.position.z, -49.99, 199.99, 0.1)
	_button(inspector, "Apply position (debug teleport)", func() -> void:
		if _command("teleport",{"settler":s.id,"position":Vector3(x.value,0,z.value)}).ok:
			message("Position updated; assignment cleared.")
			_show_settler.call_deferred(s)
		else: message("Position is outside the map or blocked."))
	_refresh_live_details()
	plates.show_settler(s)
	_sync_panels()

func _show_building(b) -> void:
	b=state.get_building(b.id)
	if state.Restoration.broken(b):
		building_panel.bind(b)
		plates.clear()
		_show_yard(b.stats.yard,b.id)
		return
	_clear_inspector()
	building_panel.bind(b)
	inspector.set_meta("construction",b.under_construction)
	var d: Dictionary = Definitions.BUILDINGS[b.kind]
	_label(inspector, "BUILDING  /  %03d" % b.id, 13, GOLD)
	_name_field(b.display_name, func(value: String) -> void: _edit_building(b.id,"display_name",value))
	# The building's facts as icon chips instead of lines of text (owner, 11 December 2026).
	var facts := HFlowContainer.new()
	facts.name = "BuildingFacts"
	facts.add_theme_constant_override("h_separation", 4)
	facts.add_theme_constant_override("v_separation", 4)
	inspector.add_child(facts)
	if b.under_construction: building_facts.build = _fact(facts, "build")
	if b.worker_capacity() > 0: building_facts.staff = _fact(facts, "people")
	if state.Access.sleep_capacity(b)>0:
		building_facts.beds = _fact(facts, "bed")
		building_facts.rest = _fact(facts, "sleep")
	if b.kind in Power.KINDS or b.kind in Definitions.GAS_POWER_PLANTS or b.kind in [Definitions.TURBINE_BLOCK,Definitions.STEAM_BLOCK]: building_facts.power = _fact(facts, "power")
	building_facts.size = _fact(facts, "footprint")
	building_facts.size.text = "%d×%d" % [b.footprint().x, b.footprint().y]
	building_facts.size.tooltip_text = "Footprint · %d × %d tiles (1 tile = 2 m)" % [b.footprint().x, b.footprint().y]
	if b.kind in Definitions.JOB_ATTACHMENTS or b.kind in Definitions.PROCESS_EQUIPMENT or b.kind in Definitions.INDUSTRIAL_CORES or b.kind in Definitions.POWER_ATTACHMENTS:
		var site:Dictionary=Definitions.Catalog.index("buildings")[b.kind]
		var metres:Array=site.footprint_m
		building_facts.size.text="%d × %d m"%[metres[0],metres[1]]
		var tier:="TL%d"%int(site.tech_level)
		if b.kind in Definitions.INDUSTRIAL_CORES and site.grade==2:
			if site.tech_level==5: tier+="+"
			tier+=" · 2× speed"
		if b.kind in Definitions.GAS_POWER_PLANTS and site.grade==2: tier="TL5+ · 2× power"
		building_facts.size.tooltip_text="%s · %d × %d tiles including couplings"%[tier,d.size.x,d.size.y]
	if not b.under_construction:
		building_facts.maintenance=_paragraph(inspector,"")
		if Fields.supports(b.kind): building_facts.deposit=_paragraph(inspector,"")
		if b.kind not in Definitions.POWER_ATTACHMENTS and b.kind not in [Definitions.SCRUBBER,Definitions.POLYMER_HEAT]: _recipe_controls(b)
		if b.kind==Definitions.POLYMER_HEAT and b.stats.has("refinery_core"):
			_button(inspector,"Inspect Polymer Works",_select.bind("building",int(b.stats.refinery_core)))
		if b.kind in Definitions.CORE_JOB_SITES:
			preload("res://scripts/manufacturing_bays.gd").panel(self,b)
		if b.kind in Definitions.GAS_POWER_PLANTS:
			preload("res://scripts/gas_turbine_bays.gd").panel(self,b)
	if b.kind in Definitions.POWER_ATTACHMENTS and b.stats.has("power_core"):
		if b.kind==Definitions.HEAT_RECOVERY and not b.under_construction:
			for output in ["steam","hot_water"]:
				var text:="Steam + Low Heat" if output=="steam" else "Hot water"
				_button(inspector,text,_command.bind("recovery_mode",{"building":b.id,"output":output}))
		_button(inspector,"Inspect gas power plant",_select.bind("building",int(b.stats.power_core)))
	if not b.under_construction and b.kind in preload("res://scripts/workshop_manuals.gd").SHOPS:
		preload("res://scripts/manuals_panel.gd").new().build(self,b)
	_hint(inspector, d.description)
	var price:Dictionary=preload("res://scripts/construction.gd").cost(b.kind)
	if not price.is_empty(): _goods_line("Construction", price)
	var equipment:=preload("res://scripts/construction.gd").installation_text(b.kind)
	if not equipment.is_empty(): _hint(inspector,equipment)
	if b.stats.has("robot_grade"):
		_hint(inspector,"Robot G%d · +%d%% output · 1 Compute per cycle"%[b.stats.robot_grade,(int(b.stats.robot_grade)-1)*25])
	if b.under_construction: _hint(inspector,"Requires 2 builders present. Pauses with fewer than two; materials already paid.")
	preload("res://scripts/defence_panel.gd").building(self,b)
	if not b.under_construction and b.worker_capacity()>0 and not state.Industry.is_module(b) and b.kind not in Definitions.WATCHTOWERS and Definitions.keeper_slots(b.kind)==0:
		_hint(inspector,"1 worker operates at full speed. Others add none: they keep it running while the first is away. Health, skill and a Tool (+5%) count.")
	var skill_recipe:=Definitions.recipe_for(b.kind,b.current_recipe)
	if not skill_recipe.knowledge_domain.is_empty() and not state.Industry.is_module(b):
		var skill := _fact(facts, "skill")
		skill.text = skill_recipe.knowledge_domain.capitalize()
		skill.tooltip_text = "Productivity · L1 110% · L2 120% · L3 130% · L4 160% · L5 200%"
		for need in skill_recipe.labour:
			if need.min_skill>0: _paragraph(inspector,"Required: %s level %d"%[need.domain.capitalize(),need.min_skill],GOLD)
	live_details = _label(inspector, "", 13, MUTED)
	live_details.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	if b.under_construction or not Definitions.BUILDING_TYPES[b.kind].allowed_recipes.is_empty():
		building_progress_bar=ProgressBar.new()
		building_progress_bar.name="RecipeProgress"
		building_progress_bar.custom_minimum_size.y=18
		inspector.add_child(building_progress_bar)
	preload("res://scripts/frontier_panel.gd").furnace_controls(self,b)
	preload("res://scripts/industrial_view.gd").controls(self,b)
	_button(inspector, "Focus on building · F", _focus_selected)
	var enabled = CheckButton.new()
	enabled.text = "Building enabled"
	enabled.button_pressed = b.enabled
	enabled.toggled.connect(func(value: bool) -> void:
		_edit_building(b.id,"enabled",value)
		DebugLog.write("DEBUG", "attribute_edited", {"kind": "building", "id": b.id, "attribute": "enabled", "value": value}, state.elapsed))
	inspector.add_child(enabled)
	_slider("Condition / %", b.condition * 100.0, 0, 100, func(value: float) -> void: _edit_building(b.id,"condition",value/100.0))
	_slider("HP", b.hp, 0, DataSchema.normalize("building_type", Definitions.BUILDING_TYPES.get(b.kind)).max_hp, func(value: float) -> void: _edit_building(b.id,"hp",value))
	if b.kind in ["tent","campfire"] and not b.under_construction:
		_button(inspector, "Assign next idle settler to rest", func() -> void:
			for person in state.settlers:
				if person.job == "Idle" and _command("assign",{"settler":person.id,"job":"Rest","building":b.id}).ok:
					message(person.display_name + " assigned to rest at " + b.display_name)
					return
			message("No idle settler or building is unavailable."))
	if state.Restoration.housing(b):
		preload("res://scripts/residents_panel.gd").new().build(self,b)
	if b.worker_capacity()==0:
		_paragraph(inspector,"This building doesn't need workers")
	if b.stats.has("process_owner"):
		for s in state.settlers:
			if state.assigned_to(s,b.id):
				_button(inspector,s.display_name+" · unassign",func() -> void: _command("assign",{"settler":s.id,"job":"Idle"}); _show_building.call_deferred(b))
	elif b.worker_capacity() > 0:
		var task:="Keep" if Definitions.keeper_slots(b.kind)>0 and not b.under_construction else "Work"
		_label(inspector, "WORKERS", 13, GOLD)
		var worker_picker:=OptionButton.new()
		worker_picker.name="WorkerPicker"
		for person in state.settlers:
			if state.assigned_to(person,b.id) or person.cart_id>=0: continue
			worker_picker.add_item(person.display_name+" · "+person.job)
			worker_picker.set_item_metadata(worker_picker.item_count-1,person.id)
		inspector.add_child(worker_picker)
		var assign_button=_button(inspector,"Assign / reassign selected worker",func():
			if worker_picker.selected<0: return
			var result:=_command("assign",{"settler":int(worker_picker.get_item_metadata(worker_picker.selected)),"job":task,"building":b.id})
			message("Worker assigned." if result.ok else result.message)
			_show_building.call_deferred(state.get_building(b.id)))
		assign_button.disabled=worker_picker.item_count==0
		for s in state.settlers:
			if state.assigned_to(s,b.id):
				_button(inspector, s.display_name + " · unassign", func() -> void: _command("assign",{"settler":s.id,"job":"Idle"}); _show_building.call_deferred(b))
		_button(inspector, "Assign next idle settler", func() -> void:
			for s in state.settlers:
				if s.job == "Idle" and s.path.is_empty():
					if _command("assign",{"settler":s.id,"job":task,"building":b.id}).ok:
						message(s.display_name + " assigned.")
						_show_building.call_deferred(b)
						return
			message("No available worker slot or reachable idle settler."))
	_refresh_live_details()
	plates.show_building(b)
	_sync_panels()

## Whether every search word appears in the recipe's name, place, buildings or goods.
func recipe_matches(id:String,terms:Array) -> bool:
	if terms.is_empty(): return true
	var r:Dictionary=Definitions.RECIPES[id]
	var meta:Dictionary=r.production
	var text:=str(r.name," ",meta.get("group","")," ",meta.get("station","")," ",meta.get("source",""))
	for edge in meta.get("line",[]):
		for kind in edge.kinds: text+=" "+Definitions.BUILDINGS[kind].name
	for ingredient in r.consumes+r.produces: text+=" "+Definitions.GOODS[ingredient.good].name
	text=text.to_lower()
	return terms.all(func(term): return text.contains(term))

func _fill_recipe_picker(picker:OptionButton, allowed:Array, selected:String, query:String, host:String, half_speed:Array=[]) -> void:
	picker.clear()
	var terms:=query.to_lower().split(" ",false)
	var current:=-1
	for id in allowed:
		var r:Dictionary=Definitions.RECIPES[id]
		var meta:Dictionary=r.production
		if not recipe_matches(id,terms): continue
		var slow:bool=id in half_speed
		var bonus:=(host in Definitions.JOB_ATTACHMENTS or host in Definitions.METAL_REFINERIES) and preload("res://scripts/manufacturing_bays.gd").matches(r,host)
		picker.add_item(("Half speed · " if slow else "")+("1.5× · " if bonus else "")+str(r.name))
		var idx:=picker.item_count-1
		picker.set_item_disabled(idx,not state.recipe_unlocked(id))
		picker.set_item_metadata(idx,id)
		var tip:=str(r.name," · ",meta.get("station",Definitions.BUILDINGS[r.building_type].name))
		if meta.has("retort"): tip+="\n"+meta.detail
		var needs:Array=preload("res://scripts/process_lines.gd").edges(host,meta)
		if not needs.is_empty():
			tip+="\n"+preload("res://scripts/process_lines.gd").guide(host,needs)
		if slow: tip+="\nHalf speed here. Full speed at "+Definitions.BUILDINGS[r.building_type].name+"."
		var warning:String=preload("res://scripts/data/catalog.gd").document("production_warnings").get(id,"")
		if not warning.is_empty(): tip+="\n"+warning
		picker.get_popup().set_item_tooltip(idx,tip)
		if selected==id: current=idx
	picker.select(current)
	picker.disabled=picker.item_count==0
	if current<0: picker.text="No matching recipes" if picker.disabled else "Select a recipe (%d)"%picker.item_count

func _preview_retort_receiver(id:int,kind:String) -> void:
	var retort=state.get_building(id)
	if retort==null: return
	var site:=RetortGas.receiver_site(retort,kind)
	if site==null: return
	_begin_build(kind)
	retort_preview=site
	build_rotation=site.quarter_turns

func _recipe_controls(b) -> void:
	var process_kind:=Definitions.process_base(b.kind)
	if b.stats.has("process_owner"):
		var owner=state.get_building(int(b.stats.process_owner))
		if owner!=null:
			_hint(inspector,"Part of "+Definitions.cached_recipe(owner.kind,owner.current_recipe).name+". Assign workers or change the order at "+Definitions.BUILDINGS[owner.kind].name+".")
			return
	if process_kind=="heat_exchanger_g1":
		_hint(inspector,"Stand it against a Gas Reactor, gas inlet to product outlet. Select the order at the reactor.")
		return
	var allowed: Array=Definitions.BUILDING_TYPES[b.kind].allowed_recipes
	var half_speed: Array=Definitions.BUILDING_TYPES[b.kind].half_speed
	if allowed.is_empty(): return
	_label(inspector,"JOB 1" if b.kind in Definitions.DUAL_JOB_SITES else "RECIPE",13,GOLD)
	var current:=Definitions.cached_recipe(b.kind,b.current_recipe)
	if allowed.size()>1:
		var picker:=OptionButton.new(); picker.name="RecipePicker"
		picker.fit_to_longest_item=false
		picker.text_overrun_behavior=TextServer.OVERRUN_TRIM_ELLIPSIS
		if allowed.size()>12:
			var search:=LineEdit.new()
			search.name="RecipeSearch"
			search.placeholder_text="Search goods, ingredients or facilities"
			search.clear_button_enabled=true
			search.text_changed.connect(func(query:String): _fill_recipe_picker(picker,allowed,current.id,query,b.kind,half_speed))
			inspector.add_child(search)
		_fill_recipe_picker(picker,allowed,current.id,"",b.kind,half_speed)
		picker.item_selected.connect(func(index: int):
			var result:=_command("recipe",{"building":b.id,"recipe":picker.get_item_metadata(index)})
			message("Recipe changed; work progress restarted." if result.ok else "Recipe unavailable or a batch is already in progress.")
			# Rebind both selector and equation to the accepted simulation state.
			_show_building.call_deferred(state.get_building(b.id)))
		inspector.add_child(picker)
	if current.production.has("retort") or b.kind in RetortGas.RETORTS:
		building_facts.retort_gas=_paragraph(inspector,"",GOLD)
	if current.production.get("retort")=="produce" and RetortGas.peer(state,b,"gas_out")==null:
		var choices:=HBoxContainer.new()
		inspector.add_child(choices)
		_button(choices,"Preview burner",func(): _preview_retort_receiver(b.id,"burner_g1"))
		_button(choices,"Preview condenser",func(): _preview_retort_receiver(b.id,"condenser"))
	if b.kind in RetortGas.BURNERS and current.id!="order_burn_retort_gas" and RetortGas.source(state,b)!=null:
		_button(inspector,"Burn connected Retort Gas",func():
			if _command("recipe",{"building":b.id,"recipe":"order_burn_retort_gas"}).ok:
				_show_building.call_deferred(state.get_building(b.id)))
	var warning:String=preload("res://scripts/data/catalog.gd").document("production_warnings").get(current.id,"")
	if not warning.is_empty(): _hint(inspector,warning)
	if current.id in half_speed:
		_paragraph(inspector,"Half speed · each batch takes twice as long here. Full speed at "+Definitions.BUILDINGS[current.building_type].name+".",GOLD)
	var times:float=current.production.get("paces",{}).get(b.kind,1.)
	if times>1. and not current.production.has("line"): _hint(inspector,"%d times the speed of the lowest grade that makes this. Each grade makes twice as much as the one below."%int(times))
	if not current.produces.is_empty():
		var made:Dictionary=current.produces[0]
		var kind:String=state.Carts.BUILT.get(state.Inventory.key(made.good,int(made.grade)),"")
		if not kind.is_empty():
			var electric:bool=state.Carts.electric({"vehicle_kind":kind,"grade":int(made.grade)})
			_hint(inspector,"Leaves as a vehicle beside the building"+("." if kind=="wheelbarrow" else ", charged and ready to drive." if electric else ", with a full tank."))
	var spec:Dictionary=current.production
	if not spec.is_empty():
		var station:String=spec.station
		if spec.has("line"): station=Definitions.BUILDINGS[b.kind].name.split(" · ")[0]
		if process_kind=="settling_tank_g1": station="Settling Tank"
		if process_kind=="granulator_g1":
			station="Granulation" if spec.has("line") else "Powder drying"
		_paragraph(inspector,str(spec.group,"  /  ",station),GOLD)
		var needs:Array=preload("res://scripts/process_lines.gd").edges(b.kind,spec)
		if not needs.is_empty():
			_hint(inspector,preload("res://scripts/process_lines.gd").guide(b.kind,needs))
		if spec.has("equipment") and (b.kind in Definitions.GAS_REACTORS or b.kind in Definitions.COKERS or b.kind in Definitions.LIQUID_REACTORS) and b.kind.begins_with(spec.get("equipment_of","")): _hint(inspector,"Made with the "+spec.equipment+", which the lower grades do not have.")
		if spec.get("temporary_host",false):
			_hint(inspector,"Temporary production site until the dedicated facility is available.")
		if spec.has("deposit"):
			_hint(inspector,"Centre this building inside the surveyed %s ring."%Fields.NAMES[spec.deposit])
		elif spec.get("coastal",false):
			_hint(inspector,"Place the intake within 3 tiles of the sea. Rivers and ponds supply fresh water.")
		elif spec.get("source","")!="":
			var site:=str(spec.source)
			if spec.get("finite",false):
				var left:=int(spec.get("limit",1))-int(state.production_state.get(spec.reserve,0))
				site+=" · %d remaining"%left
			_paragraph(inspector,site)
		if spec.get("detail","")!="": _paragraph(inspector,str(spec.detail))
		if spec.get("repair",false):
			if b.stats.get("repair_attachment",0)>=2:
				_paragraph(inspector,"Workshop attachment fitted")
			else:
				_paragraph(inspector,"Assign an L3+ Mechanic or fit a G2+ repair attachment.")
				_button(inspector,"Fit attachment · 1 Tool G2+",func():
					if _command("fit_repair_attachment",{"building":b.id}).ok:
						_show_building.call_deferred(state.get_building(b.id))
					else: message("Requires one Tool G2 or better and a working workshop or O&M repair bay."))
		if spec.has("catalyst"):
			_paragraph(inspector,"Retained catalyst · "+Definitions.GOODS[spec.catalyst.good].name+" G%d+"%spec.catalyst.min_grade)
		if spec.has("installed") and not b.stats.get("equipped",{}).has(current.id):
			for t in spec.installed:
				_paragraph(inspector,"Install once · %s × %s G%d+"%[t.qty,Definitions.GOODS[t.good].name,t.min_grade])
		if spec.get("separation",false):
			_hint(inspector,"Target recovery varies with the parcel. Unrecovered minerals remain in Mixed Ore.")
			if b.kind.begins_with("ore_sorter"):
				_hint(inspector,["Hand sorting","Mechanical separation","Balanced separation"][int(Definitions.BUILDING_TYPES[b.kind].grade)-1])
			if b.kind=="concentrate_beneficiation_g3" and current.product_family=="cassiterite":
				_hint(inspector,"Tin priority · increased cassiterite recovery at the expense of iron.")
		if spec.has("pool") or spec.has("randomMix"): _paragraph(inspector,"The output mix varies by batch.")
		if spec.has("chance"): _paragraph(inspector,"Chance per batch · %s%%"%spec.chance.percent)
	recipe_row=preload("res://scripts/recipe_row.gd").new()
	inspector.add_child(recipe_row)
	recipe_row.refresh(state,b)

func _show_resource(r: Dictionary) -> void:
	_clear_inspector()
	_label(inspector, "RESOURCE  /  %03d" % r.id, 13, GOLD)
	_label(inspector, "River fishing" if r.get("site_type")=="river" else Definitions.RESOURCE_TYPES[r.good].name, 20)
	live_details = _label(inspector, "", 14, MUTED)
	_button(inspector, "Focus on resource · F", _focus_selected)
	_button(inspector, "Assign next idle gatherer", func() -> void:
		for s in state.settlers:
			if s.job == "Idle" and s.path.is_empty():
				if not s.can_carry(r.good):
					message("Our settlers don't know how to recover this. They might need better tools.")
					return
				if not _command("assign_resource",{"settler":s.id,"resource":int(r.id)}).ok:
					message("This deposit is exhausted or unreachable.")
					return
				message(s.display_name + " assigned to gather " + r.good + ".")
				return
		message("No idle settler available."))
	_hint(inspector, "Gatherers collect up to %d units. They deliver to Storage or leave a visible ground pile beside a tent when no Storage exists." % SettlerData.CARRY_CAPACITY)
	_hint(inspector, "Renewable deposits replenish over each in-game day. Other deposits are finite.")
	_refresh_live_details()

func _refresh_live_details() -> void:
	_refresh_inspector()
	if is_instance_valid(live_details): live_details.text = Oxide.grades(live_details.text)
	if plates.mode in ["building", "settler"]: plates.refresh()

func _refresh_inspector() -> void:
	preload("res://scripts/defence_panel.gd").refresh(self)
	if selected_kind=="enemy":
		var found:=false
		for enemy in state.enemies:
			if enemy.id==selected_id:
				found=true
				preload("res://scripts/defence_panel.gd").refresh_talk(self,enemy)
				if is_instance_valid(live_details): live_details.text="%s\nCombat HP %.1f / 100\nUnarmed · 1 damage · 1 attack/min"%[enemy.display_name,enemy.combat.hp]
				view.selection.position=enemy.position
		if not found:
			selected_kind=""; view.selection.visible=false; _clear_inspector(); _label(inspector,"Attacker defeated.",16)
		return
	if live_details == null: return
	preload("res://scripts/frontier_panel.gd").update_dig_grid(self)
	var residents:=inspector.get_node_or_null("Residents")
	if residents!=null: residents.refresh()
	var repairs:=inspector.get_node_or_null("Restoration")
	if repairs!=null:
		if repairs.building>=0 and not state.Restoration.broken(state.get_building(repairs.building)): _show_building(state.get_building(repairs.building))
		else: repairs.refresh()
		return
	if selected_kind=="substation":
		inspector.get_node("Substation").refresh()
		inspector.get_node("Expedition").refresh()
		return
	if selected_kind in ["cart","ruin","excavation"]:
		preload("res://scripts/frontier_panel.gd").refresh(self,selected_kind,selected_id)
		if selected_kind=="cart": view.selection.position=state.Carts.position(state.Carts.get_cart(state,selected_id))
		return
	if selected_kind == "settler":
		var s = _selected_settler()
		if s == null:
			selected_kind=""; view.selection.visible=false; _clear_inspector(); _label(inspector,"This settler has died.",16)
			return
		var talk:=inspector.get_node_or_null("SettlementTalk") as Button
		if talk!=null:
			var field=preload("res://scripts/field_expeditions.gd")
			var issue:String=field.dispute(state,s)
			talk.visible=not issue.is_empty()
			if talk.visible:
				var envoy=field.speaker_for(state,s.position,s.id)
				talk.disabled=envoy==null
				talk.text="Settle strike" if issue=="strike" else "Negotiate with breakaways"
				talk.tooltip_text="Bring another negotiator within 10 m." if envoy==null else "Negotiator · "+envoy.display_name
		if is_instance_valid(skills_label):
			skills_label.text=preload("res://scripts/skill_progression.gd").describe(s,state)
		live_details.text = s.activity + (" · STARVING" if s.starving else "")
		var rest := preload("res://scripts/accommodation.gd")
		if rest.right_side(s): live_details.text += "\n%s · +10%% work speed for %.1f h" % [rest.RIGHT_SIDE, maxf(0, s.right_side_until - state.elapsed) / 3600.0]
		elif rest.well_rested(s): live_details.text += "\nWell Rested · +5%% work speed for %.1f h" % ((s.sleep_seconds - rest.DAY) / 3600.0)
		_refresh_settler_facts(s)
		for pair in [[happy_slider, s.happiness], [health_slider, s.health]]:
			var slider: HSlider = pair[0]
			if slider != null and not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
				slider.set_value_no_signal(pair[1])
				slider.get_meta("value_label").text = "%+.1f" % pair[1]
		if not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			for component in component_sliders:
				var component_slider: HSlider = component_sliders[component]
				component_slider.set_value_no_signal(s.health_components[component])
				component_slider.get_meta("value_label").text = "%.0f%%" % (s.health_components[component]*100)
			for property in access_sliders:
				var slider: HSlider = access_sliders[property]
				slider.set_value_no_signal(s.get(property))
				slider.get_meta("value_label").text = "%+.1f" % s.get(property)
			if carry_amount_control != null and not carry_amount_control.get_line_edit().has_focus():
				carry_amount_control.set_value_no_signal(s.carried_amount)
			if carry_goods_control != null:
				var known:=false
				for index in range(carry_goods_control.item_count):
					if carry_goods_control.get_item_metadata(index)==s.carried_good: known=true
				if not known and s.cheat_cargo:
					_good_item(carry_goods_control, s.carried_good)
				for index in range(carry_goods_control.item_count):
					if carry_goods_control.get_item_metadata(index) == s.carried_good:
						carry_goods_control.select(index)
						carry_goods_control.tooltip_text = Icons.name_of(s.carried_good)
	elif selected_kind == "building":
		var b = state.get_building(selected_id)
		if is_instance_valid(recipe_row): recipe_row.refresh(state,b)
		if inspector.has_node("WorkshopManuals"): inspector.get_node("WorkshopManuals").refresh(state,b)
		if inspector.get_meta("construction",false)!=b.under_construction:
			_show_building.call_deferred(b); return
		var count=state.staff_counts(b)
		if is_instance_valid(building_progress_bar): building_progress_bar.value=state.recipe_progress(b)*100
		live_details.text = b.status
		if b.kind==Definitions.SCRUBBER: live_details.text+="\nPower draw · %.0f kW"%b.stats.get("draw_kw",0.)
		if b.stats.has("exhaust_rate"):
			var exhaust:Dictionary=b.stats.exhaust_rate
			live_details.text+="\nVenting %.2f CO₂/h · %.2f polluted exhaust/h"%[exhaust.carbon_dioxide,exhaust.polluted_exhaust]
			for good in exhaust.recovered:
				live_details.text+="\nRecovered · %s %.3f/h"%[Definitions.GOODS[good].name,exhaust.recovered[good]]
		if b.kind==Definitions.HEAT_RECOVERY:
			live_details.text+="\nSelected · "+("Steam + Low Heat" if b.stats.get("recovery_mode","steam")=="steam" else "Hot water")
		_refresh_facts(b, count)
		if Definitions.keeper_slots(b.kind)>0 and not b.under_construction: live_details.text+="\n"+preload("res://scripts/store_keepers.gd").report(state,b)
		if state.Industry.is_module(b):
			live_details.text+="" if Definitions.keeper_slots(b.kind)>0 else "\nThis building doesn't need workers" if b.worker_capacity()==0 else "\nPresent operators: %d / %d slots · minimum 1"%[int(b.stats.get("workers_present",0)),b.worker_capacity()]
			if b.kind in ["exhaust_tower","exhaust_chimneys"]:
				for medium in DataSchema.dictionary(b.stats.get("exhaust_flow")):
					live_details.text+="\n%s: %.1f units/h · %.2f total vented"%[str(medium).capitalize(),b.stats.exhaust_flow[medium],DataSchema.number(DataSchema.dictionary(b.stats.get("exhaust_totals")).get(medium))]
			elif b.kind=="heat_source":
				live_details.text+=state.Industry.Exhaust.report(state,b)
				if state.Industry.boils(b): live_details.text+="\nWater barrel · %.0f / %.0f L"%[state.Industry.Coolant.stored(b),state.Industry.Coolant.basin(b.kind)]
			elif b.stats.has("exhaust_destination"):
				var tower=state.get_building(int(b.stats.exhaust_destination))
				live_details.text+="\nExhaust: "+(tower.display_name if tower!=null else "Local vent · optional exhaust module")
			if b.kind=="process_chamber" and not b.current_recipe.begins_with("order_"): live_details.text+="\n"+state.Industry.input_feedback(state,b)+state.Industry.starter_text(b)
			var connected:=PackedStringArray()
			for port in b.stats.get("connections",{}):
				var other=state.get_building(int(b.stats.connections[port]))
				if other!=null: connected.append(port.capitalize()+" → "+other.display_name)
			if not b.kind.begins_with("flat_conveyor_"): live_details.text+="\nConnected:\n"+("\n".join(connected) if not connected.is_empty() else "None — align matching ports")
			var stored:=PackedStringArray()
			for token in b.inventory_buffers:
				if DataSchema.number(b.inventory_buffers[token])<=0: continue
				stored.append("%s G%d: %.1f"%[Definitions.GOODS[state.Inventory.good(token)].name,state.Inventory.grade(token),b.inventory_buffers[token]])
			if not stored.is_empty(): live_details.text+="\nBuffers: "+" · ".join(stored)
		if b.kind in Definitions.THERMAL_PIPES or b.kind in state.Industry.Thermal.BOILERS or b.stats.has("thermal"):
			if b.stats.has("pipe_metres"): live_details.text+="\nPipe run · %d m · %s"%[b.stats.pipe_metres,state.Industry.Thermal.describe(b.stats.pipe_range)]
			var thermal:=state.Industry.Thermal.summary(b)
			if not thermal.is_empty(): live_details.text+="\n"+thermal
		if Definitions.general_store(b.kind): live_details.text+="\nWater delivered here: %d\nUsable for drinking and refilling small containers\nSettlement stock: Iron Ore %d\nCars %d · Engines %d · Diesel %d L" % [state.Water.stored(b),state.stock.hematite,state.stock.car,state.Inventory.quantity(state.stock,"engine"),state.stock.get("diesel@2",0)]
		if b.kind=="pump": live_details.text+="\nA connected garden or industrial farm fills first. Haul surplus water to storage."
		if b.kind in Definitions.IRRIGATED_SITES and b.kind!="garden_g1":
			live_details.text+="\nWater inlet · %.0f / %.0f L   Storage · %.0f L"%[DataSchema.number(b.inventory_buffers.get("water")),Definitions.BUILDING_TYPES[b.kind].ports[0].storage_capacity,state.stock.water]
		if b.kind=="furnace":
			live_details.text+="\nMolten Iron in the furnace: %.0f / %.0f"%[DataSchema.number(b.inventory_buffers.get("molten_hematite")),Definitions.BUILDING_TYPES.furnace.storage_capacity]
			var vent=state.get_building(int(DataSchema.dictionary(b.stats.get("connections")).get("air",-1)))
			live_details.text+="\nVentilation: "+(vent.display_name if vent!=null else "Not connected · east air port")
			var hearth=state.get_building(int(DataSchema.dictionary(b.stats.get("connections")).get("heat",-1)))
			live_details.text+="\nHeat: "+("from the "+hearth.display_name if hearth!=null else "none · place a Heat Source against the furnace")+state.Industry.Exhaust.report(state,b)
			live_details.text+="\nAirflow: %.1f · current recipe rate unchanged"%DataSchema.number(b.stats.get("ventilation_airflow"))
		if b.current_recipe=="make_bottles":
			var carried=state.carried_bottles()
			live_details.text+="\nSmall Containers produced here: %d\nEmpty in Storage: %d\nCarried: %d empty, %d filled\nSettlers automatically take and fill small containers."%[int(DataSchema.dictionary(b.stats.get("recipe_runs")).get("make_bottles",0)),state.stock.bottles,carried.x,carried.y]
	elif selected_kind == "resource":
		var r: Dictionary = state.resources[selected_id]
		live_details.text = "Permanently exhausted" if r.get("exhausted",false) else "%.2f units remaining\nReplenishment  %.1f units / day while active\n" % [r.quantity,r.regen_rate]
		if r.get("capacity",0)>0: live_details.text+="Capacity  %.0f units\n"%r.capacity
		live_details.text+="Tile  %d, %d"%[r.cell.x,r.cell.y]
	elif selected_kind == "ground_good":
		var pile: Dictionary = state.ground_goods[selected_id]
		live_details.text="%d units on the ground · G%d"%[int(pile.quantity),int(pile.get("grade",1))]

func _refresh_roster() -> void:
	roster.refresh(state.poses)

func _refresh_summary() -> void:
	roster.update_labels(state.poses)
	var counts = [0,0,0,0,0,0,0]
	var loyalty := 0.0
	var unmet := 0
	for person in state.poses:
		if person.working: counts[0]+=1
		if person.job in ["Idle","Rest"]: counts[1]+=1
		if person.food_seconds/86400.0<0.2: counts[2]+=1
		if person.water_seconds/person.water_capacity<0.2: counts[3]+=1
		var tired:bool=person.sleep_seconds/86400.0<0.2
		var afraid:bool=person.fear>0.8
		var cold:=DataSchema.number(person.health_components.get("warmth",1.0))<1.0
		if tired: counts[4]+=1
		if afraid: counts[5]+=1
		if cold: counts[6]+=1
		if tired or afraid or cold: unmet+=1
		loyalty += person.loyalty
	var people: int = state.poses.size()
	metrics.text = str(people)
	metrics.tooltip_text = "Settlers %d · working %d · idle %d" % [people, counts[0], counts[1]]
	food_stat.text = str(int(state.food_total()))
	food_stat.tooltip_text = "Food in store · %d hungry" % counts[2]
	_warn(food_stat, counts[2] > 0)
	var water: float = state.Water.total_stored(state) + DataSchema.number(state.stock.get("bottled_water"))
	water_stat.text = str(int(water))
	water_stat.tooltip_text = "Water in store · %d thirsty" % counts[3]
	_warn(water_stat, counts[3] > 0)
	needs_stat.text = str(unmet)
	needs_stat.tooltip_text = "Other needs · %d tired · %d afraid · %d cold" % [counts[4], counts[5], counts[6]]
	_warn(needs_stat, unmet > 0)
	var shaft := 0.0
	var electric := 0.0
	for b in state.buildings:
		shaft += DataSchema.number(b.stats.get("mechanical_kw")) if b.kind in Power.SOURCES else 0.0
		if b.kind in Power.CONSUMERS or b.kind in Definitions.GAS_POWER_PLANTS:
			electric += DataSchema.number(b.stats.get("electrical_kw"))
	power_stat.text = "%d kW" % roundi(electric if electric>0 else shaft)
	power_stat.tooltip_text = "Power · %.0f kW shaft · %.0f kW electric" % [shaft, electric]
	var st:Dictionary=state.frontier.station
	region_stat.text = "%d/%d"%[Station.held_count(st),Station.REGIONS.size()]
	region_stat.tooltip_text = Station.region_summary(st)+"\nShow southwest substation"
	loyalty_stat.text = "%d%%" % int(round(100.0 * loyalty / maxi(1, people)))
	loyalty_stat.tooltip_text = "Loyalty · settlers' average"
	_refresh_clock()
	var minutes = floori(state.hour_of_day() * 60.0 + 0.000001) % 1440
	clock_label.text = "DAY %02d · %02d:%02d" % [1 + state.day_index(), minutes / 60, minutes % 60]
	if food_popup.visible: food_popup.refresh(state.goods_report)

## The speed in force is the mint key; while paused, that is the pause key.
func _refresh_clock() -> void:
	if is_equal_approx(shown_speed, speed): return
	shown_speed = speed
	clock_label.tooltip_text = "PAUSED" if speed == 0 else "%d× speed" % int(speed)
	clock_label.mouse_filter = Control.MOUSE_FILTER_PASS
	pause_button.icon = HudIcons.icon("play" if speed == 0 else "pause")
	Oxide.dress(pause_button, Vector2(5, 4), speed == 0)
	for rate in speed_keys: Oxide.dress(speed_keys[rate], Vector2(5, 4), is_equal_approx(rate, speed))

## One fact chip: an icon and a short figure; its meaning is on hover.
func _fact(parent: Node, icon: String) -> Button:
	var chip := Button.new()
	chip.name = icon.capitalize() + "Fact"
	chip.flat = true
	chip.focus_mode = Control.FOCUS_NONE
	chip.mouse_default_cursor_shape = Control.CURSOR_ARROW
	chip.icon = HudIcons.icon(icon)
	chip.add_theme_constant_override("icon_max_width", 22)
	chip.add_theme_constant_override("h_separation", 6)
	chip.add_theme_font_size_override("font_size", 15)
	for state_name in ["normal", "hover", "pressed"]:
		var chip_style := StyleBoxEmpty.new()
		chip_style.content_margin_left = 2; chip_style.content_margin_right = 6
		chip_style.content_margin_top = 2; chip_style.content_margin_bottom = 2
		chip.add_theme_stylebox_override(state_name, chip_style)
	parent.add_child(chip)
	return chip

func _refresh_facts(b, count: Vector2i) -> void:
	var melt:Label=building_facts.get("melt")
	if is_instance_valid(melt): melt.text=preload("res://scripts/manufacturing_bays.gd").melt_summary(state,b)
	var second:Label=building_facts.get("second_job")
	if is_instance_valid(second) and b.stats.has("second_recipe"):
		building_facts.second_equation.refresh(state,b,b.stats.second_recipe)
		var order:=Definitions.cached_recipe(b.kind,b.stats.second_recipe)
		second.text="Job 2 · %d%%"%floori(100.*b.stats.get("second_progress",0.)/maxf(1.,order.duration))
	var gas:Label=building_facts.get("retort_gas")
	if is_instance_valid(gas): gas.text=RetortGas.summary(state,b)
	var deposit:Label=building_facts.get("deposit")
	if is_instance_valid(deposit):
		var field:=Fields.at_site(b)
		deposit.text=Fields.summary(state,field) if not field.is_empty() else ("Sea coast · seawater intake" if Fields.near_sea(b) else "No matching underground field")
	var service:Label=building_facts.get("maintenance")
	if is_instance_valid(service):
		var orders=preload("res://scripts/production_orders.gd")
		var own:bool=b.kind in Definitions.MAINTENANCE_CENTRES
		var radius:float=orders.maintenance_radius(state,b) if own else orders.maintenance_at(state,b)
		service.visible=own or radius>0
		if own:
			service.text="Active maintenance coverage · %d m"%radius if radius>0 else "Maintenance coverage inactive"
		elif service.visible:
			service.text="Covered by O&M centre · %d m radius"%radius
	var chip: Button = building_facts.get("staff")
	if is_instance_valid(chip):
		chip.text = "%d/%d" % [count.x, b.worker_capacity()]
		chip.tooltip_text = "Staff %d / %d · %d working · %d batches made" % [count.x, b.worker_capacity(), count.y, b.batches]
	chip = building_facts.get("build")
	if is_instance_valid(chip):
		var hours: float = preload("res://scripts/construction.gd").duration(b.kind) / 3600.0
		chip.text = "%.1f/%.0f h" % [b.construction_progress / 3600.0, hours]
		chip.tooltip_text = "Construction %.1f / %.0f hours · 2 builders must be present" % [b.construction_progress / 3600.0, hours]
	chip = building_facts.get("beds")
	if is_instance_valid(chip):
		chip.text = "%d/%d" % [state.Access.beds_used(state, b), state.Access.sleep_capacity(b)]
		chip.tooltip_text = "Beds reserved / occupied · %s" % chip.text
	chip = building_facts.get("rest")
	if is_instance_valid(chip):
		var rest := preload("res://scripts/accommodation.gd")
		chip.text = "%d%%" % roundi(100 * rest.night_share(state, b))
		chip.tooltip_text = "8 hours here restore %s of a day's rest · quality %.2f × heating %.2f · people who worked need 25%% more · above 100%% they wake Well Rested" % [chip.text, rest.quality(b), rest.heating(state, b)]
	chip = building_facts.get("power")
	if is_instance_valid(chip):
		var mechanical: float = DataSchema.number(b.stats.get("mechanical_kw"))
		var electric: float = DataSchema.number(b.stats.get("electrical_kw"))
		var generator:bool=b.kind in Power.CONSUMERS or b.kind in Definitions.GAS_POWER_PLANTS or b.kind in [Definitions.TURBINE_BLOCK,Definitions.STEAM_BLOCK]
		chip.text = "%.1f kW" % (electric if generator else mechanical)
		chip.tooltip_text = "Shaft %.2f kW · electric %.2f kW" % [mechanical, electric]
		if b.kind==Definitions.TURBINE_BLOCK:
			chip.tooltip_text = "Included in plant output · %.0f min of prepaid fuel left"%(float(b.stats.get("fuel_seconds",0))/60.)
		elif b.kind==Definitions.STEAM_BLOCK: chip.tooltip_text="Included in plant output · consumes steam only"
		elif generator: chip.tooltip_text += " · %.3f MWh generated" % DataSchema.number(b.stats.get("generated_mwh"))

func _refresh_settler_facts(s) -> void:
	if settler_facts.is_empty(): return
	var f := settler_facts
	f.food.text = "%.0f h" % (s.food_seconds / 3600.0)
	f.food.tooltip_text = "Food lasts %.1f h · meal today %s" % [s.food_seconds / 3600.0, "eaten" if s.last_eaten_day == state.day_index() else "pending"]
	f.water.text = "%.0f h" % (s.water_seconds / 3600.0)
	f.water.tooltip_text = "Water lasts %.1f h · %s" % [s.water_seconds / 3600.0, Icons.name_of(s.bottle) if not s.bottle.is_empty() else "No container"]
	f.sleep.text = "%.0f h" % (s.sleep_seconds / 3600.0)
	f.sleep.tooltip_text = "Rest reserve %.1f / 24 h" % (minf(s.sleep_seconds, 86400.0) / 3600.0)
	var rest := preload("res://scripts/accommodation.gd")
	if rest.well_rested(s): f.sleep.tooltip_text = "Well Rested · %.1f h left on top of a full 24 h reserve" % ((s.sleep_seconds - rest.DAY) / 3600.0)
	var tent_bonus := lerpf(1.0, rest.TENT_BONUS, s.tent_novelty)
	var housing_bonus := lerpf(1.0, rest.HOUSING_BONUS, s.housing_novelty)
	f.bed.text = "×%.1f / ×%.1f" % [tent_bonus, housing_bonus]
	f.bed.tooltip_text = "Habituation · a tent rests them ×%.1f, a house or flat ×%.1f · fades to ×1 over %d days of living there" % [tent_bonus, housing_bonus, rest.ADJUSTMENT_DAYS]
	f.warmth.text = "%.1f/12 h" % (s.warmth_seconds / Definitions.SECONDS_PER_HOUR)
	f.warmth.tooltip_text = "Warm today %.1f / 12 h" % (s.warmth_seconds / Definitions.SECONDS_PER_HOUR)
	f.carry.text = "%d/%d" % [s.carried_amount, s.cargo_capacity()]
	var loaded:bool=s.carried_amount>0 and not s.carried_good.is_empty()
	f.carry.icon=Icons.icon(s.carried_good) if loaded else HudIcons.icon("resources")
	var cargo:=Icons.name_of(s.carried_good)+" "+Oxide.roman(s.carried_grade) if loaded else "Empty"
	f.carry.tooltip_text = "%s · Carrying %d / %d · tool %s" % [cargo, s.carried_amount, s.cargo_capacity(), Oxide.roman(s.tool_grade) if s.basic_tool else "none"]
	f.work.text = "%.0f%%" % (s.working_speed * 100)
	f.work.tooltip_text = "Work speed %.0f%% · worked %.1f h in the preceding week" % [s.working_speed * 100, s.work_hours(state.elapsed)]
	var skill_system = preload("res://scripts/skill_progression.gd")
	var domain: String = skill_system.active_domain(state, s)
	if not domain.is_empty(): f.work.tooltip_text += " · %s %.0f%%" % [domain.capitalize(), skill_system.speed(s, domain) * 100]
	var tile: Vector2i = Definitions.world_tile(s.position)
	f.walk.text = "%.2f m/s" % s.walking_speed()
	f.walk.tooltip_text = "Speed %.2f m/game-s · tile %d, %d · at %.2f, %.2f, %.2f m" % [s.walking_speed(), tile.x, tile.y, s.position.x, s.position.y, s.position.z]
	for id in ["food", "water", "sleep"]:
		var seconds: float = s.get(id + "_seconds")
		var full: float = s.water_capacity if id == "water" else 86400.0
		if seconds / full < 0.2: f[id].add_theme_color_override("font_color", AMBER)
		elif id == "sleep" and rest.well_rested(s): f[id].add_theme_color_override("font_color", WELL)
		else: f[id].remove_theme_color_override("font_color")

## A corner figure turns amber while someone goes without.
func _warn(button: Button, on: bool) -> void:
	if on: button.add_theme_color_override("font_color", AMBER)
	else: button.remove_theme_color_override("font_color")

func message(text: String) -> void:
	DebugLog.write("INFO", "ui_notice", {"message": text}, state.elapsed)
	notice.text = Oxide.grades(text)
	notice_time = 7

func _save() -> void:
	var result = save_manager.save(simulation,SAVE_PATH,"Quicksave")
	message("Settlement saved locally." if result == OK else "Save failed: " + error_string(result))

func _load() -> void:
	if not save_manager.load_slot(simulation,SAVE_PATH):
		DebugLog.write("WARN", "load_failed", {"path": SAVE_PATH}, state.elapsed)
		message("No valid saved settlement found. Press F5 to save first.")
		return
	_restore_loaded_view()

func _open_saves(mode: String) -> void:
	if not game_menu.visible: _open_menu()
	game_menu.menu_panel.hide()
	ui.move_child(save_panel,-1)
	save_panel.open(mode)

func _restore_loaded_view() -> void:
	combat_alert_seen=int(state.combat_alert_revision)
	_sync_snapshot()
	research_panel.model = state.research
	_close_overlays()
	selected_kind = ""
	selected_id = -1
	_cancel_build()
	_create_view()
	view.update_lighting(1 if speed==0 else speed)
	_refresh_roster()
	_show_overview()
	_refresh_summary()
	message("Settlement loaded. Jobs, routes, research and skill progress restored.")

func _smoke_test() -> void:
	await get_tree().process_frame
	var tent = _command("place_building",{"kind":"tent","tile":Vector2i(42,40)})
	var kiln = _command("place_building",{"kind":"kiln","tile":Vector2i(53,42)})
	assert(tent != null and kiln != null)
	view.refresh_buildings()
	_select("settler", state.settlers[0].id)
	assert(_command("move",{"settler":state.settlers[0].id,"tile":Vector2i(52,51)}).ok)
	await get_tree().create_timer(0.5).timeout
	_select("building", kiln.id)
	await get_tree().process_frame
	_select("resource", 0)
	await get_tree().process_frame
	_select("settler", state.settlers[0].id)
	print("UI_SMOKE_PASS: world, inspector variants, selection and movement initialized")
	get_tree().quit()
