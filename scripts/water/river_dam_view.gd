extends RefCounted
## Reusable metre panels and pillars; same saved dimensions as hydraulic coverage.
static func box(parent,size:Vector3,at:Vector3,material:Material) -> void:
	if size.x<=0 or size.y<=0 or size.z<=0: return
	var mesh:=MeshInstance3D.new(); var cube:=BoxMesh.new(); cube.size=size; mesh.mesh=cube
	mesh.position=at; mesh.material_override=material; parent.add_child(mesh)
static func build(sim,parent) -> void:
	for child in parent.get_children(): child.free()
	var iron=preload("res://scripts/hydro_connection_visual.gd").material("support")
	for d in sim.dams:
		if d.condition<=0: continue
		var material:=StandardMaterial3D.new(); material.roughness=.9
		material.albedo_color=[Color("705138"),Color("865743"),Color("989d97")][int(d.grade)-1]
		if d.grade==3: material=preload("res://scripts/hydro_connection_visual.gd").material("concrete")
		var node:=Node3D.new(); node.name="Dam_%d_G%d"%[d.id,d.grade]; parent.add_child(node)
		node.position=Vector3((d.x+(1 if d.east else 0))*sim.cell_size,d.datum,(d.z+(0 if d.east else 1))*sim.cell_size)
		if d.east: node.rotation.y=-PI/2
		var offset:float=d.half
		for width in d.widths:
			# Fixed structural envelope accommodates all grades without displacing neighbours.
			var t:=.3 if d.grade==1 else .5 if d.grade==2 else .7
			for metre in int(width):
				var along:=offset+metre
				var aperture:Dictionary={}
				for route in sim.turbine_routes:
					var a:int=mini(int(route.a),int(route.get("face_b",route.b))); var east:bool=absi(int(route.a)-int(route.get("face_b",route.b)))==1
					var face_x:int=int(d.x)+(0 if d.east else int(along)/2)
					var face_z:int=int(d.z)+(int(along)/2 if d.east else 0)
					if east==d.east and a==sim.index(face_x,face_z): aperture=route
				if aperture.is_empty():
					var courses:=ceili(float(d.height)/(.22 if d.grade==1 else .4 if d.grade==2 else 1.0))
					for course in courses:
						var h:float=float(d.height)/courses
						box(node,Vector3(.985,h-.008,t),Vector3(along+.5,h*(course+.5),0),material)
				else:
					var inlet:float=aperture.inlet-d.datum; var low:=maxf(0,inlet-.69); var high:=minf(d.height,inlet+.69)
					box(node,Vector3(1,low,t),Vector3(along+.5,low/2,0),material)
					box(node,Vector3(1,d.height-high,t),Vector3(along+.5,(d.height+high)/2,0),material)
					box(node,Vector3(.30,high-low,t),Vector3(along+(.15 if int(along)%2==0 else .85),(low+high)/2,0),material)
			box(node,Vector3(.18,d.height+.15,.85),Vector3(offset,d.height/2,0),iron)
			offset+=width
		box(node,Vector3(.18,d.height+.15,.85),Vector3(offset,d.height/2,0),iron)
		box(node,Vector3(offset-d.half,.12,.85),Vector3((offset+d.half)/2,d.height+.06,0),iron)
