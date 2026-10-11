extends SceneTree
## Cold camera starts must not make a component disappear in independent LOD hysteresis margins.
var failures:=0
var checks:=0
func _init()->void:run.call_deferred()
func run()->void:
 var vp:=SubViewport.new();vp.size=Vector2i(128,128);vp.own_world_3d=true;vp.render_target_update_mode=SubViewport.UPDATE_ALWAYS;root.add_child(vp)
 var camera:=Camera3D.new();camera.projection=Camera3D.PROJECTION_ORTHOGONAL;camera.size=14;camera.current=true;vp.add_child(camera)
 for kind in ["liquid_filter_g4","casting_mould_g3","condenser"]:
  var thresholds:Array=[40.,100.] if kind=="condenser" else [45.,110.]
  for boundary in thresholds:
   for offset in [-1.5,-.5,.5,1.5]:
    var model:Node3D=preload("res://scripts/retort_factory.gd").create(kind) if kind=="condenser" else preload("res://scripts/workshop_factory.gd").create(kind)
    vp.add_child(model)
    var chosen:MeshInstance3D
    var group:="MembraneRack" if kind=="liquid_filter_g4" else "Static"
    for mesh in model.find_children("*","MeshInstance3D",true,false):
     if chosen==null and str(mesh.name).ends_with("_near") and (str(mesh.name).begins_with(group) or kind=="condenser"):chosen=mesh
    if chosen==null:failures+=1;push_error("Missing test group "+kind);model.free();continue
    var prefix:=str(chosen.name).trim_suffix("_near")
    for mesh in model.find_children("*","MeshInstance3D",true,false):mesh.visible=str(mesh.name).begins_with(prefix+"_")
    var centre:Vector3=chosen.global_transform*chosen.get_aabb().get_center()
    camera.position=centre+Vector3(0,0,boundary+offset);camera.look_at(centre)
    for i in range(5):await process_frame
    RenderingServer.force_draw(false)
    checks+=1
    if vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)<=0:
     failures+=1;push_error("Invisible LOD at cold start: %s %.1f"%[kind,boundary+offset])
    model.queue_free();await process_frame
 print("INSTALLED_LOD_RENDER_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
