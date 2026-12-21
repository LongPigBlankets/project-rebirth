extends SceneTree
const Skills=preload("res://scripts/skill_progression.gd")
const Saves=preload("res://scripts/save_manager.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func person(world,id: int) -> SettlerData:
	var s:=SettlerData.new(); s.id=id; s.position=Vector3(21+id,0,21); world.settlers.append(s); return s
func practice(world,s,domain: String,hours: float,other=null) -> void:
	Skills.record(world,s,domain,hours*3600)
	if other!=null: Skills.record(world,other,domain,hours*3600)
	Skills.finish_tick(world)
	# Each synthetic block of worked hours ends at the daily award pass.
	Skills.midnight(world)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false
	var s:=person(w,1)
	practice(w,s,"cooking",479)
	expect(Skills.level(s,"cooking")==0,"Solo does not unlock before 480 worked hours")
	practice(w,s,"cooking",1)
	expect(Skills.level(s,"cooking")==1,"Solo unlocks at 480 hours")
	practice(w,s,"cooking",10000)
	expect(Skills.level(s,"cooking")==1,"Practical learning caps at level 1")
	expect(is_equal_approx(Skills.speed(s,"cooking"),s.working_speed*1.1),"Cooking gains ten percent speed")
	expect(is_equal_approx(Skills.speed(s,"mining"),s.working_speed),"Unrelated work does not gain the bonus")
	var peer:=person(w,2)
	practice(w,s,"fishing",359,peer)
	expect(Skills.level(peer,"fishing")==0,"Peers do not unlock early")
	practice(w,s,"fishing",1,peer)
	expect(Skills.level(s,"fishing")==1 and Skills.level(peer,"fishing")==1,"Same-level peers unlock together at 360 hours")
	practice(w,peer,"cooking",179,s)
	expect(Skills.level(peer,"cooking")==0,"Mentoring does not unlock early")
	practice(w,peer,"cooking",1,s)
	expect(Skills.level(peer,"cooking")==1,"More skilled colleague unlocks at 180 hours")
	practice(w,peer,"mining",240)
	s.skills.mining=1
	practice(w,peer,"mining",90,s)
	expect(Skills.level(peer,"mining")==1,"Mixed solo and mentored credit adds proportionally")
	peer.position=Vector3(80,0,80)
	practice(w,s,"digging",1,peer)
	expect(s.skill_practice.digging.solo==1,"Distant workers do not give a peer bonus")
	Skills.record(w,s,"glassmaking",3600); Skills.finish_tick(w)
	expect(s.skill_practice.glassmaking.solo==1,"Idle nearby colleagues cannot mentor")
	expect(not Skills.qualified(peer,Definitions.recipe_for("furnace","cast_hematite")),"Advanced casting requires Metallurgy")
	peer.skills.metallurgy=1
	expect(Skills.qualified(peer,Definitions.recipe_for("furnace","cast_hematite")),"Metallurgist may cast")
	expect(Skills.qualified(s,Definitions.recipe_for("improvised_kitchen","cook_fish")),"Beginner-compatible recipes remain usable")
	var old:=SettlerData.from_dict({"furnace_seconds":7200,"skill_practice":null})
	expect(old.skill_practice.is_empty(),"Null skill data is safe")
	old=SettlerData.from_dict({"furnace_seconds":7200})
	expect(old.skill_practice.metallurgy.solo==2,"Legacy furnace practice migrated")
	var b:=BuildingData.new(); b.id=20; b.kind="workshop"; b.tile=Vector2i(10,10); b.current_recipe="make_bottles"; w.buildings.append(b)
	var high:=BuildingData.new(); high.id=21; high.priority=1; w.buildings.append(high)
	expect(b.priority==3 and w.prioritized_buildings()[0]==high,"Default priority 3; highest runs first")
	var session:=SimulationSession.new(w); session.publish()
	expect(session.submit("edit_building",{"building":20,"field":"priority","value":5}).ok and session.snapshot.get_building(20).priority==5,"Priority command publishes safely")
	expect(BuildingData.from_dict({"priority":null}).priority==3,"Missing priority falls back to 3")
	var manager:=Saves.new(); manager.directory="/private/tmp/rebirth-system-slots-%d"%Time.get_ticks_usec(); manager.legacy_path=manager.directory+"/quick.json"
	var path:=manager.directory+"/test.json"
	s.position=Vector3(81,0,81); s.path=PackedVector3Array([Vector3(85,0,81)]); s.resource_id=-1
	session.publish()
	expect(manager.slots().is_empty(),"Missing save folder is safe")
	expect(manager.save(session,path,"Test settlement")==OK,"Named save succeeds")
	expect(manager.valid(path) and manager.slots()[0].name=="Test settlement","Save metadata appears in browser")
	w.stock.wood=999; session.publish()
	expect(manager.save(session,path,"Updated")==OK and manager.valid(path+".bak"),"Atomic overwrite keeps a valid backup")
	w.stock.wood=1; session.publish()
	expect(manager.load_slot(session,path) and session.snapshot.stock.wood==999,"Load restores saved stock")
	expect(session.snapshot.get_building(20).priority==5,"Priority survives load")
	for domain in s.skill_practice:
		expect(is_equal_approx(Skills.progress(session.snapshot.get_settler(1),domain),Skills.progress(s,domain)),"All practice modes survive load")
	expect(not session.snapshot.get_settler(1).path.is_empty(),"Travel destination survives load")
	var broken:=FileAccess.open(manager.directory+"/bad.json",FileAccess.WRITE); broken.store_string("{broken"); broken.close()
	var before: float=session.snapshot.stock.wood
	expect(not manager.load_slot(session,manager.directory+"/bad.json") and session.snapshot.stock.wood==before,"Corrupt load never replaces live settlement")
	expect(manager.load_slot(session,path+".bak") and session.snapshot.stock.wood!=999,"Last-good backup can be loaded")
	var research=preload("res://scripts/research.gd").new(); research.record("clay",10)
	expect(not research.unlocked("kitchen"),"Milestone alone cannot skip dependencies")
	research.record("wood",20); research.record("coal",10)
	expect(research.unlocked("kitchen"),"Completed chain unlocks Improvised Kitchen")
	research.cheat_unlock_all=true
	for id in research.TOPICS: expect(research.unlocked(id),"Unlock-all bypasses every dependency")
	production_checks()
	print("SETTLEMENT_SYSTEMS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
func production_checks() -> void:
	var w:=WorldState.new(); w.needs_enabled=false
	var low:=w.place_building("workshop",Vector2i(10,10),0,true)
	var high:=w.place_building("workshop",Vector2i(20,10),0,true)
	low.priority=5; high.priority=1
	var people:=[]
	for b in [low,high]:
		w.set_recipe(b,"make_bottles")
		var s:=person(w,b.id+100); s.workplace_id=b.id; s.work_tile=b.work_tiles()[0]; s.position=Definitions.tile_center(s.work_tile); s.job="Work"
		b.progress=28800-60; people.append(s)
	w.stock.glass=3; w.stock.bottles=0
	w._tick()
	expect(high.batches==1 and low.batches==0 and w.stock.bottles==1,"High-priority building wins contested recipe inputs")
	expect(Skills.progress(people[0],"glassmaking")==0,"Blocked production does not train")
	expect(Skills.progress(people[1],"glassmaking")>0,"Successful production trains its recipe skill")
	w.stock.glass=30; high.progress=0; people[1].skills.glassmaking=1
	w._production_tick(high)
	expect(is_equal_approx(high.progress,66),"Level-one glassmaker adds 66 work-seconds per minute")
	people[1].skills.erase("glassmaking"); high.progress=0
	w._production_tick(high)
	expect(is_equal_approx(high.progress,60),"Beginner adds 60 work-seconds per minute")
	var dig:=w.place_building("digsite",Vector2i(66,50),0,true)
	var digger:=person(w,900); digger.workplace_id=dig.id; digger.work_tile=dig.work_tiles()[0]; digger.position=Definitions.tile_center(digger.work_tile); digger.job="Work"; digger.skills.digging=1
	w.frontier.dig_tick(w,dig)
	expect(is_equal_approx(dig.progress,66),"Digging receives its own ten-percent speed bonus")
