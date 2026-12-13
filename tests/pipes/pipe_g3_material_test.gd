extends SceneTree
const V=preload("res://scripts/pipes/pipe_visual.gd")
var checks:=0
var failures:=0
func expect(value:bool,message:String):
 checks+=1
 if not value:failures+=1;push_error(message)
func _init():run.call_deferred()
func run():
 var grade:=3
 var path:="res://../review/water-system/pipes-g3/build-v2/"
 for arg in OS.get_cmdline_user_args():
  if arg=="--grade=4":grade=4
  if arg.begins_with("--assets="):path=arg.trim_prefix("--assets=").trim_suffix("/")+"/"
 for kind in ["straight_200","corner","tee","cross","valve","riser_5"]:
  var m=V.load_candidate(ProjectSettings.globalize_path(path+kind+".glb"))
  expect(m!=null,"G3 model loads "+kind)
  if m==null:continue
  expect(V.set_contents(m,"oxygen"),"Oxygen assigned")
  for mesh in m.find_children("*","MeshInstance3D",true,false):
   var band:ShaderMaterial
   var body:BaseMaterial3D
   for i in mesh.mesh.get_surface_count():
    var base:Material=mesh.mesh.surface_get_material(i)
    expect(base.resource_name!="Pipe_Copper","No copper in G3 route "+kind)
    if grade==3:expect(base.resource_name!="Pipe_BlackRib","No G4 ribs in G3 "+kind)
    if base.resource_name==("Pipe_WorkingSteel" if grade==3 else "Pipe_SatinSteel"):body=base
    if base.resource_name=="Pipe_Contents":band=mesh.get_surface_override_material(i)
   expect(body!=null and band!=null,"Alloy and contents retained")
   if body!=null and band!=null:
    expect(band.get_shader_parameter("body_color")==body.albedo_color,"Gas gap alloy colour")
    # Different GLBs embed separate texture resources with identical pixels.
    var texture:Texture2D=band.get_shader_parameter("body_texture")
    expect(texture!=null and body.albedo_texture!=null,"Alloy texture exists")
    if texture!=null and body.albedo_texture!=null:
     expect(texture.get_image().get_data()==body.albedo_texture.get_image().get_data(),"Gas gap uses exact alloy grain pixels")
    expect(band.get_shader_parameter("body_metallic")==body.metallic,"Gas gap metallic matches shell")
    expect(band!=V.contents_material("oxygen"),"G3 does not mutate shared G2 shader")
  m.free()
 print("PIPE_G3_MATERIAL_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
