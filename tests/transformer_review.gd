extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
var checks:=0
var failures:Array[String]=[]
var vp:SubViewport
var stage:Node3D
var camera:Camera3D
var folder:String
var results:Dictionary={}
var ruined:=false
func _init()->void:run.call_deferred()
func expect(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func capture(name:String)->void:
 for i in 16:await process_frame
 RenderingServer.force_draw()
 expect(vp.get_texture().get_image().save_png(folder+"/"+name+".png")==OK,"capture "+name)
func run()->void:
 var args:=OS.get_cmdline_user_args();var source:=args[0];folder=args[1];DirAccess.make_dir_recursive_absolute(folder)
 ruined=args.size()>2 and args[2]=="ruined"
 var spec:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/transformers/scoped-contract.json"))
 vp=SubViewport.new();vp.size=Vector2i(1200,1050);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 stage=Node3D.new();vp.add_child(stage)
 var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
 var ground:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(100,100);ground.mesh=plane;ground.position.y=-.005
 var gm:=StandardMaterial3D.new();gm.albedo_color=Color(.32,.39,.34);gm.roughness=1;ground.material_override=gm;stage.add_child(ground)
 camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
 for grade in [1,2]:
  var suffix:="_ruined" if ruined else ""
  var doc:=GLTFDocument.new();var state:=GLTFState.new();expect(doc.append_from_file(source+"/transformer_g%d%s.glb"%[grade,suffix],state)==OK,"GLB import G%d"%grade)
  var model:=doc.generate_scene(state);stage.add_child(model);Factory.configure(model,"power")
  var row:Dictionary={}
  if ruined:expect(model.find_children("Port_*","Node3D",true,false).is_empty(),"Ruin has no working terminal markers")
  for turn in range(0 if ruined else 4):
   model.rotation.y=-turn*PI/2
   for entry in spec.interfaces:
    var port:=model.find_child("Port_"+str(entry.id),true,false) as Node3D
    expect(port!=null,"connection marker "+str(entry.id))
    if port:
     var p:Vector3=Vector3(entry.position_m[0],entry.position_m[1],entry.position_m[2]).rotated(Vector3.UP,-turn*PI/2)
     expect(port.global_position.distance_to(p)<.001,"rotated connection G%d"%grade)
  model.rotation.y=0
  var prior:=9999999
  for lod in ["near","medium","far"]:
   var triangles:=0;var surfaces:=0;var visible:=0
   for mesh in model.find_children("*","MeshInstance3D",true,false):
    mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+lod)
    if not mesh.visible:continue
    visible+=1;surfaces+=mesh.mesh.get_surface_count()
    var inside:=true
    for vertex in mesh.mesh.get_faces():
     var q:Vector3=mesh.transform*vertex
     if abs(q.x)>4.002 or abs(q.z)>4.002 or q.y<-.002 or q.y>float(spec.grades[grade-1].height_limit_m):inside=false;break
    expect(inside,"G%d %s 8x8 envelope"%[grade,lod])
    for s in mesh.mesh.get_surface_count():
     var arrays:Array=mesh.mesh.surface_get_arrays(s)
     triangles+=int(arrays[Mesh.ARRAY_INDEX].size()/3)
     expect(arrays[Mesh.ARRAY_TEX_UV]!=null,"UVs")
     var m:Material=mesh.get_active_material(s)
     expect(m is StandardMaterial3D,"PBR surface")
     if m is StandardMaterial3D:expect(m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"opaque surfaces")
   expect(visible==1,"one visible LOD")
   expect(triangles<prior,"LOD simplification");prior=triangles
   expect(triangles<=int(spec.budget[lod]) and surfaces<=int(spec.budget.surfaces),"runtime budget")
   camera.position=Vector3(-12,11.2,15);camera.size=13.5;camera.look_at(Vector3(0,3.6,0))
   await capture("g%d-%s"%[grade,lod])
   row[lod]={"triangles":triangles,"surfaces":surfaces,"scene_draw_calls":vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)}
  for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).ends_with("_near")
  camera.position=Vector3(12,11.2,-15);camera.look_at(Vector3(0,3.6,0));await capture("g%d-reverse"%grade)
  camera.position=Vector3(-9,5,10);camera.size=7;camera.look_at(Vector3(0,1.9,1));await capture("g%d-service"%grade)
  camera.position=Vector3(.01,18,.01);camera.size=9;camera.look_at(Vector3.ZERO);await capture("g%d-plan"%grade)
  results[str(grade)]=row;model.free()
 var f:=FileAccess.open(folder+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"grades":results,"godot_version":Engine.get_version_info(),"variant":"ruined" if ruined else "intact","scope":"Godot Compatibility preview costs including ground; not installed gameplay"},"  "));f.close()
 print("TRANSFORMER_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(0 if failures.is_empty() else 1)
