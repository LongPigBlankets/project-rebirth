extends RefCounted
## Bounded art/flow fixtures. Effluent classes are separate comparison runs of
## the conserved pollutant tracer, not a chemistry or wastewater-treatment model.
const Water=preload("res://scripts/water/surface_water.gd")
const NAMES=["Clear river · rocks & fallen branches","Calm reservoir","Rain-fed lake","Imaginary outlet · polluted water","Imaginary outlet · wastewater","Imaginary outlet · red mud"]
const COLOURS=[Color("395b4b"),Color("686c51"),Color("73321d")]
static func create(kind:int,with_obstacles:bool=true) -> Dictionary:
	var sim:=Water.new(36,64,1.0)
	var obstacles:Array=[]
	for z in sim.height:
		for x in sim.width:
			var i:int=sim.index(x,z)
			var centre:=18.0+2.5*sin(z*.12)+.8*sin(z*.37)
			var distance:=absf(x-centre)
			if kind==2:
				var radius:=Vector2((x-17.5)/15,(z-31.5)/25).length()
				var angle:=atan2(z-31.5,x-17.5)
				sim.bed[i]=maxf(-3.2,(radius-.62)*6+.13*sin(angle*7)+.08*sin(z*.7+x*.5))
				sim.depth[i]=maxf(0,1.1-sim.bed[i])
			else:
				var slope:float=(63-z)*.022
				var channel:float=-1.0+.08*sin(x*.64+z*.21)
				var bank:float=maxf(0,distance-4.3)*.85
				sim.bed[i]=slope+channel+minf(bank,4.8)
				sim.depth[i]=maxf(0,slope+.1-sim.bed[i])
				if z==0 and distance<3: sim.sources[i]=.45
				if z==63: sim.drains[i]=sim.bed[i]
	if kind==2:
		sim.rain_mps=30.0/3600000
	elif kind==1:
		for x in sim.width:
			if sim.bed[sim.index(x,51)]<2.8: sim.set_barrier(x,51,false,2.4)
		for z in range(1,52):
			for x in sim.width:
				var i:int=sim.index(x,z); sim.depth[i]=maxf(sim.depth[i],2.4-sim.bed[i])
	elif with_obstacles:
		for row in [[17,22,1.45],[20,36,1.25],[15,43,1.05]]:
			var x:int=row[0];var z:int=row[1];var radius:float=row[2]
			var base:float=sim.bed[sim.index(x,z)]
			obstacles.append({"kind":"rock","position":Vector3(x+.5,base,z+.5),"radius":radius})
			for dz in range(-2,3):
				for dx in range(-2,3):
					var d:=Vector2(dx,dz).length()/radius
					if d<1.2:
						var i:int=sim.index(x+dx,z+dz)
						var old:float=sim.surface(i)
						sim.bed[i]=maxf(sim.bed[i],base+1.9*sqrt(maxf(0,1-d*d/1.44)))
						sim.depth[i]=maxf(0,old-sim.bed[i])
		var log_base:float=sim.bed[sim.index(19,29)]
		for x in range(18,23): sim.set_barrier(x,29,false,log_base+1.15)
		obstacles.append({"kind":"branch","position":Vector3(20.5,log_base+.98,30),"radius":2.5})
	# Static scatter is shared with the capture, never hidden solver obstacles.
	sim.quality.seed_loose(.08)
	for cell in sim.sources: sim.quality.source_concentration[cell]=.012
	var outlet:=Vector2i(21,14)
	if kind>=3:
		var i:int=sim.index(outlet.x,outlet.y)
		sim.sources[i]=.15
		sim.quality.source_pollution_concentration[i]=[.10,.22,.65][kind-3]
		obstacles.append({"kind":"outlet","position":Vector3(outlet.x+.5,sim.bed[i]+1.5,outlet.y+.5),"radius":.32})
	sim.seal_initial_state()
	return {"sim":sim,"obstacles":obstacles,"kind":kind}

static func material(colour:Color,roughness:float=.85) -> StandardMaterial3D:
	var m:=StandardMaterial3D.new(); m.albedo_color=colour; m.roughness=roughness
	return m
static func cylinder(parent:Node3D,a:Vector3,b:Vector3,radius:float,mat:Material) -> void:
	var mesh:=CylinderMesh.new(); mesh.top_radius=radius*.86;mesh.bottom_radius=radius;mesh.height=a.distance_to(b);mesh.radial_segments=16
	var node:=MeshInstance3D.new();node.mesh=mesh;node.material_override=mat;parent.add_child(node)
	node.position=(a+b)/2
	var axis:Vector3=(b-a).normalized(); var across:Vector3=axis.cross(Vector3.FORWARD).normalized()
	if across.length_squared()<.01: across=axis.cross(Vector3.RIGHT).normalized()
	node.basis=Basis(across,axis,across.cross(axis))
static func decorate(record:Dictionary,parent:Node3D) -> void:
	for child in parent.get_children(): child.free()
	for item in record.obstacles:
		var p:Vector3=item.position
		if item.kind=="rock":
			var mesh:=SphereMesh.new(); mesh.radius=item.radius*1.32;mesh.height=4.05;mesh.radial_segments=24;mesh.rings=12
			var arrays:=mesh.get_mesh_arrays(); var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
			for k in vertices.size():
				var v:=vertices[k];var f:=1+.09*sin(v.x*2.3+v.z*3.5)+.05*sin(v.y*4.1-v.z)
				vertices[k]=Vector3(v.x*f,v.y,v.z*f)
			arrays[Mesh.ARRAY_VERTEX]=vertices
			var rock:=ArrayMesh.new();rock.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
			var node:=MeshInstance3D.new(); node.mesh=rock;node.position=p;node.material_override=material(Color("74796b"),.76); parent.add_child(node)
		elif item.kind=="branch":
			var bark:=material(Color("55412d"))
			cylinder(parent,p+Vector3(-2.5,0,0),p+Vector3(2.5,.12,0),.25,bark)
			for level in 3:
				cylinder(parent,p+Vector3(-2.3,-.3-level*.22,-.10),p+Vector3(2.4,-.2-level*.22,.12),.14,bark)
			for side in [-1,1]:
				cylinder(parent,p+Vector3(side*.7,0,0),p+Vector3(side*1.6,.38,side*1.2),.10,bark)
				cylinder(parent,p+Vector3(side*1.4,.3,side*.95),p+Vector3(side*2,.5,side*.6),.045,bark)
		else:
			var steel:=material(Color("687477"),.35);steel.metallic=.75
			cylinder(parent,p+Vector3(0,0,0),p+Vector3(5,1.3,0),.36,steel)
			var disk:=MeshInstance3D.new();var opening:=CylinderMesh.new();opening.top_radius=.29;opening.bottom_radius=.29;opening.height=.03;opening.radial_segments=24
			disk.mesh=opening;disk.material_override=material(Color("151e1e"));disk.rotation.z=PI/2;disk.position=p-Vector3(.02,0,0);parent.add_child(disk)
			# Visible falling discharge; conserved source is exactly under its end.
			cylinder(parent,p,p-Vector3(0,.62,0),.16,material(COLOURS[record.kind-3] if record.get("outlet_on",true) else Color("6baba4"),.24))
