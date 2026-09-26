extends SceneTree
const H=preload("res://scripts/hydro_connections.gd")
const V=preload("res://scripts/hydro_connection_visual.gd")
var output:String
func _init() -> void: run.call_deferred()
func run() -> void:
	output=ProjectSettings.globalize_path("res://../review/hydro-g3-kaplan/components")
	DirAccess.make_dir_recursive_absolute(output)
	var viewport:=SubViewport.new();viewport.size=Vector2i(1300,1050);viewport.own_world_3d=true;viewport.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(viewport)
	var world:=Node3D.new();viewport.add_child(world)
	var env:=WorldEnvironment.new();var e:=Environment.new();e.background_mode=Environment.BG_SKY;var sky:=Sky.new();var sky_material:=ProceduralSkyMaterial.new();sky_material.sky_top_color=Color("576b7d");sky_material.sky_horizon_color=Color("c4cbd0");sky.sky_material=sky_material;e.sky=sky;e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR;e.ambient_light_color=Color("d4e5ec");e.ambient_light_energy=.65;env.environment=e;world.add_child(env)
	var light:=DirectionalLight3D.new();light.rotation_degrees=Vector3(-55,-35,0);light.light_energy=2;light.shadow_enabled=true;world.add_child(light)
	var camera:=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=21;camera.position=Vector3(-18,16,20);world.add_child(camera);camera.look_at(Vector3(-1,3,1))
	var floor_mesh:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(60,60);floor_mesh.mesh=plane;floor_mesh.position.y=-1;var floor_mat:=StandardMaterial3D.new();floor_mat.albedo_color=Color("516363");floor_mat.roughness=1;floor_mesh.material_override=floor_mat;world.add_child(floor_mesh)
	var doc:=GLTFDocument.new();var state:=GLTFState.new()
	var path:=ProjectSettings.globalize_path("res://.asset-image/hydro-g3-kaplan/build-14/kaplan_turbine.glb")
	if doc.append_from_file(path,state)!=OK: push_error("Kaplan source failed to load");quit(1);return
	var machine:Node3D=doc.generate_scene(state);world.add_child(machine)
	preload("res://scripts/power_factory.gd").configure(machine,"power")
	# The review camera must not cause the imported distant LODs to replace the near mesh.
	for node in machine.find_children("*","MeshInstance3D",true,false):
		node.visibility_range_begin=0;node.visibility_range_end=0
		if str(node.name).ends_with("_medium") or str(node.name).ends_with("_far"):node.hide()
	var report:Array=[]
	for pair in [["low",2.0,1.0],["mid",5.0,2.0],["step",9.5,1.0],["high",10.0,1.0]]:
		var record:Dictionary={"version":1,"revision":1,"input":pair[1],"output":pair[2],"bed_local_y":-.99}
		var adapters:=V.create("kaplan_turbine",record);world.add_child(adapters)
		await process_frame;await process_frame;await RenderingServer.frame_post_draw
		viewport.get_texture().get_image().save_png(output+"/kaplan-"+pair[0]+".png")
		var export_state:=GLTFState.new();var export_doc:=GLTFDocument.new()
		export_doc.append_from_scene(adapters,export_state);export_doc.write_to_filesystem(export_state,output+"/connections-"+pair[0]+".glb")
		var triangles:=0;var instances:=0;var unique:Dictionary={}
		for mesh in adapters.find_children("*","MeshInstance3D",true,false):
			instances+=1;unique[mesh.mesh.get_instance_id()]=true
			triangles+=mesh.mesh.get_faces().size()/3
		report.append({"name":pair[0],"input_m":pair[1],"output_m":pair[2],"mesh_instances":instances,"unique_meshes":unique.size(),"triangles":triangles})
		adapters.free()
	var file:=FileAccess.open(output+"/metrics.json",FileAccess.WRITE);file.store_string(JSON.stringify({"variants":report,"shared_cached_meshes":V.meshes.size(),"source":"runtime assembler; GLBs are review exports, not baked game variants"},"  "));file.close()
	print("HYDRO_COMPONENTS: four images and reusable assembly GLBs; cached meshes: ",V.meshes.size());quit()
