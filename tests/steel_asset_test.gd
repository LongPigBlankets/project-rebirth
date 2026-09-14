extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	for kind in Factory.SUPPORTED:
		var model:=Factory.create(kind); var other:=Factory.create(kind); var previous:=100000
		var def:Dictionary=Definitions.BUILDING_TYPES[kind]
		for level in ["near","medium","far"]:
			var mesh:=model.find_child("Steel_"+level,true,false) as MeshInstance3D
			expect(mesh!=null,kind+" named LOD"); if mesh==null: continue
			var copy:=other.find_child(str(mesh.name),true,false) as MeshInstance3D
			expect(mesh.mesh==copy.mesh,kind+" shared geometry")
			var triangles:int=mesh.mesh.get_faces().size()/3
			print(kind," ",level," triangles=",triangles," surfaces=",mesh.mesh.get_surface_count())
			expect(triangles<previous and triangles<{"near":16000,"medium":8000,"far":4000}[level],kind+" bounded decreasing LODs"); previous=triangles
			expect(mesh.mesh.get_surface_count()<=6,kind+" at most six surfaces")
			var bounds:AABB=mesh.transform*mesh.get_aabb(); var half:Vector2=Vector2(DataSchema.vector2i_value(def.footprint,Vector2i.ONE))*Definitions.TILE_SIZE*.5
			expect(bounds.position.x>=-half.x-.001 and bounds.end.x<=half.x+.001 and bounds.position.z>=-half.y-.001 and bounds.end.z<=half.y+.001,kind+" fits footprint")
			expect(bounds.position.y>=-.001 and bounds.end.y<(9.0 if kind=="furnace" else 8.0 if kind=="exhaust_tower" else 12.0 if kind=="exhaust_chimneys" else 4.0),kind+" fits selection collider")
			expect(mesh.visibility_range_begin==Factory.RANGES[str(mesh.name)].x and mesh.visibility_range_end==Factory.RANGES[str(mesh.name)].y,kind+" engine managed LOD")
			for i in range(mesh.mesh.get_surface_count()):
				var mat:StandardMaterial3D=mesh.get_active_material(i)
				if kind=="exhaust_chimneys":
					expect(mat.resource_name.begins_with("Chimney_"),"No legacy masonry or rusty materials on clean chimneys")
					if mat.resource_name=="Chimney_PolishedSteel":
						expect(mat.metallic>.7 and mat.roughness<.4,"Polished steel PBR properties preserved")
						expect(mat.albedo_texture==null,"No rusty albedo texture rebound to silver metal")
					if mat.resource_name=="Chimney_RimSoot":
						expect(mat.albedo_texture!=null and mat.roughness_texture!=null,"Smoky fade has baked colour and roughness")
						if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Chimney soot retains mipmaps")
				expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,kind+" opaque surfaces")
				if mat.resource_name=="Steelworks_Masonry":
					expect(mat==Factory.brick_material(),kind+" shared masonry")
					expect(mat.albedo_texture.get_image().has_mipmaps(),kind+" retained texture mipmaps")
		for turn in range(4):
			var b:=BuildingData.new(); b.kind=kind; b.tile=Vector2i(40,30); b.quarter_turns=turn
			model.rotation.y=-turn*PI*.5
			for port in Modules.ports(b):
				var anchor:Node3D=model.find_child("Port_"+str(port.id),true,false)
				expect(anchor!=null,kind+" connector anchor "+str(port.id)); if anchor==null: continue
				var point:Vector3=model.transform*anchor.position
				var expected:Vector3=Definitions.tile_center(port.cell)-b.world_position()+Vector3(port.direction.x,0,port.direction.y)
				expect(Vector2(point.x,point.z).distance_to(Vector2(expected.x,expected.z))<.002,kind+" rotated connector aligns catalogue")
		if kind=="exhaust_chimneys":
			var left:Node3D=model.find_child("StackMouth_left",true,false)
			var center:Node3D=model.find_child("StackMouth_center",true,false)
			var right:Node3D=model.find_child("StackMouth_right",true,false)
			expect(left!=null and center!=null and right!=null,"Three separate chimney mouths")
			if left!=null and center!=null and right!=null:
				expect(left.position.y>9 and left.position.y<center.position.y and center.position.y<right.position.y,"Chimneys ascend left to right")
				expect(is_equal_approx(left.position.z,center.position.z) and is_equal_approx(right.position.z,center.position.z),"New stacks aligned in one row")
			expect(model.find_children("*","Light3D",true,false).is_empty(),"No additional runtime lights")
		if kind=="rudimentary_ventilation":
			expect(model.find_child("VentilationCrank",true,false)!=null and model.find_child("MountedEngine",true,false)!=null,"Runtime animation hooks preserved")
			for level in ["near","medium","far"]:
				var total:int=model.find_child("Steel_"+level,true,false).mesh.get_faces().size()/3
				for group in ["VentilationCrank","MountedEngine"]:
					var part:MeshInstance3D=model.find_child(group+"_"+level,true,false)
					expect(part!=null,"Dynamic assembly LOD "+group); if part==null: continue
					total+=part.mesh.get_faces().size()/3
					expect(part.mesh==other.find_child(str(part.name),true,false).mesh,"Dynamic mesh shared")
					expect(part.visibility_range_begin==Factory.RANGES["Steel_"+level].x and part.visibility_range_end==Factory.RANGES["Steel_"+level].y,"Dynamic LOD range synchronized")
				expect(total<{"near":16000,"medium":8000,"far":4000}[level],"Budget includes crank and engine")
		model.free(); other.free()
	print("STEEL_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
