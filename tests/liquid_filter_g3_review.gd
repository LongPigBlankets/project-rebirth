extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
var checks:=0
var failures:Array[String]=[]
var vp:SubViewport
var world:Node3D
var camera:Camera3D
var out:String
func expect(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func snap(label:String,p:Vector3,size:float,target:Vector3)->void:
 camera.position=p;camera.size=size;camera.look_at(target)
 for i in range(10):await process_frame
 RenderingServer.force_draw(false);expect(vp.get_texture().get_image().save_png(out+"/"+label+".png")==OK,"Capture "+label)
func run()->void:
 var args:=OS.get_cmdline_user_args();out=args[1];DirAccess.make_dir_recursive_absolute(out)
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/liquid-filter-g3/scoped-contract.json"))
 var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(args[0],state)==OK,"GLB imports");var model:=doc.generate_scene(state);Factory.configure(model,"chemistry")
 vp=SubViewport.new();vp.size=Vector2i(1300,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world);world.add_child(model)
 for group in ["Drum","Frame","ValveHead","DoctorBlade","Trough","FeedPump","VacuumPlant","ProcessPipes","Access"]:expect(model.find_child(group,true,false)!=null,"Named group "+group)
 var ports:Array=Contract.ports(spec);expect(ports.size()==3,"Three independently identified endpoints")
 for turn in range(4):
  model.rotation.y=-turn*PI/2
  for port in ports:
   var marker:=model.find_child("Port_"+str(port.id),true,false) as Node3D
   expect(marker!=null,"Marker "+str(port.id))
   if marker:expect(marker.global_position.is_equal_approx(Contract.rotate_position(Contract.position(port,spec.footprint),turn)),"Rotated marker "+str(port.id))
 model.rotation.y=0
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  var inside:=true
  for vertex in mesh.mesh.get_faces():
   var q:Vector3=model.global_transform.affine_inverse()*mesh.global_transform*vertex
   if abs(q.x)>3.002 or abs(q.z)>3.002 or q.y<-.002 or q.y>7.002:inside=false;break
  expect(inside,"Envelope "+str(mesh.name))
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
 await snap("iso",Vector3(-11,8,14),11.8,Vector3(0,3.05,0))
 await snap("reverse",Vector3(11,8,-14),11.8,Vector3(0,3.05,0))
 await snap("drum",Vector3(-7,7,9),5.8,Vector3(0,2.3,0))
 await snap("drive",Vector3(10,6,6),5.2,Vector3(1.8,2.0,.4))
 await snap("feed-valve",Vector3(-9,6,7),5.1,Vector3(-1.75,2.0,.45))
 await snap("receivers",Vector3(9,8,-10),7.1,Vector3(1.2,4.1,-2.0))
 await snap("access",Vector3(-10,7,-10),7.4,Vector3(-.6,2.75,-1.7))
 await snap("top",Vector3(0,16,.01),7.4,Vector3(0,0,0))
 var pack:=model.find_child("Drum",true,false) as Node3D
 var cake:=model.find_child("CakeState",true,false) as Node3D
 pack.hide();cake.hide()
 await snap("trough-cutaway",Vector3(-7,9,10),7.0,Vector3(0,1.5,0))
 pack.show();cake.show()

 if args.size()>2:
  var previous_doc:=GLTFDocument.new();var previous_state:=GLTFState.new()
  expect(previous_doc.append_from_file(args[2],previous_state)==OK,"Approved G2 comparison imports")
  var previous:=previous_doc.generate_scene(previous_state);Factory.configure(previous,"chemistry");world.add_child(previous)
  for mesh in previous.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
  model.hide();await snap("g2-comparison",Vector3(-11,8,14),11.8,Vector3(0,3.05,0));previous.queue_free();await process_frame;model.show()

 for level in ["medium","far"]:
  for mesh in model.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+level)
  await snap("lod-"+level,Vector3(-11,8,14),11.8,Vector3(0,3.05,0))
 for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).ends_with("_near")
 camera.position=Vector3(-11,8,14);camera.size=11.8;camera.look_at(Vector3(0,3.05,0))
 var samples:Array[float]=[];var last:=Time.get_ticks_usec()
 for i in range(60):
  await process_frame
  var now:=Time.get_ticks_usec();samples.append((now-last)/1000.0);last=now
 samples.sort();RenderingServer.force_draw(false)
 var visible:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 model.hide()
 for i in range(10):await process_frame
 RenderingServer.force_draw(false)
 var hidden:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":{"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Compatibility scene including scene/vsync; not isolated GPU cost"}},"\t"));f.close()
 print("LIQUID_FILTER_G3_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
