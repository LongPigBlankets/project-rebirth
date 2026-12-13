extends SceneTree
## Isolated visual staging. Does not open or write a player save or change catalogs.
const PF=preload("res://scripts/power_factory.gd")
const WF=preload("res://scripts/workshop_factory.gd")
const SF=preload("res://scripts/steel_factory.gd")
const RF=preload("res://scripts/retort_factory.gd")
const Routes=preload("res://scripts/module_routes.gd")
const Assembly=preload("res://scripts/module_assembly.gd")
const Cable=preload("res://scripts/cables/cable_visual.gd")
const Belt=preload("res://scripts/conveyors/flat_conveyor_visual.gd")
const BASE="/Users/crisu/Documents/ChatGPT/Project Rebirth/machine-tool-g4-direct/review/water-system/"
const OUT="/Users/crisu/Documents/ChatGPT/Project Rebirth/connected-settlement-1720"
var app
var stage:Node3D
var roof:Node3D
var walls:Node3D
var camera:Camera3D
var models:Dictionary={}
var records:Array=[]
var errors:Array=[]
var links:Array=[]
var mats:Dictionary={}
var include_turbine:=true
func _init()->void:run.call_deferred()
func mat(id:String,color:String,metal:float=0.0)->StandardMaterial3D:
 if mats.has(id):return mats[id]
 var m:=StandardMaterial3D.new();m.resource_name=id;m.albedo_color=Color(color);m.roughness=.72;m.metallic=metal;mats[id]=m;return m
func box(parent:Node3D,name:String,at:Vector3,size:Vector3,m:Material)->MeshInstance3D:
 var n:=MeshInstance3D.new();n.name=name;var mesh:=BoxMesh.new();mesh.size=size;n.mesh=mesh;n.material_override=m;parent.add_child(n);n.position=at;return n
func rod(parent:Node3D,name:String,a:Vector3,b:Vector3,r:float,m:Material)->MeshInstance3D:
 var n:=MeshInstance3D.new();n.name=name;var mesh:=CylinderMesh.new();mesh.top_radius=r;mesh.bottom_radius=r;mesh.height=a.distance_to(b);mesh.radial_segments=10;n.mesh=mesh;n.material_override=m;parent.add_child(n);n.position=(a+b)*.5
 var y:Vector3=(b-a).normalized();var x:=y.cross(Vector3.FORWARD if absf(y.z)<.9 else Vector3.RIGHT).normalized();n.basis=Basis(x,y,x.cross(y).normalized());return n
func near_only(n:Node)->void:
 for child in n.find_children("*","MeshInstance3D",true,false):
  child.visibility_range_begin=0;child.visibility_range_end=0
  if str(child.name).ends_with("_near"):child.visible=true
  elif str(child.name).ends_with("_medium") or str(child.name).ends_with("_far"):child.visible=false
func add_model(id:String,kind:String,at:Vector3,turn:float=0)->Node3D:
 var n:Node3D
 if PF.supports(kind):n=PF.create(kind)
 elif Routes.factory(kind)=="workshop" or kind in ["workshop","advanced_workshop"]:n=WF.create(kind)
 elif kind in RF.SUPPORTED:n=RF.create(kind)
 else:n=SF.create(kind)
 if n==null:errors.append("Missing model "+kind);return null
 stage.add_child(n);n.position=at;n.rotation.y=turn;n.name=id;near_only(n);models[id]=n
 if n.has_method("sync_power"):n.sync_power(.72,true)
 var pose:=n.get_node_or_null("ModulePose")
 if pose:pose.sync(.42,"active",.42)
 records.append({"id":id,"asset":kind,"position":[at.x,at.y,at.z]})
 return n
