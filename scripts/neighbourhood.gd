extends RefCounted
## Stable site IDs follow the valley ruins. Coordinates are local two-metre
## tiles. Each parcel gives its valley prototype and north-west corner.
const Streets=preload("res://scripts/street_plan.gd")
const Land=preload("res://scripts/world_extent.gd")
const Outskirts=preload("res://scripts/outskirt_sites.gd")
const FIRST_FLAT:=25
const FLATS:=[
	Vector3i(19,38,27),Vector3i(20,51,26),Vector3i(19,4,94),
	Vector3i(21,64,26),Vector3i(19,18,94),Vector3i(20,38,93),
	Vector3i(21,51,93),Vector3i(19,64,94),
]
const COMMERCE:=[
	Vector3i(24,5,17),Vector3i(14,87,5),Vector3i(23,86,91),Vector3i(22,102,95),
]
const DEPOTS:=[Vector3i(8,86,60),Vector3i(9,102,60),Vector3i(6,112,94)]
# Offices on the north approach. Model indices follow the valley prototypes.
const OFFICES:={
	80:["municipal office",Rect2i(39,-8,8,7),13.6,{"scrap":45,"salvaged_plastic":15,"broken_glass":12},{"wire":25,"electrical_components":3}],
	81:["courtyard headquarters",Rect2i(50,-10,12,9),26.5,{"steel":38,"broken_glass":72,"window_hardware":20},{"wire":90,"electrical_components":25,"computers":5}],
	82:["office tower",Rect2i(65,-9,9,8),45.6,{"broken_glass":145,"alloy_scrap":70,"window_hardware":35},{"wire":120,"electrical_components":52,"printed_circuit_board":18,"computers":10}],
}
const FIRST_HOME:=40
const HOMES:=[
	Vector3i(1,4,5),Vector3i(2,14,6),Vector3i(5,23,4),
	Vector3i(3,39,5),Vector3i(1,49,6),Vector3i(4,59,4),Vector3i(2,69,5),
	Vector3i(3,3,61),Vector3i(2,14,60),Vector3i(4,24,61),
	Vector3i(5,39,60),Vector3i(3,49,60),Vector3i(2,60,61),Vector3i(1,68,62),
	Vector3i(5,6,78),Vector3i(1,17,78),Vector3i(4,26,79),
	Vector3i(2,40,80),Vector3i(1,52,79),Vector3i(3,65,79),
]
const DAMAGE:={"25":1,"27":1,"28":1,"29":2,"32":1,"35":1}

# Grade 1 throughout, including stale diesel. Each wreck owns separate stock.
const SALVAGE:={
	"car":{"wire":2,"diesel":1,"scrap":4,"broken_glass":1,"electrical_components":1,"chassis":1},
	"pickup":{"wire":4,"diesel":3,"scrap":8,"broken_glass":2,"electrical_components":2,"chassis":1},
	"lorry":{"wire":8,"diesel":10,"scrap":20,"broken_glass":4,"electrical_components":4,"chassis":1},
}
# Some vehicles keep larger parts. Chances and quantities are provisional.
const ELECTRIC_CHANCE:=.12
const PART_CHANCE:={"engine":.35,"motor":.6,"battery":.4,"tyre":.5}
const TYRES:={"car":2,"pickup":2,"lorry":4}

# The site ID and queue position fix each vehicle's contents, so every load
# of the map gives the same parts. An electric car has a motor and no diesel.
static func vehicle_parts(kind:String,id:int,index:int=0) -> Dictionary:
	var parts:Dictionary=SALVAGE[kind].duplicate()
	var rng:=RandomNumberGenerator.new()
	rng.seed=hash([id,index,"parts"])
	var electric:=kind=="car" and rng.randf()<ELECTRIC_CHANCE
	if electric: parts.erase("diesel")
	for good in ["motor" if electric else "engine","battery","tyre"]:
		if rng.randf()<PART_CHANCE[good]: parts[good]=TYRES[kind] if good=="tyre" else 1
	# Damaged tyres give the same yield as reclaiming intact tyres at the waste plant.
	if not parts.has("tyre"): parts.rubber=TYRES[kind] >> 1
	return parts

