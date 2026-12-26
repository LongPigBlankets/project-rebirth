extends SceneTree
## The repairable mine and manufacturing works: placement, routes from camp,
## the yard's stores, the repair crew and production afterwards.
const Restoration=preload("res://scripts/restoration.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var checks:=0
var failures:=0
func check(ok:bool,label:String):
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init(): run.call_deferred()

## Walking is slow in game time: a few metres take minutes.
func walk(w,minutes:float) -> void:
	for i in int(minutes): w.Movement.advance(w,60)

func order_for(kind:String) -> String:
	for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
		if id.begins_with("order_"): return id
	return ""

## The block beside the mine: repaired at once, then lived in.
func flats() -> void:
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	var session:=SimulationSession.new(w)
	var b=Restoration.modules(w,"apartments")[0]
	var site:Dictionary=Restoration.SITES.apartments
	var gap:=Restoration.centre("mine").distance_to(b.world_position())
	check(gap>90 and gap<140,"Flats are %.0f m from the mine"%gap)
	check(Restoration.module(b).bill.keys()==["concrete_block","brick","wire","electrical_components","window"],"Materials")
	check(not w.assign(w.settlers[0],"Rest",b.id),"Nobody sleeps in a ruin")
	check(not session.submit("house",{"building":b.id,"settler":w.settlers[0].id}).ok,"No residents before the repair")
	var order:={"building":b.id}
	for s in w.settlers: s.skills.construction=2
	check("Construction L3" in session.submit("restore_module",order).message,"Five builders needed")
	var builders:=w.settlers.slice(0,5)
	for i in 4: builders[i].skills.construction=3
	check("You have 4" in session.submit("restore_module",order).message,"Four are not enough")
	builders[4].skills.construction=4
	check(not session.submit("restore_module",order).ok and Restoration.derelict(b),"Parts needed")
	var stores:Dictionary=w.frontier.yards.apartments.stores
	for line in Restoration.shortfall(w,"apartments"): stores[line.good]=int(line.qty)
	check(stores.construction_equipment==1 and not stores.has("welding_equipment"),"One set of construction equipment, no welding")
	for i in w.settlers.size(): w.settlers[i].position=Definitions.tile_center(b.tile+Vector2i(i%10,8))
	check(session.submit("restore_module",order).ok,"Repair button")
	check(w.staff_counts(b).x==5 and builders.all(func(s): return s.workplace_id==b.id),"The builders are sent at once")
	check(stores=={},"Parts used, equipment borrowed")
	walk(w,20)
	builders[0].path.clear()
	var stand:Vector3=builders[0].position
	builders[0].position=Definitions.tile_center(b.tile+Vector2i(20,20))
	w._tick()
	check(Restoration.broken(b) and "4/5" in b.status,"Waits for the fifth · "+b.status)
	builders[0].position=stand
	w._tick()
	check(w.usable_building(b) and b.condition==1,"Repaired as soon as all five are there · "+b.status)
	check(stores=={"construction_equipment":1},"Equipment back in the yard")
	check(builders.all(func(s): return s.job=="Idle"),"Builders free")

	# Two miners move in. A third keeps camping at work.
	var shaft=Restoration.modules(w,"mine")[0]
	shaft.stats.erase("derelict")
	shaft.condition=1.
	w.rebuild_navigation()
	var miners:=w.settlers.slice(5,8)
	var sorter=Restoration.modules(w,"mine")[1]
	var quarry=Restoration.modules(w,"mine")[3]
	for module in [sorter,quarry]:
		module.stats.erase("derelict")
		module.condition=1.
	for i in 3:
		miners[i].position=Definitions.tile_center(shaft.tile+Vector2i(i,4))
		check(w.assign(miners[i],"Work",[sorter,sorter,quarry][i].id),"Miner %d at work"%i)
	check(session.submit("house_miners",order).ok,"Assign mine workers")
	check(Restoration.residents(w,b)==miners.map(func(s): return s.id),"All three listed")
	check(session.submit("evict",{"building":b.id,"settler":miners[2].id}).ok and Restoration.residents(w,b).size()==2,"One moves out")
	w.stock.cooked_food=50
	w.needs_enabled=true
	w.elapsed=2*86400+21.5*3600
	for s in w.settlers:
		s.food_seconds=86400
		s.water_seconds=s.water_capacity
		s.sleep_seconds=50000
		s.health_components.warmth=1.
	w.advance(3*3600)
	check(miners[0].inside_building==b.id and miners[1].inside_building==b.id,"Residents sleep in the flats · %s · %s"%[miners[0].activity,miners[1].activity])
	check(miners[2].inside_building<0 and miners[2].eating and miners[2].workplace_id==quarry.id,"The other camps · "+miners[2].activity)
	check(w.Access.beds_used(w,b)==2,"Two beds taken")
	var saved:Variant=JSON.parse_string(JSON.stringify(w.frontier.to_dict().yards))
	check(Restoration.restore(saved).apartments.residents==Restoration.residents(w,b),"Residents survive a save")
	w.advance(8*3600)
	check(miners[0].inside_building<0 and miners[0].job=="Work" and miners[0].workplace_id==sorter.id,"Back to the mine in the morning · %s · %s"%[miners[0].job,miners[0].activity])
	check(miners[0].path.is_empty() and w.at_building(miners[0],sorter),"At the sorter by half past eight · %s · %.0f m off"%[miners[0].activity,miners[0].position.distance_to(sorter.world_position())])
	check(miners[0].sleep_seconds>70000 and miners[0].water_seconds>0 and miners[0].food_seconds>0,"Rested, fed and watered · sleep %d · water %d · food %d"%[miners[0].sleep_seconds,miners[0].water_seconds,miners[0].food_seconds])
	# Someone far away does not cross the map for the bed.
	miners[0].position=Definitions.tile_center(w.depot)
	check(Restoration.home(w,miners[0])==null and Restoration.home(w,miners[1])==b,"Home only within reach")
	# Sending someone to the building also gives them a bed.
	var guest=w.settlers[9]
	guest.position=Definitions.tile_center(b.entrance_tile())
	check(session.submit("assign",{"settler":guest.id,"job":"Work","building":b.id}).ok and guest.id in Restoration.residents(w,b),"Sent home by hand")
	for s in w.settlers: Restoration.house(w,b,[s])
	check(Restoration.residents(w,b).size()==mini(24,w.settlers.size()),"No more residents than beds")

## The ruined store at the end of the works' last belt, and the vehicles
## left on the mine's roads.
func storehouse() -> void:
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	var F:=WorldState.Frontier
	var Outskirts:=preload("res://scripts/outskirt_sites.gd")
	var area:Rect2i=F.RUINS[Outskirts.STOREHOUSE].area
	var belt:Rect2i=Restoration.blocks("works")[-1]
	check(belt.end.x==area.position.x and belt.position.y>=area.position.y and belt.end.y<=area.end.y,"The last belt ends at its west wall")
	check(Restoration.SITES.works.area.encloses(area),"Store on level ground")
	for key in Restoration.SITES:
		for b in Restoration.modules(w,key): check(not Rect2i(b.tile,b.footprint()).intersects(area),"Store clear of "+b.display_name)
	var site:Dictionary=F.SALVAGE_SITES[Outskirts.STOREHOUSE]
	var finished:=0
	var rubble:=0
	for token in site.stock.dispatch:
		check(Inventory.grade(token) in [3,4],"Finished goods are G3 or G4 · "+token)
		check(Definitions.GOODS.has(Inventory.good(token)),"Known good "+token)
		finished+=site.stock.dispatch[token]
	for token in site.stock.rubble: rubble+=site.stock.rubble[token]
	check(rubble>10*finished and site.stock.rubble.scrap>0 and site.stock.rubble.e_waste>0,"Mostly scrap and e-waste · %d of %d"%[rubble,rubble+finished])
	var start:=w.depot+Vector2i(0,3)
	var pickup:={"vehicle_kind":"pickup"}
	var lorry:={"vehicle_kind":"lorry"}
	for id in [Outskirts.STOREHOUSE]+Outskirts.WRECKS.keys():
		var s:Dictionary=F.SALVAGE_SITES[id]
		for section in s.stock:
			var door:=F.Factory.door(s,section)
			check(w.walkable(door) and not w.navigation.get_id_path(start,door).is_empty(),"%s %d %s can be reached on foot"%[s.title,id,section])
		check(not w.walkable(s.area.position),"%s %d blocks the way"%[s.title,id])
		for vehicle in [pickup,lorry]:
			var access:int=Definitions.Extent.Access.HEAVY if vehicle==lorry else Definitions.Extent.Access.LIGHT
			check(not w.navigation.get_id_path(start,F.Factory.dock(s,vehicle),false,access).is_empty(),"%s %d by %s"%[s.title,id,vehicle.vehicle_kind])
	for id in Outskirts.WRECKS:
		check(F.RUINS[id].wreck in ["car","lorry","pickup"] and amount_in(F.SALVAGE_SITES[id])>0,"Wreck %d has parts"%id)
	# A skilled mechanic saves the machines. Anybody else gets scrap.
	for rank in [0,3]:
		var person=w.settlers[2]
		var frontier:=F.new()
		w.frontier=frontier
		person.skills.mechanical=rank
		for section in site.stock:
			person.position=Definitions.tile_center(F.Factory.door(site,section))
			person.path.clear()
			for other in w.settlers: if other!=person: other.position=Definitions.tile_center(w.depot)
			F.Factory.surveys(site,frontier).append(section)
		person.position=Definitions.tile_center(F.Factory.door(site,"dispatch"))
		person.job="Idle"
		var done:Dictionary=F.Factory.dismantle(site,w,"dispatch",person)
		check(done.ok,"Dismantled · "+done.message)
		var left:Dictionary=F.Factory.available(site,frontier).dispatch
		check((int(left.get("hydraulic_equipment@4",0))>0 and int(left.get("computers@3",0))>0)==(rank==3),"Mechanics L%d leaves %s"%[rank,left])
		if rank==3:
			var copy:=F.new()
			copy.restore(JSON.parse_string(JSON.stringify(frontier.to_dict())))
			check(copy.store_83_stock.dispatch==left and copy.store_83_surveyed.size()==2,"Store survives a save")

func amount_in(site:Dictionary) -> int:
	return WorldState.Frontier.Factory.total(site.stock)

func valley_power(w:WorldState) -> void:
	var F:=WorldState.Frontier
	var valley:=Restoration.Valley
	var yards:=preload("res://scripts/outskirt_sites.gd")
	var parts:=Restoration.modules(w,"valley_power")
	for road in valley.ring():
		check("road" in Restoration.placement_error(road,w.buildings),"Ring road remains clear")
	for strip in valley.debris:
		check("chimney" in Restoration.placement_error(strip,w.buildings) and not w.walkable(strip.position),"Debris blocks construction and walking")
	check(parts.size()==2,"One valley station and one treatment block after reload")
	if parts.size()!=2:return
	var core=parts[0]
	var block=parts[1]
	var land=Definitions.Extent
	check(land.region_name(core.tile)=="Central valley" and land.region_id(core.tile)!=land.region_id(w.depot),"Non-starting valley")
	check(core.world_position().distance_to(Definitions.tile_center(land.REGION.get_center()))<500,"Within 500 m of map centre")
	check(w.TurbineBays.blocks(w,core)=={"EN":block} and block.tile==w.TurbineBays.layout(core,"EN").tile,"Scrubber occupies northeast bay")
	var view:=preload("res://scripts/craft_works_view.gd")
	check(block.stats.core_wrecked,"Duct is disconnected at the collapsed chimney")
	for b in parts:
		var ruin:=Node3D.new()
		view.build(ruin,b)
		view.sync(ruin,b,.1)
		check(ruin.find_child("Collapsedhall",true,false)!=null and ruin.find_child("Overgrowth",true,false)!=null,"Ruined hall and ivy")
		var pad_name:="Expansionjointslab" if b==core else "Pavingandfalls"
		for key in [pad_name,"Masonrycourses","Buckledcladding","Collapsedhall","Waterstorage31" if b==core else "Burstscrubberloop"]:
			var mesh:=ruin.find_child(key,true,false) as MeshInstance3D
			check(mesh!=null and mesh.has_meta("ruin_finish"),"Ruined finish on "+key)
			if not mesh: continue
			var finish:=mesh.material_override as ShaderMaterial
			for channel in ["color","normal","roughness"]:
				check(finish.get_shader_parameter("map_"+channel) is Texture2D,key+" "+channel)
			if key==pad_name:
				check(finish.get_shader_parameter("contact") is Texture2D and finish.get_shader_parameter("pad_depth")==(120. if b==core else 60.),"Contact bake matches pad")
		for detail in ["near","medium","far"]:
			var leaves:=ruin.find_child("Trailing0_"+detail,true,false) as MeshInstance3D
			check(leaves!=null and leaves.has_meta("foliage") and not leaves.has_meta("ruin_finish"),"Separate ivy at "+detail)
		if b==core:
			for key in ["Buckledbase","Fallenshaft","Transformerwreck895","Transformerwreck4198","Shearedconcretechimney","Spallingandcracks","Rupturedtank"]:
				check(ruin.find_child(key,true,false)!=null,"Damage "+key)
			# Anchor the collapse to the same axis used by the parking cutout and
			# navigation. Check actual glTF vertices rather than the mesh centre.
			var heel:=ruin.find_child("Buckledbase",true,false) as MeshInstance3D
			var shaft:=ruin.find_child("Fallenshaft",true,false) as MeshInstance3D
			if heel and shaft:
				var base_ring:=Rect2()
				var count:=0
				for point in heel.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
					# The horizontal courses also descend below the plinth height.
					# Only the first course is seated on the circular footing.
					if absf(point.y-3.23)>.03: continue
					if Vector2(point.x,point.z).distance_to(valley.START)>2.25: continue
					var xz:=Vector2(point.x,point.z)
					base_ring=base_ring.expand(xz) if count>0 else Rect2(xz,Vector2.ZERO)
					count+=1
				check(count>=12 and base_ring.get_center().distance_to(valley.START)<.05 and base_ring.size.distance_to(Vector2(4.14,4.14))<.08,"Stump is on the original stack axis")
				var reach:=0.
				var across:=0.
				for point in shaft.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
					var delta:=Vector2(point.x,point.z)-valley.START
					reach=maxf(reach,delta.dot(valley.FALL))
					across=maxf(across,absf(delta.cross(valley.FALL)))
				check(absf(reach-valley.LENGTH)<4. and across<8.,"Fallen stack follows the cleared strip")
			check(ruin.find_child("Exhaustchimney13",true,false)==null and not ruin.has_meta("stack_generator"),"No intact stack or generator in rubble")
		else: check(ruin.find_children("Hallflue*","MeshInstance3D",true,false).size()==4,"Two toppled flues")
		ruin.free()
	w.elapsed=10*3600.
	w.research.cheat_unlock_all=true
	var dock:=Restoration.dock("valley_power")
	var mechanics:=w.settlers.filter(func(s):return s.cart_id<0)
	var stores:Dictionary=w.frontier.yards.valley_power.stores
	for token in Restoration.KIT: stores[token]=Restoration.KIT[token]
	for b in parts:
		for token in Restoration.module(b).bill: stores[token]=Restoration.module(b).bill[token]
		check(Restoration.start(w,b).ok,"Begin "+b.kind+" repair")
		var stands:Array=b.work_tiles()
		check(stands.size()>=Restoration.CREW,"Room for all mechanics")
		if stands.size()<Restoration.CREW:return
		for i in Restoration.CREW:
			var s=mechanics[i]
			w.assign(s,"Idle")
			s.skills.mechanical=3
			s.skills.electrical_engineering=3
			s.position=Definitions.tile_center(stands[i])
			check(not w.navigation.get_id_path(dock,stands[i]).is_empty(),"Reach repair stand "+str(i))
			check(w.assign(s,"Work",b.id),"Assign mechanic to "+b.kind)
			s.position=Definitions.tile_center(s.work_tile)
			s.path.clear()
		Restoration.work(w,b,Restoration.duration(b))
		check(w.usable_building(b),"Repair complete "+b.status)
		w.TurbineBays.reset(w,core)
		var repaired:=Node3D.new()
		view.build(repaired,b)
		check(repaired.find_child("Overgrowth",true,false)==null and repaired.find_child("Collapsedhall",true,false)==null,"Site cleared")
		for mesh in repaired.find_children("*","MeshInstance3D",true,false):
			if mesh.has_meta("ruin_finish"): check(false,"Weathered material left on "+mesh.name)
		if b==core:
			check(repaired.get_meta("stack_generator").visible and Restoration.broken(block),"Generator commissioned independently")
		else:
			check(repaired.get_meta("diverted_routes").visible and repaired.find_children("Hallflue*","MeshInstance3D",true,false).size()==6,"Duct restored and all flues rebuilt")
		repaired.free()
	for strip in valley.debris:
		check(w.walkable(strip.position),"Repair opens the grass under the fallen chimney")
	for bay in valley.LOTS:
		var area:=w.TurbineBays.layout(core,bay)
		check(not w.placement_error(Definitions.TURBINE_BLOCK,area.tile,area.rotation,-1,true).is_empty(),bay+" needs salvage before construction")
	var person=mechanics[0]
	var driver=mechanics[1]
	var pickup:=w.Carts.create(w,dock,"pickup")
	pickup.driver=driver.id
	driver.cart_id=int(pickup.id)
	driver.driving=true
	driver.path.clear()
	person.skills.mechanical=5
	for id in yards.POWER_WRECKS:
		var site:Dictionary=F.SALVAGE_SITES[id]
		var door:=F.Factory.door(site,"vehicle")
		check(not w.navigation.get_id_path(dock,door).is_empty(),"Walk to car %d"%id)
		for vehicle in [pickup,{"vehicle_kind":"lorry"}]:
			var access:int=land.Access.HEAVY if vehicle.vehicle_kind=="lorry" else land.Access.LIGHT
			check(not w.navigation.get_id_path(dock,F.Factory.dock(site,vehicle),false,access).is_empty(),"Reach car %d by %s"%[id,vehicle.vehicle_kind])
		person.position=Definitions.tile_center(door)
		person.path.clear()
		F.Factory.surveys(site,w.frontier).append("vehicle")
		check(F.Factory.dismantle(site,w,"vehicle",person).ok,"Dismantle car %d"%id)
		var pos:=Definitions.tile_center(F.Factory.dock(site,pickup))
		pickup.position=[pos.x,0,pos.z]
		driver.position=pos
		for trip in site.stock.vehicle.size():
			pickup.cargo.clear()
			var load_args:={"cart":pickup.id,"ruin":id,"section":"vehicle","all":true}
			check(F.Factory.collect(site,w,load_args,null,pickup).ok,"Load car parts %d"%id)
		check(w.walkable(site.area.position),"Removed car %d"%id)
	driver.position=Definitions.tile_center(dock)
	person.position=driver.position
	pickup.position=[driver.position.x,0,driver.position.z]
	for bay in ["WN","WS","ES"]:
		var site:=w.TurbineBays.layout(core,bay)
		var error:=w.placement_error(Definitions.TURBINE_BLOCK,site.tile,site.rotation,-1,true)
		check(error.is_empty(),bay+" available after repair "+error)

func run():
	var w:=WorldState.new()
	w.create_map(812)
	w.needs_enabled=false
	var session:=SimulationSession.new(w)
	var camp:=Definitions.tile_center(w.depot)
	var range:={"mine":Vector2(1000,1500),"works":Vector2(2000,3000),"apartments":Vector2(1000,1500),"valley_power":Vector2(7000,7600),"steelworks":Vector2(100,250)}
	var count:={"mine":4,"works":7,"apartments":1,"valley_power":2,"steelworks":1}
	for key in Restoration.SITES:
		var site:Dictionary=Restoration.SITES[key]
		var away:=camp.distance_to(Restoration.centre(key))
		print("%s · %.0f m from the depot · area %s · dock %s"%[site.title,away,site.area,Restoration.dock(key)])
		check(away>=range[key].x and away<=range[key].y,key+" distance")
		var parts:=Restoration.modules(w,key)
		check(parts.size()==count[key],key+" module count")
		var taken:={}
		for r in Restoration.blocks(key):
			check(site.area.encloses(r),key+" belt inside the area")
			for x in range(r.position.x,r.end.x):
				for y in range(r.position.y,r.end.y):
					check(not taken.has(Vector2i(x,y)),"%s belts overlap at %d,%d"%[key,x,y])
					taken[Vector2i(x,y)]=true
		var levels:=Vector2(INF,-INF)
		for b in parts:
			var r:=Rect2i(b.tile,b.footprint())
			check(site.area.encloses(r),b.display_name+" inside the area")
			check(b.kind==Restoration.module(b).kind and Restoration.derelict(b) and not w.usable_building(b),b.display_name+" starts derelict")
			check(b.worker_capacity()==0,b.display_name+" takes no workers yet")
			for x in range(r.position.x,r.end.x):
				for y in range(r.position.y,r.end.y):
					var tile:=Vector2i(x,y)
					check(not taken.has(tile),"%s overlaps at %s"%[b.display_name,tile])
					taken[tile]=true
					check(not w.walkable(tile) and not w.water_tiles.has(tile) and Definitions.Extent.usable(tile),"%s dry solid ground %s"%[b.display_name,tile])
					var h:=w.Elevation.level(w.terrain_heights,tile)
					levels=Vector2(minf(levels.x,h),maxf(levels.y,h))
		print("  ground %.2f to %.2f m"%[levels.x,levels.y])
		check(levels.y-levels.x<=.5,key+" level yard")
		# Belts start where the module's outlet is and end at the next inlet.
		for belt in site.belts:
			var b=parts[belt.from]
			var span:Rect2i=Rect2i(site.area.position+belt.start,Vector2i.ONE)
			var touches:=false
			for p in w.Industry.ports(b):
				if p.kind=="out" and p.cell+p.direction==span.position: touches=true
			for other in site.belts:
				if other==belt or other.from!=belt.from: continue
				if span.grow(1).intersects(Restoration.blocks(key)[site.belts.find(other)]): touches=true
			check(touches,"%s belt at %s is fed"%[key,belt.start])
		var start:=w.depot+Vector2i(0,3)
		# The starting region's mountain passes admit pickups. Check the
		# separate local approach for heavy freight in the Central Valley.
		for access in [Definitions.Extent.Access.FOOT,Definitions.Extent.Access.LIGHT,Definitions.Extent.Access.HEAVY]:
			if key=="valley_power" and access==Definitions.Extent.Access.HEAVY:
				start=Restoration.dock(key)+Vector2i(0,30)
			var path:=w.navigation.get_id_path(start,Restoration.dock(key),false,access)
			check(not path.is_empty(),"%s route for access %d"%[key,access])
			print("  route %d · %d steps"%[access,path.size()])
	check(w.placement_error("storage",Restoration.dock("mine"),0,-1,true)=="Keep the delivery bay clear.","Bay reserved")

	# The shed supplies the first set of equipment.
	var scout=w.settlers[2]
	var idle=w.settlers[4]
	check(not session.submit("yard_search",{"settler":idle.id,"yard":"mine"}).ok,"Search needs Survival")
	scout.position=Definitions.tile_center(Restoration.shed_door("mine")+Vector2i.DOWN)
	check(session.submit("yard_search",{"settler":scout.id,"yard":"mine"}).ok,"Search the shed")
	walk(w,60)
	w._tick()
	var stores:Dictionary=w.frontier.yards.mine.stores
	check(w.frontier.yards.mine.found and stores=={"welding_equipment":2,"construction_equipment":1,"mining_equipment":2},"Shed holds the kit")
	check(scout.job=="Idle","Scout is free")

	# A lorry collects missing parts at Storage and leaves them in the yard.
	var shaft=Restoration.modules(w,"mine")[0]
	check(not session.submit("restore_module",{"building":shaft.id}).ok,"Repair needs parts")
	var bay:=Restoration.dock("mine")
	var driver=w.settlers[5]
	driver.position=Definitions.tile_center(bay)
	var lorry:=w.Carts.create(w,bay,"lorry")
	lorry.fuel_metres=1000.
	check(session.submit("cart_driver",{"cart":lorry.id,"settler":driver.id}).ok,"Driver")
	for i in 3: w._tick()
	lorry.cargo={"concrete_block":25}
	check(session.submit("yard_vehicle",{"cart":lorry.id,"yard":"mine"}).ok,"Vehicle sent")
	walk(w,60)
	w._tick()
	check(stores.get("concrete_block")==25 and lorry.cargo.is_empty(),"Lorry unloads the blocks")
	check(not session.submit("yard_vehicle",{"cart":lorry.id,"yard":"nowhere"}).ok,"Unknown site refused")
	lorry.cargo={"moving_parts":500}
	Restoration.unload(w,"mine",lorry)
	check(stores.moving_parts==20 and lorry.cargo.moving_parts==480,"Only what the site needs")
	lorry.cargo={}
	idle.position=Definitions.tile_center(bay+Vector2i.LEFT*2)
	idle.carried_good="steel"
	idle.carried_grade=2
	idle.carried_amount=5
	check(session.submit("yard_delivery",{"settler":idle.id,"yard":"mine"}).ok,"Hand delivery")
	walk(w,60)
	w._tick()
	check(stores.get("steel@2")==5 and idle.carried_amount==0,"Better steel accepted")
	stores.steel=10
	stores.wire=20
	check(session.submit("restore_module",{"building":shaft.id}).ok,"Repair ordered")
	check(not stores.has("steel@2") and not stores.has("steel") and not stores.has("welding_equipment") and stores.mining_equipment==1,"Parts paid, equipment lent")
	check(shaft.under_construction and shaft.worker_capacity()==Restoration.CREW,"Open work site")
	check(not session.submit("restore_module",{"building":shaft.id}).ok,"One order each")
	var short:=Restoration.shortfall(w,"mine")
	check(not short.any(func(line): return line.good in Restoration.KIT),"Lent equipment is not asked for again")

	# Ten mechanics, one of them a miner.
	check(not session.submit("restore_crew",{"building":shaft.id}).ok,"Nobody qualified yet")
	var people:=w.settlers.filter(func(s): return s.cart_id<0)
	for i in 12:
		people[i].skills.mechanical=3
		people[i].position=Definitions.tile_center(shaft.tile+Vector2i(i-3,6))
	check(session.submit("restore_crew",{"building":shaft.id}).ok,"Crew sent")
	check(w.staff_counts(shaft).x==Restoration.CREW,"Ten assigned")
	walk(w,120)
	w._tick()
	check(shaft.construction_progress==0 and shaft.status.contains("Mining"),"Needs a miner · "+shaft.status)
	var crew:=w.settlers.filter(func(s): return s.workplace_id==shaft.id)
	crew[0].skills.mining=1
	crew[1].skills.mechanical=2
	w._tick()
	check(shaft.construction_progress==0 and shaft.status.contains("9/10"),"Nine is not enough · "+shaft.status)
	crew[1].skills.mechanical=3
	w._tick()
	check(shaft.construction_progress>0,"Repairs advance · "+shaft.status)
	var saved:Variant=JSON.parse_string(JSON.stringify(w.frontier.to_dict().yards))
	check(Restoration.restore(saved).mine.stores.mining_equipment==1 and Restoration.restore(saved).mine.found,"Yard survives a save")
	var path:="user://restoration_test.json"
	check(w.save_to(path)==OK,"Saves")
	var copy=WorldState.load_from(path)
	DirAccess.remove_absolute(path)
	check(copy!=null,"A game with a repair under way loads")
	if copy!=null:
		var twin=copy.get_building(shaft.id)
		check(twin.under_construction and twin.construction_progress>0 and int(twin.stats.loan.welding_equipment)==2,"Repair and lent equipment are kept")
		check(Restoration.modules(copy,"mine").size()==4 and Restoration.modules(copy,"works").all(func(b): return Restoration.derelict(b)),"Modules load once")
		check(copy.staff_counts(twin).x==Restoration.CREW,"Crew kept")
		check(copy.frontier.yards==w.frontier.yards,"Yards match")
		valley_power(copy)
	shaft.construction_progress=Restoration.duration(shaft)-1
	w._tick()
	check(w.usable_building(shaft) and shaft.condition==1 and not Restoration.broken(shaft),"Shaft repaired")
	check(stores.welding_equipment==2 and stores.mining_equipment==2 and stores.construction_equipment==1,"Equipment returned")
	check(crew.all(func(s): return s.job=="Idle"),"Crew released")

	# A repaired module takes catalogue orders like any other.
	w.research.cheat_unlock_all=true
	var ore:=""
	for id in Definitions.BUILDING_TYPES[shaft.kind].allowed_recipes:
		if Definitions.RECIPES[id].product_family=="mixed_ore": ore=id
	check(session.submit("recipe",{"building":shaft.id,"recipe":ore}).ok,"Order mixed ore")
	check(session.submit("assign",{"settler":crew[0].id,"job":"Work","building":shaft.id}).ok,"Operator")
	walk(w,60)
	for entry in Definitions.RECIPES[ore].consumes+Definitions.RECIPES[ore].production.get("installed",[]): Inventory.add(w.stock,entry.good,entry.qty*2,entry.get("min_grade",1))
	w._tick()
	check(shaft.status.begins_with("Producing"),"Mine works · "+shaft.status)

	# Operators live on site: rations by day, asleep there at night.
	var hand=crew[0]
	w.needs_enabled=true
	w.stock.cooked_food=5
	hand.food_seconds=600
	hand.water_seconds=600
	hand.sleep_seconds=10000
	w.elapsed=2*86400+23*3600
	w._tick()
	check(hand.need_task.is_empty() and hand.workplace_id==shaft.id and hand.eating,"Sleeps on site · "+hand.activity)
	check(hand.food_seconds>80000 and hand.water_seconds>20000 and w.stock.cooked_food==4,"Fed from Storage")
	w.elapsed=3*86400+7*3600
	w._tick()
	check(not hand.eating and shaft.status.begins_with("Producing"),"Back to work · "+shaft.status)
	w.needs_enabled=false

	# Equipment can be driven to the other site.
	check(session.submit("yard_equipment",{"cart":lorry.id,"yard":"mine"}).ok,"Load equipment")
	check(w.Carts.count(lorry)>0,"Equipment aboard")
	print("  lorry carries ",lorry.cargo," left in yard ",stores)
	# Every works bill can be paid and every module can hold a full crew.
	var yard:Dictionary=w.frontier.yards.works.stores
	for line in Restoration.shortfall(w,"works"): Inventory.add(yard,line.good,line.qty,line.min_grade)
	check(Restoration.shortfall(w,"works").is_empty(),"Works fully supplied")
	for b in Restoration.modules(w,"mine")+Restoration.modules(w,"works"):
		if not Restoration.derelict(b): continue
		check(order_for(b.kind)!="",b.display_name+" has orders")
		if b.stats.yard=="works":
			for token in yard.keys(): yard[token]=int(yard[token])
			var began:=Restoration.start(w,b)
			check(began.ok,b.display_name+" can start · "+began.message)
			for token in b.stats.get("loan",{}): Restoration._store(w,"works",token,int(b.stats.loan[token]))
		else:
			b.stats.erase("derelict")
			b.under_construction=true
		var open:=0
		for tile in b.work_tiles():
			if w.walkable(tile) and not w.navigation.get_id_path(Restoration.dock(b.stats.yard),tile).is_empty(): open+=1
		check(open>=Restoration.CREW,"%s has %d reachable stands"%[b.display_name,open])
	flats()
	storehouse()
	print("Restoration · %d checks · %d failures"%[checks,failures])
	quit(failures)
