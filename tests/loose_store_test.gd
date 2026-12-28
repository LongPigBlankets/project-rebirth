extends SceneTree
## The Loose Stores: their models, the good each is set to, who brings goods to them and how full they look.
const Loose=preload("res://scripts/loose_store.gd")
const Factory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(60).timeout.connect(func(): push_error("timed out"); quit(1))
	run.call_deferred()
func models() -> void:
	var last:=0.
	for kind in Loose.KINDS:
		var row:Dictionary=Definitions.BUILDING_TYPES[kind]
		expect(row.footprint==[5,3],kind+": 10 x 6 m at every grade")
		expect(row.ports==Definitions.BUILDING_TYPES[Loose.KINDS[0]].ports,kind+": the same ports at every grade")
		var model:=Factory.create(kind); var top:=0.; var low:=INF
		preload("res://scripts/shared_finish.gd").refine(model,kind)
		for level in ["near","medium","far"]:
			var count:=0
			for mesh:MeshInstance3D in model.find_children("*_"+level,"MeshInstance3D",true,false):
				var at:=Transform3D.IDENTITY; var node:Node=mesh
				while node!=model: at=node.transform*at; node=node.get_parent()
				var box:=at*mesh.mesh.get_aabb(); count+=mesh.mesh.get_faces().size()/3; top=maxf(top,box.end.y); low=minf(low,box.position.y)
				expect(box.position.x>=-5.005 and box.end.x<=5.005 and box.position.z>=-3.005 and box.end.z<=3.005,"%s: %s stays on its plot"%[kind,mesh.name])
				expect(mesh.visibility_range_begin=={"near":0.,"medium":40.,"far":100.}[level],"%s: %s is drawn at its distance"%[kind,mesh.name])
				if mesh.name.begins_with("Stream"): continue
				for i in mesh.mesh.get_surface_count(): expect(mesh.get_active_material(i).vertex_color_use_as_albedo,"%s: %s shows its painted colours"%[kind,mesh.name])
			expect(count<={"near":28000,"medium":10000,"far":2500}[level],"%s: %d triangles %s"%[kind,count,level])
		expect(top>last and top>5.5,"%s: taller than the grade before: %.1f m"%[kind,top]); last=top
		expect(row.hit_height>=top-.1 and row.hit_height<top+.3,"%s: click box %.1f m for %.1f m"%[kind,row.hit_height,top])
		for port in row.ports: expect(model.find_child("Port_"+port.id,true,false)!=null,kind+": marker "+port.id)
		var goods:Node3D=model.find_child("Goods",true,false); var spill:Node3D=model.find_child("Spill",true,false)
		Loose.sync(model,kind,"slag",1.); expect(goods.visible and spill.visible and is_equal_approx(goods.scale.y,1.),kind+": full")
		var own:=0
		for mesh:MeshInstance3D in goods.find_children("*","MeshInstance3D",true,false): own+=int(mesh.get_active_material(0)==Loose.heap("slag"))
		expect(own==3,kind+": the heap takes the good's colour at every distance")
		Loose.sync(model,kind,"slag",.5); expect(goods.scale.y>.4 and goods.scale.y<.7,kind+": half full is lower")
		if Loose.FLOORS[Loose.KINDS.find(kind)]>=0.: expect(is_equal_approx(goods.position.y+goods.scale.y*Loose.FLOORS[Loose.KINDS.find(kind)],Loose.FLOORS[Loose.KINDS.find(kind)]),kind+": it sinks onto its floor, not through it")
		Loose.sync(model,kind,"slag",0.); expect(not goods.visible and not spill.visible,kind+": nothing left to show")
		model.free()
## The drawn size of a vehicle: half its width, and its height.
func vehicle(path:String) -> Vector2:
	var model:Node3D=load(path).instantiate(); var size:=Vector2.ZERO
	for mesh:MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		var at:=Transform3D.IDENTITY; var node:Node=mesh
		while node!=model: at=node.transform*at; node=node.get_parent()
		var box:=at*mesh.mesh.get_aabb(); size=size.max(Vector2(maxf(-box.position.x,box.end.x),box.end.y))
	model.free(); return size
