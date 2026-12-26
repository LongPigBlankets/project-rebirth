extends RefCounted
## Pipes that form by themselves between two modules standing flush against each other (owner, 2026-12-24). Ports that
## face each other on one tile join as they always have. If an outlet and an inlet for the same thing sit further apart
## along the shared wall, or at different heights, a pipe runs along the wall between them and they work as if they met.
## Only what travels in pipes does this: loose goods need a trough, metal a channel, power a shaft or a cable.
const Tokens=preload("res://scripts/style_tokens.gd")
const CLASSES:=["air","exhaust","heat","steam","hot_water","gas","liquid"]
## Any gas or liquid port may hold something else, so both ends must say what they carry and share at least one good.
const NAMED:=["gas","liquid"]
const RADIUS:={"air":.18,"exhaust":.21,"heat":.2,"steam":.105,"hot_water":.067,"gas":.084,"liquid":.067}
const COPPER:=["steam","hot_water","gas","liquid"]
const CLEAR:=.45 # Metres between a pipe and whatever else crosses the wall.
const LOW_PORT:=1.3 # Ports up to this high are joined straight, without going down to the ground and up again.
const TOP:=6. # No pipe runs higher. It never needs to pass over a building, since it keeps to the wall between two.
static var finishes:Dictionary={}

static func plot(b) -> Rect2i: return Rect2i(b.tile,b.footprint())
static func takes_part(b) -> bool: return b.kind not in Definitions.WATER_PIPES

## Every pipe between these two modules, as [port of a, port of b], nearest pairs first. Each port gets one.
static func pairs(a,b) -> Array:
	var own:=plot(a); var other:=plot(b)
	if not own.grow(1).intersects(other) or not takes_part(a) or not takes_part(b): return []
	var Modules=load("res://scripts/industrial_modules.gd")
	var facing:=func(site,yard:Rect2i) -> Array: return Modules.ports(site).filter(func(p): return p.transport in CLASSES and yard.has_point(p.cell+p.direction))
	var near:Array=facing.call(a,other); var far:Array=facing.call(b,own)
	var open_near:=near.filter(func(p): return not far.any(func(q): return Modules.ports_match(p,q)))
	var open_far:=far.filter(func(q): return not near.any(func(p): return Modules.ports_match(p,q)))
	var choices:Array=[]
	for p in open_near:
		for q in open_far:
			if p.direction==-q.direction and Modules.ports_suit(p,q) and same_good(p,q): choices.append([p,q])
	choices.sort_custom(func(s,t):
		var u:=_apart(s); var v:=_apart(t)
		return u<v if u!=v else str(s[0].id,s[1].id)<str(t[0].id,t[1].id))
	var result:Array=[]
	for choice in choices:
		if result.all(func(r): return r[0].id!=choice[0].id and r[1].id!=choice[1].id): result.append(choice)
	return result
static func _apart(pair:Array) -> int:
	var d:Vector2i=pair[0].cell-pair[1].cell
	return absi(d.x)+absi(d.y)
static func same_good(p:Dictionary,q:Dictionary) -> bool:
	if p.transport not in NAMED: return true
	var goods:=DataSchema.array(q.get("carries"))
	return DataSchema.array(p.get("carries")).any(func(good): return good in goods)

## Every pair of modules that touch, once.
static func neighbours(buildings:Array) -> Array:
	var at:Dictionary={}
	var Modules=load("res://scripts/industrial_modules.gd")
	var sites:=buildings.filter(func(b): return Modules.is_connectable(b) and takes_part(b))
	for b in sites:
		var r:=plot(b)
		for x in range(r.position.x,r.end.x):
			for y in range(r.position.y,r.end.y): at[Vector2i(x,y)]=b
	var seen:Dictionary={}
	var result:Array=[]
	for b in sites:
		for p in Modules.ports(b):
			if p.transport not in CLASSES: continue
			var other=at.get(p.cell+p.direction)
			if other==null or other.id==b.id: continue
			var key:=Vector2i(mini(b.id,other.id),maxi(b.id,other.id))
			if not seen.has(key): seen[key]=true; result.append([b,other])
	return result

