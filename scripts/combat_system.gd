extends RefCounted
## Authoritative combat. Body-edge reach, deterministic hits and simultaneous damage.
const Data=preload("res://scripts/combat_data.gd")
const Rules=preload("res://scripts/data/catalog.gd")
var enemies: Array[SettlerData]=[]
var alert_revision:=0
var alert_text:=""
var refuge_seconds:=0.0
var refugee_waves:=0
var last_refugees:=""
static func rules() -> Dictionary: return Rules.document("combat")
static func equipment_grades(good: String) -> Array[int]:
	var levels: Array[int]=[]
	if good=="armour":
		for level in rules().armour: levels.append(int(level))
	elif good in ["melee_weapons","ranged_weapons"]:
		for row in Definitions.GOOD_GRADES:
			if row.good_id==good: levels.append(row.level)
	levels.sort()
	return levels

static func weapon(s) -> Dictionary:
	return rules().weapons.get(s.combat.weapon,rules().weapons.unarmed)
static func armour(s) -> float:
	return DataSchema.number(rules().armour.get(str(s.combat.armour_grade)))
static func damage(s,target) -> float:
	return maxf(0,weapon(s).damage*(2.0 if preload("res://scripts/skill_progression.gd").level(s,"weaponry")>=1 else 1.0)*(1.0-armour(target)))
## True when `target` stands in the dark: night, and no lit building within the light radius (combat.json "darkness").
static func in_the_dark(world,target) -> bool:
	var dark:Dictionary=rules().get("darkness",{})
	if dark.is_empty(): return false
	var hour:float=world.hour_of_day()
	if not (hour>=float(dark.night_start) or hour<float(dark.night_end)): return false
	for b in world.buildings:
		if b.kind in dark.light_kinds and world.usable_building(b) and b.world_position().distance_to(target.position)<=float(dark.light_radius): return false
	return true
## Ranged weapons below the night-capable grade keep a quarter of their damage against a target in the dark.
static func darkness_factor(world,s,target) -> float:
	var dark:Dictionary=rules().get("darkness",{})
	if dark.is_empty() or s.combat.weapon not in dark.weapons or int(s.combat.weapon_grade)>=int(dark.full_damage_grade): return 1.0
	return 1.0-float(dark.damage_malus) if in_the_dark(world,target) else 1.0
func get_enemy(id: int) -> SettlerData:
	for s in enemies:
		if s.id==id: return s
	return null
func staff(world,b) -> Array:
	return world.workplace_candidates(b.id).filter(func(s): return s.job=="Work" and s.workplace_id==b.id and s.need_task.is_empty() and not s.eating and not s.combat.engaged and world.at_building(s,b))
func tower_active(world, b, people: Array) -> bool:
	return world.usable_building(b) and b.mode=="production" and (b.kind=="watchtower_g4" or not people.is_empty())

func towers(world) -> Array:
	return world.buildings.filter(func(b): return b.kind in Definitions.WATCHTOWERS and tower_active(world,b,[] if b.kind=="watchtower_g4" else staff(world,b)))
func discover(world) -> void:
	var watch:=towers(world)
	for b in watch:
		for cache in world.caches:
			if cache.discovered or b.world_position().distance_to(Definitions.tile_center(DataSchema.vector2i_value(cache.location)))>200: continue
			cache.discovered=true; cache.revealed_at=world.elapsed
			for entry in cache.contents: world.drop_goods(entry.good,int(entry.qty),DataSchema.vector2i_value(cache.location),false,int(entry.get("grade",1)))
	var newly_seen:=0
	for enemy in enemies:
		if enemy.combat.seen: continue
		var seen:=false
		for b in watch:
			if b.world_position().distance_to(enemy.position)<=200: seen=true; break
		if not seen:
			for s in world.settlers:
				if s.inside_building<0 and s.position.distance_to(enemy.position)<=25: seen=true; break
		if seen: enemy.combat.seen=true; newly_seen+=1
	if newly_seen>0:
		alert_revision+=1
		alert_text="Enemy spotted · %d new attacker%s · combat speed 0.5×"%[newly_seen,"s" if newly_seen!=1 else ""]
		DebugLog.write("WARN","enemy_spotted",{"count":newly_seen,"alert":alert_revision},world.elapsed)
