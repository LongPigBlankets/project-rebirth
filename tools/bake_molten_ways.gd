extends SceneTree
## Finds the ways a runner for liquid metal, or a trough for loose carbon, can take across the yard of a steelworks module, from each half metre of the
## plot's edge to the machine, clear of everything that stands there. Loose stock (Yard_*) may step aside; it is listed.
## godot --headless --path . -s tools/bake_molten_ways.gd     writes data/molten_ways.json
## Run it again after a change to the models of the furnace, the Process Chamber, the Casting Mould, the Carbon Source or the
## Injection Lance.
## The grid in metres, and half the width of the trough on its piers. Small plots have a finer grid and a slimmer trough.
var G:=.25
var HALF:=.5
const LOW:=.2            # What stands between these heights is in the way. The paving is lower, pipes overhead are higher.
var HIGH:=1.35
const TURN:=5            # What an eighth of a turn costs, in grid steps of 5.
const DIRS:=[Vector2i(1,0),Vector2i(1,1),Vector2i(0,1),Vector2i(-1,1),Vector2i(-1,0),Vector2i(-1,-1),Vector2i(0,-1),Vector2i(1,-1)]
## `tail` is the fixed last part of the way, into the machine. `ring` taps the drum's wall anywhere at that distance from
## the middle. `ends` are places against a machine to choose from, each with its last point. `line` meets the module's own channel. `longest` is the farthest metal may run.
const JOBS:=[
	["furnace","molten_iron",{"ends":[[7.88,3.64,7.21,2.9],[7.88,-3.64,7.21,-2.9]],"home":[[7.88,9.],[7.88,3.64],[7.21,2.9]],"longest":24.}],
	["process_chamber","molten_iron",{"tail":[[-19.2,-18.25],[-18.2,-18.25],[-17.5,-17.55]],"home":[[-19.2,-11.],[-19.2,-18.25],[-18.2,-18.25],[-17.5,-17.55]],"longest":60.}],
	["process_chamber","molten",{"ring":14.75,"wall":13.3,"home":[[-11.,17.4],[-7.,12.9],[-6.25,11.4]],"longest":32.}],
	["casting_mould","molten",{"line":[-9.25,-4.,-11.],"home":[[-4.,-11.]],"longest":14.}],
	# Carbon travels 1.2 m up (carbon_runs.gd). The Lance slides out through its sleeve, so its outlet has one place.
	["process_chamber","carbon",{"half":.45,"high":1.55,"without":["CarbonPipe"],"ends":[[9.,-17.75,9.,-17.05]],"home":[[9.,-17.05]],"longest":36.}],
	["carbon_feeder","carbon",{"grid":.2,"half":.36,"high":1.55,"ends":[[-5.,.2,-5.,-.36],[-5.,-2.2,-5.,-1.66]],"home":[[-5.5,-1.]],"longest":20.}],
	["injection_lance","carbon_in",{"grid":.2,"half":.36,"high":1.55,"ends":[[4.8,.4,4.8,-.14],[4.8,-2.8,4.8,-2.06],[3.4,-.8,3.94,-.8]],"home":[[5.6,-1.]],"longest":20.}],
	["injection_lance","lance_out",{"home":[[-5.,9.5]],"longest":0.}],
]
func _init() -> void: run.call_deferred()
func run() -> void:
	create_timer(170).timeout.connect(func(): print("STOPPED"); quit(1))
	var result:={}
	for job in JOBS:
		if not result.has(job[0]): result[job[0]]={}
		var made:=await ways(job[0],job[1],job[2]); result[job[0]][job[1]]=made
		var by:={}
		for way in made: by[way.side]=by.get(way.side,0)+1
		print("%s %s: %d places %s"%[job[0],job[1],made.size(),by])
	var lines:=PackedStringArray()
	for kind in result:
		var ports:=PackedStringArray()
		for port in result[kind]: ports.append('    "%s": [\n      %s\n    ]'%[port,",\n      ".join(result[kind][port].map(func(way): return JSON.stringify(way)))])
		lines.append('  "%s": {\n%s\n  }'%[kind,",\n".join(ports)])
	FileAccess.open("res://data/molten_ways.json",FileAccess.WRITE).store_string("{\n%s\n}\n"%",\n".join(lines)); print("DONE"); quit()

