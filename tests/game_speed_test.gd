extends SceneTree
## Game speed: 1x is the default (six real seconds per game hour), the levels are 1x, 2x and 5x, and 5x is the cap.
## Needs no placed buildings, so it keeps covering the speed rules when other fixtures go stale.
var app
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void: run.call_deferred()
func run() -> void:
	expect(Definitions.SPEED_LEVELS==[1.0,2.0,5.0] and Definitions.DEFAULT_SPEED==1.0 and Definitions.MAX_SPEED==5.0,"Levels are 1x, 2x and 5x; 1x is the default and 5x the cap")
	expect(Definitions.DEFAULT_SPEED in Definitions.SPEED_LEVELS and Definitions.MAX_SPEED==Definitions.SPEED_LEVELS[-1],"Default and cap are both selectable levels")
	var clock:=WorldState.new()
	clock.advance_real_seconds(6,1)
	expect(is_equal_approx(clock.elapsed,Definitions.SECONDS_PER_HOUR),"1x is one game hour per six real seconds")
	clock=WorldState.new(); clock.advance_real_seconds(3,2)
	expect(is_equal_approx(clock.elapsed,Definitions.SECONDS_PER_HOUR),"2x is one game hour per three real seconds")
	clock=WorldState.new(); clock.advance_real_seconds(1.2,5)
	expect(is_equal_approx(clock.elapsed,Definitions.SECONDS_PER_HOUR),"5x is one game hour per 1.2 real seconds")
	clock=WorldState.new(); clock.advance_real_seconds(1.2,10)
	expect(is_equal_approx(clock.elapsed,Definitions.SECONDS_PER_HOUR),"A requested 10x is clamped to the 5x cap")

	app=load("res://scenes/main.tscn").instantiate(); root.add_child(app); app.set_process(false); app.set_physics_process(false)
	expect(app.speed==1.0 and app.previous_speed==1.0,"The game starts at 1x")
	var buttons:Dictionary={}
	for b in app.find_children("*","Button",true,false):
		if b.text.length()>1 and b.text.ends_with("×") and b.text.trim_suffix("×").is_valid_float(): buttons[b.text]=b
	expect(buttons.keys()==["1×","2×","5×"],"Speed buttons are exactly 1x, 2x and 5x, in that order: %s"%[buttons.keys()])
	for label in ["2×","5×","1×"]:
		if not buttons.has(label): continue
		buttons[label].pressed.emit()
		expect(app.speed==float(label.trim_suffix("×")) and app.previous_speed==app.speed,label+" button selects that speed")
	app.speed=5; app._refresh_summary()
	expect(app.clock_label.tooltip_text.ends_with("5× speed"),"Clock shows the speed as a whole number: "+app.clock_label.tooltip_text)
	app.speed=0; app._refresh_summary()
	expect(app.clock_label.tooltip_text.ends_with("PAUSED"),"Clock shows PAUSED at speed 0")

	# Day and night are drawn at 1x and 2x; 5x holds steady noon light; pause keeps whatever was showing.
	var w: WorldState=app.simulation._world
	w.elapsed=0; app.simulation.publish(); app._sync_snapshot()
	app.view.update_lighting(1)
	expect(app.view.daylight==0.0 and app.view.lighting.moon.visible,"1x shows night at midnight")
	app.view.update_lighting(2)
	expect(app.view.daylight==0.0 and app.view.lighting.moon.visible,"2x shows night at midnight")
	app.view.update_lighting(5)
	expect(app.view.daylight==1.0 and not app.view.lighting.moon.visible,"5x holds steady noon light")
	app.view.update_lighting(0)
	expect(app.view.daylight==1.0,"Pause preserves the lighting")
	app.view.update_lighting(1)
	expect(app.view.daylight==0.0,"Returning to 1x shows the real hour again")

	# The paused view needs poses only. Selecting or editing one person must
	# still show exact details immediately without changing the old snapshot.
	app.view.update_people(0.0,0.0)
	app._refresh_summary()
	var paused:WorldSnapshot=app.state
	expect(paused._settlers.is_empty(),"Drawing, roster and HUD leave the full detail list lazy")
	var chosen:=w.settlers[0].id
	app._select("settler",chosen)
	var original:String=app._selected_settler().display_name
	app._edit_settler(chosen,"display_name","Paused edit")
	expect(app._selected_settler().display_name=="Paused edit" and paused.get_settler(chosen).display_name==original,"Paused selection and edit retain the preceding details")
	expect(app.state.get_pose(chosen).display_name=="Paused edit" and app.state.elapsed==paused.elapsed,"Roster sees paused command without a simulation step")
	app._select("settler",w.settlers[1].id)
	expect(app._selected_settler().id==w.settlers[1].id,"Paused selection changes by ID")

	# An enemy sighting drops fast-forward to the slowest level; a paused game stays paused and resumes there.
	var s: SettlerData=w.settlers[0]
	var e:=SettlerData.new(); e.id=w.next_id; w.next_id+=1; e.display_name="Test attacker"; e.position=s.position+Vector3(4,0,0); w.combat.enemies.append(e)
	app.speed=5; app.previous_speed=5
	w.combat.discover(w); app.simulation.publish(); app._sync_snapshot()
	expect(app.speed==1.0 and app.previous_speed==1.0,"Spotting an enemy at 5x drops to 1x")
	app.speed=0; app.previous_speed=5
	w.combat.alert_revision+=1; app.simulation.publish(); app._sync_snapshot()
	expect(app.speed==0.0 and app.previous_speed==1.0,"A paused game stays paused and resumes at 1x after a sighting")
	print("GAME_SPEED_TEST: %d checks, %d failures"%[checks,failures])
	app.queue_free(); await process_frame; quit(1 if failures else 0)
