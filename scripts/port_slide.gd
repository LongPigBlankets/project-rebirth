extends RefCounted
## Ports that move to a shared edge (owner, 2026-12-25). Every port has its set place, where belts and pipes find it. When
## two modules touch and one gives what the other takes, a port that is still free moves to the nearest point of the edge
## they share, so the player need not line them up. A module also passes a good on to the next one it touches, if both have a
## port for it. Liquid metal and loose carbon move too, to a place that a runner or a trough can reach (molten_runners.gd,
## carbon_runs.gd). Machinery stands at some ports, so these never move: a lance, hot castings, shafts, cables.
const Tokens=preload("res://scripts/style_tokens.gd")
const PIPED:=["air","exhaust","heat","steam","hot_water","gas","liquid"]
const GOODS:=["palletized","bulk"]
const Runners:=preload("res://scripts/molten_runners.gd")
const MOLTEN:=["molten_iron","molten_steel","molten_glass"] # As molten_channel.gd has them.
const LAID:=["molten_iron","molten_steel","molten_glass","carbon"] # What a trough of its own is laid for.
const Carbon:=preload("res://scripts/carbon_runs.gd")
## What can be shared or passed on is taken from a store or a buffer. Air and fumes are made for one module at a time, but
## an Exhaust takes the fumes of every module that touches it, and an inlet for metal takes it from several furnaces.
const SHARED:=["heat","steam","hot_water","gas","liquid","palletized","bulk"]
const MANY:=["exhaust","molten_iron","molten_steel","molten_glass"]
const SIDES:=[Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]

static func _modules(): return load("res://scripts/industrial_modules.gd")
## Where a pipe that meets a slim chimney at the edge of its plot runs on to: the middle of it. Null for all other modules.
static func core(b) -> Variant: return b.world_position() if b.kind=="exhaust_tower" else null
static func moves(p:Dictionary) -> bool: return (p.transport in PIPED or p.transport in GOODS or (p.transport in MOLTEN and Runners.Channel.takes(p)) or p.transport=="carbon") and p.kind in ["in","out"] and p.get("connection_mode")!="routed"
static func _line(kind:String) -> bool: return kind in Definitions.WATER_PIPES or kind.begins_with("flat_conveyor_") or kind.begins_with("molten_channel_") or kind.begins_with("gas_pipe")
static func _shop(kind:String) -> bool: return _modules().Lines.store(kind)
## Whether an outlet can give an inlet what it takes. Ports that name no goods take whatever suits their class.
static func suits(p:Dictionary,q:Dictionary) -> bool:
	if p.kind!="out" or q.kind!="in" or not _modules().ports_suit(p,q): return false
	# Coolant comes from a Coolant Tank, not straight from a store of water.
	if p.transport=="liquid" and (q.id=="coolant_in")!=(p.id in ["coolant_out","coolant_on"]): return false
	if p.transport in GOODS and _shop(p.owner_kind) and _shop(q.owner_kind): return false # Two stores share one stock already.
	if p.id=="lance_out" and q.id!="carbon": return false # A lance blows into a chamber, not into another lance.
	return share(p,q)
static func share(p:Dictionary,q:Dictionary) -> bool:
	if p.transport!=q.transport: return false
	if p.transport in ["gas","liquid"]: return _modules().SnapPipes.same_good(p,q)
	if p.transport in MOLTEN: return _metals(p).any(func(good): return good in _metals(q))
	if p.transport not in GOODS: return true
	var one:=DataSchema.array(p.get("carries")); var two:=DataSchema.array(q.get("carries"))
	return one.is_empty() or two.is_empty() or one.any(func(good): return good in two)

static func _metals(p:Dictionary) -> Array:
	var named:=DataSchema.array(p.get("carries")); return named if not named.is_empty() else [Runners.Channel.METAL.get(p.transport,p.transport)]
static func _spread(p:Dictionary) -> bool: return p.transport in SHARED or p.transport in MOLTEN
## Where two modules can both bring a runner to the edge they share: [[point, tile of the first, way, runner, runner]].
static func _meeting(a,p:Dictionary,b,q:Dictionary,edges:Array) -> Array:
	var one:=Runners.places(a,p.id); var two:=Runners.places(b,q.id); var result:=[]
	for edge in edges:
		var way:=Vector2(edge[1]); var middle:=Vector2(Definitions.tile_center(edge[0]).x,Definitions.tile_center(edge[0]).z)+way
		for shift: float in [0.,.5,-.5,1.]:
			var point:=middle+Vector2(-way.y,way.x).abs()*shift; var key:=Runners.spot(point)
			if not one.is_empty() and not one.has([key,edge[1]]): continue
			if not two.is_empty() and not two.has([key,-edge[1]]): continue
			result.append([point,edge[0],edge[1],one.get([key,edge[1]],{}),two.get([key,-edge[1]],{})])
	return result

