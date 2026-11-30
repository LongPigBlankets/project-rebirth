extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
var checks:=0
var failures:Array[String]=[]
var vp:SubViewport
var camera:Camera3D
var folder:String
func expect(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func capture(name:String)->void:
 for i in 12:await process_frame
 RenderingServer.force_draw()
 expect(vp.get_texture().get_image().save_png(folder+"/"+name+".png")==OK,"Capture "+name)
func _init()->void:run.call_deferred()
func run()->void:
 var args:=OS.get_cmdline_user_args();var source:=args[0];folder=args[1];DirAccess.make_dir_recursive_absolute(folder)
 var manifest:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(source+"/manifest.json"));var spec:Dictionary=manifest.contract
 vp=SubViewport.new();vp.size=Vector2i(1200,1200);vp.own_world_3d=true;vp.msaa_3d=Viewport.MSAA_4X;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 var stage:=Node3D.new();vp.add_child(stage)
 var world:=WorldEnvironment.new();world.environment=Environment.new();stage.add_child(world)
 var sun:=DirectionalLight3D.new();sun.shadow_enabled=true;stage.add_child(sun)
 var lighting=preload("res://scripts/lighting_controller.gd").new();lighting.configure(world.environment,sun);lighting.update(12,1)
 var ground:=MeshInstance3D.new();var plane:=PlaneMesh.new();plane.size=Vector2(350,350);ground.mesh=plane;ground.position.y=-.008
 var gm:=StandardMaterial3D.new();gm.albedo_color=Color(.32,.39,.34);gm.roughness=1;ground.material_override=gm;stage.add_child(ground)
 camera=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.current=true;stage.add_child(camera)
 var results:Dictionary={};var models:Array[Node3D]=[]
 for grade in [1,2,3,4]:
  var document:=GLTFDocument.new();var state:=GLTFState.new();expect(document.append_from_file(source+"/pylon_g%d.glb"%grade,state)==OK,"Import pylon")
  var model:=document.generate_scene(state);stage.add_child(model);Factory.configure(model,"power");models.append(model)
  var g:Dictionary=spec.grades[grade-1];var row:Dictionary={};var envelope:Vector3=Vector3(g.visual_envelope_m[0],g.visual_envelope_m[1],g.visual_envelope_m[2])
  for turn in range(4):
   model.rotation.y=-turn*PI/2
   for anchor in manifest.grades[str(grade)].anchors:
    var node:=model.find_child(str(anchor.id),true,false) as Node3D
    expect(node!=null,"Wire attachment "+str(anchor.id))
    if node:
     var p:=Vector3(anchor.position_m[0],anchor.position_m[1],anchor.position_m[2]).rotated(Vector3.UP,-turn*PI/2)
     expect(node.global_position.distance_to(p)<.002,"Rotated attachment")
  model.rotation.y=0
  var previous:=9999999
  for lod in ["near","medium","far"]:
   var triangles:=0;var surfaces:=0;var visible:=0
   for mesh in model.find_children("*","MeshInstance3D",true,false):
    mesh.visibility_range_begin=0;mesh.visibility_range_end=0;mesh.visible=str(mesh.name).ends_with("_"+lod)
    if not mesh.visible:continue
    visible+=1;surfaces+=mesh.mesh.get_surface_count();var inside:=true
    for v in mesh.mesh.get_faces():
     var p:Vector3=mesh.transform*v
     if abs(p.x)>envelope.x/2+.002 or abs(p.z)>envelope.z/2+.002 or p.y<-.002 or p.y>envelope.y+.002:inside=false;break
    expect(inside,"Pylon envelope G%d %s"%[grade,lod])
    for s in mesh.mesh.get_surface_count():
     var arrays:Array=mesh.mesh.surface_get_arrays(s);triangles+=int(arrays[Mesh.ARRAY_INDEX].size()/3)
     expect(arrays[Mesh.ARRAY_TEX_UV]!=null,"UV surface")
     var m:Material=mesh.get_active_material(s);expect(m is StandardMaterial3D,"PBR material")
     if m is StandardMaterial3D:expect(m.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
   expect(visible==1,"One visible LOD");expect(triangles<previous,"Decreasing LOD cost");previous=triangles
   expect(triangles<=int(spec.budget[lod]) and surfaces<=int(spec.budget.surfaces),"Budget")
   var target:=Vector3(0,envelope.y*.48,0);camera.position=target+Vector3(-1,.65,1.25).normalized()*envelope.y*2;camera.size=envelope.y*1.28;camera.look_at(target)
   await capture("g%d-%s"%[grade,lod]);row[lod]={"triangles":triangles,"surfaces":surfaces,"scene_draw_calls":vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)}
  for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).ends_with("_near")
  var target:=Vector3(0,envelope.y*.48,0);camera.position=target+Vector3(1,.5,-1.25).normalized()*envelope.y*2;camera.look_at(target);await capture("g%d-reverse"%grade)
  camera.position=target+Vector3(0,0,envelope.y*2);camera.look_at(target);await capture("g%d-front"%grade)
  results[str(grade)]=row;model.visible=false
 # All four in a common-scale front row, plus an isometric row for comparison.
 var positions:=[-26.0,-17.0,-1.0,23.0]
 for i in range(models.size()):models[i].visible=true;models[i].position.x=positions[i]
 vp.size=Vector2i(2200,1200);camera.size=43;camera.position=Vector3(0,20,110);camera.look_at(Vector3(0,20,0));await capture("ladder-scale")
 camera.size=47;camera.position=Vector3(-18,43,110);camera.look_at(Vector3(0,18,0));await capture("ladder-isometric")
 var f:=FileAccess.open(folder+"/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"grades":results,"godot_version":Engine.get_version_info(),"scope":"Staged straight-line supports; renderer scene costs include ground. No installed routing or electricity simulation."},"  "));f.close()
 print("PYLON_REVIEW: %d checks, %d failures"%[checks,failures.size()]);quit(0 if failures.is_empty() else 1)
