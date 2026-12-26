extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func capture(name: String) -> void:
	for i in range(8): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-systems-"+name+".png")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true
	var b:=w.place_building("workshop",Vector2i(54,42),0,true)
	w.place_building("tent",Vector2i(54,49),0,true); w.place_building("campfire",Vector2i(48,54),0,true)
	w.settlers[1].skill_practice.cooking={"solo":40.0,"mentor":10.0}
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app._select("building",b.id)
	expect(app.plates.visible and not app.building_panel.visible,"A building shows its plates, not the panel")
	app.toggle_details()
	expect(app.building_panel.visible and not app.founders_panel.visible,"Its details open the building inspector")
	app.building_panel.priority_button.pressed.emit()
	expect(app.state.get_building(b.id).priority==4,"Priority button commits via command")
	await capture("building")
	app._select("settler",w.settlers[1].id)
	expect(app.plates.mode=="settler" and not app.building_panel.visible and app.founders_panel.visible,"Details stay open and follow the settler")
	expect(app.skills_label.text.contains("credited h"),"Skill panel shows hours towards level 1")
	await capture("settler")
	w.research.cheat_unlock_all=false; w.research.record("wood",20); w.research.record("coal",4); app.simulation.publish(); app._sync_snapshot()
	app._toggle_overlay("research")
	expect(app.research_panel.graph.get_connection_list().size()==w.research.TOPICS.size(),"Every technology is connected into one tree")
	app.research_panel.selected="kitchen"; app.research_panel.refresh()
	await capture("research")
	print("TREE_LAYOUT zoom=",app.research_panel.graph.zoom," scroll=",app.research_panel.graph.scroll_offset," root=",app.research_panel.cards.camp.position)
	for card in app.research_panel.cards.values():
		expect(app.research_panel.graph.get_global_rect().encloses(card.get_global_rect()),"Fit tree contains every card: "+str(card.name))
	app._close_overlays(); app._open_saves("save")
	app.save_manager.directory="/private/tmp/rebirth-ui-save-%d"%Time.get_ticks_usec(); app.save_manager.legacy_path=app.save_manager.directory+"/quick.json"
	app.save_panel.open("save"); app.save_panel.write(app.save_manager.new_path())
	expect(app.save_panel.rows.size()==1,"Save browser creates and lists named slot")
	await capture("saves")
	var saved_wood: float=app.state.stock.wood
	w.stock.wood=777; app.simulation.publish(); app._sync_snapshot()
	app.save_panel.open("load")
	app.save_panel.action.pressed.emit()
	expect(app.save_panel.confirmation.visible,"Loading warns before replacing unsaved progress")
	app.save_panel.confirmation.hide(); app.save_panel.confirmation.confirmed.emit()
	expect(app.state.stock.wood==saved_wood and not app.save_panel.visible and not app.game_menu.visible,"Confirmed UI load restores game and closes modal")
	expect(app.view.state==app.state and not app.building_panel.visible,"Loaded view binds to the replacement snapshot")
	w=app.simulation._world
	app.speed=0; app.ui.hide()
	app.camera_target=Vector3(106,0,101); app.distance=65; app.tilt=0.75; app._update_camera()
	w.elapsed=0; app.simulation.publish(); app._sync_snapshot(); app.view.update_lighting(1)
	expect(app.view.lighting.moon.light_energy>0.4 and not app.view.lighting.moon.shadow_enabled,"Night moonlight is bright without a shadow pass")
	await capture("night")
	app.view.update_lighting(5)
	expect(not app.view.lighting.moon.visible,"Fast simulation keeps stable daylight")
	print("SETTLEMENT_SYSTEMS_RENDER_TEST: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
