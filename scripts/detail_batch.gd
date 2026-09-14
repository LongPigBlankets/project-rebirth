extends Node3D
## Immutable spatial instance buffers. Only visibility/mesh LOD changes at runtime.
const CELL_SIZE:float=12.0
var cell_size:float=CELL_SIZE
const EDGE_MARGIN:float=0.20 # Fraction of the whole viewport, on EACH edge.
var chunks:Array[Dictionary]=[]
var total_instances:int=0
var max_distance:float=105.0
var medium_start:float=52.0
var far_start:float=160.0
const MIN_GRASS_PIXELS:float=0.6
var full_mesh:Mesh
var medium_mesh:Mesh
var far_mesh:Mesh
var full_triangles:int=0
var medium_triangles:int=0
var far_triangles:int=0
var material_override:Material
var cast_shadow:int=GeometryInstance3D.SHADOW_CASTING_SETTING_ON:
	set(value):
		cast_shadow=value
		for chunk in chunks: chunk.node.cast_shadow=value

func build(mesh:Mesh,medium:Mesh,material:Material,transforms:Array[Transform3D],limit:float,far:Mesh=null) -> void:
	full_mesh=mesh
	medium_mesh=medium
	far_mesh=far
	full_triangles=mesh.get_faces().size()/3
	medium_triangles=medium.get_faces().size()/3 if medium!=null else full_triangles
	far_triangles=far.get_faces().size()/3 if far!=null else medium_triangles
	material_override=material
	max_distance=limit
	total_instances=transforms.size()
	var cells:Dictionary={}
	for transform in transforms:
		var key:=Vector2i(floori(transform.origin.x/cell_size),floori(transform.origin.z/cell_size))
		if not cells.has(key): cells[key]=[]
		cells[key].append(transform)
	var mesh_bounds:=mesh.get_aabb()
	for key in cells:
		var origin:=Vector3(key.x*cell_size,0,key.y*cell_size)
		var instances:=MultiMesh.new()
		instances.transform_format=MultiMesh.TRANSFORM_3D
		instances.mesh=mesh
		instances.instance_count=cells[key].size()
		var bounds:=AABB()
		for i in range(cells[key].size()):
			var transform:Transform3D=cells[key][i]
			transform.origin-=origin
			instances.set_instance_transform(i,transform)
			var part: AABB=transform*mesh_bounds
			bounds=part if i==0 else bounds.merge(part)
		# Includes wind displacement after instance scaling (up to ~0.28m).
		bounds=bounds.grow(0.35)
		instances.custom_aabb=bounds
		var node:=MultiMeshInstance3D.new()
		node.name="Cell_%d_%d"%[key.x,key.y]
		node.position=origin
		node.multimesh=instances
		node.material_override=material
		node.cast_shadow=cast_shadow
		node.visible=false
		add_child(node)
		chunks.append({"node":node,"center":origin+bounds.get_center(),"radius":bounds.size.length()*0.5,"lod":0})

static func sphere_in_view(local:Vector3,radius:float,projection:Projection,near_plane:float,far_plane:float) -> bool:
	var depth:float=-local.z
	if depth+radius<near_plane or depth-radius>far_plane: return false
	# NDC ±1 is the original frame. ±1.4 adds 20% of its full width/height
	# to each side. Test spheres against sloping planes, not projected centers.
	var tx:float=(1.0+2.0*EDGE_MARGIN)/absf(projection.x.x)
	var ty:float=(1.0+2.0*EDGE_MARGIN)/absf(projection.y.y)
	return absf(local.x)<=depth*tx+radius*sqrt(1.0+tx*tx) and absf(local.y)<=depth*ty+radius*sqrt(1.0+ty*ty)

func update_visibility(camera:Camera3D) -> void:
	var inverse:=camera.global_transform.affine_inverse()
	var camera_position:=camera.global_position
	var near_plane:=camera.near
	var far_plane:=camera.far
	var projection:=camera.get_camera_projection()
	# Conservative projected size: retain a field through the entire angled
	# frustum until even the nearest tuft is subpixel, not a circle on the ground.
	var viewport_height:=maxf(camera.get_viewport().get_visible_rect().size.y,camera.get_viewport().get_texture().get_height())
	var pixel_scale:=viewport_height*absf(projection.y.y)*0.5*0.7
	if far_mesh!=null:
		material_override.set_shader_parameter("lod_camera_position",camera_position)
		material_override.set_shader_parameter("lod_camera_forward",-camera.global_basis.z)
		material_override.set_shader_parameter("lod_pixel_scale",pixel_scale)
	for chunk in chunks:
		var nearest:float=maxf(0,camera_position.distance_to(chunk.center)-chunk.radius)
		var local:Vector3=inverse*chunk.center
		var detail_visible:bool=pixel_scale/maxf(near_plane,-local.z-chunk.radius)>=MIN_GRASS_PIXELS if far_mesh!=null else nearest<=max_distance
		var enabled:bool=detail_visible and sphere_in_view(local,chunk.radius,projection,near_plane,far_plane)
		var node:MultiMeshInstance3D=chunk.node
		if node.visible!=enabled: node.visible=enabled
		if not enabled or medium_mesh==null: continue
		# Full mesh already fades its extra blades by 52m, so this swap does not pop.
		var lod:int=1 if nearest>=medium_start else 0
		if far_mesh!=null and nearest>=far_start: lod=2
		if lod!=chunk.lod:
			node.multimesh.mesh=far_mesh if lod==2 else (medium_mesh if lod else full_mesh)
			chunk.lod=lod

func stats() -> Dictionary:
	var result:Dictionary={"chunks":chunks.size(),"active_chunks":0,"instances":total_instances,"active_instances":0,"triangles":0}
	for chunk in chunks:
		var node:MultiMeshInstance3D=chunk.node
		if not node.visible: continue
		result.active_chunks+=1
		result.active_instances+=node.multimesh.instance_count
		result.triangles+=node.multimesh.instance_count*(far_triangles if chunk.lod==2 else (medium_triangles if chunk.lod==1 else full_triangles))
	return result