func solids(model:Node3D,without:=[]) -> Dictionary: ## {node name: {cell: true}} of what stands in the way, near the ground.
	var found:={}
	for n in model.find_children("*","MeshInstance3D",true,false):
		var whose:=str(n.get_parent().name)
		if whose in ["IronRunner","SteelRunner","Ruin","CarbonHopper"]+without or str(n.name).begins_with("metal"): continue
		if n.visibility_range_begin>0.: continue
		var key:=whose if whose.begins_with("Yard_") else ""
		if not found.has(key): found[key]={}
		var faces:PackedVector3Array=n.mesh.get_faces(); var at:Transform3D=n.transform; var up:Node=n.get_parent()
		while up!=model: at=(up as Node3D).transform*at; up=up.get_parent()
		for i in range(0,faces.size(),3):
			var a:Vector3=at*faces[i]; var b:Vector3=at*faces[i+1]; var c:Vector3=at*faces[i+2]
			if minf(a.y,minf(b.y,c.y))>HIGH or maxf(a.y,maxf(b.y,c.y))<LOW: continue
			var steps:=clampi(ceili(maxf(a.distance_to(b),maxf(b.distance_to(c),c.distance_to(a)))/(G*.6)),1,160)
			for u in steps+1:
				for v in steps+1-u:
					var p:Vector3=a+(b-a)*(float(u)/steps)+(c-a)*(float(v)/steps)
					if p.y>=LOW and p.y<=HIGH: found[key][cell(p.x,p.z)]=true
	return found
func cell(x:float,z:float) -> Vector2i: return Vector2i(roundi(x/G),roundi(z/G))

