extends SceneTree
var app
var failures:=0
func expect(ok: bool,label: String) -> void:
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func has_text(node: Node,text: String) -> bool:
	if node is Label and node.text==text: return true
	for child in node.get_children():
		if has_text(child,text): return true
	return false
func capture(name: String) -> void:
	for i in range(6): await process_frame
	RenderingServer.force_draw(false)
	root.get_texture().get_image().save_png("/private/tmp/rebirth-module-"+name+".png")
func run() -> void:
	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.speed=0
	app.set_process(false) # Keep the explicitly staged preview visible during capture.
	var w: WorldState=app.simulation._world
	w.research.cheat_unlock_all=true; w.needs_enabled=false
	var offsets={"process_chamber":Vector2i(0,0),"heat_source":Vector2i(3,-10),"carbon_feeder":Vector2i(10,-6),"rudimentary_ventilation":Vector2i(20,0),"casting_mould":Vector2i(-10,20)}
	var region:=Rect2i(46,98,32,38)
	for r in w.resources:
		if region.has_point(r.cell): r.quantity=0; r.exhausted=true
	for y in range(region.position.y,region.end.y):
		for x in range(region.position.x,region.end.x): w.terrain_heights.erase(Vector2i(x,y))
	w.rebuild_navigation()
	var n: Dictionary={}
	for kind in offsets:
		n[kind]=w.place_building(kind,Vector2i(60,114)+offsets[kind],3 if kind in ["heat_source","carbon_feeder"] else 2 if kind=="rudimentary_ventilation" else 1 if kind in ["casting_mould","cooling"] else 0)
		expect(n[kind]!=null,"Place "+kind)
	w.industry.tick(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app.camera_target=Vector3(140,0,256); app.distance=95; app.tilt=0.85; app._update_camera()
	app._select("building",n.process_chamber.id)
	expect(app.inspector.find_child("WorkerPicker",true,false)!=null,"Staff picker on Process Chamber")
	expect(app.live_details.text.contains("Present operators: 0 / 2 slots · minimum 1"),"Single-worker minimum distinguished from capacity")
	app.view.show_preview("cooling",Vector2i(39,134),0,true)
	var first_count: int=app.view.preview.get_child_count()
	expect(app.view.preview.has_node("MatchedPort_casting") and app.view.preview.has_node("MatchedPeer_casting"),"Both matched endpoints flash green in preview")
	await capture("matched-ports")
	app.view.show_preview("cooling",Vector2i(39,134),1,true)
	expect(not app.view.preview.has_node("MatchedPort_casting"),"Rotated wrong direction does not flash")
	app.view.show_preview("cooling",Vector2i(39,134),0,true)
	expect(app.view.preview.get_child_count()==first_count,"Preview redraws do not accumulate nodes")
	app.view.show_preview("cooling",Vector2i(39,134),0,false)
	expect(not app.view.preview.has_node("MatchedPort_casting"),"Invalid placement does not flash")
	var cooling=w.place_building("cooling",Vector2i(39,134),0)
	expect(cooling!=null,"Place connected Cooling")
	w.industry.tick(w)
	app.simulation.publish(); app._sync_snapshot(); app.view.refresh_buildings()
	app._select("building",n.process_chamber.id)
	expect(app.live_details.text.contains("Carbon") and app.live_details.text.contains("Heat"),"Inspector exposes local utility inputs")
	await capture("blocked-inspector")
	expect(app.inspector.get_global_rect().size.x<600,"Long blocked status does not stretch the inspector across the map")
	var checked_zero:=false
	for b in w.buildings:
		if Definitions.worker_slots(b.kind)==0:
			app._select("building",b.id)
			expect(has_text(app.inspector,"This building doesn't need workers"),"Exact zero-worker inspector feedback")
			checked_zero=true
	expect(checked_zero,"A zero-worker inspector was exercised")
	print("MODULE_FEEDBACK_RENDER: %d failures"%failures)
	app.queue_free(); await process_frame; quit(1 if failures else 0)
