extends RefCounted
## Tile-space centreline runs. Each vector gives the north-west corner,
## length (negative for a north-south run) and number of 4 m lanes.
const LANES := [1,2,4,6]
const ORIGIN:=Vector2i(-125,130)
const RUNS := [
	Vector4i(0,44,120,6),Vector4i(76,-2,-120,4),
	Vector4i(32,0,44,1),Vector4i(76,-6,38,2),Vector4i(110,-30,-24,2),
	Vector4i(32,0,-118,2),Vector4i(0,12,76,2),
	Vector4i(0,68,76,2),Vector4i(0,86,76,1),
	Vector4i(84,80,36,2),Vector4i(0,111,120,2),
]
const DRIVEWAYS := [Vector2i(13,17),Vector2i(55,59),Vector2i(100,105)]
# Forecourts include an entrance throat at the street. Loading aprons
# stay clear of parked vehicles and paint.
const PARKING:=[
	Rect2i(4,34,26,10),Rect2i(38,34,36,10),Rect2i(87,35,30,9),
	Rect2i(3,101,27,10),Rect2i(38,101,36,10),
	Rect2i(86,101,13,10),Rect2i(101,101,8,10),
]
const APRONS:=[Rect2i(86,71,32,9),Rect2i(111,100,8,11)]
# Occupied footprints are shared by the renderer and pathfinder.
# Stable salvage ID, occupied tiles, vehicle class and open side for loading.
const WRECKS:={
	60:[Rect2i(21,45,3,2),"car",Vector2i.DOWN],
	61:[Rect2i(25,46,3,2),"pickup",Vector2i.DOWN],
	62:[Rect2i(44,53,3,2),"car",Vector2i.UP],
	63:[Rect2i(63,45,3,2),"pickup",Vector2i.DOWN],
	64:[Rect2i(89,51,8,2),"lorry",Vector2i.DOWN],
	65:[Rect2i(111,45,3,2),"car",Vector2i.DOWN],
	66:[Rect2i(78,25,2,3),"car",Vector2i.RIGHT],
	67:[Rect2i(82,61,2,8),"lorry",Vector2i.LEFT],
	68:[Rect2i(76,89,2,3),"pickup",Vector2i.RIGHT],
	69:[Rect2i(34,73,2,3),"car",Vector2i.LEFT],
	70:[Rect2i(8,68,3,2),"car",Vector2i.DOWN],
	71:[Rect2i(54,70,3,2),"pickup",Vector2i.UP],
	72:[Rect2i(14,113,3,2),"car",Vector2i.UP],
	73:[Rect2i(91,80,8,2),"lorry",Vector2i.DOWN],
	74:[Rect2i(63,12,3,2),"car",Vector2i.DOWN],
	75:[Rect2i(9,34,2,3),"car",Vector2i.RIGHT],
	76:[Rect2i(22,39,2,3),"pickup",Vector2i.LEFT],
	77:[Rect2i(44,34,2,3),"car",Vector2i.LEFT],
	78:[Rect2i(88,101,2,3),"car",Vector2i.RIGHT],
	79:[Rect2i(65,106,2,3),"pickup",Vector2i.LEFT],
}
const CRATERS:=[
	Rect2i(6,51,3,3),Rect2i(48,45,3,3),Rect2i(98,53,2,2),
	Rect2i(80,33,3,3),Rect2i(33,19,2,2),Rect2i(20,70,2,2),
	Rect2i(57,111,2,2),Rect2i(109,82,2,2),Rect2i(77,97,3,3),
]

static func global_rect(rect:Rect2i) -> Rect2i:
	return Rect2i(rect.position+ORIGIN,rect.size)

static func obstacles() -> Array[Rect2i]:
	var result:Array[Rect2i]=[]
	for wreck in WRECKS.values(): result.append(global_rect(wreck[0]))
	for rect in CRATERS: result.append(global_rect(rect))
	return result

