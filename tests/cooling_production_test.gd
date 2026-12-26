extends SceneTree
## Cooling Stations, the Coolant Tanks that feed them and the Liquid Storage and Pumps that fill those.
const I=preload("res://scripts/graded_inventory.gd")
const Row=preload("res://scripts/recipe_row.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Coolant=preload("res://scripts/coolant.gd")
const Power=preload("res://scripts/power_factory.gd")
const STATION:=Vector2i(22,20)
const TANK:=STATION+Vector2i(7,2) # turned three times, so its north outlet faces west, onto the station
const BRACED:=STATION+Vector2i(7,0) # the same for the grade 1 tank, which is a tile longer and has its outlet elsewhere
const MOULD:=Vector2i(0,-18) # from a station to the casting wheel whose outlet it touches
const HOURLY:=60 # ticks
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float) -> bool: return absf(a-b)<.001
func world() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock={}
	return w
func hire(w:WorldState,b:BuildingData) -> SettlerData:
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
	s.position=Definitions.tile_center(Vector2i(65,55)); w.assign(s,"Work",b.id)
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	return s
func fixture(tank_kind:="coolant_tank_g1",with_mould:=true) -> Dictionary:
	var w:=world()
	var source=w.place_building("casting_mould",STATION+MOULD,0,true) if with_mould else null
	var b=w.place_building("cooling",STATION,0,true)
	var tank=w.place_building(tank_kind,BRACED if tank_kind=="coolant_tank_g1" else TANK,3,true) if not tank_kind.is_empty() else null
	w.industry.rebuild(w)
	return {"world":w,"source":source,"building":b,"tank":tank,"worker":hire(w,b)}

