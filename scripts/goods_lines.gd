extends RefCounted
## What conveyors, troughs, channels and pipes carry, and how fast. A belt that joins a goods outlet to an inlet takes the
## finished goods from the one to the other, so nobody has to haul them. Loose goods run in a trough and need a single belt.
## Goods run from the outlet to the inlet, whichever way the belt was laid. Everything on one belt shares its rate.
## Goods belong to the settlement's one stock, so what reaches a store or a module is in stock. A belt from a store to a
## module shows the goods the module draws; it would draw them without the belt too.
const Channel=preload("res://scripts/molten_channel.gd")
const Splitter=preload("res://scripts/conveyor_splitter.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const Mixed=preload("res://scripts/mixed_store.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
## Units an hour by grade (grade 1: owner, 2026-12-25; the others are provisional). A paired conveyor carries twice that.
const RATE:=[30.,60.,120.,240.]
const LEVEL:=.8
const PACKED:=["palletized"]
const LOOSE:=["bulk","carbon"]
## Modules that hand finished goods to a belt at their outlet. Without one, the goods are set down there for a hauler.
const SETS_OUT:={"cooling":{"steel":["steel"]},"digsite":{"ore":["hematite"]},"carbon_feeder":{"carbon":["carbon"]}}
const TRAY:=60. # What may wait at an outlet for the belt before the module stops.
const SHOWN:=900. # Seconds of game time a belt still shows the last good it moved.
const DOCK:=-1
const SPOUT:=-2
const OPEN:=-3

static func belt(kind:String) -> bool: return kind.begins_with("flat_conveyor_")
static func grade(kind:String) -> int:
	var at:=kind.find("_g")
	return clampi(int(kind.substr(at+2,1)),1,4) if at>=0 and kind.substr(at+2,1).is_valid_int() else 1
static func rate(kind:String) -> float: return RATE[grade(kind)-1]*(2. if "_double" in kind else 1.)
static func store(kind:String) -> bool: return Loose.is_store(kind) or Pallets.is_store(kind) or Mixed.is_store(kind)
## Whether a belt meets this port. Paired belts have no side boards, so they take packed goods only.
static func docks(port:Dictionary,paired:=false) -> bool:
	if port.kind not in ["in","out"] or port.get("connection_mode")=="routed": return false
	if port.transport=="carbon": return port.kind=="out" and not paired # It drops down a spout.
	if absf(float(port.get("height",-1.))-LEVEL)>=.02: return false
	return port.transport in PACKED or (not paired and port.transport=="bulk")
static func accepts(b,good:String,port:="") -> bool:
	if Mixed.is_store(b.kind): return Mixed.takes(good) and (port.begins_with("loose") if Mixed.form(good)=="loose" else port.begins_with("goods"))
	if Loose.is_store(b.kind): return Loose.loose(good) and (not b.stats.has("loose_good") or Loose.good(b)==good)
	if Pallets.is_store(b.kind): return Pallets.takes(good)
	return good in needs(b)
static func needs(b) -> Array:
	var recipe:Dictionary=Definitions.RECIPES.get(b.current_recipe,{})
	return recipe.get("consumes",[]).map(func(e): return e.good).filter(func(id): return not Definitions.building_only(id))

# ---------------------------------------------------------------- what joins what

static func _edge(b,out:Vector2i) -> Array:
	var r:=Rect2i(b.tile,b.footprint()); var tiles:=[]
	for x in range(r.position.x,r.end.x):
		for y in range(r.position.y,r.end.y):
			if not r.has_point(Vector2i(x,y)+out): tiles.append(Vector2i(x,y))
	return tiles
## `lines` are {from, out, to, in, via, ways}: the pieces on the way and, for each, which opening goods enter and leave by.
## `pieces` is {belt: {outlets, inlets, meets, loose}}.
static func survey(buildings:Array,ports:Array,links:Dictionary) -> Dictionary:
	var result:={"lines":[],"pieces":{}}
	var at:={}; var belts:={}; var next:={}; var docked:={}
	for b in buildings:
		if not belt(b.kind): continue
		belts[b.id]=b; next[b.id]=[]; docked[b.id]=[]
		for out in Channel.openings(b):
			for tile in _edge(b,out): at[[tile,out]]=b.id
	for id in belts:
		var meets:=[]
		for out in Channel.openings(belts[id]):
			var other:=OPEN
			for tile in _edge(belts[id],out):
				if other==OPEN: other=at.get([tile+out,-out],OPEN)
			if other>=0 and other not in next[id]: next[id].append(other)
			meets.append(other)
		result.pieces[id]={"outlets":0,"inlets":0,"meets":meets,"loose":false}
	ports=ports.filter(func(p): return not belts.has(p.site_id)) # A belt's own ends are not a machine's.
	for p in ports:
		var id:int=at.get([p.cell+p.direction,-p.direction],-1)
		if id<0 or not docks(p,"_double" in belts[id].kind): continue
		docked[id].append(p); result.pieces[id].meets[Channel.openings(belts[id]).find(-p.direction)]=SPOUT if p.transport=="carbon" else DOCK
	# Modules that stand flush, outlet to inlet, hand goods straight over.
	for p in ports:
		if p.kind!="out" or not docks(p): continue
		var other:int=links.get(p.site_id,{}).get(p.id,-1)
		if other<0: continue
		for q in ports:
			if q.site_id==other and q.kind=="in" and docks(q) and q.cell==p.cell+p.direction and q.direction==-p.direction: result.lines.append({"from":p.site_id,"out":p.id,"to":other,"in":q.id,"via":[],"ways":{}})
	var seen:={}
	for first in belts:
		if seen.has(first): continue
		var run:=[first]; seen[first]=true
		for id in run:
			for other in next[id]:
				if not seen.has(other): seen[other]=true; run.append(other)
		var outlets:=[]; var inlets:=[]; var loose:=false
		for id in run:
			for p in docked[id]:
				(outlets if p.kind=="out" else inlets).append([p,id]); loose=loose or p.transport in LOOSE
		for id in run: result.pieces[id].merge({"outlets":outlets.size(),"inlets":inlets.size(),"loose":loose},true)
		for a in outlets:
			for z in inlets:
				if a[0].site_id==z[0].site_id: continue
				var via:=Channel._way(a[1],z[1],next); var ways:={}
				for i in via.size():
					var outs:Array[Vector2i]=Channel.openings(belts[via[i]]); var meets:Array=result.pieces[via[i]].meets
					ways[via[i]]=[outs.find(-a[0].direction) if i==0 else meets.find(via[i-1]),outs.find(-z[0].direction) if i==via.size()-1 else meets.find(via[i+1])]
				result.lines.append({"from":a[0].site_id,"out":a[0].id,"to":z[0].site_id,"in":z[0].id,"via":via,"ways":ways})
	return result

static func works(world,line:Dictionary) -> bool:
	return world.usable_building(world.get_building(line.to)) and (line.via+line.get("through",[])).all(func(id): return world.usable_building(world.get_building(id))) and Splitter.passes(world,line)
## The belts that can take this good away from an outlet now.
static func leaving(world,network,b,port:String,good:String) -> Array:
	if network.dirty: network.rebuild(world)
	return network.goods.lines.filter(func(line): return line.from==b.id and line.out==port and works(world,line) and accepts(world.get_building(line.to),good,line["in"]))
## Hands a finished good to the belt at the outlet. False if there is none, and the good must be set down.
static func hand_over(world,network,b,port:String,good:String,amount:float,level:int=1) -> bool:
	if leaving(world,network,b,port,good).is_empty(): return false
	Inventory.add(b.inventory_buffers,good,amount,level)
	return true
static func waiting(b,port:String) -> float:
	var sum:=0.
	for good in SETS_OUT.get(b.kind,{}).get(port,[]): sum+=Inventory.quantity(b.inventory_buffers,good)
	return sum
static func jammed(b,port:String) -> bool: return waiting(b,port)>=TRAY

# ---------------------------------------------------------------- carrying

static func tick(world,network) -> void:
	var lines:Array=network.goods.lines
	var credit:Dictionary=network.credit
	for id in network.goods.pieces: _earn(credit,id,rate(world.get_building(id).kind))
	for line in lines:
		if line.via.is_empty(): _earn(credit,[line.from,line.out],rate(world.get_building(line.from).kind))
	var turns:=lines.duplicate() # Of the lines that share a belt, the one that has waited longest goes first.
	turns.sort_custom(func(a,z): return a.get("at",-1.)<z.get("at",-1.))
	for line in Splitter.order(world,turns):
		if not works(world,line): continue
		var from=world.get_building(line.from); var to=world.get_building(line.to)
		if from==null: continue
		if store(from.kind):
			if store(to.kind) or not world.usable_building(from): continue
			for good in needs(to):
				if accepts(from,good,line.out) and to.operation_working and Inventory.quantity(world.stock,good)>0.: _show(world,network,line,good); break
			continue
		if from.kind=="carbon_feeder" and network.connections(from).has("carbon"): continue # A chamber comes first.
		for token in from.inventory_buffers.keys():
			var good:=Inventory.good(token)
			if good not in SETS_OUT.get(from.kind,{}).get(line.out,[]) or not accepts(to,good,line["in"]): continue
			var keys:Array=line.via if not line.via.is_empty() else [[line.from,line.out]]
			var able:float=keys.reduce(func(least,key): return minf(least,credit.get(key,0.)),INF)
			var moved:=floorf(minf(able,float(from.inventory_buffers[token]))+.0001)
			if moved<1.: continue
			for key in keys: credit[key]-=moved
			Inventory.take(from.inventory_buffers,{token:moved}); Inventory.add(world.stock,good,moved,Inventory.grade(token))
			if Loose.is_store(to.kind) and not to.stats.has("loose_good"): Loose.set_good(to,good)
			line.at=world.elapsed; Splitter.sent(world,line,moved); _show(world,network,line,good)
	_set_down(world,network)
	_report(world,network)
static func _earn(credit:Dictionary,key,hourly:float) -> void:
	var gain:=hourly*Definitions.TICK/3600.
	credit[key]=minf(float(credit.get(key,0.))+gain,gain+1.) # Whole pieces only, so a slow belt saves up for the next one.
static func _show(world,network,line:Dictionary,good:String) -> void:
	for id in line.via: network.moved[id]={"good":good,"way":line.ways[id],"at":world.elapsed}
## A belt was taken away while goods waited for it.
static func _set_down(world,network) -> void:
	for b in world.buildings:
		if b.kind not in ["cooling","digsite"] or b.under_construction: continue
		for port in SETS_OUT[b.kind]:
			for token in b.inventory_buffers.keys():
				var good:=Inventory.good(token); var amount:=floori(float(b.inventory_buffers[token]))
				if good not in SETS_OUT[b.kind][port] or amount<1 or not leaving(world,network,b,port,good).is_empty(): continue
				Inventory.take(b.inventory_buffers,{token:amount})
				world.drop_goods(good,amount,world.Industry.outlet(b,port),false,Inventory.grade(token))
static func _report(world,network) -> void:
	for id in network.goods.pieces:
		var b=world.get_building(id)
		if b==null or b.under_construction: continue
		if Splitter.is_splitter(b.kind): Splitter.report(world,network,b)
		var piece:Dictionary=network.goods.pieces[id]; var last:Dictionary=network.moved.get(id,{})
		var on:bool=not last.is_empty() and world.elapsed-last.at<SHOWN and world.elapsed>=last.at and world.usable_building(b)
		if on: b.stats.line={"good":last.good,"way":last.way}
		else: b.stats.erase("line")
		var feeds:bool=network.channels.pieces.get(id,{}).get("inlets",0)>0 # A trough to a chamber or a lance: molten_channel.gd looks after it.
		if feeds and not on: continue
		if piece.outlets+piece.inlets>0 and piece.loose and Channel.is_trough(b.kind):
			if not feeds: b.stats.trough=piece.meets.map(func(m): return "" if m==OPEN else "source" if m==SPOUT else "belt")
			b.stats.flow=last.good if on and Loose.loose(last.good) else ""
			if on: b.stats.trough_way=_trough_way(b.kind,last.way)
		if not world.usable_building(b): b.status="Unavailable"
		elif on: b.status="Carrying %s · up to %.0f an hour"%[Definitions.GOODS[last.good].name,rate(b.kind)]
		elif piece.outlets+piece.inlets==0:
			if not network.channels.pieces.has(id) or network.channels.pieces[id].sources==0: b.status="Connect a goods outlet to a store or a module · carries up to %.0f an hour"%rate(b.kind)
		elif piece.outlets==0: b.status="Connect a module or a store that gives out goods"
		elif piece.inlets==0: b.status="Connect a store, or a module that uses these goods"
		else: b.status="Connected · empty"
## The way in carbon_trough.gd's terms: along the belt, and along a merge's branch.
static func _trough_way(kind:String,way:Array) -> Array:
	if Splitter.is_splitter(kind): return way
	if Channel.is_trough(kind) and kind.ends_with("_merge"):
		return [1 if way[1]==0 or way[0]==1 else -1,1 if way[1]==2 else -1 if way[0]==2 else 0]
	return [1 if (way[1]==0)==(not kind.ends_with("_corner")) else -1,0]

# ---------------------------------------------------------------- molten metal

## Metal is drawn a whole batch at a time, so a channel may use up to an hour of its rate at once.
static func refill(world,network) -> void:
	for b in world.buildings:
		if Channel.is_channel(b.kind): network.credit[b.id]=minf(rate(b.kind),float(network.credit.get(b.id,rate(b.kind)))+rate(b.kind)*Definitions.TICK/3600.)
static func _via(network,b,port:String,source:int) -> Array:
	if network.links.get(b.id,{}).get(port,-1)==source: return []
	for end in network.channels.ends.get(b.id,{}).get(port,[]):
		if end.site==source: return end.via
	return []
## Shares a batch out between the modules that supply it, the fullest first, within what the channels still have room for.
## Returns [[source, amount]], or nothing if they cannot bring it all.
static func pull(network,b,port:String,sources:Array,token:String,amount:float) -> Array:
	var left:={}; var shares:=[]
	sources=sources.duplicate(); sources.sort_custom(func(a,z): return float(a.inventory_buffers.get(token,0.))>float(z.inventory_buffers.get(token,0.)))
	for source in sources:
		var via:=_via(network,b,port,source.id)
		var share:=minf(amount,float(source.inventory_buffers.get(token,0.)))
		for id in via: share=minf(share,float(left.get(id,network.credit.get(id,RATE[0]))))
		if share<=0.: continue
		for id in via: left[id]=float(left.get(id,network.credit.get(id,RATE[0])))-share
		shares.append([source,share]); amount-=share
	return shares if amount<=.0001 else []
static func spend(network,b,port:String,shares:Array,token:String) -> void:
	for share in shares:
		Inventory.take(share[0].inventory_buffers,{token:share[1]})
		for id in _via(network,b,port,share[0].id): network.credit[id]=float(network.credit.get(id,RATE[0]))-share[1]
const FULL:="The Molten Metal Channel is full · it carries 30 an hour"

# ---------------------------------------------------------------- pipes

static func pipe(kind:String) -> bool: return kind in Definitions.WATER_PIPES
## The Water Pipes between a port and whatever stands at their far end.
static func pipes(world,network,from,port:String) -> Array:
	var result:=[]; var previous=from; var next=network.connected(world,from,port)
	while next!=null and next.kind in Definitions.COLD_WATER_PIPES and next.id not in result:
		result.append(next.id)
		var away:="b" if network.links[next.id].get("a")==previous.id else "a"
		previous=next; next=network.connected(world,previous,away)
	return result
## What one pipe lets through in a tick: a Water Pipe is grade 1, and a pipe between two modules is as good as the lesser.
static func flow(a,b,through:Array) -> float:
	var level:=1 if not through.is_empty() else mini(grade(a.kind),grade(b.kind))
	return RATE[level-1]*Definitions.TICK/3600.
static func wet(world,network,through:Array,good:String) -> void:
	for id in through: network.moved[id]={"good":good,"at":world.elapsed}
static func pipe_status(world,network,b) -> String:
	var last:Dictionary=network.moved.get(b.id,{})
	if b.stats.connections.size()<2: return "Open pipe end"
	if last.is_empty() or world.elapsed-last.at>=SHOWN or world.elapsed<last.at: return "Pipe connected · carries up to %.0f an hour"%RATE[0]
	return "Carrying %s · up to %.0f an hour"%[Definitions.GOODS[last.good].name,RATE[0]]
