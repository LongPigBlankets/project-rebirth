extends RefCounted
## The covered brick channel between a machine that gives heat and one against it that takes it (owner, 2026-12-26). It forms by itself,
## like the pipes of snap_pipes.gd, and always runs straight across the edge the two share: from the giver's wall to the taker's heat
## inlet, or to its wall where the machine has no inlet of its own. If the inlet is on another side, or the machine stands far back in
## its yard, the channel goes underground through a shaft with an iron lid and comes up there. Furnace_heat.gd decides who shares heat with whom; this only shows it.
const Heat:=preload("res://scripts/furnace_heat.gd")
const Slide:=preload("res://scripts/port_slide.gd")
const Finish:=preload("res://scripts/tank_finish.gd")
## Half the width and the height under the cover: for a wall, and for a modelled heat port with its square throat of 1.1 m.
const WALL:=Vector2(.45,.78)
const PORT:=Vector2(.72,1.62)
const COVER:=.10
const REACH:=3. # Metres into a yard to a wall. Further than this it goes underground.
const SHAFT:=Vector2(1.,.45) # How far inside the plot the shaft stands, and half its length.
const LEAST:=.75 # At a port the bricks close round the throat on both sides of the edge.
static var bodies:={}
static var takers:={}
static var finishes:={}

static func _ports(b) -> Array: return load("res://scripts/industrial_modules.gd").ports(b).filter(func(p): return p.transport=="heat")
static func gives(kind:String) -> bool:
	return Heat.makes(kind) or DataSchema.array(Definitions.BUILDING_TYPES.get(kind,{}).get("ports")).any(func(p): return p.get("transport_class")=="heat" and p.kind=="out")
static func takes(kind:String) -> bool:
	if not takers.has(kind):
		var type:Dictionary=Definitions.BUILDING_TYPES.get(kind,{})
		takers[kind]=DataSchema.array(type.get("ports")).any(func(p): return p.get("transport_class")=="heat" and p.kind=="in") or DataSchema.array(type.get("allowed_recipes")).any(func(id):
			return Definitions.RECIPES.has(id) and not Heat.need(Definitions.RECIPES[id]).is_empty())
	return takers[kind]

## Every channel: [{from, to, cell, way, back, on, size, sunk}]. `cell` is the giver's tile at the shared edge and `way` leads to the taker.
## `back` and `on` are the metres it runs into either plot. `only` limits it to one building, as while that is being placed.
static func routes(buildings:Array,only:=-1) -> Array:
	var result:=[]
	var able:=buildings.filter(func(b): return not b.under_construction and (gives(b.kind) or takes(b.kind)))
	if only>=0:
		var one:=able.filter(func(b): return b.id==only)
		able=able.filter(func(b): return not one.is_empty() and (b.id==only or Heat.touching(b,one[0])))
	if able.size()<2: return result
	var touch:=Slide.touching(able); var by_id:={}; var used:={}
	for b in able: by_id[b.id]=b
	for id in touch:
		for other in touch[id]:
			var a=by_id[id]; var z=by_id[other]
			if not gives(a.kind) or not takes(z.kind) or (gives(z.kind) and takes(a.kind) and id>other): continue
			if only>=0 and only not in [id,other]: continue
			var best:={}; var least:=INF
			for edge in touch[id][other]:
				if used.has(edge): continue
				var out:=_port_at(a,edge[0],edge[1]); var into:=_port_at(z,edge[0]+edge[1],-edge[1])
				var back:Array=_end(a,edge[0],edge[1],out,"out"); var on:Array=_end(z,edge[0]+edge[1],-edge[1],into,"in")
				# A free inlet counts most, then the giver's own outlet, then the shortest way in the middle of the shared edge.
				var cost:float=back[2]+on[2]-(20. if into else 0.)-(8. if out else 0.)+.02*absf(touch[id][other].find(edge)-(touch[id][other].size()-1)*.5)
				if cost<least-.001: least=cost; best={"from":id,"to":other,"cell":edge[0],"way":edge[1],"back":back[0],"on":on[0],"size":PORT if out or into else WALL,"sunk":[back[1],on[1]]}
			if best.is_empty(): continue
			used[[best.cell,best.way]]=true; used[[best.cell+best.way,-best.way]]=true
			result.append(best)
	return result