func candidate(id:String,path:String,at:Vector3,turn:float=0)->Node3D:
 var d:=GLTFDocument.new();var s:=GLTFState.new()
 if d.append_from_file(path,s)!=OK:errors.append("Missing candidate "+path);return null
 var n:=d.generate_scene(s) as Node3D;stage.add_child(n);n.position=at;n.rotation.y=turn;n.name=id;near_only(n);models[id]=n
 records.append({"id":id,"asset":path,"position":[at.x,at.y,at.z]});return n
func selected(id:String,folder:String,grade:int,at:Vector3)->Node3D:
 var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(BASE+folder+"/selection.json"))
 for row in data.assets:
  if int(row.grade)==grade:return candidate(id,row.glb,at)
 errors.append("No candidate grade "+id);return null
func port(id:String,p:String)->Vector3:
 var n:Node3D=models[id].find_child("Port_"+p,true,false)
 if n==null:errors.append("Missing port "+id+"/"+p);return models[id].position
 return n.global_position
func tube(name:String,points:Array,r:float,m:Material)->void:
 var n:=MeshInstance3D.new();n.name=name;n.mesh=Cable.tube_mesh([{"points":points,"radius":r}],12);n.material_override=m;stage.add_child(n)
 links.append({"name":name,"points":points.map(func(v):return [v.x,v.y,v.z])})
func piping(name:String,points:Array,r:float=.16,color:String="a4774e")->void:
 tube(name,points,r,mat("pipe_"+color,color,.65))
 # Flanged joints and grounded saddles along every straight service run.
 for i in points.size()-1:
  var a:Vector3=points[i];var b:Vector3=points[i+1];var axis:Vector3=(b-a).normalized();var distance:float=a.distance_to(b)
  for j in range(maxi(1,ceili(distance/2.0))):
   var t:float=(float(j)+.5)/maxi(1,ceili(distance/2.0));var c:Vector3=a.lerp(b,t)
   rod(stage,"PipeFlange",c-axis*.06,c+axis*.06,r*1.45,mat("iron","414b4d",.7))
   if absf(axis.y)<.1 and j%2==0:
    box(stage,"PipeSupport",Vector3(c.x,c.y*.5,c.z),Vector3(.12,maxf(.1,c.y-r),.12),mat("iron","414b4d",.7))
func trough(name:String,a:Vector3,b:Vector3,hot:bool=true)->void:
 var d:Vector3=b-a;var length:=d.length();var n:=Node3D.new();stage.add_child(n);n.position=(a+b)*.5;n.rotation.y=atan2(d.x,d.z)
 box(n,name+"Bed",Vector3(0,-.10,0),Vector3(.74,.18,length),mat("trough","514943",.35))
 for x in [-.43,.43]:box(n,"TroughSide",Vector3(x,.15,0),Vector3(.16,.5,length),SF.brick_material())
 var metal:=mat("molten","ff842d")
 if hot:metal.emission_enabled=true;metal.emission=Color("ff6d16");metal.emission_energy_multiplier=1.1
 box(n,"Flow",Vector3(0,.015,0),Vector3(.54,.035,length-.02),metal if hot else mat("rubber","292d2a"))
 for j in range(ceili(length/3)):
  var z:float=-length*.5+(j+.5)*length/ceili(length/3)
  box(n,"TroughTrestle",Vector3(0,-a.y*.5,z),Vector3(.8,a.y-.2,.20),mat("iron","414b4d",.7))
 links.append({"name":name,"type":"open trough","from":[a.x,a.y,a.z],"to":[b.x,b.y,b.z]})
func belt(name:String,a:Vector3,b:Vector3,bulk:bool=false)->void:
 var d:=b-a;var length:=Vector2(d.x,d.z).length();var count:=maxi(1,roundi(length/4));var segment:=length/count
 for i in count:
  var n:Node3D
  if bulk:n=candidate(name+str(i),BASE+"trough-conveyors/build-v5/trough_conveyor_g2_single.glb",a.lerp(b,(i+.5)/count))
  else:n=Belt.create(2,"single");stage.add_child(n);n.position=a.lerp(b,(i+.5)/count);near_only(n)
  if n==null:errors.append("Missing belt");continue
  n.rotation.y=atan2(d.x,d.z);n.scale.z=segment/4.0
  if n.has_meta("belt_materials"):Belt.set_travel(n,1.5)
 links.append({"name":name,"type":"bulk conveyor" if bulk else "flat conveyor","from":[a.x,a.y,a.z],"to":[b.x,b.y,b.z]})
