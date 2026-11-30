extends SceneTree
const Belt=preload("res://scripts/conveyors/transport_stack_visual.gd")
var vp:SubViewport
var stage:Node3D
var camera:Camera3D
var out:String
var checks:=0
var failures:Array[String]=[]
var costs:Dictionary={}
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func bounds(root:Node3D)->AABB:
	var result:=AABB();var first:=true
	for mesh in root.find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree():continue
		var box:AABB=mesh.global_transform*mesh.get_aabb();result=box if first else result.merge(box);first=false
	return result
func frame(model:Node3D,direction:Vector3=Vector3(-1,.9,1.3))->void:
	var box:=bounds(model);var target:=box.get_center();camera.position=target+direction.normalized()*30;camera.look_at(target)
	var view:=camera.global_transform.affine_inverse();var low:=Vector2(INF,INF);var high:=-low
	for i in 8:
		var v:Vector3=view*box.get_endpoint(i);low=low.min(Vector2(v.x,v.y));high=high.max(Vector2(v.x,v.y))
	camera.size=maxf(high.y-low.y,(high.x-low.x)*vp.size.y/float(vp.size.x))*1.18
func capture(name:String)->void:
	for i in 10:await process_frame
	RenderingServer.force_draw();expect(vp.get_texture().get_image().save_png(out+"/"+name+".png")==OK,"Capture "+name)
func box_mesh(size:Vector3,color:Color)->MeshInstance3D:
	var node:=MeshInstance3D.new();var shape:=BoxMesh.new();shape.size=size;node.mesh=shape;var mat:=StandardMaterial3D.new();mat.albedo_color=color;mat.roughness=.65;node.material_override=mat;return node
func run()->void:
	var args:=OS.get_cmdline_user_args();var source:String=args[0];out=args[1];DirAccess.make_dir_recursive_absolute(out)
	var spec:=Belt.contract()
	vp=SubViewport.new();vp.size=Vector2i(1200,1400);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	stage=Node3D.new();vp.add_child(stage)
	var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
	var ground:=box_mesh(Vector3(100,.1,100),Color(.25,.31,.27));ground.position.y=-.06;stage.add_child(ground)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
	var good:Array=spec.scenarios[0].routes.duplicate(true)
	expect(Belt.valid(good),"Valid mixed slots")
	expect(Belt.valid([{"tier":0,"grade":2,"family":"flat","variant":"single"}]),"Programmatic integer values accepted")
	var bad:=good.duplicate(true);bad.append(good[0]);expect(not Belt.valid(bad),"Fifth route rejected")
	bad=good.duplicate(true);bad[1].tier=0;expect(not Belt.valid(bad),"Duplicate occupied slot rejected")
	bad=good.duplicate(true);bad[1].tier=1.5;expect(not Belt.valid(bad),"Fractional slot rejected")
	bad=good.duplicate(true);bad[1].tier=4;expect(not Belt.valid(bad),"Out of range slot rejected")
	bad=good.duplicate(true);bad[2].variant="double";expect(not Belt.valid(bad),"No double trough")
	bad=good.duplicate(true);bad[1].variant="double";expect(not Belt.valid(bad),"No double pipe route")
	expect(not Belt.valid([]),"No empty rack placement")
	for tier in 4:expect(is_equal_approx(Belt.level(tier),.8+2*tier),"Height datum")
	for scenario in spec.scenarios:
		expect(Belt.valid(scenario.routes),"Scenario valid "+scenario.id)
		var previous:=999999
		for lod in ["near","medium","far"]:
			var model:=Belt.load_candidate(source+"/"+scenario.id+".glb",lod);expect(model!=null,"Load "+scenario.id);stage.add_child(model)
			var tris:=0;var surfaces:=0;var visible:=0
			for mesh in model.find_children("*","MeshInstance3D",true,false):
				if not mesh.visible:continue
				visible+=1;surfaces+=mesh.mesh.get_surface_count()
				for i in mesh.mesh.get_surface_count():
					var arrays:Array=mesh.mesh.surface_get_arrays(i);tris+=arrays[Mesh.ARRAY_INDEX].size()/3
					expect(arrays[Mesh.ARRAY_TEX_UV]!=null and arrays[Mesh.ARRAY_COLOR]!=null,"UV/weathering")
			expect(visible==scenario.routes.size()+1,"Only selected LOD shown")
			expect(tris<previous,"Decreasing LOD triangles");previous=tris
			expect(tris<=spec.lod_budget[lod] and surfaces<=spec.lod_budget.surfaces,"Stack cost budget")
			for turn in 4:
				model.rotation.y=turn*PI/2
				for route in scenario.routes:
					for port in ["in","out"]:
						var node:=model.find_child("Port_tier%d_%s"%[route.tier,port],true,false) as Node3D
						var target:=Vector3(0,Belt.level(int(route.tier)),-2 if port=="in" else 2).rotated(Vector3.UP,turn*PI/2)
						expect(node!=null and node.global_position.distance_to(target)<.002,"Rotated tier seam")
				model.rotation.y=0
			for route in scenario.routes:
				var has_belt:bool=route.family!="pipe"
				expect(Belt.set_tier_travel(model,int(route.tier),float(route.tier)+.25)==has_belt,"Independent belt route phase")
			for mesh in model.find_children("Tier*","MeshInstance3D",true,false):
				var tier:=int(str(mesh.name).substr(4,1))
				for i in mesh.mesh.get_surface_count():
					var mat=mesh.get_surface_override_material(i)
					if mat is ShaderMaterial:expect(mat.get_shader_parameter("travel_m")==tier+.25,"Other routes retain their phase")
			frame(model,Vector3(-1,.55,1.6));await capture(scenario.id+"-"+lod)
			if lod=="near":
				frame(model,Vector3(1,.45,-1.6));await capture(scenario.id+"-reverse")
				frame(model,Vector3(0,.03,1));await capture(scenario.id+"-end")
			costs[scenario.id+"/"+lod]={"triangles":tris,"surfaces":surfaces};model.free()
	var f:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("STACK_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
