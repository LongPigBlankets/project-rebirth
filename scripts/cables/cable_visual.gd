extends RefCounted
## Runtime geometry: one black cable finish, explicit pylon attachment markers.
## All path/transform inputs are in the returned node's parent coordinate space.
const HALO=preload("res://shaders/underground_pipe_halo.gdshader")
static var _contract:Dictionary={}
static var _black:StandardMaterial3D
static var _steel:StandardMaterial3D

static func contract()->Dictionary:
	if _contract.is_empty():_contract=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/cable_visuals.json"))
	return _contract.duplicate(true)

static func underground_error(nominal_kv:float)->String:
	if not is_finite(nominal_kv) or nominal_kv<=0:return "A known, positive nominal voltage is required."
	if nominal_kv>=float(contract().underground.nominal_kv_exclusive_max):return "Underground cables cannot carry 100 kV or higher."
	return ""

static func _points_error(points:Array)->String:
	if points.size()<2:return "A cable needs at least two route points."
	for i in points.size():
		if not points[i] is Vector3 or not points[i].is_finite():return "Route points must be finite 3D positions."
		if i>0 and points[i].distance_to(points[i-1])<.001:return "Consecutive route points must be distinct."
	return ""

static func _support_error(support:Dictionary)->String:
	if not contract().pylons.has(str(support.get("grade",0))):return "Unknown pylon grade."
	if not support.get("transform") is Transform3D:return "Missing pylon transform."
	var t:Transform3D=support.transform
	if not t.is_finite():return "Pylon transform must be finite."
	if t.basis.get_scale().distance_to(Vector3.ONE)>.001 or t.basis.y.distance_to(Vector3.UP)>.001 or absf(t.basis.determinant()-1)>.001:return "Pylons must be upright and unscaled."
	if absf(t.basis.x.dot(t.basis.z))>.001:return "Pylon transform cannot be sheared."
	return ""

static func overhead_error(a:Dictionary,b:Dictionary)->String:
	for support in [a,b]:
		var error:=_support_error(support)
		if not error.is_empty():return error
	if a.grade!=b.grade:return "Different pylon grades need a transition support."
	var delta:Vector3=b.transform.origin-a.transform.origin
	var flat:=Vector3(delta.x,0,delta.z)
	if flat.length()<2:return "Supports are too close for a span."
	for support in [a,b]:
		if absf(flat.normalized().dot(support.transform.basis.z))<.9999:return "These are straight-line supports; bends need a tension support."
	# A 180-degree turn must not swap A/C conductors and cause crossing wires.
	if a.transform.basis.x.dot(b.transform.basis.x)<.9999:return "Support phase orientations must match."
	return ""

static func span_points(a:Vector3,b:Vector3,sag:float,lod:String="near")->Array:
	if not contract().lods.has(lod) or not a.is_finite() or not b.is_finite() or not is_finite(sag) or sag<0:return []
	var count:=maxi(2,int(ceil(a.distance_to(b)/float(contract().lods[lod].step_m))))
	var result:Array=[]
	for i in count+1:
		var t:=float(i)/count
		result.append(a.lerp(b,t)-Vector3.UP*(4*sag*t*(1-t)))
	return result

static func _append_tube(vertices:PackedVector3Array,normals:PackedVector3Array,uv:PackedVector2Array,indices:PackedInt32Array,path:Array,radius:float,radial:int)->void:
	var base:=vertices.size();var travelled:=0.0;var previous:=Vector3.ZERO
	for i in path.size():
		if i>0:travelled+=path[i].distance_to(path[i-1])
		var tangent:Vector3=(path[mini(i+1,path.size()-1)]-path[maxi(0,i-1)]).normalized()
		var side:=previous-tangent*previous.dot(tangent)
		if side.length_squared()<.000001:side=tangent.cross(Vector3.UP if absf(tangent.y)<.9 else Vector3.RIGHT)
		side=side.normalized();previous=side
		for k in radial:
			var normal:=side*cos(k*TAU/radial)+tangent.cross(side)*sin(k*TAU/radial)
			vertices.append(path[i]+normal*radius);normals.append(normal);uv.append(Vector2(float(k)/radial,travelled))
	for i in path.size()-1:
		for k in radial:
			var a:=base+i*radial+k;var b:=base+i*radial+(k+1)%radial
			indices.append_array(PackedInt32Array([a,b+radial,b,a,a+radial,b+radial]))
	# Closed ends terminate inside the receiving clamp, not as open tube mouths.
	for end in [0,path.size()-1]:
		var cap:=vertices.size();var normal:Vector3=(path[end]-path[1 if end==0 else end-1]).normalized()
		vertices.append(path[end]);normals.append(normal);uv.append(Vector2.ZERO)
		for k in radial:
			vertices.append(vertices[base+end*radial+k]);normals.append(normal);uv.append(Vector2.ZERO)
		for k in radial:
			var x:=cap+1+k;var y:=cap+1+(k+1)%radial
			indices.append_array(PackedInt32Array([cap,x,y] if end==0 else [cap,y,x]))

