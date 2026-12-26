extends RefCounted
## Runners for liquid metal inside the steelworks modules. When a molten port moves to a shared edge (port_slide.gd), the
## trough inside each module is laid afresh, at the same 0.80 m, from that place on the edge to the machine. The ways are
## worked out beforehand (tools/bake_molten_ways.gd), so a runner never goes through a wall, and loose stock steps aside.
const Channel:=preload("res://scripts/molten_channel.gd")
## Half the cross-section, as the channel pieces have it: distance from the middle and height, first the iron, then the clay.
const SHELL:=[Vector2(0,.500),Vector2(.300,.500),Vector2(.425,.872),Vector2(.500,.872),Vector2(.500,.916),Vector2(.410,.916)]
const LINING:=[Vector2(.410,.916),Vector2(.402,.940),Vector2(.342,.940),Vector2(.215,.690),Vector2(0,.690)]
const METAL:=.279
const TILE:=1.6 # Metres of one repeat of the textures.
static var _ways:={}

static func ways(kind:String,port:String) -> Array:
	if _ways.is_empty(): _ways=JSON.parse_string(FileAccess.get_file_as_string("res://data/molten_ways.json"))
	return _ways.get(kind,{}).get(port,[])
static func turned(p:Vector2,turns:int) -> Vector2:
	for i in posmod(turns,4): p=Vector2(-p.y,p.x)
	return p
static func middle(b) -> Vector2: return Vector2(b.world_position().x,b.world_position().z)
## The places on a building's edge that a port can move to: {[point ×2, way out]: way}. Empty where any place will do.
static func places(b,port:String) -> Dictionary:
	var found:={}
	for way in ways(b.kind,port):
		var out:Vector2i=preload("res://scripts/asset_contract.gd").DIRECTIONS[way.side]
		found[[spot(middle(b)+turned(Vector2(way.at[0],way.at[1]),b.quarter_turns)),Vector2i(turned(Vector2(out),b.quarter_turns).round())]]=way
	return found
static func spot(p:Vector2) -> Vector2i: return Vector2i((p*2.).round())
static func line(way:Dictionary) -> PackedVector2Array:
	var points:=PackedVector2Array([Vector2(way.at[0],way.at[1])])
	for p in way.way: points.append(Vector2(p[0],p[1]))
	return points
## Two metals may not cross in one yard.
static func cross(one:Dictionary,two:Dictionary) -> bool:
	var a:=line(one); var b:=line(two)
	for i in a.size()-1:
		for j in b.size()-1:
			var near:=Geometry2D.get_closest_points_between_segments(a[i],a[i+1],b[j],b[j+1])
			if near[0].distance_to(near[1])<1.05: return true
	return false
static func at(joint:Dictionary) -> Vector2: return joint.get("at",Vector2(Definitions.tile_center(joint.cell).x+joint.way.x,Definitions.tile_center(joint.cell).z+joint.way.y))

## The ways in use at one port of a building: those the joints ask for, and its set place if something stands there.
static func used(b,port:String,joints:Array,home:bool) -> Array:
	var result:=[]; var known:=places(b,port)
	for joint in joints:
		var mine:bool=joint.from==b.id and joint.out==port; var other:bool=joint.to==b.id and joint["in"]==port
		if not mine and not other: continue
		var way:Dictionary=known.get([spot(at(joint)),joint.way if mine else -joint.way],{})
		if not way.is_empty() and way not in result: result.append(way)
	if home and not result.is_empty():
		for way in ways(b.kind,port):
			if way.has("home") and way not in result: result.append(way)
	return result

