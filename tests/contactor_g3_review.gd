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
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/contactor-g3/scoped-contract.json"))
 var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(args[0],state)==OK,"GLB imports");var model:=doc.generate_scene(state);Factory.configure(model,"chemistry")
 vp=SubViewport.new();vp.size=Vector2i(1300,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world);world.add_child(model)
 for group in ["ShellFront","ShellBack","Trays","GasPipes","LiquidPipes","RichPump","LeanPump","GasControlValve","Reboiler","Exchanger","Recovery"]:expect(model.find_child(group,true,false)!=null,"Named group "+group)
 var ports:Array=Contract.ports(spec);expect(ports.size()==5,"Five independently identified endpoints")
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
   if abs(q.x)>3.002 or abs(q.z)>3.002 or q.y<-.002 or q.y>10.402:inside=false;break
  expect(inside,"Envelope "+str(mesh.name))
 var olddoc:=GLTFDocument.new();var oldstate:=GLTFState.new()
 expect(olddoc.append_from_file(args[2],oldstate)==OK,"Approved G2 imports for upgrade check")
 var oldmodel:=olddoc.generate_scene(oldstate)
 for port in ports:
  if port.id=="heat_in":continue
  var oldmarker:=oldmodel.find_child("Port_"+str(port.id),true,false) as Node3D
  var marker:=model.find_child("Port_"+str(port.id),true,false) as Node3D
  expect(oldmarker!=null and marker!=null and oldmarker.transform.is_equal_approx(marker.transform),"G2 connection preserved: "+str(port.id))
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
 await snap("guard-level-1",Vector3(-6,5.65,8),6.0,Vector3(-.6,2.05,.5))
 await snap("guard-level-2",Vector3(-6,6.95,8),6.0,Vector3(-.6,3.35,.5))
 await snap("guard-level-3",Vector3(-6,8.25,8),6.0,Vector3(-.6,4.65,.5))
 await snap("guard-level-4",Vector3(-6,9.55,8),6.0,Vector3(-.6,5.95,.5))
 await snap("guard-level-5",Vector3(-6,10.85,8),6.0,Vector3(-.6,7.25,.5))
 await snap("guard-level-6",Vector3(-6,12.15,8),6.0,Vector3(-.6,8.55,.5))
 await snap("guard-plan",Vector3(.01,15.15,.01),6.6,Vector3(0,8.15,0))
 await snap("iso",Vector3(-12,12,15),15.5,Vector3(0,4.7,0))
 model.hide();world.add_child(oldmodel);Factory.configure(oldmodel,"chemistry")
 for mesh in oldmodel.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
 await snap("g2-comparison",Vector3(-12,12,15),15.5,Vector3(0,4.7,0))
 oldmodel.queue_free();model.show()
 await snap("reverse",Vector3(12,12,-15),15.5,Vector3(0,4.7,0))
 await snap("front",Vector3(0,9,17),14,Vector3(0,4.8,0))
 await snap("gas-pipes",Vector3(12,8,8),10.5,Vector3(1,4,0))
 await snap("reboiler",Vector3(7,5,-10),6.5,Vector3(0,1.6,-1.5))
 await snap("pump",Vector3(5,4,10),5.3,Vector3(.2,1.2,1.6))
 await snap("top",Vector3(-6,16,7),7.0,Vector3(.6,8.7,0))
 var front:=model.find_child("ShellFront",true,false) as Node3D
 var roof:=model.find_child("Roof",true,false) as Node3D
 front.hide();roof.hide()
 await snap("cutaway",Vector3(6,9,16),13.5,Vector3(0,4.8,0))
 await snap("trays",Vector3(5,9,9),5.4,Vector3(1.15,6.5,.65))
 await snap("regenerator",Vector3(-8,9,7),7.0,Vector3(-1.35,4.1,-1.5))
 front.show();roof.show()
 for level in ["medium","far"]:
  for mesh in model.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+level)
  await snap("lod-"+level,Vector3(-12,12,15),15.5,Vector3(0,4.7,0))
 for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).ends_with("_near")
 camera.position=Vector3(-12,12,15);camera.size=15.5;camera.look_at(Vector3(0,4.7,0))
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
 print("CONTACTOR_G3_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
