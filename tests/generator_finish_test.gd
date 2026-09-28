extends SceneTree
## G1 material contract: foundation/working metal/iron differ, electrical dielectrics remain intact.
const Factory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String)->void:
	checks+=1
	if not ok: failures+=1;push_error(label)
func _init()->void:
	var model:=Factory.create("electric_turbine")
	var found:={}
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		if not mesh.mesh:continue
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.get_active_material(i)
			if mat==null:continue
			var name:=mat.resource_name
			found[name]=true
			if name.contains("FineConcrete"):
				expect(mat.albedo_texture!=null and mat.normal_texture!=null,"Concrete shared maps bound")
				expect(mat.metallic==0.0,"Concrete is not metallic")
			if name.contains("WorkingSteel"):
				expect(mat.albedo_texture!=null and mat.normal_texture!=null,"Working steel maps bound")
				expect(mat.metallic>.7,"Working steel has metallic response")
			if name.contains("ForgedIron"):
				expect(mat.albedo_texture!=null and mat.normal_texture!=null,"Dark iron maps bound")
	for role in ["FineConcrete","WorkingSteel","ForgedIron"]:
		var present:=false
		for name in found:present=present or str(name).contains(role)
		expect(present,"Distinct finish "+role)
	for name in ["Generator_Ceramic","Generator_CableRubber","Generator_Ferrite","Power_Copper"]:
		expect(found.has(name),"Retained electrical material "+name)
	model.free()
	print("GENERATOR_FINISH_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
