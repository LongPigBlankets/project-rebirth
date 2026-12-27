extends RefCounted
## Horizontal coordinates are metres. Simulation tiles are 2 m squares.
# Bounding box of the sampled terrain. The ridge mask closes the far side.
# The survey uses its own metre grid (tools/terrain/geography.py). ORIGIN is the
# camp's place on it and CORNER is the field's northwest corner seen from camp.
const ORIGIN:=Vector2i(-2720,7680)
const CORNER:=Vector2i(-5000,-10000)-ORIGIN
const REGION:=Rect2i(CORNER/2,Vector2i(5000,11300))
const CORE:=Rect2i(-130,-75,255,335)
const SEA_LEVEL:=-0.15
const SEED:=24062026
const VERSION:=14
const FIELD:Image=preload("res://data/terrain.res")
static var estuary:Image=FIELD.get_meta("estuary")
const ROW:=1001*4
static var samples:=FIELD.get_data()
static var districts:PackedByteArray=FIELD.get_meta("districts")
static var southern_limit:PackedInt32Array=FIELD.get_meta("south")
# Each record stores x,z,level(cm),flags,climb. The sparse index is shared
# by all worlds and snapshots. The underlying field still describes bedrock.
enum Access { FOOT, LIGHT, HEAVY }
const PICKUP:=1
const MOUTH:=2
const PAD:=4
const PASS:=8
const PAVED:=16
const FORK:=32
const BAY:=1<<15
# High bits identify an exclusive narrow stretch between two bays.
static func single_track(tile:Vector2i) -> int:
	if CORE.has_point(tile) or not trails.has(tile): return 0
	return trails[tile].y>>16

static var passes:Array=FIELD.get_meta("passes")
static var blockades:Dictionary=FIELD.get_meta("blockades")
static var trail_data:PackedInt32Array=FIELD.get_meta("trails")
static var heads:Array=FIELD.get_meta("trailheads")
static var trails:=_index_trails()

static func _index_trails() -> Dictionary[Vector2i,Vector3i]:
	var index:Dictionary[Vector2i,Vector3i]={}
	for i in range(0,trail_data.size(),5):
		index[Vector2i(trail_data[i],trail_data[i+1])]=Vector3i(trail_data[i+2],trail_data[i+3],trail_data[i+4])
	return index

static func permits(tile:Vector2i,access:int) -> bool:
	if access==Access.FOOT or not trails.has(tile): return true
	var flags:=trails[tile].y
	return (access==Access.LIGHT and (flags&PICKUP)!=0) or (access==Access.HEAVY and (flags&PAVED)!=0)

static func connected(a:Vector2i,b:Vector2i) -> bool:
	if CORE.has_point(a) and CORE.has_point(b): return true
	var on_track:=trails.has(a)
	if on_track==trails.has(b): return true
	return (trails[a if on_track else b].y&MOUTH)!=0

static func same_climb(a:Vector2i,b:Vector2i) -> bool:
	return trails.has(a) and trails.has(b) and trails[a].z==trails[b].z

static func approach(tile:Vector2i,toward:Vector2i=Vector2i.MAX) -> Vector2i:
	if not trails.has(tile): return tile
	var id:=trails[tile].z
	if id<heads.size(): return heads[id]
	var road:Dictionary=passes[id-heads.size()]
	var a:Vector2i=(road.start-Vector2i.ONE)/2
	var b:Vector2i=(road.goal-Vector2i.ONE)/2
	if toward==Vector2i.MAX: toward=tile
	return a if a.distance_squared_to(toward)<=b.distance_squared_to(toward) else b

const REGIONS:=["","Coastal plain","Central valley","Northwest foothills",
	"Western basin","Southwest highlands","Eastern basin","Southeast uplands"]

## World position of a point given in survey metres.
static func placed(point:Vector2) -> Vector2:
	return point-Vector2(ORIGIN)

static func region_name(tile:Vector2i) -> String:
	return REGIONS[region_id(tile)]

static func region_id(tile:Vector2i) -> int:
	if not REGION.has_point(tile): return 0
	tile=approach(tile)
	var col:=(tile.x*2+6-CORNER.x)/10
	var row:=(tile.y*2+6-CORNER.y)/10
	return districts[row*1001+col]

static func camera_limit(x:float) -> float:
	var u:=clampf((x-CORNER.x)*0.1,0.0,1000.0)
	var i:=mini(floori(u),999)
	return lerpf(southern_limit[i],southern_limit[i+1],u-i)

