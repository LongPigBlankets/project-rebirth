extends RefCounted
## Lays a flat conveyor from one anchor to another. The player picks the ends; this picks the way: the fewest
## bends first, then the fewest tiles, going round whatever is in between. Bends are never placed by hand.
##
## A route is a list of points: the first anchor, each tile where the belt turns, and the last anchor. For a double
## belt a point is the north-west tile of the 2 x 2 the belt covers there. The world turns points into sections
## itself (`pieces`), so a saved order needs nothing else.
##
## A single belt between a Carbon Source and a Process Chamber or Injection Lance is their carbon trough.
## Molten channels (molten_channel.gd) and Gas Pipes (gas_pipes.gd) are laid the same way, but level: they run either way
## and dock with their own kinds of port.
const Runs:=preload("res://scripts/conveyor_runs.gd")
const Elevation:=preload("res://scripts/terrain_elevation.gd")
const Construction:=preload("res://scripts/construction.gd")
const Channel:=preload("res://scripts/molten_channel.gd")
const Modules:=preload("res://scripts/industrial_modules.gd")
## Flow by quarter turn, as conveyor_runs.gd.
const FLOW:=[Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,0)]
## A bend is worth a detour of this many tiles.
const BEND:=6
## How far outside the two anchors a way round may go, and how much it may look at.
const DETOUR:=14
const EFFORT:=9000
const NONE:=Vector2i.ZERO
const Lines:=preload("res://scripts/goods_lines.gd")
const Gas:=preload("res://scripts/gas_pipes.gd")

static func supports(kind:String) -> bool: return Runs.straight(kind) or kind in [Channel.STRAIGHT,Gas.STRAIGHT]
## What the player reads about: a belt, a channel or a pipe.
static func noun(kind:String) -> String: return "channel" if Channel.is_channel(kind) else "pipe" if Gas.is_pipe(kind) else "belt"
## Runs either way, so it has no head or tail.
static func level_run(kind:String) -> bool: return Channel.is_channel(kind) or Gas.is_pipe(kind)
## What its own kind of piece is called.
static func family(kind:String) -> String: return "molten_channel_" if Channel.is_channel(kind) else Gas.STRAIGHT if Gas.is_pipe(kind) else "flat_conveyor_"
static func width(kind:String) -> int: return 2 if "_double" in kind else 1

# ---------------------------------------------------------------- the pieces of a route

## The turns a list of points makes, or -1 when it doubles back or bends again before there is room to.
## `arriving` is the way goods already travel into the first point, `leaving` the way they must travel out of the last.
static func bends(points:Array,wide:int,arriving:=NONE,leaving:=NONE) -> int:
	var ways:Array=[arriving]
	var gaps:Array=[]
	for i in points.size()-1:
		var step:Vector2i=points[i+1]-points[i]
		if (step.x==0)==(step.y==0): return -1
		ways.append(step.sign()); gaps.append(absi(step.x)+absi(step.y))
	ways.append(leaving)
	var count:=0
	var turned:=false
	for i in points.size():
		var a:Vector2i=ways[i]; var b:Vector2i=ways[i+1]
		var turns:=a!=NONE and b!=NONE and a!=b
		if turns and a==-b: return -1
		if turns and turned and i>0 and gaps[i-1]<wide: return -1
		if turns: count+=1
		turned=turns
	return count

## Everything to build along the points, in the order goods meet it: [{kind, tile, turn}]. Empty when it cannot be laid.
static func pieces(kind:String,points:Array,arriving:=NONE,leaving:=NONE) -> Array:
	var wide:=width(kind)
	var result:Array=[]
	if points.size()<2 or bends(points,wide,arriving,leaving)<0: return result
	var before:Vector2i=arriving
	for i in points.size():
		var at:Vector2i=points[i]
		var last:=i==points.size()-1
		var after:Vector2i=leaving if last else (points[i+1]-at).sign()
		var turns:=before!=NONE and after!=NONE and before!=after
		if turns: result.append({"kind":kind+"_corner","tile":at,"turn":corner_turn(before,after)})
		if last: break
		# The straight tiles run from this point's own, unless it turns here, up to the next point's.
		var gap:=absi(points[i+1].x-at.x)+absi(points[i+1].y-at.y)
		var next_way:Vector2i=leaving if i+2==points.size() else (points[i+2]-points[i+1]).sign()
		var from:=wide if turns else 0
		var to:=gap if next_way!=NONE and next_way!=after else gap+wide
		var odd:=(to-from)%2==1
		while from<to:
			var long:=1 if odd else 2
			result.append({"kind":kind+("_half" if odd else ""),"tile":_section(at,after,from,long,wide),"turn":FLOW.find(after)})
			from+=long; odd=false
		before=after
	return result

