extends SceneTree
## Same commands at the same simulated times must give exactly the same state.
var checks:=0
var failures:=0
func expect(ok: bool, message: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(message)
func _init() -> void: run.call_deferred()
func fixture() -> WorldState:
	var w:=WorldState.new()
	w.create_map(42) # Give each speed the same hidden supply caches.
	w.place_building("tent",Vector2i(50,50),0)
	w.place_building("storage",Vector2i(43,54),0)
	var kiln:=w.place_building("kiln",Vector2i(55,43),0,true) # scenario placement: the bare fixture holds no brick for the build cost
	expect(kiln!=null,"Timing fixture has a working kiln")
	for good in ["clay","wood","berries","water"]: w.stock[good]=10000.0
	for i in range(2): expect(w.assign(w.settlers[i],"Work",kiln.id),"Kiln worker assigned")
	for i in range(2,14): w.assign(w.settlers[i],"wood")
	return w
func snapshot(w: WorldState) -> Dictionary:
	var people:=[]
	for s in w.settlers:
		people.append({"record":s.to_dict(),"path":s.path,"avoidance":s.avoidance_retry,"working":s.working,"animation_distance":s.animation_distance,"work_animation_time":s.work_animation_time})
	var structures:=[]
	for b in w.buildings: structures.append(b.to_dict())
	return {"rivers":w._rivers.save(),"people":people,"buildings":structures,"stock":w.stock,"resources":w.resources,"ground_goods":w.ground_goods,"research":w.research.extracted,"frontier":w.frontier.to_dict(),"elapsed":w.elapsed,"tick":w.tick_remainder}.duplicate(true)
func run() -> void:
	var baseline:Array[Dictionary]=[]
	for mode in ["1x","2x","5x","jitter","large"]:
		var w:=fixture()
		var submitted:=0.0
		var frame:=0
		var index:=0
		for checkpoint in [0.0,21600.0,43200.0,86400.0]:
			while submitted<checkpoint-0.0000001:
				var speed:=float(mode.trim_suffix("x")) if mode.ends_with("x") else 1.0
				var real_delta:=1.0/60.0
				if mode=="jitter":
					speed=[1.0,5.0,2.0,5.0][frame%4]
					real_delta=[1.0/144.0,1.0/30.0,0.12,1.0/75.0,0.001][frame%5]
				var rate:float=Definitions.GAME_SECONDS_PER_REAL_SECOND
				var seconds:=minf(checkpoint-submitted,real_delta*rate*speed if mode!="large" else 7001.25)
				if mode=="large": w.advance(seconds)
				else: w.advance_real_seconds(seconds/(rate*speed),speed)
				submitted+=seconds
				frame+=1
			var current:=snapshot(w)
			if mode=="1x": baseline.append(current)
			else:
				for key in current: expect(current[key]==baseline[index][key],"%s at hour %.0f: exact %s match"%[mode,checkpoint/3600,key])
			expect(absf(w.pending_seconds)<0.000001,"Checkpoint drains fractional time")
			index+=1
		print("TIMING_MODE_PASS: ",mode," stock wood=",w.stock.wood)
	test_fractional_time()
	print("SIMULATION_TIMING_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
func test_fractional_time() -> void:
	var w:=WorldState.new()
	w.advance(1.25)
	expect(w.elapsed==0 and w.pending_seconds==1.25,"Partial step queues time without mutating the world")
	w.advance_real_seconds(8,0)
	w.advance(-20)
	w.advance(NAN)
	w.advance(INF)
	expect(w.elapsed==0 and w.pending_seconds==1.25,"Pause and invalid deltas preserve pending time")
	var path:="/private/tmp/rebirth-fixed-timing-save.json"
	expect(w.save_to(path)==OK,"Partial time can be saved")
	var loaded:=WorldState.load_from(path)
	expect(loaded.pending_seconds==1.25,"Partial time survives loading")
	w.advance(58.75)
	loaded.advance(58.75)
	expect(w.elapsed==60 and loaded.elapsed==60 and loaded.pending_seconds==0,"Saved remainder completes exactly one step")
	# Legacy saves can start between fixed boundaries. Both subdivisions must finish
	# that partial minute identically without rerunning its beginning-of-minute work.
	for source in [w,loaded]:
		source.elapsed=58.5
		source.tick_remainder=58.5
	w.advance(21.5)
	for i in range(86): loaded.advance(0.25)
	expect(w.elapsed==60 and loaded.elapsed==60 and w.tick_remainder==loaded.tick_remainder and w.pending_seconds==20 and loaded.pending_seconds==20,"Legacy partial minute realigns independent of frame subdivision")
	var legacy:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(path))
	legacy.erase("pending_seconds")
	var file:=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	expect(WorldState.load_from(path).pending_seconds==0,"Old saves default to no pending time")
	legacy.pending_seconds=null
	file=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(legacy))
	file.close()
	expect(WorldState.load_from(path).pending_seconds==0,"Null pending time is safe")
