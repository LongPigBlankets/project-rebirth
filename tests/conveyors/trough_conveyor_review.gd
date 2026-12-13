extends SceneTree
const Belt=preload("res://scripts/conveyors/trough_conveyor_visual.gd")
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
	vp=SubViewport.new();vp.size=Vector2i(1200,900);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
	stage=Node3D.new();vp.add_child(stage)
	var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
	var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
	var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
	var ground:=box_mesh(Vector3(100,.1,100),Color(.25,.31,.27));ground.position.y=-.06;stage.add_child(ground)
	camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
	for form in ["lumpy","granular","powder"]:expect(Belt.allows_load("regular",form),"Regular bulk accepted")
	for size in ["large","very_large"]:expect(not Belt.allows_load(size,"lumpy"),"Oversize bulk rejected")
	for form in ["liquid","gas","heat","electricity","discrete"]:expect(not Belt.allows_load("regular",form),"Nonbulk rejected")
	for grade in [1,2,3,4]:
		for variant in ["single"]:
			var name:="trough_conveyor_g%d_%s"%[grade,variant];var previous:=999999
			for lod in ["near","medium","far"]:
				var model:=Belt.load_candidate(source+"/"+name+".glb",lod);expect(model!=null,"GLB load");stage.add_child(model)
				var tris:=0;var surfaces:=0;var visible:=0
				for mesh in model.find_children("*","MeshInstance3D",true,false):
					if not mesh.visible:continue
					visible+=1;surfaces+=mesh.mesh.get_surface_count()
					for i in mesh.mesh.get_surface_count():
						var arrays:Array=mesh.mesh.surface_get_arrays(i);tris+=arrays[Mesh.ARRAY_INDEX].size()/3
						expect(arrays[Mesh.ARRAY_TEX_UV]!=null,"UVs exist")
						expect(arrays[Mesh.ARRAY_COLOR]!=null,"Weathering channel exists")
				var b:=bounds(model);var envelope:Array=spec.variants[variant].envelope_m
				expect(b.position.x>=-envelope[0]/2-.002 and b.end.x<=envelope[0]/2+.002 and b.position.y>=-.002 and b.end.y<=envelope[1]+.002 and b.position.z>=-2.002 and b.end.z<=2.002,"Bounds")
				expect(visible==1,"One selected LOD");expect(tris<previous,"Decreasing LOD triangles");previous=tris
				expect(tris<=int(spec.lod_budget[lod]) and surfaces<=int(spec.lod_budget.surfaces),"Cost budget")
				for rotation in range(4):
					model.rotation.y=rotation*PI/2
					for port in ["in","out"]:
						var p:Array=spec.ports[port];var node:=model.find_child("Port_"+port,true,false) as Node3D
						expect(node!=null and node.global_position.distance_to(Vector3(p[0],p[1],p[2]).rotated(Vector3.UP,rotation*PI/2))<.002,"Rotated seam")
				model.rotation.y=0
				expect(Belt.set_travel(model,1.0),"Advance belt")
				for material in model.get_meta("belt_materials"):
					expect(material.get_shader_parameter("travel_m")==1.0,"Synchronized material phase")
				expect(not Belt.set_travel(model,NAN),"Invalid animation rejected")
				Belt.set_travel(model,0)
				frame(model);await capture(name+"-"+lod)
				costs[name+"/"+lod]={"triangles":tris,"surfaces":surfaces,"scene_draw_calls":vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)}
				if lod=="near":frame(model,Vector3(1,.22,-1.4));await capture(name+"-reverse")
				model.free()
	# A common-scale row of all four grades, with clear spacing and no cropping.
	var ladder:=Node3D.new();stage.add_child(ladder)
	for grade in [1,2,3,4]:
		var model:=Belt.load_candidate(source+"/trough_conveyor_g%d_single.glb"%grade);ladder.add_child(model);model.position.x=(grade-2.5)*2.5
	vp.size=Vector2i(2000,1000);frame(ladder,Vector3(-.18,1.2,1.55));await capture("ladder");ladder.free()
	# Short movement demonstration: payloads stay on the belt throughout,
	# without shrinking, wrapping or teleporting at a module boundary.
	var demo:=Node3D.new();stage.add_child(demo);var belts:Array=[];var cargo:Array=[]
	for i in 2:
		var grade:=1 if i==0 else 4
		var model:=Belt.load_candidate(source+"/trough_conveyor_g%d_single.glb"%grade);demo.add_child(model);model.position.x=-1.2 if i==0 else 1.2;belts.append(model)
		var load:=Node3D.new();demo.add_child(load);load.position.x=model.position.x;cargo.append(load)
		var rng:=RandomNumberGenerator.new();rng.seed=100+i
		for n in 24:
			var lump:=MeshInstance3D.new();var shape:=SphereMesh.new();shape.radial_segments=7;shape.rings=3;shape.radius=.036 if i==0 else .058;shape.height=shape.radius*1.5;lump.mesh=shape
			var material:=StandardMaterial3D.new();material.albedo_color=Color(.53,.37,.16) if i==0 else Color(.27+.025*(n%3),.30,.31);material.roughness=.96;lump.material_override=material;load.add_child(lump)
			lump.scale=Vector3(rng.randf_range(.8,1.15),rng.randf_range(.75,1.2),rng.randf_range(.8,1.15))
			var x:float=(n%3-1)*.10+rng.randf_range(-.012,.012)
			lump.position=Vector3(x,.8+shape.height*lump.scale.y/2,(n/3)*.10-.35+rng.randf_range(-.024,.024));lump.rotation.y=n*.81
	vp.size=Vector2i(1200,900);frame(demo,Vector3(-.15,1.25,1.50));DirAccess.make_dir_recursive_absolute(out+"/frames")
	for i in 96:
		var travel:=float(i)/24*.22
		for j in 2:Belt.set_travel(belts[j],travel);cargo[j].position.z=-.40+travel
		await process_frame;RenderingServer.force_draw()
		expect(vp.get_texture().get_image().save_png(out+"/frames/%04d.png"%i)==OK,"Animation frame")
	var file:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);file.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("CONVEYOR_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
