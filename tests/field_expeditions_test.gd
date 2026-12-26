extends SceneTree
const Field=preload("res://scripts/field_expeditions.gd")
const Skills=preload("res://scripts/skill_progression.gd")
const Books=preload("res://scripts/workshop_manuals.gd")
var failures:=0
var checks:=0
func check(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func add(w,point:Vector3) -> SettlerData:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.position=point
	w.settlers.append(s)
	return s

func ranks() -> void:
	var w:=WorldState.new()
	var s:=add(w,Vector3.ZERO)
	for domain in Books.SPECIAL_ROLES:
		check(domain not in Books.SUBJECTS and Books.sites(w,domain).is_empty(),"No "+domain+" manuals")
		Skills.record(w,s,domain,8640000)
		Skills.finish_tick(w)
		Skills.midnight(w)
		check(Skills.progress(s,domain)==0,"No ordinary hours for "+domain)
	w.production_state.manuals={"leadership":{"1":1,"host":-1},"negotiation":{"1":1,"host":-1},"survival":{"1":1,"host":-1}}
	Books.restore(w)
	check(Books.library(w).is_empty(),"Remove old editions")
	for i in range(1,19):
		Skills.negotiation_success(s)
		Skills.midnight(w)
		var rank:=1 if i<2 else 2 if i<4 else 3 if i<8 else 4 if i<16 else 5
		check(Skills.level(s,"negotiation")==rank,"Promotion after %d successes"%i)
		check(Skills.cooperation(s)==[0,30,47.5,65,82.5,100][rank],"Cooperation at L%d"%rank)
		var copy:=SettlerData.from_dict(s.to_dict())
		check(Skills.successes(copy)==Skills.successes(s),"Success count round trip")
	var novice:=add(w,Vector3.ZERO)
	s.skills.survival=1
	s.skills.leadership=2
	Field.teach({s:3600.0,novice:7200.0})
	check(is_equal_approx(Skills.hours(novice,"survival"),8.0/3.0),"Only overlapping movement")
	check(is_equal_approx(Skills.hours(novice,"leadership"),3.0),"L2 teacher")
	check(Skills.hours(s,"survival")==0 and Skills.hours(novice,"negotiation")==0,"No solo or timed negotiation")
	Field.teach({s:59*3600.0,novice:59*3600.0})
	Skills.midnight(w)
	check(novice.skills.survival==1 and novice.skills.leadership==1,"Expedition teaching promotes at midnight")

func witnesses() -> void:
	var w:=WorldState.new()
	var speaker:=add(w,Vector3(20,0,0))
	speaker.skills.negotiation=1
	var companion:=add(w,Vector3(33,0,0))
	var both:=add(w,Vector3(4,0,0))
	var edge:=add(w,Vector3(10,0,0))
	var far:=add(w,Vector3(10.01,0,0))
	var members:=[]
	for s in [speaker,companion,both]:
		s.hold_target=Vector2i(1,1)
		s.hold_seconds=3600
		members.append({"id":s.id,"tile":[1,1]})
	w.frontier.expeditions["1"]={"arrived":false,"members":members,"point":[1,1],"kind":"refugee"}
	var enemy:=SettlerData.new()
	enemy.id=100
	enemy.position=Vector3.ZERO
	enemy.combat.bandit_rank=1
	w.combat.enemies.append(enemy)
	check(not w.combat.negotiate(w,speaker,100).ok and not both.skills.has("negotiation"),"Failed talk has no credit")
	enemy.combat.seen=true
	check(w.combat.negotiate(w,speaker,100).ok,"Talk succeeds")
	check(speaker.skills.negotiation==2 and companion.skills.negotiation==1,"Speaker and distant party member")
	check(both.skills.negotiation==1 and edge.skills.negotiation==1 and far.skills.is_empty(),"Union exactly once at 10 m")
	check(not w.combat.negotiate(w,speaker,100).ok and edge.skills.negotiation==1,"No repeat")

func encounters() -> void:
	var w:=WorldState.new()
	w.create_map(734)
	var s=w.settlers[0]
	s.skills.negotiation=5
	var p=w.settlers[1]
	var building:=w.place_building("workshop",Vector2i(40,40),0,true)
	p.job="Work"
	p.workplace_id=building.id
	p.position=building.world_position()
	s.position=p.position+Vector3.RIGHT*10
	check(not Field.settle(w,p.id).ok,"No spurious strike")
	p.happiness=-5
	check(Field.dispute(w,p)=="strike" and Field.settle(w,p.id).ok,"Unhappy employee at settlement workshop")
	check(not Field.settle(w,p.id).ok and p.skills.negotiation==1,"No duplicate settlement")
	p.job="Idle"
	p.happiness=-5
	p.position=Definitions.tile_center(Field.centre())
	w.frontier.station.lieutenant=p.id
	check(Field.dispute(w,p)=="","No breakaway at an unclaimed region")
	w.frontier.station.modifiers[Field.Station.claim_label()]={}
	check(Field.dispute(w,p)=="breakaway" and not Field.settle(w,p.id).ok,"Needs a nearby negotiator")
	s.position=p.position+Vector3.RIGHT*10
	check(Field.settle(w,p.id).ok and p.skills.negotiation==2,"Internal breakaway agreement")
	for action in ["join","cache","depleted"]:
		var tile:=Field.centre()
		var trip:={"region":1,"point":[tile.x,tile.y],"arrived":true,"members":[]}
		w.frontier.expeditions["1"]=trip
		if action=="join":
			var count:=w.settlers.size()
			check(Field.talk(w,1,"join").ok and w.settlers.size()==count+1,"L5 recruitment")
			check(not Field.talk(w,1,"cache").ok,"One request per refugee")
		elif action=="cache":
			var cache:=Field.hidden_cache(w)
			check(Field.talk(w,1,"cache").ok and cache.discovered and trip.cache_tile==cache.location,"Reveal real cache")
		else:
			for cache in w.caches: cache.discovered=true
			check(not Field.talk(w,1,"cache").ok and not trip.has("outcome"),"No wasted request")
			check(not Field.talk(w,1,"resolve").ok,"No strike or breakaway on an expedition")
	check(p.skills.negotiation==2 and Skills.successes(p)==0,"Refugee requests give no XP")

func travel() -> void:
	var w:=WorldState.new()
	w.create_map(774)
	w.needs_enabled=false
	var mentor=w.settlers[2]
	mentor.skills.leadership=2
	var pupil=w.settlers[0]
	var sim:=SimulationSession.new(w)
	check(not sim.submit("send_expedition",{"ruin":1,"members":[mentor.id]}).ok,"Cannot dispatch to a ruin")
	var args:={"region":1,"members":[mentor.id,pupil.id]}
	check(not sim.submit("send_expedition",{"region":1,"members":[mentor.id,mentor.id]}).ok and mentor.path.is_empty(),"Atomic rejection")
	check(sim.submit("send_expedition",args).ok,"Dispatch to Southwest")
	if not w.frontier.expeditions.has("1"): return
	check(not sim.submit("send_expedition",{"region":1,"members":[pupil.id]}).ok,"Cannot join two parties")
	w.advance(120)
	check(Skills.hours(pupil,"survival")>0 and Skills.hours(pupil,"leadership")>0,"Real travel earns mentor time")
	check(Skills.level(pupil,"negotiation")==0,"No early successes")
	var path:="/private/tmp/rebirth-field-%d.json"%Time.get_ticks_usec()
	check(w.save_to(path)==OK,"Save midway")
	var loaded:=WorldState.load_from(path)
	loaded.needs_enabled=false
	loaded.advance(14400)
	var trip:Dictionary=loaded.frontier.expeditions.get("1",{})
	check(trip.get("arrived",false),"Restored expedition reaches site "+str(trip))
	var student=loaded.get_settler(pupil.id)
	check(Skills.level(student,"negotiation")==1 and Skills.level(loaded.get_settler(mentor.id),"negotiation")==1,"First success to everyone")
	check(not Field.dispatch(loaded,1,args.members).ok,"No repeat")
	check(Books.subject("mechanical")=="Mechanics" and Books.SUBJECTS.size()==20,"Twenty other subjects retain manuals")
	if trip.get("arrived",false):
		check(Field.talk(loaded,1,"join").ok and Skills.level(student,"negotiation")==1,"Expedition and recruitment distinct")
		check(loaded.save_to(path)==OK,"Save outcome")
		var again:=WorldState.load_from(path)
		check(not Field.talk(again,1,"join").ok and Skills.level(again.get_settler(student.id),"negotiation")==1,"No repeat on load")

func panel() -> void:
	var app=load("res://scenes/main.tscn").instantiate()
	root.add_child(app)
	app.speed=0
	app.set_process(false)
	await process_frame
	var w:WorldState=app.simulation._world
	w.needs_enabled=false
	app._select("ruin",6)
	check(not app.inspector.has_node("Expedition"),"No expedition in ruin inspector")
	app._select("substation",0)
	var ui=app.inspector.get_node("Expedition")
	ui.roster.about_to_popup.emit()
	var popup:PopupMenu=ui.roster.get_popup()
	check(popup.item_count==20 and not popup.is_item_disabled(0),"Founders can travel with starting cargo")
	popup.index_pressed.emit(0)
	popup.index_pressed.emit(2)
	check(not ui.send.disabled,"Selected party")
	ui.send.pressed.emit()
	check(ui.cancel.visible and not ui.send.visible,"Party travelling")
	w.advance(14400)
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	check(ui.join.visible and not ui.cache.disabled,"Regional arrival offers refugee talk")
	app._select("settler",1)
	check(app.skills_label.text.contains("Negotiation · L1 · 0/1 successes · 30%"),"Negotiation inspector")
	app._select("substation",0)
	var trip:Dictionary=w.frontier.expeditions["1"]
	w.settlers[0].skills.negotiation=5
	w.settlers[0].changed_data()
	app.simulation.publish()
	app._sync_snapshot()
	app._refresh_live_details()
	ui=app.inspector.get_node("Expedition")
	check(ui.join.visible and not ui.cache.disabled and ui.details.text.contains("100%"),"Refugee choice · "+ui.details.text)
	ui.cache.pressed.emit()
	check(ui.focus.visible and not ui.join.visible,"Cache location available")
	ui.focus.pressed.emit()
	check(app.camera_target==Definitions.tile_center(DataSchema.vector2i_value(trip.cache_tile)),"Camera goes to actual stash")
	app.queue_free()
	for step in 5: await process_frame

func _init() -> void: run.call_deferred()
func run() -> void:
	ranks()
	witnesses()
	encounters()
	travel()
	await panel()
	print("FIELD_EXPEDITIONS_TEST: %d checks, %d failures"%[checks,failures])
	quit(int(failures>0))
