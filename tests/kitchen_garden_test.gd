extends SceneTree
const Row=preload("res://scripts/recipe_row.gd")
const Menu=preload("res://scripts/build_catalog.gd")
const SAVE="res://test-results/garden.json"
var checks:=0
var failures:=0

func check(ok: bool,label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func world() -> WorldState:
	var w:=WorldState.new()
	w.needs_enabled=false
	for token in w.stock: w.stock[token]=0.
	return w

func place(w: WorldState,kind: String,tile:=Vector2i(10,10),turns:=0) -> BuildingData:
	var b:=w.place_building(kind,tile,turns,true)
	check(b!=null,"Place "+kind+" / "+(w.placement_error(kind,tile,turns,-1,true) if b==null else "ok"))
	return b

func staff(w: WorldState,b: BuildingData) -> void:
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.health=6
	s.position=Definitions.tile_center(b.work_tiles().filter(func(tile): return w.walkable(tile))[0])
	w.settlers.append(s)
	check(w.assign(s,"Work",b.id),"Assign "+b.kind)
	s.path.clear()
	s.position=Definitions.tile_center(s.work_tile)

func finish(w: WorldState,b: BuildingData) -> void:
	b.progress=Definitions.recipe_for(b.kind,b.current_recipe).duration-1
	w._production_tick(b)

func kitchens() -> void:
	check(not Definitions.BUILDINGS.has("oven"),"Retire standalone oven")
	var groups:=Menu.grouped_buildings()
	var early:=world()
	var kiln:=place(early,"kiln")
	if kiln==null: return
	staff(early,kiln)
	check(kiln.current_recipe=="kiln" and not early.set_recipe(kiln,"cook_food"),"Keep brick default and advanced meals off kiln")
	for item in [["fish","cooked_fish"],["mushrooms","cooked_mushrooms"],["meat","cooked_meat"]]:
		check(early.set_recipe(kiln,"cook_"+item[0]),"Early kiln cooking")
		early.stock[item[0]]=3
		early.stock.wood=1
		finish(early,kiln)
		check(early.stock[item[1]]==3 and early.stock.wood==0 and early.stock[item[0]]==0,"Cook without research")
	for meal in ["bread","cooked_rice","cooked_food","cooked_food@5","tinned_goods@2","preserved_fruit"]:
		var eater_world:=world()
		eater_world.needs_enabled=true
		eater_world.stock[meal]=1
		var eater:=SettlerData.new()
		eater.food_seconds=0
		eater.position=Definitions.tile_center(eater_world.depot)
		eater_world.settlers.append(eater)
		eater_world.advance(Definitions.TICK)
		check(eater.eating and eater.last_eaten_day==-1,"Meal reserved before credit "+meal)
		eater_world.advance(Definitions.SECONDS_PER_HOUR-eater_world.elapsed)
		check(eater.last_eaten_day==0 and not eater.starving and eater_world.stock[meal]==0,"Eat "+meal)
	var batches:=[
		["cook_food",{"vegetables":10,"meat":5,"flour":5,"water":5},"cooked_food",5],
		["bake_bread",{"water":1,"flour":1},"bread",1],
		["cook_rice",{"rice":1},"cooked_rice",1]]
	for kind in Definitions.KITCHENS:
		var w:=world()
		check(kind in groups.amenities and not w.placement_error(kind,Vector2i(10,10),0,-1,true).is_empty(),"Kitchen research gate")
		w.research.cheat_unlock_all=true
		var b:=place(w,kind)
		if b==null: continue
		check(b.work_tiles().size()==Definitions.kitchen_hearths(kind).size()*2,"Access for every operator")
		staff(w,b)
		for batch in batches:
			var id:String=batch[0]
			var inputs:Dictionary=batch[1]
			check(w.set_recipe(b,id) and Definitions.RECIPE_DEFS[id].validate(Definitions.GOODS).is_empty(),kind+" selects "+id)
			for token in w.stock: w.stock[token]=0.
			for key in inputs: w.stock[key]=inputs[key]
			for key in inputs:
				w.stock[key]-=1
				var before:=w.stock.duplicate()
				b.progress=0
				w._production_tick(b)
				check(b.progress==0 and w.stock==before and b.status.begins_with("Needs"),"Wait for "+key+" in "+id)
				w.stock[key]+=1
			finish(w,b)
			check(w.stock[batch[2]]==batch[3] and w.stock.values().reduce(func(a,v): return a+v,0.)==batch[3],"Exact "+id+" including no hidden fuel or double hides")
			check(w.food_total()==batch[3],"Daily meal count "+id)
		if kind=="improvised_kitchen":
			w.set_recipe(b,"cook_fish")
			b.progress=300
			w.save_to(SAVE)
			var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(SAVE))
			data.buildings[0].merge({"kind":"oven","building_type":"oven","name":"Oven"},true)
			var file:=FileAccess.open(SAVE,FileAccess.WRITE)
			file.store_string(JSON.stringify(data))
			file.close()
			var loaded:=WorldState.load_from(SAVE)
			var old:=loaded.buildings[0]
			check(old.kind==kind and old.display_name=="Improvised Kitchen" and old.current_recipe=="cook_fish" and old.progress==300,"Legacy oven retains work")

