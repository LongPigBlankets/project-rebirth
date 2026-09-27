extends SceneTree
const Factory=preload("res://scripts/retort_factory.gd")
const Tokens=preload("res://scripts/style_tokens.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1;push_error(label)
func _init() -> void:
	for id in ["condenser","coolant_valve"]:
		var model:Node3D=Factory.create(id)
		var seen:Dictionary={}
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			for i in range(mesh.mesh.get_surface_count()):
				var source:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
				var material:=mesh.get_active_material(i) as StandardMaterial3D
				var token:=Tokens.token_for(source.resource_name)
				var entry:=Tokens.material(token)
				expect(bool(entry.get("preserve_finish",false)),id+": shared finish on every cooling surface")
				expect(material.albedo_texture!=null and material.roughness_texture!=null and material.normal_texture!=null,id+": all portable maps")
				expect(is_equal_approx(material.normal_scale,source.normal_scale) and is_equal_approx(material.metallic,source.metallic),id+": factory preserves authored metal and normal amplitude")
				if seen.has(token) or material.roughness_texture==null:continue
				seen[token]=true
				var image:=material.roughness_texture.get_image()
				if image.is_compressed():image.decompress()
				image.resize(32,32,Image.INTERPOLATE_BILINEAR)
				var mean:=0.0
				for y in range(32):
					for x in range(32):
						var p:=image.get_pixel(x,y)
						mean+=p.g if material.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN else p.r
				expect(absf(mean/1024.0*material.roughness-float(entry.get("roughness",0)))<.025,id+": effective roughness")
		expect(seen.has("Local_ForgedIron") and seen.has("Local_WorkingSteel"),id+": dark supports and metal fittings")
		expect(seen.has("Local_SatinSteel" if id=="condenser" else "Local_CoatedCabinet"),id+": process tube / coated tank finish")
		model.free()
	print("COOLING_FINISH_TEST: %d checks, %d failures"%[checks,failures]);quit(1 if failures else 0)
