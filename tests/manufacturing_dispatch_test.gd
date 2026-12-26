extends SceneTree

const View=preload("res://scripts/craft_works_view.gd")
const Dispatch=preload("res://scripts/manufacturing_dispatch.gd")
const Trucks=preload("res://scripts/cart_logistics.gd")
const JOB="order_moving_parts_1_a667cf9006bf"
var failures:=0
var w:=WorldState.new()
var core:BuildingData

func check(ok:bool,msg:String) -> void:
	if not ok:
		push_error(msg)
		failures+=1

func _init() -> void: run.call_deferred()

func run() -> void:
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var pos:=Vector2i(70,102)
	for x in range(-110,128,5):
		if w.placement_error(Dispatch.CORE,pos,0,-1,true).is_empty(): break
		pos=Vector2i(x,-73)
	core=w.place_building(Dispatch.CORE,pos,0,true)
	if core==null:
		push_error("Cannot place core")
		quit(1)
		return
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.job="Work"
	worker.workplace_id=core.id
	worker.inside_building=core.id
	worker.skills.mechanical=4
	worker.skills.metallurgy=4
	worker.skills.chemistry=4
	w.settlers.append(worker)
	check(w.set_recipe(core,JOB),"Set manufacturing order")
	check(not Dispatch.select(w,core,"belt_out_5"),"Reject unknown port")
	for kind in ["pickup","lorry"]:
		batch(kind,core.local_tile(Dispatch.BAYS[kind],-1))
		load_vehicle(kind)
	check_model()
	check_belts()
	check_catalogue()
	print("Manufacturing G2 · two vehicles, four belts and working motion · failures ",failures)
	quit(int(failures>0))

func prepare() -> void:
	var r:Dictionary=Definitions.RECIPES[JOB]
	w.stock={}
	w.ground_goods.clear()
	for t in w.Production.required(r,core):
		w.Inventory.add(w.stock,t.good,t.qty,t.min_grade)
	core.progress=r.duration-1

func batch(route:String,cell:Vector2i) -> void:
	prepare()
	check(Dispatch.select(w,core,route),"Choose "+route)
	var before:=core.batches
	w._production_tick(core)
	check(core.batches==before+1 and w.ground_goods.size()==1,route+" · "+core.status)
	if w.ground_goods.is_empty(): return
	var pile:Dictionary=w.ground_goods[0]
	var result:Dictionary=Definitions.RECIPES[JOB].produces[0]
	check(pile.cell==cell and pile.good==result.good and pile.grade==result.grade and pile.quantity==result.qty,"Delivery "+route+" "+str(pile))
	check(w.Inventory.quantity(w.stock,pile.good)==0,"No duplicate in stock")

func load_vehicle(kind:String) -> void:
	if w.ground_goods.is_empty(): return
	var pile:Dictionary=w.ground_goods[0]
	var driver:=SettlerData.new()
	driver.id=w.next_id
	w.next_id+=1
	driver.position=Definitions.tile_center(core.entrance_tile())
	w.settlers.append(driver)
	var cart:=Trucks.create(w,core.entrance_tile(),kind)
	cart.driver=driver.id
	cart.fuel_metres=500
	driver.cart_id=cart.id
	driver.driving=true
	check(Trucks.assign_load(w,driver,0,true),"Assign "+kind)
	driver.path.clear()
	driver.position=Definitions.tile_center(pile.cell)
	Trucks.collect(w,cart,driver)
	check(Trucks.count(cart)==Definitions.RECIPES[JOB].produces[0].qty and pile.quantity==0 and cart.cargo.get(w.Inventory.key(pile.good,pile.grade))==Definitions.RECIPES[JOB].produces[0].qty,"Load "+kind)

func check_belts() -> void:
	var columns:=[7,5,3,1]
	var belts:=[]
	for i in 4:
		batch(Dispatch.BELTS[i],core.local_tile(columns[i],-1))
		var tile:=core.local_tile(columns[i],-2)
		var kind:="flat_conveyor_g%d_single"%(i+1)
		var belt:=w.place_building(kind,tile,2,true)
		check(belt!=null,kind+" "+w.placement_error(kind,tile,2,-1,true))
		if belt==null: return
		belts.append(belt)
	for i in 4:
		var tile:=core.local_tile(columns[i]-(0 if i<2 else 1),-4)
		var kind:="flat_conveyor_g%d_double"%(i+1)
		var section:=w.place_building(kind,tile,2,true)
		check(section!=null,kind+" "+w.placement_error(kind,tile,2,-1,true))
		if section==null: return
	for i in 4:
		batch("auto",core.local_tile(columns[i],-5))
		batch(Dispatch.BELTS[i],core.local_tile(columns[i],-5))
	belts[0].enabled=false
	Dispatch.select(w,core,Dispatch.BELTS[0])
	prepare()
	var original:=w.stock.duplicate(true)
	var progress:=core.progress
	w._production_tick(core)
	check(w.ground_goods.is_empty() and w.stock==original and core.progress==progress and not core.operation_working,"Disabled belt blocks before spending")
	batch("auto",core.local_tile(columns[1],-5))

