extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=preload("res://scripts/retort_factory.gd").create()
	var previous:=20000
	for lod in ["near","medium","far"]:
		var mesh:MeshInstance3D=model.find_child("Steel_"+lod,true,false)
		expect(mesh!=null,"Three exported LODs"); if mesh==null: continue
		var triangles:int=mesh.mesh.get_faces().size()/3
		expect(triangles<previous and triangles<{"near":16000,"medium":8000,"far":4000}[lod],"Decreasing bounded mesh "+lod); previous=triangles
		var bounds:AABB=mesh.transform*mesh.get_aabb()
		expect(bounds.position.x>=-4.06 and bounds.end.x<=4.06 and bounds.position.z>=-3 and bounds.end.z<=3,"8x6m envelope "+lod)
		expect(bounds.position.y>=-.001 and bounds.end.y<5,"Grounded, under 5m "+lod)
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.get_active_material(i)
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque material")
			if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Mipmapped copper and masonry")
			if mat.resource_name=="Retort_HammeredCopper":
				expect(mat.albedo_texture!=null and mat.normal_texture!=null and mat.roughness_texture!=null,"Copper has colour, relief and roughness maps")
	var outlet:Node3D=model.find_child("Port_gas_out",true,false)
	expect(outlet!=null and outlet.position.is_equal_approx(Vector3(4,.45,0)),"Single low connector 45cm above ground")
	expect(model.find_children("Port_*","Node3D",true,false).size()==1,"No unintended connection sockets")
	var neck:Node3D=model.find_child("Retort_top_neck",true,false)
	expect(neck!=null and neck.position.y>4,"Neck emerges at vessel crown")
	var charge:Node3D=model.find_child("Retort_charge",true,false)
	expect(charge!=null and charge.position.z>1.7 and charge.position.y<3,"Charging moved to front hatch; no top lid")
	model.free()
	print("RETORT_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