func lanes() -> void:
	var pickup:=vehicle("res://assets/vehicles/pickups/pickup_regular.glb"); var lorry:=vehicle("res://assets/vehicles/trailer_trucks/flatbed_regular.glb")
	for kind in Loose.KINDS:
		if not Loose.has_lane(kind): continue
		var model:=Factory.create(kind); var side:=INF; var roof:=INF
		for mesh:MeshInstance3D in model.find_children("*_near","MeshInstance3D",true,false):
			var at:=Transform3D.IDENTITY; var node:Node=mesh
			while node!=model: at=node.transform*at; node=node.get_parent()
			if mesh.name.begins_with("Stream"): continue
			var points:=mesh.mesh.get_faces()
			for i in range(0,points.size(),3):
				var box:=AABB(at*points[i],Vector3.ZERO).expand(at*points[i+1]).expand(at*points[i+2])
				if box.end.y<.09: continue # The ground slab and what lies on it.
				var near:=maxf(0.,maxf(box.position.z,-box.end.z))
				if near<lorry.x+.05: roof=minf(roof,box.position.y)
				if box.position.y<lorry.y+.05: side=minf(side,near)
		expect(side>=lorry.x+.05 and side>=pickup.x+.5,"%s: %.2f m to the nearest leg, a lorry needs %.2f"%[kind,side,lorry.x])
		expect(roof>=lorry.y+.15 and roof>=pickup.y+.15,"%s: %.2f m of headroom, a lorry needs %.2f"%[kind,roof,lorry.y])
		print("%s: lane %.2f m wide, %.2f m high; pickup %.2f x %.2f, lorry %.2f x %.2f"%[kind,2*side,roof,2*pickup.x,pickup.y,2*lorry.x,lorry.y])
		model.free()
func fleet(w:WorldState,kind:String,tile:Vector2i) -> Dictionary:
	var cart:Dictionary=w.Carts.create(w,tile,kind); var p:=SettlerData.new(); p.id=w.next_id; w.next_id+=1; w.settlers.append(p)
	p.position=Definitions.tile_center(tile); w.assign(p,"Cart"); cart.driver=p.id; p.cart_id=cart.id; p.driving=true; cart.fuel_metres=w.Carts.tank_metres(cart)
	return cart
## Minutes from the first of the load to the last.
func fill(w:WorldState,cart:Dictionary) -> float:
	var began:=-1.
	for i in 100:
		w.advance(60.)
		if began<0. and cart.get("leg")=="pour": began=w.elapsed
		if cart.mode!="loading": return (w.elapsed-began)/60. if began>=0. else -1.
	return -1.
func loading() -> void:
	for turns in [0,1,2,3]:
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.coal=5000.
		var at:=Vector2i(45,103); var kind:String=Loose.KINDS[2+turns%2]; var b:=w.place_building(kind,at,turns,true); var why:=" (%s, turned %d)"%[kind,turns]
		expect(b!=null,"A store stands"+why)
		for y in range(at.y,at.y+b.footprint().y):
			for x in range(at.x,at.x+b.footprint().x): expect(w.walkable(Vector2i(x,y))==Loose.lane(b).has_point(Vector2i(x,y)),"Only the lane is open"+why)
		var car:=fleet(w,"pickup",at+Vector2i(-8,-6)); var lorry:=fleet(w,"lorry",at+Vector2i(-12,12)); var before:=DataSchema.number(w.stock.coal)
		var said:=Loose.dispatch(w,b,car); expect(said.ok,"A pickup is sent"+why+": "+said.message)
		expect(not Loose.dispatch(w,b,lorry).ok,"One vehicle at a time"+why)
		var took:=fill(w,car); expect(absf(took-30.)<=1.,"A pickup fills in 30 minutes: %.1f"%took+why)
		expect(car.cargo=={"coal":60} and w.stock.coal==before-60.,"Its load comes out of the stock"+why)
		for i in 12: w.advance(60.)
		expect(car.cargo=={"coal":60} and car.mode=="manual" and not Loose.lane(b).has_point(Definitions.world_tile(w.Carts.position(car))),"It drives out and keeps its load"+why)
		said=Loose.dispatch(w,b,lorry); expect(said.ok,"A lorry is sent"+why+": "+said.message)
		took=fill(w,lorry); expect(absf(took-60.)<=1.,"A lorry fills in an hour: %.1f"%took+why)
		expect(lorry.cargo=={"coal":1000} and w.stock.coal==before-1060.,"A full lorry"+why)
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.coal=20.; w.stock.slag=100.
	var b:=w.place_building("loose_store_g4",Vector2i(45,103),0,true); var low:=w.place_building("loose_store_g2",Vector2i(45,120),0,true)
	var car:=fleet(w,"pickup",Vector2i(38,100)); var barrow:=fleet(w,"wheelbarrow",Vector2i(38,98))
	expect(not Loose.dispatch(w,low,car).ok,"Grades 1 and 2 have no lane")
	expect(not Loose.dispatch(w,b,barrow).ok,"A wheelbarrow does not load from above")
	expect(Loose.dispatch(w,b,car).ok,"Sent for the last of the Coal")
	for i in 12: w.advance(60.)
	expect(car.mode=="loading" and car.cargo.get("coal",0)>0,"Half way: %s"%car)
	w.save_to("user://loose_store_test.json"); var saved:=WorldState.load_from("user://loose_store_test.json"); DirAccess.remove_absolute("user://loose_store_test.json"); var again:Dictionary=saved.get_cart(int(car.id))
	expect(again.mode=="loading" and int(again.store)==b.id and again.leg==car.leg,"A saved game remembers the loading")
	var model:=Factory.create(b.kind); var seen:=WorldSnapshot.new(w); var reach:=Loose.reaches(seen,seen.get_building(b.id))
	expect(reach.size()==2 and reach.count([])==1,"One sleeve comes down over a pickup: %s"%[reach])
	for i in 60: Loose.pour(model,"coal",reach,.05)
	expect(model.find_child("Stream0",true,false).visible!=model.find_child("Stream1",true,false).visible,"and Coal falls out of that one")
	for i in 60: Loose.pour(model,"coal",[[],[]],.05)
	expect(not model.find_child("Stream0",true,false).visible and is_equal_approx(model.find_child("Sleeve0",true,false).scale.y,Loose.STOWED),"It goes back up")
	model.free()
	for i in 40: w.advance(60.)
	expect(car.cargo=={"coal":20} and car.mode=="manual","It leaves with what there was: %s"%car)
	w.stock.coal=500.; expect(Loose.dispatch(w,b,car).ok,"Back for the rest")
	var took:=fill(w,car); expect(car.cargo=={"coal":60} and absf(took-20.)<=1.,"The other two thirds take 20 minutes: %.1f"%took)
	Loose.set_good(b,"slag"); expect(not Loose.dispatch(w,b,car).ok,"One good per load")