func _init() -> void:
	catalogue(); batches(); shortages(); sharing(); filling(); models(); level()
	print("COOLING_PRODUCTION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)

func catalogue() -> void:
	for g in 4:
		var tank:Dictionary=Definitions.BUILDING_TYPES[Coolant.TANKS[g]]; var store:Dictionary=Definitions.BUILDING_TYPES[Coolant.STORES[g]]
		expect(tank.storage_capacity==500 and Coolant.gives(tank.id)==[5,10,20,40][g],"Coolant Tank G%d holds 500 and gives its rate"%(g+1))
		expect(store.storage_capacity==[500,1000,1600,2400][g],"Liquid Storage G%d capacity"%(g+1))
		expect(Vector2i(int(tank.footprint[0]),int(tank.footprint[1]))==Vector2i(6 if g==0 else 5,3) and Vector2i(int(store.footprint[0]),int(store.footprint[1]))==Vector2i(5 if g==0 else 4,3),"Tank 12 x 6 m at grade 1 and 10 x 6 m above it; storage 10 x 6 m and 8 x 6 m, G%d"%(g+1))
		expect(tank.grade==g+1 and store.grade==g+1 and not tank.get("prototype",false) and not store.get("prototype",false),"Working buildings, G%d"%(g+1))
		expect(Coolant.NEEDS[g]==[5.,5.,10.,20.][g],"Station need, G%d"%(g+1))
	for kind in Coolant.STATIONS: expect(Coolant.needs(kind)==5.,kind+" needs 5 an hour")
	for r in Definitions.RECIPES.values():
		if r.get("building_type") in Coolant.STATIONS: expect(r.consumes.all(func(e): return e.good!="water"),r.id+" takes no Water by the batch")

func batches() -> void:
	for grade in [1,2]:
		var f:=fixture(); var w:WorldState=f.world; var b:BuildingData=f.building
		var recipe:Dictionary=Definitions.RECIPES["cool_steel_g"+str(grade)]
		var batch:float=recipe.consumes[0].qty
		f.source.inventory_buffers={I.key("hot_cast_steel",grade):2.*batch}; w.stock.water=99
		expect(not Row.availability(w,b,recipe).ready,"The recipe row waits for coolant")
		w.industry.finish_stage(w,b)
		expect(b.status.contains("Coolant Tank is empty") and b.progress==0 and I.quantity(f.source.inventory_buffers,"hot_cast_steel")==2.*batch,"An empty tank takes no steel: "+b.status)
		f.tank.inventory_buffers.water=100.
		expect(Row.availability(w,b,recipe).ready,"Coolant makes the row ready")
		w.industry.tick(w)
		expect(b.progress>0 and b.current_recipe==recipe.id and b.status=="Cooling steel","Incoming steel selects correct grade: "+b.status)
		expect(w.stock.water==99,"Storage's Water is left alone")
		var prior:=b.progress; var held:=Coolant.stored(f.tank)
		f.worker.job="Idle"; w.industry.tick(w)
		expect(b.progress==prior and b.status.contains("worker") and Coolant.stored(f.tank)==held,"No worker: no work and no coolant used")
		f.worker.job="Work"
		var loaded:=BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
		loaded.progress=recipe.duration-1
		w.buildings[w.buildings.find(b)]=loaded; b=loaded; w.industry.rebuild(w)
		w.industry.tick(w)
		expect(b.batches==1 and I.quantity(b.inventory_buffers,"hot_cast_steel")==0,"A saved batch completes")
		var quantity:=0
		for pile in w.ground_goods:
			if pile.good=="steel" and pile.grade==grade: quantity+=pile.quantity
		expect(quantity==(6 if grade==1 else 2),"Exactly one batch of grade-preserving Steel: %d"%quantity)
	var f:=fixture(); var w:WorldState=f.world; var b:BuildingData=f.building
	f.source.inventory_buffers={"hot_cast_steel":10}; f.tank.inventory_buffers.water=100.
	w.industry.tick(w); var solo:=b.progress
	hire(w,b); b.progress=0; w.industry.tick(w)
	expect(near(b.progress,solo),"A second cooling worker adds no speed")

func shortages() -> void:
	var f:=fixture(""); var w:WorldState=f.world; var b:BuildingData=f.building
	f.source.inventory_buffers={"hot_cast_steel":10}
	w.industry.finish_stage(w,b); expect(b.status.begins_with("Connect a Coolant Tank"),"Says a tank is missing: "+b.status)
	# Any grade of tank serves the station, which only draws its 5 an hour.
	for kind in Coolant.TANKS:
		f=fixture(kind); w=f.world; b=f.building
		f.source.inventory_buffers={"hot_cast_steel":99}; f.tank.inventory_buffers.water=500.
		for i in HOURLY: w.industry.tick(w)
		expect(near(Coolant.stored(f.tank),495.),kind+" gave 5 in an hour: "+str(Coolant.stored(f.tank)))
	# The last drops give a slower minute, then it stops.
	f.tank.inventory_buffers.water=5./60./2.; b.progress=0; w.industry.tick(w)
	var slow:=b.progress; expect(near(b.stats.coolant,.5) and slow>0,"Half the coolant, half the speed")
	w.industry.tick(w); expect(b.progress==slow and b.status.contains("empty"),"Then it waits: "+b.status)

func sharing() -> void:
	for grade in [1,2]:
		var f:=fixture(Coolant.TANKS[grade-1]); var w:WorldState=f.world; var a:BuildingData=f.building
		# The next casting wheel stands beside the first, and three pipes pass the coolant on.
		var mould=w.place_building("casting_mould",STATION+Vector2i(-10,0)+MOULD,0,true)
		for x in 3: w.place_building("water_pipe",STATION+Vector2i(x-3,3),0,true)
		var b=w.place_building("cooling",STATION+Vector2i(-10,0),0,true); hire(w,b); w.industry.rebuild(w)
		for m in [f.source,mould]: m.inventory_buffers={"hot_cast_steel":99}
		f.tank.inventory_buffers.water=500.
		expect(Coolant.source(w,b)==f.tank and Coolant.served(w,f.tank)==[a,b],"The second station is fed through the first")
		for i in HOURLY: w.industry.tick(w)
		expect(near(Coolant.stored(f.tank),500.-[5.,10.][grade-1]),"Grade %d tank gives %d an hour: %s"%[grade,[5,10][grade-1],Coolant.stored(f.tank)])
		expect(a.status=="Cooling steel","The first station keeps cooling")
		var seen:=WorldSnapshot.new(w); var shown=seen.get_building(b.id) # what the view and the inspector are given
		expect(Coolant.source(seen,shown)!=null and Coolant.source(seen,shown).id==f.tank.id and Coolant.served(seen,seen.get_building(f.tank.id)).size()==2,"The inspector knows the tank and its stations")
		expect(Coolant.issue(seen,shown).is_empty() and Coolant.hint(seen,shown).contains("500"),"And reads its level: "+Coolant.hint(seen,shown))
		expect(b.status==("Its Coolant Tank already gives all it can" if grade==1 else "Cooling steel"),"Second station on a grade %d tank: %s"%[grade,b.status])

func filling() -> void:
	# Storage touching the tank's inlet: the grade 1 tank is turned three times, so its inlet faces south, on the works' outer edge.
	# The grade 1 storage lets out on its east side, the others still on their west side, so they are turned differently.
	for g in 4:
		var f:=fixture("coolant_tank_g1",false); var w:WorldState=f.world
		var store=w.place_building(Coolant.STORES[g],BRACED+Vector2i(0,6),3 if g==0 else 1,true); w.industry.rebuild(w)
		expect(w.industry.connected(w,f.tank,"liquid_in")==store,"Liquid Storage G%d plugs into the tank"%(g+1))
		store.inventory_buffers.water=600.; w.industry.tick(w)
		expect(near(Coolant.stored(f.tank),.5) and near(Coolant.stored(store),599.5),"A grade 1 pipe lets through 30 an hour: %s"%Coolant.stored(f.tank))
		f.tank.inventory_buffers.water=499.8; store.inventory_buffers.water=100.2; w.industry.tick(w)
		expect(near(Coolant.stored(f.tank),500.) and near(Coolant.stored(store),100.),"The tank fills to 500 and the rest stays in storage")
		expect(near(Coolant.fill(store,9999.),Coolant.capacity(store.kind)-100.),"Storage G%d stops at its capacity"%(g+1))
	# A Pump's outlet is lower than the ports between tanks; the inlet has a flange at both heights.
	for kind in ["liquid_storage_g1","coolant_tank_g3"]:
		for pipes in [1,3]:
			var w:=world(); w.water_tiles[Vector2i(28,30)]=true; var pump=w.place_building("pump",Vector2i(30,30),0,true)
			for i in pipes: w.place_building("water_pipe",Vector2i(32+i,31),0,true)
			# The inlet faces west, at the vessel's middle row: the grade 1 storage's own way, the others turned twice.
			var vessel=w.place_building(kind,Vector2i(32+pipes,30),0 if kind=="liquid_storage_g1" else 2,true); w.industry.rebuild(w)
			expect(w.industry.irrigate(w,pump,4.)==0. and Coolant.stored(vessel)==4.,"Pump fills %s through %d pipes"%[kind,pipes])
			vessel.inventory_buffers.water=Coolant.capacity(kind)-1.
			expect(w.industry.irrigate(w,pump,4.)==3.,"What does not fit is left at the Pump")

	# Storage, tank and station apart, joined by Water Pipe; a gap in the pipe stops the coolant.
	var w:=world(); var b=w.place_building("cooling",STATION,0,true)
	var tank=w.place_building("coolant_tank_g3",STATION+Vector2i(10,2),3,true); var links:Array=[]
	for i in 3: links.append(w.place_building("water_pipe",STATION+Vector2i(7+i,3),0,true))
	w.industry.rebuild(w); expect(Coolant.source(w,b)==tank,"Water Pipe carries coolant to a station")
	var store=w.place_building("liquid_storage_g4",STATION+Vector2i(10,-4),3,true) # its west outlet faces south, two tiles off
	for i in 2: expect(w.place_building("water_pipe",STATION+Vector2i(11,i),1,true)!=null,"Pipe laid between storage and tank")
	expect(store!=null,"Storage placed")
	if store!=null: store.inventory_buffers.water=2400.
	w.industry.dirty=true; w.industry.tick(w); expect(near(Coolant.stored(tank),.5) and store!=null and near(Coolant.stored(store),2399.5),"Water Pipe carries Water from storage to a tank: %s"%Coolant.stored(tank))
	w.industry.tick(w); expect(w.buildings.filter(func(q): return q.kind=="water_pipe" and q.status.begins_with("Carrying Water")).size()==2,"And the two pipes say so")
	w.buildings.erase(links[1]); w.industry.dirty=true; expect(Coolant.source(w,b)==null,"A gap in the pipe cuts it off")

## The grade 1 tank shows how much water it holds.
func level() -> void:
	const View:=preload("res://scripts/coolant_tank_view.gd")
	var model:Node3D=Power.create(View.KIND); var pool:Node3D=model.find_child("Pool",true,false); var pointer:Node3D=model.find_child("Float",true,false)
	expect(near(pool.position.y,View.FULL) and near(pointer.position.y,View.FULL),"Drawn full: %s"%pool.position.y)
	var steel:=(model.find_child("Steel_near",true,false) as MeshInstance3D).mesh.get_faces().size()/3; expect(steel<40000,"%d triangles close by"%steel)
	var last:=9.; var mark:=9.
	for share in [1.,.75,.4,.05]:
		View.sync(model,share); expect(near(pool.position.y,lerpf(View.FLOOR,View.FULL,share)) and pool.visible,"Water stands at %s"%share)
		expect((share==1. or pool.position.y<last) and (share==1. or pointer.position.y<mark),"Water and pointer fall together"); last=pool.position.y; mark=pointer.position.y
	View.sync(model,0.); expect(not pool.visible and pointer.position.y>View.FLOOR,"Empty: no water, the pointer at the foot of its board")
	model.free()
	# So does the grade 1 storage, under its glass roof and in the window on its front.
	const Store:=preload("res://scripts/liquid_store_view.gd")
	model=Power.create(Store.KIND); pool=model.find_child("Pool",true,false); var gauge:Node3D=model.find_child("Gauge",true,false); var steel_store:=(model.find_child("Steel_near",true,false) as MeshInstance3D).mesh.get_faces().size()/3
	expect(steel_store<32000,"%d triangles close by"%steel_store)
	for share in [1.,.6,.2]:
		Store.sync(model,share); expect(pool.visible and gauge.visible and near(pool.position.y,lerpf(Store.FLOOR,Store.FULL,share)),"Storage water stands at %s"%share)
		expect(near(gauge.position.y+gauge.scale.y,pool.position.y),"The window shows the same level as the roof: %s and %s"%[gauge.position.y+gauge.scale.y,pool.position.y])
	Store.sync(model,0.); expect(not pool.visible and not gauge.visible,"Empty storage shows no water"); model.free()

func models() -> void:
	for kind in Coolant.TANKS+Coolant.STORES:
		var model:Node3D=Power.create(kind); expect(model!=null,"Model of "+kind)
		if model==null: continue
		var box:=AABB(); var site:Dictionary=Definitions.BUILDING_TYPES[kind]
		for mesh in model.find_children("*","MeshInstance3D",true,false):
			box=box.merge(mesh.get_aabb())
			for i in mesh.mesh.get_surface_count(): expect(mesh.get_surface_override_material(i)!=null,"Material %d of %s"%[i,kind])
		expect(box.position.x>=-site.footprint[0]-.02 and box.end.x<=site.footprint[0]+.02 and box.position.z>=-site.footprint[1]-.02 and box.end.z<=site.footprint[1]+.02,kind+" stays on its plot")
		expect(absf(box.end.y-site.hit_height)<.25,kind+" height matches the catalogue: "+str(box.end.y))
		for port in site.ports: expect(model.find_child("Port_"+port.id,true,false)!=null,kind+" marks "+port.id)
		model.free()
