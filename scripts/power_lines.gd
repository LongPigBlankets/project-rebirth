extends RefCounted
## Power cables (owner, 2026-12-25: "Ventilation g1 should be powered by electricity and add a water wheel ... and a power
## generation chain with cables connected to the ventilator"). A Magnetic Generator, the Power Poles and the machines that
## need a cable string themselves together: nobody draws a cable. Every pole and mast joins whatever is within reach by the
## shortest cables that leave no loop. A cable never passes through or low over a building. What a cable brings goes to the
## machines on it; what they leave over still goes to the settlement's pool, which other works draw on as before.
const Elevation:=preload("res://scripts/terrain_elevation.gd")
const Height:=preload("res://scripts/building_height.gd")
const POLE:="power_pole_g1"
const SPAN:=30.  # Metres a cable can hang free, between poles or machines.
const CLEAR:=.6  # What a cable keeps above a roof.
const SAG:=.035  # How far it hangs, as a share of its length.
const TOP:=7.9; const ARM:=.8; const REACH:=.42 # power_pole_builder.py
## Where the cables land on each machine, in its own unturned frame. The generator's mast is a model of its own.
const MASTS:={"electric_turbine":Vector3(2.45,5.2,2.45),"rudimentary_ventilation":Vector3(1.55,5.2,9.45)}
const SOURCES:=["electric_turbine"]
const USERS:=["rudimentary_ventilation"]

## The low parts of tall yards, in their own unturned frame, with the height a cable must clear there: the strip in front of
## the fan housing, and the furnace's bins and ramp.
const LOW:={"rudimentary_ventilation":[Rect2(-10,8,11,2),2.4],"furnace":[Rect2(-10,-12,8,24),5.7]}

static func part_of(kind:String) -> bool: return kind==POLE or MASTS.has(kind)
static func turn(at:Vector3,turns:int) -> Vector3: return Basis(Vector3.UP,-turns*PI/2)*at
## Where cables are tied on this building.
static func top(b,heights:Dictionary) -> Vector3:
	var at:Vector3=b.world_position(); at.y=Elevation.height_at(heights,at)
	return at+(Vector3.UP*TOP if b.kind==POLE else turn(MASTS[b.kind],b.quarter_turns))
static func hang(from:Vector3,to:Vector3,t:float) -> Vector3:
	return from.lerp(to,t)+Vector3.DOWN*from.distance_to(to)*SAG*4.*t*(1.-t)
static func reach(a,b) -> float:
	if a.kind==POLE or b.kind==POLE: return SPAN
	return SPAN if (a.kind in SOURCES)!=(b.kind in SOURCES) else 0. # Two machines of one sort have nothing for each other.
## The first building this cable would cut through, or null. A machine's own roof counts too, beyond its mast.
static func blocker(from:Vector3,to:Vector3,buildings:Array,heights:Dictionary):
	var length:=Vector2(to.x-from.x,to.z-from.z).length(); var steps:=maxi(2,ceili(length))
	var span:=Rect2(Vector2(minf(from.x,to.x),minf(from.z,to.z)),Vector2.ZERO).expand(Vector2(maxf(from.x,to.x),maxf(from.z,to.z))).grow(.5)
	for b in buildings:
		if b.kind==POLE: continue
		var r:=Rect2(Vector2(b.tile)*2.,Vector2(b.footprint())*2.)
		if not r.intersects(span,true): continue
		var over:float=Height.of(b.kind)+Elevation.height_at(heights,b.world_position())+CLEAR
		if b.kind in SOURCES: over=minf(over,4.) # Its mast stands beside the wheel, above it.
		for i in range(1,steps):
			var at:=hang(from,to,i/float(steps))
			if at.y>=over or not r.has_point(Vector2(at.x,at.z)): continue
			if LOW.has(b.kind):
				var own:=turn(at-b.world_position(),-b.quarter_turns)
				if LOW[b.kind][0].has_point(Vector2(own.x,own.z)) and at.y>=LOW[b.kind][1]+Elevation.height_at(heights,b.world_position())+CLEAR: continue
			if MASTS.has(b.kind) and minf(length*i/steps,length*(steps-i)/steps)<2.: continue
			return b
	return null
