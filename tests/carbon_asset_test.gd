extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create("carbon_feeder")
	var other:=Factory.create("carbon_feeder")
	expect(model.has_method("sync_work"),"New carbon model is default")
	var previous:=16000
	for level in ["near","medium","far"]:
		var tris:=0; var surfaces:=0
		for group in ["Steel","CarbonLoaderCrank","CarbonGrinderCrank","CarbonMillPinion"]:
			var mesh:MeshInstance3D=model.find_child(group+"_"+level,true,false)
			expect(mesh!=null,"Named assembly "+group+" "+level)
			if mesh==null: continue
			expect(mesh.mesh==other.find_child(str(mesh.name),true,false).mesh,"Shared mesh")
			tris+=mesh.mesh.get_faces().size()/3; surfaces+=mesh.mesh.get_surface_count()
			var transform:=mesh.transform
			if group!="Steel": transform=mesh.get_parent().transform*transform
			var bounds:AABB=transform*mesh.get_aabb()
			expect(bounds.position.x>=-3.001 and bounds.end.x<=3.001 and bounds.position.z>=-3.001 and bounds.end.z<=3.001 and bounds.position.y>=-.001 and bounds.end.y<4,"Whole assembly fits footprint")
			expect(mesh.visibility_range_begin==Factory.RANGES["Steel_"+level].x and mesh.visibility_range_end==Factory.RANGES["Steel_"+level].y,"LOD range")
			for s in range(mesh.mesh.get_surface_count()):
				var mat:StandardMaterial3D=mesh.get_active_material(s)
				expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
				if mat.resource_name=="Carbon_WornIron": expect(mat.albedo_texture==load("res://assets/buildings/steelworks/ventilation/ventilation_salvaged_Pilot_Steelworks_Iron_color.png"),"Shared ventilation albedo resource")
				for tex in [mat.albedo_texture,mat.normal_texture,mat.roughness_texture]:
					if tex!=null: expect(tex.get_image().has_mipmaps(),"Mipmaps retained")
		expect(tris<previous and tris<{"near":16000,"medium":8000,"far":4000}[level],"All-assembly triangle budget"); previous=tris
		expect(surfaces==8,"Eight surfaces including both drives")
		print("Carbon ",level,": ",tris," triangles / ",surfaces," surfaces")
		# Powder mouth is circular, narrow, and has no solid plug at its coupling.
		var body:MeshInstance3D=model.find_child("Steel_"+level,true,false)
		var faces:PackedVector3Array=body.mesh.get_faces()
		var plugged:=false; var radius:=0.0; var outlet_vertices:=0
		for v in faces:
			if v.z>2.94:
				radius=maxf(radius,Vector2(v.x,v.y-1.2).length()); outlet_vertices+=1
		for i in range(0,faces.size(),3):
			var hit=Geometry3D.ray_intersects_triangle(Vector3(.032,1.20,3.02),Vector3.FORWARD,faces[i],faces[i+1],faces[i+2])
			if hit!=null and Vector3(.032,1.20,3.02).distance_to(hit)<.09: plugged=true
		expect(outlet_vertices>0 and radius<.101 and radius>.08,"Narrow round outlet at 1.2m")
		expect(not plugged,"Open powder coupling")
	var duration:=float(Definitions.recipe_for("carbon_feeder","carbon_coal").duration)
	model.sync_work(100,0,duration,1,true)
	var loader:Node3D=model.find_child("CarbonLoaderCrank",true,false)
	var crank:Node3D=model.find_child("CarbonGrinderCrank",true,false)
	expect(absf(loader.rotation.x)>0.1 and is_zero_approx(crank.rotation.x),"One worker loading phase")
	model.sync_work(duration*.5,0,duration,1,true)
	expect(absf(crank.rotation.x)>.01,"One worker grinding phase")
	expect(is_equal_approx(model.find_child("CarbonMillPinion",true,false).rotation.x,-crank.rotation.x),"Counter-rotating gear pair")
	var phase:float=crank.rotation.x
	model.sync_work(duration*.6,0,duration,0,false)
	expect(is_equal_approx(phase,crank.rotation.x),"No animation without work")
	expect(not model.is_processing(),"No per-frame model polling")
	expect(is_equal_approx(model.find_child("Port_carbon",true,false).position.y,1.2),"Carbon port height unchanged")
	var chamber:=Factory.create("process_chamber")
	expect(chamber.find_child("CarbonRoundInlet",true,false)!=null,"Chamber round adapter installed")
	for level in ["near","medium","far"]:
		var inlet:MeshInstance3D=chamber.find_child("CarbonAdapter_"+level,true,false)
		if chamber.has_method("sync_state"):
			expect(inlet==null,"Industrial chamber replaces the temporary adapter "+level)
			continue
		expect(inlet!=null and inlet.mesh.get_surface_count()==1,"Single-surface chamber adapter "+level)
		expect(inlet.mesh.get_faces().size()/3<500,"Small adapter budget")
		var total:int=inlet.mesh.get_faces().size()/3+chamber.find_child("Steel_"+level,true,false).mesh.get_faces().size()/3
		expect(total<{"near":16000,"medium":8000,"far":4000}[level],"Chamber budget includes adapter")
	model.free(); other.free(); chamber.free()
	print("CARBON_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
