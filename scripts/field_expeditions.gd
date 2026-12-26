extends RefCounted
## On-map field parties. The ordinary move order owns pathfinding and needs.
const Skills=preload("res://scripts/skill_progression.gd")
const RANGE:=10.0
const Station=preload("res://scripts/substation.gd")

static func result(ok:bool,message:String,id:int=-1) -> Dictionary:
	return {"ok":ok,"message":message,"id":id}

# The rally point is inside the Southwest, away from the substation and ruins.
static func centre() -> Vector2i:
	return Vector2i(-15,110)

static func location(trip:Dictionary) -> Vector3:
	return Definitions.tile_center(DataSchema.vector2i_value(trip.point))

static func outside(s) -> bool:
	return s!=null and s.combat.hp>0 and s.inside_building<0 and not s.combat.in_latrine

static func assigned(s,order:Dictionary) -> bool:
	return outside(s) and s.hold_seconds>0 and s.hold_target==DataSchema.vector2i_value(order.tile)

static func party(w,s) -> Dictionary:
	for trip in w.frontier.expeditions.values():
		if trip.has("outcome"): continue
		for order in trip.members:
			if int(order.id)==s.id and assigned(s,order): return trip
	return {}

static func available(w,s) -> bool:
	return outside(s) and s.cart_id<0 and not s.combat.engaged and s.need_task.is_empty() and s.job in ["Idle","Rest"] and s.loose_target<0 and party(w,s).is_empty()

static func dispatch(w,id:int,ids:Array) -> Dictionary:
	if id!=Station.REGION_ID or w.frontier.expeditions.has(str(id)) or ids.is_empty():
		return result(false,"Choose another region and a party.")
	var point:=centre()
	var orders:=[]
	var people:=[]
	var slots:=[]
	for radius in range(5):
		for y in range(-radius,radius+1):
			for x in range(-radius,radius+1):
				var offset:=Vector2i(x,y)
				if maxi(absi(x),absi(y))!=radius or offset.length()>4: continue
				if Station.REGION.has_point(point+offset) and w.walkable(point+offset): slots.append(point+offset)
	# Plan every destination before issuing any orders.
	for raw in ids:
		var s=w.get_settler(int(raw))
		if not available(w,s) or s in people: return result(false,"Each member must be free, outdoors and on foot.")
		var start:=Definitions.world_tile(s.position)
		if Station.REGION.has_point(start): return result(false,"Send the party from the Valley.")
		var found:=false
		for tile in slots:
			if not w.navigation.can_reach(start,tile): continue
			if w.navigation.trip(start,tile,s.position)[2].is_empty(): continue
			orders.append({"id":s.id,"tile":[tile.x,tile.y]})
			people.append(s)
			slots.erase(tile)
			found=true
			break
		if not found: return result(false,"The party needs a clear route and space to gather inside the region.")
	for i in orders.size():
		w.command_move(people[i],DataSchema.vector2i_value(orders[i].tile))
	w.frontier.expeditions[str(id)]={"point":[point.x,point.y],"members":orders,"region":id,"arrived":false}
	return result(true,"Expedition dispatched · %d settlers"%orders.size(),id)

static func cancel(w,id:int) -> Dictionary:
	var trip:Dictionary=w.frontier.expeditions.get(str(id),{})
	if trip.is_empty() or trip.has("outcome"): return result(false,"No active party.")
	for order in trip.members:
		var s=w.get_settler(int(order.id))
		if assigned(s,order):
			s.hold_seconds=0
			if not s.combat.engaged: s.clear_path()
	if trip.arrived: trip.members=[]
	else: w.frontier.expeditions.erase(str(id))
	return result(true,"Expedition stood down.",id)

static func begin(w) -> void:
	for trip in w.frontier.expeditions.values():
		if trip.arrived: continue
		for order in trip.members:
			var s=w.get_settler(int(order.id))
			order.start=s.animation_distance if assigned(s,order) and not s.combat.engaged else -1.0

static func teach(moving:Dictionary) -> void:
	for domain in ["leadership","survival"]:
		var best:=0
		var seconds:=0.0
		for teacher in moving:
			var rank:=Skills.level(teacher,domain)
			if rank>best:
				best=rank
				seconds=moving[teacher]
			elif rank==best: seconds=maxf(seconds,moving[teacher])
		for learner in moving:
			Skills.expedition_practice(learner,domain,best,minf(moving[learner],seconds))

