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
	for method in ["pickup","lorry","pipe","cart","wheelbarrow","settler","conveyor","building_connection"]:
		var allowed:bool=method in ["pickup","lorry","pipe"]
		expect(Definitions.can_transport("phosgene",method)==allowed,"Phosgene transport by "+method)
		if method in ["pickup","lorry","cart","wheelbarrow"]:
			var carrier:={"vehicle_kind":method,"cargo":{}}
			expect(Cargo.Carts.load_cargo(carrier,"phosgene",1)==int(allowed),"Phosgene loading on "+method)
	# Every catalogue good has a dedicated HUD texture. Utility flows and
	# inspection progress do not form items on the ground or the truck bed.
	var nonphysical:=["retort_gas","maintenance","compute","hot_water","steam","heat","electricity","mechanical_power","molten_glass","polluted_exhaust","toxic_exhaust","supercritical_co2"]
	var phases:Dictionary=preload("res://scripts/data/catalog.gd").document("production").rules.phases
	for good in Definitions.GOODS:
		expect(preload("res://scripts/good_icons.gd").installed(good)!=null,good+" installed HUD art")
		if good in phases:
			expect(Definitions.building_only(good),good+" is a local metal state")
			for method in ["settler","wheelbarrow","pickup","lorry"]:
				expect(not Definitions.can_transport(good,method),good+" stays off "+method)
			if good!="molten_hematite": nonphysical.append(good)
		var physical:bool=Cargo.supports(good) or good in Cargo.STANDALONE
		expect(physical==(good not in nonphysical),good+" physical representation")
		if good in Cargo.BOXED:
			expect(Cargo.Freight.SHAPES.get(good,"")=="",good+" has one truck packing rule")
	for good in ["tinned_goods", "books", "packaging", "dry_carbs", "paper", "cardboard", "ceramics", "welding_equipment", "integrated_electronics", "paint"]:
		expect(good in Cargo.MODELS and good in Cargo.BOXED, good+" has a loose model and protected freight")
		for method in ["pickup", "lorry"]:
			expect(Definitions.can_transport(good, method),good+" can travel by "+method)
			expect(not Cargo.load_plan({good: 1}, 8, 60, method=="lorry").is_empty(),good+" loads on "+method)
	for good in ["diamond", "luxury_goods"]:
		expect(good in Cargo.BOXED and good not in Cargo.MODELS,good+" uses a labelled freight crate")
		check_small_crates(good)
	expect("window" in Cargo.Joinery.WINDOWS,"Glazed windows travel upright on the frame racks")
	expect(Cargo.load_plan({"electricity":60,"scrap":0},8,60).is_empty(),"Unrelated and spent cargo are skipped")
	for pair in [[1,2],[22,2],[23,4],[37,4],[38,6],[52,6],[53,8],[60,8],[61,8]]:
		expect(Cargo.load_plan({"scrap":pair[0]},8,60).size()==pair[1],"Quarter load for %d units"%pair[0])
	var mixed:=Cargo.load_plan({"wood":5,"scrap":5,"scrap@2":10},8,20)
	expect(mixed.count("wood")==2 and mixed.count("scrap")==6,"Grades share their proportional allocation")
	expect(Cargo.load_plan({"wood":1,"salvaged_plastic":2,"medicine":3},8,20)==["medicine","salvaged_plastic"],"Largest loads take scarce slots")

	for good in Cargo.MODELS:
		expect(Definitions.GOODS.has(good),"Registered good: "+good)
		var model:=Cargo.create(good,1 if good=="air_gas" else 2)
		expect(model.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,"Correct loose prop for "+good)
		var mesh:MeshInstance3D=model.find_children("*","MeshInstance3D",true,false)[0]
		var scene:Node3D=model.get_child(0)
		var bounds: AABB = scene.transform*mesh.transform*mesh.get_aabb()
		for other in scene.find_children("*","MeshInstance3D",true,false):
			bounds=bounds.merge(scene.transform*other.transform*other.get_aabb())
		expect(bounds.position.y>=-0.01 and bounds.position.y<=0.01,good+" rests on the deck")
		if good=="silicon_wafer":
			expect(bounds.size.y<.04 and bounds.size.x>.28 and bounds.size.z>.28,"Three flat silicon wafers")
		if good=="chassis":
			# Paired cab and saloon shells occupy one full pickup bed.
			expect(bounds.size.is_equal_approx(Vector3(.663936,.79856,1.780144)),"Chassis retains its full-bed dimensions")
		elif good=="leather":
			expect(absf(bounds.size.x*bounds.size.z-2*0.51227*0.48)<0.001,"Double hide area")
			expect(absf(bounds.size.y-0.11678)<0.001,"Unchanged hide thickness")
		else:
			expect(bounds.position.x>=-0.27 and bounds.end.x<=0.27 and bounds.position.z>=-0.25 and bounds.end.z<=0.25,good+" fits a slot")
		model.free()
	for good in ["biowaste","perished_food"]:
		expect(SettlerData.new().can_carry(good),"Haul "+good)
	for good in ["wastewater","sludge","toxic_sludge","toxic_waste"]:
		expect(Cargo.Freight.SHAPES.get(good)=="drum",good+" has a sealed drum")
		expect(good in (Cargo.Freight.TANKER_LIQUIDS if good in ["toxic_sludge","toxic_waste"] else Cargo.Freight.ROAD_LIQUIDS),good+" uses the correct tanker")
	expect(Cargo.Freight.SHAPES.get("red_mud")=="drum" and "red_mud" in Cargo.Freight.TANKER_LIQUIDS,"Red Mud travels in drums and sealed tanks")
	for good in ["maintenance","compute"]:
		for method in ["settler","wheelbarrow","cart","pickup","lorry","conveyor","pipe"]:
			expect(not Definitions.can_transport(good,method),good+" is a service, unavailable to "+method)
	for stream in ["retort_gas","maintenance","compute","molten_glass","polluted_exhaust","supercritical_co2"]:
		expect(Definitions.building_only(stream) and not Cargo.Freight.needs_tank(stream),stream+" stays inside the process")
		expect(not Definitions.can_transport(stream,"cart") and not SettlerData.new().can_carry(stream),stream+" cannot be hauled")
	check_tyres()
	check_freight()
	check_liquids()
	check_containers()
	check_electrical()
	check_machinery()
	check_textiles()
	check_palletized_crates()
	check_staples()
	check_rebar()
	check_masonry()
	check_joinery()
	check_drop_sides()
	check_leather()
	for good in ["wood","bottles","melee_weapons"]+Cargo.Electrical.GROUND.keys():
		var ground:=Node3D.new()
		Cargo.pile(ground,good,21)
		var positions: Array[Vector3] = []
		for item in ground.get_children():
			expect(item.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,good+" lies loose")
			var height:=.369 if good=="wood" and positions.size()==2 else 0.
			expect(is_equal_approx(item.position.y,height) and item.position not in positions,good+" stacks on the ground")
			positions.append(item.position)
		expect(positions.size()==(2 if good=="transformer" else 3),good+" fits one ground tile")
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
	check_bed("cart",4,Rect2(-0.57,0.134,1.14,1.04),0.646)
	for good in Cargo.BOXED:
		if good=="thread": continue # Open spool box has its own pickup layout.
		if good in Cargo.MODELS:
			check_truck_cases(good)
			continue
		var held:=Cargo.create(good)
		check_label(held,good)
		held.free()
		var pile:=Node3D.new()
		Cargo.pile(pile,good,21)
		expect(pile.get_child_count()==3 and is_equal_approx(pile.get_child(2).position.y,Crate.SIZE.y*pile.get_child(0).scale.y),"Third crate stacks on the first two")
		check_label(pile.get_child(2),good)
		pile.free()
		for kind in Cargo.BEDS:
			if kind=="lorry": continue
			var carrier:=Node3D.new()
			Cargo.update_vehicle(carrier,{"vehicle_kind":kind,"cargo":{good:1}})
			var pack:=carrier.get_node("Cargo").get_child(0)
			if good.begins_with("frozen_"):
				expect(pack.scene_file_path==Crate.COOLER.resource_path and pack.get_child(-1).mesh.material==Crate.material(good),kind+" carries "+good+" in an insulated chest")
			else: check_label(pack,good)
			carrier.free()
	print("FREIGHT_CRATE_TESTS: %d failures"%failures)
	quit(1 if failures else 0)

