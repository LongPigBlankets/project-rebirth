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
func fixture_ring(y:float)->MeshInstance3D:
 var node:=MeshInstance3D.new();var mesh:=TorusMesh.new();mesh.inner_radius=1.18;mesh.outer_radius=1.30;mesh.rings=64;mesh.ring_segments=12;node.mesh=mesh;node.position.y=y
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.18,.21,.22);mat.metallic=.7;mat.roughness=.5;node.material_override=mat;return node
func run()->void:
 var args:=OS.get_cmdline_user_args();out=args[1];DirAccess.make_dir_recursive_absolute(out)
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/fractionating-tray-g4/scoped-contract.json"))
 var model:=load_part(args[0]);vp=SubViewport.new();vp.size=Vector2i(1300,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world);world.add_child(model)
 for group in ["ShellFront","ShellBack","SpiralBraces","Flanges","Packing","Collector","SupportGrid","HoldDown","Distributor","SightWindow","InstrumentsFront","ManwayCover","ManwayDavit"]:expect(model.find_child(group,true,false)!=null,"Named group "+group)
 var saw_glass:=false;var saw_led:=false
 for mesh in model.find_children("*","MeshInstance3D",true,false):
  if not str(mesh.name).ends_with("_near"):continue
  for i in range(mesh.mesh.get_surface_count()):
   var m:=mesh.get_active_material(i) as StandardMaterial3D
   if m.resource_name=="Workshop_Glass":saw_glass=m.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED and m.albedo_color.a<.5
   if m.resource_name=="Workshop_LedTeal":saw_led=m.emission_enabled and m.emission_energy_multiplier>0
 expect(saw_glass,"Inspection glass retains token transparency")
 expect(saw_led,"Inspection LED retains token emission")
 expect(Contract.ports(spec).is_empty(),"Mounted section has no ground-edge ports")
 for turn in range(4):
  model.rotation.y=-turn*PI/2
  for entry in [{"name":"Mount","p":Vector3.ZERO},{"name":"SectionTop","p":Vector3(0,2.6,0)},{"name":"SideDraw","p":Vector3(1.55,.3,0)}]:
   var marker:=model.find_child(entry.name,true,false) as Node3D
   expect(marker!=null,"Marker "+str(entry.name))
   if marker:expect(marker.global_position.is_equal_approx(Contract.rotate_position(entry.p,turn)),"Rotated "+str(entry.name))
 model.rotation.y=0
 # Use the real mount API with a fixture socket, including wrong-interface and occupied cases.
 var host:=Node3D.new();world.add_child(host)
 var socket:=Node3D.new();socket.name="Socket_stage";socket.position=Vector3(0,.12,0);host.add_child(socket)
 var hs:Dictionary={"sockets":[{"id":"stage","interface":spec.mount.interface,"position":[0,.12,0],"rotation_deg":[0,0,0],"clearance":spec.section.clearance}]}
 expect(Assembly.validate(host,hs,model,spec,"stage").is_empty(),"Every LOD fits the declared column socket")
 var bad:Dictionary=spec.duplicate(true);bad.mount.interface="wrong-interface"
 expect(not Assembly.validate(host,hs,model,bad,"stage").is_empty(),"Mismatched interface rejected")
 expect(Assembly.mount(host,hs,model,spec,"stage").is_empty(),"Actual mount API attaches section")
 expect(model.global_position.is_equal_approx(Vector3(0,.12,0)),"Mounted flange datum")
 expect(not Assembly.validate(host,hs,model,spec,"stage").is_empty(),"Occupied socket rejected")
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 await snap("iso",Vector3(-6,4.4,7),4.9,Vector3(0,1.4,0))
 await snap("reverse",Vector3(6,4.4,-7),4.9,Vector3(0,1.4,0))
 await snap("manway",Vector3(-5,3,-5),3.9,Vector3(-.25,1.4,-.25))
 var front:=model.find_child("ShellFront",true,false) as Node3D
 var instruments:=model.find_child("InstrumentsFront",true,false) as Node3D
 front.hide();instruments.hide()
 var spirals:=model.find_child("SpiralBraces",true,false) as Node3D;spirals.hide()
 var sight:=model.find_child("SightWindow",true,false) as Node3D;sight.hide()
 await snap("cutaway",Vector3(-6,4.4,7),4.9,Vector3(0,1.4,0))
 await snap("packing-detail",Vector3(-3,3.4,4),2.6,Vector3(0,1.35,0))
 var packing:=model.find_child("Packing",true,false) as Node3D
 var distributor:=model.find_child("Distributor",true,false) as Node3D
 var hold:=model.find_child("HoldDown",true,false) as Node3D
 var support:=model.find_child("SupportGrid",true,false) as Node3D
 packing.hide();hold.hide()
 await snap("distributor",Vector3(-3,5.4,4),3.3,Vector3(0,2.26,0))
 distributor.hide();support.hide()
 await snap("collector",Vector3(-3,4.5,4),3.2,Vector3(0,.4,0))
 packing.show();hold.show();distributor.show();support.show()
 front.show();instruments.show();sight.show();spirals.show()
 await snap("instrument-detail",Vector3(-4,3.6,5),2.9,Vector3(-.3,1.95,.3))
 var cover:=model.find_child("ManwayCover",true,false) as Node3D
 cover.hide()
 await snap("manway-open",Vector3(-4,3.1,-4),3.3,Vector3(-.5,1.5,-.5))
 cover.show()
 await snap("top",Vector3(0.001,6,0),3.7,Vector3.ZERO)
 for level in ["medium","far"]:
  for mesh in model.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+level)
  await snap("lod-"+level,Vector3(-6,4.4,7),4.9 if level=="medium" else 7.0,Vector3(0,1.4,0))
 for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=true
 Factory.configure(model,"chemistry")
 camera.position=Vector3(-6,4.4,7);camera.size=4.9;camera.look_at(Vector3(0,1.4,0))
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
 model.show()
 # A two-section mechanical fit fixture, explicitly not the finished column chassis.
 var g3_spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/fractionating-tray-g3/scoped-contract.json"))
 for key in ["mount","ports"]:expect(spec[key]==g3_spec[key],"Preserved G3 "+key)
 for key in ["height_m","flange_outer_diameter_m","joint_spool_m","stack_pitch_m","clearance","side_draw"]:expect(spec.section[key]==g3_spec.section[key],"Preserved G3 section "+key)
 var second:=load_part(args[2]);var high_socket:=Node3D.new();high_socket.name="Socket_upper";high_socket.position=Vector3(0,2.92,0);host.add_child(high_socket)
 hs.sockets.append({"id":"upper","interface":spec.mount.interface,"position":[0,2.92,0],"rotation_deg":[0,0,0],"clearance":spec.section.clearance})
 expect(Assembly.mount(host,hs,second,g3_spec,"upper").is_empty(),"Approved G3 mounts above G4 at 2.8m pitch")
 expect(is_equal_approx(second.global_position.y-model.global_position.y,2.8),"Spool preserves .2m joint space")
 var ring_low:=fixture_ring(2.75);var ring_high:=fixture_ring(2.86);world.add_child(ring_low);world.add_child(ring_high)
 for turn in range(4):
  host.rotation.y=-turn*PI/2
  expect(Assembly.relative_transform(second.find_child("Mount",true,false),host).origin.is_equal_approx(Vector3(0,2.92,0)),"Stack datum stable in host space")
 host.rotation.y=0
 await snap("stack-fixture",Vector3(-8,6.4,9),8,Vector3(0,2.85,0))
 second.hide();model.hide();ring_low.hide();ring_high.hide()
 var compare:=load_part(args[2]);world.add_child(compare);compare.position=Vector3(0,.12,0)
 await snap("g3-iso",Vector3(-6,4.4,7),4.9,Vector3(0,1.4,0))
 for group in ["ShellFront","InstrumentsFront","PillarsFront","HatchBodies","HatchCovers"]:compare.find_child(group,true,false).hide()
 ring_low.hide();ring_high.hide()
 await snap("g3-cutaway",Vector3(-6,4.4,7),4.9,Vector3(0,1.4,0))
 var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":{"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Compatibility scene with vsync, not isolated GPU timing"}},"\t"));f.close()
 print("FRACTIONATING_TRAY_G4_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
