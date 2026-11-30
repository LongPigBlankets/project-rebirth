extends SceneTree
const Routes=preload("res://scripts/module_routes.gd")
const Factory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:Array[String]=[]
func expect(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func run()->void:
 var w:=WorldState.new();w.create_map();w.research.cheat_unlock_all=true
 for grade in [1,2]:
  var kind:="transformer_g%d"%grade;var row:=Routes.row(kind)
  expect(row.get("tech_level")==grade+3,"Transformer technology level")
  expect(Vector2i(int(row.footprint[0]),int(row.footprint[1]))==Vector2i(4,4),"8x8m footprint uses four 2m tiles")
  expect(row.get("placeable",false),"Build menu entry placeable")
  expect(row.get("prototype",false),"Deferred electrical simulation explicit")
  expect(row.get("ports",[]).is_empty(),"No misleading working goods ports")
  expect(row.electrical_contract.input_kv==([100,400][grade-1]),"Voltage input recorded")
  expect(row.electrical_contract.output_kv==([400,800][grade-1]),"Voltage output recorded")
  var model:=Factory.create(kind);expect(model!=null,"Power factory creates installed model")
  if model==null:continue
  expect(model.scene_file_path==row.asset,"Factory uses approved installed GLB")
  for turn in range(4):
   model.rotation.y=-turn*PI/2
   for anchor in row.electrical_contract.logical_anchors:
    var node:=model.find_child("Port_"+str(anchor.id),true,false) as Node3D
    expect(node!=null,"Retained logical anchor")
    if node:
     var expected:=Vector3(anchor.position_m[0],anchor.position_m[1],anchor.position_m[2]).rotated(Vector3.UP,-turn*PI/2)
     expect((model.transform*node.position).distance_to(expected)<.001,"Fixed rotated electrical anchor")
  model.free()
  var placed:BuildingData=null
  for y in range(20,60,6):
   for x in range(30,90,8):
    if placed==null and w.placement_error(kind,Vector2i(x,y),0,-1,true).is_empty():placed=w.place_building(kind,Vector2i(x,y),0,true)
  expect(placed!=null,"Transformer places on map")
  if placed:
   var restored:=BuildingData.from_dict(placed.to_dict())
   expect(restored.kind==kind and restored.tile==placed.tile,"Transformer save/load retains identity and position")
   expect(restored.footprint()==Vector2i(4,4),"Restored transformer footprint")
 w.industry.rebuild(w);w.advance(60)
 var path:="res://docs/asset-workflow/installations/transformers/runtime-checks.json"
 var f:=FileAccess.open(path,FileAccess.WRITE);f.store_string(JSON.stringify({"checks":checks,"failures":failures},"  "));f.close()
 print("TRANSFORMER_INSTALL: %d checks, %d failures"%[checks,failures.size()]);quit(0 if failures.is_empty() else 1)