func check_small_crates(good:String) -> void:
	var held:=Cargo.create(good)
	var size:=Vector3(.324,.252,.30)
	expect((held.scale*Crate.SIZE).is_equal_approx(size),good+" carried case size")
	held.free()
	var pile:=Node3D.new()
	Cargo.pile(pile,good,21)
	var left:Node3D=pile.get_child(0)
	var right:Node3D=pile.get_child(1)
	var gap:=right.position.x-left.position.x-size.x
	expect(gap>=0 and gap<.03 and is_equal_approx(pile.get_child(2).position.y,size.y),good+" tight, supported stack")
	pile.free()
	for kind in ["pickup","cart","wheelbarrow"]:
		var vehicle:=Node3D.new()
		var cart:={"vehicle_kind":kind,"cargo":{}}
		var deck:Rect2={"pickup":Rect2(-.55,.36,1.1,2.08),"cart":Rect2(-.57,.134,1.14,1.04),"wheelbarrow":Rect2(-.33,-.38,.66,.76)}[kind]
		for amount in [1,Cargo.Carts.capacity(cart)]:
			cart.cargo[good]=amount
			Cargo.update_vehicle(vehicle,cart)
			var placed:Array[Rect2]=[]
			for item:Node3D in vehicle.get_node("Cargo").get_children():
				expect((item.scale*Crate.SIZE).is_equal_approx(size),kind+" small case size")
				var area:=Rect2(item.position.x-size.x/2,item.position.z-size.z/2,size.x,size.z)
				expect(deck.encloses(area),kind+" small case within deck")
				for other in placed: expect(not area.intersects(other),kind+" cases do not overlap")
				placed.append(area)
			var full:int={"pickup":18,"cart":9,"wheelbarrow":4}[kind]
			expect(placed.size()==(1 if amount==1 else full),kind+" small case count")
		vehicle.free()

func check_label(crate:Node3D,good:String) -> void:
	expect(crate.get_meta("good")==good and good in Cargo.BOXED,good+" uses the freight crate")
	for level in Crate.LODS.size():
		var part:=crate.get_node_or_null("Lod%d"%level) as MeshInstance3D
		var labelled:=false
		if part:
			for surface in part.mesh.get_surface_count():
				if part.get_active_material(surface)==Crate.material(good): labelled=true
		expect(labelled,good+" correct poster at detail level %d"%level)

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
	var cart:={"vehicle_kind":"lorry","cargo":{"bottles":250},"id":7}
	Cargo.update_vehicle(vehicle,cart)
	var first:Transform3D=vehicle.get_node("Cargo").get_child(0).get_child(0).transform
	cart.cargo.bottles=1000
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
	cart.cargo.wood=Cargo.Carts.capacity(cart)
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
	cart.cargo.wood-=1
	Cargo.update_vehicle(vehicle,cart)
	expect(vehicle.get_node("Cargo")==crates,kind+" keeps unchanged display")
	cart.broken=true
	Cargo.update_vehicle(vehicle,cart)
	expect(not vehicle.has_node("Cargo"),kind+" wreck has no visible load")
	vehicle.free()

func check_flatbed_visibility(vehicle:Node3D, shown:bool) -> void:
	var truck:=vehicle.get_node("LorryVisual")
	for lod in ["near","medium","far"]:
		var platform:=truck.find_child("Trailer_"+lod,true,false) as MeshInstance3D
		expect(platform!=null and platform.visible==shown,"Flatbed visibility at "+lod)
		var wheel:=truck.find_child("Wheel_Trailer3_R_"+lod,true,false) as MeshInstance3D
		expect(wheel!=null and wheel.visible,"Rear wheels retained at "+lod)

func check_hopper_good(good: String, kind: String) -> void:
	var lorry:=kind=="lorry"
	var vehicle:=Node3D.new()
	if lorry:
		var truck:=preload("res://assets/vehicles/trailer_trucks/flatbed_regular.glb").instantiate() as Node3D
		truck.name="LorryVisual"
		truck.rotation.y=PI
		truck.position.z=-4.35
		vehicle.add_child(truck)
	var cart:={"vehicle_kind":kind,"cargo":{"wool":1}}
	Cargo.update_vehicle(vehicle,cart)
	if lorry: check_flatbed_visibility(vehicle,true)
	var capacity:=Cargo.Carts.capacity(cart)
	var previous:=0.0
	expect(Definitions.GOODS[good].transport_class=="bulk",good+" ships loose")
	for quarter in range(1,5):
		cart.cargo={good:1,good+"@2":roundi(capacity*quarter/4.0)-1}
		Cargo.update_vehicle(vehicle,cart)
		var cargo:=vehicle.get_node("Cargo")
		expect(not vehicle.has_node("DropSides"),good+" clears the ordinary side boards")
		expect(cargo.get_child_count()==(2 if lorry else 1),good+" load has no pallets")
		expect(cargo.has_node("OreHopper")==lorry,"Only lorries mount the hopper")
		var heap:=cargo.get_node("BulkHeap") as Node3D
		expect(heap.scene_file_path==Cargo.Freight.heap_path(good,kind,quarter),good+" fill matches payload")
		var mesh:MeshInstance3D=heap.find_children("*","MeshInstance3D",true,false)[0]
		var box:AABB=heap.transform*mesh.transform*mesh.get_aabb()
		var floor_y:float=Cargo.Freight.HOPPER_MOUNT_Y+.14 if lorry else Cargo.BEDS[kind].floor
		expect(absf(box.position.y-floor_y)<.002,good+" rests on floor")
		expect(box.end.y>previous,good+" rises with each load")
		previous=box.end.y
		if lorry:
			var body:=cargo.get_node("OreHopper") as Node3D
			var shell:MeshInstance3D=body.find_children("*","MeshInstance3D",true,false)[0]
			var bounds:AABB=body.transform*shell.transform*shell.get_aabb()
			check_flatbed_visibility(vehicle,false)
			expect(body.position==heap.position and absf(bounds.position.y-.279)<.003,"Direct-mount chassis clears the road")
			expect(absf(bounds.size.x-2.7775)<.003 and bounds.position.z>=-3.8 and bounds.end.z<=8.026,"Wider hopper fits the lorry")
			var base_half_width:=0.0
			var inside:=true
			for vertex in mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				var t:float=(vertex.y-.14)/1.48
				if absf(t)<.001: base_half_width=maxf(base_half_width,absf(vertex.x))
				if absf(vertex.x)>.858+.396*t or absf(vertex.z)>5.19+.35*t:
					inside=false
					break
			expect(absf(base_half_width-.848)<.002,good+" spreads across wider floor")
			expect(inside,good+" stays inside flared walls")
		else:
			expect(box.position.x>=-.8 and box.end.x<=.8 and box.position.z>=.36 and box.end.z<=2.44,"Loose cargo fits pickup bay")
	cart.cargo={}
	Cargo.update_vehicle(vehicle,cart)
	expect(not vehicle.has_node("Cargo"),"Empty truck removes loose cargo and hopper")
	if lorry: check_flatbed_visibility(vehicle,true)
	cart.cargo={good:1}
	Cargo.update_vehicle(vehicle,cart)
	expect(vehicle.has_node("Cargo/BulkHeap"),"One unit shows loose cargo")
	cart.cargo={"wool":1}
	Cargo.update_vehicle(vehicle,cart)
	expect(not vehicle.has_node("Cargo/OreHopper") and vehicle.has_node("DropSides")==lorry,"Wool restores normal sides")
	if lorry: check_flatbed_visibility(vehicle,true)
	cart.cargo={good:capacity}
	Cargo.update_vehicle(vehicle,cart)
	cart.broken=true
	Cargo.update_vehicle(vehicle,cart)
	expect(not vehicle.has_node("Cargo"),"Wreck removes loose cargo and hopper")
	if lorry: check_flatbed_visibility(vehicle,true)
	vehicle.free()

func check_truck_cases(good:String) -> void:
	var pile:=Node3D.new()
	Cargo.pile(pile,good,21)
	if good=="wood_ash":
		expect(pile.get_child_count()==1 and is_equal_approx(pile.get_child(0).scale.x,pow(21.,1./3.)),"Wood ash forms a single growing heap")
	elif good=="mining_equipment":
		expect(pile.get_child_count()==1,"One representative full-size rig per tile")
		var mesh:MeshInstance3D=pile.find_children("*","MeshInstance3D",true,false)[0]
		var bounds:=mesh.get_aabb()
		expect(absf(bounds.size.z-1.60)<.002 and bounds.size.x<1.06 and bounds.size.y<.86,"Loose rig fits its full-bed shipping case")
	else:
		expect(pile.get_child_count()==3,good+" three units on the ground")
	for item in pile.get_children():
		expect(item.position.y==0 and item.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,good+" stays loose on the ground")
	pile.free()
	for kind in ["cart","wheelbarrow","pickup"]:
		var vehicle:=Node3D.new()
		Cargo.update_vehicle(vehicle,{"vehicle_kind":kind,"cargo":{good:4}})
		for item in vehicle.get_node("Cargo").get_children():
			if kind=="pickup": check_label(item,good)
			else: expect(item.get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,kind+" carries individual "+good)
		vehicle.free()

