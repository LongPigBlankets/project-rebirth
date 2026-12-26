extends SceneTree
const Cheats=preload("res://scripts/cheats.gd")
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	return w
func person(w,tile: Vector2i=Vector2i(30,30)) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(tile); w.settlers.append(s)
	return s
func staff(w,b) -> SettlerData:
	var s:=person(w,Vector2i(35,35)); expect(w.assign(s,"Work",b.id),"Assign "+b.kind)
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile); return s
func enemy(w,p: Vector3) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=p; s.combat.seen=true; w.combat.enemies.append(s); return s
func arrive(s) -> void: s.position=Definitions.tile_center(s.need_target); s.path.clear()
func _init() -> void:
	var w:=world(); var s:=person(w); var e:=enemy(w,s.position+Vector3.RIGHT)
	expect(w.Combat.equipment_grades("melee_weapons")==[1,2,3] and w.Combat.equipment_grades("ranged_weapons")==[1,2,3,4,5],"Armoury offers all weapon grades")
	expect(s.combat.hp==100 and e.combat.hp==100,"Separate 100 combat HP defaults")
	w.combat.plan(w); w.combat.step(w,2)
	expect(s.combat.hp==99 and e.combat.hp==99,"Both unarmed combatants hit simultaneously")
	for i in range(29): w.combat.plan(w); w.combat.step(w,2)
	expect(e.combat.hp==99,"Cooldown prevents early second attack")
	w.combat.plan(w); w.combat.step(w,2); expect(e.combat.hp==98,"One attack per minute")
	s.combat.weapon="melee_weapons"; s.skills.weaponry=1; e.combat.armour_grade=1
	expect(is_equal_approx(w.combat.damage(s,e),5.1),"Weaponry doubles damage then Armour G1 reduces 15%")
	e.combat.armour_grade=2; expect(is_equal_approx(w.combat.damage(s,e),4.2),"Armour G2 reduces 30%")
	s.combat.weapon="ranged_weapons"; s.skills.clear(); e.position=s.position+Vector3(20,0,0)
	expect(w.combat.can_hit(w,s,e) and w.combat.weapon(s).attacks_per_minute==2,"Ranged reach and attack rate")
	e.position=s.position+Vector3(22,0,0); expect(not w.combat.can_hit(w,s,e),"Out of range cannot hit")
	s.combat.hp=0; e.combat.hp=0; w.combat.remove_dead(w)
	expect(w.settlers.is_empty() and w.combat.enemies.is_empty(),"Dead units removed from simulation")
	# Production: all tool grades accepted, exact output grades, cache-only materials.
	for recipe_id in ["melee_from_tools","melee_from_scrap","melee_steel","tan_leather","armour_scrap","armour_steel"]:
		for input_grade in ([1,2,3] if recipe_id=="melee_from_tools" else [1]):
			w=world(); var recipe: Dictionary=Definitions.RECIPES[recipe_id]
			var b:=w.place_building(recipe.building_type,Vector2i(20,20),0, true); s=staff(w,b)
			for token in w.stock: w.stock[token]=0
			for entry in recipe.consumes: w.Inventory.add(w.stock,entry.good,entry.qty,input_grade)
			expect(w.set_recipe(b,recipe_id),"Select new recipe "+recipe_id)
			b.progress=recipe.duration-1; w._production_tick(b)
			for entry in recipe.produces: expect(w.Inventory.quantity(w.stock,entry.good,entry.grade,entry.grade)==entry.qty,"Recipe output "+recipe_id)
	for id in Definitions.RECIPES:
		# These cache goods now also have reviewed sorting, weaving and armoury orders.
		var recipe:Dictionary=Definitions.RECIPES[id]
		for output in recipe.produces:
			if output.good in ["salvaged_plastic","fabric","ranged_weapons"]:
				expect(not recipe.consumes.is_empty() and recipe.production.get("station","") in ["Workshop","Salvage and waste","Waste Treatment Plant","Loom","Armoury refit","Armoury production"],"Cache goods require a supplied production route")
	# Two latrine visitors, 30 minutes, one waste, once/day, local bounded storage.
	w=world(); var latrine:=w.place_building("latrine",Vector2i(20,20),0, true); s=person(w); var other:=person(w,Vector2i(31,30))
	expect(w.support.visit(w,s,latrine,"latrine"),"Reserve latrine")
	var second_visitor:=person(w,Vector2i(32,30))
	expect(w.support.visit(w,second_visitor,latrine,"latrine"),"Second visitor reserves the other stall")
	expect(not w.support.visit(w,other,latrine,"latrine"),"Third visitor cannot reserve a full latrine")
	w.support.finish(w,second_visitor)
	arrive(s); w.support.service(w,s,1799)
	expect(latrine.inventory_buffers.get("biowaste",0)==0 and s.combat.in_latrine,"Visit lasts full thirty minutes")
	w.support.service(w,s,1)
	expect(latrine.inventory_buffers.biowaste==1 and s.need_task=="" and not s.combat.in_latrine,"One completed visit produces one Biowaste and releases settler")
	expect(w.stock.biowaste==0 and int(s.combat.last_latrine_day)==w.day_index(),"Waste stored locally; daily completion recorded")
	w.needs_enabled=true; w.support.auto_visit(w,s); expect(s.need_task=="","No second daily visit")
	latrine.inventory_buffers.biowaste=999
	expect(w.support.visit(w,other,latrine,"latrine"),"999 units leaves one visit capacity")
	arrive(other); w.support.service(w,other,1800)
	expect(latrine.inventory_buffers.biowaste==1000,"Capacity reaches exactly 1000")
	w.elapsed=86400; w.support.auto_visit(w,s); expect(s.need_task=="","Full latrine cannot accept daily task")
	# Healing and assistants, independent of wellbeing; zero staff never heals.
	w=world(); var clinic:=w.place_building("medical_station",Vector2i(20,20),0, true); var medic:=staff(w,clinic)
	w.stock.medicine=1; s=person(w); s.combat.hp=10
	expect(w.support.visit(w,s,clinic,"medical"),"Patient visits clinic")
	arrive(s); w.support.service(w,s,3600); expect(s.combat.hp==20 and s.health==6,"Unskilled worker heals ten HP/hour, wellbeing unchanged")
	medic.skills.medical=1; w.support.service(w,s,3600); expect(s.combat.hp==50,"Medical background heals thirty HP/hour")
	var assistant:=staff(w,clinic); assistant.skills.medical=1
	w.support.service(w,s,3600); expect(s.combat.hp==80,"A second medic heals no faster")
	w.support.service(w,s,3600); expect(w.Combat.equipment_grades("melee_weapons")==[1,2,3] and w.Combat.equipment_grades("ranged_weapons")==[1,2,3,4,5],"Armoury offers all weapon grades")
	expect(s.combat.hp==100 and s.need_task=="","Healing caps and returns to prior job")
	var extra:=person(w,Vector2i(36,35)); expect(not w.assign(extra,"Work",clinic.id),"Clinic caps at two workers")
	# Equipment is physically collected at Armoury and survives saves.
	var armoury:=w.place_building("armoury",Vector2i(40,40),0, true)
	w.stock.melee_weapons=1; w.stock.armour=1
	expect(w.support.request_equipment(w,s,"melee_weapons",1),"Queue equipment trip")
	expect(w.stock.melee_weapons==1 and s.combat.weapon=="","No teleporting equipment before arrival")
	arrive(s); w.support.service(w,s,1)
	expect(w.stock.melee_weapons==0 and s.combat.weapon=="melee_weapons","Collect weapon once")
	expect(w.support.request_equipment(w,s,"armour",1),"Queue armour trip")
	arrive(s); w.support.service(w,s,1)
	expect(w.stock.armour==0 and s.combat.armour_grade==1,"Collect armour once")
	e=enemy(w,Vector3(101,0,101)); e.combat.hp=42; s.combat.hp=67
	w.save_to("/private/tmp/rebirth-combat-support.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-combat-support.json")
	expect(loaded.combat.enemies.size()==1 and loaded.combat.enemies[0].combat.hp==42,"Attacker HP persists")
	var restored: SettlerData=null
	for p in loaded.settlers:
		if p.id==s.id: restored=p
	expect(restored.combat.hp==67 and restored.combat.weapon=="melee_weapons" and restored.combat.armour_grade==1,"Equipment and fighting HP persist")
	# Watchtower requires presence, reveals caches and produces staffed-time arrivals.
	w=world(); var tower:=w.place_building("watchtower",Vector2i(45,45),0, true); w.place_building("tent",Vector2i(49,49),0, true)
	s=person(w,Vector2i(49,45)); e=enemy(w,Vector3(200,0,100)); e.combat.seen=false
	w.caches.append(DataSchema.normalize("cache",{"id":"test_cache","location":[70,60],"contents":[{"good":"fabric","qty":2}],"discovered":false}))
	w.combat.discover(w); expect(not e.combat.seen and not w.caches[0].discovered,"Unstaffed tower reveals nothing")
	medic=staff(w,tower); w.combat.discover(w)
	expect(e.combat.seen and w.combat.alert_revision==1 and w.caches[0].discovered,"Staffed tower spots attacker and reveals cache within 200m")
	w.combat.discover(w); expect(w.combat.alert_revision==1 and w.ground_goods[0].quantity==2,"No duplicate warnings or cache contents")
	w.combat.refuge_seconds=259200-60; var count:=w.settlers.size(); w.combat.watch_tick(w,60)
	expect(w.settlers.size()==count+3,"First staffed interval attracts group of three")
	expect(w.settlers[count].skills.get("leadership")==1 and w.settlers[count+1].skills.get("negotiation")==1,"First arrivals can lead and negotiate")
	medic.need_task="sleep"; var seconds: float=w.combat.refuge_seconds; w.combat.watch_tick(w,60)
	expect(w.combat.refuge_seconds==seconds,"Sleeping operator does not attract refugees")
	# Trap is traversable and one-shot; barriers connect side-by-side.
	w=world(); var trap:=w.place_building("trap",Vector2i(30,30),0, true)
	expect(w.walkable(trap.tile),"Trap does not block passage")
	e=enemy(w,Definitions.tile_center(trap.tile)); w.combat.step(w,2); w.combat.step(w,2)
	expect(e.combat.hp==90 and trap.stats.sprung,"Trap applies damage only once until rearmed")
	var wall:=w.place_building("fortification",Vector2i(20,20),0, true)
	expect(w.place_building("fortification",Vector2i(21,20),0, true)!=null,"Ramparts can form a contiguous wall")
	expect(not w.walkable(wall.tile),"Rampart obstructs traversal")
	var rampart := w.place_building("fortification", Vector2i(22,20), 0, true)
	var stockade := w.place_building("fortification_g2", Vector2i(23,20), 1, true)
	expect(rampart != null and stockade != null, "Both fortifications join other barriers")
	if stockade != null:
		expect(stockade.entry_tiles().is_empty() and stockade.footprint() == Vector2i(2,3), "Rotated stockade has its full barrier footprint")
		expect(not w.walkable(Vector2i(24,22)), "The far corner of the stockade blocks traversal")
		var saved := BuildingData.from_dict(stockade.to_dict())
		expect(saved.kind == stockade.kind and saved.footprint() == stockade.footprint(), "Stockade grade and orientation survive a save")
	# Cheats reject malformed counts atomically, and can spawn actual attackers.
	var count_before:=w.combat.enemies.size()
	for command in ["spawn enemies -1","spawn enemies 0","spawn enemies 101","spawn enemies nope","spawn enemies 1.5"]:
		expect(Cheats.execute(w,command).begins_with("Error:"),"Reject "+command)
	expect(w.combat.enemies.size()==count_before,"Invalid enemy commands do not mutate")
	expect(Cheats.execute(w,"spawn enemies 10").begins_with("Spawned 10"),"Spawn ten unarmed enemies")
	expect(w.combat.enemies.size()==count_before+10,"Correct enemy population")
	w=world(); w.create_map()
	expect(w.settlers[3].skills.medical==1,"Fourth founder has Medical")
	expect(w.caches.any(func(c): return c.id=="defence_supply_cache"),"New game has ranged/salvaged_plastic/fabric cache")
	print("COMBAT_SUPPORT_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