func can_hit(world,a,b) -> bool:
	if a.inside_building>=0 or b.inside_building>=0 or a.combat.in_latrine or b.combat.in_latrine: return false
	if a.position.distance_to(b.position)>1.12+float(weapon(a).range): return false
	# Opaque building footprints block attacks; units never make hit rolls.
	var distance: float=a.position.distance_to(b.position)
	for i in range(1,maxi(2,ceili(distance/0.4))):
		var p: Vector3=a.position.lerp(b.position,float(i)/maxi(2,ceili(distance/0.4)))
		for building in world.buildings:
			if building.kind not in Definitions.TRAPS and world.usable_building(building) and Rect2i(building.tile,building.footprint()).has_point(Definitions.world_tile(p)): return false
	return true
const Skills=preload("res://scripts/skill_progression.gd")
const TALK_RANGE:=25.0

static func can_talk(person,enemy) -> bool:
	if enemy==null or not enemy.combat.seen or enemy.combat.hp<=0: return false
	if not Skills.can_negotiate(person,int(enemy.combat.bandit_rank)): return false
	return person.inside_building<0 and not person.combat.in_latrine and person.position.distance_to(enemy.position)<=TALK_RANGE

func negotiate(world,person,id:int) -> Dictionary:
	var enemy:=get_enemy(id)
	if not can_talk(person,enemy):
		return {"ok":false,"id":-1,"message":"A spotted bandit and a qualified negotiator within 25 m are required."}
	# Withdraw without a kill or a combat reward. Cancel only this pursuit.
	var count:=preload("res://scripts/field_expeditions.gd").resolved(world,person,enemy.position)
	enemies.erase(enemy)
	for s in world.settlers:
		if s.combat.target!=id: continue
		s.changed_data()
		s.combat.target=-1
		if s.job=="Guard":
			s.clear_path()
			world.assign(s,"Idle")
	_fighting=true
	plan(world)
	return {"ok":true,"id":id,"message":"%s persuaded the bandit to leave · %d participants"%[person.display_name,count]}

func order_attack(world,s,id: int) -> bool:
	var enemy:=get_enemy(id)
	if enemy==null or not enemy.combat.seen or s.cart_id>=0: return false
	if not world.assign(s,"Guard"): return false
	s.combat.target=id; return true
func approach(world,s,target: Vector3) -> bool:
	var tile:=Definitions.world_tile(target)
	if not s.path.is_empty() and Definitions.world_tile(s.path[-1])==tile: return true
	return world.command_move(s,tile,false)
