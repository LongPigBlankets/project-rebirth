extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("process_chamber")
	var other:=Factory.create("process_chamber")
	expect(model.has_method("sync_state"),"Industrial chamber is default")
	expect(model.find_child("CarbonAdapter_near",true,false)==null,"No obsolete adapter over new pipe")
	for id in ["ExhaustOutlet","ExhaustControl","LidControl","CarbonRoundInlet"]:
		expect(model.find_child(id,true,false)!=null,"Named functional anchor "+id)
	expect(model.find_child("ExhaustControl",true,false).position.y<1.3,"Reachable exhaust control")
	expect(model.find_child("LidControl",true,false).position.y<1.3,"Reachable lid control")
	var previous:=16000
	for level in ["near","medium","far"]:
		var total:=0; var surfaces:=0
		for group in ["Steel","ChamberLid","ChamberHot"]:
			var mesh:MeshInstance3D=model.find_child(group+"_"+level,true,false)
			expect(mesh!=null,"Assembly exists: "+group+" "+level)
			if mesh==null: continue
			total+=mesh.mesh.get_faces().size()/3; surfaces+=mesh.mesh.get_surface_count()
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"Shared mesh")
			expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+level].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Engine-managed LOD")
			for s in range(mesh.mesh.get_surface_count()):
				var material:StandardMaterial3D=mesh.get_active_material(s)
				expect(material.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque surface")
				for tex in [material.albedo_texture,material.normal_texture,material.roughness_texture]:
					if tex!=null: expect(tex.get_image().has_mipmaps(),"Retained mipmaps")
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"No per-instance material geometry copies")
		expect(total<previous and total<{"near":16000,"medium":8000,"far":4000}[level],"Whole-asset decreasing budget"); previous=total
		expect(surfaces==9,"Nine surfaces maximum, no particles or lights")
		var body:MeshInstance3D=model.find_child("Steel_"+level,true,false)
		var faces:PackedVector3Array=body.mesh.get_faces()
		var plugged:=false; var exhaust_vertices:=0
		for v in faces:
			if v.y>3.8: exhaust_vertices+=1
		for i in range(0,faces.size(),3):
			var hit=Geometry3D.ray_intersects_triangle(Vector3(2.05,4.0,-2.05),Vector3.DOWN,faces[i],faces[i+1],faces[i+2])
			if hit!=null and hit.y>3.1: plugged=true
		expect(exhaust_vertices>0 and not plugged,"Exhaust is an open bore, not a capped cylinder")
		plugged=false
		for i in range(0,faces.size(),3):
			var hit=Geometry3D.ray_intersects_triangle(Vector3(0,1.2,-5.02),Vector3.BACK,faces[i],faces[i+1],faces[i+2])
			if hit!=null and hit.z< -4.8: plugged=true
		expect(not plugged,"Open narrow powder mating connection")
		print("CHAMBER ",level," ",total," triangles / ",surfaces," surfaces")
	model.sync_state(true,false,false)
	var lid:Node3D=model.find_child("ChamberLid",true,false)
	var hot:Node3D=model.find_child("ChamberHot",true,false)
	expect(lid.rotation.x<0 and not hot.visible,"Cold idle chamber opens for access without glow")
	for mesh in model.find_children("*","MeshInstance3D",true,false):
		var t:Transform3D=mesh.transform
		if mesh.get_parent()!=model: t=mesh.get_parent().transform*t
		# Check actual transformed vertices, not conservative rotated AABB corners.
		var fits:=true
		for point in mesh.mesh.get_faces():
			var v:Vector3=t*point
			if absf(v.x)>5.001 or absf(v.z)>5.001 or v.y<-.001 or v.y>=4: fits=false
		expect(fits,"Open/closed geometry fits footprint and selection height")
	model.sync_state(true,true,false)
	expect(is_zero_approx(lid.rotation.x) and hot.visible,"Processing closes lid and shows contained heat")
	model.sync_state(true,false,true)
	expect(is_zero_approx(lid.rotation.x) and hot.visible,"Buffered molten metal stays covered")
	model.sync_state(false,true,true)
	expect(not hot.visible and is_zero_approx(lid.rotation.x),"Unavailable building does not glow")
	expect(not model.is_processing(),"No per-frame model script")
	expect(model.find_children("*","Light3D",true,false).is_empty(),"No extra dynamic lights")
	model.free(); other.free()
	print("PROCESS_CHAMBER_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
