extends SceneTree
const Cargo := preload("res://scripts/cargo_visual.gd")
const Crate := preload("res://scripts/freight_crate.gd")
var failures := 0

func expect(ok: bool,label: String) -> void:
	if not ok:
		failures += 1
		push_error(label)

func _init() -> void: run.call_deferred()

func run() -> void:
	expect(Cargo.load_plan({"water":60,"scrap":0},8,60).is_empty(),"Unrelated and spent cargo are skipped")
	for pair in [[1,2],[22,2],[23,4],[37,4],[38,6],[52,6],[53,8],[60,8],[61,8]]:
		expect(Cargo.load_plan({"scrap":pair[0]},8,60).size()==pair[1],"Quarter load for %d units"%pair[0])
	var mixed:=Cargo.load_plan({"wood":5,"scrap":5,"scrap@2":10},8,20)
	expect(mixed.count("wood")==2 and mixed.count("scrap")==6,"Grades share their proportional allocation")
	expect(Cargo.load_plan({"wood":1,"plastic":2,"medicine":3},8,20)==["medicine","plastic"],"Largest loads take scarce slots")

	for good in Cargo.MODELS:
		expect(Definitions.GOODS.has(good),"Registered good: "+good)
		var model:=Cargo.create(good,2)
		expect(model.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,"Correct loose prop for "+good)
		var mesh:MeshInstance3D=model.find_children("*","MeshInstance3D",true,false)[0]
		var bounds: AABB = model.get_child(0).transform*mesh.get_aabb()
		expect(bounds.position.y>=-0.01 and bounds.position.y<=0.01,good+" rests on the deck")
		if good=="leather":
			expect(absf(bounds.size.x*bounds.size.z-2*0.51227*0.48)<0.001,"Double hide area")
			expect(absf(bounds.size.y-0.11678)<0.001,"Unchanged hide thickness")
		else:
			expect(bounds.position.x>=-0.27 and bounds.end.x<=0.27 and bounds.position.z>=-0.25 and bounds.end.z<=0.25,good+" fits a slot")
		model.free()
	check_containers()
	check_leather()
	for good in ["bottles","blunt_weapons"]:
		var ground:=Node3D.new()
		Cargo.pile(ground,good,21)
		var positions: Array[Vector3] = []
		for item in ground.get_children():
			expect(item.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,good+" lies loose")
			expect(is_zero_approx(item.position.y) and item.position not in positions,good+" spreads across the ground")
			positions.append(item.position)
		expect(positions.size()==3,good+" shows three loose loads")
		ground.free()
		for kind in Cargo.BEDS:
			var vehicle:=Node3D.new()
			Cargo.update_vehicle(vehicle,{"vehicle_kind":kind,"cargo":{good:1}})
			var load_item:=vehicle.get_node("Cargo").get_child(0)
			expect(load_item.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,kind+" carries loose "+good)
			vehicle.free()
	var pickup:=Node3D.new()
	Cargo.update_vehicle(pickup,{"vehicle_kind":"pickup","cargo":{"diesel":10,"diesel@2":10}})
	var cans:=pickup.get_node("Cargo")
	expect(cans.get_child(0).get_child(0).scene_file_path==Cargo.STALE_DIESEL.resource_path,"G1 uses the stale can")
	expect(cans.get_child(1).get_child(0).scene_file_path==Cargo.MODELS.diesel.resource_path,"Fresh diesel keeps its clean can")
	for step in 4:
		Cargo.update_vehicle(pickup,{"vehicle_kind":"pickup","cargo":{"slag":15*(step+1)}})
		expect(pickup.get_node("Cargo").get_child(0).scene_file_path==Cargo.SLAG_LOADS[step].resource_path,"Slag heap matches fill level")
	pickup.free()

	var loose:=Node3D.new()
	Cargo.pile(loose,"scrap",21)
	expect(loose.get_child_count()==3,"Large scrap piles show three loads")
	for item in loose.get_children():
		expect(is_zero_approx(item.position.y) and item.get_child(0).scene_file_path==Cargo.MODELS.scrap.resource_path,"Scrap spreads across the ground")
	var scrap:MeshInstance3D=loose.find_children("*","MeshInstance3D",true,false)[0]
	var radius:=0.0
	for vertex in scrap.mesh.get_faces():
		radius=maxf(radius,Vector2(vertex.x,vertex.z).length())
	expect(radius<0.25,"The scrap fits a deck slot at every rotation")
	loose.free()

	check_bed("pickup",8,Rect2(-0.55,0.36,1.10,2.08),0.832)
	check_bed("lorry",88,Rect2(-1.15,-3.63,2.30,11.58),1.49)
	check_bed("cart",4,Rect2(-0.65,-0.15,1.30,1.30),1.275)
	var pile:=Node3D.new()
	Cargo.pile(pile,"medicine",21)
	expect(pile.get_child_count()==3 and is_equal_approx(pile.get_child(2).position.y,Crate.SIZE.y),"Third crate stacks on the first two")
	pile.free()
	print("FREIGHT_CRATE_TESTS: %d failures"%failures)
	quit(1 if failures else 0)

