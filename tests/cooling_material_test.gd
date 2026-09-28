extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok:failures+=1;push_error(label)
func _init()->void:
	var model:=Factory.create("cooling");var found:={}
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not str(mesh.name).ends_with("_near"):continue
		for i in range(mesh.mesh.get_surface_count()):
			var material:=mesh.get_active_material(i) as StandardMaterial3D
			if material==null:continue
			var name:=str(material.resource_name);found[name]=true
			if name in ["Power_ForgedIron","Power_WorkingSteel","Power_FineConcrete"]:
				expect(material.albedo_texture!=null and material.normal_texture!=null and material.roughness_texture!=null,"Shared maps retained: "+name)
				# Textured glTF roughness uses factor 1; the roughness values live in the map.
				var image:=material.roughness_texture.get_image()
				if image.is_compressed():image.decompress()
				var average:=0.0
				for x in [32,160,288,416]:
					for y in [32,160,288,416]:average+=image.get_pixel(x,y)[material.roughness_texture_channel]*material.roughness/16
				expect(absf(average-{"Power_ForgedIron":.72,"Power_WorkingSteel":.29,"Power_FineConcrete":.9}[name])<.07,"Effective mapped roughness preserved: "+name)
				expect(not material.albedo_texture.resource_path.contains("Pilot"),"No old rusty-map rebinding: "+name)
	for name in ["Power_ForgedIron","Power_WorkingSteel","Power_FineConcrete","Cool_Blue","Cool_Water"]:expect(found.has(name),"Required finish: "+name)
	expect(not found.has("Cool_Concrete") and not found.has("Cool_Iron"),"Legacy foundation and iron replaced")
	model.free();print("COOLING_MATERIAL_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
