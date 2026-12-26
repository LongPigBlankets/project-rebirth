extends SceneTree
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	return w
func person(w,tile:=Vector2i(30,30)) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(tile); w.settlers.append(s); return s
func enemy(w,position: Vector3) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=position; s.combat.seen=true; w.combat.enemies.append(s); return s
func _init() -> void:
	var w:=world(); var s:=person(w); var e:=enemy(w,s.position+Vector3.RIGHT)
	w.advance(6000)
	expect(w.settlers.is_empty() and w.combat.enemies.is_empty(),"Full simulation: 100 simultaneous unarmed hits kill both combatants")
	# A new world starts at midnight, where Ranged G1-G3 lose 75 % of their damage to darkness; this is the daylight case.
	w=world(); w.elapsed=12*Definitions.SECONDS_PER_HOUR; s=person(w); s.combat.weapon="ranged_weapons"; e=enemy(w,s.position+Vector3(20,0,0))
	w.advance(60)
	expect(e.combat.hp==88 and s.combat.hp==100,"Full simulation: ranged hits twice per minute before enemy closes")
	w=world(); s=person(w); s.combat.weapon="ranged_weapons"; e=enemy(w,s.position+Vector3(20,0,0))
	w.advance(60)
	expect(e.combat.hp==97 and s.combat.hp==100,"Full simulation: the same two hits at midnight, unlit, deal a quarter of the damage")
	expect(w.command_move(s,Vector2i(20,30)),"Explicit retreat accepted")
	var start: Vector3=s.position; w.advance(60)
	expect(s.position.x<start.x and not s.combat.engaged,"Retreat moves instead of being cancelled by auto defence")
	# A save during combat retains the interrupted journey.
	w=world(); s=person(w,Vector2i(50,50)); w.command_move(s,Vector2i(55,50),false); e=enemy(w,s.position+Vector3.RIGHT)
	w.combat.plan(w)
	expect(s.combat.engaged and s.combat.resume_destination.size()==3,"Combat records interrupted path endpoint")
	w.save_to("/private/tmp/rebirth-combat-interruption.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-combat-interruption.json")
	loaded.combat.enemies.clear(); loaded.combat.plan(loaded)
	expect(not loaded.settlers[0].path.is_empty() and Definitions.world_tile(loaded.settlers[0].path[-1])==Vector2i(55,50),"Loading and finishing combat resumes original route")
	var clean:=preload("res://scripts/combat_data.gd").normalize({"hp":null,"resume_destination":["bad",null,{}]})
	expect(clean.hp==100 and clean.resume_destination.is_empty(),"Null HP and malformed destination normalize safely")
	# Saved exclusive visits continue once; explicit orders release the slot.
	w=world(); var b:=w.place_building("latrine",Vector2i(20,20),0, true); s=person(w)
	expect(w.support.visit(w,s,b,"latrine"),"Latrine visit starts")
	s.position=Definitions.tile_center(s.need_target); s.path.clear(); w.support.service(w,s,900)
	w.save_to("/private/tmp/rebirth-combat-latrine.json")
	loaded=WorldState.load_from("/private/tmp/rebirth-combat-latrine.json")
	var restored:=loaded.settlers[0]; var toilet:=loaded.get_building(b.id)
	loaded.support.service(loaded,restored,899)
	expect(toilet.inventory_buffers.get("biowaste",0)==0,"Half-completed saved visit does not finish early")
	loaded.support.service(loaded,restored,1)
	expect(toilet.inventory_buffers.get("biowaste",0)==1 and restored.need_task=="","Saved visit finishes once")
	expect(w.command_move(s,Vector2i(25,25)),"Manual order interrupts toilet visit")
	expect(w.support.available(w,b) and not s.combat.in_latrine,"Interrupted visitor releases reservation and visibility")
	# No doctor means no healing, and a patient in transit cannot teach medicine.
	w=world(); w.stock.medicine=2; b=w.place_building("medical_station",Vector2i(20,20),0, true); s=person(w); s.combat.hp=50
	w.support.visit(w,s,b,"medical"); s.position=Definitions.tile_center(s.need_target); s.path.clear()
	w.support.service(w,s,3600)
	expect(s.combat.hp==50 and s.need_task=="","Unstaffed clinic releases patient without healing")
	var doctor:=person(w,Vector2i(40,40)); w.assign(doctor,"Work",b.id); doctor.position=Definitions.tile_center(doctor.work_tile); doctor.path.clear()
	s.position=Definitions.tile_center(Vector2i(35,35)); w.support.visit(w,s,b,"medical"); w.practice_jobs.clear(); w.support.building_tick(w,b)
	expect(w.practice_jobs.is_empty(),"Doctor receives no practice while patient is travelling")
	# Walls take deterministic attacks and release their blocked tile on destruction.
	w=world(); b=w.place_building("fortification",Vector2i(20,20),0, true); b.hp=1; e=enemy(w,Definitions.tile_center(Vector2i(19,20)))
	w.combat.plan(w); w.combat.step(w,2)
	expect(b.hp==0 and w.walkable(b.tile),"Enemy destroys blocking rampart and navigation opens")
	# All three refugee group sizes and the presence gate.
	w=world(); b=w.place_building("watchtower",Vector2i(45,45),0, true); w.place_building("tent",Vector2i(49,49),0, true)
	s=person(w); w.assign(s,"Work",b.id); s.position=Definitions.tile_center(s.work_tile); s.path.clear()
	for count in [3,4,5]:
		var previous:=w.settlers.size(); w.combat.refuge_seconds=259140; w.combat.watch_tick(w,60)
		expect(w.settlers.size()==previous+count,"Refugee wave size %d"%count)
	# Equipment replacement conserves goods and unequipping returns both slots.
	w=world(); b=w.place_building("armoury",Vector2i(20,20),0, true); s=person(w); s.combat.weapon="melee_weapons"; s.combat.armour_grade=1
	w.Inventory.add(w.stock,"melee_weapons",1,2)
	w.support.request_equipment(w,s,"melee_weapons",2); s.position=Definitions.tile_center(s.need_target); s.path.clear(); w.support.service(w,s,1)
	expect(s.combat.weapon_grade==2 and w.Inventory.quantity(w.stock,"melee_weapons",1,1)==1 and w.Inventory.quantity(w.stock,"melee_weapons",2,2)==0,"Replacing weapon returns old grade and consumes new grade")
	w.support.request_equipment(w,s,"",1); s.position=Definitions.tile_center(s.need_target); s.path.clear(); w.support.service(w,s,1)
	expect(s.combat.weapon=="" and s.combat.armour_grade==0 and w.Inventory.quantity(w.stock,"armour",1,1)==1 and w.Inventory.quantity(w.stock,"melee_weapons",2,2)==1,"Unequip returns both items")
	print("COMBAT_INTEGRATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
