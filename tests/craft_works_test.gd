extends SceneTree
const View=preload("res://scripts/craft_works_view.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Construction=preload("res://scripts/construction.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func exercise(kinds:Array,counts:Array,moving:Array,size:Vector2i) -> void:
	var orders:={}
	for i in kinds.size():
		var kind:String=kinds[i]
		var w:=WorldState.new()
		w.needs_enabled=false
		var t:=Vector2i(20,30)
		var turn:=0
		if kind in Definitions.HANGARS:
			t=Vector2i(70,102)
			w.create_map(505)
		if kind=="marine_g1":
			turn=1
			t=Vector2i(-113,-65)
			w.create_map()
			expect(not w.placement_error(kind,t,0,-1,true).is_empty(),"Reject dry slipway")
		expect(not w.placement_error(kind,t,turn).is_empty(),"Check building materials")
		for line in Construction.requirements(kind): Inventory.add(w.stock,line.good,line.qty,line.min_grade)
		Inventory.add(w.stock,"construction_equipment",1,1)
		expect(w.placement_error(kind,t,turn).is_empty(),"Construction "+w.placement_error(kind,t,turn))
		var b:=w.place_building(kind,t,turn,true)
		if b==null:
			expect(false,"Place "+kind)
			continue
		if kind in Definitions.RAIL_WORKS:
			expect(b.footprint()==Vector2i(15,10+i),"Rail footprint "+kind)
			expect(b.entrance_tile().x==b.tile.x+15,"East service apron")
		else:
			expect(b.footprint()==size,"Footprint "+kind)
		if kind=="marine_g1":
			expect(b.entry_tiles().size()==2 and b.work_tiles().size()==4,"Shipworks access")
			for pt in b.entry_tiles()+b.work_tiles():
				expect(w.walkable(pt) and not w.navigation.get_id_path(w.depot,pt).is_empty(),"Crew can walk from camp "+str(pt))
			expect(w.water_tiles.has(b.local_tile(119,20)),"Launch into western river")
		if kind in Definitions.HANGARS:
			for pt in b.entry_tiles()+b.work_tiles():
				expect(w.walkable(pt) and not w.navigation.get_id_path(w.depot,pt).is_empty(),"Hangar crew access "+str(pt))
			expect(not w.walkable(b.local_tile(24,6)),"Crew cannot pass through the aircraft")
			for x in 50:
				for y in range(11,20):
					expect(w.walkable(b.local_tile(x,y)),"Clear east–west airstrip")
		var s:=SettlerData.new()
		s.id=w.next_id
		w.next_id+=1
		s.position=Definitions.tile_center(b.work_tiles()[0])
		w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Assign "+kind)
		s.position=Definitions.tile_center(s.work_tile)
		s.path.clear()
		var recipes:Array=Definitions.BUILDING_TYPES[kind].allowed_recipes
		expect(recipes.size()-Definitions.BUILDING_TYPES[kind].half_speed.size()==counts[i],"Order count "+kind)
		for id in orders: expect(id in recipes,"Keep "+id)
		for id in recipes:
			orders[id]=true
			var r:Dictionary=Definitions.RECIPES[id]
			expect(w.set_recipe(b,id),"Select "+id)
			for shop in ["workshop","advanced_workshop","modern_workshop","advanced_workshop_g4"]:
				var early_cart:bool=kind in Definitions.GARAGES and r.product_family in ["motorised_cart","wheelbarrow"]
				var type:Dictionary=Definitions.BUILDING_TYPES[shop]
				expect((id in type.allowed_recipes and id not in type.half_speed)==early_cart,"Full speed at a Workshop "+id)
			w.stock.clear()
			for line in r.consumes:
				if line.good=="steam":
					w.Industry.Thermal.add(b,Inventory.key("steam",line.min_grade),line.qty,100)
				else:
					Inventory.add(w.stock,line.good,line.qty,line.min_grade)
			var fleet_size:=w.frontier.carts.size()
			var before:=b.batches
			b.progress=r.duration-1
			w.advance(Definitions.TICK)
			expect(b.batches==before+1,"Finish "+id+" "+b.status)
			for line in r.produces:
				var vehicle_kind:String=w.Carts.BUILT.get(Inventory.key(line.good,int(line.grade)),"")
				if not vehicle_kind.is_empty():
					expect(w.frontier.carts.size()==fleet_size+1 and w.frontier.carts.back().vehicle_kind==vehicle_kind,"Vehicle produced "+id)
					continue
				expect(Inventory.plan(w.stock,[{"good":line.good,"qty":line.qty,"min_grade":line.grade,"max_grade":line.grade}]).ok,"Correct output "+id)
		var node:=Node3D.new()
		View.build(node,SnapshotRecord.building(b))
		var panes:=node.find_child("WindowPaneWindowglass",true,false) as MeshInstance3D
		expect(panes!=null and panes.material_override==View.glass and View.glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA,"Transparent window mesh "+kind)
		var parts:Dictionary=node.get_meta("mechanisms")
		expect(parts.size()==moving[i],"Moving parts "+str(parts.keys()))
		if kind in Definitions.HANGARS:
			var strip:=node.find_child("Unmarkedasphaltstrip",true,false) as MeshInstance3D
			expect(strip!=null and is_equal_approx(strip.get_aabb().size.x,100.) and is_equal_approx(strip.get_aabb().size.z,18.) and strip.get_aabb().position.z>0,"Airstrip runs across the front")
			for id in recipes:
				b.current_recipe=id
				var drone:bool=Definitions.recipe_for(kind,id).product_family=="drones"
				b.operation_working=true
				var initial:={}
				for key in parts: initial[key]=parts[key].transform
				View.sync(node,SnapshotRecord.building(b),.13)
				for key:String in parts:
					var active:=key=="Inspectionlamp" or key.begins_with("Dronerotor")==drone
					expect(active!=initial[key].is_equal_approx(parts[key].transform),"Motion "+key+" "+id)
					initial[key]=parts[key].transform
				b.operation_working=false
				View.sync(node,b,.19)
				for key in parts: expect(initial[key].is_equal_approx(parts[key].transform),"Idle "+key)
			node.free()
			continue
		if kind in Definitions.PAPER_WORKS:
			for id in recipes:
				b.current_recipe=id
				b.operation_working=true
				View.sync(node,b,.1)
				var initial:={}
				for key in parts: initial[key]=parts[key].transform
				View.sync(node,b,.13)
				var active:=[]
				for key in parts:
					if not initial[key].is_equal_approx(parts[key].transform): active.append(key)
				match Definitions.recipe_for(kind,id).product_family:
					"books","packaging": expect(active==["Bindingplaten"],"Binding "+id)
					"sawn_lumber": expect(("Circularsaw" if i==0 else "Feeddrum") in active,"Saw "+id)
					"woodchips": expect(active==["Chipperdrive" if i==0 else "Feeddrum"],"Chipper "+id)
					"paper","cardboard": expect(active==["Chipperdrive"] if i==0 else "Finishedreel" in active and active.size()==7,"Web "+id)
					_: expect(false,"Unknown paper order "+id)
				b.operation_working=false
				for key in parts: initial[key]=parts[key].transform
				View.sync(node,b,.22)
				for key in parts: expect(initial[key].is_equal_approx(parts[key].transform),"Idle "+key)
			node.free()
			continue
		var at_rest:={}
		for key in parts: at_rest[key]=parts[key].transform
		b.operation_working=true
		View.sync(node,SnapshotRecord.building(b),.29)
		b.operation_working=false
		for key in parts:
			var moved:Transform3D=parts[key].transform
			expect(not moved.is_equal_approx(at_rest[key]),"Active "+key)
			View.sync(node,b,.2)
			expect(moved.is_equal_approx(parts[key].transform),"Idle "+key)
		node.free()

func check_shipworks_shore() -> void:
	for turn in 4:
		var w:=WorldState.new()
		# The synthetic shores exercise geometry only. The camp test above
		# uses the complete map, including all ruins and their access lanes.
		w.frontier.omitted_houses.assign(w.Frontier.RUINS.keys())
		var site:=BuildingData.new()
		site.kind="marine_g1"
		site.tile=Vector2i(-113,-65) if turn%2 else Vector2i(2,-72)
		site.quarter_turns=turn
		for x in range(115,120):
			for y in 40: w.water_tiles[site.local_tile(x,y)]=true
		var error:=w.placement_error(site.kind,site.tile,turn,-1,true)
		expect(error.is_empty(),"Rotated launch "+str(turn)+" "+error)
		var land:=site.local_tile(114,20)
		w.water_tiles[land]=true
		expect(not w.placement_error(site.kind,site.tile,turn,-1,true).is_empty(),"Reject flooded cradle")
		w.water_tiles.erase(land)
		w.water_tiles.erase(site.local_tile(119,20))
		expect(not w.placement_error(site.kind,site.tile,turn,-1,true).is_empty(),"Reject obstructed launch")

func _init() -> void:
	check_shipworks_shore()
	exercise(Definitions.HANGARS,[1,5],[3,8],Vector2i(50,20))
	exercise(Definitions.SHIPWORKS,[2],[12],Vector2i(40,120))
	exercise(Definitions.RAIL_WORKS,[2,6],[3,3],Vector2i(15,10))
	exercise(Definitions.GARAGES,[8,13,17],[3,21,10],Vector2i(9,7))
	exercise(Definitions.TEXTILE_WORKS,[3,9,16],[3,7,4],Vector2i(8,6))
	exercise(Definitions.LEATHER_WORKS,[4,7],[1,2],Vector2i(6,5))
	exercise(Definitions.PAPER_WORKS,[2,8],[3,9],Vector2i(9,7))
	exercise(Definitions.INSULATION_WORKS,[1,4],[3,4],Vector2i(7,5))
	print("Craft works ",checks," checks, ",failures," failures")
	quit(int(failures>0))
