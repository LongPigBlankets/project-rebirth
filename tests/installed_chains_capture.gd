extends SceneTree
## Repeatable game-map fixture. No user save is opened or overwritten.
const M=preload("res://scripts/industrial_modules.gd")
const F=preload("res://scripts/workshop_factory.gd")
const A=preload("res://scripts/module_assembly.gd")
const R=preload("res://scripts/module_routes.gd")
var app
var w:WorldState
var checks:=0
var failures:Array[String]=[]
var captures:Array=[]
var out:="res://../review/water-system/installed-chains"
func check(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func stage()->void:
 w.buildings.clear();w.ground_goods.clear();w.industry.dirty=true;w.rebuild_navigation()
func place(kind:String,tile:Vector2i,rotation:int=0)->BuildingData:
 var b:=w.place_building(kind,tile,rotation,true)
 check(b!=null,"Place "+kind+": "+w.placement_error(kind,tile,rotation,-1,true))
 return b
func sync()->void:
 w.industry.rebuild(w);app.simulation.publish();app._sync_snapshot();app.view.refresh_buildings();app.view.update_lighting(1)
 app.ui.hide();app.view.selection.hide()
 for dictionary in [app.view.resource_nodes,app.view.ground_good_nodes,app.view.people_nodes]:
  for node in dictionary.values():node.hide()
 for node in app.view.building_nodes.values():
  for i in range(1,node.get_child_count()):
   if node.get_child(i) is Node3D:node.get_child(i).hide()
func link(a:BuildingData,ap:String,b:BuildingData,bp:String)->void:
 if a==null or b==null:return
 check(w.industry.connected(w,a,ap)==b,"Runtime link "+a.kind+"/"+ap+" -> "+b.kind)
 var am:Node3D=app.view.building_nodes[a.id].find_child("Port_"+ap,true,false)
 var bm:Node3D=app.view.building_nodes[b.id].find_child("Port_"+bp,true,false)
 check(am!=null and bm!=null,"Both connection markers exist")
 if am and bm:check(am.global_position.distance_to(bm.global_position)<.005,"Visible anchors meet: "+a.kind+" / "+b.kind)
func capture(label:String,target:Vector3,distance:float,description:String,yaw:float=2.5)->void:
 app.camera_target=target;app.distance=distance;app.yaw=yaw;app.tilt=.72;app._update_camera()
 for i in range(16):await process_frame
 RenderingServer.force_draw(false)
 var path:=out+"/"+label+".png"
 check(root.get_texture().get_image().save_png(path)==OK,"Capture "+label)
 var draws:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 var primitives:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
 app.view.buildings_root.hide()
 for i in range(5):await process_frame
 RenderingServer.force_draw(false)
 var baseline_draws:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)
 var baseline_primitives:=root.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)
 app.view.buildings_root.show()
 captures.append({"name":label,"description":description,"draw_calls":draws,"rendered_primitives":primitives,"baseline_draw_calls":baseline_draws,"baseline_primitives":baseline_primitives,"added_draw_calls":draws-baseline_draws,"added_primitives":primitives-baseline_primitives})