static func area(run: Vector4i) -> Rect2i:
	var span:=absi(run.z)
	var width:=2*run.w
	var offset:=ORIGIN if run in RUNS else Vector2i.ZERO
	return Rect2i(run.x+offset.x,run.y+offset.y,span if run.z>0 else width,width if run.z>0 else span)

static func regions(runs:=RUNS) -> Array[Rect2i]:
	var result:Array[Rect2i]=[]
	for run in runs: result.append(area(run))
	return result

# Split the longer through street at a side turning. At crossings only the
# east-west run owns the unmarked square so no two asphalt surfaces overlap.
static func pieces(runs:=RUNS) -> Array:
	var result:=[]
	for run in runs:
		var block:=area(run)
		var axis:=0 if run.z>0 else 1
		var from:=block.position[axis]
		var until:=block.end[axis]
		var cuts:=[]
		for other in runs:
			if signi(other.z)==signi(run.z): continue
			var cross_street:=area(other)
			if not Rect2(block).intersects(Rect2(cross_street),true): continue
			var a:=maxi(from,cross_street.position[axis])
			var b:=mini(until,cross_street.end[axis])
			if a<b: cuts.append(Vector3i(a,b,int(axis==1 and block.intersects(cross_street))))
		if run.w==6 and runs==RUNS:
			for gap in DRIVEWAYS: cuts.append(Vector3i(ORIGIN.x+gap.x,ORIGIN.x+gap.y,0))
		cuts.sort_custom(func(a,b): return a.x<b.x)
		cuts.append(Vector3i(until,until,1))
		for c in cuts:
			if c.y<=from: continue
			if c.x>from: result.append(_piece(run,axis,from,c.x,run.w))
			if c.z==0: result.append(_piece(run,axis,maxi(from,c.x),c.y,0))
			from=c.y
	return result

static func _piece(run:Vector4i,axis:int,start:int,finish:int,lanes:int) -> Dictionary:
	var rect:=area(run)
	rect.position[axis]=start
	rect.size[axis]=finish-start
	return {"area":rect,"axis":axis,"lanes":lanes}

# A raised central strip blocks the shared edge, never either adjacent lane.
static func add_medians(edges:Dictionary) -> void:
	for part in pieces():
		if part.lanes!=6: continue
		var rect:Rect2i=part.area
		var y:=rect.position.y+6
		for x in range(rect.position.x,rect.end.x):
			edges[Vector4i(x,y-1,x,y)]=true

static func overlaps(rect:Rect2i) -> bool:
	for court in PARKING+APRONS:
		if rect.intersects(global_rect(court)): return true
	for run in RUNS:
		if rect.intersects(area(run)): return true
	return false

# Follow the middle of a lane on straight through runs. Keep destinations,
# turns and transitions to unpaved land on their actual navigation cells.
static func align_vehicles(path:PackedVector3Array,world) -> void:
	if path.size()<3: return
	var original:=path.duplicate()
	for i in range(1,path.size()-1):
		var tile:=Definitions.world_tile(path[i])
		if tile.y<100 or tile.x>=0: continue
		var before:=Definitions.world_tile(original[i-1])
		var after:=Definitions.world_tile(path[i+1])
		for run in RUNS:
			var r:=area(run)
			if not r.has_point(tile): continue
			var across:=1 if run.z>0 else 0
			if before[across]!=tile[across] or after[across]!=tile[across]: continue
			var lane:=floori((tile[across]-r.position[across])*.5)
			# A wreck or crater can occupy just one half of a lane.
			var adjacent:=tile
			adjacent[across]=r.position[across]+2*lane+1-int((tile[across]-r.position[across])%2)
			if not world.walkable(adjacent): break
			var centre:=(r.position[across]+2*lane+1)*Definitions.TILE_SIZE
			if across==0: path[i].x=centre
			else: path[i].z=centre
			break
