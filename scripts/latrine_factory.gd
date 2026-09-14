extends RefCounted
## Small dark timber outhouse. Shared mesh/materials, no extra lights or bodies.
static var mesh:ArrayMesh
static var wood:StandardMaterial3D
static var hardware:StandardMaterial3D

static func plank(surface:SurfaceTool,size:Vector3,position:Vector3,rotation:Vector3=Vector3.ZERO) -> void:
	var primitive:=BoxMesh.new(); primitive.size=size
	var arrays:=primitive.surface_get_arrays(0)
	var transform:=Transform3D(Basis.from_euler(rotation),position)
	var grain:=size.max_axis_index()
	var shade:=0.92+0.08*sin(position.x*49+position.z*32+position.y*19)
	for index in arrays[Mesh.ARRAY_INDEX]:
		var vertex:Vector3=arrays[Mesh.ARRAY_VERTEX][index]
		var normal:Vector3=arrays[Mesh.ARRAY_NORMAL][index]
		var a: int=(grain+1)%3
		if absf(normal[a])>0.8: a=(grain+2)%3
		var b:int=grain
		if absf(normal[b])>0.8: b=(grain+2)%3
		surface.set_normal(transform.basis*normal)
		surface.set_uv(Vector2(vertex[a]*0.8+position.x*0.71+position.z*0.61,vertex[b]*0.32+position.y*0.63))
		surface.set_color(Color(shade,shade,shade))
		surface.add_vertex(transform*vertex)

static func build_mesh() -> ArrayMesh:
	wood=StandardMaterial3D.new(); wood.resource_name="Latrine_Dark_Timber"
	wood.albedo_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Color.png")
	wood.normal_enabled=true
	wood.normal_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Normal.png")
	wood.normal_scale=0.4
	wood.roughness_texture=preload("res://assets/buildings/storage/timber_storage_Storage_Timber_Roughness.png")
	wood.roughness_texture_channel=BaseMaterial3D.TEXTURE_CHANNEL_RED
	wood.albedo_color=Color(0.64,0.59,0.53)
	wood.roughness=0.95; wood.vertex_color_use_as_albedo=true
	wood.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	hardware=StandardMaterial3D.new(); hardware.resource_name="Latrine_Hardware"
	hardware.albedo_color=Color("30322e"); hardware.roughness=0.78; hardware.metallic=0.5
	var st:=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_material(wood)
	# Raised floor and sleepers replace the old solid colour foundation.
	for x in [-0.59,0.59]: plank(st,Vector3(0.18,0.14,1.64),Vector3(x,0.07,0))
	for i in range(9): plank(st,Vector3(1.47,0.08,0.176),Vector3(0,0.17,-0.73+i*0.18))
	for side in [-1,1]:
		for z in [-0.71,0.71]: plank(st,Vector3(0.11,2.14,0.11),Vector3(side*0.68,1.19,z))
		for i in range(9):
			var z:float=-0.72+i*0.18
			var top:float=2.34-z*0.12
			plank(st,Vector3(0.065,top-0.21,0.174),Vector3(side*0.72,(top+0.21)*0.5,z))
	for i in range(9): plank(st,Vector3(0.158,2.20,0.065),Vector3(-0.66+i*0.165,1.31,-0.765))
	# Front jambs, framed closed door, exposed brace and real vent gaps above it.
	for x in [-0.65,0.65]: plank(st,Vector3(0.17,2.05,0.10),Vector3(x,1.24,0.74))
	for i in range(7): plank(st,Vector3(0.153,1.80,0.07),Vector3(-0.468+i*0.156,1.14,0.77))
	for y in [0.45,1.88]: plank(st,Vector3(1.07,0.095,0.055),Vector3(0,y,0.827))
	plank(st,Vector3(0.09,1.70,0.05),Vector3(0,1.16,0.832),Vector3(0,0,-0.51))
	for y in [2.10,2.22]: plank(st,Vector3(1.21,0.060,0.10),Vector3(0,y,0.74))
	# Roof slopes down toward the +Z entrance; all wall tips remain below it.
	for i in range(10): plank(st,Vector3(0.168,0.095,1.83),Vector3(-0.765+i*0.17,2.49,0),Vector3(0.12,0,0))
	for x in [-0.85,0.85]: plank(st,Vector3(0.055,0.12,1.86),Vector3(x,2.45,0),Vector3(0.12,0,0))
	plank(st,Vector3(1.75,0.12,0.065),Vector3(0,2.345,0.92))
	plank(st,Vector3(0.95,0.10,0.20),Vector3(0,0.05,0.87))
	st.generate_tangents(); var result:=st.commit()
	st=SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); st.set_material(hardware)
	for y in [0.46,1.87]: plank(st,Vector3(0.28,0.045,0.025),Vector3(-0.43,y,0.87))
	plank(st,Vector3(0.15,0.045,0.04),Vector3(0.43,1.14,0.88))
	st.generate_tangents(); st.commit(result)
	return result

static func create() -> MeshInstance3D:
	if mesh==null: mesh=build_mesh()
	var node:=MeshInstance3D.new(); node.name="DarkTimberLatrine"; node.mesh=mesh
	return node