## Every wreck with a record of its own in Frontier.
static func wreck_ids() -> Array:
	return Streets.WRECKS.keys()+Outskirts.WRECKS.keys()+Outskirts.POWER_WRECKS.keys()+Land.blockades.keys()

static func wreck_site(id:int) -> Dictionary:
	var spec:Array=Streets.WRECKS[id]
	var area:=Streets.global_rect(spec[0])
	var kind:String=spec[1]
	var side:Vector2i=spec[2]
	var access:=area.size/2
	var axis:=0 if side.x!=0 else 1
	access[axis]=-1 if side[axis]<0 else area.size[axis]
	var title:="abandoned "+kind
	return {"id":id,"wreck":kind,"name":title.capitalize(),"title":title,"area":area,
		"height":{"car":1.45,"pickup":2.05,"lorry":4.1}[kind],
		"doors":{"vehicle":access},"dock":area.position+access+side,
		"titles":{"vehicle":"Vehicle"},"stock":{"vehicle":vehicle_parts(kind,id)},
		"inventory":"stock","surveys":"surveyed"}

# A pileup has one persistent inventory, with a work position and a
# separate loading position on each face of the obstruction.
static func roadblock(site:Dictionary) -> Dictionary:
	var area:=Rect2i(site.tiles[0],Vector2i.ONE)
	for tile in site.tiles: area=area.merge(Rect2i(tile,Vector2i.ONE))
	var goods:={}
	var destroyed:=0
	for i in site.vehicles.size():
		var vehicle:Dictionary=site.vehicles[i]
		var parts:=vehicle_parts(vehicle.kind,site.id,i)
		if vehicle.destroyed:
			destroyed+=1
			# Burned shells yield metal only. Damaged vehicles retain
			# the normal inventory for their type.
			parts={"scrap":parts.scrap}
		for good in parts: goods[good]=goods.get(good,0)+parts[good]
	return {"id":site.id,"wreck":"pileup","name":"Blocked mountain pass","title":"pileup",
		"area":area,"height":4.1,"blockade":site,"destroyed":destroyed,
		"doors":{"vehicle":site.doors[0]-area.position},"dock":site.docks[0],
		"titles":{"vehicle":"Vehicles and debris"},"stock":{"vehicle":goods},
		"inventory":"stock","surveys":"surveyed"}

static func salvage_sites(factories:Dictionary,ruins:Dictionary) -> Dictionary:
	var sites:=factories.duplicate()
	for id in wreck_ids(): sites[id]=ruins[id]
	sites.make_read_only()
	return sites

static func lots(valley:Dictionary) -> Dictionary:
	assert(valley.size()==FIRST_FLAT)
	var result:=valley.duplicate(true)
	for parcel in FLATS+COMMERCE+DEPOTS+HOMES:
		var lot:Dictionary=valley[parcel.x].duplicate(true)
		lot.model=parcel.x
		lot.area=Rect2i(Streets.ORIGIN+Vector2i(parcel.y,parcel.z),lot.area.size)
		result[result.size()]=lot
	for id in Streets.WRECKS:
		assert(not result.has(id))
		result[id]=wreck_site(id)
	for id in Land.blockades:
		assert(not result.has(id))
		result[id]=roadblock(Land.blockades[id])
	for id in OFFICES:
		var spec:Array=OFFICES[id]
		result[id]={"name":"Ruined "+spec[0],"area":Streets.global_rect(spec[1]),
			"door":spec[1].size.x/2,"height":spec[2],"model":25+id-80}
	result.merge(Outskirts.lots())
	for id in Outskirts.POWER_WRECKS:
		assert(not result.has(id))
		result[id]=Outskirts.wreck(id,vehicle_parts("car",id))
	for id in Outskirts.WRECKS:
		result[id]=Outskirts.wreck(id,vehicle_parts(Outskirts.WRECKS[id][0],id))
	result.make_read_only()
	return result

