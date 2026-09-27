extends RefCounted
## Underground network overlay, independent of the authored surface pipe assets.
## Route coordinates retain their actual depth; the underground view reveals them.
const Visual=preload("res://scripts/pipes/pipe_visual.gd")
const HALO=preload("res://shaders/underground_pipe_halo.gdshader")

static func rounded_path(points:Array) -> Array:
	if points.size()<2:return []
	var result:Array=[points[0]]
	for i in range(1,points.size()-1):
		var a:Vector3=points[i-1];var b:Vector3=points[i];var c:Vector3=points[i+1]
		var incoming:Vector3=(b-a).normalized();var outgoing:Vector3=(c-b).normalized()
		var angle:=incoming.angle_to(outgoing)
		if angle<.0001:result.append(b);continue
		if angle>PI-.0001:return []
		var trim:=minf(.4*tan(angle*.5),minf(a.distance_to(b),b.distance_to(c))*.49)
		var r:=trim/tan(angle*.5);var start:Vector3=b-incoming*trim
		var axis:=incoming.cross(outgoing).normalized();var center:=start+axis.cross(incoming)*r
		for j in 9:result.append(center+(start-center).rotated(axis,angle*j/8.0))
	result.append(points[-1]);return result

static func _mesh(path:Array,radius:float,good:String,halo:bool=false) -> ArrayMesh:
	var data:=Visual.contract();var info:Dictionary=data.indicators[good]
	var half:float=data.band_width_m*.5;var gap:float=data.gas_band_gap_m*.5
	var samples:Array=[path[0]];var distances:Array[float]=[0.0];var travelled:=0.0
	for i in range(path.size()-1):
		var a:Vector3=path[i];var b:Vector3=path[i+1];var length:=a.distance_to(b)
		if length<.000001:continue
		var cuts:Array[float]=[]
		for repeat in range(int(floor(travelled))-1,int(ceil(travelled+length))+2):
			for edge in [-half,-gap,gap,half,half+.19]:
				var d:float=repeat+edge-travelled
				if d>.000001 and d<length-.000001:cuts.append(d)
		cuts.sort();cuts.append(length)
		for d in cuts:samples.append(a.lerp(b,d/length));distances.append(travelled+d)
		travelled+=length
	var vertices:=PackedVector3Array();var normals:=PackedVector3Array();var uv:=PackedVector2Array()
	var body_indices:=PackedInt32Array();var contents_indices:=PackedInt32Array();var radial:=12
	var previous:=Vector3.ZERO
	for j in samples.size():
		var tangent:Vector3=(samples[mini(j+1,samples.size()-1)]-samples[maxi(j-1,0)]).normalized()
		var side:=previous-tangent*previous.dot(tangent)
		if side.length_squared()<.000001:side=tangent.cross(Vector3.BACK if absf(tangent.z)<.9 else Vector3.UP)
		side=side.normalized();previous=side;var across:=tangent.cross(side)
		for k in radial:
			var n:=side*cos(k*TAU/radial)+across*sin(k*TAU/radial)
			vertices.append(samples[j]+n*radius);normals.append(n);uv.append(Vector2(float(k)/radial,distances[j]))
	for j in range(samples.size()-1):
		var distance:float=(distances[j]+distances[j+1])*.5
		var phase:=absf(fposmod(distance+.5,1.0)-.5)
		var is_contents:bool=phase<half and (info.phase!="gas" or phase>=gap)
		if halo and is_contents:continue # No emissive or additive geometry over paint.
		for k in radial:
			var a:=j*radial+k;var b:=j*radial+(k+1)%radial
			var direction:Vector3=(samples[j+1]-samples[j]).normalized()
			var up:=Vector3.UP-direction*direction.y
			if up.length_squared()<.001:up=Vector3.BACK
			up=up.normalized()
			var forward_phase:=fposmod(distance,1.0)
			if halo and forward_phase>=half and forward_phase<half+.19 and (normals[a]+normals[b]).normalized().dot(up)>=0:continue
			var indices:=PackedInt32Array([a,b+radial,b,a,a+radial,b+radial])
			if is_contents:contents_indices.append_array(indices)
			else:body_indices.append_array(indices)
	if not halo:
		for repeat in range(int(ceil(travelled))):
			var target:float=repeat+half
			if target+.19>travelled:continue
			for j in range(samples.size()-1):
				if target<distances[j] or target>distances[j+1]:continue
				var direction:Vector3=(samples[j+1]-samples[j]).normalized()
				var point:Vector3=samples[j]+direction*(target-distances[j])
				var up:=Vector3.UP-direction*direction.y
				if up.length_squared()<.001:up=Vector3.BACK
				up=up.normalized();var across:=direction.cross(up)
				var base:=vertices.size()
				for row in range(9):
					for k in range(25):
						var u:float=-1+float(k)/12
						var distance:float=target-.004+float(row)/8*(.004+.18*(1-absf(u)))
						var local_point:=point;var tangent:=direction
						for segment in range(samples.size()-1):
							if distances[segment]<=distance and distance<=distances[segment+1]:
								tangent=(samples[segment+1]-samples[segment]).normalized()
								local_point=samples[segment]+tangent*(distance-distances[segment]);break
						var top:=Vector3.UP-tangent*tangent.y
						if top.length_squared()<.001:top=Vector3.BACK
						top=top.normalized()
						var normal:=top*cos(u*PI/2)+tangent.cross(top)*sin(u*PI/2)
						vertices.append(local_point+normal*(radius+.001));normals.append(normal);uv.append(Vector2(.1,target))
				for row in range(8):
					for k in range(24):
						var a:=base+row*25+k
						contents_indices.append_array(PackedInt32Array([a,a+26,a+1,a,a+25,a+26]))
				break
	# Close the simplified overlay ends; these discs are not pressure fittings.
	if not halo:
		for end in [0,samples.size()-1]:
			var normal:Vector3=(samples[end]-samples[1 if end==0 else end-1]).normalized()
			var base:=vertices.size()
			vertices.append(samples[end]);normals.append(normal);uv.append(Vector2(.5,distances[end]))
			for k in radial:
				vertices.append(vertices[end*radial+k]);normals.append(normal);uv.append(Vector2(float(k)/radial,distances[end]))
			var phase:=absf(fposmod(distances[end]+.5,1.0)-.5)
			var is_contents:bool=phase<half and (info.phase!="gas" or phase>=gap)
			for k in radial:
				var a:=base+1+k;var b:=base+1+(k+1)%radial
				var indices:=PackedInt32Array([base,a,b] if end==0 else [base,b,a])
				if is_contents:contents_indices.append_array(indices)
				else:body_indices.append_array(indices)
	var mesh:=ArrayMesh.new()
	for group in 2:
		var indices:PackedInt32Array=body_indices if group==0 else contents_indices
		if indices.is_empty():continue
		var arrays:=[];arrays.resize(Mesh.ARRAY_MAX);arrays[Mesh.ARRAY_VERTEX]=vertices;arrays[Mesh.ARRAY_NORMAL]=normals;arrays[Mesh.ARRAY_TEX_UV]=uv;arrays[Mesh.ARRAY_INDEX]=indices
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		mesh.surface_set_name(mesh.get_surface_count()-1,"grey" if group==0 else "contents")
	return mesh

