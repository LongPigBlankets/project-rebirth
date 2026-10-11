extends SceneTree
## Installed model contracts: scene routing, every port rotation, room and column mounting.
const Routes=preload("res://scripts/module_routes.gd")
const C=preload("res://scripts/asset_contract.gd")
const A=preload("res://scripts/module_assembly.gd")
const F=preload("res://scripts/workshop_factory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:Array[String]=[]
func check(ok:bool,label:String)->void:
 checks+=1
 if not ok:failures.append(label);push_error(label)
func _init()->void:run.call_deferred()
func model(kind:String)->Node3D:
 match Routes.factory(kind):
  "power":return preload("res://scripts/power_factory.gd").create(kind)
  "retort":return preload("res://scripts/retort_factory.gd").create(kind)
  "steel":return preload("res://scripts/steel_factory.gd").create(kind)
 return F.create(kind)
func run()->void:
 for spec in preload("res://scripts/data/catalog.gd").rows("buildings"):
  if not spec.has("installed_review_sha256"):continue
  var root_model:=model(spec.id)
  check(root_model!=null,"Load "+spec.id)
  if root_model==null:continue
  for turn in range(4):
   var b:=BuildingData.new();b.kind=spec.id;b.tile=Vector2i(40,30);b.quarter_turns=turn
   root_model.rotation.y=-turn*PI/2
   for port in Modules.ports(b):
    var anchor:=root_model.find_child("Port_"+str(port.id),true,false) as Node3D
    check(anchor!=null,"Marker "+spec.id+"/"+str(port.id))
    if anchor:
     var actual:Vector3=root_model.transform*A.relative_transform(anchor,root_model).origin+b.world_position()
     check(actual.distance_to(port.position)<.005,"Rotated physical endpoint "+spec.id+"/"+str(port.id)+" at "+str(turn)+" mismatch "+str(actual.distance_to(port.position)))
  root_model.free()
 # Each approved attachment on every supported host; do not infer compatibility from names.
 for spec in preload("res://scripts/data/catalog.gd").rows("buildings"):
  if spec.get("kind")!="attachment" or not spec.has("asset"):continue
  for kind in spec.get("compatible_hosts",[]):
   var host:=F.create(kind);var part:=F.create(spec.id);var hs:=Routes.row(kind)
   var socket:String="east_north"
   var errors:=A.mount(host,hs,part,spec,socket)
   check(errors.is_empty(),spec.id+" -> "+kind+": "+str(errors))
   if errors.is_empty():
    check(preload("res://scripts/workshop_attachment_visual.gd").set_open(host,hs,socket,true),"Door cover opens "+kind)
    check(A.validate(host,hs,part,spec,socket).has("Socket already occupied"),"Occupied socket rejected")
   else:part.free()
   host.free()
 for grade in [1,2,3]:
  var kind:="process_column_g"+str(grade)
  var spec:=Routes.row(kind)
  var host:Node3D=load("res://assets/buildings/reviewed/"+kind+"_empty.glb").instantiate()
  var ps:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://docs/asset-workflow/reviews/process-column-g"+str(grade)+"/section-contract.json"))
  for socket in spec.sockets:
   var part:Node3D=load("res://assets/buildings/reviewed/"+kind+"_section.glb").instantiate()
   var errors:=A.mount(host,spec,part,ps,socket.id)
   check(errors.is_empty(),"Column "+kind+" / "+socket.id+": "+str(errors))
   if not errors.is_empty():part.free()
  check(C.ports(spec).is_empty(),"Column has no invented working process ports")
  host.free()
 var out:="res://docs/asset-workflow/installations/2026-10-approved/assembly-test.json"
 var file:=FileAccess.open(out,FileAccess.WRITE);file.store_string(JSON.stringify({"checks":checks,"failures":failures},"  "));file.close()
 print("INSTALLED_ASSEMBLIES_TEST: %d checks, %d failures"%[checks,failures.size()]);quit(1 if failures.size() else 0)
