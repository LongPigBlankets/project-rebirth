extends SceneTree
## Inspect the staged power models through the real runtime material factory.
const Factory=preload("res://scripts/power_factory.gd")
const Tokens=preload("res://scripts/style_tokens.gd")
const IDS=["piston_chamber","shaft_corner","shaft_tee","shaft_cross","steam_engine","steam_turbine","supercritical_turbine","supercritical_co2_turbine"]
var failures:Array[String]=[]
var checked:=0
func expect(ok:bool,message:String) -> void:
	checked+=1
	if not ok: failures.append(message); push_error(message)
func _init() -> void:
	var ids=OS.get_cmdline_user_args()
	if ids.is_empty():ids=IDS
	for id in ids:
		if id not in IDS:
			expect(false,"Unknown power asset: "+id)
			continue
		var model:Node3D=load("res://assets/buildings/power/"+id+".glb").instantiate()
		Factory.configure(model,"power")
		var seen:Dictionary={}
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			for i in range(mesh.mesh.get_surface_count()):
				var source:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
				var token:=Tokens.token_for(source.resource_name)
				var entry:=Tokens.material(token)
				if not bool(entry.get("preserve_finish",false)):continue
				var material:=mesh.get_surface_override_material(i) as StandardMaterial3D
				expect(material!=null,id+": finish override")
				if material==null:continue
				expect(material.albedo_texture!=null and material.normal_texture!=null and material.roughness_texture!=null,id+": portable maps for "+token)
				expect(is_equal_approx(material.normal_scale,source.normal_scale),id+": authored normal strength for "+token)
				expect(is_equal_approx(material.metallic,source.metallic),id+": metallic factor for "+token)
				if token=="Local_CleanEnamel":
					expect(material.albedo_color.is_equal_approx(Tokens.paint("power")),id+": power burgundy tint")
				if seen.has(token) or material.roughness_texture==null:continue
				seen[token]=true
				var image:=material.roughness_texture.get_image()
				if image.is_compressed():image.decompress()
				image.resize(32,32,Image.INTERPOLATE_BILINEAR)
				var mean:=0.0
				for y in range(32):
					for x in range(32):
						var pixel:=image.get_pixel(x,y)
						mean+=pixel.g if material.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN else pixel.r
				mean=mean/1024.0*material.roughness
				expect(absf(mean-float(entry.roughness))<.025,id+": effective roughness for "+token)
		expect(seen.size()>=(1 if id in IDS.slice(0,5) else 2),id+": distinct component finishes")
		if id in IDS.slice(0,4):
			expect(seen.has("Local_ForgedIron") and not seen.has("Local_WorkingSteel"),id+": shared dark iron")
		if id=="supercritical_turbine":
			expect(seen.has("Local_FineConcrete") and seen.has("Local_InsulationLagging"),id+": concrete and insulation are distinct finish roles")
		if id=="supercritical_co2_turbine":
			expect(seen.has("Local_FineConcrete") and seen.has("Local_CleanEnamel"),id+": concrete foundation and painted power enclosures")
		model.free()
	print("POWER_FINISH_TEST: %d checks, %d failures"%[checked,failures.size()])
	quit(0 if failures.is_empty() else 1)
