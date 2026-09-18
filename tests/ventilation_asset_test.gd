extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("rudimentary_ventilation")
	var other:=Factory.create("rudimentary_ventilation")
	expect(model.has_method("sync_drive"),"Salvaged ventilation selected by default")
	var previous:=16000
	for level in ["near","medium","far"]:
		var total:=0
		var surfaces:=0
		for group in ["Steel","VentilationCrank","VentilationPinion","VentilationCoupling","MountedEngine"]:
			var part:MeshInstance3D=model.find_child(group+"_"+level,true,false)
			expect(part!=null,"LOD assembly "+group+" "+level)
			if part==null: continue
			expect(part.mesh==other.find_child(str(part.name),true,false).mesh,"Shared mesh "+group)
			total+=part.mesh.get_faces().size()/3; surfaces+=part.mesh.get_surface_count()
			var local:Transform3D=part.transform
			if group!="Steel": local=part.get_parent().transform*local
			var bounds:AABB=local*part.get_aabb()
			expect(bounds.position.x>=-3.001 and bounds.end.x<=3.001 and bounds.position.z>=-3.001 and bounds.end.z<=3.001 and bounds.position.y>=-.001 and bounds.end.y<4,"Assembly bounds "+group)
			expect(part.visibility_range_begin==Factory.RANGES["Steel_"+level].x and part.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Synchronized LOD "+group)
			for s in range(part.mesh.get_surface_count()):
				var mat:StandardMaterial3D=part.get_active_material(s)
				expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque surface")
				for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
					if tex!=null: expect(tex.get_image().has_mipmaps(),"Texture mipmaps retained")
		expect(total<previous and total<{"near":16000,"medium":8000,"far":4000}[level],"Budget includes ALL assemblies "+level); previous=total
		expect(surfaces<=9,"At most legacy 9 surfaces including engine "+level)
		print(level," all assemblies: ",total," triangles, ",surfaces," surfaces")
		# Empty docking volume must remain unobstructed above its mounting shoes.
		var body:MeshInstance3D=model.find_child("Steel_"+level,true,false)
		var faces:PackedVector3Array=body.mesh.get_faces()
		for z in [1.40,1.67,1.94]:
			var blocked:=false
			for i in range(0,faces.size(),3):
				var hit=Geometry3D.ray_intersects_triangle(Vector3(2.65,.85,z),Vector3.LEFT,faces[i],faces[i+1],faces[i+2])
				if hit!=null and Vector3(2.65,.85,z).distance_to(hit)<1.35: blocked=true; break
			expect(not blocked,"Engine bay is empty "+str(z)+" "+level)
	var coupling:Node3D=model.find_child("DriveCoupling",true,false)
	var output:Node3D=model.find_child("EngineOutput",true,false)
	expect(coupling!=null and output!=null,"Engine interface anchors")
	if coupling!=null and output!=null: expect(coupling.position.distance_to(output.position)<.03,"Installed engine aligns with drive coupling")
	expect(model.find_child("EngineMount",true,false)!=null,"Future motor mounting anchor")
	var crank:Node3D=model.find_child("VentilationCrank",true,false)
	expect(crank.position.distance_to(Vector3(2.52,1.22,0))<.001,"Existing human-scale crank pivot preserved")
	model.sync_drive(1.0)
	expect(is_equal_approx(model.find_child("VentilationPinion",true,false).rotation.x,-1.5),"Counter-rotating 1.5x gear ratio")
	expect(is_equal_approx(model.find_child("VentilationCoupling",true,false).rotation.x,1.),"Coupling phase")
	expect(not model.find_child("MountedEngine",true,false).visible,"Engine bay starts empty")
	expect(not model.is_processing(),"No per-frame model controller")
	model.free(); other.free()
	print("VENTILATION_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