func check_slab_load(kind:String) -> void:
	var vehicle:=Node3D.new()
	var cart:={"vehicle_kind":kind,"cargo":{"agricultural_waste":1}}
	Cargo.update_vehicle(vehicle,cart)
	var capacity:=Cargo.Carts.capacity(cart)
	var pickup:=kind=="pickup"
	for quarter in range(1,5):
		cart.cargo={"solid_biofuel@2":roundi(capacity*quarter/4.0)}
		Cargo.update_vehicle(vehicle,cart)
		expect(not vehicle.has_node("Cargo/OreHopper") and not vehicle.has_node("DropSides"),"Strapped slabs on the open deck")
		var stack:=vehicle.get_node("Cargo/SlabStacks") as Node3D
		expect(stack.scene_file_path==Cargo.Freight.heap_path("solid_biofuel",kind,quarter),"Stacked fill level")
		var mesh:MeshInstance3D=stack.find_children("*","MeshInstance3D",true,false)[0]
		var bounds:AABB=stack.transform*mesh.transform*mesh.get_aabb()
		expect(absf(bounds.position.y-Cargo.BEDS[kind].floor)<.002,"Bearers on the deck")
		expect(bounds.size.x<=(.94 if pickup else 2.30),"Clear of wheel wells and rails")
		expect(absf(bounds.size.y-(.085+.096*(quarter if pickup else 5)))<.003,"Pressed slab layers")
		expect(absf(bounds.size.z-(1.93 if pickup else (2*quarter-1)*1.344+1.212))<.012,"Strapped bays centred on the bed")
	vehicle.free()

func check_tank_paint(tank:Node3D, art:String) -> void:
	var mesh:MeshInstance3D=tank.find_children("*","MeshInstance3D",true,false)[0]
	var actual:={}
	for i in mesh.mesh.get_surface_count():
		var paint:=mesh.get_surface_override_material(i) as StandardMaterial3D
		if paint!=null:
			actual[mesh.mesh.surface_get_material(i).resource_name]=paint.albedo_color.to_html(false)
	var expected:Array=Cargo.Freight.TANK_COLOURS[art]
	expect(actual.get("tank_shell")==expected[0] and actual.get("tank_frame")==expected[1],art+" shell and frame match the poster palette")

func check_liquids() -> void:
	for good in ["milk","vinegar","carbonated_beverage","bottled_water","ultrapure_water"]:
		var bottle:=Cargo.create(good)
		var clear:=false
		var solid:=false
		for mesh in bottle.find_children("*","MeshInstance3D",true,false):
			for surface in mesh.mesh.get_surface_count():
				var mat:=mesh.get_active_material(surface) as StandardMaterial3D
				if mat.transparency==BaseMaterial3D.TRANSPARENCY_DISABLED: solid=true
				elif mat.albedo_color.a>0 and mat.albedo_color.a<.5: clear=true
		expect(clear and solid,good+" keeps a transparent wall over opaque contents")
		bottle.free()
	expect(not Cargo.Freight.needs_tank("hot_water") and Cargo.load_plan({"hot_water":100},88,1000,true).is_empty(),"No portable hot water")
	var vehicle:=Node3D.new()
	for good in Definitions.GOODS:
		var spec:Dictionary=Definitions.GOODS[good]
		if spec.transport_class not in ["liquid","gas"] and spec.category!="volume": continue
		if not Cargo.supports(good): continue
		var vessel:=Cargo.Freight.uses_vessel(good)
		var road:bool=good in Cargo.Freight.ROAD_LIQUIDS
		var scene:PackedScene=Cargo.Freight.TANK if vessel else Cargo.Freight.TOTE
		if road: scene=Cargo.Freight.ROAD_TANKER
		if good in Cargo.Freight.FILL: scene=Cargo.MODELS[good]
		for quarter in range(1,5):
			# Pipe-only gases have tank art, but cannot enter a playable lorry.
			# Exercise the tank builder directly so all palette and bounds checks still run.
			var fixture:Node3D
			var tanks:Array
			if "pipe_only" in spec.tags:
				var cart:={"vehicle_kind":"lorry","cargo":{}}
				expect(Cargo.Carts.load_cargo(cart,good,1)==0,good+" cannot be trucked")
				fixture=Node3D.new()
				var plan:Array[String]=[good,good]
				Cargo.Freight.load_tanks(fixture,good,plan,Cargo.BEDS.lorry.floor,quarter)
				tanks=fixture.get_children()
			else:
				Cargo.update_vehicle(vehicle,{"vehicle_kind":"lorry","cargo":{good:quarter*250}})
				tanks=vehicle.get_node("Cargo").get_children()
			var count:int=1 if road else ([1,1,2,2] if vessel else [5,9,14,18])[quarter-1]
			expect(tanks.size()==count and not vehicle.has_node("DropSides"),good+" tank count and flatbed")
			var placed:Array[AABB]=[]
			for tank in tanks:
				expect(tank.scene_file_path==scene.resource_path and tank.get_meta("good")==good,good+" uses the correct tank")
				var mesh:MeshInstance3D=tank.find_children("*","MeshInstance3D",true,false)[0]
				var bounds:AABB=tank.transform*mesh.transform*mesh.get_aabb()
				var half_width:=1.2 if road else 1.15
				if road: expect(is_equal_approx(bounds.size.x,2.38),"Oval tanker spans the container rails")
				expect(bounds.position.x>=-half_width and bounds.end.x<=half_width and bounds.position.z>=-3.63 and bounds.end.z<=7.95,good+" fits flatbed")
				for other in placed: expect(not bounds.intersects(other),good+" tanks do not overlap")
				placed.append(bounds)
				var art:String="stale_diesel" if good=="diesel" else good
				if good not in Cargo.Freight.FILL: check_tank_paint(tank,art)
				var label:MeshInstance3D=tank.get_child(-1)
				expect(label.mesh.material==Crate.material(art),good+" marked tank")
			if fixture: fixture.free()
	Cargo.update_vehicle(vehicle,{"vehicle_kind":"lorry","cargo":{"diesel":5,"diesel@2":5}})
	var loads:=vehicle.get_node("Cargo").get_children()
	expect(loads.size()==1,"One compartmented tanker carries both diesel grades")
	for art in ["stale_diesel","diesel"]:
		var signs:=0
		for part in loads[0].get_children():
			if part is MeshInstance3D and part.mesh is QuadMesh and part.mesh.material==Crate.material(art):
				signs+=1
		expect(signs>=2,art+" compartment labelled on both sides")
	Cargo.update_vehicle(vehicle,{"vehicle_kind":"lorry","cargo":{"diesel@2":10}})
	check_tank_paint(vehicle.get_node("Cargo").get_child(0),"diesel")
	for token in ["diesel","diesel@2"]:
		Cargo.update_vehicle(vehicle,{"vehicle_kind":"pickup","cargo":{token:60}})
		var cans:=vehicle.get_node("Cargo").get_children()
		expect(cans.size()>28,"Packed diesel rows")
		var placed:Array[AABB]=[]
		for can in cans:
			var mesh:MeshInstance3D=can.find_children("*","MeshInstance3D",true,false)[0]
			var bounds:AABB=can.transform*can.get_child(0).transform*mesh.transform*mesh.get_aabb()
			var half_width:=.55 if bounds.position.z<1.82 and bounds.end.z>1.04 else .8
			expect(bounds.position.x>=-half_width and bounds.end.x<=half_width and bounds.position.z>=.36 and bounds.end.z<=2.44,"Can clears pickup arches")
			for other in placed: expect(not bounds.intersects(other),"Cans do not overlap")
			placed.append(bounds)
	vehicle.free()

