extends RefCounted
## Gas Pipe: carries fuel gases, and the fumes of furnaces, Heat Sources and Ventilation, from the module that gives them
## off to one that does not touch it (owner, 2026-12-25: "Fumes should be a gas and gas can travel via pipes"). It is
## laid like a conveyor and bends by itself (conveyor_route.gd). An outlet and an inlet joined by it work as if the two
## modules met. It runs either way, and a tee joins several outlets or shares one between several inlets. One pipe
## carries one gas. It lies near the ground and climbs to a higher port only where it ends. An Exhaust takes it at any free stretch of its wall.
const Channel:=preload("res://scripts/molten_channel.gd")
const STRAIGHT:="gas_pipe"
const CLASSES:=["gas","exhaust"]
const LEVEL:=.45
## Gas an hour by grade: 6 is the owner's (2026-12-25), the rest double like every goods line. Fumes are not held to it: they
## are counted in the Exhaust's own units, 100 or 500 an hour.
const RATE:=[6.,12.,24.,48.]
## How far inside its plot the Large Exhaust Chimney's brickwork stands. The small one is a slim chimney in the middle of its plot (port_slide.gd, core).
const REACH:={"exhaust_chimneys":1.3,"exhaust_tower":.5}
## Tiles of the plot where the soot is raked out: [the side, the tiles]. South on the Large Exhaust Chimney, north on the small one.
const KEPT:={"exhaust_chimneys":[Vector2i.DOWN,[Vector2i(1,4)]],"exhaust_tower":[Vector2i.UP,[Vector2i(0,0),Vector2i(1,0),Vector2i(2,0)]]}
const MIXED:="Two gases meet here · keep one gas to each pipe"

static func _modules(): return load("res://scripts/industrial_modules.gd")
static func is_pipe(kind:String) -> bool: return kind.begins_with(STRAIGHT)
static func takes(p:Dictionary) -> bool: return p.transport in CLASSES and p.kind in ["in","out"] and p.get("connection_mode")!="routed"
## Whether two ports deal in the same gas. A port that names none takes whatever stands at its own height.
static func same(p:Dictionary,q:Dictionary) -> bool:
	if p.transport!=q.transport: return false
	if p.transport=="exhaust": return true
	if DataSchema.array(p.get("carries")).is_empty() or DataSchema.array(q.get("carries")).is_empty(): return absf(float(p.height)-float(q.height))<.02
	return _modules().SnapPipes.same_good(p,q)
## The inlet an Exhaust has wherever a pipe meets its wall.
static func wall(b,cell:Vector2i,way:Vector2i) -> Dictionary:
	if b.kind not in _modules().Exhaust.STACKS or not Rect2i(b.tile,b.footprint()).has_point(cell): return {}
	var size:Vector2i=Definitions.BUILDINGS[b.kind].size
	var kept:Array=KEPT[b.kind]
	if way==_modules().rotate(kept[0],b.quarter_turns) and kept[1].any(func(x): return cell==b.tile+_modules().rotate(x,b.quarter_turns,size)): return {}
	var inlet:Array=_modules().ports(b).filter(func(p): return p.transport=="exhaust" and p.kind=="in")
	if inlet.is_empty(): return {}
	inlet[0].merge({"cell":cell,"direction":way,"height":LEVEL,"site_id":b.id,"wall":true,"core":_modules().Slide.core(b)},true)
	return inlet[0]

## Follows every pipe: {"ends", "pieces"} as molten_channel.gd has them, and `docks`, each port a pipe ends at.
static func survey(buildings:Array) -> Dictionary:
	var result:={"ends":{},"pieces":{},"docks":[]}
	var pieces:=buildings.filter(func(b): return is_pipe(b.kind))
	if pieces.is_empty(): return result
	var Modules=_modules(); var at:={}; var next:={}; var docked:={}; var open:={}
	for b in pieces:
		next[b.id]=[]; docked[b.id]=[]
		for out in Channel.openings(b): at[[Channel.mouth(b,out),out]]=b.id
	for key in at:
		var other:int=at.get([key[0]+key[1],-key[1]],-1)
		if other>=0: next[at[key]].append(other)
		else: open[key]=true
	for b in buildings:
		if is_pipe(b.kind) or not Modules.is_connectable(b): continue
		for p in Modules.ports(b):
			var key:=[p.cell+p.direction,-p.direction]
			if takes(p) and open.has(key): p.site_id=b.id; docked[at[key]].append(p); result.docks.append(p); open.erase(key)
	for b in buildings:
		if b.kind not in Modules.Exhaust.STACKS: continue
		for key in open.keys():
			var p:=wall(b,key[0]+key[1],-key[1])
			if not p.is_empty(): docked[at[key]].append(p); result.docks.append(p); open.erase(key)
	var seen:={}
	for b in pieces:
		if seen.has(b.id): continue
		var run:Array=[b.id]; seen[b.id]=true
		for id in run:
			for other in next[id]:
				if not seen.has(other): seen[other]=true; run.append(other)
		var sources:=[]; var inlets:=[]
		for id in run:
			for p in docked[id]: (sources if p.kind=="out" else inlets).append({"port":p,"piece":id})
		var mixed:=sources.any(func(one): return sources.any(func(two): return not same(one.port,two.port)))
		var joined:=[]
		if not mixed:
			for source in sources:
				for inlet in inlets:
					if inlet.port.site_id==source.port.site_id or not same(source.port,inlet.port) or not Modules.ports_suit(source.port,inlet.port): continue
					var via:=Channel._way(source.piece,inlet.piece,next)
					Channel._join(result.ends,source.port,inlet.port,via); Channel._join(result.ends,inlet.port,source.port,via)
					joined.append([source.port,inlet.port,via])
		for id in run: result.pieces[id]={"run":run[0],"sources":sources.size(),"inlets":inlets.size(),"mixed":mixed,"joined":joined,"gas":(sources+inlets)[0].port.transport if not (sources+inlets).is_empty() else ""}
	return result

