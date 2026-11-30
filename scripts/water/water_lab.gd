extends Node3D
const Scenarios = preload("res://scripts/water/water_scenarios.gd")
const Water = preload("res://scripts/water/surface_water.gd")
const View = preload("res://scripts/water/water_lab_view.gd")
var save_path := "user://water-lab-v1.json"
var sim
var scenario := 0
var view
var camera := Camera3D.new()
var status: Label
var hint: Label
var rain: HSlider
var grade: OptionButton
var crest: SpinBox
var selection: OptionButton
var edit_mode := 0
var paused := false
var speed := 8.0
var display_timer := 0.0
var show_arrows := true
var sim_usec := 0
var panel: PanelContainer
var outlet_on := false
var notice := ""
var rain_label: Label
var pause_button: Button
var yaw := -0.4
var camera_target := Vector3(40,0,56)
var camera_distance := 130.0
var dragging := false
var inspect := ""
var markers := Node3D.new()

func _ready() -> void:
	var environment := WorldEnvironment.new(); var settings := Environment.new()
	settings.background_mode = Environment.BG_SKY; settings.background_color = Color("17252e")
	settings.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR; settings.ambient_light_color = Color("c6d6df"); settings.ambient_light_energy = 0.75
	var sky_material:=ProceduralSkyMaterial.new()
	sky_material.sky_top_color=Color("6f98b1"); sky_material.sky_horizon_color=Color("ccd9dd")
	sky_material.ground_horizon_color=Color("aab8b4"); sky_material.ground_bottom_color=Color("394638")
	sky_material.sky_cover=preload("res://assets/materials/industrial/reflection_clouds.png")
	sky_material.sky_cover_modulate=Color(1,1,1,.5)
	var sky:=Sky.new(); sky.sky_material=sky_material; settings.sky=sky
	settings.reflected_light_source=Environment.REFLECTION_SOURCE_SKY
	environment.environment = settings; add_child(environment)
	var sun := DirectionalLight3D.new(); sun.rotation_degrees = Vector3(-55,-25,0); sun.light_energy = 1.0; sun.shadow_enabled = true; add_child(sun)
	camera.environment=settings.duplicate(); camera.environment.background_mode=Environment.BG_COLOR
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL; camera.size = 136; camera.far = 500; add_child(camera); update_camera()
	view = View.new(); add_child(view); add_child(markers)
	_build_ui(); reset_scenario(0)

func update_camera() -> void:
	camera.position = camera_target + Vector3(sin(yaw)*camera_distance,camera_distance*0.85,cos(yaw)*camera_distance)
	camera.look_at(camera_target)

func reset_scenario(kind: int) -> void:
	scenario = kind; sim = Scenarios.create(kind); view.last_revision = -1;view.reset_motion()
	selection.select(kind); rain.set_value_no_signal(sim.rain_mps*3600000)
	rain_label.text = "Rainfall: %.0f mm/hour" % rain.value
	notice = "Rain falls across the entire catchment." if kind == 2 else "Source at the upper end; open boundary at the lower end."
	outlet_on = false; inspect = ""; _markers(); view.refresh(sim,show_arrows); _status()

func _button(parent: Node, text: String, action: Callable) -> Button:
	var button := Button.new(); button.text = text; button.pressed.connect(action); parent.add_child(button); return button
func _label(parent: Node, text: String, size: int = 16) -> Label:
	var label := Label.new(); label.text = text; label.add_theme_font_size_override("font_size",size); label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; parent.add_child(label); return label
