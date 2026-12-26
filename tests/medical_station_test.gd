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
	w.stock.medicine = 10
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
	if kind=="medical_station": expect(not w.support.visit(w,other,b,"medical"),"One bed at the improvised station")
	patient.position = Definitions.tile_center(patient.need_target)
	patient.path.clear()
	w.support.service(w,patient,3600)
	expect(patient.inside_building==b.id and w.stock.medicine==9,kind+" patient goes inside and uses one Medicine")
	expect(w.support.building_tick(w,b) and b.status=="Healing 1 patient",kind+" treatment status")
	expect(patient.combat.hp==87.5,kind+" lead and assistant treatment")
	w.support.service(w,patient,3600)
	expect(patient.combat.hp==100 and patient.need_task.is_empty() and patient.inside_building<0 and w.stock.medicine==9,kind+" patient discharged")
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

## One Medicine for each settler treated, up to the grade's daily limit.
func limits(kind: String, daily: int) -> void:
	var w := fixture()
	w.stock.medicine = daily+3
	var b := w.place_building(kind,Vector2i(40,40),0,true)
	expect(Definitions.care_limit(kind)==daily and Definitions.care_beds(kind)==daily/5,"%s treats %d a day"%[kind,daily])
	if b==null: return
	var medic := person(w,Vector2i(30,35))
	expect(w.assign(medic,"Work",b.id),kind+" medic")
	medic.position = Definitions.tile_center(medic.work_tile)
	medic.path.clear()
	var treated := 0
	var inside := []
	for i in daily+2:
		var s := person(w,Vector2i(30,55))
		s.combat.hp = 95
		if not w.support.visit(w,s,b,"medical"):
			# Beds are full. Discharge everyone and try again.
			expect(inside.size()==Definitions.care_beds(kind) or treated==daily,kind+" refuses only without a bed or allowance")
			for p in inside:
				w.support.service(w,p,3600)
				expect(p.need_task.is_empty() and p.combat.hp==100,kind+" discharge")
				w.settlers.erase(p) # They walk off; the test does not advance movement.
			inside.clear()
			if not w.support.visit(w,s,b,"medical"):
				w.settlers.erase(s)
				continue
		s.position = Definitions.tile_center(s.need_target)
		s.path.clear()
		w.support.service(w,s,1)
		expect(s.inside_building==b.id,kind+" admits the patient")
		treated += 1
		inside.append(s)
	expect(treated==daily and w.stock.medicine==3 and w.support.treated_today(w,b)==daily,"%s stops at %d patients and Medicine used, was %d"%[kind,daily,treated])
	for p in inside:
		w.support.service(w,p,3600)
		w.settlers.erase(p)
	var late := person(w,Vector2i(30,55))
	late.combat.hp = 50
	expect(w.support.care_block(w,b,late).begins_with("Daily limit"),kind+" explains the limit")
	w.elapsed += 86400
	expect(w.support.visit(w,late,b,"medical"),kind+" takes patients again next day")

func shortage() -> void:
	var w := fixture()
	w.stock.medicine = 1
	var b := w.place_building("medical_station_g2",Vector2i(40,40),0,true)
	var medic := person(w,Vector2i(30,35))
	w.assign(medic,"Work",b.id)
	medic.position = Definitions.tile_center(medic.work_tile)
	medic.path.clear()
	var a := person(w,Vector2i(44,53))
	var c := person(w,Vector2i(46,53))
	a.combat.hp = 20
	c.combat.hp = 20
	expect(w.support.visit(w,a,b,"medical") and not w.support.visit(w,c,b,"medical"),"One Medicine is promised to one patient")
	expect(w.support.care_block(w,b,c)=="Needs Medicine in Storage","Shortage is explained")
	a.position = Definitions.tile_center(a.need_target)
	a.path.clear()
	w.support.service(w,a,60)
	expect(w.stock.medicine==0 and a.combat.hp>20,"Care starts")
	# A save keeps the patient in bed. An interrupted patient returns free that day.
	var path := "res://test-results/clinic.json"
	expect(w.save_to(path)==OK,"Save clinic")
	var loaded := WorldState.load_from(path)
	var saved: SettlerData = loaded.get_settler(a.id)
	var clinic = loaded.get_building(b.id)
	expect(saved.need_task=="medical" and saved.inside_building==b.id and loaded.support.treated_today(loaded,clinic)==1,"Patient and daily count survive a save")
	w.support.finish(w,a)
	expect(a.inside_building<0 and w.walkable(Definitions.world_tile(a.position)),"Interrupted patient leaves the clinic")
	expect(w.support.visit(w,a,b,"medical"),"Same patient returns the same day")
	a.position = Definitions.tile_center(a.need_target)
	a.path.clear()
	w.support.service(w,a,60)
	expect(w.support.treated_today(w,b)==1 and w.stock.medicine==0,"The return visit uses nothing")

## Patients find the clinic, share its beds and walk off without help.
func whole_visit() -> void:
	var w := fixture()
	w.stock.medicine = 20
	w.elapsed = 8*3600.0
	var b := w.place_building("medical_station_g2",Vector2i(40,40),0,true)
	for i in 2:
		var medic := person(w,Vector2i(30+i,35))
		medic.skills.medical = 1
		w.assign(medic,"Work",b.id)
	var hurt := []
	for i in 8:
		var s := person(w,Vector2i(32+2*i,56))
		s.combat.hp = 60
		hurt.append(s)
	for s in w.settlers:
		s.food_seconds = 86400
		s.water_seconds = 86400
	w.needs_enabled = true
	var busiest := 0
	expect(w.set_recipe(b,Definitions.BUILDING_TYPES[b.kind].allowed_recipes[0]) or b.current_recipe.begins_with("order_medicine"),"The clinic also makes Medicine")
	for i in 360:
		w.advance(Definitions.TICK)
		busiest = maxi(busiest,w.support.patients(w,b).filter(func(s): return s.inside_building==b.id).size())
	expect(hurt.all(func(s): return s.combat.hp==100 and s.inside_building<0 and s.need_task!="medical"),"Eight patients are healed and leave, %d were not"%hurt.filter(func(s): return s.combat.hp<100).size())
	expect(busiest>1 and busiest<=5,"Several patients share the clinic, at most %d"%busiest)
	expect(w.stock.medicine==12 and w.support.treated_today(w,b)==8,"One Medicine each")
	expect(WorldState.Skills.hours(w.settlers[0],"medical")>0,"Medics practise on patients")
	expect(hurt.all(func(s): return Definitions.world_tile(s.position) not in b.entry_tiles()),"Healed settlers leave the doors clear")

func _init() -> void:
	run.call_deferred()

func run() -> void:
	for kind in Definitions.MEDICAL_STATIONS:
		expect(Menu.grouped_buildings().amenities.count(kind)==1,kind+" listed in Amenities")
		construction(kind)
		for turn in 4: care(kind,turn)
	limits("medical_station",5)
	limits("medical_station_g2",25)
	limits("medical_station_g3",150)
	shortage()
	whole_visit()
	print("MEDICAL_STATION_TEST: %d checks, %d failures" % [checks,failures])
	quit(1 if failures else 0)