func check_freight() -> void:
	var rotated_bounds:Dictionary={}
	var freight:=Cargo.Freight.SHAPES
	expect(freight.size()==135 and freight.iron=="pallet" and not freight.has("pig_iron"),"All 135 metre-scale goods registered with one Iron pallet")
	var heaps:=["solid_rubbish","woodchips","platinum_group_ore","molybdenum_ore","nickel_ore","rare_earth_ore","silver_ore","tantalum_ore","zinc_ore",
		"cassiterite","galena","ilmenite","lithium_ore","manganese_ore",
		"bauxite","chromium_ore","cobalt_ore","copper_ore","gold_ore",
		"mixed_ore","tungsten_ore","carbon","salvaged_plastic","sulfur","perished_food","coal","fuel_coal","limestone","bog_iron_oxide","dirt","clay","spoil","sand","gypsum","charcoal","coke","waste_metal","starch_roots","sugar_beets",
		"agricultural_waste","forestry_waste","lignin"]
	expect(freight.solid_biofuel=="slabs","Biofuel uses stacked loads")
	for good in heaps+["silicon","hematite","slag","ferrochrome","ferromanganese","scrap","alloy_scrap","broken_glass","glass"]:
		expect(freight.get(good)=="ore",good+" uses loose truck loads")
	for good in freight:
		expect(Cargo.supports(good) and good in Cargo.MODELS,"Registered freight "+good)
		var ground:=Node3D.new()
		Cargo.pile(ground,good,1)
		expect(ground.get_child(0).get_child(0).scene_file_path==Cargo.MODELS[good].resource_path,good+" on the ground")
		if good in heaps:
			var large:=Node3D.new()
			Cargo.pile(large,good,27)
			expect(large.get_child_count()==1 and large.get_child(0).scale.is_equal_approx(Vector3.ONE*3),good+" grows as one mound")
			expect(ground.get_child(0).scale==Vector3.ONE,good+" starts at hand size")
			large.free()
		ground.free()
		for kind in Cargo.BEDS:
			if kind=="lorry" and Cargo.Freight.needs_tank(good): continue # Covered by check_liquids.
			if freight[good]=="slabs" and kind in ["pickup","lorry"]:
				check_slab_load(kind)
				continue
			if freight[good]=="ore" and kind in ["pickup","lorry"]:
				check_hopper_good(good,kind)
				continue
			var vehicle:=Node3D.new()
			var cart:={"vehicle_kind":kind,"cargo":{}}
			var capacity:=Cargo.Carts.capacity(cart)
			for quarter in range(1,5):
				cart.cargo[good]=roundi(capacity*quarter/4.0)
				Cargo.update_vehicle(vehicle,cart)
				var items:=vehicle.get_node("Cargo").get_children()
				expect(not items.is_empty(),kind+" carries "+good)
				if kind=="pickup":
					expect(items.size()==Cargo.Freight.PICKUP_COUNT[freight[good]][quarter-1],"Pickup count for "+good)
				var expected:PackedScene=Cargo.MODELS[good]
				if kind=="pickup" and good in Cargo.Freight.FILL: expected=Cargo.Freight.FILL[good][quarter-1]
				for entry in items:
					var scene:Node3D=entry if kind in ["lorry","pickup"] else entry.get_child(0)
					expect(scene.scene_file_path==expected.resource_path,kind+" shows correct "+good)
					if scene!=entry: continue
					var mesh:MeshInstance3D=entry.find_children("*","MeshInstance3D",true,false)[0]
					var box:AABB=entry.transform*mesh.get_aabb()
					if not is_zero_approx(scene.rotation.y):
						# Rotating the bounding box includes empty space around a round cylinder.
						if not rotated_bounds.has(good):
							var local:=AABB()
							for vertex in mesh.mesh.get_faces(): local=local.expand(scene.basis*vertex)
							rotated_bounds[good]=local
						box=rotated_bounds[good]
						box.position+=scene.position
					var pickup:bool=kind=="pickup"
					var half_width:=0.8 if pickup else 1.15
					var front:=0.36 if pickup else -3.63
					var back:=2.44 if pickup else 7.95
					expect(absf(box.position.y-Cargo.BEDS[kind].floor)<0.01,kind+" rests on deck "+good)
					expect(box.position.x>=-half_width-0.001 and box.end.x<=half_width+0.001 and box.position.z>=front-0.01 and box.end.z<=back+0.01,kind+" inside bed "+good)
			vehicle.free()
	var gas:=Node3D.new()
	for grade in range(1,5):
		Cargo.update_vehicle(gas,{"vehicle_kind":"pickup","cargo":{Cargo.Inventory.key("air_gas",grade):60}})
		var bottles:=gas.get_node("Cargo").get_children()
		for i in bottles.size():
			expect(bottles[i].scene_file_path==Cargo.Freight.air(grade,i).resource_path,"Air gas grade %d"%grade)
	gas.free()

func check_textiles() -> void:
	for good in Cargo.BOXED:
		if Cargo.Freight.needs_tank(good): continue
		var truck:=Node3D.new()
		var cart:={"vehicle_kind":"lorry","cargo":{}}
		expect(Cargo.Carts.load_cargo(cart,good,1)==1,"First boxed unit")
		Cargo.update_vehicle(truck,cart)
		var load_root:=truck.get_node("Cargo")
		var box:Node3D=load_root.get_child(0)
		expect(load_root.get_child_count()==1 and box.scene_file_path==(Crate.REFRIGERATED if good.begins_with("frozen_") else Crate.CONTAINER).resource_path,"One long container for "+good)
		var posters:=0
		for part in box.get_children():
			if part is MeshInstance3D and part.mesh is QuadMesh and part.mesh.material==Crate.material(good):
				posters+=1
		expect(posters==3,good+" printed on both sides and roof")
		var remaining:=15 if good=="mining_equipment" else 999
		expect(Cargo.Carts.load_cargo(cart,good+"@2",1000)==remaining,good+" lorry uses full payload across grades")
		Cargo.update_vehicle(truck,cart)
		expect(truck.get_node("Cargo")==load_root,"Same container as load increases")
		cart.cargo.clear()
		Cargo.update_vehicle(truck,cart)
		expect(not truck.has_node("Cargo"),"Unload container")
		truck.free()

	var limits:={"clothing":[60,1000],"thread":[60,1000],"carbon_fibre":[60,770],"fabric":[60,770],"aramid":[60,770],"silk":[60,770],"wool":[44,2000]}
	for good in limits:
		for kind in ["pickup","lorry"]:
			if kind=="lorry" and good in Cargo.BOXED: continue
			var vehicle:=Node3D.new()
			var cart:={"vehicle_kind":kind,"cargo":{}}
			var limit:int=limits[good][0 if kind=="pickup" else 1]
			expect(Cargo.Carts.load_cargo(cart,good,7)==7,"Partial load of "+good)
			Cargo.update_vehicle(vehicle,cart)
			if good=="wool":
				expect(vehicle.get_node("Cargo/Yarn").multimesh.visible_instance_count==7,"Seven loose balls for 7 kg")
			if good=="thread":
				var boxes:=vehicle.get_node("Cargo")
				expect(boxes.get_child_count()==2,"Seventh spool opens second box")
				expect(boxes.get_child(0).get_child(0).get_child_count()==7 and boxes.get_child(1).get_child(0).get_child_count()==2,"Six spools and one spool")
			expect(Cargo.Carts.load_cargo(cart,good+"@2",limit+1)==limit-7,kind+" fills "+good)
			expect(Cargo.Carts.full(cart) and Cargo.Carts.room_for(cart,good)==0,"No overfill")
			Cargo.update_vehicle(vehicle,cart)
			var bed:=vehicle.get_node("Cargo")
			var deck:=Rect2(-.804,.329,1.608,2.135) if kind=="pickup" else Rect2(-1.223,-3.613,2.446,11.639)
			if good=="wool":
				var batch:MultiMesh=bed.get_child(0).multimesh
				var poses:=Cargo.Textiles.wool_poses(kind,Cargo.BEDS[kind].floor)
				expect(batch.visible_instance_count==limit and poses.size()==limit,kind+" one ball per kg")
				expect(Cargo.Carts.weight(cart)==limit*.5,kind+" wool weighs half a transport unit per ball")
				var layers:Dictionary={}
				for i in limit:
					# The headless renderer does not retain the GPU instance buffer.
					var t:=poses[i] if DisplayServer.get_name()=="headless" else batch.get_instance_transform(i)
					expect(t.basis.get_scale().is_equal_approx(Vector3.ONE) and deck.has_point(Vector2(t.origin.x,t.origin.z)),kind+" full-size yarn")
					var height:float=t.origin.y-Cargo.BEDS[kind].floor
					layers[roundi(height/.211)]=true
					if kind=="lorry":
						expect(height>=-.001 and height+batch.mesh.get_aabb().end.y<.881,"Wool stays under the rails")
				expect(layers.size()==(4 if kind=="lorry" else 1),kind+" wool layers")
			else:
				expect(bed.get_child_count()==limit/Cargo.Textiles.PACK[good],kind+" package count")
				var occupied:Array[Rect2]=[]
				for item in bed.get_children():
					var mesh:MeshInstance3D=item.find_children("*","MeshInstance3D",true,false)[0]
					var t:Transform3D=item.transform*mesh.transform
					if good!="clothing": t=item.transform*item.get_child(0).transform*mesh.transform
					var bounds:=t*mesh.get_aabb()
					var area:=Rect2(bounds.position.x,bounds.position.z,bounds.size.x,bounds.size.z)
					expect(t.basis.get_scale().is_equal_approx(Vector3.ONE) and deck.encloses(area),kind+" full-size "+good+" on bed")
					for other in occupied: expect(not area.intersects(other),good+" clear of neighbours")
					occupied.append(area)
			vehicle.free()

