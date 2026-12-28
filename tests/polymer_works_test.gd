extends SceneTree

const View=preload("res://scripts/craft_works_view.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Trucks=preload("res://scripts/cart_logistics.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Orders=preload("res://scripts/production_orders.gd")
var baseline:Dictionary={}
var failures:=0

func check(ok:bool,label:String) -> void:
	if not ok:
		push_error(label)
		failures+=1

func _init() -> void:
	for site in Definitions.POLYMER_WORKS: check_grade(site)
	quit(int(failures>0))

func check_grade(core:String) -> void:
	var menu=preload("res://scripts/build_catalog.gd")
	check(core in menu.grouped_buildings().chemistry,"Chemistry menu")
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var pos:=Vector2i(70,102)
	for x in range(-110,128,5):
		if w.placement_error(core,pos,0,-1,true).is_empty(): break
		pos=Vector2i(x,-73)
	var b:=w.place_building(core,pos,0,true)
	if not b:
		push_error(w.placement_error(core,pos,0,-1,true))
		failures+=1
		return
	var parent:=Node3D.new()
	View.build(parent,b)
	var mechanisms:Dictionary=parent.get_meta("mechanisms")
	check(mechanisms.size()==6,"Six cooler fans")
	if core=="polymer_works_g2":
		var site:Dictionary=Definitions.Catalog.index("buildings")[core]
		check(site.tech_level==6 and site.asset.ends_with("polymer_works_g2.glb") and is_equal_approx(site.hit_height,58.649),"G2 model, TL and height")
		var lids:=parent.find_child("PolishedLids",true,false) as MeshInstance3D
		check(lids!=null and lids.material_override.get_shader_parameter("polished")==true,"Silver tank lids")
		var panes:=parent.find_child("WindowPane",true,false) as MeshInstance3D
		check(panes!=null and panes.material_override==View.glass and View.glass.albedo_color.a<.3,"Transparent hall glazing")
		for machine in ["Extruder*","Packingline*"]:
			check(parent.find_children(machine,"MeshInstance3D",true,false).size()==2,"Two machines of type "+machine)
	var probe:=BuildingData.new()
	probe.kind=core
	probe.tile=b.tile
	for turn in 4:
		probe.quarter_turns=turn
		var size:=probe.footprint()
		check(size==(Vector2i(20,60) if turn%2==0 else Vector2i(60,20)),"Lot size")
		var center:=Definitions.tile_center(probe.tile)+Vector3(size.x-1,0,size.y-1)
		var ports:=Modules.ports(probe)
		check(ports.size()==2,"Dispatch sockets")
		for p in ports:
			var marker:Node3D=parent.find_child("Port_"+p.id,true,false)
			var local:Vector3=(p.position-center).rotated(Vector3.UP,turn*PI*.5)
			check(marker!=null and marker.position.distance_to(local)<.001,"Socket "+p.id)
		for info in [["pickup",4],["lorry",7]]:
			var marker:Node3D=parent.find_child("Dispatch_"+info[0],true,false)
			var tile:=probe.local_tile(info[1],-1)
			var local:Vector3=(Definitions.tile_center(tile)-center).rotated(Vector3.UP,turn*PI*.5)
			check(marker!=null and absf(marker.position.x-local.x)<1.0,"Bay "+info[0])
	check(b.entrance_tile() in b.entry_tiles() and w.walkable(b.entrance_tile()),"Access")
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	s.job="Work"
	s.workplace_id=b.id
	s.inside_building=b.id
	s.skills.mechanical=3
	w.settlers.append(s)
	var ids:Array=Definitions.BUILDING_TYPES[core].allowed_recipes
	check(ids.size()==18,"Ten plastics, five solvent and three rubber orders")
	var rubber_grades:=[]
	var solvent_grades:=[]
	var pickups:=0
	for id in ids:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.product_family=="solvent":
			solvent_grades.append(int(r.produces[0].grade))
		elif r.produces[0].good=="rubber":
			rubber_grades.append(int(r.produces[0].grade))
			check(id in Definitions.BUILDING_TYPES.press_g4.allowed_recipes,"Shared press order "+id)
		else:
			var source:Dictionary=Definitions.RECIPES[r.production.derived_from]
			check(source.production.has("line") and not r.production.has("line"),"Integrated "+id)
			check(r.consumes==source.consumes and r.produces==source.produces and r.production.get("catalyst")==source.production.get("catalyst"),"Bill "+id)
		check(w.set_recipe(b,id),"Select "+id)
		w.ground_goods.clear()
		w.stock={}
		for t in Orders.required(r,b)+([r.production.catalyst] if r.production.has("catalyst") else []):
			Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		b.progress=0
		w._production_tick(b)
		if core=="polymer_works_g1": baseline[id]=b.progress
		else: check(b.progress>0 and is_equal_approx(b.progress,2.0*baseline[id]),"Double speed "+id)
		b.progress=r.duration-1
		var before:=b.batches
		w._production_tick(b)
		check(b.batches==before+1,id+" "+b.status)
		if r.product_family=="solvent":
			check(w.ground_goods.is_empty(),"No liquid piles "+id)
			for item in r.produces:
				check(Inventory.quantity(w.stock,item.good,item.grade,item.grade)==item.qty,"Liquid output "+id+" "+item.good)
			continue
		check(w.ground_goods.size()==1,"One solid output "+id)
		if w.ground_goods.size()!=1: continue
		var pile:Dictionary=w.ground_goods[0]
		check(pile.cell in [b.local_tile(7,-1),b.local_tile(4,-1)] and pile.grade==r.produces[0].grade and pile.good==r.produces[0].good,"Local output "+id)
		if pickups>=2: continue
		var driver:=SettlerData.new()
		driver.id=w.next_id
		w.next_id+=1
		driver.position=Definitions.tile_center(b.entrance_tile())
		w.settlers.append(driver)
		var kind:="lorry" if pickups==0 else "pickup"
		pickups+=1
		var cart:=Trucks.create(w,b.entrance_tile(),kind)
		cart.driver=driver.id
		cart.fuel_metres=200
		driver.cart_id=cart.id
		driver.driving=true
		check(Trucks.assign_load(w,driver,0,true),"Assign "+kind)
		driver.path.clear()
		driver.position=Definitions.tile_center(pile.cell)
		Trucks.collect(w,cart,driver)
		check(Trucks.count(cart)>0,"Load "+kind)
	solvent_grades.sort()
	check(solvent_grades==[1,2,3,3,4],"All solvent routes")
	check(pickups==2,"Both dock vehicles tested")
	rubber_grades.sort()
	check(rubber_grades==[2,3,3],"Standard and two high-performance routes")
	b.operation_working=true
	View.sync(parent,b,.33)
	for fan in mechanisms.values(): check(absf(fan.rotation.y)>.01,"Active cooling")
	parent.free()
	print(core," orders ",ids.size()," failures ",failures)