## What touches what: {id: {other id: [[tile of the first, way to the other]]}}, among modules with ports that can move.
static func touching(sites:Array) -> Dictionary:
	var at:={}; var result:={}
	for b in sites:
		result[b.id]={}
		var r:=Rect2i(b.tile,b.footprint())
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y):
				if x in [r.position.x,r.end.x-1] or y in [r.position.y,r.end.y-1]: at[Vector2i(x,y)]=b.id
	for b in sites:
		var r:=Rect2i(b.tile,b.footprint())
		for out in SIDES:
			for i in (r.size.y if out.x!=0 else r.size.x):
				var cell:=r.position+(Vector2i(r.size.x-1 if out.x>0 else 0,i) if out.x!=0 else Vector2i(i,r.size.y-1 if out.y>0 else 0))
				var other:int=at.get(cell+out,-1)
				if other<0 or other==b.id: continue
				if not result[b.id].has(other): result[b.id][other]=[]
				result[b.id][other].append([cell,out])
	return result
static func sites(buildings:Array) -> Array:
	return buildings.filter(func(b): return not _line(b.kind) and Definitions.BUILDING_TYPES.get(b.kind,{}).get("ports",[]).size()>0 and _modules().ports(b).any(moves))

## Every joint made by moving a port: [{from, out, to, in, cell, way, height, transport}], from the outlet's side. `more` is
## true where the outlet already serves another module. Only the buildings are needed, so the view can ask as well.
static func joints(buildings:Array,all:=[],touch:={}) -> Array:
	var Modules=_modules(); var result:=[]
	if all.is_empty(): all=sites(buildings); touch=touching(all)
	var by_id:={}; var ports:={}
	for b in all: by_id[b.id]=b; ports[b.id]=Modules.ports(b)
	# A belt, a channel or a Water Pipe at a port keeps it where it is.
	var lines:={}
	for b in buildings:
		if not _line(b.kind): continue
		var r:=Rect2i(b.tile,b.footprint())
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y): lines[Vector2i(x,y)]=true
	var taken:={}; var joined:={}; var spots:={}
	for id in all.map(func(b): return b.id):
		for p in ports[id]:
			if lines.has(p.cell+p.direction): taken[[id,p.id]]="line"
		for other in touch[id]:
			if other<id: continue
			var fixed:=[]
			for p in ports[id]:
				for q in ports[other]:
					if Modules.ports_match(p,q): fixed.append([p,q])
			for pair in fixed+Modules.SnapPipes.pairs(by_id[id],by_id[other]):
				taken[[id,pair[0].id]]="joint"; taken[[other,pair[1].id]]="joint"; joined[_key(id,other,pair[0])]=true
				for end in pair: spots[[end.cell,end.direction]]=true
	# The runners each yard has already: two metals may not cross there.
	var runs:={}
	for id in ports:
		runs[id]=[]
		for p in ports[id]:
			if p.transport in LAID and taken.has([id,p.id]): runs[id].append_array(Runners.ways(p.owner_kind,p.id).filter(func(way): return way.has("home")).map(func(way): return [p.transport,way]))
	var choices:=[]
	for id in touch:
		for other in touch[id]:
			for p in ports[id]:
				if p.kind!="out" or not moves(p): continue
				for q in ports[other]:
					if not moves(q) or (taken.has([other,q.id]) and q.transport not in MANY) or not suits(p,q) or joined.has(_key(id,other,p)): continue
					if taken.get([id,p.id],"")=="line" or (taken.has([id,p.id]) and not _spread(p)): continue
					var best:=1<<30
					if p.transport in MOLTEN: choices.append([-1000+(500 if taken.has([id,p.id]) else 0),id,p,other,q]); continue # First, as it can go to the fewest places.
					if p.transport=="carbon": choices.append([-400 if p.id=="lance_out" else -399 if q.id=="carbon_in" else -398,id,p,other,q]); continue # A lance comes before a shovel.
					for edge in touch[id][other]: best=mini(best,_far(edge,p,q))
					if p.transport=="air" and str(q.owner_kind).begins_with("process_chamber"): best-=200 # It cannot work without; a furnace can.
					choices.append([best+(1000 if taken.has([id,p.id]) else 0),id,p,other,q])
	choices.sort_custom(func(a,z): return a[0]<z[0] if a[0]!=z[0] else str(a[1],a[2].id,a[3],a[4].id)<str(z[1],z[2].id,z[3],z[4].id))
	for c in choices:
		var p:Dictionary=c[2]; var q:Dictionary=c[4]
		if (taken.has([c[3],q.id]) and q.transport not in MANY) or joined.has(_key(c[1],c[3],p)): continue
		var more:=taken.has([c[1],p.id])
		if more and not _spread(p): continue
		if p.transport in LAID:
			var chosen:=[]; var shortest:=INF
			for meet in _meeting(by_id[c[1]],p,by_id[c[3]],q,touch[c[1]][c[3]]):
				var far:float=meet[3].get("long",0.)+meet[4].get("long",0.)+(100. if spots.has([meet[1],meet[2]]) or spots.has([meet[1]+meet[2],-meet[2]]) else 0.)
				if far>=shortest: continue
				if [[c[1],meet[3]],[c[3],meet[4]]].any(func(end): return not end[1].is_empty() and runs[end[0]].any(func(run): return run[0]!=p.transport and Runners.cross(run[1],end[1]))): continue
				shortest=far; chosen=meet
			if chosen.is_empty(): continue
			for end in [[chosen[1],chosen[2]],[chosen[1]+chosen[2],-chosen[2]]]: spots[end]=true
			taken[[c[1],p.id]]="joint"; taken[[c[3],q.id]]="joint"; joined[_key(c[1],c[3],p)]=true
			for end in [[c[1],chosen[3]],[c[3],chosen[4]]]:
				if not end[1].is_empty(): runs[end[0]].append([p.transport,end[1]])
			result.append({"from":c[1],"out":p.id,"to":c[3],"in":q.id,"cell":chosen[1],"way":chosen[2],"height":Carbon.LEVEL if p.transport=="carbon" else Runners.Channel.LEVEL,"closed":p.id=="lance_out","transport":p.transport,"more":more,"at":chosen[0],"laid":not chosen[3].is_empty() and not chosen[4].is_empty()})
			continue
		var spot:=[]; var least:=1<<30
		for edge in touch[c[1]][c[3]]:
			var far:=_far(edge,p,q)+(100 if spots.has(edge) or spots.has([edge[0]+edge[1],-edge[1]]) else 0)
			if far<least: least=far; spot=edge
		spots[spot]=true; spots[[spot[0]+spot[1],-spot[1]]]=true
		taken[[c[1],p.id]]="joint"; taken[[c[3],q.id]]="joint"; joined[_key(c[1],c[3],p)]=true
		result.append({"from":c[1],"out":p.id,"to":c[3],"in":q.id,"cell":spot[0],"way":spot[1],"height":clampf(minf(p.height,q.height),.45,1.3),"transport":p.transport,"more":more,"core":core(by_id[c[3]])})
	return result