## The machines whose fumes a finished pipe takes to an Exhaust. Those that touch them hand theirs on (port_slide.gd, flues).
static func piped(buildings:Array) -> Array:
	var by_id:={}; for b in buildings: by_id[b.id]=b
	var ends:Dictionary=survey(buildings).ends
	return ends.keys().filter(func(id): return by_id[id].kind not in _modules().Exhaust.STACKS and ends[id].get("exhaust",[]).any(func(end): return end.via.all(func(piece): return not by_id[piece].under_construction)))

## What a piece of pipe says about itself.
static func status(world,network,b) -> String:
	var run:Dictionary=network.gases.pieces.get(b.id,{})
	if run.is_empty() or run.sources+run.inlets==0: return "Open at both ends"
	if run.mixed: return MIXED
	if run.sources==0: return "Connect a furnace, a Heat Source or Ventilation" if run.gas=="exhaust" else "Connect a gas outlet"
	if run.joined.is_empty(): return "Connect an Exhaust" if run.gas=="exhaust" else "Connect a module that takes this gas"
	if run.gas=="exhaust":
		var load:=0.
		for site in _givers(world,network,run.joined.filter(func(pair): return b.id in pair[2])): load+=_fumes(site)
		return "Connected · no fumes now" if load<=0. else "Carrying fumes · %.0f an hour"%load
	var goods:=DataSchema.array(run.joined[0][0].get("carries")).filter(func(good): return good in DataSchema.array(run.joined[0][1].get("carries")))
	var used:Dictionary=network.gas_used
	if used.get("sent",{}).has(b.id) and world.elapsed-used.at<=Definitions.TICK and world.elapsed>=used.at:
		return "Carrying gas for %s · %.1f of %.0f an hour"%[Definitions.GOODS[used["for"][b.id]].name,used.sent[b.id],RATE[0]]
	return "Connected · carries %s, up to %.0f an hour"%[Definitions.GOODS[goods[0]].name if goods.size()==1 else "gas",RATE[0]]
static func _fumes(site) -> float:
	var total:=0.; var flow:=DataSchema.dictionary(site.stats.get("exhaust_flow"))
	for medium in flow: total+=DataSchema.number(flow[medium])
	return total
## Every machine whose fumes come by these joints: those at their ends and those that hand theirs on to them.
static func _givers(world,network,joined:Array) -> Array:
	var ids:=[]
	for pair in joined:
		if pair[0].site_id not in ids: ids.append(pair[0].site_id)
	for id in ids:
		for flue in network.flues:
			if flue.to==id and flue.from not in ids: ids.append(flue.from)
	return ids.map(func(id): return world.get_building(id)).filter(func(b): return b!=null)

## Where a pipe ends at a port that stands higher, or at an Exhaust's wall: the bit of pipe between, for snap_pipes.gd to draw.
static func fitting(p:Dictionary,ground:float) -> Dictionary:
	var out:=Vector3(p.direction.x,0,p.direction.y); var edge:=Definitions.tile_center(p.cell)+out; edge.y=ground
	var low:=Vector3.UP*LEVEL; var points:=PackedVector3Array()
	if p.get("wall",false):
		points=[edge+low+out*.1,edge+low-out*float(REACH.get(p.owner_kind,1.))]
		if p.get("core")!=null: points.append(Vector3(p.core.x,ground+LEVEL,p.core.z))
	elif absf(float(p.height)-LEVEL)<.02: return {}
	else: points=[edge+low+out*.15,edge+low+out*.5,edge+Vector3.UP*float(p.height)+out*.5,edge+Vector3.UP*float(p.height)-out*.25]
	return {"transport":p.transport,"points":points,"floor":ground+100.} # It hangs on the module, with no stands of its own.
