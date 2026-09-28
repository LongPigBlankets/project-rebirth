extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
const Model=preload("res://scripts/cooling_model.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func relative(node:Node3D,top:Node3D) -> Transform3D:
	var result:=node.transform; var parent:=node.get_parent()
	while parent!=null and parent!=top:
		if parent is Node3D: result=parent.transform*result
		parent=parent.get_parent()
	return result
func _init() -> void:
	var model:=Factory.create("cooling"); var other:=Factory.create("cooling")
	expect(model!=null and model.has_method("sync_cooling"),"New cooler is default")
	if not model.has_method("sync_cooling"): quit(1); return
	expect(model.parts.size()==7,"Rig groups intact")
	var previous:=16000
	for lod in ["near","medium","far"]:
		var tris:=0; var surfaces:=0
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if not str(mesh.name).ends_with("_"+lod): continue
			tris+=mesh.mesh.get_faces().size()/3; surfaces+=mesh.mesh.get_surface_count()
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"Shared mesh "+str(mesh.name))
			if str(mesh.name).begins_with("CoolingSpray"):
				expect(mesh.visibility_range_end==32 and mesh.cast_shadow==0,"Spray culled at 32m without shadows")
			else:
				expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+lod].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+lod].y,"Renderer LOD")
				for index in range(mesh.mesh.get_surface_count()):
					var material:StandardMaterial3D=mesh.get_active_material(index)
					for texture in [material.albedo_texture,material.normal_texture,material.roughness_texture]:
						if texture!=null: expect(texture.get_image().has_mipmaps(),"Shared texture retains mipmaps")
		expect(tris<previous and tris<{"near":16000,"medium":8000,"far":4000}[lod],"Total assembly LOD budget"); previous=tris
		expect(surfaces<=(13 if "--finish-study" in OS.get_cmdline_user_args() else 11),"Bounded surfaces")
		print("COOLING ",lod,": ",tris," triangles, ",surfaces," surfaces")
	for sample in range(33):
		var p:=float(sample)/32
		model.sync_cooling(p,0,true,true,true,true)
		expect(model.spraying==(p>=.18 and p<.78),"Spray only over active middle zone")
		var position:Vector3=model.parts.CoolingBar.position
		var pump:Vector3=model.parts.PumpPiston.position
		model.sync_cooling(p,0,false,true,true,true)
		expect(not model.spraying and model.parts.CoolingBar.position==position and model.parts.PumpPiston.position==pump,"Stopped batch freezes machinery and shuts water")
		other.sync_cooling(p,0,false,true,true,true)
		expect(other.parts.PumpPiston.position==pump,"Reloaded presentation restores pump pose")
		var fits:=true
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			if not str(mesh.name).ends_with("_near"): continue
			for vertex in mesh.mesh.get_faces():
				var v:Vector3=relative(mesh,model)*vertex
				if absf(v.x)>3.001 or absf(v.z)>3.001 or v.y<-.001 or v.y>=4:
					fits=false
		expect(fits,"All moving parts remain within footprint at "+str(p))
	model.sync_cooling(.5,0,true,true,false)
	expect(not model.spraying,"No reserved Water means no spray")
	model.sync_cooling(0,0,true,true,true)
	expect(model.parts.CoolingBar.position==Model.INLET,"Exact Casting handoff")
	model.sync_cooling(1,0,true,true,true)
	expect(model.parts.CoolingBar.position==Model.OUTLET and model.bar_material.emission_energy_multiplier==0,"Cooled bar reaches output")
	for p in [null,NAN,INF,-1,99,"bad"]:
		model.sync_cooling(p,null,false,false,false,false)
		expect(not model.spraying and not model.parts.CoolingBar.visible,"Null-safe inactive model")
	expect(not model.is_processing() and model.find_children("*","Light3D",true,false).is_empty(),"No frame loop or extra lights")
	expect(model.find_children("*","GPUParticles3D",true,false).is_empty(),"No fluid or particle simulation")
	for id in ["casting","steel"]: expect(is_equal_approx(model.find_child("Port_"+id,true,false).position.y,.8),"Preserved port height")
	model.free(); other.free()
	print("COOLING_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
