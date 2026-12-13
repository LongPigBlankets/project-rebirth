extends SceneTree
const Routes=preload("res://scripts/module_routes.gd")
const Belt=preload("res://scripts/conveyors/flat_conveyor_visual.gd")
var checks:=0
var failures:Array[String]=[]
func expect(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func run()->void:
 var w:=WorldState.new();w.create_map();w.research.cheat_unlock_all=true
 var menu=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/build_menu.json"));var transport:Array=[]
 for section in menu:
  if section.id=="transport":transport=section.buildings
 for grade in range(1,5):
  for variant in ["single","double"]:
   var kind:="flat_conveyor_g%d_%s"%[grade,variant];var row:=Routes.row(kind)
   expect(row.tech_level==grade+1 and kind in transport,"Grade and Transport menu")
   expect(row.prototype and not row.transport_contract.network_implemented,"Prototype scope")
   var model:=Belt.create(grade,variant);expect(model!=null,"Installed model creates")
   if model==null:continue
   expect(model.scene_file_path==row.asset,"Approved installed GLB")
   expect(model.get_meta("belt_materials",[]).size()==3,"Shader binds three LODs")
   expect(Belt.set_travel(model,.5),"Installed belt phase controllable")
   for mesh in model.find_children("*","MeshInstance3D",true,false):
    if str(mesh.name).ends_with("_medium"):expect(mesh.visibility_range_begin==45 and mesh.visibility_range_end==110,"Runtime LOD retained")
   for turn in range(4):
    model.rotation.y=turn*PI/2
    for port in ["in","out"]:
     var node:=model.find_child("Port_"+port,true,false) as Node3D;var p:Array=row.transport_contract.logical_anchors[port]
     expect(node!=null and (model.transform*node.position).distance_to(Vector3(p[0],p[1],p[2]).rotated(Vector3.UP,turn*PI/2))<.002,"Anchor rotation")
   model.free()
   var placed:BuildingData=null
   for y in range(20,60,5):
    for x in range(30,90,5):
     if placed==null and w.placement_error(kind,Vector2i(x,y),0,-1,true).is_empty():placed=w.place_building(kind,Vector2i(x,y),0,true)
   expect(placed!=null,"Map placement")
   if placed:
    var restored:=BuildingData.from_dict(placed.to_dict());expect(restored.kind==kind and restored.tile==placed.tile and restored.footprint()==placed.footprint(),"Save/load")
 w.industry.rebuild(w);w.advance(60)
 var f:=FileAccess.open("res://docs/asset-workflow/installations/flat-conveyors/runtime-checks.json",FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures},"  "))
 print("FLAT_INSTALL ",checks," checks, ",failures.size()," failures");quit(0 if failures.is_empty() else 1)