func run()->void:
 for arg in OS.get_cmdline_user_args():
  if arg.begins_with("--out="):out=arg.trim_prefix("--out=")
 DirAccess.make_dir_recursive_absolute(out)
 app=load("res://scenes/main.tscn").instantiate();root.add_child(app)
 app.speed=0;app.set_process(false);app.set_physics_process(false)
 root.content_scale_size=Vector2i(1600,1000);root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT
 w=app.simulation._world;w.needs_enabled=false;w.research.cheat_unlock_all=true;w.elapsed=9*3600
 var region:=Rect2i(32,22,48,36)
 for r in w.resources:
  if region.has_point(r.cell):r.quantity=0;r.exhausted=true
 for y in range(region.position.y,region.end.y):
  for x in range(region.position.x,region.end.x):w.terrain_heights.erase(Vector2i(x,y))
 app.camera_controller.input_blocked=true;app.camera_controller.height_sampler=Callable()
 app.shadow_settings.lighting_look="balanced";app.shadow_settings.apply_to(app.view,30)
 stage()
 var c:=place("process_chamber",Vector2i(40,30))
 var heat:=place("heat_source",Vector2i(37,31))
 var carbon:=place("carbon_feeder",Vector2i(41,27))
 var air:=place("rudimentary_ventilation",Vector2i(45,31))
 var casting:=place("casting_mould",Vector2i(41,35))
 var cooling:=place("cooling",Vector2i(41,38))
 if failures.size():quit(1);return
 sync();link(heat,"heat_e",c,"heat");link(carbon,"carbon",c,"carbon");link(air,"air",c,"air");link(c,"molten",casting,"molten");link(casting,"casting",cooling,"casting")
 await capture("steelworks",c.world_position()+Vector3(0,1,3),39,"Existing operating steelworks; production regression produces haulable steel.")
 stage()
 heat=place("burner_g3",Vector2i(37,31));c=place("process_chamber_g3",Vector2i(40,30));air=place("electric_injection_lance",Vector2i(45,31));carbon=place("carbon_feeder_g2",Vector2i(41,27));casting=place("casting_mould_g3",Vector2i(41,35));cooling=place("cooling_g2",Vector2i(41,38))
 if failures.size():quit(1);return
 sync();link(heat,"heat_out",c,"heat");link(air,"lance_out",c,"air");link(carbon,"carbon",c,"carbon");link(c,"molten",casting,"molten");link(casting,"casting",cooling,"casting")
 await capture("advanced-thermal",c.world_position()+Vector3(0,2,3),43,"Advanced heat, chamber, carbon, lance, casting and cooling. Docking verified; higher-grade processing recipes remain prototypes.")
 stage()
 casting=place("casting_mould_g3",Vector2i(40,30),3)
 var rolling:=place("rolling_mill_g3",Vector2i(43,30))
 var machine:=place("machine_tool_g4",Vector2i(49,30))
 if failures.size():quit(1);return
 sync();link(casting,"casting",rolling,"stock_in");link(rolling,"product_out",machine,"stock_in")
 await capture("manufacturing",rolling.world_position()+Vector3(2,1,0),40,"Casting → rolling mill → machining. Matched transport classes, heights and visible endpoints; production is not configured.",.3)
 stage()
 var retort:=place("alloy_retort",Vector2i(40,30));var condenser:=place("condenser_g3",Vector2i(44,30))
 sync();link(retort,"gas_out",condenser,"gas_in")
 await capture("retort-condenser",retort.world_position()+Vector3(4,2,0),29,"Retort → condenser gas connection at 0.45m. Coolant/electric services still require routing.",.3)
 stage()
 var host_b:=place("advanced_workshop_g4",Vector2i(42,30));sync()
 var host:Node3D=app.view.building_nodes[host_b.id].get_child(0).get_child(0)
 check(host.scene_file_path==R.asset(host_b.kind),"Exactly one reviewed workshop model")
 var rooms:={"west_north":"workshop_room_forge_g3","west_south":"workshop_room_tools_g2","east_north":"workshop_room_chemical_g2","east_south":"workshop_room_mechanical_g2","north_west":"workshop_room_electrical_g2","north_east":"workshop_room_hpc"}
 for socket in R.row(host_b.kind).sockets:
  var part_id:String=rooms.get(socket.id,"")
  if part_id.is_empty():continue
  var part:=F.create(part_id)
  var errors:=A.mount(host,R.row(host_b.kind),part,R.row(part_id),socket.id)
  check(errors.is_empty(),"Map room "+part_id+str(errors))
  if errors.is_empty():
   preload("res://scripts/workshop_attachment_visual.gd").set_open(host,R.row(host_b.kind),socket.id,true)
   preload("res://scripts/workshop_attachment_visual.gd").add_collar(host,R.row(host_b.kind),socket.id)
  else:part.free()
 await capture("workshop-attachments",host_b.world_position()+Vector3(0,2,0),33,"Six workshop rooms mounted on their exact exported sockets. Visual assembly test; room construction/research UI remains separate.",2.5)
 await capture("workshop-reverse",host_b.world_position()+Vector3(0,2,0),33,"Rear room doors, roof plant and service clearances.",-.65)
 stage()
 var col1:=place("process_column_g1",Vector2i(38,30));var col2:=place("process_column_g2",Vector2i(45,30));var col3:=place("process_column_g3",Vector2i(52,30));sync()
 await capture("columns",col2.world_position()+Vector3(0,10,0),64,"Installed 2 / 3 / 4-slot columns. Headless test mounts every generic section; shells do not imply functioning process internals.",.3)
 stage()
 var separator:=place("separator_g4",Vector2i(40,30));var filter:=place("liquid_filter_g4",Vector2i(47,30));var contactor:=place("contactor_g4",Vector2i(52,30));sync()
 for b in [separator,filter,contactor]:
  for p in M.ports(b):
   if p.get("connection_mode")=="routed":check(not M.port_matches(w,b).has(p.id),"Bank requires explicit routing: "+b.kind+"/"+p.id)
 await capture("chemical-banks",filter.world_position()+Vector3(0,2,1),47,"Separator, membrane filter and contactor: clearance layout only. Connector banks remain separate, with no fictitious automatic links.",.3)
 stage()
 var pieces:=["review_branching_network","review_upward_feed","clear_span_5m","review_pillars_5"]
 sync()
 for i in pieces.size():
  var pipe:=preload("res://scripts/pipes/pipe_visual.gd").create(pieces[i],"water")
  check(pipe!=null,"Installed pipe "+pieces[i])
  if pipe:app.view.buildings_root.add_child(pipe);pipe.position=Vector3(80+i*8,0,64)
 await capture("pipe-kit",Vector3(92,2,64),43,"Installed reusable pipe visuals: branch, vertical feed, clear 5m span and 5m supports. Fluid simulation and construction controls remain separate.",.3)
 var f:=FileAccess.open(out+"/results.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures,"captures":captures},"  "));f.close()
 print("INSTALLED_CHAINS_CAPTURE: %d checks, %d failures"%[checks,failures.size()]);app.queue_free();await process_frame;quit(1 if failures.size() else 0)
