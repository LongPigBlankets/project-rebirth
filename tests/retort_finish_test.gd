extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const Tokens=preload("res://scripts/style_tokens.gd")
var failures:=0
var checks:=0
func expect(ok:bool,message:String) -> void:
	checks+=1
	if not ok: failures+=1;push_error(message)
func _init() -> void:
	for id in ["copper_retort","brick_retort","alloy_retort"]:
		var model:Node3D=load("res://assets/buildings/retort/"+id+".glb").instantiate()
		Factory.configure(model,"chemistry")
		var seen:Dictionary={}
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			for i in range(mesh.mesh.get_surface_count()):
				var source:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
				var token:=Tokens.token_for(source.resource_name)
				if not bool(Tokens.material(token).get("preserve_finish",false)):continue
				seen[token]=true
				var material:=mesh.get_surface_override_material(i) as StandardMaterial3D
				expect(material!=null,id+": runtime finish")
				if material==null:continue
				expect(material.albedo_texture!=null and material.normal_texture!=null and material.roughness_texture!=null,id+": all finish maps")
				expect(is_equal_approx(source.normal_scale,material.normal_scale),id+": authored normal amplitude")
				expect(is_equal_approx(source.roughness,material.roughness),id+": authored roughness factor")
		if id=="alloy_retort":
			expect(seen.has("Local_SatinSteel") and seen.has("Local_DarkAlloy") and seen.has("Local_CleanEnamel"),id+": differentiated finishes")
		else:expect(seen.has("Local_ForgedIron"),id+": common early iron")
		model.free()
	print("RETORT_FINISH_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