## The north-west tile of a section `long` tiles in length, starting `from` tiles into the way `flow` out of point `at`.
static func _section(at:Vector2i,flow:Vector2i,from:int,long:int,wide:int) -> Vector2i:
	return at+flow*from if flow.x+flow.y>0 else at-flow*wide+flow*(from+long)

## How far a corner is turned to join a belt going `a` to one going `b`; unturned it opens north and east.
static func corner_turn(a:Vector2i,b:Vector2i) -> int:
	var edges:=[Vector2i(0,-1),Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0)]
	for turn in 4:
		var open:=[edges[turn],edges[(turn+1)%4]]
		if -a in open and b in open: return turn
	return 0

static func rect(piece:Dictionary) -> Rect2i:
	var size:Vector2i=Definitions.BUILDINGS[piece.kind].size
	return Rect2i(piece.tile,Vector2i(size.y,size.x) if piece.turn%2==1 else size)

static func data(piece:Dictionary) -> BuildingData:
	var b:=BuildingData.new(); b.kind=piece.kind; b.tile=piece.tile; b.quarter_turns=piece.turn
	return b

# ---------------------------------------------------------------- belts already there

## Where goods can leave or enter a standing belt: [{edge: outward way, gives, takes}].
static func _mouths(b) -> Array:
	var turn:int=posmod(b.quarter_turns,4)
	if level_run(b.kind): return Channel.openings(b).map(func(out): return {"edge":out,"gives":true,"takes":true})
	var flow:Vector2i=FLOW[turn]
	var side:Vector2i=[Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1)][turn]
	if b.kind.begins_with("flat_conveyor_") and b.kind.ends_with("_splitter"): return Channel.openings(b).map(func(out): return {"edge":out,"gives":true,"takes":true})
	if b.kind.ends_with("_corner"): return [{"edge":-flow,"gives":true,"takes":true},{"edge":side,"gives":true,"takes":true}]
	var result:=[{"edge":flow,"gives":true,"takes":false},{"edge":-flow,"gives":false,"takes":true}]
	if b.kind.ends_with("_merge"): result.append({"edge":side,"gives":true,"takes":true})
	return result

## How a route of this kind must enter its first point and leave its last to join the belts that already end there,
## and the id of one of those belts. A channel also joins the molten ports it ends at, a single belt the carbon ports, and a Gas Pipe
## the ports for gas and fumes, or else the wall of an Exhaust.
static func joins(buildings:Array,kind:String,first:Vector2i,last:Vector2i) -> Dictionary:
	var wide:=width(kind)
	var result:={"arriving":NONE,"leaving":NONE,"belt":-1}
	var trough:=Channel.is_trough(kind); var gas:=Gas.is_pipe(kind)
	for b in buildings:
		if not b.kind.begins_with(family(kind)):
			if not Modules.is_connectable(b): continue
			for p in Modules.ports(b):
				if Channel.is_channel(kind) and not Channel.takes(p): continue
				if gas and not Gas.takes(p): continue
				if not level_run(kind) and not (Lines.docks(p,wide==2) or (trough and Channel.loads(p))): continue
				if _meets(first,wide,p) and result.arriving==NONE: result.arriving=p.direction; result.belt=b.id
				elif _meets(last,wide,p) and result.leaving==NONE:
					result.leaving=-p.direction
					if result.belt<0: result.belt=b.id
			continue
		var r:=Rect2i(b.tile,b.footprint())
		for mouth in _mouths(b):
			var out:Vector2i=mouth.edge
			for at in _outside(r,out,wide):
				if at==first and mouth.gives and (result.arriving==NONE or not mouth.takes):
					result.arriving=out; result.belt=b.id
					# One tile between two channels: each end of it meets another one.
					if first==last and level_run(kind): continue
				if at==last and mouth.takes and (result.leaving==NONE or not mouth.gives):
					result.leaving=-out
					if result.belt<0: result.belt=b.id
	if gas: # No port there: the wall of an Exhaust will do.
		for ending in ["leaving","arriving"]:
			var at:Vector2i=last if ending=="leaving" else first
			var other:Vector2i=result.arriving if ending=="leaving" else result.leaving
			for b in buildings:
				for way in FLOW:
					var travel:Vector2i=way if ending=="leaving" else -way
					if result[ending]!=NONE or (first==last and travel==-other) or Gas.wall(b,at+way,-way).is_empty(): continue
					result[ending]=travel
					if result.belt<0: result.belt=b.id
	return result