var _fighting:=false
func plan(world) -> void:
	discover(world)
	# Run one cleanup pass after the last engagement, including restored orders.
	if enemies.is_empty() and not _fighting: return
	_fighting=not enemies.is_empty()
	var previous: Dictionary={}
	for s in world.settlers:
		previous[s.id]=s.combat.engaged
		s.combat.engaged=false
	var targets:Array=world._core.enemy_targets(world,enemies) if world._core!=null else []
	for index in enemies.size():
		var enemy:=enemies[index]
		enemy.combat.engaged=false
		enemy.combat.building_target=-1
		var target:SettlerData=null
		if not targets.is_empty(): target=targets[index]
		else:
			var nearest:=INF
			for s in world.settlers:
				if s.inside_building>=0 or s.combat.in_latrine: continue
				var distance:float=enemy.position.distance_squared_to(s.position)
				if distance<nearest: nearest=distance; target=s
		if target==null:
			siege(world,enemy)
			continue
		enemy.combat.target=target.id
		if can_hit(world,enemy,target):
			enemy.path.clear(); enemy.combat.engaged=true
		else:
			if not approach(world,enemy,target.position): siege(world,enemy)
	for s in world.settlers:
		if s.inside_building>=0 or s.combat.in_latrine or s.driving: continue
		if s.hold_seconds>0: continue # Explicit movement/retreat takes precedence.
		var target:=get_enemy(int(s.combat.target))
		if target==null:
			s.combat.target=-1
			var nearest:=INF
			for enemy in enemies:
				if not enemy.combat.seen or not can_hit(world,s,enemy): continue
				var gap: float=s.position.distance_squared_to(enemy.position)
				if gap<nearest: nearest=gap; target=enemy
		if target==null: continue
		if can_hit(world,s,target):
			if not previous.get(s.id,false) and not s.path.is_empty():
				var end: Vector3=s.path[-1]
				s.combat.resume_destination=[end.x,end.y,end.z]
			s.combat.engaged=true; s.working=false; s.activity="Fighting " + target.display_name
			s.clear_path()
		elif s.job=="Guard": approach(world,s,target.position)
	for s in world.settlers:
		if previous.get(s.id,false) and not s.combat.engaged:
			var end:=DataSchema.array(s.combat.get("resume_destination"))
			if end.size()==3: world.command_move(s,Definitions.world_tile(Vector3(end[0],0,end[2])),false)
			s.combat.erase("resume_destination")
func building_reach(s,b) -> bool:
	var low: Vector3=Definitions.tile_center(b.tile)-Vector3(1,0,1)
	var high: Vector3=low+Vector3(b.footprint().x*2,0,b.footprint().y*2)
	var point:=Vector3(clampf(s.position.x,low.x,high.x),0,clampf(s.position.z,low.z,high.z))
	return s.position.distance_to(point)<=1.05+float(weapon(s).range)
func siege(world,s) -> void:
	var buildings: Array=world.buildings.filter(func(b): return b.hp>0 and b.kind not in Definitions.TRAPS)
	buildings.sort_custom(func(a,b): return s.position.distance_squared_to(a.world_position())<s.position.distance_squared_to(b.world_position()))
	for b in buildings:
		if building_reach(s,b):
			s.clear_path(); s.combat.building_target=b.id; s.combat.engaged=true; return
		for tile in b.work_tiles()+b.entry_tiles()+[b.tile+Vector2i(-1,0),b.tile+Vector2i(0,-1),b.tile+Vector2i(b.footprint().x,0),b.tile+Vector2i(0,b.footprint().y)]:
			if world.walkable(tile) and approach(world,s,Definitions.tile_center(tile)): return
func step(world,delta: float) -> void:
	if enemies.is_empty():
		# Cooldown and death can also originate from commands and loaded games.
		var dead:=false
		for s in world.settlers:
			if s.combat.cooldown>0:
				s.changed_data()
				s.combat.cooldown=maxf(0,s.combat.cooldown-delta)
			if s.combat.hp<=0: dead=true
		if dead: remove_dead(world)
		return
	# Make tactical decisions once per combat step. Resolve the weapon
	# cooldowns inside it so fast attacks and simultaneous hits still count.
	while delta>0 and not enemies.is_empty():
		var slice:=minf(2.0,delta)
		_resolve_attacks(world,slice)
		delta-=slice

