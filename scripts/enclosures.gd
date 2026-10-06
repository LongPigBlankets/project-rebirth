extends RefCounted
## Player-built halls (docs/enclosures.md; design in docs/asset-roadmap/08-ports-and-
## enclosures.md 8.4): walls on the tile edges round a rectangle of tiles, a door in each
## side, and a roof over it (data/catalog/enclosures.json gives each kind's look and cost).
## A hall shelters the buildings inside it; nothing stands across its walls.
## - Settlers cross the walls only at doors (terrain_navigation.gd).
## - A building's work stands on the far side of a wall from it are not its own: an
##   operator outside cannot work a machine inside (BuildingData.walled_out).
## - Where a building's port meets a wall, the wall opens for the duct, pipe, chute or
##   conveyor; ports still connect as they always have, tile to tile.
## Each hall is a dictionary in WorldState.enclosures: id, kind, name, rect [x, y, w, h]
## (tiles), doors [[x, y, dx, dy], ...] (the tile inside and the way out), paid.
const Catalog=preload("res://scripts/data/catalog.gd")
const Industry=preload("res://scripts/industrial_modules.gd")
const BuildingHeight=preload("res://scripts/building_height.gd")
const Construction=preload("res://scripts/construction.gd")
const Elevation=preload("res://scripts/terrain_elevation.gd")
const NorthSwamp=preload("res://scripts/north_swamp.gd")
const Frontier=preload("res://scripts/frontier.gd")
const SIDES:=[Vector2i.UP,Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT]
## The western annex, which no hall may enter (WorldState keeps it solid).
const ANNEX:=Rect2i(-50,-25,50,75)

static func kit(kind: String) -> Dictionary:
	return Catalog.index("enclosures").get(kind,{})

static func rect(e: Dictionary) -> Rect2i:
	var r: Array=e.get("rect",[0,0,0,0])
	return Rect2i(int(r[0]),int(r[1]),int(r[2]),int(r[3]))

static func doors(e: Dictionary) -> Array:
	var result:=[]
	for d in e.get("doors",[]): result.append([Vector2i(int(d[0]),int(d[1])),Vector2i(int(d[2]),int(d[3]))])
	return result

## The edge between two side-by-side tiles, the same whichever way round.
static func edge_key(a: Vector2i, b: Vector2i) -> Vector4i:
	return Vector4i(a.x,a.y,b.x,b.y) if a.x<b.x or (a.x==b.x and a.y<b.y) else Vector4i(b.x,b.y,a.x,a.y)

## Every edge of a rectangle's outline: the tile inside it and the way out.
static func outline(r: Rect2i) -> Array:
	var result:=[]
	for x in range(r.position.x,r.end.x):
		result.append([Vector2i(x,r.position.y),Vector2i.UP])
		result.append([Vector2i(x,r.end.y-1),Vector2i.DOWN])
	for y in range(r.position.y,r.end.y):
		result.append([Vector2i(r.position.x,y),Vector2i.LEFT])
		result.append([Vector2i(r.end.x-1,y),Vector2i.RIGHT])
	return result

## The tiles along one side of a rectangle, inside it, in order.
static func side_tiles(r: Rect2i, side: Vector2i) -> Array[Vector2i]:
	var result: Array[Vector2i]=[]
	if side.y!=0:
		var y:=r.position.y if side.y<0 else r.end.y-1
		for x in range(r.position.x,r.end.x): result.append(Vector2i(x,y))
	else:
		var x:=r.position.x if side.x<0 else r.end.x-1
		for y in range(r.position.y,r.end.y): result.append(Vector2i(x,y))
	return result

## The edges the walls close (the outlines less the doors), for navigation.
static func wall_edges(world) -> Dictionary:
	var result:={}
	for e in world.enclosures:
		var open:={}
		for d in doors(e): open[edge_key(d[0],d[0]+d[1])]=true
		for edge in outline(rect(e)):
			var key:=edge_key(edge[0],edge[0]+edge[1])
			if not open.has(key): result[key]=true
	return result

## The hall a tile lies in (its id), or -1.
static func hall_at(world, tile: Vector2i) -> int:
	for e in world.enclosures:
		if rect(e).has_point(tile): return int(e.id)
	return -1

static func building_rect(b) -> Rect2i:
	return Rect2i(b.tile,b.footprint())

## The hall a building stands in (its id), or -1.
static func holder(world, b) -> int:
	var r:=building_rect(b)
	for e in world.enclosures:
		if rect(e).encloses(r): return int(e.id)
	return -1

