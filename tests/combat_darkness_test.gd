extends SceneTree
## Ranged weapons G1-G4 lose 75 % of their damage against a target in the dark: between 19:00 and 05:00
## with no lit building (campfire, kiln, furnace, oven) within 10 m of the target. G5 fights at full
## damage, melee is unaffected, and the rule reads data/catalog/combat.json "darkness".
var failures:=0
var checks:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func at_hour(w,hour: float) -> void:
	w.elapsed=hour*Definitions.SECONDS_PER_HOUR
## A finished building without the placement rules, which need funds the test world does not have.
func lit(w,kind: String,tile: Vector2i) -> BuildingData:
	var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1
	b.kind=kind; b.under_construction=false; b.tile=tile
	b.hp=DataSchema.normalize("building_type",Definitions.BUILDING_TYPES[kind]).max_hp
	w.buildings.append(b)
	return b
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(30,30)); w.settlers.append(s)
	var e:=SettlerData.new(); e.id=w.next_id; w.next_id+=1; e.position=s.position+Vector3(12,0,0); e.combat.seen=true; w.combat.enemies.append(e)
	s.combat.weapon="ranged_weapons"; s.combat.weapon_grade=1
	var full:float=w.combat.damage(s,e)
	expect(is_equal_approx(full,6.0),"Ranged base damage is 6")
	for hour in [12.0,5.0,18.9]:
		at_hour(w,hour); expect(is_equal_approx(w.combat.darkness_factor(w,s,e),1.0),"No malus at %.1f h"%hour)
	for hour in [19.0,23.5,0.0,4.9]:
		at_hour(w,hour)
		expect(w.combat.in_the_dark(w,e),"Target is in the dark at %.1f h"%hour)
		for grade in [1,2,3,4]:
			s.combat.weapon_grade=grade
			expect(is_equal_approx(w.combat.darkness_factor(w,s,e),0.25),"Ranged G%d keeps a quarter of its damage at %.1f h"%[grade,hour])
		s.combat.weapon_grade=5
		expect(is_equal_approx(w.combat.darkness_factor(w,s,e),1.0),"Ranged G5 has no malus at %.1f h"%hour)
	# The malus reaches the hit itself.
	at_hour(w,23.0); s.combat.weapon_grade=2; s.combat.engaged=true; s.combat.target=e.id; e.combat.hp=100
	w.combat.step(w,0.1)
	expect(is_equal_approx(float(e.combat.hp),100.0-full*0.25),"A night hit from Ranged G2 deals a quarter damage (hp %.2f)"%float(e.combat.hp))
	s.combat.cooldown=0; s.combat.weapon_grade=5; e.combat.hp=100
	w.combat.step(w,0.1)
	expect(is_equal_approx(float(e.combat.hp),100.0-full),"A night hit from Ranged G5 deals full damage")
	# Melee does not care.
	s.combat.weapon="melee_weapons"; s.combat.weapon_grade=1
	expect(is_equal_approx(w.combat.darkness_factor(w,s,e),1.0),"Melee has no darkness malus")
	# Light within 10 m of the target lifts the malus; 12 m away does not, and neither does an unfinished fire.
	s.combat.weapon="ranged_weapons"; s.combat.weapon_grade=1
	var target_tile:=Definitions.world_tile(e.position)
	var far_fire:=lit(w,"campfire",target_tile+Vector2i(7,0))
	expect(far_fire.world_position().distance_to(e.position)>10.0 and is_equal_approx(w.combat.darkness_factor(w,s,e),0.25),"A fire more than 10 m from the target does not light it")
	var near_fire:=lit(w,"campfire",target_tile+Vector2i(2,0))
	expect(near_fire.world_position().distance_to(e.position)<=10.0 and is_equal_approx(w.combat.darkness_factor(w,s,e),1.0),"A fire within 10 m of the target lifts the malus")
	near_fire.under_construction=true
	expect(is_equal_approx(w.combat.darkness_factor(w,s,e),0.25),"A fire still under construction gives no light")
	print("COMBAT_DARKNESS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