func crops() -> void:
	var map:=world()
	map.create_map()
	# Founders now arrive carrying supplies. Free the gatherer's two slots.
	map._empty_hands(map.settlers[0])
	var plots:=map.resources.filter(func(r): return r.good=="vegetables")
	check(plots.size()==20,"One deposit per garden")
	for r in plots:
		check(map.assign_resource(map.settlers[0],r.id),"Reach garden %d"%r.id)
	if not plots.is_empty():
		var s:=map.settlers[0]
		var r:Dictionary=plots.back()
		map.advance(Definitions.TICK)
		s.position=Definitions.tile_center(s.work_tile)
		s.path.clear()
		s.task_progress=Definitions.GATHER_CYCLE_SECONDS-1
		map.advance(Definitions.TICK)
		check(s.carried_good=="vegetables" and s.carried_amount==2 and int(r.quantity)==8,"Gather a hand load from a backyard")
		map.save_to(SAVE)
		var loaded:=WorldState.load_from(SAVE)
		check(int(loaded.resources[r.id].quantity)==8 and loaded.resources.size()==map.resources.size(),"Save garden stocks without respawning")
	for i in 4:
		var w:=world()
		var kind:String=Definitions.GARDENS[i]
		var b:=place(w,kind)
		if b==null: continue
		var side:int=[2,3,6,15][i]
		check(b.footprint()==Vector2i(side,side) and kind in Menu.grouped_buildings().extraction,"Footprint "+kind)
		var water:int=[0,1,4,12][i]
		w.stock.water=water
		if i<3:
			w._production_tick(b)
			check(b.progress==0,"Manual crop requires worker")
			staff(w,b)
		else: check(b.worker_capacity()==0,"No operator at G4")
		if water:
			w.stock.water-=1
			w._production_tick(b)
			check(b.progress==0 and w.stock.water==water-1,"No irrigation without water")
			w.stock.water+=1
		if i==3:
			w.advance(Definitions.DAY_SECONDS-Definitions.TICK)
			check(w.stock.vegetables==0 and w.stock.water==water and b.progress>0,"Automatic work holds inputs until harvest")
			w.advance(Definitions.TICK)
		else: finish(w,b)
		check(w.stock.water==0 and w.stock.vegetables==[1,4,16,100][i],"Harvest "+kind)
		b.enabled=false
		b.progress=0
		w.stock.water=water
		w._production_tick(b)
		check(b.progress==0 and w.stock.water==water,"Paused garden")

func irrigation() -> void:
	var w:=world()
	check(w.place_building("pump",Vector2i(10,10),0,true)==null,"Pump still needs nearby water")
	w.water_tiles[Vector2i(8,10)]=true
	var pump:=place(w,"pump")
	var pipe:=place(w,"water_pipe",Vector2i(12,11))
	place(w,"water_pipe",Vector2i(13,11))
	place(w,"water_pipe",Vector2i(14,11))
	var corner:=place(w,"water_pipe_elbow",Vector2i(15,11),3)
	# Rotate west-facing inlet north. Six tiles wide, inlet at local (0,3).
	var garden:=place(w,"garden_g3",Vector2i(13,12),1)
	if pump==null or pipe==null or corner==null or garden==null: return
	staff(w,pump)
	staff(w,garden)
	finish(w,pump)
	check(garden.inventory_buffers.get("water")==4 and w.ground_goods.is_empty() and w.stock.water==0,"Straight and elbow fill the rotated garden inlet")
	check(Row.availability(w,garden,Definitions.recipe_for(garden.kind)).ready,"Inspector counts piped water")
	finish(w,pump)
	check(w.ground_goods.size()==1 and w.ground_goods[0].quantity==4,"Surplus stays haulable")
	w.save_to(SAVE)
	var loaded:=WorldState.load_from(SAVE)
	check(loaded.get_building(garden.id).inventory_buffers.get("water")==4,"Piped water survives save")
	finish(w,garden)
	check(w.stock.vegetables==16 and garden.inventory_buffers.get("water")==0,"Use delivered water once")
	pipe.enabled=false
	finish(w,pump)
	check(garden.inventory_buffers.get("water")==0,"Disabled pipe blocks delivery")
	garden.inventory_buffers.water=1
	w.stock.water=4
	finish(w,garden)
	check(w.stock.water==1 and garden.inventory_buffers.water==0 and w.stock.vegetables==32,"Blend sources, drain inlet first")

func _init() -> void:
	DirAccess.make_dir_recursive_absolute("res://test-results")
	var view:=WorldView.new()
	var visuals=preload("res://scripts/garden_view.gd")
	for kind in Definitions.GARDENS+Definitions.WATER_PIPES:
		var b:=BuildingData.new()
		b.kind=kind
		var node:=Node3D.new()
		if kind in Definitions.GARDENS:
			visuals.new().build(node,b)
			check(node.has_node("Glass")==(kind in ["garden_g3","garden_g4"]),"Glass by grade")
			check(node.has_node("Gantry")==(kind=="garden_g4"),"Automation by grade")
			if node.has_node("Lights"):
				b.operation_working=true
				visuals.sync(node,preload("res://scripts/snapshot_record.gd").new(b),.5)
				if kind=="garden_g4": check(node.get_node("Gantry").position.z>13,"Gantry traverses the beds")
				check(node.get_node("Lights").visible and node.get_node("GrowLight").visible,"Running grow lights")
		else: visuals.pipe(view,node,kind)
		node.free()
	view.operations.free()
	view.free()
	kitchens()
	crops()
	irrigation()
	print("KITCHEN_GARDEN_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
