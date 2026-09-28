extends RefCounted
## Shapes of the map's rivers, shared by the map generator (gameplay water tiles), the
## terrain (banks and valleys) and the water field (the visual continuation beyond the
## map). Pure functions of tile rows and world positions; no state.

## Last (east) water column of the floodplain river on tile row y. The east bank keeps
## the original course; rows beyond the map continue the same curves into the hills.
## Across the northern strip the river swings west into a bend (north_bend).
static func main_right(y:int) -> int:
	if y<0: return 26-roundi(sin(float(y)*0.12)*1.5-north_bend(y))
	if y>99: return main_right(99)-roundi(sin((y-99.5)*0.12)*1.5)
	return 26+roundi(sin(y*0.075)*5)

## Water columns of the floodplain river on tile row y: wide where the channel swings
## west into its outer bank, narrow at the opposite bends, and exactly four (bridgeable)
## around the starting bridge and the river fishing site.
static func main_width(y:int) -> int:
	return clampi(roundi(_main_width(float(y))),3,7)

## First (west) water column of the floodplain river on tile row y. A row never sticks
## out past both of its neighbours, so the bank has no one-tile notches or spurs.
static func main_left(y:int) -> int:
	var here:=_main_left(y)
	var neighbours:=Vector2i(_main_left(y-1),_main_left(y+1))
	return mini(clampi(here,mini(neighbours.x,neighbours.y),maxi(neighbours.x,neighbours.y)),main_right(y)-2)

static func _main_left(y:int) -> int:
	return main_right(y)-main_width(y)+1

static func main_span(y:int) -> Vector2i:
	return Vector2i(main_left(y),main_right(y))

static func _main_width(y:float) -> float:
	var width:=4.5-1.7*sin(y*0.075)+0.8*sin(y*0.23+1.7)
	# The northern bend widens over its point bar.
	if y<0.0 and y>-26.0: width+=1.6*pow(sin(PI*(y+26.0)/26.0),2.0)
	return lerpf(width,4.0,1.0-smoothstep(6.0,13.0,absf(y-50.0)))

## Centre (world x, metres) of the floodplain river at world z, following the same
## curves without the tiles' one-column steps; valleys and scenery banks use it.
static func main_centre(z:float) -> float:
	var y:=z*0.5-0.5
	var east:float # east edge of the water, in tiles
	if y<0.0: east=27.0-sin(y*0.12)*1.5+north_bend(y)
	elif y>99.0: east=main_right(99)+1.0-sin((y-99.5)*0.12)*1.5
	else: east=27.0+sin(y*0.075)*5.0
	return east*2.0-main_half_width(z)

## The northern strip's bend (tiles, negative is west): the river leaves the original
## course below the strip's north edge, swings up to 7 tiles west into a cut bank and
## returns by the map's original north edge (row 0). 0 outside rows -26..0.
static func north_bend(y:float) -> float:
	if y>=0.0 or y<=-26.0: return 0.0
	var t:=(y+26.0)/26.0
	return -8.5*pow(sin(PI*t),2.0)*(1.0+0.15*sin(TAU*t))

## Height (m) of the old terrace the bend cuts into on its west (outer) bank: up to
## 2 m at the apex, in half-metre steps, falling away toward both ends of the bend.
static func north_cut_bank(y:int) -> float:
	var swing:=-north_bend(float(y))/8.5
	return floorf(clampf((swing-0.25)/0.6,0.0,1.0)*4.0+0.0001)*0.5

## Half the water width (metres) of the floodplain river at world z, without tile steps.
static func main_half_width(z:float) -> float:
	return clampf(_main_width(z*0.5-0.5),3.0,7.0)