## The same for one module that is still being placed: only what touches it and what touches that can matter.
static func joints_at(buildings:Array,b) -> Array:
	var yard:=func(q) -> Rect2i: return Rect2i(q.tile,q.footprint()).grow(1)
	var near:Array=buildings.filter(func(q): return q.id!=b.id and yard.call(q).intersects(Rect2i(b.tile,b.footprint())))
	var around:Array=buildings.filter(func(q): return q.id!=b.id and q not in near and near.any(func(n): return yard.call(q).intersects(Rect2i(n.tile,n.footprint()))))
	return joints(near+around+[b]).filter(func(joint): return b.id in [joint.from,joint.to])
static func _key(a:int,b:int,p:Dictionary) -> Array: return [mini(a,b),maxi(a,b),p.transport]
static func _far(edge:Array,p:Dictionary,q:Dictionary) -> int:
	var one:Vector2i=(edge[0]-p.cell).abs(); var two:Vector2i=(edge[0]+edge[1]-q.cell).abs()
	return one.x+one.y+two.x+two.y+(0 if edge[1]==p.direction else 1)+(0 if edge[1]==-q.direction else 1)

## Inlets fed through the modules between them and whoever gives the good: [{from, out, to, in, via}]. `fed` holds the inlets
## that something reaches already, and `behind` finds what a Water Pipe on a port leads to: [outlet port, pipes] or nothing.
static func passes(all:Array,touch:Dictionary,fed:Dictionary,behind:Callable) -> Array:
	var Modules=_modules(); all=all.filter(func(b): return not touch[b.id].is_empty()); var ports:={}; var result:=[]
	for b in all:
		ports[b.id]=Modules.ports(b)
		for p in ports[b.id]: p.site_id=b.id
	for b in all:
		for q in ports[b.id]:
			if q.kind!="in" or q.transport not in SHARED or not moves(q) or fed.has([b.id,q.id]): continue
			var came:={b.id:-1}; var line:=[b.id]; var found:={}
			for id in line:
				if id!=b.id:
					for p in ports[id]:
						if found.is_empty() and p.kind=="in" and share(p,q):
							var far:Array=behind.call(id,p)
							if not far.is_empty() and far[0].site_id!=b.id and suits(far[0],q): found={"p":far[0],"last":id,"pipes":far[1]}
				if not found.is_empty(): break
				var next:Array=touch[id].keys(); next.sort()
				for other in next:
					if came.has(other) or not found.is_empty(): continue
					for p in ports[other]:
						# The first step is a joint of its own, which joints() has already made if it could.
						if found.is_empty() and id!=b.id and suits(p,q): found={"p":p,"last":id,"pipes":[]}
					if ports[other].any(func(p): return moves(p) and share(p,q) and not (p.transport in GOODS and _shop(p.owner_kind))): came[other]=id; line.append(other)
			if found.is_empty(): continue
			var via:=[]; var at:int=found.last
			while at!=b.id: via.append(at); at=came[at]
			result.append({"from":found.p.site_id,"out":found.p.id,"to":b.id,"in":q.id,"via":found.pipes+via,"transport":q.transport})
	return result

