extends RefCounted
## Molten Metal Channel: an open, clay-lined trough that carries liquid metal and glass from the module that melts it
## to the ones that cast it. It is laid like a conveyor (conveyor_route.gd), but it really connects: an outlet and an
## inlet joined by a channel work as if the two modules touched. It is level, so it runs either way, and a splitter
## shares one source between several inlets, or joins several sources of the same metal. Different metals never share a
## channel, so they are never mixed. A single flat conveyor joins carbon outlets and inlets by the same rules.
const STRAIGHT:="molten_channel_g1"
const METHOD:="molten_channel"
## The port classes it takes, and the height every one of them stands at.
const CLASSES:=["molten_iron","molten_steel","molten_glass"]
## The good behind a class of port. Molten iron is called molten_hematite in the catalogue.
const METAL:={"molten_iron":"molten_hematite"}
const LEVEL:=.8
const FLOW:=[Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1),Vector2i(1,0)] # by quarter turn, as conveyor_runs.gd
const SIDE:=[Vector2i(1,0),Vector2i(0,1),Vector2i(-1,0),Vector2i(0,-1)]
static var surface:ShaderMaterial

static func is_channel(kind:String) -> bool: return kind.begins_with("molten_channel_")
const Runs:=preload("res://scripts/conveyor_runs.gd")
## The belts that work as a trough for carbon. A paired belt is two tiles wide and does not meet an inlet squarely.
static func is_trough(kind:String) -> bool: return kind.begins_with("flat_conveyor_") and "_single" in kind
static func loads(port:Dictionary) -> bool: return port.transport=="carbon" and port.kind in ["in","out"] and port.get("connection_mode")!="routed"
## Liquids that only stay liquid while they are hot enough to glow. Hot water, steam and oils go in pipes.
static func carries(good:String) -> bool: return good.begins_with("molten_")
static func takes(port:Dictionary) -> bool:
	return port.transport in CLASSES and port.kind in ["in","out"] and port.get("connection_mode")!="routed" and absf(float(port.get("height",-1.))-LEVEL)<.02

## The ways out of a piece.
static func openings(b) -> Array[Vector2i]:
	var turn:int=posmod(b.quarter_turns,4)
	var flow:Vector2i=FLOW[turn]
	if b.kind.ends_with("_corner"): return [-flow,SIDE[turn]]
	if b.kind.begins_with("flat_conveyor_") and b.kind.ends_with("_splitter"): return [flow,-flow,SIDE[turn],-SIDE[turn]] # A turntable: conveyor_splitter.gd.
	if b.kind.ends_with("_splitter") or b.kind.ends_with("_merge"): return [flow,-flow,SIDE[turn]]
	return [flow,-flow]
## The piece's own tile at that opening.
static func mouth(b,out:Vector2i) -> Vector2i:
	return b.tile+Vector2i(maxi(out.x,0),maxi(out.y,0))*(b.footprint()-Vector2i.ONE)

