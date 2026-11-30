extends SceneTree
## Actual installed world-view routes, in a disposable unsaved map.
var app
var w:WorldState
var failures:Array[String]=[]
var captures:Array=[]
const OUT="res://docs/asset-workflow/installations/water-pumps-2026-11-09/captures"
func _init()->void:run.call_deferred()
func capture(label:String,target:Vector3,distance:float,yaw:float,tilt:float)->void:
 app.camera_target=target;app.distance=distance;app.yaw=yaw;app.tilt=tilt;app._update_camera()
 for i in range(16):await process_frame
 RenderingServer.force_draw(false)
 var path=OUT+"/"+label+".png"
 if root.get_texture().get_image().save_png(path)!=OK:failures.append("Save "+path)
 captures.append(path)
func run()->void:
 DirAccess.make_dir_recursive_absolute(OUT)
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
 var ids=["pump","pump_g2","pump_g3"]
 var centers=Vector3.ZERO
 for i in range(ids.size()):
  var tile=Vector2i(38+i*8,32)
  var b:BuildingData=w.place_building(ids[i],tile,0,true)
  if b==null:failures.append("Placement "+ids[i]+": "+w.placement_error(ids[i],tile,0,-1,true));continue
  centers+=b.world_position()
 w.industry.rebuild(w);app.simulation.publish();app._sync_snapshot();app.view.refresh_buildings();app.view.update_lighting(1)
 app.ui.hide();app.view.selection.hide()
 for dictionary in [app.view.resource_nodes,app.view.ground_good_nodes,app.view.people_nodes]:
  for node in dictionary.values():node.hide()
 if w.buildings.size()!=3:failures.append("Expected all three pumps")
 for b in w.buildings:
  var node:Node3D=app.view.building_nodes.get(b.id)
  if node==null or node.find_children("*","MeshInstance3D",true,false).is_empty():failures.append("Missing installed visual "+b.kind);continue
  if b.kind=="pump" and node.find_children("DetailedWaterPump","",true,false).size()!=1:failures.append("G1 must have exactly one approved pump model")
  await capture(b.kind+"-front",b.world_position()+Vector3(0,5.2,0),25,.6,.42)
  await capture(b.kind+"-reverse",b.world_position()+Vector3(0,5.2,0),25,3.75,.42)
 await capture("lineup",centers/3+Vector3(0,4,0),66,.4,.7)
 var file=FileAccess.open(OUT+"/capture-report.json",FileAccess.WRITE);file.store_string(JSON.stringify({"failures":failures,"captures":captures,"assets":ids,"source":"actual installed world-view routes"},"  "));file.close()
 print("WATER_PUMPS_INSTALL_CAPTURE: %d captures, %d failures"%[captures.size(),failures.size()]);quit(1 if failures.size() else 0)
