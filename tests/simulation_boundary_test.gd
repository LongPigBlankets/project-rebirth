extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	var world:=WorldState.new()
	world.needs_enabled=false
	# Provision this empty fixture for the workshop construction command.
	var cost:=world.Construction.cost("workshop")
	for good in cost: world.stock[good]=float(cost[good])
	var s:=SettlerData.new()
	s.id=1
	s.position=Vector3(21,0,21)
	world.settlers.append(s)
	world.next_id=2
	var session:=SimulationSession.new(world)
	session.publish()
	var old:=session.snapshot
	expect(old.stock.is_read_only() and old.settlers.is_read_only(),"Snapshot containers are immutable")
	expect(old.settlers[0].skills.is_read_only() and old.settlers[0].health_components.is_read_only(),"Nested settler fields are immutable")
	expect(not old.has_method("advance") and not old.has_method("assign"),"Read model has no simulation mutation API")
	old.settlers[0].display_name="forbidden"
	expect(old.settlers[0].display_name==s.display_name,"Snapshot scalar fields cannot be edited")
	old.elapsed=1234
	expect(old.elapsed==0 and world.elapsed==0,"Snapshot clock cannot be edited")
	expect(session.submit("edit_settler",{"settler":1,"field":"display_name","value":"Ada"}).ok,"Edit command accepted")
	expect(s.display_name=="Ada" and old.settlers[0].display_name!="Ada","Old snapshot stays unchanged after command")
	expect(session.snapshot.settlers[0].display_name=="Ada","New snapshot reflects command")
	expect(not session.submit("edit_settler",{"settler":1,"field":"skills","value":{"mechanical":99}}).ok,"Unallowlisted property rejected")
	expect(not session.submit("move",{"settler":999,"tile":Vector2i(12,10)}).ok,"Stale entity ID safely rejected")
	expect(not session.submit("move",{"settler":s,"tile":Vector2i(12,10)}).ok,"Live object cannot cross command boundary")
	expect(session.submit("move",{"settler":1,"tile":Vector2i(12,10)}).ok,"ID-based move command succeeds")
	session.advance_real_seconds(0.1,1)
	expect(session.snapshot.settlers[0].position!=old.settlers[0].position,"Movement publishes a new position")
	expect(old.settlers[0].position==Vector3(21,0,21),"Previous published position never changes")
	var build:=session.submit("place_building",{"kind":"workshop","tile":Vector2i(20,20)})
	expect(build.ok,"Construction command succeeds")
	var b:=world.get_building(build.id)
	var snap_b=session.snapshot.get_building(b.id)
	expect(snap_b.stats.is_read_only() and snap_b.inventory_buffers.is_read_only(),"Building buffers/stats are frozen")
	expect(session.submit("recipe",{"building":b.id,"recipe":"make_bottles"}).ok,"Recipe command succeeds")
	expect(session.submit("edit_building",{"building":b.id,"field":"condition","value":-99}).ok and b.condition==0,"Building edit is clamped in simulation")
	expect(snap_b.condition==1,"Old building snapshot unchanged")
	expect(session.submit("focus_dig",{"plot":37}).ok and world.frontier.focused_plot==37,"Dig focus goes through command handler")
	expect(not session.submit("focus_dig",{"plot":101}).ok,"Invalid focus rejected")
	var prior_research=session.snapshot.research
	expect(session.submit("cheat",{"command":"unlock all"}).ok,"Cheat goes through command handler")
	expect(not prior_research.cheat_unlock_all and session.snapshot.research.cheat_unlock_all,"Research snapshots stay immutable")
	expect(session.save_to("/private/tmp/rebirth-boundary-save.json")==OK,"Session saves the authoritative state")
	expect(session.load_from("/private/tmp/rebirth-boundary-save.json"),"Session replaces authoritative state on load")
	expect(session.snapshot.get_settler(1).display_name=="Ada","Loaded snapshot retains edits")
	expect(session.submit("edit_settler",{"settler":1,"field":"display_name","value":"Reloaded"}).ok,"Commands resolve IDs after world replacement")
	expect(s.display_name=="Ada" and session.snapshot.get_settler(1).display_name=="Reloaded","Commands never mutate stale pre-load entity references")
	# Pathfinding snapshots must not alias mutable navigation, including later builds.
	expect(old.walkable(Vector2i(20,20)) and not session.snapshot.walkable(Vector2i(20,20)),"Navigation snapshots retain their own occupancy")
	var runs:Array[SimulationSession]=[]
	for i in range(2):
		var model:=WorldState.new()
		model.needs_enabled=false
		var walker:=SettlerData.new()
		walker.id=1
		walker.position=Vector3(21,0,21)
		model.settlers.append(walker)
		var run:=SimulationSession.new(model)
		run.submit("move",{"settler":1,"tile":Vector2i(40,10)})
		runs.append(run)
	# Both runs cover the same 1,200 game seconds: 120 frames at 1x (a fixed step lands on every other frame, so sixty publishes) versus one call at 5x.
	for i in range(120): runs[0].advance_real_seconds(1.0/60.0,1)
	runs[1].advance_real_seconds(0.4,5)
	expect(runs[0].snapshot.settlers[0].position==runs[1].snapshot.settlers[0].position,"Publishing sixty snapshots versus one preserves movement")
	expect(runs[0].snapshot.stock==runs[1].snapshot.stock and runs[0].snapshot.elapsed==runs[1].snapshot.elapsed,"Presentation publication frequency cannot change economy or clock")
	for path in ["main","frontier_panel","world_view","frontier_view"]:
		expect(not FileAccess.get_file_as_string("res://scripts/"+path+".gd").contains("simulation._world"),"Presentation never accesses private simulation owner: "+path)
	print("SIMULATION_BOUNDARY_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