static func _port_at(b,cell:Vector2i,way:Vector2i) -> bool: return _ports(b).any(func(p): return p.cell==cell and p.direction==way)

## [metres into the plot, whether it ends in a shaft, what that costs].
static func _end(b,cell:Vector2i,way:Vector2i,at_port:bool,kind:String) -> Array:
	var free:=_depth(b,cell,way)
	if at_port: return [clampf(free+.12,LEAST,1.6),false,0.]
	if free<=REACH and not _ports(b).any(func(p): return p.kind==kind): return [maxf(free+.12,.3),false,free]
	return [clampf(free-SHAFT.y-.1,.5,SHAFT.x),true,5.+3.*maxf(0.,SHAFT.x+SHAFT.y+.1-free)]

## How far the machine itself stands behind this point of its edge. INF where nothing does.
static func _depth(b,cell:Vector2i,way:Vector2i) -> float:
	if not bodies.has(b.kind): return .9 # Not drawn yet: only a preview asks for it.
	var body=bodies[b.kind]
	if body==null: return .3
	var turn:Basis=Basis(Vector3.UP,b.quarter_turns*PI*.5); var out:=turn*Vector3(way.x,0,way.y); var side:=Vector3(out.z,0,-out.x)
	var at:Vector3=turn*(Definitions.tile_center(cell)-b.world_position()); at.y=0.; at+=out
	var key:=[b.kind,at.snapped(Vector3.ONE*.01),out.snapped(Vector3.ONE*.01)]
	if bodies.has(key): return bodies[key]
	var found:=[]
	for y: float in [.3,.5,.7]:
		for x: float in [-.3,0.,.3]:
			var start:Vector3=at+side*x+Vector3.UP*y
			var hit:Dictionary=body.intersect_segment(start+out*.05,start-out*12.)
			found.append(start.distance_to(hit.position) if not hit.is_empty() else INF)
	found.sort(); bodies[key]=found[4]
	return found[4]
## Remembers the shape of a building's model, once a kind. Only what stands at the height of a channel counts.
static func learn(kind:String,visual:Node3D) -> void:
	if bodies.has(kind) or not (gives(kind) or takes(kind)): return
	var faces:=PackedVector3Array(); var meshes:=visual.find_children("*","MeshInstance3D",true,false)
	for mesh:MeshInstance3D in meshes:
		if mesh.mesh==null or not mesh.visible or mesh.visibility_range_begin>0. or String(mesh.name).ends_with("_medium") or String(mesh.name).ends_with("_far"): continue
		var to:=Transform3D.IDENTITY; var node:Node=mesh
		while node!=visual:
			if node is Node3D: to=node.transform*to
			node=node.get_parent()
		var box:AABB=to*mesh.get_aabb()
		if box.position.y>.8 or box.end.y<.25: continue
		var own:=mesh.mesh.get_faces()
		for i in range(0,own.size(),3):
			var a:=to*own[i]; var b:=to*own[i+1]; var c:=to*own[i+2]
			if maxf(a.y,maxf(b.y,c.y))>.25 and minf(a.y,minf(b.y,c.y))<.8: faces.append_array([a,b,c])
	bodies[kind]=null
	if faces.is_empty(): return
	var body:=TriangleMesh.new()
	if body.create_from_faces(faces): bodies[kind]=body

static func _look() -> Dictionary:
	if finishes.is_empty():
		if Finish.shared.is_empty(): Finish.shared=Finish.table()
		var maps:="res://assets/buildings/steelworks/octagonal/heat_source_octagonal_Pilot_Kiln_Brick"
		var brick:StandardMaterial3D=Finish.shared.Brick.duplicate(); brick.albedo_color=Color("f0dccb"); brick.uv1_scale=Vector3.ONE*.42
		brick.normal_enabled=true; brick.normal_texture=load(maps+"_normal.png"); brick.normal_scale=.5
		var cap:StandardMaterial3D=brick.duplicate(); cap.albedo_color=Color("c4b1a4")
		var ember:=StandardMaterial3D.new(); ember.albedo_color=Color("5a1c08"); ember.emission_enabled=true; ember.emission=Color("ff6a1c"); ember.emission_energy_multiplier=1.6
		finishes={"brick":brick,"cap":cap,"iron":Finish.shared.Iron,"ember":ember}
	return finishes