func check_staples() -> void:
	for good in Cargo.Staples.SACKS.keys()+Cargo.Staples.BULK:
		var loose:bool=good in ["grains","rice","oilseed","legumes"]
		var pile:=Node3D.new()
		Cargo.pile(pile,good,21)
		expect(pile.get_child_count()==(1 if loose else 3),good+" ground pile")
		pile.free()
		for kind in ["pickup","lorry"]:
			var truck:=Node3D.new()
			var cart:={"vehicle_kind":kind,"cargo":{}}
			var limit:=60 if kind=="pickup" else 1000
			expect(Cargo.Carts.load_cargo(cart,good,10)==10,good+" first ten kg")
			Cargo.update_vehicle(truck,cart)
			var first:Node3D=truck.get_node("Cargo").get_child(0)
			expect(first.scene_file_path==Cargo.MODELS[good].resource_path,"Unboxed "+good)
			var volume:=first.scale.x*first.scale.y*first.scale.z
			expect(Cargo.Carts.load_cargo(cart,good+"@2",1)==1,"Add second grade")
			Cargo.update_vehicle(truck,cart)
			expect(truck.get_node("Cargo").get_child_count()==(1 if loose else 2),good+" at 11 kg")
			expect(Cargo.Carts.load_cargo(cart,good,limit)==limit-11 and Cargo.Carts.full(cart),"Weight limits "+kind+" "+good)
			Cargo.update_vehicle(truck,cart)
			var load_root:=truck.get_node("Cargo")
			expect(truck.has_node("DropSides")==(kind=="lorry"),"Retain "+good+" on lorry")
			if loose:
				expect(load_root.get_child_count()==1 and load_root.get_child(0)==first,"One growing "+good+" heap")
				expect(is_equal_approx(first.scale.x*first.scale.y*first.scale.z/volume,limit/10.0),"Volume tracks "+good+" quantity")
			else:
				expect(load_root.get_child_count()==limit/10,"One sack for each 10 kg")
				expect(load_root.get_child(1).position.y>load_root.get_child(0).position.y,"Stack "+good)
				for sack in load_root.get_children():
					expect(sack.scale.is_equal_approx(Vector3.ONE),good+" stays full size")
			cart.cargo.clear()
			Cargo.update_vehicle(truck,cart)
			expect(not truck.has_node("Cargo") and not truck.has_node("DropSides"),"Unload "+good)
			truck.free()

func check_windows(good:String) -> void:
	for quantity in [1,3]:
		var pile:=Node3D.new()
		Cargo.pile(pile,good,quantity)
		var scene:PackedScene=Cargo.MODELS[good] if quantity==1 else Cargo.Joinery.RACK
		expect(pile.get_child(0).scene_file_path==scene.resource_path,good+" single and racked stock")
		pile.free()
	for kind in ["pickup","lorry"]:
		var truck:=Node3D.new()
		var cart:={"vehicle_kind":kind,"cargo":{}}
		var pickup:bool=kind=="pickup"
		var deck:=Rect2(-.49,.36,.98,2.08) if pickup else Rect2(-1.15,-3.63,2.30,11.58)
		var limit:=8 if pickup else 128
		var floor_y:float=Cargo.BEDS[kind].floor
		expect(Cargo.Carts.room_for(cart,good)==limit,kind+" rack capacity")
		Cargo.Carts.load_cargo(cart,good,1)
		Cargo.update_vehicle(truck,cart)
		expect(truck.get_node("Cargo").get_child_count()==1,"First frame brings its rack")
		expect(Cargo.Carts.load_cargo(cart,good+"@2",1000)==limit-1,"Grades share rack space")
		expect(Cargo.Carts.full(cart) and Cargo.Carts.deck_full(cart),"Frame rack limit applies before weight")
		Cargo.update_vehicle(truck,cart)
		var racks:Array[Rect2]=[]
		var frames:=0
		for rack in truck.get_node("Cargo").get_children():
			var mesh:MeshInstance3D=rack.get_child(0)
			var box:AABB=rack.transform*mesh.transform*mesh.get_aabb()
			var area:=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
			expect(deck.encloses(area) and absf(box.position.y-floor_y)<.001,"Rack on deck between arches")
			for other in racks: expect(not area.intersects(other),"Frame racks clear neighbours")
			racks.append(area)
			var sides:=[[],[]]
			for frame in rack.get_children():
				if frame is MeshInstance3D: continue
				frames+=1
				expect(frame.scene_file_path==Cargo.MODELS[good].resource_path,good+" rack model")
				var rail:MeshInstance3D=frame.get_child(0)
				var bounds:AABB=rack.transform*frame.transform*rail.transform*rail.get_aabb()
				var footprint:=Rect2(bounds.position.x,bounds.position.z,bounds.size.x,bounds.size.z)
				expect(area.encloses(footprint) and absf(bounds.position.y-floor_y-.08)<.001,"Frame rests on rack pads")
				expect(absf(bounds.size.z-(1.04 if good=="window_glazing" else 1.20))<.001 and frame.scale.is_equal_approx(Vector3.ONE),"Full-size frame")
				var side:int=int(frame.position.x>0)
				for other in sides[side]:
					var separation:float=absf(frame.basis.z.dot(frame.position-other.position))
					expect(separation>rail.get_aabb().size.z,"Frames clear one another on each inclined face")
				sides[side].append(frame)
		expect(frames==limit and racks.size()*8==limit,"Every window visible")
		cart.cargo={good:limit+1}
		Cargo.update_vehicle(truck,cart)
		expect(Cargo.Carts.count(cart)==limit+1 and truck.get_node("Cargo").get_child_count()==racks.size(),"Keep oversized save quantities")
		truck.free()

func check_joinery() -> void:
	check_windows("window_frame")
	check_windows("window")
	check_windows("window_glazing")
	for kind in ["pickup","lorry"]:
		var truck:=Node3D.new()
		var cart:={"vehicle_kind":kind,"cargo":{}}
		var pickup:bool=kind=="pickup"
		var deck:=Rect2(-.49,.36,.98,2.08) if pickup else Rect2(-1.15,-3.63,2.30,11.58)
		var capacity:=Cargo.Carts.capacity(cart)
		var origin:=Vector3.ZERO
		for kg in [1,10,11,floori(capacity*.5),capacity,capacity+1]:
			cart.cargo={"sawn_lumber":kg}
			Cargo.update_vehicle(truck,cart)
			var stacks:=truck.get_node("Cargo")
			var visible:=ceili(mini(kg,capacity)*(.7 if pickup else 1.75))
			expect(stacks.get_child_count()==ceili(visible/(42. if pickup else 350.)),"Timber stack count")
			if kg==1: origin=stacks.get_child(0).position
			expect(stacks.get_child(0).position==origin,"First strapped stack stays centred")
			var total:=0
			var bays:Array[Rect2]=[]
			for stack in stacks.get_children():
				var timber:MultiMesh=stack.multimesh
				var ties:MultiMesh=stack.get_node("TieDowns").multimesh
				var plank:=timber.mesh.get_aabb()
				expect(absf(plank.size.z-1.90)<.001,"Full board length")
				total+=timber.instance_count
				var courses:={}
				var bounds:=AABB()
				# Headless Godot discards GPU instance transforms. Check the source layout there.
				var headless:=DisplayServer.get_name()=="headless"
				for j in timber.instance_count:
					var seed_value:=hash(Vector2i(stack.get_index(),j))
					var pose:=Cargo.Joinery.plank_pose(kind,timber.instance_count,j,seed_value) if headless else timber.get_instance_transform(j)
					var board:=pose*plank
					var level:=roundi(board.position.y*1000)
					courses[level]=courses.get(level,0)+1
					bounds=board if j==0 else bounds.merge(board)
				if kg>=capacity:
					expect(courses.size()==(7 if pickup else 25),"Full timber stack height")
					for width in courses.values():
						expect(width==(6 if pickup else 14),"Every course filled")
				var area:=Rect2(bounds.position.x,stack.position.z+bounds.position.z,bounds.size.x,bounds.size.z)
				expect(deck.encloses(area),"Timber clears arches, cab and tailgate")
				for bay in bays: expect(not area.intersects(bay),"No overlapping stacks")
				bays.append(area)
				var straps:=0
				var feet:=0
				var fittings:=Cargo.Joinery.stack_ties(kind,timber.instance_count)
				expect(fittings.poses.size()==ties.instance_count,"All tie-down parts rendered")
				for j in ties.instance_count:
					var pose:=fittings.poses[j] if headless else ties.get_instance_transform(j)
					var part:=pose*ties.mesh.get_aabb()
					if absf(part.size.z-.082)<.001 and absf(part.size.y-.012)<.001:
						expect(absf(part.position.y-bounds.end.y)<.001,"Strap sits on top course")
						straps+=1
					if absf(part.size.z-.112)<.001 and absf(part.position.y)<.001: feet+=1
				expect(straps==2 and feet==4,"Both straps reach deck anchors")
			expect(total==visible and Cargo.Carts.count(cart)==kg,"Planks follow partial loads without changing inventory")
		cart.cargo.clear()
		Cargo.update_vehicle(truck,cart)
		expect(not truck.has_node("Cargo"),"Unload all joinery")
		truck.free()

