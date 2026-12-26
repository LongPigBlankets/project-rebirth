extends SceneTree
const Roles=preload("res://scripts/skill_domains.gd")
const Skills=preload("res://scripts/skill_progression.gd")
const Station=preload("res://scripts/substation.gd")
const Construction=preload("res://scripts/construction.gd")
const Defence=preload("res://scripts/defence_panel.gd")
var failures:=0
var checks:=0
func check(ok:bool,what:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(what)

func _init() -> void: run.call_deferred()

func run() -> void:
	check(Definitions.KNOWLEDGE_DOMAINS.size()==23,"All 23 domains registered")
	var w:=WorldState.new()
	w.needs_enabled=false
	var lead:=SettlerData.new()
	var speaker:=SettlerData.new()
	for person in [lead,speaker]:
		person.id=w.next_id
		w.next_id+=1
		person.position=Definitions.tile_center(Vector2i(10,10))
		w.settlers.append(person)
	lead.skills=Roles.recruit(1,0)
	speaker.skills=Roles.recruit(1,1)
	check(lead.skills.get("leadership")==1 and speaker.skills.get("negotiation")==1,"First refugee wave includes both civic roles")
	var roster:={}
	for wave in range(1,5):
		for i in 3: roster.merge(Roles.recruit(wave,i))
	for key in Roles.ALL.slice(14): check(roster.has(key),"Recruit "+key)
	var expected:={"transformer":"electrical_engineering","acid":"chemistry","chips":"electronics","silicon_wafer":"science","vegetables":"agriculture"}
	for id in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		if not r.knowledge_domain.is_empty(): check(r.knowledge_domain in Roles.ALL,"Recognised domain for "+id)
		if expected.get(r.product_family,"?")==r.knowledge_domain:
			check(Skills.recipe_domain(id)==r.knowledge_domain,"Inspector and scheduler agree")
			expected.erase(r.product_family)
	check(expected.is_empty(),"Representative skill assignments "+str(expected))
	check(Skills.recipe_domain("grow_fruit_g2")=="agriculture","Garden skills")
	lead.driving=true
	var speed:=lead.walking_speed()
	lead.skills.logistics=1
	check(is_equal_approx(lead.walking_speed(),speed*1.1),"Logistics boosts vehicle travel")
	lead.driving=false
	var sim:=SimulationSession.new(w)
	var st:Dictionary=w.frontier.station
	check(not sim.submit("appoint_lieutenant",{"settler":lead.id}).ok,"Unclaimed region")
	st.delivered=Station.BILL.duplicate()
	for good in st.lorry.stock.vehicle: st.lorry.stock.vehicle[good]=0
	st.lorry.surveyed=["vehicle"]
	st.repair_started=true
	st.seconds=Station.DURATION
	st.modifiers[Station.claim_label()]={}
	check(not sim.submit("appoint_lieutenant",{"settler":speaker.id}).ok,"Unqualified officer")
	check(sim.submit("appoint_lieutenant",{"settler":lead.id}).ok,"Appoint officer")
	check(sim.snapshot.frontier.station.lieutenant==lead.id,"Officer in snapshot")
	check(is_equal_approx(Station.regional_rate(w,Vector2i(-30,145)),1.05),"Southwest bonus")
	check(Station.regional_rate(w,Vector2i(0,0))==1,"No bonus at home")
	check(Station.restore(st).lieutenant==lead.id,"Restored officer")
	var save:="res://test-results/specialists-save.json"
	DirAccess.make_dir_recursive_absolute("res://test-results")
	check(w.save_to(save)==OK,"Save appointed officer")
	var loaded:=WorldState.load_from(save)
	check(loaded.frontier.station.lieutenant==lead.id and loaded.get_settler(lead.id).skills.leadership==1,"Leadership and appointment persist")
	var app:=preload("res://scripts/main.gd").new()
	app.simulation=sim
	app.inspector=VBoxContainer.new()
	root.add_child(app.inspector)
	var panel:=preload("res://scripts/substation_panel.gd").new()
	app.inspector.add_child(panel)
	panel.build(app)
	check(panel.candidates.item_count==1 and panel.command_box.visible,"Show eligible officer")
	check(sim.submit("appoint_lieutenant",{"settler":-1}).ok and Station.regional_rate(w,Vector2i(-30,145))==1.0,"Relieve officer")
	var other:=SettlerData.new()
	other.id=w.next_id
	w.next_id+=1
	other.position=lead.position+Vector3(4,0,0)
	other.combat.bandit_rank=1
	w.combat.enemies.append(other)
	var talk:={"enemy":other.id,"settler":speaker.id}
	check(not sim.submit("negotiate_bandit",talk).ok,"Unseen attacker")
	other.combat.seen=true
	other.changed_data()
	check(not sim.submit("negotiate_bandit",{"settler":lead.id,"enemy":other.id}).ok,"Insufficient skill")
	speaker.position+=Vector3(40,0,0)
	check(not sim.submit("negotiate_bandit",talk).ok,"Out of range")
	speaker.position=lead.position
	other.combat.bandit_rank=2
	check(not sim.submit("negotiate_bandit",talk).ok,"Higher difficulty")
	other.combat.bandit_rank=1
	other.changed_data()
	sim.publish()
	check(SettlerData.from_dict(other.to_dict()).combat.bandit_rank==1,"Difficulty saved")
	Defence.show_enemy(app,other.id)
	var button:=app.inspector.get_node_or_null("Negotiate") as Button
	check(button!=null and not button.disabled and button.get_meta("speaker")==speaker.id,"Bandit control selects eligible speaker")
	check(sim.submit("negotiate_bandit",talk).ok and w.combat.enemies.is_empty() and other.combat.hp==100,"Peaceful withdrawal")
	check(not sim.submit("negotiate_bandit",talk).ok,"Cannot repeat")
	var travel:=WorldState.new()
	travel.needs_enabled=false
	var driver:=SettlerData.new()
	driver.id=travel.next_id
	travel.next_id+=1
	driver.position=Definitions.tile_center(Vector2i(35,35))
	travel.settlers.append(driver)
	var cart:=travel.Carts.create(travel,Vector2i(35,35),"pickup")
	cart.fuel_metres=500
	check(travel.Carts.assign_driver(travel,cart,driver),"Assign driver")
	travel.advance(Definitions.TICK)
	check(Skills.progress(driver,"logistics")==0,"No credit while parked")
	check(travel.Carts.order(travel,cart,Vector2i(45,35),false),"Order a trip")
	travel.advance(Definitions.TICK)
	check(Skills.progress(driver,"logistics")>0,"Actual driving earns Logistics")
	var build_world:=WorldState.new()
	var b:=build_world.place_building("storage",Vector2i(20,20),0,true)
	b.under_construction=true
	for i in 2:
		var builder:=SettlerData.new()
		builder.id=build_world.next_id
		build_world.next_id+=1
		build_world.settlers.append(builder)
		builder.workplace_id=b.id
		builder.job="Work"
		builder.work_tile=b.work_tiles()[i]
		builder.position=Definitions.tile_center(builder.work_tile)
		if i==0: builder.skills.construction=1
	Construction.tick(build_world,b,60.0)
	check(is_equal_approx(b.construction_progress,66.0) and build_world.practice_jobs.size()==2,"Construction specialist leads two active builders")
	app.inspector.free()
	app.camera_controller.camera.free()
	app.camera_controller.free()
	app.free()
	print("SETTLER_SPECIALISTS_TEST: %d checks, %d failures"%[checks,failures])
	quit(int(failures!=0))