func _resolve_attacks(world,delta:float) -> void:
	var hits: Array=[]
	var actors:Array=world.settlers+enemies
	var times:PackedFloat64Array=world._core.cooldowns(actors,delta) if world._core!=null else PackedFloat64Array()
	for index in actors.size():
		var s:SettlerData=actors[index]
		s.combat.cooldown=times[index] if not times.is_empty() else maxf(0,float(s.combat.cooldown)-delta)
		if not s.combat.engaged or s.combat.cooldown>0: continue
		if s in enemies and int(s.combat.get("building_target",-1))>=0:
			var b=world.get_building(int(s.combat.building_target))
			if b!=null and b.hp>0 and building_reach(s,b):
				b.hp=maxf(0,b.hp-float(weapon(s).damage)); s.combat.cooldown=60.0/float(weapon(s).attacks_per_minute)
				if b.hp<=0:
					world.rebuild_navigation()
					world.Orders.destroyed(world,b.id)
			continue
		var target: SettlerData=null
		if s in enemies:
			for other in world.settlers:
				if other.id==int(s.combat.target): target=other; break
		else:
			target=get_enemy(int(s.combat.target))
			if target==null:
				for enemy in enemies:
					if can_hit(world,s,enemy): target=enemy; break
		if target==null or not can_hit(world,s,target): continue
		hits.append([s,target,damage(s,target)*darkness_factor(world,s,target)])
		s.combat.cooldown=60.0/float(weapon(s).attacks_per_minute)
	var health:PackedFloat64Array=world._core.resolve_hits(hits) if world._core!=null and not hits.is_empty() else PackedFloat64Array()
	for index in hits.size():
		var hit:Array=hits[index]
		hit[1].combat.hp=health[index] if not health.is_empty() else maxf(0,float(hit[1].combat.hp)-float(hit[2]))
		DebugLog.write("INFO","combat_hit",{"attacker":hit[0].id,"target":hit[1].id,"damage":hit[2],"hp":hit[1].combat.hp},world.elapsed)
	for b in world.buildings:
		if b.kind not in Definitions.TRAPS or not world.usable_building(b) or b.stats.get("sprung",false): continue
		var centre: Vector3=b.world_position()
		var half:=Definitions.trap_width(b)*0.5
		for enemy in enemies:
			var offset: Vector3=enemy.position-centre
			if absf(offset.x)<=half and absf(offset.z)<=half:
				enemy.combat.hp=maxf(0,float(enemy.combat.hp)-10); b.stats.sprung=true; b.status="Sprung — re-arm"; break
	remove_dead(world)
func remove_dead(world) -> void:
	for s in world.settlers.duplicate():
		if s.combat.hp>0: continue
		world.Orders.cancel(world,s)
		world.support.cancel(world,s)
		if s.cart_id>=0:
			var cart: Dictionary=world.Carts.get_cart(world,s.cart_id)
			if not cart.is_empty(): world.Carts.release(world,cart)
		DebugLog.write("WARN","settler_died",{"settler":s.id,"name":s.display_name},world.elapsed)
		if world.frontier.station.lieutenant==s.id: world.frontier.station.lieutenant=-1
		world.settlers.erase(s)
	for s in enemies.duplicate():
		if s.combat.hp<=0:
			DebugLog.write("INFO","enemy_died",{"enemy":s.id},world.elapsed)
			enemies.erase(s)
func perimeter_positions(world,count: int) -> Array[Vector2i]:
	var positions: Array[Vector2i]=[]
	var region: Rect2i=world.navigation.region
	for inset in range(1,12):
		for x in range(region.position.x+inset,region.end.x-inset):
			for y in [region.position.y+inset,region.end.y-inset]:
				var tile:=Vector2i(x,y)
				if not world.walkable(tile) or tile in positions: continue
				if world.navigation.get_id_path(tile,world.depot).is_empty(): continue
				if not world.Movement.clear_position(world,SettlerData.new(),Definitions.tile_center(tile)): continue
				positions.append(tile)
				if positions.size()==count: return positions
	return positions
func spawn_enemies(world,count: int) -> bool:
	if count<1 or count>100: return false
	var places:=perimeter_positions(world,count)
	if places.size()!=count: return false
	for tile in places:
		var s:=SettlerData.new(); s.id=world.next_id; world.next_id+=1
		s.combat.bandit_rank=clampi(ceili(count/3.0),1,3)
		s.display_name="Bandit %d"%s.id; s.position=Definitions.tile_center(tile); s.job="Attack"
		enemies.append(s)
	discover(world)
	return true