func _build_ui() -> void:
	var canvas := CanvasLayer.new(); add_child(canvas)
	panel = PanelContainer.new(); panel.position = Vector2(18,18); panel.custom_minimum_size = Vector2(350,0); panel.size.x = 350; canvas.add_child(panel)
	var style := StyleBoxFlat.new(); style.bg_color = Color("14232deb"); style.content_margin_left = 18; style.content_margin_right = 18; style.content_margin_top = 16; style.content_margin_bottom = 16; style.set_corner_radius_all(8); panel.add_theme_stylebox_override("panel",style)
	var column := VBoxContainer.new(); column.add_theme_constant_override("separation",9); panel.add_child(column)
	_label(column,"WATER / TERRAIN LAB",22)
	_label(column,"Flow follows water-surface slope.\nBreak a bank to open a new route.",15)
	selection = OptionButton.new()
	for name in Scenarios.NAMES: selection.add_item(name)
	selection.item_selected.connect(reset_scenario); column.add_child(selection)
	var time_row := HBoxContainer.new(); column.add_child(time_row)
	pause_button = _button(time_row,"Pause",func(): paused = not paused; pause_button.text = "Resume" if paused else "Pause")
	for rate in [1,8,32]: _button(time_row,"%d×"%rate,func(): speed = rate)
	_button(time_row,"Reset",func(): reset_scenario(scenario))
	rain_label = _label(column,"Rainfall: 0 mm/hour")
	rain = HSlider.new(); rain.min_value = 0; rain.max_value = 120; rain.step = 5
	rain.value_changed.connect(func(value): sim.rain_mps = value/3600000; rain_label.text = "Rainfall: %.0f mm/hour"%value)
	column.add_child(rain)
	_button(column,"Breach the marked bank / island",func(): Scenarios.breach(sim,scenario); notice = "Bank removed. Water volume is preserved; terrain now routes the flow."; refresh_now())
	_button(column,"Toggle turbine outlet mixing",func(): set_outlet(not outlet_on))
	_label(column,"Dam crest height",15)
	var dam_row := HBoxContainer.new(); column.add_child(dam_row)
	grade = OptionButton.new(); grade.add_item("G1 · 1–2 m"); grade.add_item("G2 · 1–5 m"); grade.add_item("G3 · 1–10 m"); dam_row.add_child(grade)
	crest = SpinBox.new(); crest.min_value = 1; crest.max_value = 2; crest.step = 1; crest.value = 2; crest.suffix = "m"; dam_row.add_child(crest)
	grade.item_selected.connect(func(i): crest.max_value = [2,5,10][i])
	var dam_buttons := HBoxContainer.new(); column.add_child(dam_buttons)
	_button(dam_buttons,"Place / raise dam",func(): Scenarios.dam(sim,scenario,crest.value); notice = "Crest set to %.1f m. Low banks can still overflow."%crest.value if scenario != 2 else "Use a river scenario for the test dam."; refresh_now())
	_button(dam_buttons,"Remove",func(): Scenarios.dam(sim,scenario,0); refresh_now())
	var tools := OptionButton.new(); tools.add_item("Click to inspect water / ground"); tools.add_item("Click to lower ground by 0.5 m"); tools.add_item("Click to raise ground by 0.5 m"); tools.item_selected.connect(func(i): edit_mode = i); column.add_child(tools)
	var vectors := CheckButton.new(); vectors.text = "Show measured flow direction"; vectors.button_pressed = true; vectors.toggled.connect(func(on): show_arrows = on; refresh_now()); column.add_child(vectors)
	var save_row := HBoxContainer.new(); column.add_child(save_row)
	_button(save_row,"Save test",save_test); _button(save_row,"Load test",load_test)
	status = _label(column,"",15)
	hint = _label(column,"",14)
	_label(column,"Wheel: zoom · Right drag: orbit\nDiagnostic terrain tools; no constructed canals.\nWater deeper than 0.1 m marks flooded ground.",13)

func refresh_now() -> void:
	view.refresh(sim,show_arrows); _status()
func _status() -> void:
	status.text = "Time %.1f s · %.0f× · %s\nStored %.2f m³\nInflow %.2f · Rain %.2f · Out %.2f m³\nBalance error %.8f m³\nSurface cells %d · Water triangles %d\nStep %.2f ms · Mesh %.2f ms\nQueued simulation %.2f s" % [sim.elapsed,speed,"paused" if paused else "running",sim.volume(),sim.source_volume,sim.rain_volume,sim.drained_volume,sim.balance_error(),view.wet_count,view.triangle_count,sim.last_step_usec/1000.0,view.last_mesh_usec/1000.0,sim.pending]
	hint.text = notice+"\n"+inspect
func _process(delta: float) -> void:
	if sim == null: return
	if not paused:
		var started := Time.get_ticks_usec(); sim.advance(delta*speed,64); sim_usec = Time.get_ticks_usec()-started
	display_timer += delta
	if display_timer >= 0.15:
		display_timer = 0; refresh_now()
func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		if event.button_index == MOUSE_BUTTON_RIGHT: dragging = event.pressed
		if event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
			camera.size = clampf(camera.size*(0.90 if event.button_index == MOUSE_BUTTON_WHEEL_UP else 1.11),30,200)
		if event.pressed and event.button_index == MOUSE_BUTTON_LEFT: pick(event.position)
	if event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x*0.008; update_camera()
