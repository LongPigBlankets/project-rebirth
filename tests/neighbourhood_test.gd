extends SceneTree
## godot --headless --script res://tests/neighbourhood_test.gd
const Frontier=preload("res://scripts/frontier.gd")
const District=Frontier.District
const Plan=District.Streets
const Factory=Frontier.Factory
const SAVE="res://test-results/neighbourhood-test.json"
var checks:=0
var failures:=0

func check(ok:bool,what:String):
	checks+=1
	if not ok:
		push_error(what)
		failures+=1

func _init():
	var w:=WorldState.new()
	w.create_map(812)
	check(Definitions.in_valley(Vector2i(-130,259)) and not Definitions.in_valley(Vector2i(0,100)),"Southwest extension")
	check(Definitions.on_map(Vector2i(0,100)) and w.walkable(Vector2i(0,100)),"The old southeast cutout opens into the surrounding plain")
	for id in Frontier.VALLEY_RUINS:
		check(Frontier.ruin_area(id)==Frontier.VALLEY_RUINS[id].area,"Valley site %d remains in place"%id)
	for edge in District.fences(Frontier.RUINS):
		check(not w.terrain_edge_allowed(Vector2i(edge.x,edge.y),Vector2i(edge.z,edge.w)),"Solid garden fence")
	var counts:=[0,0,0,0,0]
	var sites:=[]
	var approaches:={}
	for id in Frontier.RUINS:
		if id<District.FIRST_FLAT: continue
		check(id not in w.frontier.omitted_houses,"Missing site %d"%id)
		var asset:int=Frontier.RUINS[id].get("model",id)
		var area:=Frontier.ruin_area(id)
		if id in District.OFFICES:
			for y in range(area.position.y,area.end.y):
				for x in range(area.position.x,area.end.x):
					check(not w.water_tiles.has(Vector2i(x,y)),"Dry office footprint %s"%id)
			var office:Dictionary=Frontier.FACTORIES[id]
			for section in office.stock:
				for good in office.stock[section]:
					check(Definitions.GOODS.has(good) and Definitions.can_transport(good,"cart"),"Office salvage "+good)
		if asset in [22,23,24]: counts[0]+=1
		if asset in [6,7,8,9]: counts[1]+=1
		if asset==14: counts[2]+=1
		if asset>=1 and asset<=5 and area.position.x<0 and area.position.y>=100: counts[3]+=1
		if asset in [19,20,21]: counts[4]+=1
		for other in sites:
			check(not area.intersects(other),"Overlapping ruins %s %s"%[area,other])
		sites.append(area)
		if Frontier.RUINS[id].has("roadside"):
			# On the mine's roads. restoration_test checks how to reach them.
			check(not Plan.overlaps(area),"Mine wreck overlaps streets")
			continue
		if Frontier.RUINS[id].has("blockade"):
			# Regional wrecks use mountain_blockades_test for both sets of
			# doors and docks. Keep the street-footprint check local.
			check(not Plan.overlaps(area),"Remote pass overlaps streets")
			continue
		check(Plan.overlaps(area)==Frontier.RUINS[id].has("wreck"),"Street footprint %s"%area)
		var points:=[Frontier.ruin_approach(id)]
		if Frontier.SALVAGE_SITES.has(id):
			var site:Dictionary=Frontier.SALVAGE_SITES[id]
			points=[]
			for key in site.stock: points.append(Factory.door(site,key))
			for vehicle in ["pickup","lorry"]:
				var dock:=Factory.dock(site,{"vehicle_kind":vehicle})
				check(not w.navigation.get_id_path(w.depot,dock).is_empty(),"Dock %s %s at %s"%[id,vehicle,dock])
		for point in points:
			check(not approaches.has(point),"Two front doors at %s"%point)
			approaches[point]=id
			check(not w.navigation.get_id_path(w.depot,point).is_empty(),"Door %s at %s"%[id,point])
	print("Shops, warehouses, works, local houses and flats ",counts)
	check(counts==[3,3,1,20,8],"Neighbourhood counts")
	var blocked:={}
	for obstacle in Plan.obstacles():
		for y in range(obstacle.position.y,obstacle.end.y):
			for x in range(obstacle.position.x,obstacle.end.x):
				var t:=Vector2i(x,y)
				blocked[t]=true
				check(not w.walkable(t),"Unblocked road damage %s"%t)
	for rect in Plan.regions():
		for y in range(rect.position.y,rect.end.y):
			for x in range(rect.position.x,rect.end.x):
				var tile:=Vector2i(x,y)
				check((w.walkable(tile) or tile in blocked) and not w.terrain_heights.has(tile),"Road obstruction %s"%tile)
	var edges:={}
	Plan.add_medians(edges)
	for key in edges:
		check(not w.terrain_edge_allowed(Vector2i(key.x,key.y),Vector2i(key.z,key.w)),"Closed median %s"%key)
	var path=w.navigation.get_id_path(Plan.ORIGIN+Vector2i(42,49),Plan.ORIGIN+Vector2i(42,50))
	check(path.size()>4,"Route through a gap")
	for i in range(1,path.size()): check(w.terrain_edge_allowed(path[i-1],path[i]),"Legal median crossing")
	var driver:=w.settlers[0]
	driver.position=Definitions.tile_center(Plan.ORIGIN+Vector2i(1,48))
	var pickup:=w.Carts.create(w,Plan.ORIGIN+Vector2i(1,48),"pickup")
	pickup.fuel_metres=1000.
	check(w.Carts.assign_driver(w,pickup,driver),"Driver assigned")
	driver.driving=true
	check(w.Carts.order(w,pickup,Plan.ORIGIN+Vector2i(118,48),false),"Vehicle boulevard route")
	for i in range(1,driver.path.size()-1):
		check(is_equal_approx(driver.path[i].z,358.),"Through lane centre")
	w.Movement.advance(w,1100.)
	check(driver.path.is_empty() and driver.position.distance_to(Definitions.tile_center(Plan.ORIGIN+Vector2i(118,48)))<.3,"Drive the length of the boulevard")
	check(pickup.distance_driven>=234. and pickup.fuel_metres<829.,"Vehicle distance and fuel accounted for")
	check(w.Carts.order(w,pickup,Plan.ORIGIN+Vector2i(2,45),false),"Detour around wrecks and craters")
	for waypoint in driver.path: check(not blocked.has(Definitions.world_tile(waypoint)),"Vehicle avoids wrecks")
	w.Movement.advance(w,1300.)
	check(driver.path.is_empty() and driver.position.distance_to(Definitions.tile_center(Plan.ORIGIN+Vector2i(2,45)))<.3,"Drive back past wrecks")
	w.Carts.release(w,pickup)
	driver.path.clear()
	var worker:=w.settlers[2]
	worker.position=Definitions.tile_center(w.depot)
	var house:=District.FIRST_HOME
	check(w.frontier.recover_ruin(w,worker,house),"Visit a second bungalow")
	w.Movement.advance(w,18000.)
	w.frontier.tick(w)
	check(house in w.frontier.recovered_houses and 1 not in w.frontier.recovered_houses,"Independent bungalow salvage")
	check(not w.placement_error("storage",Plan.ORIGIN+Vector2i(70,46),0,-1,true).is_empty(),"Road protected against construction")
	for id in [19,25,26,27,28,29,80,81,82]:
		var site:Dictionary=Frontier.FACTORIES[id]
		var key:String=site.stock.keys()[0]
		check(w.frontier.recover_ruin(w,worker,id,key),"Survey flat %d"%id)
		worker.position=Definitions.tile_center(Factory.door(site,key))
		worker.path.clear()
		w.frontier.tick(w)
		check(key in w.frontier[site.surveys],"Independent survey %d"%id)
	w.frontier.office_81_stock.east.computers=2
	w.frontier.flats_25_stock.flats.fabric=8
	w.frontier.ruin_overgrowth["28"]=false
	check(w.frontier.apartment_stock.flats.fabric==32 and w.frontier.flats_27_stock.flats.fabric==32,"Independent flat stock")
	check(w.save_to(SAVE)==OK,"Save")
	var restored:=WorldState.load_from(SAVE)
	check(restored!=null,"Load")
	if restored:
		check(restored.frontier.office_81_stock.east.computers==2 and restored.frontier.office_81_surveyed==["west"],"Office stock and survey persisted")
		check(restored.frontier.flats_25_stock.flats.fabric==8,"Stock persisted")
		check(restored.frontier.flats_27_surveyed.size()==1,"Survey persisted")
		check(restored.frontier.ruin_overgrowth["28"]==false,"Vegetation persisted")
		check(restored.frontier.factory_damage["29"]==2,"Foundation persisted")
		check(restored.frontier.omitted_houses==w.frontier.omitted_houses,"Layout persisted")
		check(restored.resources.size()==w.resources.size(),"Resource count persisted")
		check(house in restored.frontier.recovered_houses,"House persisted")
		check(restored.frontier.flats_29_stock.flats.fabric==32,"Foundation retains inaccessible stock")
		check(Factory.available(Frontier.FACTORIES[29],restored.frontier).flats.keys()==["brick"],"Foundation offers bricks only")
	DirAccess.remove_absolute(SAVE)
	print("NEIGHBOURHOOD_TEST ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