## Whether a belt `wide` tiles across, standing here, has the port in front of its edge.
static func _meets(at:Vector2i,wide:int,p:Dictionary) -> bool:
	var r:=Rect2i(at,Vector2i(wide,wide))
	return r.has_point(p.cell+p.direction) and not r.has_point(p.cell)

## The points just outside one edge of a belt where a belt `wide` tiles across would meet it squarely.
static func _outside(r:Rect2i,out:Vector2i,wide:int) -> Array:
	var span:=r.size.y if out.x!=0 else r.size.x
	var result:Array=[]
	for i in range(0,span-wide+1):
		if out.x!=0: result.append(Vector2i(r.end.x if out.x>0 else r.position.x-wide,r.position.y+i))
		else: result.append(Vector2i(r.position.x+i,r.end.y if out.y>0 else r.position.y-wide))
	return result

# ---------------------------------------------------------------- finding the way

## The turning points from `from` to `to`, both included; empty when there is no way. `blocked` is asked about one
## tile at a time. `other` takes the second-best way where two are open. `room` is how many tiles the belt has
## already come since it last turned.
static func find(from:Vector2i,to:Vector2i,wide:int,blocked:Callable,arriving:=NONE,leaving:=NONE,other:=false,room:=2) -> Array:
	if from==to: return [from]
	var options:Array=[]
	var across:=Vector2i(to.x,from.y); var down:=Vector2i(from.x,to.y)
	var ways:Array=[[from,to]] if from.x==to.x or from.y==to.y else [[from,across,to],[from,down,to]]
	# With nothing to choose between them, take the longer leg first.
	if ways.size()==2 and absi(to.y-from.y)>absi(to.x-from.x): ways.reverse()
	for way in ways:
		var count:=bends(way,wide,arriving,leaving)
		if count<0 or (room<wide and arriving!=NONE and (way[1]-from).sign()!=arriving): continue
		if _open(way,wide,blocked): options.append([count,options.size(),way])
	options.sort_custom(func(a,b): return a[0]<b[0] or (a[0]==b[0] and a[1]<b[1]))
	if not options.is_empty(): return options[1][2] if other and options.size()>1 else options[0][2]
	return _search(from,to,wide,blocked,arriving,leaving,room)

static func _clear(at:Vector2i,wide:int,blocked:Callable) -> bool:
	for x in wide:
		for y in wide:
			if blocked.call(at+Vector2i(x,y)): return false
	return true

static func _open(points:Array,wide:int,blocked:Callable) -> bool:
	for i in points.size()-1:
		var step:Vector2i=(points[i+1]-points[i]).sign()
		var at:Vector2i=points[i]
		while at!=points[i+1]:
			if not _clear(at,wide,blocked): return false
			at+=step
	return _clear(points[-1],wide,blocked)

## A* over (tile, way of travel, tiles since the last bend), with whole-number costs kept in one stack per total.
static func _search(from:Vector2i,to:Vector2i,wide:int,blocked:Callable,arriving:Vector2i,leaving:Vector2i,room:int) -> Array:
	var area:=Rect2i(from.min(to),(to-from).abs()+Vector2i.ONE).grow(DETOUR)
	if not _clear(from,wide,blocked) or not _clear(to,wide,blocked): return []
	var open:Dictionary={}
	var clear:Dictionary={}
	var start:=[from,FLOW.find(arriving),mini(room,wide)]
	var spent:Dictionary={start:0}
	var came:Dictionary={}
	var total:=_least(from,to)
	open[total]=[start]
	var limit:=total+4*(DETOUR+BEND)*2
	var looked:=0
	while total<=limit:
		if not open.has(total) or open[total].is_empty(): total+=1; continue
		var state:Array=open[total].pop_back()
		var cost:int=spent[state]
		if state.size()==4: return _trace(came,state)
		if cost+_least(state[0],to)>total: continue
		looked+=1
		if looked>EFFORT: return []
		if state[0]==to:
			var turns:bool=leaving!=NONE and FLOW[state[1]]!=leaving
			if not turns or (FLOW[state[1]]!=-leaving and state[2]>=wide):
				var goal:=[to,state[1],state[2],true]
				var paid:=cost+(BEND if turns else 0)
				if paid<spent.get(goal,1<<30): spent[goal]=paid; came[goal]=state; _push(open,maxi(total,paid),goal)
			continue
		for way in 4:
			var turned:bool=state[1]>=0 and way!=state[1]
			if turned and (way==(state[1]+2)%4 or state[2]<wide): continue
			var at:Vector2i=state[0]+FLOW[way]
			if not area.has_point(at): continue
			if not clear.has(at): clear[at]=_clear(at,wide,blocked)
			if not clear[at]: continue
			var next:=[at,way,1 if turned else mini(state[2]+1,wide)]
			var paid:int=cost+1+(BEND if turned else 0)
			if paid<spent.get(next,1<<30):
				spent[next]=paid; came[next]=state
				# The bend still to come is counted before it is paid for, so a total may dip as it is reached.
				_push(open,maxi(total,paid+_least(at,to)),next)
	return []