func check_leather() -> void:
	for kind in Cargo.BEDS:
		var vehicle:=Node3D.new()
		var bed:Dictionary=Cargo.BEDS[kind]
		var cart:={"vehicle_kind":kind,"cargo":{}}
		cart.cargo.leather=Cargo.Carts.capacity(cart)
		Cargo.update_vehicle(vehicle,cart)
		var width:float=bed.columns*0.55*(0.6 if kind=="wheelbarrow" else 1.0)
		var start:float=bed.first-bed.spacing/2
		var deck:=Rect2(-width/2,start,width,bed.rows*bed.spacing)
		var placed:Array[AABB]=[]
		for item in vehicle.get_node("Cargo").get_children():
			var mesh:MeshInstance3D=item.find_children("*","MeshInstance3D",true,false)[0]
			var box:AABB=item.transform*mesh.get_aabb()
			var area:=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
			expect(deck.encloses(area),kind+" hides fit on deck")
			for other in placed: expect(not box.intersects(other),kind+" hide stacks do not overlap")
			placed.append(box)
		expect(placed.size()==bed.rows*bed.columns,kind+" keeps the full leather load")
		vehicle.free()

func check_containers() -> void:
	var held:=Cargo.create("bottles")
	var pair:Node3D=held.get_child(0)
	var bottle:MeshInstance3D=pair.get_node("Bottle")
	var tub:MeshInstance3D=pair.get_node("Tub")
	var size:Vector3=(bottle.transform*bottle.get_aabb()).merge(tub.transform*tub.get_aabb()).size
	expect(size.distance_to(Vector3(0.515,0.4041,0.3538)*0.7)<0.001,"Handheld containers are 30% smaller")
	held.free()

	var vehicle:=Node3D.new()
	var cart:={"vehicle_kind":"lorry","cargo":{"bottles":50},"id":7}
	Cargo.update_vehicle(vehicle,cart)
	var first:Transform3D=vehicle.get_node("Cargo").get_child(0).get_child(0).transform
	cart.cargo.bottles=200
	Cargo.update_vehicle(vehicle,cart)
	var loads:=vehicle.get_node("Cargo").get_children()
	expect(first.is_equal_approx(loads[0].get_child(0).transform),"Adding cargo preserves container placement")
	var tipped:=0
	for item in loads:
		expect(item.get_child_count()==2,"Two pairs per slot")
		var used:Array[AABB]=[]
		for packed in item.get_children():
			bottle=packed.get_node("Bottle")
			tub=packed.get_node("Tub")
			if not is_zero_approx(bottle.rotation.x): tipped+=1
			for part in [bottle,tub]:
				var box:AABB=packed.transform*part.transform*part.get_aabb()
				expect(absf(box.position.y)<0.001,"Each container rests on the deck")
				expect(box.position.x>=-0.271 and box.end.x<=0.271 and box.position.z>=-0.251 and box.end.z<=0.251,"Containers stay within their slots")
				for other in used: expect(not box.intersects(other),"Packed pieces do not intersect")
				used.append(box)
	expect(tipped>0 and tipped<2*loads.size(),"Full load mixes upright and fallen bottles")
	vehicle.free()

func check_bed(kind:String,slots:int,bed:Rect2,floor_y:float) -> void:
	var vehicle:=Node3D.new()
	var cart:={"vehicle_kind":kind,"cargo":{}}
	cart.cargo.scrap=Cargo.Carts.capacity(cart)
	Cargo.update_vehicle(vehicle,cart)
	var crates:=vehicle.get_node("Cargo")
	expect(crates.get_child_count()==slots,kind+" full bed")
	var placed:Array[Rect2]=[]
	var footprint:=Vector2(Crate.SIZE.x,Crate.SIZE.z)
	for crate in crates.get_children():
		var p:Vector3=crate.position
		var area:=Rect2(Vector2(p.x,p.z)-footprint/2,footprint)
		expect(bed.encloses(area) and absf(p.y-floor_y)<0.005,kind+" within bed on deck")
		for other in placed: expect(not other.intersects(area),kind+" loads stand clear of each other")
		placed.append(area)
	cart.cargo.scrap-=1
	Cargo.update_vehicle(vehicle,cart)
	expect(vehicle.get_node("Cargo")==crates,kind+" keeps unchanged display")
	cart.broken=true
	Cargo.update_vehicle(vehicle,cart)
	expect(not vehicle.has_node("Cargo"),kind+" wreck has no visible load")
	vehicle.free()
