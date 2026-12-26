extends RefCounted
## Authoritative half-metre heights at centres of the existing 2m cells.
const STEP:=0.5
const Extent=preload("res://scripts/world_extent.gd")
const RiverCourse=preload("res://scripts/river_course.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
const HILLS=[
	{"name":"Northwest knoll","center":Vector2(9,10),"radius":Vector2(7,7),"height":2.0},
	{"name":"Northeast ridge","center":Vector2(79,18),"radius":Vector2(15,13),"height":4.0},
	{"name":"Southeast bluff","center":Vector2(87,86),"radius":Vector2(11,10),"height":3.0},
	{"name":"Western high hill","center":Vector2(-25,73),"radius":Vector2(20,18),"height":6.0}
]
static func generate(world) -> Dictionary:
	var result: Dictionary={}
	for hill in HILLS:
		for z in range(floori(hill.center.y-hill.radius.y),ceili(hill.center.y+hill.radius.y)+1):
			for x in range(floori(hill.center.x-hill.radius.x),ceili(hill.center.x+hill.radius.x)+1):
				var tile:=Vector2i(x,z)
				if not world.navigation.region.has_point(tile) or (x<0 and z<50): continue
				var radius: float=((Vector2(tile)-hill.center)/hill.radius).length()
				var h: float=floorf(clampf((1.0-radius)/0.78,0,1)*hill.height/STEP+0.00001)*STEP
				# Exposed east face: reach the bluff by its other, ramped sides.
				if hill.name=="Southeast bluff" and x>=92 and z>=79 and z<=92: h=0
				if Rect2i(37,36,29,28).has_point(tile) or Rect2i(66,47,11,11).has_point(tile): h=0
				# Hills flatten beside the floodplain river and pond; the western river
				# runs in a gorge cut into the upland instead.
				for dz in range(-2,3):
					for dx in range(-2,3):
						if world.water_tiles.has(tile+Vector2i(dx,dz)) and _floodplain(world,tile+Vector2i(dx,dz)): h=0
				for building in world.buildings:
					var pad:=Rect2(Vector2(building.tile)-Vector2.ONE*2,Vector2(building.footprint())+Vector2.ONE*4)
					var distance:=Vector2(tile).distance_to(Vector2(tile).clamp(pad.position,pad.end))
					h=minf(h,floorf(distance)*STEP)
				if h>0: result[tile]=maxf(float(result.get(tile,0)),h)
	# The northern bend cuts into an old terrace on its outer (west) bank: a cliff up to
	# 2 m over the water, the terrace flat for three tiles behind it, then falling to the
	# floodplain half a metre per tile.
	for z in range(-25,0):
		var cliff:=RiverCourse.north_cut_bank(z)
		if cliff<=0.0: continue
		var edge:=RiverCourse.main_span(z).x
		for x in range(maxi(edge-8,0),edge):
			var h:=maxf(0.0,cliff-maxf(0.0,float(edge-3-x))*STEP)
			if h>0.0: result[Vector2i(x,z)]=maxf(float(result.get(Vector2i(x,z),0.0)),h)
	# The northern backswamp lies in a hollow ringed by a low rise.
	for z in range(NorthSwamp.RECT.position.y,NorthSwamp.RECT.end.y):
		for x in range(NorthSwamp.RECT.position.x,NorthSwamp.RECT.end.x):
			var h:=NorthSwamp.rim_height(Vector2i(x,z))
			if h>0.0: result[Vector2i(x,z)]=maxf(float(result.get(Vector2i(x,z),0.0)),h)
	# The western upland: banks above the western river, falling east to the floodplain.
	# Its water tiles keep the upland height too; the terrain mesh cuts the channel.
	for z in range(50,100):
		for x in range(-50,0):
			var tile:=Vector2i(x,z)
			# Rounded, not floored: beach banks land 0.2-0.7 m above the water.
			var h:float=roundf(RiverCourse.west_upland(x*2.0+1.0,z*2.0+1.0)/STEP)*STEP
			# Coves: paths cut down the bank to a landing just above the water.
			h=minf(h,RiverCourse.west_cove_height(tile))
			for building in world.buildings:
				var pad:=Rect2(Vector2(building.tile)-Vector2.ONE*2,Vector2(building.footprint())+Vector2.ONE*4)
				var distance:=Vector2(tile).distance_to(Vector2(tile).clamp(pad.position,pad.end))
				h=minf(h,floorf(distance)*STEP)
			if h>0: result[tile]=maxf(float(result.get(tile,0)),h)
	grade_west_bank(result)
	if world.navigation.expanded: extend_headwaters(result)
	# Leave the G4 approach on the east bank level through its first
	# builder tile. Blend the cut back into the upland in half-metre steps.
	var crossing := preload("res://scripts/outer_rivers.gd")
	var bank := crossing.WEST.x+1+crossing.WEST_WIDTH
	var road: Dictionary = Definitions.Catalog.index("buildings").bridge_g4
	var edge := bank+ceili(road.bank_reach_m/Definitions.TILE_SIZE)
	var last := crossing.WEST.y+2*int(road.lanes)-1
	for y in range(crossing.WEST.y-6,last+7):
		for x in range(bank,edge+15):
			var cell := Vector2i(x,y)
			if not result.has(cell) or world.water_tiles.has(cell): continue
			var cut := maxf(0.0,x-edge)*STEP+absf(y-clampi(y,crossing.WEST.y,last))*STEP
			if cut==0: result.erase(cell)
			else: result[cell]=minf(result[cell],cut)
	# The concrete bridge's deck is the walking height across its whole footprint.
	var bridge:=RiverCourse.west_bridge_rect()
	var deck:=RiverCourse.west_bridge_deck()
	for z in range(bridge.position.y,bridge.end.y):
		for x in range(bridge.position.x,bridge.end.x): result[Vector2i(x,z)]=deck
	# Its approaches climb to the deck half a metre per tile where a bank lies lower.
	for z in range(bridge.position.y,bridge.end.y):
		for side in [-1,1]:
			var x:int=bridge.position.x-1 if side<0 else bridge.end.x
			for k in range(4):
				var tile:=Vector2i(x+side*k,z)
				var ramp:=deck-STEP*float(k+1)
				if ramp>float(result.get(tile,0.0)): result[tile]=ramp
	return result
## Floodplain water: the main map's river and pond, level with the camp. The western
## river's last pool lies at the same level but in the annex's gorge.
static func _floodplain(world,tile:Vector2i) -> bool:
	return tile.x>=0 and (not world.has_method("water_level") or world.water_level(tile)<=RiverCourse.FLOODPLAIN_LEVEL+0.01)
static func level(heights: Dictionary,tile: Vector2i) -> float:
	if Extent.CORE.has_point(tile) or heights.has(tile): return float(heights.get(tile,0.0))
	return Extent.level(tile)
static func height_at(heights: Dictionary,point: Vector3) -> float:
	if heights.is_empty() and Extent.CORE.has_point(Vector2i(floori(point.x/2.0),floori(point.z/2.0))): return 0.0
	var grid:=Vector2(point.x,point.z)/2.0-Vector2(0.5,0.5)
	var base:=Vector2i(floori(grid.x),floori(grid.y))
	var f:=grid-Vector2(base)
	return lerpf(lerpf(level(heights,base),level(heights,base+Vector2i.RIGHT),f.x),lerpf(level(heights,base+Vector2i.DOWN),level(heights,base+Vector2i.ONE),f.x),f.y)
static func edge_allowed(heights: Dictionary,a: Vector2i,b: Vector2i) -> bool:
	var delta:=b-a
	if absi(delta.x)>1 or absi(delta.y)>1: return false
	if not Extent.connected(a,b): return false
	if absf(level(heights,a)-level(heights,b))>STEP+0.00001: return false
	if delta.x!=0 and delta.y!=0:
		for middle in [Vector2i(a.x,b.y),Vector2i(b.x,a.y)]:
			if not Extent.connected(a,middle) or not Extent.connected(middle,b): return false
			if absf(level(heights,a)-level(heights,middle))>STEP+0.00001 or absf(level(heights,b)-level(heights,middle))>STEP+0.00001: return false
	return true
static func encode(heights: Dictionary) -> Array:
	var result: Array=[]
	for tile in heights: result.append([tile.x,tile.y,heights[tile]])
	return result
static func decode(value: Variant,region: Rect2i) -> Dictionary:
	var result: Dictionary={}
	for row in DataSchema.array(value):
		if not row is Array or row.size()!=3: continue
		var tile:=Vector2i(int(DataSchema.number(row[0])),int(DataSchema.number(row[1])))
		# Outer building pads can be well above the original valley's 32 m ceiling.
		var h:=snappedf(clampf(DataSchema.number(row[2]),0,32 if Extent.CORE.has_point(tile) else 500),STEP)
		if region.has_point(tile) and (h>0 or not Extent.CORE.has_point(tile)): result[tile]=h
	return result
static func _pick_height(heights:Dictionary,point:Vector3,relief:Callable) -> float:
	var base:=height_at(heights,point)
	if relief.is_valid(): base=relief.call(point,base)
	return maxf(Extent.SEA_LEVEL,base)

static func raycast(heights: Dictionary,origin: Vector3,direction: Vector3,relief:Callable=Callable()) -> Variant:
	var previous:=origin
	var above:=previous.y-_pick_height(heights,previous,relief)
	var distance:=0.0
	while distance<3600.0:
		distance+=clampf(above*0.075,1.0,15.0)
		var point:=origin+direction*distance
		var next_above:=point.y-_pick_height(heights,point,relief)
		if above>=0 and next_above<=0:
			var lo:=previous
			var hi:=point
			for _j in range(12):
				var mid: Vector3=(lo+hi)*0.5
				if mid.y>_pick_height(heights,mid,relief): lo=mid
				else: hi=mid
			return (lo+hi)*0.5
		previous=point
		above=next_above
	return null

# The upstream rapids used to sit in scenery outside the playable valley.
# Give their banks real heights now that people can approach them from either
# side. Stop before the broad western channel, and leave the old valley alone.
static func extend_headwaters(heights:Dictionary) -> void:
	for y in range(-110,50):
		var z:=y*2.0+1.0
		var taper:=smoothstep(-110.0,-81.0,y)
		for x in range(-65,-11):
			var h:=RiverCourse.west_upland(x*2.0+1.0,z)
			h*=taper*smoothstep(-65.0,-50.0,x)
			h=snappedf(h,STEP)
			if h>0.0: heights[Vector2i(x,y)]=h

# Join the former western edge to the new floodplain at a walkable grade.
static func grade_west_bank(heights: Dictionary) -> void:
	for y in range(50,100):
		var h := float(heights.get(Vector2i(-50,y),0))
		for i in range(1,17):
			if h <= i*STEP: break
			heights[Vector2i(-50-i,y)] = h-i*STEP