## The ruined houses and factories still standing, as rectangles in metres. No cable crosses them.
static func ruins(omitted:Array) -> Array:
	var Frontier=load("res://scripts/frontier.gd"); var areas:=[]
	for id in Frontier.FACTORIES: if id not in omitted: areas.append(Frontier.FACTORIES[id].lane)
	for id in Frontier.RUINS: if id not in omitted: areas.append(Frontier.ruin_area(id,omitted))
	return areas.map(func(r): return Rect2(Vector2(r.position)*2.,Vector2(r.size)*2.))
static func crosses(from:Vector3,to:Vector3,areas:Array) -> bool:
	var a:=Vector2(from.x,from.z); var b:=Vector2(to.x,to.z)
	for r in areas:
		if r.has_point(a) or r.has_point(b): return true
		var c:=[r.position,Vector2(r.end.x,r.position.y),r.end,Vector2(r.position.x,r.end.y)]
		for i in 4: if Geometry2D.segment_intersects_segment(a,b,c[i],c[(i+1)%4])!=null: return true
	return false
static func clear(from:Vector3,to:Vector3,buildings:Array,heights:Dictionary,areas:Array) -> bool:
	return not crosses(from,to,areas) and blocker(from,to,buildings,heights)==null
## Every cable: [{a, b, from, to}], the shortest first. Works on any list of buildings, so the view asks for itself.
static func survey(buildings:Array,heights:Dictionary,omitted:=[]) -> Array:
	var ends:=buildings.filter(func(b): return part_of(b.kind) and not b.under_construction)
	var tops:={}; var root:={}; var near:=[]; var result:=[]
	for b in ends: tops[b.id]=top(b,heights); root[b.id]=b.id
	for i in ends.size():
		for j in range(i+1,ends.size()):
			var a=ends[i]; var b=ends[j]; var length:float=Vector2(tops[a.id].x-tops[b.id].x,tops[a.id].z-tops[b.id].z).length()
			if length<=reach(a,b)+.01: near.append([snappedf(length,.01),mini(a.id,b.id),maxi(a.id,b.id)])
	if near.is_empty(): return []
	near.sort(); var areas:=ruins(omitted)
	for pair in near:
		var one:int=pair[1]; var two:int=pair[2]
		while root[one]!=one: one=root[one]
		while root[two]!=two: two=root[two]
		if one==two or not clear(tops[pair[1]],tops[pair[2]],buildings,heights,areas): continue
		root[two]=one; result.append({"a":pair[1],"b":pair[2],"from":tops[pair[1]],"to":tops[pair[2]]})
	return result
## Everything a cable from here reaches. Current passes through poles only, and not through a broken one.
static func reached(world,network,b) -> Array:
	var seen:={b.id:true}; var queue:=[b]; var result:=[]
	while not queue.is_empty():
		var at=queue.pop_back()
		if at!=b: result.append(at)
		if at!=b and at.kind!=POLE: continue
		for id in network.cables.get(at.id,[]):
			var next=world.get_building(id)
			if seen.has(id) or next==null or not world.usable_building(next): continue
			seen[id]=true; queue.append(next)
	return result
static func joined(cables:Array) -> Dictionary:
	var result:={}
	for c in cables:
		for pair in [[c.a,c.b],[c.b,c.a]]:
			if not result.has(pair[0]): result[pair[0]]=[]
			result[pair[0]].append(pair[1])
	return result