static func tube_mesh(paths:Array,radial:int)->ArrayMesh:
	var vertices:=PackedVector3Array();var normals:=PackedVector3Array();var uv:=PackedVector2Array();var indices:=PackedInt32Array()
	for path in paths:_append_tube(vertices,normals,uv,indices,path.points,path.radius,radial)
	var arrays:=[];arrays.resize(Mesh.ARRAY_MAX);arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_TEX_UV]=uv;arrays[Mesh.ARRAY_INDEX]=indices
	var mesh:=ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays);return mesh

static func _mesh_node(root:Node3D,name:String,paths:Array,radial:int,material:Material)->MeshInstance3D:
	var node:=MeshInstance3D.new();node.name=name;node.mesh=tube_mesh(paths,radial);node.material_override=material;root.add_child(node);return node

static func create_overhead(a:Dictionary,b:Dictionary,lod:String="near")->Node3D:
	if not overhead_error(a,b).is_empty() or not contract().lods.has(lod):return null
	var data:=contract();var grade:Dictionary=data.pylons[str(a.grade)]
	var flat:Vector3=b.transform.origin-a.transform.origin;flat.y=0
	var sag:float=flat.length()*float(data.overhead.sag_ratio)
	var paths:Array=[];var phases:Dictionary={};var spacers:Array=[]
	for anchor in grade.anchors:
		var p:Vector3=Vector3(anchor.position_m[0],anchor.position_m[1],anchor.position_m[2])
		var start:Vector3=a.transform*p;var end:Vector3=b.transform*p
		var wire_sag:=sag*(.65 if anchor.kind=="earth" else 1.0)
		paths.append({"id":anchor.id,"points":span_points(start,end,wire_sag,lod),"radius":data.overhead.shield_radius_m if anchor.kind=="earth" else data.overhead.radius_m})
		if anchor.kind=="phase":
			var phase:String=str(anchor.id).split("_")[1]
			if not phases.has(phase):phases[phase]=[]
			phases[phase].append([start,end])
	# Bundle spacers connect subconductors of the same phase only.
	if lod!="far" and int(grade.bundle_count)>1:
		var stations:=maxi(1,int(flat.length()/12))
		for i in range(1,stations+1):
			var t:=float(i)/(stations+1)
			for phase in phases.values():
				var points:Array=[];var center:=Vector3.ZERO
				for ends in phase:
					var point:Vector3=ends[0].lerp(ends[1],t)-Vector3.UP*(4*sag*t*(1-t))
					points.append(point);center+=point
				center/=points.size()
				for point in points:spacers.append({"points":[center,point],"radius":.025})
	if _black==null:
		_black=StandardMaterial3D.new();_black.resource_name="Shared_Black_Cable";_black.albedo_color=Color(.018,.021,.024);_black.roughness=.58;_black.metallic=.12
		_steel=StandardMaterial3D.new();_steel.resource_name="Cable_Bundle_Spacer";_steel.albedo_color=Color(.28,.30,.32);_steel.metallic=.65;_steel.roughness=.42
	var root:=Node3D.new();root.name="OverheadCables"
	_mesh_node(root,"BlackConductors",paths,int(data.lods[lod].radial),_black)
	if not spacers.is_empty():_mesh_node(root,"BundleSpacers",spacers,6,_steel)
	root.set_meta("mode","overhead");root.set_meta("grade",a.grade);root.set_meta("wire_count",paths.size());root.set_meta("nominal_kv",grade.nominal_kv if grade.nominal_kv!=null else "unspecified");root.set_meta("paths",paths)
	return root

static func create_underground(points:Array,nominal_kv:float,overlay_visible:bool=false)->Node3D:
	if not underground_error(nominal_kv).is_empty() or not _points_error(points).is_empty():return null
	var data:Dictionary=contract().underground;var paths:Array=[];var halos:Array=[]
	# Each route leg is exactly straight. Shared endpoints overlap cleanly;
	# no elbow fitting, rounded bend or overhead sag is introduced.
	for i in points.size()-1:
		paths.append({"points":[points[i],points[i+1]],"radius":data.radius_m})
		var direction:Vector3=(points[i+1]-points[i]).normalized()
		halos.append({"points":[points[i]+direction*.002,points[i+1]-direction*.002],"radius":data.halo_radius_m})
	var root:=Node3D.new();root.name="UndergroundCable";root.visible=overlay_visible
	var light:=StandardMaterial3D.new();light.resource_name="Underground_Cable_Light";light.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	light.albedo_color=Color(.60,.64,.67);light.emission_enabled=true;light.emission=Color(.60,.64,.67);light.emission_energy_multiplier=.6
	var body:=_mesh_node(root,"LightThread",paths,6,light);body.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var glow:=ShaderMaterial.new();glow.shader=HALO
	var halo:=_mesh_node(root,"ThreadHalo",halos,8,glow);halo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	root.set_meta("mode","underground");root.set_meta("nominal_kv",nominal_kv);root.set_meta("route_points",points.duplicate());return root