## Brick walls on a wider foot, a cover of brick slabs laid one by one, and an iron cleaning door in each side with a slot that glows.
static func draw(route:Dictionary,floor_at:float,low:float,glow:Material=null) -> Node3D:
	var way:=Vector3(route.way.x,0,route.way.y); var edge:=Definitions.tile_center(route.cell)+way
	var node:=Node3D.new(); node.name="HeatChannel_%d_%d"%[route.from,route.to]
	node.transform=Transform3D(Basis(Vector3.UP,atan2(way.x,way.z)),Vector3(edge.x,floor_at,edge.z)) # Its own z leads to the taker.
	var from:float=-route.back; var to:float=route.on; var half:float=route.size.x; var top:float=route.size.y; var deep:=floor_at-low+.12
	var parts:={"brick":[],"cap":[],"iron":[],"ember":[]}
	var put:=func(what:String,a:Vector3,z:Vector3): parts[what].append(AABB(a,z-a))
	put.call("brick",Vector3(-half,-deep,from),Vector3(half,top,to))
	put.call("brick",Vector3(-half-.09,-deep,from),Vector3(half+.09,.14,to))
	var count:=maxi(1,roundi((to-from)/.42)); var step:=(to-from)/count
	for i in count:
		var lift:=.012*(i%2); put.call("cap",Vector3(-half-.06,top,from+i*step+.006),Vector3(half+.06,top+COVER+lift,from+(i+1)*step-.006))
	for end in 2:
		if not route.sunk[end]: continue
		var at:float=from if end==0 else to # The shaft where it goes underground, with an iron lid.
		put.call("brick",Vector3(-half-.12,-deep,at-SHAFT.y),Vector3(half+.12,top+.22,at+SHAFT.y)); put.call("iron",Vector3(-half-.0,top+.22,at-SHAFT.y+.12),Vector3(half+.0,top+.27,at+SHAFT.y-.12))
	if to-from>.75:
		var mid:=(from+to)*.5; var y:=.24
		for s: float in [-1.,1.]:
			var x:=s*half
			put.call("iron",Vector3(minf(x,x+s*.05),y,mid-.24),Vector3(maxf(x,x+s*.05),y+.36,mid+.24))
			put.call("iron",Vector3(minf(x+s*.05,x+s*.09),y+.05,mid+.13),Vector3(maxf(x+s*.05,x+s*.09),y+.31,mid+.17)) # The hinge bar.
			for slot in 2: put.call("ember",Vector3(minf(x+s*.05,x+s*.056),y+.10+slot*.10,mid-.16),Vector3(maxf(x+s*.05,x+s*.056),y+.135+slot*.10,mid+.06))
	var looks:=_look()
	for what in parts:
		if parts[what].is_empty(): continue
		var tool:=SurfaceTool.new()
		for box:AABB in parts[what]:
			var shape:=BoxMesh.new(); shape.size=box.size; tool.append_from(shape,0,Transform3D(Basis.IDENTITY,box.get_center()))
		var mesh:=MeshInstance3D.new(); mesh.name=what.capitalize(); mesh.mesh=tool.commit(); mesh.material_override=glow if glow!=null else looks[what]; mesh.visibility_range_end=260. if what in ["brick","cap"] else 90.
		if glow!=null: mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.set_meta("hot",what=="ember"); node.add_child(mesh)
	if glow==null and node.has_node("Ember"): node.get_node("Ember").visible=false
	node.set_meta("route",route)
	return node
## The slots glow while the giver has heat to give.
static func warm(node:Node3D,giver) -> void:
	var ember:=node.get_node_or_null("Ember")
	if ember!=null: ember.visible=giver!=null and (giver.status.begins_with("Producing") or giver.inventory_buffers.keys().any(func(token): return str(token).begins_with("heat") and float(giver.inventory_buffers[token])>0.))