func site(w:WorldState,kind:String,from:Vector2i) -> BuildingData:
	for y in range(from.y,from.y+30,3):
		for x in range(from.x,from.x+30,3):
			if w.placement_error(kind,Vector2i(x,y),0,-1,true)=="": return w.place_building(kind,Vector2i(x,y),0,true)
	return null
func run() -> void:
	models(); lanes(); loading()
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var bay:=site(w,"loose_store_g1",Vector2i(40,30)); var bunker:=site(w,"loose_store_g2",Vector2i(60,30))
	expect(bay!=null and bunker!=null,"Two stores stand on the map")
	expect(Loose.good(bay)=="coal","A new store holds Coal")
	expect(not Loose.set_good(bay,"tool") and not Loose.set_good(bay,"water") and Loose.good(bay)=="coal","It takes only loose goods")
	expect(Loose.set_good(bunker,"compost") and Loose.good(bunker)=="compost","Bulk Compost can be stored")
	expect(Loose.set_good(bunker,"slag") and Loose.good(bunker)=="slag","Setting a store to Slag")
	w.stock.erase("coal"); w.stock.slag=250.; w.stock.sand=5.
	expect(is_equal_approx(Loose.level(w,bunker),.25) and Loose.level(w,bay)==0.,"250 kg of Slag fills a quarter of a 1,000 kg bunker; no Coal, no heap")
	Loose.set_good(bay,"slag"); expect(is_equal_approx(Loose.level(w,bay),250./1500.) and Loose.level(w,bay)==Loose.level(w,bunker),"Two stores for one good fill together")
	Loose.set_good(bay,"coal"); w.stock.coal=9000.; expect(Loose.level(w,bay)==1.,"More than it is drawn for still counts")
	var offered:=Loose.choices(w,bay); expect("coal" in offered and "slag" in offered and "sand" in offered and "water" not in offered,"The list offers Coal, Slag and the loose goods in stock")
	expect(Loose.report(w,bunker)=="Slag · 250 kg in the settlement","The inspector says what it holds: "+Loose.report(w,bunker))
	# Deliveries by hand.
	var s:=SettlerData.new(); s.id=1; w.settlers.append(s); s.position=Definitions.tile_center(bay.entrance_tile()); s.carried_good="coal"; s.carried_grade=1; s.carried_amount=4
	var target:=w._delivery_target(s,true); expect(target.get("building")==bay.id and target.get("mode")=="storage","Coal in hand goes to the coal store beside them: "+str(target))
	expect(w._delivery_target(s).get("building")!=bay.id,"Meals and vehicles still look for Storage")
	s.carried_good="slag"; expect(w._delivery_target(s,true).get("building")!=bay.id,"Slag does not go to the coal store")
	s.carried_good="wood"; expect(w._delivery_target(s,true).get("building") not in [bay.id,bunker.id],"Wood does not go to a Loose Store")
	s.carried_good="coal"; expect(w.assign(s,"Haul",bay.id) or s.job=="Haul","A settler with Coal can be sent there")
	var before:=DataSchema.number(w.stock.coal)
	for i in 40:
		if s.carried_amount==0: break
		w.advance(5)
	expect(s.carried_amount==0 and w.stock.coal>=before+4.,"The Coal is delivered: %s to %s"%[before,w.stock.coal])
	w.industry.rebuild(w); w.advance(60); expect(bunker.status.begins_with("Slag · "),"Status: "+bunker.status)
	bunker.enabled=false; expect(Loose.level(w,bunker)==0. or not w.usable_building(bunker),"A closed store shows nothing")
	print("LOOSE_STORE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