## First row is the northern shoreline, quantized in 1/32 m from the boundary.
static func shore(x:float) -> float:
	var shift:=0.0
	if past_border(x,CORNER.y)>0.0:
		shift=coast_shift(x)
		x=folded(x,CORNER.y).x
	var px:=clampf((x-CORNER.x)*0.1,0.0,1000.0)
	var i:=mini(floori(px),999)
	return lerpf(samples.decode_u16(i*4),samples.decode_u16(i*4+4),px-i)/32.0+CORNER.y+shift

static func sea(tile:Vector2i) -> bool:
	return tile.y < CORNER.y/2+800 and tile.y*2.0 < shore(tile.x*2.0+1.0)

## Metres past the west, east or south border, negative inside. The north is open sea.
static func past_border(x:float,z:float) -> float:
	return maxf(maxf(CORNER.x-x,x-CORNER.x-10000.0),z-CORNER.y-22600.0)

## Metres the coast lies further south past a border, as in survey_frame.gdshaderinc.
static func coast_shift(x:float) -> float:
	var d:=maxf(CORNER.x-x,x-CORNER.x-10000.0)
	if d<=0.0: return 0.0
	return smoothstep(0.0,350.0,d)*(95.0*sin(d*0.0043)+48.0*sin(d*0.0117+1.3)+17.0*sin(d*0.0310+0.4))

## Only for looks: past a border, the place up to 200 m inside it that stands in, as in survey_frame.gdshaderinc.
static func folded(x:float,z:float) -> Vector2:
	z-=coast_shift(x)*(1.0-smoothstep(2000.0,3000.0,z-CORNER.y))
	var east:=CORNER.x+10000.0
	var south:=CORNER.y+22600.0
	var edge:=Vector2(clampf(x,CORNER.x,east),minf(z,south))
	return edge-(Vector2(x,z)-edge).clampf(-200.0,200.0)

## Bilinear interpolation of the same four samples as the terrain material.
## RG is the surface level in cm. B measures distance to a channel bank.
## A above 128 is a ridge, below 64 is a ford.
static func _attribute(x:float,z:float,channel:int) -> float:
	if past_border(x,z)>0.0:
		var inside:=folded(x,z)
		x=inside.x
		z=inside.y
	var u:=clampf((x-CORNER.x)*0.1,0.0,1000.0)
	var v:=clampf((z-CORNER.y)*0.1,0.0,2260.0)
	var i:=mini(floori(u),999)
	var j:=mini(floori(v),2259)
	var a:=(j+1)*ROW+i*4+channel
	var b:=a+ROW
	if channel==0:
		return lerpf(lerpf(samples.decode_u16(a),samples.decode_u16(a+4),u-i),
			lerpf(samples.decode_u16(b),samples.decode_u16(b+4),u-i),v-j)
	return lerpf(lerpf(samples[a],samples[a+4],u-i),lerpf(samples[b],samples[b+4],u-i),v-j)

static func mountain(x:float,z:float) -> float:
	return maxf(0.0,(_attribute(x,z,3)-128.0)/127.0)

static func bank(x:float,z:float) -> float:
	return _attribute(x,z,2)-128.0

static func usable(tile:Vector2i) -> bool:
	if not REGION.has_point(tile) or sea(tile): return false
	if CORE.has_point(tile) or trails.has(tile): return true
	# Exact integer weights at tile centres keep shoreline and ford decisions
	# identical in GDScript and native pathfinding, even on threshold samples.
	var x:=tile.x*2+1-CORNER.x
	var z:=tile.y*2+1-CORNER.y
	var a:=(z/10+1)*ROW+(x/10)*4
	var b:=a+ROW
	var u:=x%10
	var v:=z%10
	var rock:=((10-u)*samples[a+3]+u*samples[a+7])*(10-v)+((10-u)*samples[b+3]+u*samples[b+7])*v
	if rock>12850: return false
	if rock<6400: return true
	var dist:=((10-u)*samples[a+2]+u*samples[a+6])*(10-v)+((10-u)*samples[b+2]+u*samples[b+6])*v
	return dist>=12900

static func ground(x:float,z:float) -> float:
	return _attribute(x,z,0)*0.01-16.0

static func level(tile:Vector2i) -> float:
	if trails.has(tile): return trails[tile].x*.01
	return ground(tile.x*2.0+1.0,tile.y*2.0+1.0)