const SOURCE:=-1
const INLET:=-2
const OPEN:=-3
## Follows every channel. `ends` is {site: {port: [{site, port, via}]}}, where `via` are the pieces in between, and
## `pieces` is {channel: {sources, inlets}} with how many of each its channel reaches, and `mixed` where metals would meet.
## `trough` follows the belts that carry carbon instead.
static func survey(buildings:Array,ports:Array,trough:=false) -> Dictionary:
	var at:Dictionary={}
	var pieces:Array=[]
	for b in buildings:
		if not (is_trough(b.kind) if trough else is_channel(b.kind)): continue
		pieces.append(b)
		for out in openings(b): at[[mouth(b,out),out]]=b.id
	var result:={"ends":{},"pieces":{}}
	if pieces.is_empty(): return result
	var next:Dictionary={}
	var bends:Dictionary={}
	var meets:Dictionary={} # What stands at each way out of a belt: a belt's id, or SOURCE, INLET or OPEN.
	for b in pieces:
		next[b.id]=[]; meets[b.id]=[]
		if b.kind.ends_with("_corner"): bends[b.id]=true
		for out in openings(b):
			var other:int=at.get([mouth(b,out)+out,-out],-1)
			if other>=0: next[b.id].append(other)
			meets[b.id].append(other if other>=0 else OPEN)
	var docked:Dictionary={}
	var blunt:Dictionary={}
	for p in ports:
		if not (loads(p) if trough else takes(p)): continue
		var piece:int=at.get([p.cell+p.direction,-p.direction],-1)
		if piece>=0:
			if trough:
				var b=pieces.filter(func(q): return q.id==piece)[0]
				# The belt climbs into a hopper, and a branch cannot climb.
				if p.kind=="in" and (b.kind.ends_with("_merge") or b.kind.ends_with("_splitter")): blunt[piece]=true; continue
				for i in meets[piece].size():
					if openings(b)[i]==-p.direction and mouth(b,-p.direction)==p.cell+p.direction: meets[piece][i]=SOURCE if p.kind=="out" else INLET
			if not docked.has(piece): docked[piece]=[]
			docked[piece].append(p)
	var seen:Dictionary={}
	for b in pieces:
		if seen.has(b.id): continue
		var run:Array=[b.id]; seen[b.id]=true
		for id in run:
			for other in next[id]:
				if not seen.has(other): seen[other]=true; run.append(other)
		var sources:Array=[]; var inlets:Array=[]
		for id in run:
			for p in docked.get(id,[]): (sources if p.kind=="out" else inlets).append({"port":p,"piece":id})
		var mixed:=sources.any(func(source): return source.port.transport!=sources[0].port.transport)
		for id in run:
			result.pieces[id]={"sources":sources.size(),"inlets":inlets.size()}
			if mixed: result.pieces[id].mixed=true
			if trough: result.pieces[id].meets=meets[id]; result.pieces[id].bend=bends.has(id)
			if run.any(func(q): return blunt.has(q)): result.pieces[id].blunt=true
		if mixed: continue
		for source in sources:
			for inlet in inlets:
				if inlet.port.transport!=source.port.transport or inlet.port.site_id==source.port.site_id: continue
				var via:=_way(source.piece,inlet.piece,next)
				_join(result.ends,source.port,inlet.port,via)
				_join(result.ends,inlet.port,source.port,via)
	return result

static func _join(ends:Dictionary,from:Dictionary,to:Dictionary,via:Array) -> void:
	if not ends.has(from.site_id): ends[from.site_id]={}
	if not ends[from.site_id].has(from.id): ends[from.site_id][from.id]=[]
	ends[from.site_id][from.id].append({"site":to.site_id,"port":to.id,"via":via})

static func _way(from:int,to:int,next:Dictionary) -> Array:
	var came:Dictionary={from:-1}
	var line:Array=[from]
	for id in line:
		if id==to: break
		for other in next[id]:
			if not came.has(other): came[other]=id; line.append(other)
	var way:Array=[]
	while to>=0: way.append(to); to=came[to]
	way.reverse()
	return way

## What each piece carries now, and what it says about itself.
static func tick(world,network) -> void:
	var full:Dictionary={}
	var ways:Dictionary={}
	for site in network.channels.ends:
		var source=world.get_building(site)
		for port in network.channels.ends[site]:
			for end in network.channels.ends[site][port]:
				var inlet=world.get_building(end.site)
				if inlet==null or not world.usable_building(source) or not network.open(world,end): continue
				var transport:=_pours(world,source,port)
				if transport.is_empty(): continue
				var good:=_running(world,source,inlet,transport)
				if not good.is_empty():
					for id in end.via: full[id]=good
					if transport=="carbon": _head(network.channels.pieces,end.via,ways)
	for b in world.buildings:
		if b.kind=="furnace" or b.kind=="process_chamber": # Their own iron runners.
			var iron:=""
			if world.usable_building(b):
				for other in network.reached(world,b,"molten_iron"):
					if iron.is_empty(): iron=_running(world,b if b.kind=="furnace" else other,other if b.kind=="furnace" else b,"molten_iron")
			if iron!=b.stats.get("flow",""): b.stats.flow=iron
			continue
		var belt:=is_trough(b.kind)
		if not (belt or is_channel(b.kind)) or b.under_construction: continue
		if belt and network.channels.pieces.get(b.id,{}).get("sources",0)+network.channels.pieces.get(b.id,{}).get("inlets",0)==0:
			for key in ["flow","trough","trough_way"]: b.stats.erase(key)
			if network.channels.pieces.get(b.id,{}).has("blunt"): b.status=BLUNT
			continue # goods_lines.gd says what other goods it carries.
		b.stats.flow=full.get(b.id,"")
		if belt:
			b.stats.trough=network.channels.pieces[b.id].meets.map(func(id): return "belt" if id>=0 else {SOURCE:"source",INLET:"inlet"}.get(id,""))
			b.stats.trough_way=ways.get(b.id,[0,0])
		if not world.usable_building(b): b.status="Unavailable"; continue
		var run:Dictionary=network.channels.pieces.get(b.id,{"sources":0,"inlets":0})
		if not b.stats.flow.is_empty(): b.status="Carrying "+Definitions.GOODS[b.stats.flow].name
		elif run.has("mixed"): b.status="Two metals meet here · keep one metal to each channel"
		elif run.has("blunt"): b.status=BLUNT
		elif run.sources==0: b.status="Connect a Carbon Source" if belt else "Connect a molten outlet"
		elif run.inlets==0: b.status="Connect a Process Chamber or an Injection Lance" if belt else "Connect a Process Chamber or Casting Mould"
		else: b.status="Connected · empty"