## Where each pipe between a and b runs, as points in the world. It keeps clear of the joints and pipes it passes.
static func routes(a,b,ground:Callable) -> Array:
	var Modules=load("res://scripts/industrial_modules.gd")
	var found:=pairs(a,b)
	if found.is_empty(): return []
	var crossings:Array=[] # What already stands along the wall: [from, to, height].
	for site in [[a,plot(b)],[b,plot(a)]]:
		for p in Modules.ports(site[0]):
			if site[1].has_point(p.cell+p.direction): crossings.append([p.position,p.position,float(p.height)+float(ground.call(site[0]))])
	var result:Array=[]
	for pair in found:
		var from:Vector3=pair[0].position+Vector3.UP*float(ground.call(a)); var to:Vector3=pair[1].position+Vector3.UP*float(ground.call(b))
		# Ports may stand a little inside their plots; the run itself keeps to the wall line.
		var along:=Vector3(absf(pair[0].direction.y),0,absf(pair[0].direction.x))
		var low:=minf(from.dot(along),to.dot(along)); var high:=maxf(from.dot(along),to.dot(along))
		var floor_at:=minf(ground.call(a),ground.call(b))
		var clear:=func(level:float) -> bool:
			for c in crossings:
				var first:float=minf(c[0].dot(along),c[1].dot(along)); var last:float=maxf(c[0].dot(along),c[1].dot(along))
				if last>low+.3 and first<high-.3 and absf(c[2]-level)<CLEAR: return false
				# The upright at either end must not pass through another joint on its tile.
				for end in [from,to]:
					if absf(first-end.dot(along))<.3 and absf(last-end.dot(along))<.3 and absf(c[2]-end.y)>.02 and c[2]>minf(level,end.y)-.1 and c[2]<maxf(level,end.y)+.1: return false
			return true
		# As near the ground as it can (owner, 2026-12-24): straight between low ports, otherwise down to the lowest clear level.
		var level:=minf(from.y,to.y)
		if level-floor_at>LOW_PORT or not clear.call(level):
			var step:=floor_at+.25+float(RADIUS[pair[0].transport])
			while step<floor_at+TOP and not clear.call(step): step+=.05
			if step<floor_at+TOP: level=step
		crossings.append([from,to,level])
		var line:Array=[from,Vector3(from.x,level,from.z),Vector3(to.x,level,to.z),to]
		var points:PackedVector3Array=[]
		for point in line:
			if points.is_empty() or points[-1].distance_to(point)>.01: points.append(point)
		result.append({"transport":pair[0].transport,"points":points,"floor":floor_at})
	return result

static func _finish(id:String) -> Material:
	if finishes.has(id): return finishes[id]
	if finishes.is_empty():
		var model:Node3D=load("res://assets/buildings/pipes/water_pipe.glb").instantiate()
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				var source=mesh.mesh.surface_get_material(i)
				if source is StandardMaterial3D and not finishes.has(source.resource_name):
					var copy:StandardMaterial3D=source.duplicate()
					copy.uv1_triplanar=true; copy.uv1_world_triplanar=true; copy.uv1_scale=Vector3.ONE*.8
					finishes[source.resource_name]=copy
		model.free()
	if not finishes.has(id):
		var paint:=StandardMaterial3D.new()
		paint.albedo_color=Tokens.port_color(id); paint.roughness=.62; paint.metallic=.1
		finishes[id]=paint
	return finishes[id]

## Draws one pipe. `glow` replaces its finish while the player is still choosing a place.
static func draw(route:Dictionary,glow:Material=null) -> MeshInstance3D:
	var radius:float=RADIUS[route.transport]
	var tube:=SurfaceTool.new(); var rings:=SurfaceTool.new(); var stands:=SurfaceTool.new()
	var points:PackedVector3Array=route.points
	for i in points.size():
		var ball:=SphereMesh.new(); ball.radius=radius; ball.height=radius*2; ball.radial_segments=14; ball.rings=7
		tube.append_from(ball,0,Transform3D(Basis.IDENTITY,points[i]))
		if i==0: continue
		var length:=points[i].distance_to(points[i-1]); var axis:=(points[i]-points[i-1])/length
		var turn:=Basis(Quaternion(Vector3.UP,axis)) if axis.dot(Vector3.UP)>-.999 else Basis(Vector3.RIGHT,PI)
		_rod(tube,(points[i]+points[i-1])*.5,turn,radius,length)
		if absf(axis.y)>.5: continue
		var count:=maxi(2,ceili(length/2.5)+1)
		for n in count:
			var at:=points[i-1].lerp(points[i],clampf(float(n)/(count-1),minf(.25/length,.5),1.-minf(.25/length,.5)))
			_rod(rings,at,turn,radius*1.3,.09)
			var height:float=at.y-radius-float(route.floor)
			if height>.1: _rod(stands,at-Vector3.UP*(radius+height*.5),Basis.IDENTITY,.035,height); _rod(stands,Vector3(at.x,float(route.floor)+.03,at.z),Basis.IDENTITY,.13,.06)
	var node:=MeshInstance3D.new()
	var mesh:ArrayMesh=tube.commit()
	rings.commit(mesh); stands.commit(mesh)
	node.mesh=mesh; node.name="SnapPipe_"+route.transport
	node.visibility_range_end=160.
	for i in mesh.get_surface_count():
		mesh.surface_set_material(i,glow if glow!=null else _finish(["Pipe_Copper" if route.transport in COPPER else "Pipe_WorkingSteel" if route.transport=="air" else "Pipe_ForgedIron",route.transport,"Pipe_ForgedIron"][i]))
	return node
static func _rod(into:SurfaceTool,at:Vector3,turn:Basis,radius:float,length:float) -> void:
	var rod:=CylinderMesh.new(); rod.top_radius=radius; rod.bottom_radius=radius; rod.height=length; rod.radial_segments=14; rod.rings=1
	into.append_from(rod,0,Transform3D(turn,at))
