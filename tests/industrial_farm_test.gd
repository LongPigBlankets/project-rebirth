extends SceneTree
const Construction=preload("res://scripts/construction.gd")
const Menu=preload("res://scripts/build_catalog.gd")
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

const Visual=preload("res://scripts/industrial_farm_view.gd")
const Trucks=preload("res://scripts/cart_logistics.gd")
const Modules=preload("res://scripts/industrial_modules.gd")

func check_meadow() -> void:
	var w:=WorldState.new()
	w.create_map()
	for token in w.stock: w.stock[token]=10000
	for i in 2:
		var kind:String=Definitions.INDUSTRIAL_FARMS[i]
		var t:=Vector2i(70,102+29*i)
		var planned:=Construction.plan(w,kind)
		check(planned.get("loan","")=="construction_equipment" and not planned.items.has("construction_equipment"),"Borrow construction equipment once")
		var err:=w.placement_error(kind,t,0)
		check(err.is_empty(),"Meadow placement "+kind+" "+err)
		if not err.is_empty(): continue
		var b:=w.place_building(kind,t,0)
		check(b!=null and b.under_construction,"Start building "+kind)
		if b==null: continue
		check(Rect2i(65,100,60,60).encloses(Rect2i(b.tile,b.footprint())),"Whole farm on the meadow")
		check(not w.navigation.get_id_path(w.depot,b.entrance_tile()).is_empty(),"Camp to farm access "+kind)

func _init() -> void:
	check_meadow()
	for kind in Definitions.INDUSTRIAL_FARMS:
		var second:bool=kind.ends_with("2")
		var area:=3744 if second else 2880
		for turn in 4:
			var w:=world()
			w.research.cheat_unlock_all=true
			var pos:=Vector2i(60,-65)
			if turn%2:
				for x in range(1,99,3):
					pos=Vector2i(x,-73)
					if w.placement_error(kind,pos,turn,-1,true).is_empty(): break
			var b:=place(w,kind,pos,turn)
			if b==null: continue
			var lane:=Definitions.farm_yard(b)
			check(lane.get_area()==30 and b.footprint().x*b.footprint().y==1250,"Dimensions")
			for i in 10:
				for j in 3:
					check(w.walkable(Definitions.farm_tile(b,Vector2i(i,j+22))),"Apron navigation")
			check(not w.walkable(Definitions.farm_tile(b,Vector2i(5,21))),"Crane bases remain blocked")
			var inlet:Dictionary=Modules.ports(b)[0]
			var expected:=b.world_position()+Vector3(-50,.35,-4).rotated(Vector3.UP,-turn*PI/2)
			check(inlet.position.distance_to(expected)<.01,"Rotated water port")
			if turn!=0: continue
			w.water_tiles[pos+Vector2i(-5,9)]=true
			var pump:=place(w,"pump",pos+Vector2i(-3,9))
			var pipe:=place(w,"water_pipe",pos+Vector2i(-1,10))
			if pump==null or pipe==null: continue
			var limit:float=inlet.storage_capacity
			check(w.industry.irrigate(w,pump,limit+7)==7 and b.inventory_buffers.water==limit,"Pump to tank with exact overflow")
			pipe.enabled=false
			b.inventory_buffers.water=0
			check(w.industry.irrigate(w,pump,6)==6 and b.inventory_buffers.water==0,"Isolated water pipe")
			var node:=Node3D.new()
			Visual.build(node,b)
			var panes:=node.find_child("FarmWindowglass",true,false) as MeshInstance3D
			check(panes!=null and panes.material_override==Visual.glass and Visual.glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA,"Transparent window mesh "+kind)
			if not second: staff(w,b)
			var crops:={}
			var ids:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
			for id in ids:
				var recipe:Dictionary=Definitions.recipe_for(kind,id)
				var crop:String=recipe.production.crop
				crops[crop]=true
				check(w.set_recipe(b,id),"Select "+id)
				Visual.sync(node,b,w,.1)
				for lod in ["Harvest","DistantHarvest"]:
					var mesh:MultiMesh=node.get_node(lod).multimesh
					check(mesh.mesh!=null and mesh.instance_count*24==area,"Crop patch "+lod+id)
				if crop in ["cotton","corn"]:
					check(recipe.produces[0].good==("fibre_crops" if crop=="cotton" else "grains"),"Harvest link "+id)
				var reference:float={"Base harvest":4,"Organic dressing":5,"Chemical dressing":6,"Advanced dressing":8}[recipe.production.label]
				check(is_equal_approx(recipe.produces[0].qty/float(area),reference/36.*1.25),"Area yield "+id)
				for line in recipe.consumes:
					if line.good=="water":
						b.inventory_buffers.water=line.qty-1
						w.stock.water=1
					else:w.stock["fertiliser"+("@"+str(line.min_grade) if line.min_grade>1 else "")]=line.qty
				var before:=b.batches
				w.ground_goods.clear()
				finish(w,b)
				check(b.batches==before+1 and w.stock.water==0 and b.inventory_buffers.water==0,"Complete "+id+" "+b.status)
				check(w.ground_goods.size()==1 and w.ground_goods[0].quantity==recipe.produces[0].qty and lane.has_point(w.ground_goods[0].cell),"Local harvest "+id)
			check(crops.size()==10,"Ten crops per grade")
			for type in ["pickup","lorry"]:
				var s:=SettlerData.new()
				s.id=w.next_id
				w.next_id+=1
				s.position=Definitions.tile_center(b.entrance_tile())
				w.settlers.append(s)
				var cart:=Trucks.create(w,b.entrance_tile(),type)
				cart.driver=s.id
				cart.fuel_metres=200
				s.cart_id=cart.id
				s.driving=true
				check(Trucks.assign_load(w,s,0,true),"Route into bay "+type)
				s.path.clear()
				s.position=Definitions.tile_center(w.ground_goods[0].cell)
				Trucks.collect(w,cart,s)
				check(Trucks.count(cart)>0,"Loaded "+type)
			node.free()
	print("Industrial farm checks ",checks," failures ",failures)
	quit(int(failures>0))