func pick(mouse: Vector2) -> void:
	var origin := camera.project_ray_origin(mouse); var direction := camera.project_ray_normal(mouse)
	for step in range(1400):
		var p := origin+direction*step*0.25
		var x := floori(p.x/sim.cell_size); var z := floori(p.z/sim.cell_size)
		if not sim.valid_cell(x,z): continue
		var i: int = sim.index(x,z)
		if p.y > sim.surface(i): continue
		if edit_mode != 0:
			for dz in range(-1,2):
				for dx in range(-1,2):
					if sim.valid_cell(x+dx,z+dz): sim.set_bed(x+dx,z+dz,sim.bed[sim.index(x+dx,z+dz)]+(-0.5 if edit_mode == 1 else 0.5))
			view.last_revision = -1
		inspect = "Cell %d,%d · bed %.2f m\nSurface %.2f m · depth %.2f m\nSpeed %.2f m/s · %s\nSediment %.1f mg/L · mixing %.2f" % [x,z,sim.bed[i],sim.surface(i),sim.depth[i],sim.velocity(i).length(),"flooded" if sim.depth[i] >= 0.1 else "dry / shallow",sim.quality.kg_per_m3(sim,i)*1000,sim.quality.mixing[i]]
		refresh_now(); return
func save_test() -> void:
	var file := FileAccess.open(save_path,FileAccess.WRITE)
	if file == null: notice = "Save failed: "+error_string(FileAccess.get_open_error()); return
	file.store_string(JSON.stringify({"version":1,"scenario":scenario,"water":sim.to_dict()},"",true,true)); file.close()
	notice = "Saved terrain, water, barriers, rain and pending time."; _status()
func load_test() -> void:
	if not FileAccess.file_exists(save_path): notice = "No water test saved yet."; _status(); return
	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(save_path))
	if not data is Dictionary or data.get("version") != 1 or not data.get("water") is Dictionary or not Water._number(data.get("scenario")) or float(data.scenario) < 0 or float(data.scenario) > 2 or int(data.scenario) != data.scenario: notice = "Invalid save; current test preserved."; _status(); return
	var loaded = Water.from_dict(data.water)
	if loaded == null: notice = "Invalid water record; current test preserved."; _status(); return
	sim = loaded; outlet_on=not sim.quality.agitators.is_empty(); scenario = int(data.scenario); selection.select(scenario); rain.set_value_no_signal(sim.rain_mps*3600000); rain_label.text = "Rainfall: %.0f mm/hour"%rain.value
	view.last_revision = -1;view.reset_motion(); _markers(); notice = "Restored saved water and terrain."; refresh_now()

func _markers() -> void:
	for child in markers.get_children(): child.free()
	var spots := [["UPSTREAM · INFLOW",Vector2i(16,2)],["DOWNSTREAM · OUTFLOW",Vector2i(16,53)],["BREACH BANK",Vector2i(21,27)],["DAM SITE",Vector2i(16,35)]]
	if scenario == 1: spots = [["INFLOW",Vector2i(19,2)],["LEFT ARM",Vector2i(10,43)],["RIGHT ARM",Vector2i(30,43)],["BREACH ISLAND",Vector2i(20,33)]]
	if scenario == 2: spots = [["RAIN CATCHMENT",Vector2i(19,6)],["LAKE",Vector2i(19,27)],["BREACH BANK",Vector2i(32,28)]]
	for spot in spots:
		var cell: Vector2i = spot[1]
		var label := Label3D.new(); label.text = spot[0]; label.font_size = 48; label.pixel_size = 0.07
		label.billboard = BaseMaterial3D.BILLBOARD_ENABLED; label.no_depth_test = true; label.modulate = Color("ffe2a0")
		label.position = Vector3((cell.x+0.5)*sim.cell_size,sim.bed[sim.index(cell.x,cell.y)]+4,(cell.y+0.5)*sim.cell_size)
		markers.add_child(label)

func set_outlet(active: bool) -> void:
	outlet_on=active; sim.quality.agitators.clear()
	if active:
		for z in range(28,35):
			for x in range(13,20):
				if sim.depth[sim.index(x,z)]>0.025: sim.quality.agitators[sim.index(x,z)]=0.9*exp(-Vector2(x-16,z-31).length_squared()/2.0)
	notice="Outlet mixing stirs available sediment; the plume follows actual currents." if active else "Outlet mixing stopped; sediment can settle."
