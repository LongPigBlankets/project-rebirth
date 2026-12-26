extends SceneTree
const Factory=preload("res://scripts/steel_factory.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## Rebuilt in December 2026 from the salvage parts. Their own tests hold their triangle counts, heights and distances:
## carbon_asset_test, process_chamber_asset_test, ventilation_asset_test and large_exhaust_asset_test.
const REBUILT:=["heat_source","carbon_feeder","process_chamber","rudimentary_ventilation","exhaust_tower","exhaust_chimneys","casting_mould","cooling","furnace"]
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
			if kind not in REBUILT: expect(triangles<previous and triangles<{"near":16000,"medium":8000,"far":4000}[level],kind+" bounded decreasing LODs"); previous=triangles
			if kind not in REBUILT: expect(mesh.mesh.get_surface_count()<=6,kind+" bounded surfaces")
			var bounds:AABB=mesh.transform*mesh.get_aabb(); var half:Vector2=Vector2(DataSchema.vector2i_value(def.footprint,Vector2i.ONE))*Definitions.TILE_SIZE*.5
			expect(bounds.position.x>=-half.x-.001 and bounds.end.x<=half.x+.001 and bounds.position.z>=-half.y-.001 and bounds.end.z<=half.y+.001,kind+" fits footprint")
			if kind not in REBUILT: expect(bounds.position.y>=-.001 and bounds.end.y<(8.0 if kind=="exhaust_tower" else 4.0),kind+" fits selection collider")
			if kind not in REBUILT: expect(mesh.visibility_range_begin==Factory.RANGES[str(mesh.name)].x and mesh.visibility_range_end==Factory.RANGES[str(mesh.name)].y,kind+" engine managed LOD")
			for i in range(mesh.mesh.get_surface_count()):
				var mat:StandardMaterial3D=mesh.get_active_material(i)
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
		model.free(); other.free()
	print("STEEL_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