## Shares a minute of a generator's current among the machines on its cables, by what they still need. Returns what they take.
static func feed(world,network,generator,made:float) -> float:
	var users:=reached(world,network,generator).filter(func(b): return b.kind in USERS); var need:=0.
	for b in users: need+=wants(b)
	if need<=0. or made<=0.: return 0.
	var share:=minf(1.,made/need)
	for b in users: b.stats.wired=DataSchema.number(b.stats.get("wired"))+wants(b)*share
	return need*share
static func wants(b) -> float: return maxf(0.,DataSchema.number(b.stats.get("fan_draw"))-DataSchema.number(b.stats.get("wired")))
## Why no current comes.
static func missing(world,network,b) -> String:
	var ends:=reached(world,network,b)
	if ends.is_empty(): return "No cable · run Power Poles from a Magnetic Generator, or install an Engine"
	if not ends.any(func(e): return e.kind in SOURCES): return "The cable reaches no Magnetic Generator · add Power Poles"
	return "No current · the Magnetic Generator needs a running Water Wheel"
## Once a minute, after the generators: what each pole carries.
static func tick(world,network) -> void:
	for b in world.buildings:
		if b.kind!=POLE or not world.usable_building(b): continue
		var ends:=reached(world,network,b); var kw:=0.; var users:=0
		for e in ends:
			if e.kind in SOURCES: kw+=DataSchema.number(e.stats.get("electrical_kw"))
			elif e.kind in USERS: users+=1
		b.stats.electrical_kw=kw
		b.status="No cable · put it within %d m of another pole or a machine, with a clear way between"%SPAN if ends.is_empty() else "%s · %d machine%s on this line"%["Carrying up to %.0f kW"%kw if kw>0. else "No current",users,"" if users==1 else "s"]

## The fewest poles that bring a cable from one mast to another, as tiles, or null. The "steel mill" cheat builds them.
static func route(world,from,to) -> Variant:
	const STEP:=3
	var heights:Dictionary=world.terrain_heights; var areas:=ruins(world.frontier.omitted_houses); var start:=top(from,heights); var goal:=top(to,heights)
	var one:=Definitions.world_tile(start); var two:=Definitions.world_tile(goal); var zone:=Rect2i(one,Vector2i.ZERO).expand(two).grow(15)
	var near:Array=world.buildings.filter(func(b): return Rect2i(b.tile,b.footprint()).intersects(zone.grow(15)))
	var open:=[[0.,0.,Vector2i.MAX]]; var cost:={Vector2i.MAX:0.}; var tops:={Vector2i.MAX:start}; var back:={}; var fits:={}; var done:={}
	var spots:=[]
	for y in range(zone.position.y,zone.end.y,STEP):
		for x in range(zone.position.x,zone.end.x,STEP): spots.append(Vector2i(x,y))
	while not open.is_empty():
		open.sort(); var at:Vector2i=open.pop_front()[2]
		if done.has(at): continue
		done[at]=true; var here:Vector3=tops[at]
		if Vector2(goal.x-here.x,goal.z-here.z).length()<=SPAN and clear(here,goal,near,heights,areas):
			var path:=[]
			while at!=Vector2i.MAX: path.push_front(at); at=back[at]
			return path
		for tile in spots:
			if done.has(tile): continue
			var middle:Vector3=Definitions.tile_center(tile); var length:=Vector2(middle.x-here.x,middle.z-here.z).length()
			if length>SPAN-.5 or cost.get(tile,INF)<=cost[at]+SPAN+length*.1: continue
			if not fits.has(tile): fits[tile]=world.placement_error(POLE,tile,0,-1,true).is_empty()
			if not fits[tile]: continue
			if not tops.has(tile): middle.y=Elevation.height_at(heights,middle)+TOP; tops[tile]=middle
			if not clear(here,tops[tile],near,heights,areas): continue
			cost[tile]=cost[at]+SPAN+length*.1; back[tile]=at; open.append([cost[tile]+Vector2(goal.x-middle.x,goal.z-middle.z).length(),cost[tile],tile])
	return null
