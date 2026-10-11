extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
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
func load_part(path:String)->Node3D:
 var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(path,state)==OK,"GLB imports")
 var result:=doc.generate_scene(state);Factory.configure(result,"chemistry");return result
func check_envelope(model:Node3D,height:float)->void:
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  var t:Transform3D=Assembly.relative_transform(mesh,model);var inside:=true
  for vertex in mesh.mesh.get_faces():
   var p:Vector3=t*vertex
   if p.x< -6.002 or p.x>6.002 or p.z< -6.002 or p.z>6.002 or p.y< -.002 or p.y>height+.002:inside=false;break
  expect(inside,"All vertices within declared floor/height: "+str(mesh.name))
func same_chassis(a:Node3D,b:Node3D,receiver:bool=true)->void:
 var groups=["Foundation","PermanentBase","Frame","SlotSupports","Intermediary","Access","Services","TopClosure"]
 if receiver:groups.append("Receiver")
 for group in groups:
  var ga:=a.find_child(group,true,false);var gb:=b.find_child(group,true,false)
  expect(ga!=null and gb!=null,"Shared chassis group "+group)
  for lod in ["near","medium","far"]:
   var ma:=ga.find_child(group+"_"+lod,true,false) as MeshInstance3D
   var mb:=gb.find_child(group+"_"+lod,true,false) as MeshInstance3D
   expect(ma!=null and mb!=null,"Chassis LOD "+group+" / "+lod)
   if ma and mb:expect(ma.mesh.get_faces()==mb.mesh.get_faces() and ma.transform==mb.transform,"Identical geometry "+group+" / "+lod)
