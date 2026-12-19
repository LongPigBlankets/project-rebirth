extends SceneTree
const Factory=preload("res://scripts/boiler_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var model:=Factory.create(); var other:=Factory.create(); var previous:=100000
	for level in ["near","medium","far"]:
		var mesh:MeshInstance3D=model.find_child("Boiler_"+level,true,false)
		expect(mesh!=null,"Boiler LOD "+level)
		var tris:int=mesh.mesh.get_faces().size()/3
		expect(tris<previous and tris< {"near":14000,"medium":8500,"far":5000}[level],"Decreasing bounded LODs"); previous=tris
		expect(mesh.mesh==other.find_child(mesh.name,true,false).mesh,"Shared geometry")
		expect(mesh.mesh.get_surface_count()<=8,"At most eight draw surfaces")
		var aabb:=mesh.mesh.get_aabb()
		expect(aabb.position.x>=-3 and aabb.end.x<=3 and aabb.position.z>=-2 and aabb.end.z<=2,"Within original 6x4m footprint")
		expect(aabb.position.y>=-.001 and aabb.end.y<=4,"Grounded and below original collider top")
		for i in range(mesh.mesh.get_surface_count()):
			var mat:StandardMaterial3D=mesh.get_active_material(i)
			expect(mat==other.find_child(mesh.name,true,false).get_active_material(i),"Shared materials")
			expect(mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED,"Opaque rendering")
			if mat.albedo_texture!=null: expect(mat.albedo_texture.get_image().has_mipmaps(),"Mipmapped texture")
		expect(mesh.visibility_range_end==40 if level=="near" else mesh.visibility_range_begin==40 if level=="medium" else mesh.visibility_range_begin==100,"Engine LOD range")
	for id in ["Cold_control","Hot_control"]:
		var marker:Node3D=model.find_child(id,true,false)
		expect(marker!=null and marker.position.y>=.85 and marker.position.y<=1.4,"Reachable handwheel "+id)
	expect(model.find_children("*","Light3D",true,false).is_empty(),"No added live lights")
	model.free(); other.free()
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("boiler",Vector2i(20,20),0,true)
	expect(b!=null and b.worker_capacity()==2 and b.work_tiles().size()==2,"Original boiler and two work slots")
	if b==null: quit(1); return
	w.stock.water=2; w.stock.coal=1; w.stock.hot_water=0
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.health=6; w.settlers.append(s)
	s.position=Definitions.tile_center(b.work_tiles()[0]); expect(w.assign(s,"Work",b.id),"Worker assignment")
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	for i in range(479): w._production_tick(b)
	expect(b.batches==0,"No early output")
	w._production_tick(b)
	expect(b.batches==1,"Original eight-hour production cycle")
	expect(w.stock.water==0 and w.stock.coal==0,"Original input quantities")
	var output:=0.0
	for pile in w.ground_goods:
		if pile.good=="hot_water": output+=pile.quantity
	expect(output==0 and w.stock.hot_water==0 and b.inventory_buffers.hot_water==2,"Two hot water, not steam or electrical power")
	print("BOILER_ASSET_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