static func tick(w) -> void:
	var trips:Dictionary=w.frontier.expeditions
	for key in trips.keys():
		var trip:Dictionary=trips[key]
		if trip.arrived: continue
		var moving:={}
		var reached:=true
		var people:=[]
		for order in trip.members:
			var s=w.get_settler(int(order.id))
			if not assigned(s,order): continue
			people.append(s)
			var before:float=order.get("start",-1.0)
			if not s.combat.engaged and before>=0 and s.animation_distance>before:
				moving[s]=minf(Definitions.TICK,(s.animation_distance-before)/s.walking_speed())
			if s.combat.engaged or not Station.REGION.has_point(Definitions.world_tile(s.position)) or s.position.distance_to(location(trip))>RANGE: reached=false
		if people.size()!=trip.members.size():
			cancel(w,int(key))
			continue
		if moving.size()>1: teach(moving)
		if not reached: continue
		trip.arrived=true
		for s in people: Skills.negotiation_success(s)
		w.apply_research()

# Count the union once. The speaker can be outside the witness radius.
static func resolved(w,speaker,point:Vector3,share_party:bool=true) -> int:
	var participants:={speaker.id:true}
	var trip:=party(w,speaker) if share_party else {}
	for order in trip.get("members",[]):
		var s=w.get_settler(int(order.id))
		if assigned(s,order): participants[s.id]=true
	for s in w.settlers:
		if outside(s) and s.position.distance_to(point)<=RANGE: participants[s.id]=true
	for id in participants:
		var s=w.get_settler(id)
		if s!=null: Skills.negotiation_success(s)
	w.apply_research()
	return participants.size()

static func speaker_for(w,point:Vector3,exclude:int=-1):
	var best=null
	for s in w.settlers:
		if s.id==exclude or not outside(s) or s.position.distance_to(point)>RANGE or not Skills.can_negotiate(s,1): continue
		if best==null or Skills.level(s,"negotiation")>Skills.level(best,"negotiation"): best=s
	return best

static func hidden_cache(w) -> Dictionary:
	for cache in w.caches:
		if not cache.discovered: return cache
	return {}

static func talk(w,id:int,action:String) -> Dictionary:
	var trip:Dictionary=w.frontier.expeditions.get(str(id),{})
	if not trip.get("arrived",false) or trip.has("outcome"): return result(false,"No unresolved encounter here.")
	var speaker=speaker_for(w,location(trip))
	if speaker==null: return result(false,"Bring a negotiator within 10 m.")
	if action not in ["join","cache"]: return result(false,"Choose a request.")
	var cache:=hidden_cache(w)
	if action=="cache" and cache.is_empty(): return result(false,"No hidden caches remain.")
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash([int(w.cache_seed),id,"refugee"])
	if rng.randi_range(0,199)>=roundi(Skills.cooperation(speaker)*2):
		trip.outcome="The refugee declined and moved on."
	elif action=="join":
		var recruit:=SettlerData.new()
		recruit.id=w.next_id
		w.next_id+=1
		recruit.display_name="Refugee %d"%recruit.id
		recruit.position=speaker.position
		recruit.home_cell=w.depot
		recruit.needs_day=w.day_index()
		recruit.last_eaten_day=w.day_index()
		w.settlers.append(recruit)
		w.command_move(recruit,w.depot,false)
		w.apply_research()
		trip.outcome=recruit.display_name+" joined the settlement."
	else:
		w.Access.reveal(w,cache,speaker.id)
		trip.cache_tile=cache.location
		trip.outcome="The refugee revealed a secret cache at tile %s."%str(cache.location)
	return result(true,trip.outcome,id)

# Internal disputes are anchored to the settler raising the issue. Only
# local witnesses learn, including when an envoy belongs to a field party.
static func dispute(w,person) -> String:
	if not outside(person) or person.happiness>=0 or not party(w,person).is_empty(): return ""
	var station:Dictionary=w.frontier.station
	if Station.claimed(station) and int(station.lieutenant)==person.id and Station.REGION.has_point(Definitions.world_tile(person.position)):
		return "breakaway"
	if person.job=="Work" and person.workplace_id>=0:
		var b=w.get_building(person.workplace_id)
		if b!=null and not b.under_construction and person.position.distance_to(b.world_position())<=RANGE:
			return "strike"
	return ""

static func settle(w,id:int) -> Dictionary:
	var person=w.get_settler(id)
	var issue:=dispute(w,person)
	if issue.is_empty(): return result(false,"No open settlement dispute.")
	var envoy=speaker_for(w,person.position,person.id)
	if envoy==null: return result(false,"Bring another settler with Negotiation within 10 m.")
	var count:=resolved(w,envoy,person.position,false)
	person.happiness=0
	var message:="%s settled the strike." if issue=="strike" else "%s reached terms with the breakaway group."
	return result(true,message%envoy.display_name+" · %d participants"%count,id)