## Lays the runners of one module. `homes` says which of its ports still have a channel or a module at their set place.
static func dress(model:Node3D,b,joints:Array,homes:Dictionary) -> void:
	var old:=model.find_child("MovedRunners",true,false)
	if old!=null: old.name="Gone"; old.free()
	old=model.find_child("metal_moved",true,false)
	if old!=null: old.free()
	var made:=Node3D.new(); made.name="MovedRunners"; var aside:={}
	for port in ["molten_iron","molten"]:
		if ways(b.kind,port).is_empty(): continue
		var taken:=used(b,port,joints,homes.has(port) and not homes[port].has("moved"))
		var baked:Node3D=model.find_child("SteelRunner" if port=="molten" else "IronRunner",true,false)
		var moved:=taken.any(func(way): return not way.has("home"))
		if baked!=null: baked.visible=not moved
		if b.kind=="furnace": # The tap it pours from; the other lets off the slag.
			for way in taken if moved else ways(b.kind,port).filter(func(w): return w.has("home")): model.set_meta("tap",signf(way.way[-1][1]))
			aside["Yard_slag_ne" if model.get_meta("tap",1.)<0. else "Yard_slag_se"]=true
		if not moved: continue
		if b.kind=="casting_mould": taken=taken.filter(func(way): return not way.has("home")) # Its own channel is part of the wheel.
		var lines:=[]
		for way in taken:
			for name in way.get("aside",[]): aside[name]=true
			lines.append(_tee(line(way),lines))
		_lay(made,model,lines,1.,"steel" if b.kind=="process_chamber" and port=="molten" else "metal")
		for points in lines:
			if b.kind=="casting_mould": _box(made,model,points[-1])
			elif b.kind=="process_chamber" and port=="molten": _tap(made,model,points)
	for part in model.find_children("Yard_*","Node3D",true,false):
		if part is not MeshInstance3D: part.visible=not aside.has(str(part.name))
	if made.get_child_count()==0: made.free(); return
	model.add_child(made)
	var full:bool=not str(b.stats.get("flow","")).is_empty()
	for mesh in made.find_children("metal_*","MeshInstance3D",true,false): mesh.visible=full or b.kind=="casting_mould"
	if b.kind=="casting_mould": # It fills and empties with the wheel's own channel.
		var own:=model.find_child("metal_channel",true,false) as Node3D; var hot:=made.find_child("metal_moved",true,false) as Node3D
		if own!=null and hot!=null: made.remove_child(hot); own.add_child(hot); hot.transform=own.transform.affine_inverse()
	if "steel" in model: model.steel=model.find_children("steel_*","MeshInstance3D",true,false)

## The short piece shown at the shared edge while a module is being placed, and where a module has no runner of its own.
static func fitting(joint:Dictionary) -> Node3D:
	var node:=Node3D.new(); var way:=Vector2(joint.way); _lay(node,null,[PackedVector2Array([at(joint)-way*.6,at(joint)+way*.6])],1.,"metal")
	for mesh in node.find_children("metal_*","MeshInstance3D",true,false): mesh.hide()
	return node

## A runner that comes near one already laid ends in it.
static func _tee(points:PackedVector2Array,lines:Array) -> PackedVector2Array:
	var cut:=PackedVector2Array([points[0]])
	for i in points.size()-1:
		var steps:=maxi(1,ceili(points[i].distance_to(points[i+1])/.1))
		for k in range(1,steps+1):
			var p:=points[i].lerp(points[i+1],float(k)/steps)
			for other in lines:
				for j in other.size()-1:
					var q:=Geometry2D.get_closest_point_to_segment(p,other[j],other[j+1])
					if p.distance_to(q)<.62: cut.append(q); return cut
		cut.append(points[i+1])
	return cut

