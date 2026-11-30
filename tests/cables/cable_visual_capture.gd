extends SceneTree
const Cable=preload("res://scripts/cables/cable_visual.gd")
const Factory=preload("res://scripts/workshop_factory.gd")
var viewport:SubViewport
var stage:Node3D
var camera:Camera3D
var model:Node3D
var out:String
var metrics:Array=[]
func _init()->void:run.call_deferred()
func bounds(root:Node3D)->AABB:
	var result:=AABB();var first:=true
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		var box:AABB=mesh.global_transform*mesh.get_aabb();result=box if first else result.merge(box);first=false
	return result
func capture(name:String,direction:Vector3=Vector3(1,.60,1.25),padding:float=1.15)->void:
	var box:=bounds(model);var target:=box.get_center()
	camera.position=target+direction.normalized()*200;camera.look_at(target)
	var view:=camera.global_transform.affine_inverse();var low:=Vector2(INF,INF);var high:=-low
	for i in 8:
		var point:Vector3=view*box.get_endpoint(i);low=low.min(Vector2(point.x,point.y));high=high.max(Vector2(point.x,point.y))
	camera.size=maxf(high.y-low.y,(high.x-low.x)*viewport.size.y/float(viewport.size.x))*padding
	for i in 16:await process_frame
	RenderingServer.force_draw();assert(viewport.get_texture().get_image().save_png(out+"/"+name+".png")==OK)
	var triangles:=0;var surfaces:=0
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		surfaces+=mesh.mesh.get_surface_count()
		for i in mesh.mesh.get_surface_count():triangles+=mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_INDEX].size()/3
	metrics.append({"view":name,"triangles_including_pylons":triangles,"surfaces_including_pylons":surfaces,"scene_draw_calls":viewport.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)})
	print("CABLE_CAPTURE ",name)
func pylon(path:String,lod:String)->Node3D:
	var document:=GLTFDocument.new();var state:=GLTFState.new();assert(document.append_from_file(path,state)==OK)
	var result:=document.generate_scene(state)
	for mesh in result.find_children("*","MeshInstance3D",true,false):
		mesh.visibility_range_begin=0;mesh.visibility_range_end=0
		# Remove other LODs from a static reference export; the source retains all.
		if not str(mesh.name).ends_with("_"+lod):mesh.free()
	Factory.configure(result,"power")
	# Factory installs distance ranges; fixed-LOD review cameras sit 200m away.
	for mesh in result.find_children("*","MeshInstance3D",true,false):
		mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=true
	return result
func export_sample(name:String)->void:
	var document:=GLTFDocument.new();var state:=GLTFState.new()
	assert(document.append_from_scene(model,state)==OK)
	assert(document.write_to_filesystem(state,out+"/"+name+".glb")==OK)
func run()->void:
	var args:=OS.get_cmdline_user_args();var source:String=args[0];out=args[1];DirAccess.make_dir_recursive_absolute(out)
	viewport=SubViewport.new();viewport.size=Vector2i(1600,1100);viewport.own_world_3d=true;viewport.msaa_3d=Viewport.MSAA_4X;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
	stage=Node3D.new();viewport.add_child(stage)
	var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
	var ground:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(600,600);ground.mesh=plane;ground.position.y=-.008
	var material:=StandardMaterial3D.new();material.albedo_color=Color(.28,.35,.30);material.roughness=1;ground.material_override=material;stage.add_child(ground)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
	for grade in [1,2,3,4]:
		var length:float=[26.0,36.0,48.0,60.0][grade-1]
		for lod in ["near","medium","far"]:
			model=Node3D.new();model.name="CableSpanG%d"%grade;stage.add_child(model)
			var a:=pylon(source+"/pylon_g%d.glb"%grade,lod);var b:=pylon(source+"/pylon_g%d.glb"%grade,lod)
			model.add_child(a);model.add_child(b);a.position.z=-length/2;b.position.z=length/2
			var wires:=Cable.create_overhead({"grade":grade,"transform":a.transform},{"grade":grade,"transform":b.transform},lod)
			assert(wires!=null);model.add_child(wires)
			# Check the actual imported marker positions, not only the source contract.
			for path in wires.get_meta("paths"):
				assert(path.points[0].distance_to(a.find_child(path.id,true,false).global_position)<.001)
				assert(path.points[-1].distance_to(b.find_child(path.id,true,false).global_position)<.001)
			await capture("overhead-g%d-%s"%[grade,lod])
			if lod=="near":
				export_sample("overhead-g%d"%grade)
				await capture("overhead-g%d-side"%grade,Vector3(1,.15,.22))
			model.free()
	# Unequal support heights prove the ends stay attached on sloped terrain.
	model=Node3D.new();model.name="SlopedSpan";stage.add_child(model)
	var a:=pylon(source+"/pylon_g1.glb","near");var b:=pylon(source+"/pylon_g1.glb","near");model.add_child(a);model.add_child(b)
	a.position=Vector3(0,0,-13);b.position=Vector3(0,3,13)
	model.add_child(Cable.create_overhead({"grade":1,"transform":a.transform},{"grade":1,"transform":b.transform}))
	# Terrain pedestal makes the elevated foundation visible instead of floating.
	var pedestal:=MeshInstance3D.new();var box:=BoxMesh.new();box.size=Vector3(3,3,3);pedestal.mesh=box;pedestal.position=Vector3(0,1.5,13);pedestal.material_override=material;model.add_child(pedestal)
	await capture("unequal-heights");model.free()
	model=Node3D.new();model.name="UndergroundCableReview";stage.add_child(model)
	var routes:Array=[
		[Vector3(-6,-1,-2),Vector3(6,-1,-2)],
		[Vector3(-6,-1,0),Vector3(0,-1,0),Vector3(0,-1,4)],
		[Vector3(0,-1,0),Vector3(6,-1,0)],
		[Vector3(-6,-1.25,1),Vector3(-2,-1.25,1),Vector3(-2,-1.25,4)],
		[Vector3(-6,-1.25,1.35),Vector3(-2.35,-1.25,1.35),Vector3(-2.35,-1.25,4)]
	]
	for route in routes:
		var cable:=Cable.create_underground(route,20,true);assert(cable!=null);model.add_child(cable)
	ground.position.y=-1.65;material.albedo_color=Color(.045,.052,.06)
	# A faint metre grid gives the thin thread scale without pipe-style fittings.
	var grid_material:=StandardMaterial3D.new();grid_material.albedo_color=Color(.09,.10,.11);grid_material.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in range(-7,8):
		for axis in 2:
			var line:=MeshInstance3D.new();var shape:=BoxMesh.new();shape.size=Vector3(.012,.008,14) if axis==0 else Vector3(14,.008,.012);line.mesh=shape
			line.position=Vector3(i,-1.63,0) if axis==0 else Vector3(0,-1.63,i);line.material_override=grid_material;model.add_child(line)
	await capture("underground-threads",Vector3(.5,1,.75));await capture("underground-top",Vector3(0,1,.001))
	var file:=FileAccess.open(out+"/capture-metrics.json",FileAccess.WRITE);file.store_string(JSON.stringify({"godot_version":Engine.get_version_info(),"captures":metrics},"  "))
	print("CABLE_CAPTURE_COMPLETE");quit()
