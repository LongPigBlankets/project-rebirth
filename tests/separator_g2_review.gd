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
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/separator-g2/scoped-contract.json"))
 var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(args[0],state)==OK,"GLB imports");var model:=doc.generate_scene(state);Factory.configure(model,"metallurgy")
 vp=SubViewport.new();vp.size=Vector2i(1300,1100);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 world=Node3D.new();vp.add_child(world);world.add_child(model)
 for group in ["Body","AirChamber","Screens","FeedDistributor","FeedElevator","RefuseElevator","FloatGates","AirValve","Water"]:expect(model.find_child(group,true,false)!=null,"Named group "+group)
 var ports:Array=Contract.ports(spec);expect(ports.size()==5,"Five individually identified endpoints")
 var previous:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/separator-g1/scoped-contract.json"))
 var prior_ports:Array=Contract.ports(previous)
 expect(spec.footprint==previous.footprint,"Upgrade preserves footprint")
 for port in ports:
  var matched:=false
  for pp in prior_ports:
   if port.id==pp.id:
    matched=true;expect(Contract.position(port,spec.footprint).is_equal_approx(Contract.position(pp,previous.footprint)),"Upgrade preserves "+str(port.id))
  expect(matched,"Prior endpoint identity "+str(port.id))
 var bank:Array=[]
 for turn in range(4):
  model.rotation.y=-turn*PI/2
  for port in ports:
   var marker:=model.find_child("Port_"+str(port.id),true,false) as Node3D
   expect(marker!=null,"Marker "+str(port.id))
   if marker:expect(marker.global_position.is_equal_approx(Contract.rotate_position(Contract.position(port,spec.footprint),turn)),"Rotated marker "+str(port.id))
 model.rotation.y=0
 for port in ports:
  if port.get("area_id","")=="product_area":bank.append(Contract.position(port,spec.footprint))
 expect(bank.size()==2 and is_equal_approx(bank[0].distance_to(bank[1]),.9),"Separate chute mouths spaced .9m")
 expect(is_equal_approx(bank[0].y,.8) and is_equal_approx(bank[1].y,.8),"Bank lower row .8m")
 var env:=WorldEnvironment.new();env.environment=Environment.new();world.add_child(env)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;world.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(env.environment,sun);lighting.update(12,1)
 var floor:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(200,200);floor.mesh=plane
 var mat:=StandardMaterial3D.new();mat.albedo_color=Color(.32,.39,.34);mat.roughness=1;floor.material_override=mat;world.add_child(floor)
 camera=Camera3D.new();world.add_child(camera);camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true
 await snap("iso",Vector3(-13,9,16),13.2,Vector3(0,3.0,0))
 await snap("reverse",Vector3(13,9,-16),13.2,Vector3(0,3.0,0))
 await snap("east",Vector3(14,6,8),11.5,Vector3(0,2.6,0))
 await snap("jigs",Vector3(-6,7,6),7.6,Vector3(.1,2.7,0))
 await snap("products",Vector3(10,5,5),6.6,Vector3(2.7,2.5,0))
 await snap("feed",Vector3(-7,7,-8),8.1,Vector3(-1.2,3.6,-1.8))
 await snap("settler",Vector3(-10,5,5),5.6,Vector3(-2.8,1.4,1))
 var water:=model.find_child("Water",true,false) as Node3D;var vessels:=model.find_child("Body",true,false) as Node3D;var hopper:=model.find_child("FeedDistributor",true,false) as Node3D
 water.hide();vessels.hide();hopper.hide()
 await snap("cutaway",Vector3(10,8,10),9.5,Vector3(.2,2,0))
 await snap("basket-detail",Vector3(-4,6,5),4.4,Vector3(.55,2.9,.91))
 water.show();vessels.show();hopper.show()
 for level in ["medium","far"]:
  for mesh in model.find_children("*","MeshInstance3D",true,false):
   mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+level)
  await snap("lod-"+level,Vector3(-13,9,16),14 if level=="medium" else 19,Vector3(0,2.2,0))
 for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=true
 Factory.configure(model,"metallurgy")
 camera.position=Vector3(-13,9,16);camera.size=13.2;camera.look_at(Vector3(0,3,0))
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
 var pd:=GLTFDocument.new();var ps:=GLTFState.new()
 expect(pd.append_from_file(args[2],ps)==OK,"Approved-shape G1 imports for comparison")
 var previous_model:=pd.generate_scene(ps);world.add_child(previous_model);Factory.configure(previous_model,"metallurgy")
 await snap("g1-comparison",Vector3(-13,9,16),13.2,Vector3(0,3,0))
 previous_model.queue_free()
 var f:=FileAccess.open(out+"/review-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"passed":failures.is_empty(),"checks":checks,"failures":failures,"runtime":{"visible_draw_call_delta":visible-hidden,"scene_frame_p50_ms":samples[30],"scene_frame_p95_ms":samples[57],"scope":"Compatibility scene including scene/vsync; not isolated GPU cost"}},"\t"));f.close()
 print("SEPARATOR_G2_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(1 if not failures.is_empty() else 0)
