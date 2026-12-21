extends RefCounted
## Broad phase in metres. Stable settler order keeps avoidance deterministic.
const CELL_SIZE:=4.0
var buckets:Dictionary={}
var vehicles:Dictionary={}
var _parked:Array[SettlerData]=[]
var order:Dictionary={}
var decks:Dictionary={}
var loads:Dictionary={}
var single_track_loads:Dictionary[int,int]={}
var max_speed:=0.0
var candidate_checks:=0
func cell(point:Vector3) -> Vector2i:
	return Vector2i(floori(point.x/CELL_SIZE),floori(point.z/CELL_SIZE))
func _insert(table:Dictionary,key:Vector2i,s:SettlerData) -> void:
	if not table.has(key): table[key]=[]
	table[key].append(s)

func _add(s:SettlerData,i:int) -> void:
	order[s]=i
	if s.inside_building>=0: return
	max_speed=maxf(max_speed,s.walking_speed())
	_load(s.position,2 if s.motor_vehicle() else 1)
	if s.motor_vehicle(): _section_load(Definitions.world_tile(s.position),1)
	var key:=cell(s.position)
	_insert(buckets,key,s)
	if s.motor_vehicle(): _insert(vehicles,key,s)

func rebuild(people:Array[SettlerData],world=null) -> void:
	decks=world.bridge_tiles if world!=null else {}
	loads.clear()
	single_track_loads.clear()
	buckets.clear()
	vehicles.clear()
	order.clear()
	max_speed=0
	candidate_checks=0
	var driven:={}
	for i in range(people.size()):
		var s:=people[i]
		# Match the native adapter. Deck occupancy is independent of
		# whether the person is a traffic obstacle.
		if world!=null and world.stationed_at_work(s):
			_load(s.position,1)
			continue
		_add(s,i)
		if s.driving: driven[s.cart_id]=true
	if world==null: return
	# A boarded vehicle is already represented by its driver. Give each
	# parked motor vehicle one stationary obstacle, never a simulation turn.
	var count:=0
	for cart in world.frontier.carts:
		if driven.has(int(cart.id)): continue
		if world.Carts.hand_pushed(cart):
			_load(world.Carts.position(cart),1)
			continue
		if count==_parked.size(): _parked.append(SettlerData.new())
		var obstacle:=_parked[count]
		obstacle.driving=true
		obstacle.cart_id=int(cart.id)
		obstacle.position=world.Carts.position(cart)
		_add(obstacle,people.size()+count)
		count+=1

func _load(position:Vector3,units:int) -> void:
	if decks.is_empty(): return
	var bridge=decks.get(Definitions.world_tile(position))
	if bridge!=null: loads[bridge]=loads.get(bridge,0)+units

func _section_load(tile:Vector2i,amount:int) -> void:
	var section:=Definitions.Extent.single_track(tile)
	if section!=0: single_track_loads[section]=single_track_loads.get(section,0)+amount

func moved(s:SettlerData,previous:Vector3) -> void:
	if s.motor_vehicle() and Definitions.world_tile(previous)!=Definitions.world_tile(s.position):
		_section_load(Definitions.world_tile(previous),-1)
		_section_load(Definitions.world_tile(s.position),1)
	if not decks.is_empty() and Definitions.world_tile(previous)!=Definitions.world_tile(s.position):
		var units:=2 if s.motor_vehicle() else 1
		_load(previous,-units)
		_load(s.position,units)
	var old:=cell(previous)
	var next:=cell(s.position)
	if old==next: return
	if buckets.has(old): buckets[old].erase(s)
	_insert(buckets,next,s)
	if s.motor_vehicle():
		if vehicles.has(old): vehicles[old].erase(s)
		_insert(vehicles,next,s)

func nearby(point:Vector3,radius:float,vehicles_only:bool=false) -> Array[SettlerData]:
	var result:Array[SettlerData]=[]
	var table:=vehicles if vehicles_only else buckets
	if table.is_empty(): return result
	var start:=cell(point-Vector3(radius,0,radius))
	var finish:=cell(point+Vector3(radius,0,radius))
	for z in range(start.y,finish.y+1):
		for x in range(start.x,finish.x+1):
			for s in table.get(Vector2i(x,z),[]):
				candidate_checks+=1
				if point.distance_squared_to(s.position)<=radius*radius: result.append(s)
	result.sort_custom(func(a,b): return order[a]<order[b])
	return result
