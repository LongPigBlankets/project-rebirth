extends SceneTree
## Disposable map fixture; never opens or writes a user save.
var app
var w:WorldState
var failures:Array[String]=[]
var captures:Array=[]
var out:="res://docs/asset-workflow/installations/2026-11-owner-approved/captures"
func _init()->void:run.call_deferred()
func run()->void:
 DirAccess.make_dir_recursive_absolute(out)
 app=load("res://scenes/main.tscn").instantiate();root.add_child(app)
 app.speed=0;app.set_process(false);app.set_physics_process(false)
 root.content_scale_size=Vector2i(1800,1100);root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
 w=app.simulation._world;w.needs_enabled=false;w.research.cheat_unlock_all=true;w.elapsed=9*3600
 w.settlers.clear();w.resources.clear();w.buildings.clear();w.ground_goods.clear();w.frontier.carts.clear();w.terrain_heights.clear()
 for y in range(20,65):
  for x in range(30,80):w.water_tiles.erase(Vector2i(x,y))
 w.rebuild_navigation()
 app.camera_controller.input_blocked=true;app.camera_controller.height_sampler=Callable()
 app.shadow_settings.lighting_look="balanced";app.shadow_settings.apply_to(app.view,30)
 var groups:={
  "manufacturing":["assembly_g1","assembly_g2","assembly_g3","assembly_g4","drawing_extrusion","drawing_extrusion_g2","drawing_extrusion_g3","machine_works"],
  "thermal-and-dam":["furnace","process_heat_recovery","process_heat_recovery_g2","dam_4x2"],
  "legacy-buildings":["boiler","coking_furnace","heat_source","campfire","kiln","oven","pump","storage","tent"],
  "digsite":["digsite"]}
 for label in groups:
  w.buildings.clear();w.industry.dirty=true;w.rebuild_navigation()
  var ids:Array=groups[label];var centers:=Vector3.ZERO
  for i in range(ids.size()):
   var tile:=Vector2i(36+(i%4)*9,28+(i/4)*9)
   if ids[i]=="digsite":tile=Vector2i(67,50)
   var b:BuildingData=w.place_building(ids[i],tile,0,true)
   if b==null:failures.append("Placement "+ids[i]+": "+w.placement_error(ids[i],tile,0,-1,true));continue
   centers+=b.world_position()
  if w.buildings.size()!=ids.size():continue
  w.industry.rebuild(w);app.simulation.publish();app._sync_snapshot();app.view.refresh_buildings();app.view.update_lighting(1)
  app.ui.hide();app.view.selection.hide()
  for dictionary in [app.view.resource_nodes,app.view.ground_good_nodes,app.view.people_nodes]:
   for node in dictionary.values():node.hide()
  for b in w.buildings:
   var node:Node3D=app.view.building_nodes.get(b.id)
   if node==null:failures.append("Missing world visual "+b.kind);continue
   if node.find_children("*","MeshInstance3D",true,false).is_empty():failures.append("Empty visual "+b.kind)
  app.camera_target=centers/ids.size()+Vector3(0,1.5,0);app.distance=72 if ids.size()>4 else (20 if ids.size()==1 else 62);app.yaw=.5;app.tilt=.9;app._update_camera()
  for i in range(18):await process_frame
  RenderingServer.force_draw(false)
  var path:=out+"/"+str(label)+".png"
  if root.get_texture().get_image().save_png(path)!=OK:failures.append("Save "+path)
  captures.append({"image":path,"assets":ids,"placed":w.buildings.size()})
 var file:=FileAccess.open(out+"/capture-report.json",FileAccess.WRITE);file.store_string(JSON.stringify({"failures":failures,"captures":captures},"  "));file.close()
 print("APPROVED_INSTALL_CAPTURE: %d groups, %d failures"%[captures.size(),failures.size()]);quit(1 if failures.size() else 0)
