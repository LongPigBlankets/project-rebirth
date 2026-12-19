extends SceneTree

const Menu = preload("res://scripts/build_catalog.gd")
const Factory = preload("res://scripts/power_factory.gd")
const Modules = preload("res://scripts/industrial_modules.gd")
var failures := 0
var checks := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void:
	run.call_deferred()

func check_store(kind: String, grade: int, size: Vector2i, height: float) -> void:
	var menu := Menu.grouped_buildings()
	expect(menu.storage.count(kind)==1,"Frozen Storage in Storage")
	for key in menu:
		if key!="storage": expect(kind not in menu[key],"No duplicate in "+key)
	var w := WorldState.new()
	w.research.cheat_unlock_all = true
	w.rebuild_navigation()
	var store := Factory.create(kind)
	root.add_child(store)
	var envelope := AABB(Vector3(-size.x,0,-size.y),Vector3(2*size.x,height,2*size.y)).grow(.002)
	var row := preload("res://scripts/module_routes.gd").row(kind)
	expect(row.grade==grade and row.tech_level==grade+3,"Grade and technology")
	expect(store.scene_file_path==row.asset,"Matching imported scene")
	for level in ["near","medium","far"]:
		var count := 0
		for mesh in store.find_children("*_"+level,"MeshInstance3D",true,false):
			var box: AABB = mesh.global_transform * mesh.get_aabb()
			expect(envelope.encloses(box),"Footprint "+mesh.name)
			expect(mesh.visibility_range_begin=={"near":0,"medium":40,"far":100}[level],"Detail range "+mesh.name)
			for i in mesh.mesh.get_surface_count():
				count += mesh.mesh.surface_get_array_index_len(i)/3
		expect(count>0 and count<={"near":16000,"medium":4000,"far":1600}[level],"Detail budget "+level)
	var pose := store.get_node("ModulePose")
	pose.sync(.083,"idle",.083)
	var groups := ["Fan0","Fan1","Compressor0","Compressor1"] if grade==1 else ["Fan0","Fan1","Fan2","Fan3"]
	for group in groups:
		var part: Node3D = store.get_node(group)
		expect(part.transform.basis.is_equal_approx(Basis.IDENTITY)==(group=="Compressor1"),"Duty plus standby "+group)
	pose.sync(0,"disabled",0)
	for group in groups:
		expect(store.get_node(group).rotation.is_zero_approx(),"Disabled "+group)
	for turn in 4:
		var b := w.place_building(kind,Vector2i(20+turn*14,40),turn,true)
		expect(b!=null,"Placement "+str(turn))
		if b==null: continue
		expect(b.footprint()==(size if turn%2==0 else Vector2i(size.y,size.x)),"Rotated footprint")
		store.position = b.world_position()
		store.rotation.y = -turn*PI*.5
		var ports := Modules.ports(b)
		expect(ports.size()==2,"Inlet and outlet")
		for p in ports:
			for good in ["frozen_fish","frozen_meat","frozen_vegetables","frozen_fruit","frozen_starches","frozen_cooked_food"]:
				expect(good in p.carries,kind+" "+p.id+" accepts "+good)
			expect("frozen_raw_food" not in p.carries,"Retired frozen stock excluded")
			var marker := store.get_node("Port_"+str(p.id)) as Node3D
			expect(marker.global_position.distance_to(p.position)<.001,"Port matches rotated edge "+p.id)
			expect(p.transport=="palletized" and is_equal_approx(p.height,.8),"Pallet height")
		expect(b.entrance_tile()==Definitions.world_tile(store.to_global(Vector3(size.x-1,0,size.y+1))),"Southeast stair access")
		var entries := b.entry_tiles()
		expect(entries.size()==grade+2,"Personnel entrance and one approach per loading bay")
		for i in range(grade+1):
			var local := Vector3(-size.x+3+i*4,0,size.y+1)
			expect(entries[i+1]==Definitions.world_tile(store.to_global(local)),"Rotated loading door "+str(i))
		for t in entries: expect(w.walkable(t),"Walkable dock approach")
		var copy := BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
		expect(copy.kind==kind and copy.quarter_turns==turn and copy.entry_tiles()==b.entry_tiles(),"Save round trip")
	for good in w.Construction.cost(kind): w.stock[good]=w.Construction.cost(kind)[good]
	var site := w.place_building(kind,Vector2i(40,65),0)
	expect(site!=null and site.under_construction,"Paid construction")
	store.free()

func run() -> void:
	check_store("frozen_storage_g1",1,Vector2i(6,5),12.2)
	check_store("frozen_storage_g2",2,Vector2i(8,7),17.0)
	print("FROZEN_STORAGE_TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