const BLUNT:="A merge or splitter cannot climb to an inlet · put a straight section or a bend between them"
## Which way each belt runs: 1 towards the end it is laid to (a bend's side, a merge's head), -1 the other way, and the
## same for a merge's branch, where 1 is out of the belt.
static func _head(pieces:Dictionary,via:Array,ways:Dictionary) -> void:
	for i in via.size():
		var meets:Array=pieces[via[i]].meets
		var out:int=meets.find(via[i+1] if i<via.size()-1 else INLET); var into:int=meets.find(via[i-1] if i>0 else SOURCE)
		var way:Array=ways.get(via[i],[0,0])
		if meets.size()==4: way=[into,out] # A splitter's two sides.
		elif meets.size()==3:
			if out==2: way[1]=1
			if into==2: way[1]=-1
			if out==0 or into==1: way[0]=1
			elif out==1 or into==0: way[0]=-1
		else: way[0]=1 if (out==0)==(not _bend(pieces[via[i]])) else -1
		ways[via[i]]=way
static func _bend(piece:Dictionary) -> bool: return piece.get("bend",false)
## The class of metal that leaves by this port, or nothing if it is an inlet.
static func _pours(world,source,port:String) -> String:
	for p in world.Industry.ports(source):
		if p.id==port and p.kind=="out": return p.transport
	return ""
## What runs from one module to the other. The module below takes its metal at the start of a batch, and the pour lasts
## as long as the batch.
static func _running(world,source,inlet,transport:String) -> String:
	var good:=_molten(source.inventory_buffers,transport)
	if transport=="carbon": return "carbon" if not good.is_empty() or source.status.begins_with("Producing") else ""
	if good.is_empty() and world.usable_building(inlet) and (inlet.status=="Casting" or inlet.status.begins_with("Processing")): good=_molten(inlet.inventory_buffers,transport)
	return good
static func _molten(buffers:Dictionary,transport:String) -> String:
	var metal:String=METAL.get(transport,transport)
	for token in buffers:
		if str(token).get_slice("@",0)==metal and float(buffers[token])>0.: return metal
	return ""

## Gives the metal its moving surface. It stays out of sight until the channel carries some.
## Metal in a trough of its own, metal_*, shows while the building's `flow` runs; steel_* is the chamber's own business.
static func dress(node:Node3D,full:bool=false) -> void:
	if surface==null: surface=ShaderMaterial.new(); surface.shader=preload("res://shaders/molten_metal.gdshader"); surface.resource_name="Molten_Metal"
	for mesh in node.find_children("metal_*","MeshInstance3D",true,false)+node.find_children("steel_*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count(): mesh.set_surface_override_material(i,surface)
		mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.visible=full
static func fill(node:Node3D,full:bool) -> void:
	if node.get_meta("molten_full",false)==full: return
	node.set_meta("molten_full",full)
	for mesh in node.find_children("metal_*","MeshInstance3D",true,false): mesh.visible=full