## How fumes pass from module to module to a stack that not all of them touch (owner, 2026-12-25): each furnace, Heat Source
## and Ventilation, and the Process Chamber between them, hands them to the neighbour nearest the stack, [{from, to, cell, way, height, transport}]. `made` are the
## joints already there, so that no two fittings stand in one place.
static func flues(buildings:Array,made:=[]) -> Array:
	var Modules=_modules(); var stacks:Array=Modules.Exhaust.STACKS; var givers:Array=Modules.VENTILATION_GRADES+Modules.FUME_SOURCES
	var all:=buildings.filter(func(b): return b.kind in stacks or b.kind in givers or b.kind=="process_chamber"); var result:=[]
	var line:=all.filter(func(b): return b.kind in stacks).map(func(b): return b.id)
	if line.is_empty() or line.size()==all.size(): return result
	for id in _modules().Gas.piped(buildings): # A Gas Pipe takes these to a stack that nothing here need touch.
		if id not in line: line.append(id)
	var touch:=touching(all); var by_id:={}; var used:={}
	for b in all: by_id[b.id]=b
	for joint in made: used[[joint.cell,joint.way]]=true; used[[joint.cell+joint.way,-joint.way]]=true
	for id in line: # Grows as it goes, nearest first.
		for other in touch[id]:
			if other in line: continue
			line.append(other)
			if by_id[id].kind in stacks and by_id[other].kind in givers: continue # Its own outlet serves it there.
			var spot:=[]; var least:=INF; var edges:Array=touch[other][id]
			for i in edges.size():
				var far:float=absf(i-(edges.size()-1)*.5)+(100. if used.has(edges[i]) else 0.)
				if far<least: least=far; spot=edges[i]
			used[spot]=true
			result.append({"from":other,"out":"","to":id,"in":"","cell":spot[0],"way":spot[1],"height":1.3,"transport":"exhaust","more":true,"core":core(by_id[id])})
	return result

## The fitting at the shared edge: a flanged stub for what is piped, a short roller bed for goods.
static func draw(joint:Dictionary,floor_at:float,glow:Material=null) -> Node3D:
	var way:=Vector3(joint.way.x,0,joint.way.y); var at:=Definitions.tile_center(joint.cell)+way
	var node:Node3D
	if joint.transport in LAID: # Where both modules lay runners of their own to the edge, only the preview needs one.
		node=Node3D.new() if joint.get("laid",false) and glow==null else Carbon.fitting(joint) if joint.transport=="carbon" else Runners.fitting(joint); node.position.y=floor_at
		if glow!=null:
			for mesh in node.find_children("*","MeshInstance3D",true,false): mesh.material_override=glow
	elif joint.transport in GOODS:
		node=load("res://scripts/conveyor_runs.gd").create("flat_conveyor_g1_single_half","")
		node.transform=Transform3D(Basis(Vector3.UP,atan2(way.x,way.z)).scaled_local(Vector3(.8,1.,.5)),at+Vector3.UP*floor_at)
		if glow!=null:
			for mesh in node.find_children("*","MeshInstance3D",true,false): mesh.material_override=glow
	else:
		var level:float=floor_at+joint.height
		var points:=PackedVector3Array([at-way*.45+Vector3.UP*level,at+way*.45+Vector3.UP*level])
		if joint.get("core")!=null: points.append(Vector3(joint.core.x,level,joint.core.z))
		node=_modules().SnapPipes.draw({"transport":joint.transport,"points":points,"floor":floor_at},glow)
	node.name="MovedPort_"+str(joint.transport)
	return node