func wire(name:String,a:Vector3,b:Vector3)->void:
 var points:=Cable.span_points(a,b,minf(.9,a.distance_to(b)*.025))
 tube(name,points,.045,mat("cable","171d1e",.15))
func pole(at:Vector3)->Vector3:
 rod(stage,"TimberPowerPole",at,at+Vector3(0,8,0),.16,WF.wood_material())
 box(stage,"Crossarm",at+Vector3(0,7.8,0),Vector3(2.6,.18,.18),WF.wood_material())
 for x in [-1.,0.,1.]:rod(stage,"Insulator",at+Vector3(x,7.8,0),at+Vector3(x,8.15,0),.14,mat("ceramic","b5b6a6"))
 return at+Vector3(0,8.15,0)
func power_span(a:Vector3,b:Vector3)->void:
 for x in [-1.,0.,1.]:wire("PowerCable",a+Vector3(x,0,0),b+Vector3(x,0,0))
func enclosure()->void:
 roof=Node3D.new();roof.name="RemovableSawtoothRoof";stage.add_child(roof)
 walls=Node3D.new();walls.name="RemovableFacade";stage.add_child(walls)
 var iron:=mat("frame","424b4e",.65);var sheet:=mat("roof_sheet","778084",.5);var glass:=mat("roof_glass","8babb5",.15)
 box(stage,"SteelworksFoundation",Vector3(106,.10,72.5),Vector3(52,.20,45),mat("pad","797b70"))
 # Structural lanes stay clear of the centreline process and conveyors.
 for x in [80.,105.,130.]:
  for z in [50.,95.]:
   box(stage,"SteelworksPost",Vector3(x,5,z),Vector3(.26,10,.26),iron)
 for z in [50.,60.,70.,80.,90.,95.]:
  for x in [80.,130.]:box(stage,"SteelworksPost",Vector3(x,5,z),Vector3(.26,10,.26),iron)
 for at in [Vector3(112,5,55),Vector3(112,5,65),Vector3(112,5,78)]:box(stage,"InteriorColumn",at,Vector3(.26,10,.26),iron)
 for z in [50.,55.,60.,65.,70.,75.,80.,85.,90.,95.]:
  box(roof,"RoofTrussBottom",Vector3(105,10.1,z),Vector3(50,.20,.18),iron)
  for x in range(80,130,5):
   # Two-bay opening lets the 12m furnace and its service towers rise through the 10m datum.
   if x<95 and z<65:continue
   rod(roof,"TrussDiagonal",Vector3(x,10.2,z),Vector3(x+2.5,11.15,z),.055,iron)
   rod(roof,"TrussDiagonal",Vector3(x+2.5,11.15,z),Vector3(x+5,10.2,z),.055,iron)
 for x in range(80,130,5):
  for z in range(50,95,5):
   if x<95 and z<65:continue
   var tile:=box(roof,"SawtoothRoofPanel",Vector3(x+2.5,10.75,z+2.5),Vector3(5,.10,5.11),sheet);tile.rotation.x=.20
   box(roof,"Northlight",Vector3(x+2.5,10.75,z),Vector3(4.7,1.05,.07),glass)
   for k in range(12):
    var rib:=box(roof,"RoofRib",Vector3(x+.2+k*.4,10.83,z+2.5),Vector3(.04,.045,5.11),sheet);rib.rotation.x=.20
 # Rear and side brick infill; broad front loading bays remain open.
 for x in range(80,130,5):
  box(walls,"RearBrickBay",Vector3(x+2.5,2,50),Vector3(4.7,4,.22),SF.brick_material())
  box(walls,"RearWindow",Vector3(x+2.5,6.5,50),Vector3(4.6,4.6,.08),glass)
 for z in range(65,95,5):
  box(walls,"SideBrickBay",Vector3(130,2,z+2.5),Vector3(.22,4,4.7),SF.brick_material())
  box(walls,"SideWindow",Vector3(130,6.6,z+2.5),Vector3(.08,4.7,4.6),glass)
 for z in range(65,95,5):
  if z in [70,85]:continue
  box(walls,"WestBrickBay",Vector3(80,2,z+2.5),Vector3(.22,4,4.7),SF.brick_material())
 box(roof,"FrontLintel",Vector3(105,9.2,95),Vector3(50,1.5,.30),iron)
 for x in [80.,105.,130.]:
  rod(stage,"RainDownpipe",Vector3(x+.35,.3,95),Vector3(x+.35,10,95),.09,iron)