static func _lay(parent:Node3D,model:Node3D,lines:Array,slim:float,hot:String) -> void:
	var iron:=_start(); var clay:=_start(); var metal:=_start(); var brick:=_start()
	for own in lines.size():
		var points:PackedVector2Array=lines[own]; var sides:=[_side(points,1.),_side(points,-1.)]; var far:=0.
		for i in points.size()-1:
			var length:=points[i].distance_to(points[i+1]); var along:=(points[i+1]-points[i])/length; var steps:=maxi(1,ceili(length/.2))
			for k in steps:
				var u:=float(k)/steps; var v:=float(k+1)/steps; var here:=points[i].lerp(points[i+1],(u+v)*.5)
				for s in 2:
					var across:=(sides[s][i] as Vector2).lerp(sides[s][i+1],(u+v)*.5).normalized()
					var open:=false # Another runner comes in here, so this wall stops.
					for other in lines.size():
						if other!=own and _inside(here+across*.42*slim,lines[other],.40*slim): open=true
					for part in [[iron,SHELL],[clay,LINING]]:
						for n in part[1].size()-1:
							if open and maxf(part[1][n].y,part[1][n+1].y)>.72: continue
							var corners:=[]
							for t in [[u,part[1][n]],[v,part[1][n]],[v,part[1][n+1]],[u,part[1][n+1]]]:
								var p:Vector2=points[i].lerp(points[i+1],t[0])+(sides[s][i] as Vector2).lerp(sides[s][i+1],t[0])*t[1].x*slim
								corners.append(Vector3(p.x,t[1].y,p.y))
							_quad(part[0],corners,s==1,far+length*u,far+length*v,part[1][n].x+part[1][n].y,part[1][n+1].x+part[1][n+1].y)
					var glow:=[]
					for t in [[u,0.],[v,0.],[v,METAL*slim],[u,METAL*slim]]:
						var p:Vector2=points[i].lerp(points[i+1],t[0])+(sides[s][i] as Vector2).lerp(sides[s][i+1],t[0])*t[1]; glow.append(Vector3(p.x,Channel.LEVEL+.004*own,p.y))
					_quad(metal,glow,s==0,far+length*u,far+length*v,0.,METAL)
			# Brick piers in iron saddles, one every two metres or so.
			var piers:=maxi(1,roundi(length/2.2)) if length>.9 else 0
			for k in piers:
				var p:=points[i]+along*length*(k+.5)/piers
				_block(brick,p,along,Vector3(.36,.38,.72*slim),.22); _block(iron,p,along,Vector3(.16,.05,.80*slim),.435)
			far+=length
	for part in [[iron,"Workshop_Iron","runner_iron"],[clay,"Workshop_Stone","runner_clay"],[brick,"Workshop_Brick","runner_brick"]]: _add(parent,part[0],_material(model,part[1]),part[2])
	_add(parent,metal,Channel.surface,hot+"_moved").cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
## Where two runners of the casting wheel meet: a brick box with an iron lid.
static func _box(parent:Node3D,model:Node3D,p:Vector2) -> void:
	var brick:=_start(); var iron:=_start(); _block(brick,p,Vector2.RIGHT,Vector3(1.3,.98,1.3),.49); _block(iron,p,Vector2.RIGHT,Vector3(1.42,.06,1.42),1.01)
	for x in [-.4,.4]: _block(iron,p+Vector2(x,0),Vector2.RIGHT,Vector3(.10,.05,1.36),1.06)
	_add(parent,brick,_material(model,"Workshop_Brick"),"junction_brick"); _add(parent,iron,_material(model,"Workshop_Iron"),"junction_iron")
## A tap hole in the drum: brick cheeks and a lintel round the runner's start.
static func _tap(parent:Node3D,model:Node3D,points:PackedVector2Array) -> void:
	var wall:=points[-1]; var out:=wall.normalized(); var across:=Vector2(-out.y,out.x); var brick:=_start(); var iron:=_start()
	if (points[-2]-wall).normalized().dot(out)<.8: return # It ends in another runner, not in the wall.
	for s in [-1.,1.]: _block(brick,out*13.75+across*s*.88,out,Vector3(1.1,1.5,.62),.85)
	_block(brick,out*13.7+Vector2.ZERO,out,Vector3(1.0,.62,2.5),1.9); _block(iron,out*14.23,out,Vector3(.08,.5,2.6),1.9)
	_add(parent,brick,_material(model,"Workshop_Stone"),"tap_brick"); _add(parent,iron,_material(model,"Workshop_Iron"),"tap_iron")