func check_masonry() -> void:
	var blocks_pile:=Node3D.new()
	Cargo.pile(blocks_pile,"concrete_block",45)
	expect(blocks_pile.get_child_count()==3,"45 kg shows three breeze blocks")
	expect(blocks_pile.get_child(2).position.is_equal_approx(Vector3(0,.191,0)),"Third block spans the base pair")
	blocks_pile.free()
	var roofs:=[Cargo.Masonry.SHINGLES,Cargo.Masonry.CLAY,Cargo.Masonry.SLATE,Cargo.Masonry.SLATE]
	for i in roofs.size():
		var held:=Cargo.create("roof_tiles",i+1)
		var ground:=Node3D.new()
		Cargo.pile(ground,"roof_tiles",10,i+1)
		for host in [held,ground]:
			expect(host.get_child(0).scene_file_path==roofs[i].resource_path,"Roof grade %d in hand and on ground"%(i+1))
			host.free()
	var mixed:=Node3D.new()
	var roofing:={"vehicle_kind":"pickup","cargo":{"roof_tiles":10,"roof_tiles@2":10,"roof_tiles@3":10}}
	Cargo.update_vehicle(mixed,roofing)
	var paths:=mixed.get_node("Cargo").get_children().map(func(item): return item.scene_file_path)
	for model in roofs.slice(0,3):
		expect(paths.count(model.resource_path)==1,"One bundle of each roofing material")
	roofing.cargo={"roof_tiles@2":30}
	Cargo.update_vehicle(mixed,roofing)
	for pack in mixed.get_node("Cargo").get_children():
		expect(pack.scene_file_path==Cargo.Masonry.CLAY.resource_path,"Same weight with a different roof grade refreshes the load")
	mixed.free()
	for good in ["concrete_block","roof_tiles","insulation","copper_plates"]:
		var units:int={"concrete_block":15,"roof_tiles":10,"insulation":5,"copper_plates":5}[good]
		var pile:=Node3D.new()
		Cargo.pile(pile,good,units+1)
		expect(pile.get_child_count()==2,good+" partial pack on the ground")
		if good=="roof_tiles":
			expect(pile.get_child(0).scene_file_path==Cargo.Masonry.SHINGLES.resource_path,"Timber shingles for G1")
		pile.free()
		for kind in ["pickup","lorry"]:
			var truck:=Node3D.new()
			var cart:={"vehicle_kind":kind,"cargo":{}}
			var pickup:bool=kind=="pickup"
			var limit:=Cargo.Carts.capacity(cart)
			for amount in [1,units,units+1,limit]:
				cart.cargo={good:amount}
				if good!="copper_plates" and amount>units:
					cart.cargo={good:units,good+"@2":amount-units}
				Cargo.update_vehicle(truck,cart)
				var cargo:=truck.get_node("Cargo")
				var packs:=ceili(float(amount)/units)
				var per_pallet:={"concrete_block":24,"roof_tiles":20,"insulation":10,"copper_plates":24}
				var pallets:=ceili(float(packs)/per_pallet[good])
				expect(cargo.get_child_count()==(packs if pickup else pallets),kind+" "+good+" display count")
				expect(not truck.has_node("DropSides"),"Open bed for "+good)
				var seen:=0
				var timber:=0
				var placed:Array[AABB]=[]
				for base in ([cargo] if pickup else cargo.get_children()):
					if not pickup:
						expect(base.scene_file_path==Cargo.Masonry.PALLET.resource_path,"Timber pallet")
						expect(absf(base.position.y-Cargo.BEDS.lorry.floor)<.001,"Pallet rests on deck")
					for pack in base.get_children():
						if pack is MeshInstance3D: continue # Pallet deck mesh.
						if pack.scene_file_path==Cargo.Masonry.SHINGLES.resource_path: timber+=1
						elif good=="roof_tiles": expect(pack.scene_file_path==Cargo.Masonry.CLAY.resource_path,"G2 freight uses wavy clay tiles")
						else: expect(pack.scene_file_path==Cargo.MODELS[good].resource_path,good+" on pallet")
						var mesh:MeshInstance3D=pack.get_child(0)
						var bounds:AABB=base.transform*pack.transform*mesh.transform*mesh.get_aabb()
						var floor_y:float=Cargo.BEDS[kind].floor+(0. if pickup else .112)
						var supported:=absf(bounds.position.y-floor_y)<.002
						for other in placed:
							expect(not bounds.intersects(other),good+" clear of neighbouring packs")
							var above:=other.position+Vector3.UP*other.size.y
							if above.distance_to(bounds.position)<.002: supported=true
						expect(supported,good+" pack supported")
						var x:float=base.position.x
						expect(bounds.position.x>=x-.42 and bounds.end.x<=x+.42,good+" between arches or inside pallet")
						expect(absf(x)+.42<=(.49 if pickup else 1.15),good+" across deck")
						var centre:float=1.4 if pickup else base.position.z
						var half_depth:=.84 if pickup and good=="insulation" else .42
						expect(bounds.position.z>=centre-half_depth and bounds.end.z<=centre+half_depth,good+" stack fits its base")
						expect(bounds.position.z>=-3.63 and bounds.end.z<=7.95,good+" along deck")
						placed.append(bounds)
						seen+=1
				expect(seen==packs,good+" full and partial packs")
				expect(timber==(1 if good=="roof_tiles" else 0),kind+" preserves grade mix")
			cart.cargo.clear()
			Cargo.update_vehicle(truck,cart)
			expect(not truck.has_node("Cargo"),good+" pallets clear on unload")
			truck.free()

func check_rebar() -> void:
	var pile:=Node3D.new()
	Cargo.pile(pile,"rebar",60)
	expect(pile.get_child_count()==4,"Ground stock uses four short bundles")
	pile.free()
	for kind in ["pickup","lorry"]:
		var truck:=Node3D.new()
		var cart:={"vehicle_kind":kind,"cargo":{}}
		var pickup:bool=kind=="pickup"
		var deck:=Rect2(-.49,.36,.98,2.08) if pickup else Rect2(-1.15,-3.63,2.30,11.58)
		var kg:=15 if pickup else 100
		for count in range(1,5 if pickup else 11):
			# The first kg of a new banded pack is visible even within a quarter.
			Cargo.Carts.load_cargo(cart,"rebar",1)
			Cargo.update_vehicle(truck,cart)
			expect(truck.get_node("Cargo").get_child_count()==count,kind+" partial rebar bundle")
			Cargo.Carts.load_cargo(cart,"rebar@2",kg-1)
			Cargo.update_vehicle(truck,cart)
			expect(not truck.has_node("DropSides"),"Strapped steel travels on the open deck")
			var load_root:=truck.get_node("Cargo")
			expect(load_root.get_child_count()==count,kind+" rebar quantity across grades")
			var right:=deck.position.x
			for bundle in load_root.get_children():
				var mesh:MeshInstance3D=bundle.find_children("*","MeshInstance3D",true,false)[0]
				var bounds:AABB=bundle.transform*mesh.transform*mesh.get_aabb()
				var area:=Rect2(bounds.position.x,bounds.position.z,bounds.size.x,bounds.size.z)
				expect(absf(area.size.x-.158)<.002 and absf(bounds.size.y-.133)<.002,kind+" slim rebar on bearers")
				expect(absf(area.size.y-(1.90 if pickup else 9.50))<.002,kind+" cut length")
				expect(deck.encloses(area) and area.position.x>=right,kind+" rebar clears neighbours and arches")
				expect(absf(bounds.position.y-Cargo.BEDS[kind].floor)<.002,"Bearer rests on deck")
				right=area.end.x
		expect(Cargo.Carts.full(cart),kind+" weight limit applies to steel")
		cart.cargo.clear()
		Cargo.update_vehicle(truck,cart)
		expect(not truck.has_node("Cargo"),"Rebar clears on unloading")
		truck.free()

func check_palletized_crates() -> void:
	for good in ["tinned_goods","books","packaging","dry_carbs","paper","cardboard","ceramics","welding_equipment","integrated_electronics","paint","drill","frozen_fish","frozen_meat","frozen_vegetables","frozen_fruit","frozen_starches","frozen_cooked_food",
		"cheese","butter","preserved_fruit","preserved_vegetables","preserved_meat","preserved_fish",
		"bread","cooked_food","cooked_rice","vegetables","fruit"]:
		var pickup:=Node3D.new()
		var cart:={"vehicle_kind":"pickup","cargo":{}}
		expect(Definitions.GOODS[good].transport_class=="palletized",good+" is palletised freight")
		expect(good in Cargo.BOXED and Cargo.supports(good),good+" registered as boxed cargo")
		for amount in [1,30,45,60]:
			var token:String=good if amount==1 else good+"@2"
			Cargo.Carts.load_cargo(cart,token,amount-Cargo.Carts.count(cart))
			Cargo.update_vehicle(pickup,cart)
			var crates:=pickup.get_node("Cargo")
			expect(crates.get_child_count()==maxi(1,amount/15)*2,good+" fills the pickup in pairs")
			for crate in crates.get_children():
				if good.begins_with("frozen_"):
					expect(crate.scene_file_path==Crate.COOLER.resource_path and crate.get_child(-1).mesh.material==Crate.material(good),good+" insulated pickup load")
				else: check_label(crate,good)
		expect(Cargo.Carts.full(cart),good+" fills pickup across grades")
		pickup.free()

