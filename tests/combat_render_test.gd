extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0; app.set_process(false); app.set_physics_process(false)
	var w: WorldState=app.simulation._world; w.needs_enabled=false; w.research.cheat_unlock_all=true
	var labels:Array=app.find_children("*","Button",true,false).map(func(b): return b.text)
	expect("1×" in labels and "2×" in labels and "5×" in labels,"1x, 2x and 5x speed buttons exist")
	expect(not ("0.5×" in labels or "10×" in labels or "0.5x" in labels or "10.0×" in labels),"Old 0.5x and 10x speed buttons are gone")
	var groups: Dictionary=preload("res://scripts/build_catalog.gd").grouped_buildings()
	expect(groups.defence==["trap","palisade","fortification","watchtower","armoury"],"Five Defence buildings grouped correctly")
	expect("medical_station" in groups.amenities and "latrine" in groups.amenities,"Medical and sanitation in Amenities")
	var region:=Rect2i(65,20,30,20)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(20,40):
		for x in range(65,95): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var buildings: Dictionary={}
	var kinds=["watchtower","armoury","medical_station","latrine","trap","palisade","fortification"]
	for i in range(kinds.size()):
		var tile:=Vector2i(67+(i%4)*7,23+(i/4)*8)
		buildings[kinds[i]]=w.place_building(kinds[i],tile,0)
		expect(buildings[kinds[i]]!=null,"Place "+kinds[i])
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app._select("building",buildings.latrine.id)
	expect(app.inspector.get_node_or_null("ServiceDetails")!=null,"Latrine local capacity shown")
	var s: SettlerData=w.settlers[0]
	w.stock.blunt_weapons=1; w.stock.armour=1; s.combat.hp=65
	app.simulation.publish(); app._sync_snapshot(); app._select("settler",s.id)
	expect(app.inspector.has_node("CombatDetails") and app.inspector.has_node("CombatEquipment"),"Combat HP and equipment controls in settler inspector")
	expect(app.inspector.get_node("CombatDetails").text.contains("65.0 / 100"),"Combat HP distinct from health")
	var e:=SettlerData.new(); e.id=w.next_id; w.next_id+=1; e.display_name="Test attacker"; e.position=s.position+Vector3(4,0,0); w.combat.enemies.append(e)
	app.speed=5; w.combat.discover(w); app.simulation.publish(); app._sync_snapshot()
	expect(app.speed==1.0 and app.previous_speed==1.0,"Spotting switches fast-forward to 1x, the slowest level")
	app.speed=0; app.view.update_people()
	expect(app.view.defence_view.enemy_nodes.has(e.id),"Spotted enemy has selectable rendered actor")
	app._select("enemy",e.id); expect(app.live_details.text.contains("100.0"),"Enemy HP inspector")
	e.combat.hp=0; var dead_id:=s.id; s.combat.hp=0; w.combat.remove_dead(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.update_people(); app._refresh_summary(); app._refresh_live_details()
	expect(not app.view.people_nodes.has(dead_id) and not app.view.defence_view.enemy_nodes.has(e.id),"Dead settlers and enemies disappear visually")
	expect(not app.roster.buttons.has(dead_id),"Dead settler removed from roster")
	app._select("building",buildings.watchtower.id)
	app.camera_target=Vector3(150,0,61); app.distance=65; app._update_camera(); app.view.update_lighting(1)
	for i in range(6): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-defence-buildings.png")
	print("COMBAT_RENDER_TEST: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
