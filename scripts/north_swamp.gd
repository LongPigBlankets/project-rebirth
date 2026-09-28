extends RefCounted
## A backswamp on the northern strip's floodplain, east of the river: a shallow
## depression of boggy ground about 32 m by 20 m, with a few pools of standing water,
## ringed by a low rise. Pure functions of tiles and world positions, shared by the
## map (pool water tiles, heights, the building rule) and the terrain (mud, plants).
## It lies east of x = 100 m, where the ground and water shaders draw still water.

## Tiles the swamp can touch, its low rim included.
const RECT:=Rect2i(47,-25,26,16)
const CENTRE:=Vector2(120.0,-34.0) # world metres
const RADII:=Vector2(16.0,10.0)
## Pools: world centre (x, z) and radius (m).
const POOLS:=[Vector3(111.5,-35.0,4.0),Vector3(122.0,-31.0,4.2),Vector3(127.0,-37.5,3.0),Vector3(116.0,-39.5,2.3)]

## Distance from the centre in units of the swamp's radii, its edge wobbling.
static func reach(x:float,z:float) -> float:
	var offset:=(Vector2(x,z)-CENTRE)/RADII
	var angle:=atan2(offset.y,offset.x)
	return offset.length()+0.08*sin(angle*3.0+1.3)+0.05*sin(angle*5.0+0.4)

## 0 outside the swamp, rising to 1 across its boggy floor.
static func marsh(x:float,z:float) -> float:
	return 1.0-smoothstep(0.78,1.02,reach(x,z))

static func pool(tile:Vector2i) -> bool:
	if not RECT.has_point(tile): return false
	var p:=Vector2(tile.x*2.0+1.0,tile.y*2.0+1.0)
	for blob in POOLS:
		var offset:=p-Vector2(blob.x,blob.y)
		var edge:float=blob.z*(1.0+0.15*sin(atan2(offset.y,offset.x)*3.0+blob.x))
		if offset.length()<edge: return true
	return false

## Boggy ground: the swamp's floor outside its pools. Walkable, but nothing is built on it.
static func boggy(tile:Vector2i) -> bool:
	return RECT.has_point(tile) and not pool(tile) and marsh(tile.x*2.0+1.0,tile.y*2.0+1.0)>=0.5

## Ground height (m) of the low rise around the swamp: half a metre just outside its
## floor, a metre on its north-east side, so the swamp lies in a hollow. 0 elsewhere.
static func rim_height(tile:Vector2i) -> float:
	if not RECT.has_point(tile): return 0.0
	var p:=Vector2(tile.x*2.0+1.0,tile.y*2.0+1.0)
	var d:=reach(p.x,p.y)
	if d<1.0 or d>=1.5: return 0.0
	var offset:=(p-CENTRE)/RADII
	var north_east:=offset.x>-0.2 and offset.y<0.2
	return 1.0 if north_east and d>=1.2 and d<1.4 else 0.5