func watch_tick(world,delta: float) -> void:
	var base_staffed:=false
	for b in world.buildings:
		if b.kind not in Definitions.WATCHTOWERS or b.under_construction: continue
		var people := [] if b.kind=="watchtower_g4" else staff(world,b)
		var active := tower_active(world,b,people)
		if b.kind=="watchtower_g4":
			b.status = "Automated watch" if active else "Offline"
			continue # No crew or refugee attraction.
		b.status="Watching · 200m detection" if active else "Needs 1 worker present"
		if not active: continue
		for s in people: s.working=true; s.activity="Watching for threats and refugees"; world.Skills.record(world,s,"exploration",delta)
		for tent in world.buildings:
			if tent.kind=="tent" and world.usable_building(tent) and tent.world_position().distance_to(b.world_position())<=50: base_staffed=true
	if not base_staffed: return
	refuge_seconds+=delta
	if refuge_seconds<259200: return
	var count:=3+refugee_waves%3
	var places:=perimeter_positions(world,count)
	if places.size()!=count: return
	refuge_seconds-=259200; refugee_waves+=1
	for index in places.size():
		var tile:=places[index]
		var s:=SettlerData.new(); s.id=world.next_id; world.next_id+=1
		s.skills=preload("res://scripts/skill_domains.gd").recruit(refugee_waves,index)
		s.display_name="Refugee %d"%s.id; s.position=Definitions.tile_center(tile); s.home_cell=world.depot
		s.needs_day=world.day_index(); s.last_eaten_day=world.day_index()
		world.settlers.append(s); world.command_move(s,world.depot,false)
	last_refugees="%d refugees are approaching the camp"%count
	world.apply_research()
	DebugLog.write("INFO","watchtower_refugees",{"count":count,"wave":refugee_waves},world.elapsed)
func ensure_caches(world) -> void:
	for row in [{"id":"defence_supply_cache","location":[107,-12],"contents":[{"good":"ranged_weapons","qty":5},{"good":"salvaged_plastic","qty":20},{"good":"fabric","qty":20}]},{"id":"western_fabric_cache","location":[-35,70],"contents":[{"good":"salvaged_plastic","qty":20},{"good":"fabric","qty":20},{"good":"leather","qty":10}]}]:
		if world.caches.any(func(c): return c.id==row.id): continue
		# Find nearby walkable land so old saves/hills cannot bury the cache.
		var preferred:=DataSchema.vector2i_value(row.location); var site:=Vector2i(-999,-999)
		for radius in range(12):
			for y in range(-radius,radius+1):
				for x in range(-radius,radius+1):
					var tile:=preferred+Vector2i(x,y)
					if world.walkable(tile): site=tile; break
				if site.x!=-999: break
			if site.x!=-999: break
		if site.x==-999: continue
		row.location=[site.x,site.y]; row.discovery_condition={"skill":"exploration","radius":10}; row.discovered=false
		world.caches.append(DataSchema.normalize("cache",row))
func to_dict() -> Dictionary:
	return {"version":1,"enemies":enemies.map(func(s): return s.to_dict()),"alert_revision":alert_revision,"alert_text":alert_text,"refuge_seconds":refuge_seconds,"refugee_waves":refugee_waves,"last_refugees":last_refugees}
func restore(value: Variant) -> void:
	_fighting=true # The first planning pass also restores interrupted orders.
	var d:=DataSchema.dictionary(value); enemies.clear()
	for row in DataSchema.array(d.get("enemies")):
		if row is Dictionary:
			var s:=SettlerData.from_dict(row)
			if s.combat.hp>0 and get_enemy(s.id)==null: enemies.append(s)
	alert_revision=maxi(0,int(DataSchema.number(d.get("alert_revision"))))
	alert_text=DataSchema.string_value(d.get("alert_text"))
	refuge_seconds=maxf(0,DataSchema.number(d.get("refuge_seconds")))
	refugee_waves=maxi(0,int(DataSchema.number(d.get("refugee_waves"))))
	last_refugees=DataSchema.string_value(d.get("last_refugees"))