static func get_hall(world, id: int) -> Dictionary:
	for e in world.enclosures:
		if int(e.id)==id: return e
	return {}

## Marks each building's work stands on the far side of a wall from it (not saved; set
## whenever navigation is rebuilt).
static func apply_stands(world) -> void:
	for b in world.buildings:
		b.walled_out=[]
		if world.enclosures.is_empty(): continue
		var home:=holder(world,b)
		for t in b.stands(): if hall_at(world,t)!=home: b.walled_out.append(t)

## Where buildings' ports meet a rectangle's outline: the tile inside, the way out, and
## the port's height and transport class.
static func openings(world, r: Rect2i) -> Array:
	var found:={}
	for b in world.buildings:
		if not Industry.is_connectable(b): continue
		for p in Industry.ports(b):
			var cell: Vector2i=p.cell
			var out: Vector2i=p.cell+p.direction
			if r.has_point(cell)==r.has_point(out): continue
			var key:=edge_key(cell,out)
			if found.has(key): continue
			var inner:=cell if r.has_point(cell) else out
			found[key]={"tile":inner,"direction":out-cell if r.has_point(cell) else cell-out,"height":float(p.height),"transport":str(p.transport)}
	return found.values()

## A door in each side where the tiles either side of the wall are clear, nearest the
## side's middle, and not where a port passes through.
static func choose_doors(world, r: Rect2i) -> Array:
	var crossings:={}
	for o in openings(world,r): crossings[edge_key(o.tile,o.tile+o.direction)]=true
	var result:=[]
	for side in SIDES:
		var tiles:=side_tiles(r,side)
		var middle:=(tiles.size()-1)*0.5
		var best:=-1
		for i in range(tiles.size()):
			var inner: Vector2i=tiles[i]
			if not world.walkable(inner) or not world.walkable(inner+side): continue
			if crossings.has(edge_key(inner,inner+side)): continue
			if best<0 or absf(i-middle)<absf(best-middle): best=i
		if best>=0: result.append([tiles[best].x,tiles[best].y,side.x,side.y])
	return result

static func cost(kind: String, r: Rect2i) -> Dictionary:
	var k:=kit(kind)
	var edges:=2*(r.size.x+r.size.y)
	var tiles:=r.size.x*r.size.y
	var totals:={}
	for good in DataSchema.dictionary(k.get("wall_cost")): totals[good]=float(totals.get(good,0.0))+DataSchema.number(k.wall_cost[good])*edges
	for good in DataSchema.dictionary(k.get("roof_cost")): totals[good]=float(totals.get(good,0.0))+DataSchema.number(k.roof_cost[good])*tiles
	var result:={}
	for good in totals:
		if Definitions.GOODS.has(good) and totals[good]>0.0: result[good]=ceili(totals[good])
	return result