## The western river: a steep reach down the annex's upland, 3° on average (5.24 m over
## the annex's 100 m), leaving the map at the floodplain level. Its water falls in steps:
## nearly flat pools, and between them drops of at least half a metre that take the rest
## of the fall. North of the annex it climbs into the hills the same way.
const WEST_TOP_LEVEL:=5.12 # water surface where it enters the annex (world z 100 m)
const WEST_SLOPE:=0.0524 # tan 3°
const WEST_FIRST_Z:=100.0
const WEST_LAST_Z:=200.0
## Drops inside the annex: start z (m), length (m), drop (m). None is under WEST_MIN_DROP;
## the pools between them fall what is left, 0.25% (real pools fall well under 1%).
const WEST_RAPIDS:=[Vector3(118.0,4.0,1.1),Vector3(141.0,1.5,1.2),Vector3(166.0,3.0,1.4),Vector3(193.0,3.5,1.32)]
const WEST_MIN_DROP:=0.5
## Rapids (by start z) drawn with a quarter-metre surface (rapid_detail.gd). The exit
## cascade is the first, as a test piece before the others follow.
const WEST_DETAILED:=[193.0]
## North of the annex a drop every 20-28 m, each over 2.5 m.
const WEST_NORTH_SPACING:=24.0
const WEST_NORTH_DROP_LENGTH:=2.5
## The valley the gorge is cut into keeps the river's earlier even profile (3% pools
## between short steeper reaches), so banks and walking heights stay where they were:
## the gorge is shallower above each drop and deeper below it.
const WEST_VALLEY_STEPS:=[Vector3(118.0,6.0,0.7),Vector3(141.0,5.0,0.6),Vector3(166.0,7.0,0.8),Vector3(193.0,7.0,0.9)]
## The lowest a bank stands over the water: the gravel beaches.
const WEST_LOW_BANK:=0.45
## Low east banks (z from, z to) where the gorge opens onto gravel beaches.
const WEST_BEACHES:=[Vector2(146.0,156.0),Vector2(176.0,188.0)]
const FLOODPLAIN_LEVEL:=-0.12

static func west_centre(z:float) -> float:
	return -84.0+5.0*sin((z-100.0)*0.05)

static func west_half_width(z:float) -> float:
	return 5.6+1.1*sin(z*0.09+0.4)

## Water columns of the western river on tile row y.
static func west_span(y:int) -> Vector2i:
	var z:=y*2.0+1.0
	var centre:=west_centre(z)
	var half:=west_half_width(z)
	return Vector2i(roundi((centre-half)*0.5),roundi((centre+half)*0.5)-1)

## Water surface (m) of the western river at world z.
static func west_level(z:float) -> float:
	if z<WEST_FIRST_Z: return _west_north_level(WEST_FIRST_Z-z)
	return _west_stepped(z,WEST_RAPIDS)

## Height (m) of the valley floor the gorge is cut into, at world z: the reference for
## the banks, which stand above it by their freeboard.
static func west_valley_level(z:float) -> float:
	if z<=WEST_FIRST_Z: return WEST_TOP_LEVEL+WEST_SLOPE*(WEST_FIRST_Z-z)
	return _west_stepped(z,WEST_VALLEY_STEPS)

## The pools' fall per metre: what the drops leave of the annex's 5.24 m.
static func west_pool_slope() -> float:
	return _pool_slope(WEST_RAPIDS)

static func _pool_slope(steps:Array) -> float:
	var length:=0.0
	var dropped:=0.0
	for step in steps:
		length+=step.y
		dropped+=step.z
	return (WEST_TOP_LEVEL-FLOODPLAIN_LEVEL-dropped)/(WEST_LAST_Z-WEST_FIRST_Z-length)

## Down the annex from the top level to the floodplain through `steps` (start z, length,
## drop), falling evenly between them.
static func _west_stepped(z:float,steps:Array) -> float:
	if z<=WEST_FIRST_Z: return WEST_TOP_LEVEL
	if z>=WEST_LAST_Z: return FLOODPLAIN_LEVEL
	var pool_slope:=_pool_slope(steps)
	var drop:=0.0
	var reached:=WEST_FIRST_Z
	for step in steps:
		drop+=pool_slope*maxf(0.0,minf(z,step.x)-reached)
		reached=maxf(reached,minf(z,step.x))
		if z>step.x:
			drop+=step.z*smoothstep(0.0,1.0,(minf(z,step.x+step.y)-step.x)/step.y)
			reached=maxf(reached,minf(z,step.x+step.y))
	drop+=pool_slope*maxf(0.0,z-reached)
	return WEST_TOP_LEVEL-drop

## North of the annex, `upstream` metres above it: pools at the annex's pool slope and a
## drop in the middle of every 20-28 m, sized so the river still climbs 3° on average.
static func _west_north_level(upstream:float) -> float:
	var pool_slope:=west_pool_slope()
	var level:=WEST_TOP_LEVEL+pool_slope*upstream
	var reached:=0.0
	var k:=0
	while reached<upstream:
		var spacing:=WEST_NORTH_SPACING+4.0*sin(k*2.3+0.7)
		var foot:=reached+spacing*0.5
		if upstream<=foot: break
		level+=spacing*(WEST_SLOPE-pool_slope)*smoothstep(0.0,1.0,(upstream-foot)/WEST_NORTH_DROP_LENGTH)
		reached+=spacing
		k+=1
	return level