func ways(kind:String,port:String,job:Dictionary) -> Array:
	G=job.get("grid",.25); HALF=job.get("half",.5); HIGH=job.get("high",1.35)
	var model:Node3D=load("res://scripts/power_factory.gd" if kind=="injection_lance" else "res://scripts/steel_factory.gd").create(kind); root.add_child(model); await process_frame
	var size:Vector2i=Definitions.BUILDINGS[kind].size; var solid:=solids(model,job.get("without",[])); var blocked:={}
	var swell:=[]
	for x in range(-3,4):
		for y in range(-3,4):
			if Vector2(x,y).length()*G<HALF+(.01 if G>.2 else -.01): swell.append(Vector2i(x,y))
	for c in solid.get("",{}):
		for d in swell: blocked[c+d]=true
	# The end of the way stands against its machine, so nothing is in the way there.
	var tail:Array=job.get("tail",[])
	if not tail.is_empty():
		for x in range(-3,4):
			for y in range(-3,4): blocked.erase(cell(tail[0][0],tail[0][1])+Vector2i(x,y))
	for end in job.get("ends",[]):
		for x in range(-2,3):
			for y in range(-2,3): blocked.erase(cell(end[0],end[1])+Vector2i(x,y))
	if job.has("line"):
		for x in range(cell(job.line[0]-1.,0).x,cell(job.line[1],0).x+1):
			for y in range(-6,7): blocked.erase(Vector2i(x,cell(0,job.line[2]).y+y))
	# Backwards from the machine to every place on the edge.
	var goals:=[]
	if not tail.is_empty(): goals.append(cell(tail[0][0],tail[0][1]))
	for end in job.get("ends",[]): goals.append(cell(end[0],end[1]))
	if job.has("line"):
		for x in range(cell(job.line[0],0).x,cell(job.line[1],0).x+1): goals.append(Vector2i(x,cell(0,job.line[2]).y))
	if job.has("ring"):
		for turn in 120:
			var g:=cell(job.ring*cos(TAU*turn/120.),job.ring*sin(TAU*turn/120.))
			if not blocked.has(g) and g not in goals: goals.append(g)
	var edge:=Vector2i(roundi(size.x/G),roundi(size.y/G)); var inside:=Rect2i(-edge+Vector2i(2,2),edge*2-Vector2i(3,3))
	var best:={}; var came:={}; var queue:={}
	for g in goals:
		for d in 8:
			if job.has("ring") and Vector2(g).normalized().dot(Vector2(DIRS[d]).normalized())<.9: continue # Straight out of the wall.
			if job.has("line") and DIRS[d].x!=0: continue
			best[[g,d]]=0; queue[0]=queue.get(0,[])+[[g,d]]
	var cost:=0; var last:=0
	while cost<=last:
		for state in queue.get(cost,[]):
			if best[state]!=cost: continue
			for turn in [-1,0,1]:
				var d:int=posmod(state[1]+turn,8); var next:Vector2i=state[0]+DIRS[d]
				if not inside.has_point(next) or blocked.has(next): continue
				var sum:int=cost+(7 if DIRS[d].x!=0 and DIRS[d].y!=0 else 5)+absi(turn)*TURN*4
				if sum>=best.get([next,d],1<<30): continue
				best[[next,d]]=sum; came[[next,d]]=state; last=maxi(last,sum)
				if not queue.has(sum): queue[sum]=[]
				queue[sum].append([next,d])
		queue.erase(cost); cost+=1
	var home:=preload("res://scripts/asset_contract.gd").position(Definitions.BUILDING_TYPES[kind].ports.filter(func(p): return p.id==port)[0],[size.x,size.y])
	var made:=[]
	for side in ["north","east","south","west"]:
		var out:Vector2i=preload("res://scripts/asset_contract.gd").DIRECTIONS[side]; var long:=size.x if out.y!=0 else size.y
		for i in range(1,long*4):
			var along:=-long+i*.5; var at:=Vector2(along,out.y*size.y) if out.y!=0 else Vector2(out.x*size.x,along)
			if along<-long+.5 or along>long-.5 : continue
			if at.is_equal_approx(Vector2(home.x,home.z)): made.append({"side":side,"at":[at.x,at.y],"home":true,"way":job.home,"long":0.}); continue
			var state:=[]; var least:=1<<30; var enter:=cell(at.x,at.y)-out*2
			for d in 8:
				var turned:=absi(posmod(d-DIRS.find(out)+4,8)-4) # The way arrives here heading out; it must leave straight.
				var sum:int=best.get([enter,d],1<<30)
				if sum<1<<30 and sum+turned*TURN*4<least and turned<=2: least=sum+turned*TURN*4; state=[enter,d]
			if state.is_empty(): continue
			var points:=[at,Vector2(enter)*G]; var seen:Array=state
			while came.has(seen): seen=came[seen]; points.append(Vector2(seen[0])*G)
			for p in tail: points.append(Vector2(p[0],p[1]))
			for end in job.get("ends",[]):
				if points[-1].distance_to(Vector2(end[0],end[1]))<G: points[-1]=Vector2(end[0],end[1]); points.append(Vector2(end[2],end[3])); break
			if job.has("ring"): points.append(points[-1].normalized()*job.wall)
			points=straight(points); var far:=0.
			for k in points.size()-1: far+=points[k].distance_to(points[k+1])
			if far>job.longest: continue
			var aside:=[]
			for name in solid:
				if name!="" and solid[name].keys().any(func(c): return beside(Vector2(c)*G,points)): aside.append(name)
			made.append({"side":side,"at":[at.x,at.y],"way":points.slice(1).map(func(p): return [snappedf(p.x,.01),snappedf(p.y,.01)]),"long":snappedf(far,.1),"aside":aside})
	model.free(); return made
static func straight(points:Array) -> Array: ## Without the points in the middle of a straight stretch, or twice the same.
	var kept:=[points[0]]
	for i in range(1,points.size()):
		if points[i].distance_to(kept[-1])<.02: continue
		if kept.size()>1 and absf((kept[-1]-kept[-2]).normalized().cross((points[i]-kept[-1]).normalized()))<.01: kept[-1]=points[i]
		else: kept.append(points[i])
	return kept
func beside(p:Vector2,points:Array) -> bool:
	for i in points.size()-1:
		if Geometry2D.get_closest_point_to_segment(p,points[i],points[i+1]).distance_to(p)<HALF+.1: return true
	return false
