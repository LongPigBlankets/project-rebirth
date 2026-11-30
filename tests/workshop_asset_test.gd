extends SceneTree
const Factory=preload("res://scripts/workshop_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var material:Material
	for kind in Factory.MODELS:
		var model:=Factory.create(kind); var second:=Factory.create(kind)
		var modular:=model.find_child("Socket_west_south",true,false)!=null
		var prefix:String="rudimentary_workshop" if kind=="workshop" else "workshop"
		var previous:=100000
		for level in ["near","medium","far"]:
			var mesh:=model.find_child(prefix+"_"+level,true,false) as MeshInstance3D
			expect(mesh!=null,"Named mesh: "+prefix+" "+level)
			if mesh==null: continue
			var copy:=second.find_child(str(mesh.name),true,false) as MeshInstance3D
			expect(copy.mesh==mesh.mesh,"Instances share mesh")
			var triangles:=0
			var surfaces:=0
			for part in model.find_children("*","MeshInstance3D",true,false):
				if str(part.name).ends_with("_"+level):triangles+=part.mesh.get_faces().size()/3;surfaces+=part.mesh.get_surface_count()
			print("WORKSHOP_LOD ",prefix," ",level," triangles=",triangles," surfaces=",mesh.mesh.get_surface_count())
			expect(triangles<previous and triangles< {"near":30000,"medium":7000,"far":3500}[level],"Decreasing LOD triangle budget")
			previous=triangles
			expect(surfaces<= (14 if modular and "--finish-study" in OS.get_cmdline_user_args() else 5 if kind=="advanced_workshop" or "--finish-study" in OS.get_cmdline_user_args() else 4),"Bounded material count including the hot grate")
			var bounds: AABB=mesh.transform*mesh.get_aabb()
			expect(bounds.position.x>=-4 and bounds.end.x<=4 and bounds.position.z>=-4 and bounds.end.z<=4,"Fits 8m footprint")
			expect(bounds.position.y>=-0.001 and bounds.end.y<=4,"Grounded and inside selection collider")
			var range_:Vector2=Factory.RANGES[level]
			var hot_grate_found:=false
			expect(mesh.visibility_range_begin==range_.x and mesh.visibility_range_end==range_.y,"Automatic LOD ranges")
			expect(mesh.visibility_range_fade_mode==GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED,"Opaque LOD transition")
			for i in range(mesh.mesh.get_surface_count()):
				var active:=mesh.get_active_material(i) as StandardMaterial3D
				var vertices:PackedVector3Array=mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]
				if not modular and (active.resource_name=="Workshop_Reclaimed_Roof" or active.resource_name.ends_with("ReclaimedSheet")):
					var front:=Vector2.ZERO; var back:=Vector2.ZERO
					for vertex in vertices:
						var point:Vector3=mesh.transform*vertex
						if point.z>3.5: front+=Vector2(point.y,1)
						if point.z< -3.5: back+=Vector2(point.y,1)
					expect(front.y>0 and back.y>0 and back.x/back.y-front.x/front.y>1.3,"Both roofs visibly slope down toward entrance")
				if active.resource_name=="Workshop_Brick" and kind=="advanced_workshop":
					var high_wall:=false; var left_only:=true
					for vertex in vertices:
						var point:Vector3=mesh.transform*vertex
						if point.y>2.3:
							high_wall=true
							left_only=left_only and point.x< -3.2
					expect(high_wall and left_only,"Full height brick wall is only on entrance-left side")
				expect(active.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque materials")
				if active.resource_name=="Workshop_Hot_Grate":
					hot_grate_found=true
					expect(kind=="advanced_workshop" and active.emission_enabled and active.emission.r>active.emission.b,"Only improved workshop has glowing grate")
				if active.resource_name!="Workshop_Timber" and active.albedo_texture==null:
					expect(active.albedo_color.r<0.7 and active.albedo_color.g<0.7 and active.albedo_color.b<0.7,"Metal/brick/roof pigment survives export")
				if active.resource_name.ends_with("ForgedIron") or active.resource_name.ends_with("ReclaimedSheet") or active.resource_name.ends_with("AbrasiveStone"):
					for texture in [active.albedo_texture,active.normal_texture,active.roughness_texture]:
						expect(texture!=null and texture.get_image().has_mipmaps(),"New finish has mipmapped PBR channels")
					if active.resource_name.ends_with("AbrasiveStone"): expect(is_zero_approx(active.metallic),"Grinding stone is nonmetallic")
				if active.resource_name!="Workshop_Timber": continue
				if material==null: material=active
				expect(active==material and active==copy.get_active_material(i),"Shared timber across tiers, LODs and instances")
				expect(active.vertex_color_use_as_albedo,"Per-board variation enabled")
				var colors:PackedColorArray=mesh.mesh.surface_get_arrays(i)[Mesh.ARRAY_COLOR]
				expect(not colors.is_empty(),"Board variation survives glTF export")
				for texture in [active.albedo_texture,active.normal_texture,active.roughness_texture]:
					expect(texture!=null and texture.get_image().has_mipmaps(),"Shared PBR maps with mipmaps")
			expect(hot_grate_found==(kind=="advanced_workshop"),"Grate exists at every improved LOD and no rudimentary LOD")
		model.free(); second.free()
	expect(material!=null,"Timber found")
	print("WORKSHOP_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