func check_model() -> void:
	var model:=Node3D.new()
	root.add_child(model)
	View.build(model,core,w)
	var probe:=BuildingData.new()
	probe.kind=core.kind
	probe.tile=core.tile
	for turn in 4:
		probe.quarter_turns=turn
		var size:=probe.footprint()
		var center:=Definitions.tile_center(probe.tile)+Vector3(size.x-1,0,size.y-1)
		for p in w.Industry.ports(probe):
			var marker:Node3D=model.find_child("Port_"+p.id,true,false)
			var local:Vector3=(p.position-center).rotated(Vector3.UP,turn*PI*.5)
			check(marker!=null and marker.position.distance_to(local)<.001,"Port "+p.id)
		for kind in Dispatch.BAYS:
			var marker:Node3D=model.find_child("Dispatch_"+kind,true,false)
			var tile:=probe.local_tile(Dispatch.BAYS[kind],-1)
			var local:Vector3=(Definitions.tile_center(tile)-center).rotated(Vector3.UP,turn*PI*.5)
			check(marker!=null and absf(marker.position.x-local.x)<1.0,"Bay "+kind)
	var home:={}
	for key in ["Towercarriage0","Towercarriage1","East4Forearm","East1Wrist","Line0Wrist","Liftplatform1","Liftplatform2"]:
		var part:Node3D=model.find_child(key,true,false)
		check(part!=null,"Missing "+key)
		if part!=null: home[part]=part.transform
	var moved:={}
	check(core.operation_working,"Order drives motion")
	for i in 40:
		View.sync(model,core,.5)
		for node in home:
			if not node.transform.is_equal_approx(home[node]): moved[node]=true
	for node in home:
		check(moved.has(node),"Working motion "+node.name)
		home[node]=node.transform
	core.operation_working=false
	View.sync(model,core,2.2)
	for node in home: check(node.transform==home[node],"Idle hold "+node.name)
	core.operation_working=true
	View.sync(model,core,2.2)
	check(home.keys().any(func(node): return node.transform!=home[node]),"Motion resumes")
	model.free()

func check_catalogue() -> void:
	var ids:Array=Definitions.BUILDING_TYPES[core.kind].allowed_recipes
	Dispatch.select(w,core,"belt_out_4")
	for id in ids:
		var r:Dictionary=Definitions.RECIPES[id]
		check(w.set_recipe(core,id),"Set "+id)
		w.stock={}
		w.production_state.clear()
		w.ground_goods.clear()
		for t in w.Production.required(r,core)+([r.production.catalyst] if r.production.has("catalyst") else []):
			w.Inventory.add(w.production_state if t.good in w.Production.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		core.progress=r.duration-1
		w._production_tick(core)
		var product:Dictionary=r.produces[0]
		check(w.ground_goods.size()==1,id+" · "+core.status)
		if w.ground_goods.size()!=1: continue
		var pile:Dictionary=w.ground_goods[0]
		check(pile.cell==core.local_tile(1,-5) and pile.good==product.good and pile.grade==product.grade and pile.quantity==product.qty,"Preserve grade and quantity "+id)
		if id=="order_motor_2_77ddbd632552":
			check(not SettlerData.new().can_carry(pile.good,pile.grade),"Keep motor truck-only")
			var path:="/tmp/rebirth-factory-%s.json"%OS.get_process_id()
			check(w.save_to(path)==OK,"Save waiting motor")
			var restored:=WorldState.load_from(path)
			check(restored!=null and restored.ground_goods.size()==1 and restored.ground_goods[0].good=="motor" and restored.ground_goods[0].grade==2,"Restore vehicle cargo")
			if restored!=null:
				var site:=restored.get_building(core.id)
				check(site.stats.get("dispatch")=="belt_out_4" and Dispatch.target(restored,site,site).get("cell")==pile.cell,"Restore dispatch route")
			DirAccess.remove_absolute(path)
			load_vehicle("lorry")
		for other in r.produces.slice(1):
			check(w.Inventory.quantity(w.stock,other.good,other.grade,other.grade)==other.qty,"Keep byproduct "+id)
	print("Graded factory dispatch orders ",ids.size())