## 1 inside a rapid of the western river, easing off over a few metres either side.
static func west_rapid(z:float) -> float:
	var amount:=0.0
	for rapid in WEST_RAPIDS:
		amount=maxf(amount,smoothstep(rapid.x-3.0,rapid.x+1.0,z)*(1.0-smoothstep(rapid.x+rapid.y-1.0,rapid.x+rapid.y+4.0,z)))
	return amount

## 1 in the plunge pool just below a rapid, fading over the next 10 m or so.
static func west_plunge(z:float) -> float:
	var amount:=0.0
	for rapid in WEST_RAPIDS:
		var end:float=rapid.x+rapid.y
		amount=maxf(amount,smoothstep(end-2.0,end+1.5,z)*(1.0-smoothstep(end+3.0,end+12.0,z)))
	return amount

## 1 where a pool shallows into its tail, over the last 8 m before a rapid.
static func west_tailout(z:float) -> float:
	var amount:=0.0
	for rapid in WEST_RAPIDS:
		amount=maxf(amount,smoothstep(rapid.x-9.0,rapid.x-2.0,z)*(1.0-smoothstep(rapid.x-1.0,rapid.x+1.0,z)))
	return amount

## 1 on the gravel beaches of the east bank, 0 along the gorge.
static func west_beach(z:float) -> float:
	var amount:=0.0
	for beach in WEST_BEACHES:
		amount=maxf(amount,smoothstep(beach.x-14.0,beach.x,z)*(1.0-smoothstep(beach.y,beach.y+14.0,z)))
	return amount

## Height of each bank above the water: a gorge 1.6-4 m deep whose east side opens
## onto the beaches. The rims rise and fall every 15-30 m, never faster than half a
## metre per tile, so walking along them stays possible.
static func west_east_freeboard(z:float) -> float:
	return lerpf(2.6+0.8*sin(z*0.083+0.6)+0.35*sin(z*0.23+1.9)+0.2*sin(z*0.41+0.3),WEST_LOW_BANK,west_beach(z))

static func west_west_freeboard(z:float) -> float:
	return 2.4+0.6*sin(z*0.11)+0.3*sin(z*0.27+2.2)+0.15*sin(z*0.47+1.3)

## Ground height (m) of the western upland at world (x, z), before the river is cut
## into it: level with the west bank top on the west side; on the east side a flat rim
## WEST_RIM wide, then an even slope down to the floodplain at x = WEST_UPLAND_EAST.
## Banks stand their freeboard above the valley floor and never less than WEST_LOW_BANK
## above the water, which lies above the valley floor just upstream of each drop.
const WEST_UPLAND_EAST:=-24.0
const WEST_RIM:=4.0
static func west_upland(x:float,z:float) -> float:
	var valley:=west_valley_level(z)
	var water:=west_level(z)+WEST_LOW_BANK
	var centre:=west_centre(z)
	if x<=centre: return maxf(0.0,maxf(valley+west_west_freeboard(z),water))
	var rim:=centre+west_half_width(z)+WEST_RIM
	var t:=clampf((x-rim)/(WEST_UPLAND_EAST-rim),0.0,1.0)
	return maxf(0.0,maxf(valley+west_east_freeboard(z),water)*(1.0-t))

## Candidate dam sites for a future water simulation: in each stretch of gorge with
## banks at least 1.8 m above the water on both sides (no rapids, no beaches), the point
## where the crest would be shortest. Each entry: z (m), crest length (m), greatest dam
## height (m).
static func west_dam_sites() -> Array[Vector3]:
	var sites:Array[Vector3]=[]
	var best:=Vector3.ZERO
	var z:=WEST_FIRST_Z+2.0
	while z<=WEST_LAST_Z:
		var height:=minf(west_east_freeboard(z),west_west_freeboard(z))+west_valley_level(z)-west_level(z)
		var gorge:=z<WEST_LAST_Z-2.0 and height>=1.8 and west_rapid(z)<0.05 and west_beach(z)<0.05
		if gorge:
			var site:=Vector3(z,west_half_width(z)*2.0,height)
			if best==Vector3.ZERO or site.y<best.y: best=site
		elif best!=Vector3.ZERO:
			sites.append(best)
			best=Vector3.ZERO
		z+=2.0
	return sites