func camp_model(id:String,n:Node3D,at:Vector3,turn:float=0)->Node3D:
 stage.add_child(n);n.position=at;n.rotation.y=turn;n.name=id;near_only(n);models[id]=n;return n
func light(at:Vector3,energy:float,range_m:float)->void:
 var l:=OmniLight3D.new();l.position=at;l.light_color=Color("ffa354");l.light_energy=energy;l.omni_range=range_m;stage.add_child(l)
func smoke(at:Vector3)->void:
 for i in range(6):
  var n:=MeshInstance3D.new();var s:=SphereMesh.new();s.radius=.25+i*.11;s.height=s.radius*1.6;n.mesh=s
  var m:=StandardMaterial3D.new();m.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA;m.albedo_color=Color(.52,.54,.51,.14-float(i)*.016);m.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED;n.material_override=m
  n.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;stage.add_child(n);n.position=at+Vector3(i*.20,i*.48,0)
func capture(name:String,target:Vector3,offset:Vector3,size:float)->void:
 camera.position=target+offset.normalized()*(size/(2.0*tan(deg_to_rad(20.0))));camera.look_at(target);camera.fov=40
 for i in range(14):await process_frame
 RenderingServer.force_draw(false)
 var result:=root.get_texture().get_image().save_png(OUT+"/"+name+".png")
 if result!=OK:errors.append("Capture failed "+name)
 print("CAPTURE ",name)
