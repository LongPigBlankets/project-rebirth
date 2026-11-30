extends RefCounted
## Shared open-wall meshes: one mouth, one half-metre tube, two elbows, bounded trim/low adapters.
const Data=preload("res://scripts/hydro_connections.gd")
static var meshes:Dictionary={}
static var materials:Dictionary={}
static func material(role:String) -> StandardMaterial3D:
	if not materials.has(role):
		var m:=StandardMaterial3D.new()
		var finish:String={"pipe":"SatinSteel","flange":"CleanEnamel","support":"ForgedIron","concrete":"FineConcrete"}[role]
		m.resource_name="Hydro_"+finish
		m.albedo_texture=load("res://assets/materials/industrial/"+finish+"_color.png")
		m.roughness_texture=load("res://assets/materials/industrial/"+finish+"_roughness.png")
		m.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
		m.normal_enabled=true;m.normal_texture=load("res://assets/materials/industrial/"+finish+"_normal.png");m.normal_scale=.1
		m.albedo_color=preload("res://scripts/style_tokens.gd").paint("power") if role=="flange" else Color.WHITE
		m.metallic=.95 if role=="pipe" else .7 if role=="support" else 0.0
		m.roughness=1.0

		materials[role]=m
	return materials[role]
static func tube(key:String,path:Array,outer:float=.69,inner:float=.62) -> ArrayMesh:
	if meshes.has(key): return meshes[key]
	var vertices:=PackedVector3Array();var normals:=PackedVector3Array();var uv:=PackedVector2Array();var indices:=PackedInt32Array()
	var radial:=32
	var distance:=0.0
	var previous_side:=Vector3.ZERO
	for j in range(path.size()):
		if j>0: distance+=path[j].distance_to(path[j-1])
		var tangent:Vector3=(path[mini(j+1,path.size()-1)]-path[maxi(j-1,0)]).normalized()
		if j==0 or j==path.size()-1:
			if key.begins_with("Adapter_"): tangent=Vector3.RIGHT
			if key.begins_with("Elbow_base"): tangent=Vector3.RIGHT if j==0 else Vector3.UP*signf(path[-1].y)
			if key.begins_with("Elbow_end"): tangent=Vector3.UP*signf(path[-1].y) if j==0 else Vector3.RIGHT
		# Parallel-transport a circular section through a 3D path. The former
		# XY-only frame collapsed rings when a discharge turned along Z.
		var side:=previous_side-tangent*previous_side.dot(tangent)
		if side.length_squared()<.000001:
			side=(Vector3.BACK if absf(tangent.z)<.9 else Vector3.UP).cross(tangent)
		side=side.normalized();previous_side=side
		var across:=tangent.cross(side).normalized()
		for r in [outer,inner]:
			for k in range(radial):
				var a:float=k*TAU/radial;var n:Vector3=side*cos(a)+across*sin(a)
				vertices.append(path[j]+n*r);normals.append(n if r==outer else -n);uv.append(Vector2(float(k)/radial*TAU*r,distance))
	for j in range(path.size()-1):
		for k in range(radial):
			var a:=j*radial*2+k;var c:=j*radial*2+(k+1)%radial;var n:=radial*2
			indices.append_array(PackedInt32Array([a,c,c+n,a,c+n,a+n,a+radial,c+n+radial,c+radial,a+radial,a+n+radial,c+n+radial]))
	# Annular end rims close the pipe wall, never the fluid bore.
	for j in [0,path.size()-1]:
		var tangent:Vector3=(path[mini(j+1,path.size()-1)]-path[maxi(j-1,0)]).normalized()
		var base:=vertices.size()
		for k in range(radial*2):
			vertices.append(vertices[j*radial*2+k]); normals.append(-tangent if j==0 else tangent);uv.append(Vector2.ZERO)
		for k in range(radial):
			var a:=base+k;var c:=base+(k+1)%radial
			var face:=PackedInt32Array([a,c,a+radial,c,c+radial,a+radial])
			if j==0: face.reverse()
			indices.append_array(face)
	# Godot front faces are clockwise; explicit normals remain outward.
	for i in range(0,indices.size(),3):
		var temporary:=indices[i+1];indices[i+1]=indices[i+2];indices[i+2]=temporary
	var arrays:=[];arrays.resize(Mesh.ARRAY_MAX);arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_TEX_UV]=uv;arrays[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	if meshes.size()>=64: meshes.erase(meshes.keys()[0])
	meshes[key]=mesh;return mesh
static func part(parent:Node3D,key:String,path:Array,origin:Vector3,role:String="pipe",outer:float=.69,inner:float=.62) -> MeshInstance3D:
	var node:=MeshInstance3D.new();node.name=key.validate_node_name();node.mesh=tube(key,path,outer,inner);node.material_override=material(role);node.position=origin;parent.add_child(node)
	return node
static func create(kind:String,record:Dictionary,collision:bool=false) -> Node3D:
	var root:=Node3D.new();root.name="HydraulicConnections"
	var problem:=Data.error(kind,record)
	if not problem.is_empty(): root.set_meta("error",problem);return root
	var profile:=Data.profile(kind)
	for id in profile.ports:
		var port:Dictionary=profile.ports[id];var dock:Array=port.dock_m;var direction:Array=port.direction
		var assembly:=Node3D.new();assembly.name=id;root.add_child(assembly);assembly.position=Vector3(dock[0],dock[1],dock[2]);assembly.rotation.y=-atan2(float(direction[2]),float(direction[0]))
		var delta:float=record.bed_local_y+record[port.field]-dock[1]
		var sign_y:=1.0 if delta>=0 else -1.0;var radius:=2.25;var span:=4.5
		if absf(delta)<span:
			var path:Array=[]
			for i in range(49):
				var t:=i/48.0;path.append(Vector3(span*t,delta*(3*t*t-2*t*t*t),0))
			part(assembly,"Adapter_%0.4f"%delta,path,Vector3.ZERO)
		else:
			var lower:Array=[];var upper:Array=[]
			for i in range(25):
				var a:=i*PI/48;lower.append(Vector3(radius*sin(a),sign_y*radius*(1-cos(a)),0));upper.append(Vector3(radius*(1-cos(a)),sign_y*radius*sin(a),0))
			part(assembly,"Elbow_base_%d"%sign_y,lower,Vector3.ZERO)
			var length:=absf(delta)-span;var count:=int(floor(length/.5));var trim:=length-count*.5
			for i in range(count):part(assembly,"Tube_050_%d"%sign_y,[Vector3.ZERO,Vector3(0,sign_y*.5,0)],Vector3(radius,sign_y*(radius+i*.5),0))
			if trim>.00001:part(assembly,"Datum_trim_%0.4f_%d"%[trim,sign_y],[Vector3.ZERO,Vector3(0,sign_y*trim,0)],Vector3(radius,sign_y*(radius+count*.5),0))
			part(assembly,"Elbow_end_%d"%sign_y,upper,Vector3(radius,sign_y*(radius+length),0))
		# Flanges surround the wall; the final port plane matches the end of the bore.
		part(assembly,"Flanged_mouth",[Vector3(-.08,0,0),Vector3.ZERO],Vector3(span,delta,0),"flange",.79,.692)
		var marker:=Marker3D.new();marker.name="MatingPlane";marker.position=Vector3(span,delta,0);assembly.add_child(marker)
		# Paired supports reach the selected mouth; footing and the body do not move.
		var foot_y:float=record.bed_local_y-dock[1]
		var support_top:float=delta-.70
		if support_top>foot_y:
			for z in [-.52,.52]:
				var support:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(.16,support_top-foot_y,.16);support.mesh=box;support.material_override=material("support");support.position=Vector3(span-.12,(support_top+foot_y)/2,z);support.name="Mouth_support";assembly.add_child(support)
			var cradle:=MeshInstance3D.new();var beam:=BoxMesh.new();beam.size=Vector3(.3,.12,1.3);cradle.mesh=beam;cradle.material_override=material("support");cradle.position=Vector3(span-.12,support_top-.06,0);assembly.add_child(cradle)
			for level in range(int((support_top-foot_y)/2)):
				var brace:=MeshInstance3D.new();var mesh:=BoxMesh.new();mesh.size=Vector3(.12,sqrt(5.0),.12);brace.mesh=mesh;brace.material_override=material("support");brace.position=Vector3(span-.12,foot_y+level*2+1,0);brace.rotation.x=atan(.5)*(1 if level%2==0 else -1);assembly.add_child(brace)
		var footing:=MeshInstance3D.new();var slab:=BoxMesh.new();slab.size=Vector3(.65,.12,1.5);footing.mesh=slab;footing.material_override=material("concrete");footing.position=Vector3(span-.12,foot_y+.06,0);assembly.add_child(footing)

		if collision:
			for child in assembly.get_children():
				if child is MeshInstance3D: child.create_trimesh_collision()
	root.set_meta("revision",record.revision);return root

static func direct_dam(record:Dictionary) -> Node3D:
	# Factory-integrated intake collar and tailwater downspout, not a routed pipe module.
	var root:=Node3D.new();root.name="DirectDamManifold"
	var input_y:float=record.bed_local_y+record.input
	var output_y:float=record.bed_local_y+record.output
	var intake:Array=[];var tail:Array=[]
	for i in range(49):
		var t:=i/48.0;var u:=1-t
		# The collar stays on the dam's upstream side and mates at the fixed machine dock.
		intake.append(Vector3(-3.0,input_y,0)*u*u*u+Vector3(-4.0,input_y,0)*3*u*u*t+Vector3(-4.0,1.05,0)*3*u*t*t+Vector3(-3,1.05,0)*t*t*t)
		tail.append(Vector3(0,1.05,3)*u*u*u+Vector3(0,1.05,4.2)*3*u*u*t+Vector3(-2,output_y+.7,4)*3*u*t*t+Vector3(-2,output_y,4)*t*t*t)
	part(root,"DirectIntake_%0.3f"%input_y,intake,Vector3.ZERO)
	part(root,"DirectTail_%0.3f"%output_y,tail,Vector3.ZERO)
	return root
