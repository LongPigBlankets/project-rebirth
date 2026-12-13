extends SceneTree
const Belt=preload("res://scripts/conveyors/elevated_conveyor_visual.gd")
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
	expect(not Belt.valid("trough","double",3,4),"No paired trough")
	expect(not Belt.valid("flat","single",2,3),"Unsupported height rejected")
	for type in ["flat_single","flat_double","trough_single"]:
		var info:Dictionary=spec.variants[type];var family:String=info.family;var variant:String=info.variant
		for height in [2,4,6]:
			for grade in [1,2,3,4]:
				var name:="%s_conveyor_g%d_%s_%dm"%[family,grade,variant,height];var previous:=999999
				for lod in ["near","medium","far"]:
					var model:=Belt.load_candidate(source,family,variant,grade,height,lod);expect(model!=null,"Load "+name);stage.add_child(model)
					var tris:=0;var surfaces:=0;var visible:=0
					for mesh in model.find_children("*","MeshInstance3D",true,false):
						if not mesh.visible:continue
						visible+=1;surfaces+=mesh.mesh.get_surface_count()
						for i in mesh.mesh.get_surface_count():
							var arrays:Array=mesh.mesh.surface_get_arrays(i);tris+=arrays[Mesh.ARRAY_INDEX].size()/3
							expect(arrays[Mesh.ARRAY_TEX_UV]!=null and arrays[Mesh.ARRAY_COLOR]!=null,"UV and weathering")
					var box:=bounds(model);var width:=4.0 if variant=="double" else 2.0
					expect(box.position.x>=-width/2-.002 and box.end.x<=width/2+.002 and box.position.y>=-.002 and box.end.y<=height+.60 and box.position.z>=-2.002 and box.end.z<=2.002,"Envelope "+name)
					expect(absf(box.position.y)<.002,"Ground origin and feet")
					expect(visible==1 and tris<previous,"Selected and decreasing LOD");previous=tris
					expect(tris<=spec.lod_budget[lod] and surfaces<=12,"Runtime budget")
					for turn in 4:
						model.rotation.y=turn*PI/2
						for port in ["in","out"]:
							var node:=model.find_child("Port_"+port,true,false) as Node3D;var target:=Vector3(0,height,-2 if port=="in" else 2).rotated(Vector3.UP,turn*PI/2)
							expect(node!=null and node.global_position.distance_to(target)<.002,"Elevated rotated seam")
					model.rotation.y=0;expect(Belt.set_travel(model,.65),"Belt travel controllable")
					for material in model.get_meta("belt_materials"):
						expect(material.get_shader_parameter("travel_m")==.65,"Lane and LOD phases synchronized")
					Belt.set_travel(model,0);frame(model)
					if lod=="near" or (grade==4 and height==6):await capture(name+"-"+lod)
					costs[name+"/"+lod]={"triangles":tris,"surfaces":surfaces}
					if lod=="near" and height==6 and grade in [1,4]:frame(model,Vector3(1,.6,-1.4));await capture(name+"-reverse")
					model.free()
			var ladder:=Node3D.new();stage.add_child(ladder)
			for grade in [1,2,3,4]:
				var model:=Belt.load_candidate(source,family,variant,grade,height);ladder.add_child(model);model.position.x=(grade-2.5)*(4 if variant=="double" else 3)
			vp.size=Vector2i(2200,1400);frame(ladder,Vector3(-.18,.7,1.55));await capture(type+"-%dm-ladder"%height);ladder.free();vp.size=Vector2i(1200,1000)
		var heights:=Node3D.new();stage.add_child(heights)
		for i in 3:
			var model:=Belt.load_candidate(source,family,variant,3,[2,4,6][i]);heights.add_child(model);model.position.x=(i-1)*(4 if variant=="double" else 3.3)
		vp.size=Vector2i(1800,1400);frame(heights,Vector3(-.18,.7,1.55));await capture(type+"-heights");heights.free();vp.size=Vector2i(1200,1000)
	var f:=FileAccess.open(out+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"costs":costs,"godot_version":Engine.get_version_info()},"  "))
	print("ELEVATED_REVIEW ",checks," checks; ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