func check_drop_sides() -> void:
	var truck := Node3D.new()
	var cart := {"vehicle_kind":"lorry","cargo":{"wool":1}}
	Cargo.update_vehicle(truck,cart)
	var sides := truck.get_node_or_null("DropSides") as Node3D
	expect(sides != null,"Fit sides from the first ball of wool")
	if sides:
		var mesh: MeshInstance3D = sides.find_children("*","MeshInstance3D",true,false)[0]
		var bounds := sides.transform * mesh.transform * mesh.get_aabb()
		expect(absf(bounds.position.y - Cargo.BEDS.lorry.floor) < .005,"Gates sit on the deck")
		expect(absf(bounds.end.y - Cargo.BEDS.lorry.floor - .8815) < .005,"Top rails match the headboard")
		expect(bounds.position.x < -1.224 and bounds.end.x > 1.224 and bounds.end.z > 8.026,"Sides and tailgate enclose the bed")
	var yarn:MultiMeshInstance3D=truck.get_node("Cargo/Yarn")
	for count in [870,1999,2000,501]:
		cart.cargo.wool=count
		Cargo.update_vehicle(truck,cart)
		expect(truck.get_node("Cargo/Yarn")==yarn and yarn.multimesh.visible_instance_count==count,"Reuse the wool layout when loading and unloading")
		expect(Cargo.Carts.room_for(cart,"wool")==2000-count,"Remaining wool capacity")
	expect(truck.get_node_or_null("DropSides") == sides,"Re-use gates while topping up")
	for token in ["clothing@2","fabric","copper","scrap","amine","diesel@2","alloy_scrap","wood","motor","transformer","air_gas@2"]:
		cart.cargo = {token:1}
		Cargo.update_vehicle(truck,cart)
		# An injected, non-haulable gas load falls back to loose cylinders.
		var loose: bool = token in ["fabric","wood","air_gas@2"]
		expect(truck.has_node("DropSides") == loose,"Correct gate state for "+token)
	cart.cargo.clear()
	Cargo.update_vehicle(truck,cart)
	expect(not truck.has_node("DropSides"),"Unload removes gates")
	cart.cargo = {"wool":1}
	Cargo.update_vehicle(truck,cart)
	cart.broken = true
	Cargo.update_vehicle(truck,cart)
	expect(not truck.has_node("DropSides"),"Hide gates with broken lorry cargo")
	cart.broken = false
	cart.vehicle_kind = "pickup"
	Cargo.update_vehicle(truck,cart)
	expect(not truck.has_node("DropSides"),"Use the pickup's own sides")
	truck.free()

func check_machinery() -> void:
	# Expected pickup/lorry capacities and full-size footprint in metres.
	const LENGTHS := {"flying_vehicles":10.1,"ship":62.0,"car":4.42}
	for good in Cargo.STANDALONE:
		var parked:=Node3D.new()
		Cargo.pile(parked,good,1)
		expect(parked.get_child_count()==1 and parked.get_child(0).scene_file_path==Cargo.STANDALONE[good].resource_path,good+" appears as a world unit")
		if good in LENGTHS:
			var unit:=parked.get_child(0) as Node3D
			var mesh:=unit.get_child(0) as MeshInstance3D
			var bounds:AABB=unit.transform*mesh.transform*mesh.get_aabb()
			var extent:=bounds.size.x if good=="flying_vehicles" else bounds.size.z
			expect(absf(extent-LENGTHS[good])<.01 and absf(bounds.position.y)<.01,good+" full-size model sits on the ground")
		if good=="wagon":
			var wagon:=parked.get_child(0) as Node3D
			var body:=wagon.get_child(0) as MeshInstance3D
			var size:Vector3=(wagon.transform*body.transform*body.get_aabb()).size
			expect(absf(size.x-12.0)<.01 and size.z<3.6,"Twelve-metre carriage parks broadside")
		if good=="motorised_cart":
			var cart_body:=parked.get_node("MotorisedCartVisual") as Node3D
			var trunk:=cart_body.find_child("Cargo_Trunk",true,false) as Node3D
			var floor_pos:Vector3=cart_body.transform*trunk.position
			var bed:Dictionary=Cargo.BEDS.cart
			expect(absf(floor_pos.y-bed.floor)<.005 and absf(floor_pos.z-bed.first-bed.spacing*.5)<.005,"Cart loads sit on the wood floor and centre on the trunk")
		if good=="truck":
			var lorry:=parked.get_node("LorryVisual") as Node3D
			expect(lorry.scene_file_path=="res://assets/vehicles/trailer_trucks/flatbed_regular.glb" and is_equal_approx(lorry.position.z,-4.35) and is_equal_approx(lorry.basis.z.z,-1.0),"Park the playable flatbed on its driving pivot")
		if good=="pickup_truck":
			var pickup:=parked.get_node_or_null("PickupVisual") as Node3D
			expect(pickup!=null and pickup.scene_file_path==preload("res://scripts/pickup_view.gd").REGULAR.resource_path and is_equal_approx(pickup.transform.basis.z.z,-1.0),"Park the driveable pickup with its usual facing")
		expect(Cargo.load_plan({good:1},8,60,true).is_empty(),good+" stays off ordinary truck beds")
		parked.free()
	var loads:={
		"home_appliances":[1,21,Vector2(1.29,.872)],"furniture":[1,12,Vector2(1.69,.993)],
		"medical_imaging_equipment":[1,6,Vector2(1.315,1.82)],
		"agri_forestry_robots":[1,12,Vector2(.853,1.76)],
		"drones":[4,66,Vector2(.715,.517)],
		"industrial_robots":[3,38,Vector2(1.075,.526)],"medical_robots":[3,38,Vector2(1.018,.509)],
		"medical_equipment":[3,54,Vector2(.735,.554)],"compressor":[2,32,Vector2(1.162,.718)],"engine":[2,24,Vector2(1.12,.958)],
		"hydraulic_equipment":[3,32,Vector2(.699,1.20)],"motor":[6,85,Vector2(.469,.74)]}
	for good in loads:
		var ground:=Node3D.new()
		Cargo.pile(ground,good,12)
		expect(ground.get_child_count()==mini(2,loads[good][0]),good+" ground units")
		check_machines(ground,good,loads[good][2],Rect2(-1,-1,2,2),0.0)
		ground.free()
		for kind in ["pickup","lorry"]:
			var vehicle:=Node3D.new()
			var cart:={"vehicle_kind":kind,"cargo":{}}
			var limit:int=loads[good][0 if kind=="pickup" else 1]
			var deck:=Rect2(-.8,.329,1.6,2.135) if kind=="pickup" else Rect2(-1.223,-3.613,2.446,11.639)
			expect(Cargo.Carts.room_for(cart,good)==limit,kind+" fits "+good)
			expect(Cargo.Carts.load_cargo(cart,good,1)==1,"Load first "+good)
			Cargo.update_vehicle(vehicle,cart)
			expect(vehicle.get_node("Cargo").get_child_count()==1,"One visible "+good)
			var first_pair:=mini(2,limit)
			expect(Cargo.Carts.load_cargo(cart,good+"@2",1)==first_pair-1,"Second unit across grades")
			Cargo.update_vehicle(vehicle,cart)
			expect(vehicle.get_node("Cargo").get_child_count()==first_pair,"Partial load updates within a quarter")
			expect(Cargo.Carts.load_cargo(cart,good+"@2",1001)==limit-first_pair,"Shared space across grades")
			expect(Cargo.Carts.weight(cart)==limit*(20 if good=="engine" else 10 if good in ["compressor","hydraulic_equipment","motor"] else 1),"Full load weight for "+good)
			expect(Cargo.Carts.full(cart) and Cargo.Carts.deck_full(cart),"Full bed of "+good)
			expect(Cargo.Carts.load_cargo(cart,good,1)==0,"Cannot overfill "+good)
			Cargo.update_vehicle(vehicle,cart)
			var cargo:=vehicle.get_node("Cargo")
			expect(cargo.get_child_count()==limit,kind+" shows each "+good)
			check_machines(cargo,good,loads[good][2],deck,Cargo.BEDS[kind].floor)
			cart.cargo[good]+=1 # Previously saved overweight or oversized load.
			Cargo.update_vehicle(vehicle,cart)
			expect(Cargo.Carts.count(cart)==limit+1 and vehicle.get_node("Cargo").get_child_count()==limit,"Preserve old inventory without overhang")
			cart.cargo.clear()
			Cargo.update_vehicle(vehicle,cart)
			expect(not vehicle.has_node("Cargo") and Cargo.Carts.room_for(cart,good)==limit,"Empty bed after unloading")
			vehicle.free()