func run()->void:
 include_turbine=not "--shaft-only" in OS.get_cmdline_user_args()
 DirAccess.make_dir_recursive_absolute(OUT)
 app=load("res://scenes/main.tscn").instantiate();root.add_child(app);app.speed=0;app.set_process(false);app.set_physics_process(false)
 root.size=Vector2i(1920,1200);root.content_scale_size=Vector2i(2560,1600);root.content_scale_mode=Window.CONTENT_SCALE_MODE_VIEWPORT;root.msaa_3d=Viewport.MSAA_4X
 var w:WorldState=app.simulation._world;w.needs_enabled=false;w.research.cheat_unlock_all=true;w.elapsed=17*3600+20*60;w.buildings.clear();w.ground_goods.clear()
 for i in w.settlers.size():
  var s=w.settlers[i];s.position=Vector3(102+cos(i*2.399)*(.0+5.0+float(i%4)*1.6),0,115+sin(i*2.399)*(5.0+float(i%3)*1.6));s.job="Idle";s.activity="Resting";s.path.clear();s.inside_building=-1
 app.simulation.publish();app._sync_snapshot();app.view.refresh_buildings();app.view.update_people();app.ui.hide();app.view.selection.hide();app.view.frontier_view.hide();app.camera_controller.input_blocked=true
 for n in app.view.resource_nodes.values():
  if n.position.x>54 and n.position.x<174 and n.position.z>38 and n.position.z<148:n.hide()
 for n in app.view.ground_good_nodes.values():n.hide()
 for label in app.view.find_children("*","Label3D",true,false):
  if label.text=="STARTING SUPPLIES":label.get_parent().hide()
  label.hide()
 var terrain=app.view.map_layer.get_node("Terrain")
 var regions:Array[Rect2i]=[Rect2i(39,24,28,25),Rect2i(67,32,15,16),Rect2i(67,48,17,17),Rect2i(38,57,7,6),Rect2i(47,61,9,6),Rect2i(56,57,8,6),Rect2i(48,54,7,6),Rect2i(55,51,11,6),Rect2i(27,32,13,9)]
 terrain._paint_clearings(terrain.grass_clearing_image,regions);terrain.grass_clearing_texture.update(terrain.grass_clearing_image)
 terrain._paint_clearings(terrain.clearing_image,regions);terrain.clearing_texture.update(terrain.clearing_image)
 app.shadow_settings.lighting_look="overgrown";app.shadow_settings.apply_to(app.view,65);app.view.lighting.last_hour=-1;app.view.update_lighting(1)
 stage=Node3D.new();stage.name="ConnectedSettlement1720";app.view.add_child(stage)
 camera=Camera3D.new();stage.add_child(camera);camera.projection=Camera3D.PROJECTION_PERSPECTIVE;camera.current=true;camera.far=1000
 var wheel:=add_model("G1WaterWheel","water_wheel",Vector3(59,0,73));wheel.set_river(-.12,1)
 add_model("ShaftDrive","piston_chamber",Vector3(65,0,73));add_model("Generator","generator_g2",Vector3(71,0,73))
 if include_turbine:
  add_model("WaterTurbine","hydro_turbine",Vector3(59,0,85));add_model("TurbineShaft","piston_chamber",Vector3(65,0,85));add_model("TurbineGenerator","generator_g2",Vector3(71,0,85))
 enclosure()
 selected("G2Furnace","furnace-finishes",2,Vector3(88,0,58))
 selected("FurnaceAir","ventilation-ladder",2,Vector3(97,0,58))
 add_model("SteelChamber","process_chamber_g2",Vector3(100,0,72))
 add_model("SteelBurner","burner_g2",Vector3(92,0,72))
 add_model("SteelCarbon","carbon_feeder_g2",Vector3(100,0,64))
 selected("SteelAir","ventilation-ladder",2,Vector3(108,0,72))
 selected("SteelExhaust","exhaust-finishes",2,Vector3(108,0,66))
 add_model("Casting","casting_mould_g2",Vector3(100,0,82))
 add_model("Quench","cooling_g2",Vector3(100,0,88))
 add_model("RollingMill","rolling_mill_g2",Vector3(116,0,88))
 add_model("MachineTool","machine_tool_g2",Vector3(123,0,76))
 add_model("SteelCoolant","coolant_valve",Vector3(84,0,88))
 trough("FurnaceToCharge",port("G2Furnace","molten_out"),Vector3(88,.8,65))
 trough("ChargeRunner",Vector3(88,.8,65),Vector3(96,.8,65))
 trough("ChargeIntoChamber",Vector3(96,.8,65),port("SteelChamber","iron"))
 trough("MoltenSteelToCasting",port("SteelChamber","molten"),port("Casting","molten"))
 belt("QuenchExit",Vector3(100,0,91),Vector3(100,0,96))
 belt("QuenchToMill",Vector3(100,0,96),Vector3(106,0,96))
 belt("MillFeedTurn",Vector3(106,0,96),Vector3(106,0,88))
 belt("MillInput",Vector3(106,0,88),Vector3(110,0,88))
 belt("SteelToWorkshop",Vector3(122,0,88),Vector3(135,0,88))
 belt("WorkshopFeedTurn",Vector3(135,0,88),Vector3(135,0,101))
 belt("MachiningFeed",Vector3(130,0,88),Vector3(130,0,76))
 belt("MachiningInlet",Vector3(130,0,76),Vector3(129,0,76))
 belt("WorkshopReceiving",Vector3(135,0,101),Vector3(142,0,101))
 belt("OreFeed",Vector3(85,0,39),Vector3(85,0,53),true)
 box(stage,"OreBin",Vector3(85,.45,39),Vector3(4,.9,3),mat("bin","555d5a",.4))
 for i in range(12):
  var stone:=MeshInstance3D.new();var lump:=SphereMesh.new();lump.radius=.4+float(i%3)*.12;lump.height=.7;lump.radial_segments=7;lump.rings=4;stone.mesh=lump;stone.material_override=mat("ore","655044");stage.add_child(stone);stone.position=Vector3(83.8+(i%4)*.8,1.0,38.3+floori(i/4)*.7)
 for i in range(3):
  box(stage,"MaterialPallet",Vector3(117+i*4,.18,57),Vector3(2.8,.36,3.5),WF.wood_material())
  for j in range(4):box(stage,"SteelStock",Vector3(117+i*4,.53+j*.24,57),Vector3(2.2,.18,2.8),mat("steel_stock","889393",.75))
 piping("FurnaceCoolingSupply",[port("SteelCoolant","coolant_out"),Vector3(84,.65,81),Vector3(78,.65,81),Vector3(78,.65,66),port("G2Furnace","coolant_in")])
 piping("QuenchSupply",[Vector3(84,.65,81),Vector3(94,.65,81),Vector3(94,.65,88),port("Quench","coolant_in")])
 piping("QuenchReturn",[port("Quench","coolant_return"),Vector3(93,.65,90),Vector3(87,.65,90),Vector3(87,.65,88)])
 piping("FurnaceExtract",[port("G2Furnace","exhaust_out"),Vector3(92,3.2,49),Vector3(108,3.2,49),Vector3(108,3.2,63)],.3,"68716d")
 var rubber:=add_model("RubberChamber","process_chamber_g2",Vector3(147,0,75))
 add_model("RubberBurner","burner_g2",Vector3(139,0,75))
 add_model("RubberCondenser","condenser",Vector3(155,0,70))
 add_model("RubberCoolant","coolant_valve",Vector3(155,0,80))
 box(stage,"RubberPad",Vector3(147,.05,75),Vector3(26,.10,18),mat("pad","797b70"))
 piping("RubberCooling",[port("RubberCoolant","coolant_out"),Vector3(155,.65,75),Vector3(152,.65,75)])
 piping("RubberProcessFeed",[Vector3(155,.45,67),Vector3(151,.45,67),Vector3(147,.45,67),Vector3(147,1.2,70)],.18)
 belt("RubberOutput",Vector3(147,0,80),Vector3(147,0,92))
 for i in range(7):box(stage,"RubberBale",Vector3(147,.94,81.2+i*1.4),Vector3(.72,.36,.85),mat("rubber","292d2a"))
 var host:=add_model("Workshop","advanced_workshop",Vector3(147,0,108))
 for pair in [["west_north","workshop_room_mechanical"],["west_south","workshop_room_tools"],["east_north","workshop_room_electrical"]]:
  var part:=WF.create(pair[1]);var e:=Assembly.mount(host,Routes.row("advanced_workshop"),part,Routes.row(pair[1]),pair[0]);errors.append_array(e)
  if e.is_empty():
   preload("res://scripts/workshop_attachment_visual.gd").set_open(host,Routes.row("advanced_workshop"),pair[0],true)
   preload("res://scripts/workshop_attachment_visual.gd").add_collar(host,Routes.row("advanced_workshop"),pair[0]);near_only(part)
  else:part.free()
 box(stage,"WorkshopYard",Vector3(147,.02,109),Vector3(24,.04,20),mat("yard","746e5e"))
 var hub:=pole(Vector3(74,0,100));var steelpole:=pole(Vector3(84,0,100));var rubberpole:=pole(Vector3(137,0,98));var workpole:=pole(Vector3(137,0,115))
 wire("GeneratorRiser",port("Generator","electricity_out"),hub)
 if include_turbine:wire("TurbineGeneratorRiser",port("TurbineGenerator","electricity_out"),hub)
 power_span(hub,steelpole);power_span(steelpole,pole(Vector3(110,0,100)));power_span(Vector3(110,8.15,100),rubberpole);power_span(rubberpole,workpole)
 wire("SteelworksService",steelpole,Vector3(81,7.4,95));wire("RubberService",rubberpole,Vector3(147,4.0,79));wire("WorkshopService",workpole,Vector3(143,3.3,110))
 camp_model("TentWest",preload("res://scripts/tent_factory.gd").create(),Vector3(84,0,121),.2)
 camp_model("TentNorth",preload("res://scripts/tent_factory.gd").create(),Vector3(102,0,129),PI)
 camp_model("TentEast",preload("res://scripts/tent_factory.gd").create(),Vector3(120,0,121),-.2)
 var fire:=camp_model("Campfire",preload("res://scripts/campfire_model.gd").new(2),Vector3(102,0,115))
 fire.set_burning(true);fire.scale=Vector3.ONE*1.5;light(Vector3(102,1,115),2.3,7);smoke(Vector3(102,2,115))
 camp_model("WorkingOven",preload("res://scripts/oven_factory.gd").create(),Vector3(116,0,109),.3)
 light(Vector3(116,1.35,110.5),1.6,5);smoke(Vector3(116.6,3.7,109))
 box(stage,"OvenEmbers",Vector3(115.58,.85,110.42),Vector3(1.0,.12,.6),mat("molten","ff842d"))
 camp_model("CampStorage",preload("res://scripts/storage_factory.gd").create(),Vector3(129,0,110))
 camp_model("WorksStorage",preload("res://scripts/storage_factory.gd").create(),Vector3(132,0,94))
 for i in range(5):
  box(stage,"Crate",Vector3(126+i%3*1.2,.45,117+floori(i/3)*1.2),Vector3(.9,.9,.9),WF.wood_material())
 for x in [-3.,3.]:box(stage,"CampBench",Vector3(102+x,.5,115),Vector3(.5,.25,3),WF.wood_material())
 # Visible warmth at the furnace and casting; production status is staged, not simulated.
 light(Vector3(88,1,63),2,5);light(Vector3(100,1.2,80),1.5,4)
 if "--check-only" in OS.get_cmdline_user_args():
  var f:=FileAccess.open(OUT+"/staging-check.json",FileAccess.WRITE);f.store_string(JSON.stringify({"errors":errors,"models":records,"connections":links.size()},"  "));print("STAGING_ERRORS ",errors);quit(0 if errors.is_empty() else 1);return
 await capture("01-settlement-1720",Vector3(110,2,88),Vector3(-105,88,132),104)
 roof.hide();walls.hide()
 await capture("02-steelworks-cutaway",Vector3(106,2,73),Vector3(-70,77,91),62)
 await capture("03-connected-cutaway",Vector3(110,2,88),Vector3(-105,100,132),103)
 roof.show();walls.show()
 await capture("04-camp-and-workshop",Vector3(120,1.5,116),Vector3(-45,42,72),61)
 await capture("05-river-power",Vector3(65,1,79),Vector3(-24,24,32),35)
 var f:=FileAccess.open(OUT+"/scene-manifest.json",FileAccess.WRITE);f.store_string(JSON.stringify({"hour":app.view.lighting.last_hour,"lighting_look":app.view.lighting.look_id,"scope":"Visual assembly concept. G2 processes and cable routing are not a balanced running simulation. No player save changed.","turbine_separate_source":include_turbine,"models":records,"connections":links,"errors":errors},"  "))
 print("STAGING_ERRORS ",errors);app.queue_free();await process_frame;quit(0 if errors.is_empty() else 1)
