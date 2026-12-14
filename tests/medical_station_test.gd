extends SceneTree

const Menu = preload("res://scripts/build_catalog.gd")
const View = preload("res://scripts/defence_view.gd")
var failures := 0
var checks := 0

func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok:
		failures += 1
		push_error(label)

func person(w: WorldState, tile: Vector2i) -> SettlerData:
	var s := SettlerData.new()
	s.id = w.next_id
	w.next_id += 1
	s.position = Definitions.tile_center(tile)
	w.settlers.append(s)
	return s

func fixture() -> WorldState:
	var w := WorldState.new()
	w.research.cheat_unlock_all = true
	w.needs_enabled = false
	w.rebuild_navigation()
	return w

func check_shelter(shell: MeshInstance3D) -> void:
	# A ray down the centre of the entrance must hit terrain, with brickwork on three sides.
	var triangles := shell.mesh.get_faces()
	for point in [Vector3(0,0,1.25),Vector3(-2.62,0,0),Vector3(2.62,0,0),Vector3(0,0,-1.56)]:
		var hit := false
		for i in range(0,triangles.size(),3):
			if Geometry3D.segment_intersects_triangle(point+Vector3.UP*.68,point-Vector3.UP*.05,triangles[i],triangles[i+1],triangles[i+2])!=null:
				hit = true
				break
		expect(hit==(point.z!=1.25),"Exposed ground at entrance and continuous wall base "+str(point))

func check_ambulance(truck: Node3D) -> void:
	var original := preload("res://assets/vehicles/pickups/pickup_regular.glb").instantiate() as Node3D
	root.add_child(original)
	for tier in ["near","medium","far"]:
		var bounds: Array[AABB] = []
		for vehicle in [original, truck]:
			var box := AABB(vehicle.global_position,Vector3.ZERO)
			for part in vehicle.find_children("*_"+tier,"MeshInstance3D",true,false):
				box = box.merge(part.global_transform*part.get_aabb())
			bounds.append(box)
		expect(absf(bounds[0].size.z-4.864)<.01,"Original pickup length "+tier)
		expect(absf(bounds[1].size.z-1.30*bounds[0].size.z)<.01,"Long ambulance "+tier)
		expect(absf(bounds[1].end.z-truck.position.z-bounds[0].end.z)<.005,"Extension exclusively at rear "+tier)
		expect(absf(bounds[1].size.x-bounds[0].size.x)<.005,"Original width "+tier)
		expect(absf(bounds[1].size.y-2.997)<.025,"Unchanged ambulance height "+tier)
		expect(bounds[1].position.z+4.26>2.6,"Unloading space behind ambulance "+tier)
	for wheel in ["Wheel_FL","Wheel_FR","Wheel_RL","Wheel_RR"]:
		var a := original.find_child(wheel,true,false) as Node3D
		var b := truck.find_child(wheel,true,false) as Node3D
		expect(b.transform.basis.is_equal_approx(a.transform.basis),"Round wheels "+wheel)
		expect(b.position.is_equal_approx(a.position),"Axle position "+wheel)
	original.free()

func check_model(b: BuildingData) -> void:
	var row: Dictionary = Definitions.BUILDING_TYPES[b.kind]
	var visual := Node3D.new()
	root.add_child(visual)
	View.build(null,visual,b,2*row.footprint[0],2*row.footprint[1])
	var model := visual.get_child(0) as Node3D
	expect(model.scene_file_path==row.asset,b.kind+" scene")
	var limit := Vector3(row.footprint[0],row.hit_height,row.footprint[1])
	var plot := AABB(Vector3(-limit.x,0,-limit.z),Vector3(2*limit.x,limit.y,2*limit.z))
	for level in ["near","medium","far"]:
		var shell := model.find_child("MedicalG*_"+level,true,false) as MeshInstance3D
		expect(shell!=null and plot.grow(.001).encloses(shell.get_aabb()),b.kind+" fits "+level)
		if shell!=null:
			if b.kind=="medical_station": check_shelter(shell)
			expect(shell.mesh.get_surface_count()<=2 and absf(shell.get_aabb().position.y)<.001,"Grounded "+level)
	var truck := model.get_node_or_null("PickupAmbulance") as Node3D
	expect((truck!=null)==(b.kind=="medical_station_g3"),"Only G3 has an ambulance")
	if truck!=null:
		expect(truck.get_node("Pickup").scene_file_path.ends_with("/pickup_regular.glb"),"Uses regular pickup")
		expect(truck.get_node("PatientCompartment").scene_file_path.ends_with("ambulance_kit.glb"),"Fitted conversion")
		check_ambulance(truck)
		# Between painted lines, below the lighting strip and clear of the rear transfer aisle.
		var bay := AABB(Vector3(4.74,.118,-1.705),Vector3(2.8,3.22,6.65))
		for mesh in truck.find_children("*","MeshInstance3D",true,false):
			expect(bay.encloses(mesh.global_transform*mesh.get_aabb()),str(mesh.name)+" fits ambulance bay")
			expect(mesh.visibility_range_begin>0 or mesh.visibility_range_end>0,"Vehicle detail ranges")
	visual.free()

