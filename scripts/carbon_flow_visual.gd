extends Node3D
## Deterministic cosmetic flow, sampled by the existing production snapshot.
## No timers, physics or extra production; pausing the snapshot freezes the effect.
const GRAINS:=20
const PUFFS:=36
static var grain_mesh:ArrayMesh
static var puff_mesh:QuadMesh
var grains:MultiMeshInstance3D
var dust:MultiMeshInstance3D
var surface:=Vector3.ZERO
var drop:=Vector3.ZERO
func setup(surface_point:Vector3,drop_point:Vector3)->void:
	surface=surface_point;drop=drop_point
	if grain_mesh==null:
		var seed_mesh:=SphereMesh.new();seed_mesh.radial_segments=7;seed_mesh.rings=3;seed_mesh.radius=1;seed_mesh.height=2
		var arrays:=seed_mesh.get_mesh_arrays()
		var vertices:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for i in range(vertices.size()):vertices[i]*=.8+.2*sin(float(i)*7.13)
		arrays[Mesh.ARRAY_VERTEX]=vertices
		var st:=SurfaceTool.new();var raw:=ArrayMesh.new();raw.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		st.create_from(raw,0);st.deindex();st.set_smooth_group(-1);st.generate_normals();grain_mesh=st.commit()
		var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.045,.047,.047);mat.roughness=.96
		grain_mesh.surface_set_material(0,mat)
	if puff_mesh==null:
		var img:=Image.create(32,32,false,Image.FORMAT_RGBA8)
		for y in range(32):
			for x in range(32):
				var r:=Vector2((x-15.5)/15.5,(y-15.5)/15.5).length()
				var a:=pow(maxf(0,1-r*r),2)*(.78+.22*sin(x*1.9+y*2.7))
				img.set_pixel(x,y,Color(1,1,1,a))
		var mat:=StandardMaterial3D.new();mat.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;mat.vertex_color_use_as_albedo=true
		img.generate_mipmaps()
		mat.billboard_mode=BaseMaterial3D.BILLBOARD_ENABLED;mat.billboard_keep_scale=true
		mat.albedo_texture=ImageTexture.create_from_image(img)
		mat.texture_filter=BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		mat.no_depth_test=false;mat.cull_mode=BaseMaterial3D.CULL_DISABLED
		puff_mesh=QuadMesh.new();puff_mesh.size=Vector2.ONE;puff_mesh.material=mat
	grains=_instances("FallingCoal",grain_mesh,GRAINS,false)
	dust=_instances("CoalDust",puff_mesh,PUFFS,true)
	visible=false
func _instances(label:String,mesh:Mesh,count:int,colours:bool)->MultiMeshInstance3D:
	var node:=MultiMeshInstance3D.new();node.name=label;node.multimesh=MultiMesh.new()
	node.multimesh.transform_format=MultiMesh.TRANSFORM_3D;node.multimesh.use_colors=colours
	node.multimesh.mesh=mesh;node.multimesh.instance_count=count
	node.multimesh.custom_aabb=AABB(Vector3(-2.5,2,-2.5),Vector3(5,5,5))
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visibility_range_end=55;node.visibility_range_end_margin=5
	add_child(node);return node
func grain_position(index:int,time:float,loading:bool)->Vector3:
	var phase:=fposmod(time*.8+index*.61803399,1)
	if loading:
		# Visible free fall starts below the hood and ends inside the coal pile.
		return drop+Vector3(sin(index*9.1)*.06,-.48*phase*phase,cos(index*7.3)*.09)
	var angle:=float(index)*2.399963
	var r:=lerpf(.62,.03,phase)
	return surface+Vector3(cos(angle)*r,.22-.62*phase,sin(angle)*r)
func dust_position(index:int,time:float)->Vector3:
	var phase:=fposmod(time*.23+index*.381966,1)
	var angle:=index*2.399963
	var radius:=.18+phase*(.80+fposmod(index*.37,.65))
	return surface+Vector3(cos(angle)*radius,.19+phase*(.75+fposmod(index*.23,.8)),sin(angle)*radius)
func sample(time:float,loading:bool,milling:bool)->void:
	visible=loading or milling
	if not visible:return
	for i in range(GRAINS):
		var p:=grain_position(i,time,loading and (not milling or i%2==0))
		var size:=.065+fposmod(i*.029,.055)
		var basis:=Basis.from_euler(Vector3(i*.53+time*.3,i*.91,i*.31+time*.55)).scaled(Vector3(size,size*.85,size*1.12))
		grains.multimesh.set_instance_transform(i,Transform3D(basis,p))
	for i in range(PUFFS):
		var phase:=fposmod(time*.23+i*.381966,1)
		var size:=.16+phase*.64
		var opacity:=sin(PI*phase)*(.23 if milling else .16)
		dust.multimesh.set_instance_transform(i,Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*size),dust_position(i,time)))
		dust.multimesh.set_instance_color(i,Color(.22,.225,.22,opacity))
