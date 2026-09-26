extends SceneTree
## Integration regression: inspect exported map channels after real factory configuration.
const Factory=preload("res://scripts/workshop_factory.gd")
const Tokens=preload("res://scripts/style_tokens.gd")
var failures:Array[String]=[]
var report:Dictionary={}
func expect(ok:bool,message:String) -> void:
	if not ok: failures.append(message);push_error(message)
func _init() -> void:
	var model:Node3D=load("res://assets/buildings/machine_tool/machine_tool_g4.glb").instantiate()
	Factory.configure(model)
	var seen:Dictionary={}
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		for i in range(mesh.mesh.get_surface_count()):
			var source:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
			var token:=Tokens.token_for(source.resource_name)
			if not bool(Tokens.material(token).get("preserve_finish",false)): continue
			var material:=mesh.get_surface_override_material(i) as StandardMaterial3D
			expect(material!=null,"Factory supplies the finish override")
			if material==null: continue
			expect(is_equal_approx(material.roughness,source.roughness),"Factory preserves authored roughness factor for "+token)
			expect(material.roughness_texture!=null and material.normal_texture!=null and material.albedo_texture!=null,"All exported PBR maps survive for "+token)
			if seen.has(token):continue
			var image:=material.roughness_texture.get_image()
			if image.is_compressed():image.decompress()
			image.resize(32,32,Image.INTERPOLATE_BILINEAR)
			var mean:=0.0
			for y in range(32):
				for x in range(32):
					var color:=image.get_pixel(x,y)
					mean+=color.g if material.roughness_texture_channel==BaseMaterial3D.TEXTURE_CHANNEL_GREEN else color.r
			mean=mean/1024.0*material.roughness
			expect(absf(mean-float(Tokens.material(token).roughness))<.025,"Exported channel has expected effective roughness for "+token)
			seen[token]={"effective_mean_roughness":mean,"metallic":material.metallic,"normal_scale":material.normal_scale}
	expect(seen.size()==6,"Four metal finishes, clean enamel and concrete are present")
	expect(float(seen.get("Local_SheetGrey",{}).get("effective_mean_roughness",0))>.65,"Sheet metal remains rough after factory polishing")
	expect(float(seen.get("Local_PolishedMetal",{}).get("effective_mean_roughness",1))<.20,"Polished parts retain sharp reflections")
	# All three factory paths must preserve the authored normal amplitudes as well as roughness.
	for factory in [load("res://scripts/power_factory.gd"),load("res://scripts/retort_factory.gd")]:
		var copy:Node3D=load("res://assets/buildings/machine_tool/machine_tool_g4.glb").instantiate()
		factory.configure(copy)
		for mesh in copy.find_children("*","MeshInstance3D",true,false):
			for i in range(mesh.mesh.get_surface_count()):
				var original:=mesh.mesh.surface_get_material(i) as StandardMaterial3D
				if bool(Tokens.material(Tokens.token_for(original.resource_name)).get("preserve_finish",false)):
					var configured:=mesh.get_surface_override_material(i) as StandardMaterial3D
					expect(is_equal_approx(original.normal_scale,configured.normal_scale),"Factory preserves authored normal amplitude: "+original.resource_name)
		copy.free()
	Factory.configure(model)
	var probes:=model.find_children("*","ReflectionProbe",true,false)
	expect(probes.is_empty(),"Repeated configuration adds no per-building reflection probes")
	var lighting=load("res://scripts/lighting_controller.gd").new()
	var stage:=Node3D.new()
	var sun:=DirectionalLight3D.new();stage.add_child(sun)
	var environment:=Environment.new();lighting.configure(environment,sun)
	expect(lighting.sky_material.sky_cover!=null,"Shared reflection environment has a cloud texture")
	expect(environment.reflected_light_source==Environment.REFLECTION_SOURCE_SKY,"Reflections use the shared sky")
	expect(is_equal_approx(lighting.sky_material.sky_cover_modulate.a,.4),"Noon sky reflection features are enabled")
	lighting.update(0,1)
	expect(is_zero_approx(lighting.sky_material.sky_cover_modulate.a),"Daylight reflection features fade completely at night")
	lighting.update(5.5,1)
	expect(is_equal_approx(lighting.sky_material.sky_cover_modulate.a,.2),"Dawn fades reflection features smoothly")
	report={"passed":failures.is_empty(),"failures":failures,"finishes":seen,"reflection_probe_count":probes.size(),"reflection_environment":"shared procedural sky; daylight cover fades at night"}
	var args:=OS.get_cmdline_user_args()
	if args.size()>0:
		var f:=FileAccess.open(args[0],FileAccess.WRITE);f.store_string(JSON.stringify(report,"  "));f.close()
	print("MATERIAL_FINISH_TEST: ",JSON.stringify(report))
	model.free();stage.free();quit(0 if failures.is_empty() else 1)