## The sideways step at each point of a bent path, longer in a bend, so both walls keep their distance.
static func _side(points:PackedVector2Array,sign:float) -> Array:
	var result:=[]
	for i in points.size():
		var before:=(points[i]-points[maxi(i-1,0)]).normalized(); var after:=(points[mini(i+1,points.size()-1)]-points[i]).normalized()
		if i==0: before=after
		if i==points.size()-1: after=before
		var a:=Vector2(-before.y,before.x); var c:=Vector2(-after.y,after.x); var m:=(a+c).normalized()
		result.append(m/maxf(.5,m.dot(a))*sign)
	return result
static func _inside(p:Vector2,points:PackedVector2Array,wide:float) -> bool:
	for i in points.size()-1:
		if Geometry2D.get_closest_point_to_segment(p,points[i],points[i+1]).distance_to(p)<wide: return true
	return false
static func _start() -> SurfaceTool: var tool:=SurfaceTool.new(); tool.begin(Mesh.PRIMITIVE_TRIANGLES); return tool
static func _quad(tool:SurfaceTool,c:Array,flip:bool,u0:float,u1:float,v0:float,v1:float) -> void:
	var uv:=[Vector2(u0,v0)/TILE,Vector2(u1,v0)/TILE,Vector2(u1,v1)/TILE,Vector2(u0,v1)/TILE]; var normal:Vector3=(c[2]-c[0]).cross(c[1]-c[3]).normalized()*(1. if flip else -1.)
	for i in ([0,1,2,0,2,3] if flip else [0,2,1,0,3,2]):
		tool.set_color(Color(.78,.76,.72)); tool.set_uv(uv[i]); tool.set_normal(normal); tool.add_vertex(c[i])
static func _block(tool:SurfaceTool,p:Vector2,along:Vector2,size:Vector3,y:float) -> void: # Length along, height, width.
	var x:=Vector3(along.x,0,along.y); var z:=Vector3(-along.y,0,along.x); var at:=Vector3(p.x,y,p.y); var h:=size*.5
	for f in [[x,z,Vector3.UP,h.x,h.z,h.y],[-x,-z,Vector3.UP,h.x,h.z,h.y],[z,-x,Vector3.UP,h.z,h.x,h.y],[-z,x,Vector3.UP,h.z,h.x,h.y],[Vector3.UP,x,z,h.y,h.x,h.z]]:
		var o:Vector3=at+f[0]*f[3]; var a:Vector3=f[1]*f[4]; var b:Vector3=f[2]*f[5]
		var c:=[o-a-b,o+a-b,o+a+b,o-a+b]; var uv:=[Vector2(-f[4],f[5]),Vector2(f[4],f[5]),Vector2(f[4],-f[5]),Vector2(-f[4],-f[5])]
		var order:=[0,1,2,0,2,3] if (c[1]-c[0]).cross(c[2]-c[0]).dot(f[0])<0. else [0,2,1,0,3,2] # Godot's front faces run clockwise.
		for i in order: tool.set_color(Color(.72,.70,.68)); tool.set_uv(uv[i]/TILE+Vector2(p.x+p.y,y)); tool.set_normal(f[0]); tool.add_vertex(c[i])
static func _add(parent:Node3D,tool:SurfaceTool,material:Material,name:String) -> MeshInstance3D:
	tool.generate_tangents(); var mesh:=MeshInstance3D.new(); mesh.name=name; mesh.mesh=tool.commit(); mesh.material_override=material; parent.add_child(mesh); return mesh
## The material the module's own baked runner or walls have.
static var _materials:={}
static func _material(_model:Node3D,name:String) -> Material:
	if _materials.has(name): return _materials[name]
	var piece:Node3D=load("res://assets/buildings/steelworks/runners/chamber_iron_runner.glb").instantiate(); preload("res://scripts/workshop_factory.gd").configure(piece,"metallurgy"); Channel.dress(piece)
	for mesh in piece.find_children("*","MeshInstance3D",true,false):
		for i in mesh.mesh.get_surface_count():
			var found:Material=mesh.get_active_material(i); var token:=str(mesh.mesh.surface_get_material(i).resource_name).get_slice("__",0)
			if not _materials.has(token): _materials[token]=found
	piece.free()
	if not _materials.has(name): push_error("No %s among %s"%[name,_materials.keys()]); return null
	return _materials[name]