static func sections(valley:Dictionary,ruins:Dictionary) -> Dictionary:
	var result:=valley.duplicate(true)
	for id in range(FIRST_FLAT,FIRST_FLAT+FLATS.size()+COMMERCE.size()):
		var site:Dictionary=valley[ruins[id].model].duplicate(true)
		site.id=id
		var prefix:="flats" if id<FIRST_FLAT+FLATS.size() else "store"
		site.inventory="%s_%d_stock"%[prefix,id]
		site.surveys="%s_%d_surveyed"%[prefix,id]
		var offset:Vector2i=ruins[id].area.position-site.area.position
		site.area=ruins[id].area
		site.lane=Rect2i(site.lane.position+offset,site.lane.size)
		site.erase("woodland")
		result[id]=site
	for id in OFFICES:
		var spec:Array=OFFICES[id]
		var area:Rect2i=ruins[id].area
		result[id]={"id":id,"title":spec[0],"area":area,"overgrowth":true,
			"lane":Rect2i(area.position+Vector2i(area.size.x/2,area.size.y),Vector2i(1,5)),
			"doors":{"west":1,"east":area.size.x-2},"titles":{"west":"Records and fittings","east":"IT and services"},
			"stock":{"west":spec[3],"east":spec[4]},"foundation_good":"brick" if id==80 else "concrete_block",
			"inventory":"office_%d_stock"%id,"surveys":"office_%d_surveyed"%id,
			"woodland":Streets.global_rect(Rect2i(85,-25,19,8))}
	result.merge(Outskirts.sections())
	result.make_read_only()
	return result

# Beds sit across the rear boundary of each house. Append after existing
# deposits so saved gather orders keep their IDs, even on older maps.
static func garden_cell(area: Rect2i) -> Vector2i:
	return area.position + Vector2i(area.size.x / 2, -1)

static func seed_gardens(world) -> void:
	for id in range(FIRST_HOME,FIRST_HOME+HOMES.size()):
		if id in world.frontier.omitted_houses: continue
		var cell := garden_cell(world.Frontier.RUINS[id].area)
		if world.buildings.any(func(b): return Rect2i(b.tile,b.footprint()).has_point(cell)): continue
		# _add_resource leaves existing deposits (including exhausted ones) intact.
		world._add_resource("vegetables",cell,10)

static func populate(world) -> void:
	var rng:=RandomNumberGenerator.new()
	rng.seed=15122026
	# Shelter belts, the riverside and the back of each garden.
	for parcel in HOMES:
		world._add_resource("wood",Streets.ORIGIN+Vector2i(parcel.y-1,parcel.z-2),16)
	for strip in [Rect2i(0,-9,69,10),Rect2i(0,116,120,11),Rect2i(2,18,2,23),
			Rect2i(38,17,36,7),Rect2i(85,0,34,4),Rect2i(0,73,30,3),Rect2i(38,73,36,3),
			Rect2i(0,89,30,3),Rect2i(38,89,36,3),Rect2i(120,0,4,115),Rect2i(-5,0,5,115),Rect2i(0,-27,32,18),
			Rect2i(51,-25,56,14),Rect2i(115,-25,9,22)]:
		for y in range(strip.position.y,strip.end.y):
			for x in range(strip.position.x,strip.end.x):
				var p:=Streets.ORIGIN+Vector2i(x,y)
				if rng.randf()<.065 and not world.water_tiles.has(p) and not Streets.overlaps(Rect2i(p,Vector2i.ONE).grow(1)):
					world._add_resource("wood",p,rng.randi_range(9,23))
	for id in OFFICES:
		var site:Dictionary=world.Frontier.FACTORIES[id]
		world.Frontier.Factory.clear_trees(world,site.area.grow(1),site.woodland,site.lane.grow(1))


# A two-metre gate faces the path to the door. Missing panels also open
# routes through the side or back of the plot.
static func fences(ruins:Dictionary) -> Dictionary:
	var edges:={}
	for id in range(FIRST_HOME,FIRST_HOME+HOMES.size()):
		var house:Rect2i=ruins[id].area
		var left:=house.position.x-1
		var right:=house.end.x+1
		var back:=house.position.y-2
		var front:=house.end.y+1
		for x in range(left,right):
			if x!=house.position.x+ruins[id].door:
				edges[Vector4i(x,front-1,x,front)]=true
			if (id+x)%6!=0: edges[Vector4i(x,back-1,x,back)]=true
		for z in range(back,front):
			for x in [left,right]:
				if (z+id+x)%7!=0: edges[Vector4i(x-1,z,x,z)]=true
	return edges
