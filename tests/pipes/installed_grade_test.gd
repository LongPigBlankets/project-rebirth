extends SceneTree
const V=preload("res://scripts/pipes/pipe_visual.gd")
var checks:=0
func test(ok:bool,message:String)->void:
 checks+=1
 assert(ok,message)
func _init()->void:
 var catalog:Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://data/catalog/pipe_assets.json"))
 for entry in catalog.assets:
  if int(entry.get("grade",2))!=4:continue
  var model:=V.create(entry.id,"water","near",4)
  test(model!=null,"Installed G4 asset "+entry.id)
  test(FileAccess.get_sha256(entry.asset)==entry.installed_sha256,"Installed artifact hash")
  for tier in ["near","medium","far"]:
   V.set_lod(model,tier)
   test(V.set_contents(model,"oxygen"),"Installed contents and LOD")
  model.free()
 var old:=V.create("straight_200");test(old!=null,"Default G2 preserved");old.free()
 test(V.create("straight_200","water","near",99)==null,"Missing grade rejected")
 print("INSTALLED_PIPE_GRADE_TEST: %d checks, 0 failures"%checks);quit()