func care(kind: String, turn: int) -> void:
	var w := fixture()
	var b := w.place_building(kind,Vector2i(40,40),turn,true)
	expect(b!=null,kind+" rotation "+str(turn))
	if b==null: return
	if turn==0: check_model(b)
	var entries := b.entry_tiles()
	var rect := Rect2i(b.tile,b.footprint())
	expect(b.entrance_tile()==entries[0],kind+" public entrance")
	for t in entries:
		expect(w.walkable(t) and not rect.has_point(t) and rect.grow(1).has_point(t),kind+" door approach")
		expect(t not in b.work_tiles(),kind+" staff clear of entrances")
	if kind=="medical_station_g3":
		var lane := Vector3(3,0,6).rotated(Vector3.UP,-turn*PI/2)
		expect(entries.size()==3 and entries[1]==Definitions.world_tile(b.world_position()+lane),"Direct stretcher entrance")
		var transfer := Vector3(9,0,-2).rotated(Vector3.UP,-turn*PI/2)
		expect(entries[2]==Definitions.world_tile(b.world_position()+transfer),"Side transfer approach")
		person(w,entries[0]) # A visitor blocks the lobby.
	for i in 2:
		var medic := person(w,Vector2i(30+i,35))
		expect(w.assign(medic,"Work",b.id),kind+" accepts staff")
		medic.position = Definitions.tile_center(medic.work_tile)
		medic.path.clear()
		medic.skills.medical = 1
	var patient := person(w,Vector2i(44,53))
	patient.combat.hp = 50
	w.needs_enabled = true
	w.support.auto_visit(w,patient)
	expect(patient.need_task=="medical" and patient.combat.service_building==b.id,kind+" automatic visit")
	if kind=="medical_station_g3": expect(patient.need_target==entries[1],"Stretcher approach available with lobby occupied")
	var other := person(w,Vector2i(40,52))
	expect(not w.support.visit(w,other,b,"medical"),kind+" single patient")
	patient.position = Definitions.tile_center(patient.need_target)
	patient.path.clear()
	expect(w.support.building_tick(w,b) and b.status=="Healing patient",kind+" treatment status")
	w.support.service(w,patient,3600)
	expect(patient.combat.hp==87.5,kind+" lead and assistant treatment")
	w.support.service(w,patient,3600)
	expect(patient.combat.hp==100 and patient.need_task.is_empty(),kind+" patient discharged")
	if kind=="medical_station_g3":
		person(w,entries[1])
		expect(w.support.visit(w,other,b,"medical") and other.need_target==entries[2],"Side access when both front doors are occupied")
	var saved := BuildingData.from_dict(b.to_dict())
	expect(saved.kind==kind and saved.entry_tiles()==entries,kind+" saved entrances")

func construction(kind: String) -> void:
	var w := fixture()
	for good in w.Construction.cost(kind):
		w.stock[good] = w.Construction.cost(kind)[good]
	var b := w.place_building(kind,Vector2i(40,40),0)
	expect(b!=null and b.under_construction,kind+" paid placement")
	if b==null: return
	var patient := person(w,Vector2i(40,53))
	expect(not w.support.visit(w,patient,b,"medical"),kind+" closed during construction")
	for i in 2:
		var worker := person(w,Vector2i(30+i,35))
		expect(w.assign(worker,"Work",b.id),kind+" construction crew")
		worker.path.clear()
		worker.position = Definitions.tile_center(worker.work_tile)
	w.Construction.tick(w,b,w.Construction.duration(kind))
	expect(not b.under_construction and b.worker_capacity()==2,kind+" completed")
	expect(w.support.visit(w,patient,b,"medical"),kind+" manual visit")

func _init() -> void:
	run.call_deferred()

func run() -> void:
	for kind in Definitions.MEDICAL_STATIONS:
		expect(Menu.grouped_buildings().amenities.count(kind)==1,kind+" listed in Amenities")
		construction(kind)
		for turn in 4: care(kind,turn)
	print("MEDICAL_STATION_TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
