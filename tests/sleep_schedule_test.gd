extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)
func _init() -> void:
	var w:=WorldState.new()
	var tent:=w.place_building("tent",Vector2i(20,20),0,true)
	var s:=SettlerData.new()
	s.id=1
	s.position=Definitions.tile_center(tent.entrance_tile())
	s.job="wood"
	s.food_seconds=1000000
	s.water_seconds=1000000
	w.settlers.append(s)
	w.elapsed=21*3600+59*60
	w.Needs.begin(w,s)
	expect(s.need_task.is_empty(),"No routine sleep before 22:00")
	w.elapsed=22*3600
	w.Needs.begin(w,s)
	expect(s.need_task=="sleep" and s.scheduled_wake_at==30*3600,"22:00 starts sleep with next-day 06:00 wake deadline")
	s.path.clear()
	w.Needs.service(w,s)
	expect(s.inside_building==tent.id,"Night sleepers enter tent")
	w.Needs.advance(w,s,7*3600+59*60)
	w.elapsed=30*3600-60
	w.Needs.service(w,s)
	expect(s.inside_building==tent.id,"Still asleep at 05:59")
	w.save_to("/private/tmp/rebirth-sleep-schedule-save.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-sleep-schedule-save.json")
	expect(loaded.settlers[0].scheduled_wake_at==30*3600,"Wake deadline persists across save/load")
	w.Needs.advance(w,s,60)
	w.elapsed=30*3600
	w.Needs.service(w,s)
	expect(s.inside_building<0 and s.job=="wood" and s.sleep_seconds==86400,"06:00 wakes and restores previous job")
	w.Needs.begin(w,s)
	expect(s.need_task.is_empty(),"No second night sleep after 06:00")
	w.elapsed=12*3600
	s.sleep_seconds=86400*0.20
	w.Needs.begin(w,s)
	expect(s.need_task.is_empty(),"Exactly 20 percent does not trigger early sleep")
	s.sleep_seconds-=1
	w.Needs.begin(w,s)
	expect(s.need_task.is_empty(),"A poor night does not send anyone back to bed")
	s.slept_at=-86400
	s.hold_seconds=21600
	w.Needs.begin(w,s)
	expect(s.need_task=="sleep" and s.hold_seconds==0 and s.scheduled_wake_at<0,"Below 20 percent overrides move hold and starts recovery sleep")
	s.position=Definitions.tile_center(s.need_target)
	s.path.clear()
	w.Needs.service(w,s)
	w.Needs.advance(w,s,8*3600)
	w.elapsed+=8*3600
	s.tent_novelty=1
	w.Needs.service(w,s)
	expect(s.inside_building<0 and s.sleep_seconds==86400,"Recovery sleep lasts eight hours outside the night schedule")
	# A late arrival gets only the actual sleep until 06:00, not eight free hours.
	w.elapsed=5*3600
	s.sleep_seconds=0.25*86400
	s.tent_novelty=0 # Used to the tent: an hour there is worth 0.392.
	s.food_seconds=1000000
	s.water_seconds=1000000
	s.position=Definitions.tile_center(tent.entrance_tile())
	w.Needs.begin(w,s)
	s.path.clear()
	w.Needs.service(w,s)
	w.Needs.advance(w,s,3600)
	w.elapsed=6*3600
	w.Needs.service(w,s)
	expect(s.inside_building<0 and is_equal_approx(s.sleep_seconds,(0.25+0.125*0.392)*86400),"Late night arrival recovers only the time actually slept")
	var empty:=SettlerData.from_dict({"scheduled_wake_at":null})
	expect(empty.scheduled_wake_at==-1,"Legacy/null wake deadline keeps recovery sleep safe")
	w=WorldState.new()
	w.create_map()
	w.elapsed=22*3600
	s=w.settlers[0]
	w.Needs.begin(w,s)
	expect(s.need_task.is_empty(),"No tent does not trap healthy settlers in an overnight supplies queue")
	# Exercise the actual clock, movement and shared entrance for a whole camp.
	w=WorldState.new()
	# The current six-bed tents need four completed shelters for twenty sleepers.
	var shelters: Array[int]=[]
	for x in [0,8,16,24]:
		shelters.append(w.place_building("tent",Vector2i(x,10),0,true).id)
	w.elapsed=22*3600
	for i in range(20):
		var sleeper:=SettlerData.new()
		sleeper.id=i+1
		sleeper.position=Definitions.tile_center(Vector2i(2+8*(i/6)+i%3,16+(i%6)/3))
		sleeper.food_seconds=1000000
		sleeper.water_seconds=1000000
		w.settlers.append(sleeper)
	w.advance(1800)
	for sleeper in w.settlers:
		expect(sleeper.inside_building in shelters,"All twenty routine sleepers enter without blocking")
	w.advance(7*3600+29*60)
	for sleeper in w.settlers:
		expect(sleeper.inside_building in shelters,"Whole camp stays asleep until 06:00")
	w.advance(11*60)
	for sleeper in w.settlers:
		expect(sleeper.inside_building<0 and sleeper.need_task.is_empty(),"Whole camp exits after 06:00 without restarting sleep")
	print("SLEEP_SCHEDULE_TESTS: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