static func _least(at:Vector2i,to:Vector2i) -> int:
	return absi(to.x-at.x)+absi(to.y-at.y)+(BEND if at.x!=to.x and at.y!=to.y else 0)
static func _push(open:Dictionary,total:int,state:Array) -> void:
	if not open.has(total): open[total]=[]
	open[total].append(state)

static func _trace(came:Dictionary,state:Array) -> Array:
	var tiles:Array=[]
	while came.has(state):
		state=came[state]
		if tiles.is_empty() or tiles[-1]!=state[0]: tiles.append(state[0])
	tiles.reverse()
	return tidy(tiles)

## Drops the points where the belt neither starts, turns nor ends.
static func tidy(points:Array) -> Array:
	var result:Array=[]
	for i in points.size():
		if i>0 and points[i]==points[i-1]: continue
		if result.size()>1 and (points[i]-result[-1]).sign()==(result[-1]-result[-2]).sign(): result[-1]=points[i]
		else: result.append(points[i])
	return result

# ---------------------------------------------------------------- in the world

## Which tiles a belt can cross, as far as one tile can tell. `error` has the last word on the finished route.
class Ground:
	var world
	var level:float
	var taken:Dictionary={}
	var known:Dictionary={}

	func _init(w,first:Vector2i) -> void:
		world=w
		level=Elevation.level(world.terrain_heights,first)
		for r in world.resources:
			if int(r.quantity)>0: taken[r.cell]=true
		for b in world.buildings:
			_take(Rect2i(b.tile,b.footprint()))
			if world.Industry.is_connectable(b): continue
			taken[b.entrance_tile()]=true
			for access in b.entry_tiles()+b.work_tiles(): taken[access]=true

	func _take(r:Rect2i) -> void:
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y): taken[Vector2i(x,y)]=true

	func blocked(tile:Vector2i) -> bool:
		if taken.has(tile): return true
		if not known.has(tile): known[tile]=not _usable(tile)
		return known[tile]

	func _usable(tile:Vector2i) -> bool:
		if world.water_tiles.has(tile) or not world.navigation.is_in_boundsv(tile) or not Definitions.Extent.usable(tile): return false
		if absf(Elevation.level(world.terrain_heights,tile)-level)>world.FLATTEN_LIMIT+.001: return false
		var one:=Rect2i(tile,Vector2i.ONE)
		return tile!=world.depot and not world.NorthSwamp.boggy(tile) and world.Restoration.placement_error(one,world.buildings).is_empty() \
			and world.frontier.placement_error(world,"flat_conveyor_g1_single_half",tile,0,-1).is_empty()

## The route on from `points` (what the player has fixed so far) to `to`, as the full list of points and any reason
## it plainly cannot be built: {points, error}. Quick enough for every tile the pointer crosses: the full check of
## each section's site is placement_error's, and is left to whoever asks.
static func plan(world,kind:String,points:Array,to:Vector2i,other:=false) -> Dictionary:
	var wide:=width(kind)
	var from:Vector2i=points[-1]
	if from==to: return {"points":points,"error":route_error(world,kind,points) if points.size()>1 else ""}
	var ends:=joins(world.buildings,kind,points[0],to)
	var ground:=Ground.new(world,points[0])
	var arriving:Vector2i=ends.arriving
	var room:=wide
	if points.size()>1:
		arriving=(from-points[-2]).sign()
		room=absi(from.x-points[-2].x)+absi(from.y-points[-2].y)
		if points.size()==2 and (ends.arriving==NONE or ends.arriving==arriving): room=wide
		# The route may not cross itself. Its own last tiles are where it goes on from.
		for piece in pieces(kind,points,ends.arriving): ground._take(rect(piece))
		for x in wide:
			for y in wide: ground.taken.erase(from+Vector2i(x,y))
	var way:=find(from,to,wide,ground.blocked,arriving,ends.leaving,other,room)
	if way.is_empty():
		# Nothing is open: show the plain way there and say what stands in it.
		var plain:=find(from,to,wide,func(_tile): return false,arriving,ends.leaving,other,room)
		if plain.is_empty(): return {"points":points,"error":"There is no room for the %s to turn here."%noun(kind)}
		var shown:=tidy(points+plain.slice(1))
		var why:=route_error(world,kind,shown)
		for piece in laid(world,kind,shown):
			if not why.is_empty(): break
			var r:=rect(piece)
			for x in range(r.position.x,r.end.x):
				for y in range(r.position.y,r.end.y):
					if why.is_empty() and ground.blocked(Vector2i(x,y)): why=world.placement_error(piece.kind,piece.tile,piece.turn)
		return {"points":shown,"error":why if not why.is_empty() else "There is no clear way for the %s to get here."%noun(kind)}
	var whole:=tidy(points+way.slice(1))
	return {"points":whole,"error":route_error(world,kind,whole)}