## The large concrete bridge across the gorge: the tile rows it covers (its deck is three
## tiles, 6 m, wide), running from the west strip to the east upland, one bank tile beyond
## the water at each end. Its deck sits level with the higher bank at its ends. A fixed
## landmark; damaged and broken states come later.
const WEST_BRIDGE_FIRST_ROW:=53
const WEST_BRIDGE_ROWS:=3

static func west_bridge_rect() -> Rect2i:
	var lo:=999
	var hi:=-999
	for y in range(WEST_BRIDGE_FIRST_ROW,WEST_BRIDGE_FIRST_ROW+WEST_BRIDGE_ROWS):
		var span:=west_span(y)
		lo=mini(lo,span.x-1)
		hi=maxi(hi,span.y+1)
	return Rect2i(lo,WEST_BRIDGE_FIRST_ROW,hi-lo+1,WEST_BRIDGE_ROWS)

## The concrete bridge's two piers, at a third and two thirds of the water under it:
## centre (x, z) in metres and the pier's length along the current (m), cutwaters
## included. The piers are 1.1 m wide.
const WEST_PIER_WIDTH:=1.1
static func west_bridge_piers() -> Array[Vector3]:
	var rect:=west_bridge_rect()
	var water_x0:=9999.0
	var water_x1:=-9999.0
	for y in range(rect.position.y,rect.end.y):
		var span:=west_span(y)
		water_x0=minf(water_x0,span.x*2.0)
		water_x1=maxf(water_x1,(span.y+1)*2.0)
	var mid_z:=(rect.position.y+rect.end.y)*1.0
	var length:=rect.size.y*2.0-1.4+1.1
	var piers:Array[Vector3]=[]
	for f in [1.0/3.0,2.0/3.0]:
		piers.append(Vector3(lerpf(water_x0,water_x1,f),mid_z,length))
	return piers

## 1 under the concrete bridge and for a few metres either side, fading out: the banks
## there are kept clear so its piers stand in open water.
static func west_bridge_nearby(z:float) -> float:
	var rect:=west_bridge_rect()
	var gap:=maxf(maxf(rect.position.y*2.0-z,z-rect.end.y*2.0),0.0)
	return 1.0-smoothstep(2.0,5.0,gap)

static func west_bridge_deck() -> float:
	var rect:=west_bridge_rect()
	var deck:=0.0
	for y in range(rect.position.y,rect.end.y):
		for x in [rect.position.x,rect.end.x-1]:
			deck=maxf(deck,roundf(west_upland(x*2.0+1.0,y*2.0+1.0)/0.5)*0.5)
	return deck

## Coves cut into the east bank, by the tile row of their bay: a path down from the upland
## at half a metre per tile to a landing just above the water, a small bay, and a fishing
## spot on the landing upstream of the bay.
const WEST_COVE_ROWS:=[51,66,81]

## The bay: the first tile east of the river on the cove's row, made water.
static func west_cove_bay(row:int) -> Vector2i:
	return Vector2i(west_span(row).y+1,row)

## The fishing spot: the landing tile upstream of the bay.
static func west_cove_fishing(row:int) -> Vector2i:
	return Vector2i(west_span(row-1).y+1,row-1)

## 1 within a few metres of a cove's bay (its row and the rows beside it), fading out.
static func west_cove_nearby(z:float) -> float:
	var amount:=0.0
	for row in WEST_COVE_ROWS:
		amount=maxf(amount,1.0-smoothstep(3.0,6.0,absf(z-(row*2.0+1.0))))
	return amount

## Tiles of a cove's path, from the landing up to where it meets the upland.
static func west_cove_path(row:int) -> Rect2i:
	var start:=west_span(row).y+1
	var length:=1
	while length<16:
		var tile:=Vector2i(start+length,row)
		if west_cove_height(tile)>=roundf(west_upland(tile.x*2.0+1.0,tile.y*2.0+1.0)/0.5)*0.5: break
		length+=1
	return Rect2i(start,row-1,length+1,3)

## Height (m) of a cove's path at a tile, or INF outside every cove. The path is three
## tiles wide and meets the upland where it rises above the ground.
static func west_cove_height(tile:Vector2i) -> float:
	for row in WEST_COVE_ROWS:
		if tile.y<row-1 or tile.y>row+1: continue
		var landing:=west_span(tile.y).y+(2 if tile.y==row else 1)
		if tile.x<landing: continue
		var bottom:=ceilf((west_level(row*2.0+1.0)+0.15)/0.5)*0.5
		return bottom+0.5*(tile.x-landing)
	return INF
