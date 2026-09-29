extends SceneTree
var failures:=0
var checks:=0
var app
func _init() -> void: run.call_deferred()
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func escape() -> void:
	var key:=InputEventKey.new()
	key.physical_keycode=KEY_ESCAPE
	key.pressed=true
	app._input(key)
func capture(label: String) -> void:
	if DisplayServer.get_name()=="headless": return
	await process_frame
	RenderingServer.force_draw(false)
	expect(root.get_texture().get_image().save_png("res://test-results/"+label+".png")==OK,"Saved "+label)
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	await process_frame
	app.shadow_settings.path="/private/tmp/rebirth-shadow-menu-test.cfg"
	for key in app.shadow_settings.values: app.shadow_settings.values[key]=false
	app.shadow_settings.apply_to(app.view,app.distance)
	expect(not app.view.environment_settings.ssao_enabled,"Contact shading can be disabled")
	var defaults=app.ShadowSettings.new()
	expect(defaults.values.contact_shading,"Contact shading defaults on")
	expect(defaults.water_quality=="high","Water quality defaults to High")
	var legacy:=ConfigFile.new()
	legacy.set_value("shadows","two_cascades",true)
	legacy.save("/private/tmp/rebirth-legacy-graphics.cfg")
	defaults.path="/private/tmp/rebirth-legacy-graphics.cfg"
	defaults.load_preferences()
	expect(defaults.values.two_cascades and defaults.values.contact_shading,"Old shadow preferences retain new contact default")
	expect(defaults.water_quality=="high","Old preferences without a water entry get High water")
	var WaterLook=app.ShadowSettings.WaterLook
	var water_material:ShaderMaterial=app.view.map_layer.get_node("Terrain").water_material
	app.shadow_settings.water_quality="high"
	app.shadow_settings.apply_to(app.view,app.distance)
	expect(water_material.shader==WaterLook.HIGH,"High water uses the transparent water shader")
	for id in WaterLook.TEXTURES: expect(water_material.get_shader_parameter(id)==load(WaterLook.TEXTURES[id]),"High water binds "+id)
	expect(water_material.get_shader_parameter("flow_map")!=null and water_material.get_shader_parameter("shore_mask")!=null,"High water keeps the current field and shore mask")
	expect(app.view.map_layer.get_node("Terrain/RiverSpray").visible and app.view.map_layer.get_node("Terrain/RiverMist").visible,"High water shows spray and mist")
	app.speed=5
	escape()
	expect(app.game_menu.visible and app.speed==0 and app.camera_controller.input_blocked,"Esc opens modal menu and suspends simulation and camera")
	await capture("22-escape-menu")
	app.game_menu.open_settings()
	var menu=app.game_menu
	expect(menu.tabs.current_tab==2,"Settings defaults to Graphics")
	for i in range(4): expect(menu.tabs.get_tab_title(i)==["Gameplay","Audio","Graphics","Controls"][i],"Reference tab name and order")
	for key in menu.choices:
		menu.choices[key][0].button_pressed=true
		expect(menu.pending[key] and not app.shadow_settings.values[key],"Edits are staged for "+key)
	expect(menu.water_picker.selected==WaterLook.QUALITIES.find("high"),"Water quality picker shows the applied High setting")
	menu.water_picker.select(WaterLook.QUALITIES.find("standard"))
	menu.water_picker.item_selected.emit(menu.water_picker.selected)
	expect(menu.pending_water=="standard" and app.shadow_settings.water_quality=="high" and water_material.shader==WaterLook.HIGH,"Water quality edits are staged until Apply")
	await capture("23-shadow-settings")
	escape()
	expect(not menu.settings_panel.visible and menu.menu_panel.visible,"Esc discards settings back to menu")
	for key in app.shadow_settings.values: expect(not app.shadow_settings.values[key],"Discard preserves "+key)
	expect(app.shadow_settings.water_quality=="high","Discard preserves water quality")
	menu.open_settings()
	for key in menu.choices: menu.choices[key][0].button_pressed=true
	menu.water_picker.select(WaterLook.QUALITIES.find("standard"))
	menu.water_picker.item_selected.emit(menu.water_picker.selected)
	menu.apply_button.pressed.emit()
	expect(app.shadow_settings.water_quality=="standard" and app.view.map_layer.get_node("Terrain").water_material.shader==WaterLook.STANDARD,"Apply switches to the original opaque water")
	expect(app.view.map_layer.get_node("Terrain/Ground").material_override.get_shader_parameter("riverbed_detail")==false,"Standard skips the hidden riverbed shading")
	expect(not app.view.map_layer.get_node("Terrain/RiverSpray").visible and not app.view.map_layer.get_node("Terrain/RiverMist").visible,"Standard leaves out spray and mist")
	expect(app.view.environment_settings.ssao_enabled,"Apply enables contact shading")
	# Anti-aliasing and render scale: staged in the menu, applied to the game's viewport.
	var viewport:Viewport=app.get_viewport()
	var forward:=RenderingServer.get_current_rendering_method()!="gl_compatibility"
	expect(viewport.msaa_3d==Viewport.MSAA_2X and is_equal_approx(viewport.scaling_3d_scale,1.0),"Defaults keep MSAA 2x at native resolution")
	menu.open_settings()
	expect(menu.aa_picker.selected==app.shadow_settings.AA_MODES.find("msaa") and menu.scale_picker.selected==0,"Pickers show the applied anti-aliasing and scale")
	menu.aa_picker.select(app.shadow_settings.AA_MODES.find("taa"))
	menu.aa_picker.item_selected.emit(menu.aa_picker.selected)
	menu.apply_button.pressed.emit()
	expect(app.shadow_settings.anti_aliasing=="taa" and viewport.use_taa==forward and (viewport.msaa_3d==Viewport.MSAA_DISABLED)==forward,"TAA replaces MSAA on Forward+")
	menu.open_settings()
	menu.scale_picker.select(2)
	menu.scale_picker.item_selected.emit(2)
	menu.apply_button.pressed.emit()
	expect(is_equal_approx(app.shadow_settings.render_scale,0.67) and is_equal_approx(viewport.scaling_3d_scale,0.67),"Render scale draws the 3D view at 67%")
	expect((viewport.scaling_3d_mode==Viewport.SCALING_3D_MODE_FSR2)==forward and not viewport.use_taa,"FSR 2 upscales and anti-aliases on Forward+")
	menu.open_settings()
	menu.aa_picker.select(app.shadow_settings.AA_MODES.find("msaa"))
	menu.aa_picker.item_selected.emit(menu.aa_picker.selected)
	menu.scale_picker.select(0)
	menu.scale_picker.item_selected.emit(0)
	menu.apply_button.pressed.emit()
	expect(viewport.msaa_3d==Viewport.MSAA_2X and is_equal_approx(viewport.scaling_3d_scale,1.0) and not viewport.use_taa,"Back to MSAA 2x at native resolution")
	app.ui.hide()
	await capture("24-optimized-shadows")
	app.ui.show()
	var terrain=app.view.map_layer.get_node("Terrain")
	expect(terrain.get_node("MeadowTufts").cast_shadow==0 and terrain.get_node("BankPebbles").cast_shadow==0,"Small caster switch affects both geometry groups")
	expect(app.view.sunlight.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS,"Two-cascade switch applies")
	var tree: MeshInstance3D
	for resource in app.simulation._world.resources:
		if resource.good=="wood":
			tree=app.view.resource_nodes[resource.id].get_child(0)
			break
	# Trees cast through a shadow-only "Shade" child (tree_factory.gd), which the proxy replaces.
	expect(tree.cast_shadow==0 and not tree.get_node("Shade").visible and tree.get_node("ShadowProxy").visible and tree.get_node("ShadowProxy").cast_shadow==3,"Detailed tree replaced only in shadow rendering")
	expect(tree.visible,"Detailed visible tree remains")
	app.shadow_settings.update_distance(app.view,14)
	expect(app.view.sunlight.directional_shadow_max_distance==65,"Adaptive range shortens close views")
	app.shadow_settings.update_distance(app.view,270)
	expect(app.view.sunlight.directional_shadow_max_distance>270,"Adaptive range covers distant camera target")
	var saved=app.ShadowSettings.new()
	saved.path=app.shadow_settings.path
	saved.load_preferences()
	for key in saved.values: expect(saved.values[key],"Applied preference persists: "+key)
	expect(saved.water_quality=="standard","Applied water quality persists")
	app.simulation.publish()
	app._sync_snapshot()
	app._create_view()
	expect(app.view.environment_settings.ssao_enabled,"Contact setting survives rebuilding view")
	expect(app.view.sunlight.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS,"Preferences survive rebuilding view / settlement load")
	expect(app.view.map_layer.get_node("Terrain").water_material.shader==WaterLook.STANDARD,"Water quality survives rebuilding view / settlement load")
	menu.open_settings()
	for key in menu.choices: menu.choices[key][1].button_pressed=true
	menu.water_picker.select(WaterLook.QUALITIES.find("high"))
	menu.water_picker.item_selected.emit(menu.water_picker.selected)
	menu.apply_changes()
	var rebuilt_water:ShaderMaterial=app.view.map_layer.get_node("Terrain").water_material
	expect(rebuilt_water.shader==WaterLook.HIGH and rebuilt_water.get_shader_parameter("water_normal")!=null,"Switching back to High rebinds the water textures")
	expect(not app.view.environment_settings.ssao_enabled,"Disable and Apply remove contact shading")
	app.ui.hide()
	await capture("25-original-shadows")
	app.ui.show()
	expect(app.view.sunlight.directional_shadow_mode==DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS and app.view.sunlight.directional_shadow_max_distance==230,"Disabling restores original cascades and range")
	terrain=app.view.map_layer.get_node("Terrain")
	expect(terrain.get_node("MeadowTufts").cast_shadow==1,"Grass casting restored")
	for resource in app.simulation._world.resources:
		if resource.good=="wood":
			tree=app.view.resource_nodes[resource.id].get_child(0)
			break
	expect(tree.get_node("Shade").visible and not tree.get_node("ShadowProxy").visible,"Detailed tree casting restored without double shadows")
	escape()
	expect(not menu.visible and app.speed==5 and not app.camera_controller.input_blocked,"Closing restores previous simulation speed")
	app.speed=0
	app.menu_button.pressed.emit()
	expect(menu.visible,"Hamburger opens same menu")
	escape()
	expect(app.speed==0,"Already-paused game remains paused")
	print("SHADOW_MENU_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
