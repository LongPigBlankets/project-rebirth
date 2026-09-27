extends RefCounted
## Shapes of the map's rivers, shared by the map generator (gameplay water tiles), the
## terrain (banks and valleys) and the water field (the visual continuation beyond the
## map). Pure functions of tile rows and world positions; no state.

## Last (east) water column of the floodplain river on tile row y. The east bank keeps
## the original course; rows beyond the map continue the same curves into the hills.
static func main_right(y:int) -> int:
	if y<0: return 26-roundi(sin(float(y)*0.12)*1.5)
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
	return lerpf(width,4.0,1.0-smoothstep(6.0,13.0,absf(y-50.0)))

## Centre (world x, metres) of the floodplain river at world z, following the same
## curves without the tiles' one-column steps; valleys and scenery banks use it.
static func main_centre(z:float) -> float:
	var y:=z*0.5-0.5
	var east:float # east edge of the water, in tiles
	if y<0.0: east=27.0-sin(y*0.12)*1.5
	elif y>99.0: east=main_right(99)+1.0-sin((y-99.5)*0.12)*1.5
	else: east=27.0+sin(y*0.075)*5.0
	return east*2.0-main_half_width(z)

## Half the water width (metres) of the floodplain river at world z, without tile steps.
static func main_half_width(z:float) -> float:
	return clampf(_main_width(z*0.5-0.5),3.0,7.0)

## The western river: a steep reach down the annex's upland, 3° on average (5.24 m over
## the annex's 100 m), falling through pools and four rapids and leaving the map at the
## floodplain level. North of the annex it keeps climbing into the hills.
const WEST_TOP_LEVEL:=5.12 # water surface where it enters the annex (world z 100 m)
const WEST_SLOPE:=0.0524 # tan 3°
const WEST_FIRST_Z:=100.0
const WEST_LAST_Z:=200.0
## Rapids inside the annex: start z (m), length (m), drop (m).
const WEST_RAPIDS:=[Vector3(118.0,6.0,0.7),Vector3(141.0,5.0,0.6),Vector3(166.0,7.0,0.8),Vector3(193.0,7.0,0.9)]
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
	if z<=WEST_FIRST_Z: return WEST_TOP_LEVEL+WEST_SLOPE*(WEST_FIRST_Z-z)
	if z>=WEST_LAST_Z: return FLOODPLAIN_LEVEL
	var rapid_drop:=0.0
	var rapid_length:=0.0
	for rapid in WEST_RAPIDS:
		rapid_length+=rapid.y
		rapid_drop+=rapid.z
	var fall:=WEST_TOP_LEVEL-FLOODPLAIN_LEVEL
	var pool_slope:=(fall-rapid_drop)/(WEST_LAST_Z-WEST_FIRST_Z-rapid_length)
	var drop:=0.0
	var reached:=WEST_FIRST_Z
	for rapid in WEST_RAPIDS:
		drop+=pool_slope*maxf(0.0,minf(z,rapid.x)-reached)
		reached=maxf(reached,minf(z,rapid.x))
		if z>rapid.x:
			drop+=rapid.z*smoothstep(0.0,1.0,(minf(z,rapid.x+rapid.y)-rapid.x)/rapid.y)
			reached=maxf(reached,minf(z,rapid.x+rapid.y))
	drop+=pool_slope*maxf(0.0,z-reached)
	return WEST_TOP_LEVEL-drop

## 1 inside a rapid of the western river, easing off over a few metres either side.
static func west_rapid(z:float) -> float:
	var amount:=0.0
	for rapid in WEST_RAPIDS:
		amount=maxf(amount,smoothstep(rapid.x-3.0,rapid.x+1.0,z)*(1.0-smoothstep(rapid.x+rapid.y-1.0,rapid.x+rapid.y+4.0,z)))
	return amount

## 1 on the gravel beaches of the east bank, 0 along the gorge.
static func west_beach(z:float) -> float:
	var amount:=0.0
	for beach in WEST_BEACHES:
		amount=maxf(amount,smoothstep(beach.x-14.0,beach.x,z)*(1.0-smoothstep(beach.y,beach.y+14.0,z)))
	return amount

## Height of each bank above the water: a gorge 2-3.5 m deep whose east side opens
## onto the beaches.
static func west_east_freeboard(z:float) -> float:
	return lerpf(2.6+0.8*sin(z*0.083+0.6),0.45,west_beach(z))

static func west_west_freeboard(z:float) -> float:
	return 2.4+0.6*sin(z*0.11)

## Ground height (m) of the western upland at world (x, z), before the river is cut
## into it: level with the west bank top on the west side; on the east side a flat rim
## WEST_RIM wide, then an even slope down to the floodplain at x = WEST_UPLAND_EAST.
const WEST_UPLAND_EAST:=-24.0
const WEST_RIM:=4.0
static func west_upland(x:float,z:float) -> float:
	var level:=west_level(z)
	var centre:=west_centre(z)
	if x<=centre: return maxf(0.0,level+west_west_freeboard(z))
	var rim:=centre+west_half_width(z)+WEST_RIM
	var t:=clampf((x-rim)/(WEST_UPLAND_EAST-rim),0.0,1.0)
	return maxf(0.0,(level+west_east_freeboard(z))*(1.0-t))

## Candidate dam sites for a future water simulation: in each stretch of gorge with
## banks at least 1.8 m high on both sides (no rapids, no beaches), the point where the
## crest would be shortest. Each entry: z (m), crest length (m), greatest dam height (m).
static func west_dam_sites() -> Array[Vector3]:
	var sites:Array[Vector3]=[]
	var best:=Vector3.ZERO
	var z:=WEST_FIRST_Z+2.0
	while z<=WEST_LAST_Z:
		var height:=minf(west_east_freeboard(z),west_west_freeboard(z))
		var gorge:=z<WEST_LAST_Z-2.0 and height>=1.8 and west_rapid(z)<0.05 and west_beach(z)<0.05
		if gorge:
			var site:=Vector3(z,west_half_width(z)*2.0,height)
			if best==Vector3.ZERO or site.y<best.y: best=site
		elif best!=Vector3.ZERO:
			sites.append(best)
			best=Vector3.ZERO
		z+=2.0
	return sites
