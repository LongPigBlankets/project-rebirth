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
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/contactor-g4/scoped-contract.json"))
 var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(args[0],state)==OK,"GLB imports");var model:=doc.generate_scene(state);Factory.configure(model,"chemistry")
 vp=SubViewport.new();vp.size=Vector2i(1300,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world);world.add_child(model)
 for group in ["ShellFront","ShellBack","CatalystBeds","GasPipes","LiquidPipes","QuenchValve","CatalystDavit","GasControlValve","Preheater","Exchanger","Knockout"]:expect(model.find_child(group,true,false)!=null,"Named group "+group)
 var glass_surfaces:=0;var luminous_surfaces:=0
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  if not str(mesh.name).ends_with("_near"):continue
  for i in range(mesh.mesh.get_surface_count()):
   var material=mesh.get_active_material(i)
   if material is StandardMaterial3D:
    if str(material.resource_name).contains("Glass") and material.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED:glass_surfaces+=1
    if str(material.resource_name).contains("LedTeal") and material.emission_enabled:luminous_surfaces+=1
 expect(glass_surfaces>=2,"Glass is transparent in the actual runtime material")
 expect(luminous_surfaces>=2,"Teal windows and access lighting carry emission")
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
   if abs(q.x)>3.002 or abs(q.z)>3.002 or q.y<-.002 or q.y>11.802:inside=false;break
  expect(inside,"Envelope "+str(mesh.name))
 var olddoc:=GLTFDocument.new();var oldstate:=GLTFState.new()
 expect(olddoc.append_from_file(args[2],oldstate)==OK,"Approved G3 imports for upgrade check")
 var oldmodel:=olddoc.generate_scene(oldstate)
 for port in ports:
  var oldmarker:=oldmodel.find_child("Port_"+str(port.id),true,false) as Node3D
  var marker:=model.find_child("Port_"+str(port.id),true,false) as Node3D
  expect(oldmarker!=null and marker!=null and oldmarker.transform.is_equal_approx(marker.transform),"G3 connection preserved: "+str(port.id))
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
 await snap("guard-level-1",Vector3(-6,5.63,8),6.0,Vector3(-.6,2.03,.5))
 await snap("guard-level-2",Vector3(-6,6.91,8),6.0,Vector3(-.6,3.31,.5))
 await snap("guard-level-3",Vector3(-6,8.190000000000001,8),6.0,Vector3(-.6,4.590000000000001,.5))
 await snap("guard-level-4",Vector3(-6,9.79,8),6.0,Vector3(-.6,6.19,.5))
 await snap("guard-level-5",Vector3(-6,11.39,8),6.0,Vector3(-.6,7.79,.5))
 await snap("guard-level-6",Vector3(-6,12.99,8),6.0,Vector3(-.6,9.39,.5))
 await snap("guard-level-7",Vector3(-6,14.59,8),6.0,Vector3(-.6,10.99,.5))
 await snap("guard-plan",Vector3(.01,17.59,.01),6.6,Vector3(0,10.59,0))
 await snap("iso",Vector3(-12,12,15),17.0,Vector3(0,5.3,0))
 model.hide();world.add_child(oldmodel);Factory.configure(oldmodel,"chemistry")
 for mesh in oldmodel.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_near")
 await snap("g3-comparison",Vector3(-12,12,15),17.0,Vector3(0,5.3,0))
 oldmodel.queue_free();model.show()
 await snap("reverse",Vector3(12,12,-15),17.0,Vector3(0,5.3,0))
 await snap("front",Vector3(0,9,17),16,Vector3(0,5.3,0))
 await snap("gas-pipes",Vector3(12,8,8),10.5,Vector3(1,4,0))
 await snap("preheater",Vector3(7,5,-10),5.5,Vector3(0,1.25,-2.0))
 await snap("exchanger",Vector3(5,4,10),5.8,Vector3(.6,1.2,1.4))
 await snap("windows",Vector3(5,9,12),7.0,Vector3(1,6.5,-.1))
 await snap("top",Vector3(-6,17,7),5.5,Vector3(1,10.6,-.6))
 var front:=model.find_child("ShellFront",true,false) as Node3D
 var roof:=model.find_child("Roof",true,false) as Node3D
 front.hide();roof.hide();model.find_child("CatalystDavit",true,false).hide()
 await snap("cutaway",Vector3(6,9,16),15.5,Vector3(0,5.3,0))
 await snap("beds",Vector3(-5,9,9),7.0,Vector3(1,5.7,-.6))
 await snap("quench",Vector3(-4,9,8),3.8,Vector3(1,5.8,-.6))
 front.show();roof.show();model.find_child("CatalystDavit",true,false).show()
 for level in ["medium","far"]:
  for mesh in model.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+level)
  await snap("lod-"+level,Vector3(-12,12,15),17.0,Vector3(0,5.3,0))
 for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).ends_with("_near")
 camera.position=Vector3(-12,12,15);camera.size=17;camera.look_at(Vector3(0,5.3,0))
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
 print("CONTACTOR_G4_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