func set_lod(model:Node3D,lod:String)->void:
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+lod)
func run()->void:
 var args:=OS.get_cmdline_user_args();out=args[1];DirAccess.make_dir_recursive_absolute(out)
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/process-column-g1/scoped-contract.json"))
 var part_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/process-column-g1/section-contract.json"))
 vp=SubViewport.new();vp.size=Vector2i(1400,1200);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world)
 var filled:=load_part(args[0]+"/process_column_g1_filled.glb");var empty:=load_part(args[0]+"/process_column_g1_empty.glb");world.add_child(filled);world.add_child(empty);empty.hide()
 set_lod(filled,"near");set_lod(empty,"near")
 check_envelope(filled,13.75);check_envelope(empty,10);same_chassis(filled,empty)
 expect(filled.find_child("Module1",true,false)!=null and filled.find_child("Module2",true,false)!=null,"Filled has two modules")
 expect(empty.find_child("Module1",true,false)==null and empty.find_child("Module2",true,false)==null,"Empty has no module geometry")
 expect(filled.find_child("DomeCap",true,false)!=null,"Filled has removable chassis dome")
 expect(empty.find_child("DomeCap",true,false)==null,"Empty stays open without dome")
 var previous:=load_part(args[2]+"/process_column_g1_empty.glb");world.add_child(previous);previous.hide();same_chassis(empty,previous);previous.queue_free()
 expect(Contract.ports(spec).is_empty(),"No fabricated operating port declarations")
 for turn in range(4):
  empty.rotation.y=-turn*PI/2
  for entry in spec.sockets:
   var marker:=empty.find_child("Socket_"+str(entry.id),true,false) as Node3D
   expect(marker!=null,"Socket "+str(entry.id))
   if marker:expect(Assembly.relative_transform(marker,empty).is_equal_approx(Contract.transform(entry)),"Stable local socket in rotation "+str(turn))
 empty.rotation.y=0
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane;floor.position.y=-.005
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 await snap("filled-iso",Vector3(-17,16,20),21,Vector3(0,6.0,0))
 await snap("filled-reverse",Vector3(17,16,-20),21,Vector3(0,6.0,0))
 await snap("stairs",Vector3(-12,14,-20),20,Vector3(0,4.7,-2))
 await snap("intermediary",Vector3(12,8,14),11,Vector3(0,5.5,0))
 await snap("dome-detail",Vector3(-13,17,15),11,Vector3(0,11.5,0))
 await snap("receiver-detail",Vector3(13,6,10),6,Vector3(5.1,1.8,1.8))
 await snap("pipe-route",Vector3(19,13,9),19,Vector3(3,6.8,1.2))
 await snap("filled-top",Vector3(.001,30,0),15,Vector3.ZERO)
 for lod in ["medium","far"]:
  set_lod(filled,lod);await snap("lod-"+lod,Vector3(-17,16,20),21 if lod=="medium" else 24,Vector3(0,6.0,0))
 set_lod(filled,"near")
 camera.position=Vector3(-17,16,20);camera.size=21;camera.look_at(Vector3(0,6.0,0))
 var samples:Array[float]=[];var last:=Time.get_ticks_usec()
 for i in range(60):
  await process_frame
  var now:=Time.get_ticks_usec();samples.append((now-last)/1000.0);last=now
 samples.sort();RenderingServer.force_draw(false)
 var visible:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 filled.hide()
 for i in range(10):await process_frame
 RenderingServer.force_draw(false)
 var hidden:=vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 empty.show()
 await snap("empty-iso",Vector3(-17,16,20),21,Vector3(0,6.0,0))
 await snap("empty-reverse",Vector3(17,16,-20),21,Vector3(0,6.0,0))
 await snap("empty-top",Vector3(.001,30,0),15,Vector3.ZERO)
 # Mount real exported generic 8m sections; explicitly reject the older 2.4m v1 interface.
 var first:=load_part(args[0]+"/process_column_section_v2.glb");var second:=load_part(args[0]+"/process_column_section_v2.glb")
 world.add_child(first);world.add_child(second)
 var old:Dictionary=part_spec.duplicate(true);old.mount.interface="column/process-section-v1"
 expect(not Assembly.validate(empty,spec,first,old,"stage_1").is_empty(),"Old v1 interface is rejected, never auto-scaled")
 expect(Assembly.validate(empty,spec,first,part_spec,"stage_1").is_empty(),"All section LODs fit first slot")
 expect(Assembly.mount(empty,spec,first,part_spec,"stage_1").is_empty(),"Actual first section mount")
 expect(not Assembly.validate(empty,spec,second,part_spec,"stage_1").is_empty(),"Occupied first slot rejected")
 expect(Assembly.mount(empty,spec,second,part_spec,"stage_2").is_empty(),"Actual second section mount")
 expect(first.global_position.is_equal_approx(Vector3(0,1,0)),"First module bottom is 1m")
 expect(second.global_position.is_equal_approx(Vector3(0,6,0)),"Second module bottom is 6m")
 expect(is_equal_approx(second.global_position.y-first.global_position.y-4,1),"Four metre modules leave one metre intermediary")
 for turn in range(4):
  empty.rotation.y=-turn*PI/2
  expect(Assembly.relative_transform(first,empty).origin.is_equal_approx(Vector3(0,1,0)),"First module datum stable "+str(turn))
  expect(Assembly.relative_transform(second,empty).origin.is_equal_approx(Vector3(0,6,0)),"Second module datum stable "+str(turn))
 empty.rotation.y=0;empty.find_child("EmptyBlanks",true,false).hide();set_lod(first,"near");set_lod(second,"near")
 var dome:=filled.find_child("DomeCap",true,false).duplicate();empty.add_child(dome)
 await snap("assembled-iso",Vector3(-17,16,20),21,Vector3(0,6.0,0))
 empty.hide()
 var bypass_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/process-column-g1/bypass-contract.json"))
 for variant in ["bottom_only","top_only"]:
  var single:=load_part(args[0]+"/process_column_g1_"+variant+".glb");world.add_child(single);set_lod(single,"near")
  check_envelope(single,13.75);same_chassis(single,filled)
  var lower:bool=variant=="bottom_only"
  expect(single.find_child("Module1" if lower else "Module2",true,false)!=null,"One active module in "+variant)
  expect(single.find_child("Module2" if lower else "Module1",true,false)==null,"Unused module removed in "+variant)
  expect(single.find_child("BypassUpper" if lower else "BypassLower",true,false)!=null,"Correct empty slot bypassed in "+variant)
  expect(single.find_child("BypassLower" if lower else "BypassUpper",true,false)==null,"Occupied slot has no bypass in "+variant)
  expect(single.find_child("DomeCap",true,false)!=null,"Dome and receiver piping retained in "+variant)
  await snap(variant+"-iso",Vector3(-17,16,20),21,Vector3(0,6,0))
  await snap(variant+"-reverse",Vector3(17,16,-20),21,Vector3(0,6,0))
  await snap(variant+"-bypass",Vector3(-10,7 if lower else 4,12),10,Vector3(0,8 if lower else 3,0))
  set_lod(single,"far");await snap(variant+"-far",Vector3(-17,16,20),24,Vector3(0,6,0));single.hide()
  # Real independent GLBs mounted into the approved empty chassis, not simply toggled mesh groups.
  var fixture:=load_part(args[0]+"/process_column_g1_empty.glb");world.add_child(fixture)
  var active:=load_part(args[0]+"/process_column_section_v2.glb");var bypass:=load_part(args[0]+"/process_column_bypass_v2.glb");world.add_child(active);world.add_child(bypass)
  expect(Assembly.mount(fixture,spec,active,part_spec,"stage_1" if lower else "stage_2").is_empty(),"Real active module mounts in "+variant)
  expect(Assembly.mount(fixture,spec,bypass,bypass_spec,"stage_2" if lower else "stage_1").is_empty(),"Real reusable bypass mounts in "+variant)
  expect(active.global_position.is_equal_approx(Vector3(0,1 if lower else 6,0)),"Active datum in "+variant)
  expect(bypass.global_position.is_equal_approx(Vector3(0,6 if lower else 1,0)),"Bypass datum in "+variant)
  fixture.find_child("EmptyBlanks",true,false).hide();fixture.add_child(filled.find_child("DomeCap",true,false).duplicate());set_lod(fixture,"near")
  await snap(variant+"-assembled",Vector3(-17,16,20),21,Vector3(0,6,0));fixture.hide()
 var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":{"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Compatibility scene with vsync, not isolated GPU timing"}},"\t"));f.close()
 print("PROCESS_COLUMN_G1_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