## Why a hall of this kind cannot stand on these tiles, or "".
static func error(world, kind: String, r: Rect2i, ignore_id: int=-1, scenario: bool=false) -> String:
	var k:=kit(kind)
	if k.is_empty(): return "Unknown hall."
	var unlocked_by: String=k.get("research","")
	if not unlocked_by.is_empty() and not world.research.unlocked(unlocked_by): return "Research required: "+world.research.TOPICS[unlocked_by].name
	var least:=int(k.get("min_side",3))
	var most:=int(k.get("max_side",24))
	if r.size.x<least or r.size.y<least: return "Drag at least %d × %d tiles."%[least,least]
	if r.size.x>most or r.size.y>most: return "A hall is at most %d tiles a side."%most
	if not world.navigation.region.encloses(r.grow(1)): return "Keep the hall inside the map."
	if r.grow(1).intersects(ANNEX): return "Keep the hall out of the western annex."
	if r.has_point(world.depot): return "The communal stockpile must remain accessible."
	if r.grow(1).intersects(Frontier.PATCH_TILES) or r.grow(1).intersects(Rect2i(Frontier.RUIN-Vector2i.ONE,Vector2i(3,3))): return "Leave the dig sites open."
	for bridge in world.fixed_bridges:
		if r.grow(1).intersects(bridge.rect): return "The concrete bridge stands here."
	for other in world.enclosures:
		if int(other.id)!=ignore_id and rect(other).grow(1).intersects(r): return "Leave a tile between halls."
	var lo:=INF
	var hi:=-INF
	for y in range(r.position.y,r.end.y):
		for x in range(r.position.x,r.end.x):
			var tile:=Vector2i(x,y)
			if world.water_tiles.has(tile): return "Build on dry land."
			if NorthSwamp.boggy(tile): return "Too boggy to build here."
			var height:=Elevation.level(world.terrain_heights,tile)
			lo=minf(lo,height)
			hi=maxf(hi,height)
	if hi-lo>float(k.get("max_ground_variation",1.5))+0.001: return "The ground inside varies by more than %.1f m."%float(k.get("max_ground_variation",1.5))
	for res in world.resources:
		if int(res.quantity)>0 and r.has_point(res.cell): return "Clear the trees and stones inside first."
	var eave:=float(k.get("eave_height",5.6))
	for b in world.buildings:
		var footprint:=building_rect(b)
		var inside:=r.encloses(footprint)
		if footprint.intersects(r) and not inside: return "%s would stand across the wall."%b.display_name
		if inside and b.kind in ["bridge","water_wheel"]: return "%s cannot be roofed over."%b.display_name
		if inside and BuildingHeight.of(b.kind,b.furnace_layout)>eave-0.4: return "%s is too tall for the roof; leave it outside."%b.display_name
		if not footprint.grow(1).intersects(r): continue
		# Staff keep stands on their own side of the wall, and doors stay on it.
		if b.worker_capacity()>0 and not b.kind in ["trap","palisade","fortification"]:
			var open:=0
			for t in b.stands():
				if r.has_point(t)==inside and world.walkable(t): open+=1
			if open<mini(2,b.worker_capacity()): return "Leave room round %s for its workers on its side of the wall."%b.display_name
		if not Definitions.BUILDING_TYPES[b.kind].get("module",false) and not b.entry_tiles().is_empty() and r.has_point(b.entrance_tile())!=inside:
			return "%s's entrance would face the wall."%b.display_name
	if choose_doors(world,r).is_empty(): return "No room for a door: leave a clear tile inside and out somewhere along a wall."
	if not scenario:
		var short:=Construction.shortage_for(world,cost(kind,r))
		if not short.is_empty(): return short
	return ""

## Why a building cannot stand here because of a hall, or "": across a wall, too tall for
## the roof, or in a doorway; and, given the building itself (its turn decides its
## entrance and stands), with its entrance or all its workers' stands beyond a wall.
static func building_error(world, kind: String, footprint: Rect2i, b=null) -> String:
	var home:=-1
	for e in world.enclosures:
		var r:=rect(e)
		for d in doors(e):
			if footprint.has_point(d[0]) or footprint.has_point(d[0]+d[1]): return "Keep the hall's doorways clear."
		if not footprint.intersects(r): continue
		if not r.encloses(footprint): return "It would stand across a hall's wall."
		if kind in ["bridge","water_wheel"] or BuildingHeight.of(kind,b.furnace_layout if b!=null else 2)>float(kit(e.kind).get("eave_height",5.6))-0.4: return "Too tall for the hall's roof."
		home=int(e.id)
	if b==null or world.enclosures.is_empty() or kind in ["trap","palisade","fortification"]: return ""
	if not Definitions.BUILDING_TYPES[kind].get("module",false) and not b.entry_tiles().is_empty() and hall_at(world,b.entrance_tile())!=home: return "Its entrance would face a hall's wall."
	if b.worker_capacity()>0:
		var near:=0
		for t in b.stands():
			if hall_at(world,t)==home: near+=1
		if near<mini(2,b.worker_capacity()): return "Its workers would have to stand beyond a hall's wall."
	return ""

static func restore(value: Variant) -> Array:
	var result:=[]
	for entry in DataSchema.array(value):
		if not entry is Dictionary: continue
		var kind:=str(entry.get("kind",""))
		var r:=DataSchema.array(entry.get("rect"))
		if kit(kind).is_empty() or r.size()!=4: continue
		var e:={"id":int(DataSchema.number(entry.get("id"))),"kind":kind,"name":str(entry.get("name",kit(kind).get("name","Hall"))),
			"rect":[int(DataSchema.number(r[0])),int(DataSchema.number(r[1])),int(DataSchema.number(r[2])),int(DataSchema.number(r[3]))],"doors":[],"paid":entry.get("paid",false)==true}
		for d in DataSchema.array(entry.get("doors")):
			var door:=DataSchema.array(d)
			if door.size()==4: e.doors.append([int(DataSchema.number(door[0])),int(DataSchema.number(door[1])),int(DataSchema.number(door[2])),int(DataSchema.number(door[3]))])
		result.append(e)
	return result