static func create(points:Array,good:String) -> Node3D:
	var data:=Visual.contract()
	if not data.indicators.has(good) or points.size()<2:return null
	for i in points.size():
		if not points[i] is Vector3 or not points[i].is_finite():return null
		if i>0 and points[i].distance_to(points[i-1])<.000001:return null
	var path:=rounded_path(points)
	if path.is_empty():return null
	var root:=Node3D.new();root.name="UndergroundPipe";root.set_meta("contents_id",good);root.set_meta("mode","underground")
	var body:=StandardMaterial3D.new();body.resource_name="UndergroundGrey";body.albedo_color=Color(.10,.105,.11);body.roughness=.8
	body.emission_enabled=true;body.emission=Color(.10,.105,.11);body.emission_energy_multiplier=.8
	var paint:=StandardMaterial3D.new();paint.resource_name="UndergroundContents_"+good;paint.albedo_color=Color(data.indicators[good].color).srgb_to_linear();paint.roughness=.72;paint.emission_enabled=false
	paint.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	var pipe:=MeshInstance3D.new();pipe.name="SimpleTube";pipe.mesh=_mesh(path,.09,good);pipe.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for surface in pipe.mesh.get_surface_count():
		pipe.set_surface_override_material(surface,body if pipe.mesh.surface_get_name(surface)=="grey" else paint)
	root.add_child(pipe)
	var halo:=MeshInstance3D.new();halo.name="GreyHalo";halo.mesh=_mesh(path,.108,good,true);halo.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var glow:=ShaderMaterial.new();glow.shader=HALO;halo.material_override=glow;root.add_child(halo)
	return root