func check_machines(parent:Node,good:String,size:Vector2,deck:Rect2,floor_y:float) -> void:
	var occupied:Array[Rect2]=[]
	for item in parent.get_children():
		var model:Node3D=item.get_child(0)
		var mesh:MeshInstance3D=model.get_child(0)
		var pose:Transform3D=item.transform*model.transform*mesh.transform
		var box:=pose*mesh.get_aabb()
		var footprint:=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
		expect(pose.basis.get_scale().is_equal_approx(Vector3.ONE),good+" unchanged scale")
		var dimensions:=mesh.get_aabb().size
		expect(Vector2(dimensions.x,dimensions.z).distance_to(size)<.002,good+" full dimensions")
		expect(deck.encloses(footprint) and absf(box.position.y-floor_y)<.001,good+" sits inside deck")
		if good in ["home_appliances","furniture"] and floor_y>0 and deck.size.x<2:
			expect(footprint.position.x>=-.55 and footprint.end.x<=.55,good+" clears pickup wheel arches")
		var parts:=[footprint]
		if good=="motor" and floor_y>0:
			# Only the last 14 cm of the 75 mm shaft may interleave, never the housing.
			var rearward:=pose.basis.z.z>0
			var start:=footprint.position.y
			var shaft_z:=footprint.end.y-.14 if rearward else start
			parts=[Rect2(footprint.position.x,start if rearward else start+.14,footprint.size.x,footprint.size.y-.14),
				Rect2(footprint.get_center().x-.038,shaft_z,.076,.14)]
		for part in parts:
			for other in occupied:
				expect(not other.intersects(part),good+" clear of neighbours")
		occupied.append_array(parts)

func check_electrical() -> void:
	var sizes:={"transformer":1.65,"chips":0.145,"printed_circuit_board":0.265,"motor":0.74,"computers":0.70}
	for good in sizes:
		var raw:Node3D=Cargo.MODELS[good].instantiate()
		var first:MeshInstance3D=raw.get_child(0)
		var box:=first.transform*first.get_aabb()
		for part in raw.get_children():
			box=box.merge(part.transform*part.get_aabb())
		expect(absf(maxf(box.size.x,box.size.z)-sizes[good])<0.003,good+" world scale")
		if good=="printed_circuit_board":
			var green:=0
			for color in first.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]:
				if color.g>0.2 and color.r<0.06 and color.b<color.g: green+=1
			expect(green>100,"Green solder mask survives export and import")
		raw.free()

	var vehicle:=Node3D.new()
	for good in Cargo.Electrical.LAYOUT:
		for kind in Cargo.BEDS:
			var bed:Dictionary=Cargo.BEDS[kind]
			var cart:={"vehicle_kind":kind,"id":73,"cargo":{}}
			var previous:Array[Transform3D]=[]
			var limit:=Cargo.Carts.room_for(cart,good)
			if limit==0: continue
			for quarter in range(1,mini(4,limit)+1):
				cart.cargo[good]=mini(limit,roundi(limit*quarter/4.0)) if limit>=4 else quarter
				Cargo.update_vehicle(vehicle,cart)
				var pieces:Array[Transform3D]=[]
				var occupied:Array[Rect2]=[]
				var width:float={"pickup":1.60,"lorry":2.30,"cart":1.30,"wheelbarrow":0.66}[kind]
				var deck:=Rect2(-width/2,bed.first-bed.spacing/2,width,bed.rows*bed.spacing)
				if kind=="pickup": deck=Rect2(-0.80,0.36,1.60,2.08)
				if kind=="lorry" and good=="transformer":
					deck=Rect2(-1.223,-3.613,2.446,11.639)
				var cargo:=vehicle.get_node("Cargo")
				if good=="transformer":
					expect(cargo.get_child_count()==cart.cargo[good],kind+" one visible transformer per unit")
				if good=="printed_circuit_board" and kind in ["pickup","lorry"]:
					var stacks:=3 if kind=="pickup" else 25
					var height:=10 if kind=="pickup" else 20
					expect(cargo.get_child_count()==stacks*quarter,kind+" fills one quarter of the board stacks per step")
					for stack in cargo.get_children():
						expect(stack.get_child(0).get_child_count()==height,kind+" complete board stack")
				for item in cargo.get_children():
					var model:Node3D=item.get_child(0)
					var last:=Vector3.ZERO
					for part in model.get_children():
						var t:Transform3D=item.transform*model.transform*part.transform
						var box:AABB=t*part.get_aabb()
						var rect:=Rect2(box.position.x,box.position.z,box.size.x,box.size.z)
						if good=="transformer":
							expect(t.basis.get_scale().is_equal_approx(Vector3.ONE),kind+" retains full transformer scale")
							if kind=="lorry":
								var column:float=-0.56 if item.get_index()%2==0 else 0.56
								expect(is_equal_approx(t.origin.x,column),"All seven transformer rows share the same column centres")
						expect(deck.grow(0.001).encloses(rect),kind+" fits "+good)
						if good=="printed_circuit_board" and part.get_index()>0:
							var delta:Vector3=part.position-last
							var offset:=Vector2(delta.x,delta.z).length()
							expect(absf(delta.y-part.get_aabb().size.y)<0.0001 and offset>=0.004 and offset<=0.015,"Boards stack with a small stagger")
						else:
							expect(absf(box.position.y-bed.floor)<0.002,kind+" supports "+good)
						last=part.position
						if kind=="pickup" and rect.position.y<1.82 and rect.end.y>1.04:
							expect(rect.position.x>=-0.55 and rect.end.x<=0.55,good+" clears wheel arches")
						if part.get_index()==0 or good!="printed_circuit_board":
							for other in occupied: expect(not rect.intersects(other),kind+" no overlap "+good)
							occupied.append(rect)
						pieces.append(t)
				if good=="printed_circuit_board": expect(pieces.size()==cart.cargo[good],"One board per unit")
				expect(pieces.size()>previous.size(),kind+" adds "+good+" each quarter")
				for i in previous.size():
					expect(previous[i].is_equal_approx(pieces[i]),kind+" stable "+good+" as it fills")
				previous=pieces
			if good=="transformer": continue
			var first_basis:=previous[0].basis
			expect(previous.any(func(t): return not t.basis.is_equal_approx(first_basis)),kind+" varies "+good+" orientation")
	for amount in [1,2,3,4,5,6,13,14,12,1]:
		Cargo.update_vehicle(vehicle,{"vehicle_kind":"lorry","cargo":{"transformer":amount}})
		expect(vehicle.get_node("Cargo").get_child_count()==amount,"Transformer count updates within a fill step")
	for kind in ["pickup","lorry"]:
		var amounts:=[1,2,9,10,11,12,13,60,119,120,4] if kind=="pickup" else [1,19,20,21,400,401,1999,2000,4]
		for amount in amounts:
			Cargo.update_vehicle(vehicle,{"vehicle_kind":kind,"cargo":{"printed_circuit_board":amount}})
			var parts:=vehicle.get_node("Cargo").find_children("*","MeshInstance3D",true,false)
			expect(parts.size()==amount,kind+" board count updates within one fill step")
	vehicle.free()

func check_tyres() -> void:
	var pile:=Node3D.new()
	Cargo.pile(pile,"tyre",5)
	expect(pile.get_child_count()==5 and pile.get_child(4).position.y==0,"Fifth tyre starts a second stack")
	var mesh:MeshInstance3D=pile.get_child(0).get_child(0)
	var size:=mesh.get_aabb().size
	expect(absf(size.x-.62)<.005 and absf(size.y-.202)<.002,"Full sized tyre")
	pile.free()
	for kind in ["pickup","lorry"]:
		var truck:=Node3D.new()
		var cart:={"vehicle_kind":kind,"cargo":{}}
		var limit:=10 if kind=="pickup" else 216
		var floor_y:float=Cargo.BEDS[kind].floor
		var deck:=Rect2(-.804,.329,1.608,2.135) if kind=="pickup" else Rect2(-1.223,-3.613,2.446,11.639)
		var positions:Array[Vector3]=[]
		for i in limit:
			var at:Vector3=Cargo.Carts.Tyres.pose(kind,i,floor_y).origin
			expect(deck.encloses(Rect2(Vector2(at.x,at.z)-Vector2(.31,.31),Vector2(.62,.62))),kind+" tyre within bed")
			if kind=="pickup" and at.z+.31>1.04 and at.z-.31<1.82:
				expect(absf(at.x)+.31<.475,"Tyre between arches")
			for prev in positions:
				if absf(at.y-prev.y)<size.y:
					expect(at.distance_to(prev)>=.62,kind+" tyres clear one another")
			positions.append(at)
		for n in [1,2,limit]:
			Cargo.Carts.load_cargo(cart,"tyre",n-Cargo.Carts.count(cart))
			Cargo.update_vehicle(truck,cart)
			var stack:MultiMeshInstance3D=truck.get_node("Cargo/Tyres")
			expect(stack.multimesh.instance_count==n,kind+" one tyre per unit")
		expect(Cargo.Carts.full(cart) and Cargo.Carts.load_cargo(cart,"tyre",1)==0,kind+" no tyre overflow")
		cart.cargo.clear()
		Cargo.update_vehicle(truck,cart)
		expect(not truck.has_node("Cargo"),kind+" unloaded tyres")
		truck.free()
