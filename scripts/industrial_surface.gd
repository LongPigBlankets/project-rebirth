extends RefCounted
## Shared opaque finishes for building and freight meshes. The industrial
## exporters store metallic and roughness in UV0 and texture family in COLOR.a.
static var finishes:Dictionary={}

static func for_mesh(key:String,aged:bool,packed_finish:bool) -> ShaderMaterial:
	var sheet:=key=="Roofsheets"
	var yard:=key=="Pavingandfalls" or (packed_finish and key=="Pavingmovementjoints")
	var polished:=key=="PolishedLids"
	var id:=int(packed_finish)*16+int(polished)*8+int(aged)*4+int(sheet)*2+int(yard)
	if not finishes.has(id):
		var finish:=ShaderMaterial.new()
		finish.shader=preload("res://shaders/wellhead.gdshader")
		finish.set_shader_parameter("aged",aged)
		finish.set_shader_parameter("packed_finish",packed_finish)
		finish.set_shader_parameter("sheet",sheet)
		finish.set_shader_parameter("yard",yard)
		finish.set_shader_parameter("polished",polished)
		if packed_finish:
			for variant in preload("res://scripts/valley_finish.gd").MAPS:
				var stem:String="res://assets/buildings/ruins/"+variant
				for channel in ["color","normal"]:
					finish.set_shader_parameter(variant+"_"+channel,load(stem+"_"+channel+".png"))
			finish.set_shader_parameter("timber_grain",preload("res://assets/materials/industrial/timber_grain.png"))
		finishes[id]=finish
	return finishes[id]