## The pieces of a route as it stands in this world, bent to meet the belts at its ends.
static func laid(world,kind:String,points:Array) -> Array:
	if points.is_empty(): return []
	var ends:=joins(world.buildings,kind,points[0],points[-1])
	if points.size()==1 and level_run(kind): return _one(kind,points[0],ends)
	return pieces(kind,points,ends.arriving,ends.leaving)

## One tile of channel, when something is there to join it to: it fits a gap a full section is too long for.
static func _one(kind:String,at:Vector2i,ends:Dictionary) -> Array:
	var a:Vector2i=ends.arriving; var b:Vector2i=ends.leaving
	if a==NONE or b==NONE or a==-b: return []
	return [{"kind":kind+("_half" if a==b else "_corner"),"tile":at,"turn":FLOW.find(b) if a==b else corner_turn(a,b)}]

static func cost(route:Array) -> Dictionary:
	var total:Dictionary={}
	for piece in route:
		var bill:=Construction.cost(piece.kind)
		for good in bill: total[good]=int(total.get(good,0))+int(bill[good])
	return total

static func hours(route:Array) -> float:
	var total:=0.
	for piece in route: total+=Construction.duration(piece.kind)/3600.
	return total

## The one level the whole route is laid at: that of the belt it carries on from, or the middle of the ground under it.
static func level(world,points:Array,route:Array) -> float:
	var ends:=joins(world.buildings,route[0].kind,points[0],points[-1])
	if ends.belt>=0: return Elevation.level(world.terrain_heights,world.get_building(ends.belt).tile)
	var heights:=_heights(world,route)
	heights.sort()
	return snappedf(heights[heights.size()/2],Elevation.STEP)

static func _heights(world,route:Array) -> PackedFloat32Array:
	var seen:Dictionary={}
	var result:=PackedFloat32Array()
	for piece in route:
		var r:=rect(piece).grow(1)
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y):
				var tile:=Vector2i(x,y)
				if seen.has(tile): continue
				seen[tile]=true
				if not world.water_tiles.has(tile): result.append(Elevation.level(world.terrain_heights,tile))
	return result

## Why this route cannot be built, or "".
static func error(world,kind:String,points:Array,scenario:=false) -> String:
	var why:=route_error(world,kind,points,scenario)
	if not why.is_empty(): return why
	for piece in laid(world,kind,points):
		why=world.placement_error(piece.kind,piece.tile,piece.turn,-1,scenario)
		if not why.is_empty(): return why
	return ""

## The part of that which looks at the route as a whole: its price, its ground and whether it meets itself.
static func route_error(world,kind:String,points:Array,scenario:=false) -> String:
	if not supports(kind) or not Definitions.BUILDING_TYPES.has(kind): return "Unknown %s."%noun(kind)
	var route:=laid(world,kind,points)
	if route.is_empty(): return "There is no room for the %s to turn here."%noun(kind)
	if not scenario:
		var shortage:=Construction.shortage_for(world,cost(route))
		if not shortage.is_empty(): return shortage
	var covered:Dictionary={}
	for piece in route:
		var r:=rect(piece)
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y):
				if covered.has(Vector2i(x,y)): return "The %s would run into itself."%noun(kind)
				covered[Vector2i(x,y)]=true
	var heights:=_heights(world,route)
	heights.append(level(world,points,route))
	heights.sort()
	if not heights.is_empty() and heights[-1]-heights[0]>world.FLATTEN_LIMIT+.001:
		return "The ground along this route varies by more than 1 m. Flatten it first, or take the %s another way."%noun(kind)
	return ""
