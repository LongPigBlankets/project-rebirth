extends SceneTree
## The Mixed Storages: their models, how the bays change over with the stock, and that they serve as Storage in every rule.
const Mixed=preload("res://scripts/mixed_store.gd")
const Pallets=preload("res://scripts/pallet_store.gd")
const Loose=preload("res://scripts/loose_store.gd")
const Lines=preload("res://scripts/goods_lines.gd")
const Factory=preload("res://scripts/power_factory.gd")
const EMPTY:={"packed":{},"loose":{},"liquid":{}}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func near(a:float,b:float) -> bool: return absf(a-b)<.01
func _init() -> void:
	create_timer(70).timeout.connect(func(): push_error("timed out"); quit(1))
	run.call_deferred()
func fresh() -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.clear(); return w
func put(w:WorldState,kind:String,at:Vector2i,turn:=0) -> BuildingData:
	if kind in ["digsite","pump"]: # Only placed beside an excavation or a river, which are nowhere near.
		var b:=BuildingData.new(); b.kind=kind; b.id=w.next_id; w.next_id+=1; b.tile=at; b.quarter_turns=turn; b.hp=100; w.buildings.append(b); w.industry.dirty=true; return b
	var made=w.place_building(kind,at,turn,true); expect(made!=null,"Placed %s: %s"%[kind,w.placement_error(kind,at,turn,-1,true)]); return made
## A module turned and set so that this port opens `out` onto `tile`.
func facing(w:WorldState,kind:String,id:String,tile:Vector2i,out:Vector2i) -> BuildingData:
	for turn in 4:
		var b:=BuildingData.new(); b.kind=kind; b.quarter_turns=turn; b.tile=Vector2i.ZERO
		for p in w.Industry.ports(b):
			if p.id==id and p.direction==out: return put(w,kind,tile-p.cell-out,turn)
	return null
func run_lines(w:WorldState,hours:float) -> void:
	for i in roundi(hours*3600./Definitions.TICK): w.elapsed+=Definitions.TICK; w.industry.tick(w)
func batches(m:Node3D,id:String) -> int:
	var batch:MultiMeshInstance3D=m.get_node_or_null("Pallets_"+id+"_near")
	return batch.multimesh.instance_count if batch!=null and batch.visible else 0
func fitted(m:Node3D,bay:int) -> Array:
	var out:=[]
	for id in ["Fit_pen","Fit_rack2","Fit_rack3","Fit_tank2","Fit_tank3","Heap","Pointer"]:
		var node:Node3D=m.get_node_or_null("Bay%d_%s"%[bay,id])
		if node!=null and node.visible: out.append(id)
	return out

func models() -> void:
	for kind in Mixed.KINDS:
		var row:Dictionary=Definitions.BUILDING_TYPES[kind]; var hall:=Mixed.hall(kind); expect(row.footprint==[5,3],kind+": the stores' own plot, 10 by 6 m")
		expect(row.grade==(2 if hall else 1) and row.tech_level==row.grade,kind+": grade and tech level (owner)")
		var m:=Factory.create(kind); preload("res://scripts/shared_finish.gd").refine(m,kind); var top:=0.
		for level in ["near","medium","far"]:
			var count:=0
			for mesh:MeshInstance3D in m.find_children("*_"+level,"MeshInstance3D",true,false):
				if not mesh.get_parent().visible and mesh.get_parent()!=m: continue
				var box:=mesh.mesh.get_aabb(); var at:float=mesh.position.x+(mesh.get_parent().position.x if mesh.get_parent() is Node3D else 0.); count+=mesh.mesh.get_faces().size()/3; top=maxf(top,box.end.y)
				expect(box.position.x+at>=-5.005 and box.end.x+at<=5.005 and box.position.z>=-3.005 and box.end.z<=3.005,"%s: %s stays on its plot"%[kind,mesh.name])
				expect(mesh.visibility_range_begin==Pallets.RANGES[level].x,"%s: %s is drawn at its distance"%[kind,mesh.name])
				for i in mesh.mesh.get_surface_count(): expect(mesh.get_active_material(i)!=null and mesh.get_active_material(i).vertex_color_use_as_albedo,"%s: %s shows its painted colours"%[kind,mesh.name])
			var goods:=0
			for batch:MultiMeshInstance3D in m.find_children("Pallets_*_"+level,"MultiMeshInstance3D",true,false):
				expect(batch.visibility_range_begin==Pallets.RANGES[level].x and batch.visibility_range_end==Pallets.RANGES[level].y,"%s is drawn at its distance"%batch.name)
				goods+=batch.multimesh.instance_count*batch.multimesh.mesh.get_faces().size()/3
			print("%s %s: %d triangles, %d more in goods"%[kind,level,count,goods]); expect(count+goods<={"near":70000,"medium":24000,"far":7000}[level],"%s: %d triangles %s"%[kind,count+goods,level])
		expect(row.hit_height>=top-.1 and row.hit_height<top+.3,"%s: click box %.1f m for %.1f m"%[kind,row.hit_height,top])
		expect(m.find_children("Load_*","",true,false).is_empty(),kind+": the sample loads are gone")
		for port in row.get("ports",[]): expect(m.find_child("Port_"+port.id,true,false)!=null,"Marker "+port.id)
		expect(row.get("ports",[]).is_empty()==not hall,kind+": only the hall has a belt and a pipe")
		# The mockup's order: pallets, coal, liquid, pallets, ore, pallets.
		expect(m.get_meta("bays").map(func(k): return k.get_slice(":",0))==["packed","loose","liquid","packed","loose","packed"],"%s: shown as in the mockup: %s"%[kind,m.get_meta("bays")])
		stocks(m,kind,hall); m.free()
	var a:=Factory.create(Mixed.KINDS[0]); var b:=Factory.create(Mixed.KINDS[0]); Mixed.show(a,EMPTY,{}); expect(batches(a,"drum")==0 and batches(b,"drum")>0,"Two stores are drawn apart"); a.free(); b.free()
## The same model through one stock after another.
func stocks(m:Node3D,kind:String,hall:bool) -> void:
	var fill:=func(mix:Dictionary) -> Array: Mixed.show(m,mix,Mixed.demand(mix,1.)); return m.get_meta("bays")
	var bays:Array=fill.call({"packed":{"box":6.},"loose":{},"liquid":{}})
	expect(bays.count("packed")==6 and batches(m,"box")==(6*Mixed.places(kind,0)+(6+1) if hall else 42),"%s: all pallets: %d"%[kind,batches(m,"box")])
	for i in 6: expect(fitted(m,i)==(["Fit_rack3"] if i in Mixed.TALL else ["Fit_rack2"]) if hall else fitted(m,i).is_empty(),"%s bay %d: %s"%[kind,i,fitted(m,i)])
	bays=fill.call({"packed":{},"loose":{"coal":4.,"sand":.5},"liquid":{}})
	expect(bays.count("loose:coal")==4 and bays.count("loose:sand")==1 and bays.count("")==1 and batches(m,"box")==0,"%s: a bay for each loose good: %s"%[kind,bays])
	for i in 6:
		if not bays[i].begins_with("loose"): expect("Heap" not in fitted(m,i) and "Fit_pen" not in fitted(m,i),"%s bay %d: no pen"%[kind,i]); continue
		expect(fitted(m,i)==["Fit_pen","Heap"],"%s bay %d: a pen: %s"%[kind,i,fitted(m,i)])
		var heap:Node3D=m.get_node("Bay%d_Heap"%i); expect(near(heap.scale.y,1. if bays[i]=="loose:coal" else .55) and near(heap.position.y+Mixed.FLOOR*heap.scale.y,Mixed.FLOOR),"%s: heap %.2f"%[kind,heap.scale.y])
		var shown:=[]
		for mesh:MeshInstance3D in heap.find_children("*","MeshInstance3D",true,false)+([heap] if heap is MeshInstance3D else []): shown.append(mesh.get_active_material(0)==Loose.heap(bays[i].get_slice(":",1)))
		expect(not shown.is_empty() and shown.all(func(ok): return ok),"%s: the heap has its good's colour"%kind)
	bays=fill.call({"packed":{},"loose":{},"liquid":{"water":2.5}})
	expect(bays[2]=="liquid:water" and bays[3]=="liquid:water" and bays.count("liquid:water")==3,"%s: water, the tall bays first: %s"%[kind,bays])
	if hall:
		expect(fitted(m,2)==["Fit_tank3","Pointer"] and near(m.get_node("Bay2_Pointer").position.y,Mixed.POINTER.tank3[1]) and "Fit_tank2" in fitted(m,1),"Tall tanks in the middle: %s"%[fitted(m,2)])
		expect(near(m.get_node("Bay1_Pointer").position.y,lerpf(Mixed.POINTER.tank2[0],Mixed.POINTER.tank2[1],.5)),"The pointer stands at half")
	else: expect(batches(m,"drum")==20 and batches(m,"cage")==3,"Twenty drums and a caged tank to each bay: %d, %d"%[batches(m,"drum"),batches(m,"cage")])
	Mixed.show(m,EMPTY,{}); expect(batches(m,"drum")+batches(m,"cage")+batches(m,"box")==0 and m.get_meta("bays").all(func(k): return k==""),kind+": empty")
	for i in 6: expect(fitted(m,i).size()==(1 if hall else 0),"%s: empty bays are racks in the hall and bare in the yard"%kind)

func arranging() -> void:
	var r:=RandomNumberGenerator.new(); r.seed=7; var keys:=["packed","loose:coal","loose:sand","loose:slag","liquid:water","liquid:diesel","loose:clay","liquid:milk"]
	var bays:=[]; var moved:=0
	for n in 400:
		var wants:={}
		for key in keys:
			if r.randf()<.55: wants[key]=r.randf_range(.01,2.6)
		var before:=bays; bays=Mixed.arrange(wants,before); var kinds:=0
		expect(bays.size()==6,"Six bays")
		for key in wants: kinds+=int(bays.has(key))
		expect(kinds==mini(6,wants.size()),"Every kind of goods has a bay while there are bays: %s %s"%[wants,bays])
		for key in bays: expect(key=="" or wants.has(key),"No bay for goods that are gone")
		if wants.values().reduce(func(a,b): return a+ceilf(b),0.)<=6: for key in wants: expect(bays.count(key)>=ceili(wants[key]-.001),"Room for all of it: %s %s"%[wants,bays])
		expect(Mixed.arrange(wants,bays)==bays,"The same stock leaves the bays alone")
		for i in 6: # A bay keeps its goods while they are due at least as many bays as before.
			if before.size()==6 and before[i]!="" and bays.count(before[i])>=before.count(before[i]): expect(bays[i]==before[i],"Bay %d stays: %s to %s"%[i,before,bays]); moved+=1
		var full:=Mixed.fills(wants,bays)
		for i in 6: expect(full[i]>=0. and full[i]<=1. and (bays[i]!="" or full[i]==0.),"Fill %s"%[full])
	expect(moved>200,"Bays were kept %d times"%moved)
	expect(Mixed.arrange({"packed":2.02},Mixed.arrange({"packed":2.02})).count("packed")==3 and Mixed.arrange({"packed":1.95},["packed","packed","packed","","",""]).count("packed")==3 and Mixed.arrange({"packed":1.85},["packed","packed","packed","","",""]).count("packed")==2,"A bay is not given up at once, so that none flickers")
## Heavy goods stand at the bottom, nothing stands on nothing, and no two loads share a place.
func stacks() -> void:
	for kind in Mixed.KINDS:
		for bay in 6:
			for looks in [["box","ingot","crate","plate","box","crate","brick"],["pipe","part","gas","box","crate"],["pipe","pipe","pipe","pipe","pipe","pipe"],["box"]]:
				var rows:=Mixed.pallets(kind,bay,looks); var seen:={}
				for one in rows:
					seen[one.at.snappedf(.01)]=true; expect(absf(one.at.x)+.42*one.scale<=5. and absf(one.at.z)+.43*one.scale<=3.,"%s: on the plot %s"%[kind,one])
					if Mixed.hall(kind): expect(one.at.y+Mixed.top_of(one.look)*one.scale<Mixed.FLOOR+Mixed.HALL.level*(roundi((one.at.y-Mixed.FLOOR)/Mixed.HALL.level)+1)-.13,"A load clears the beam above: %s"%one.look)
					elif one.at.y>Mixed.FLOOR+.1:
						var under:Array=rows.filter(func(o): return near(o.at.z,one.at.z) and o.at.y<one.at.y); expect(under.size()==1 and under[0].look not in Mixed.UNEVEN and absf(under[0].at.y+Mixed.top_of(under[0].look)*under[0].scale-one.at.y)<.01,"It stands on the load below"); expect(Mixed.HEAVY.find(under[0].look)<=Mixed.HEAVY.find(one.look),"which is no lighter")
				expect(seen.size()==rows.size() and (rows.size()==looks.size() or not Mixed.hall(kind) and rows.size()>=4),"%s: each has its place: %d of %d"%[kind,rows.size(),looks.size()])
func goods() -> void:
	for pair in [["coal","loose"],["sand","loose"],["water","liquid"],["diesel","liquid"],["milk","liquid"],["steel","packed"],["wood","packed"],["berries","packed"],["oxygen","packed"],["explosive","packed"],["wood_ash","packed"],["window_glazing","packed"],["molten_steel",""],["hot_cast_steel",""],["frozen_meat",""],["electricity",""],["steam",""],["motor","packed"]]: expect(Mixed.form(pair[0])==pair[1],"%s is %s"%[pair[0],Mixed.form(pair[0])])
	expect(Mixed.look("oxygen")=="gas" and Mixed.look("wood")=="board" and Mixed.look("steel")=="plate","Looks")
	for id in Definitions.GOODS: if Mixed.form(id)=="packed": expect(Mixed.look(id) in Mixed.HEAVY,"%s has a look: %s"%[id,Mixed.look(id)])
	for port in Definitions.BUILDING_TYPES[Mixed.KINDS[1]].ports:
		for id in port.carries: expect(Mixed.form(id)==("loose" if port.id.begins_with("loose") else "liquid" if port.id.begins_with("liquid") else "packed"),"%s carries %s"%[port.id,id])

func world_rules() -> void:
	var w:=fresh(); var yard:=put(w,Mixed.KINDS[0],Vector2i(50,40)); var hall:=put(w,Mixed.KINDS[1],Vector2i(50,50))
	w.stock.coal=200.; w.stock.steel=100.; w.stock.water=100.; var mix:=Mixed.held(w); var wants:=Mixed.shares(w,yard.kind,mix)
	expect(near(mix.loose.coal,200.*Definitions.unit_weight("coal")) and near(wants["loose:coal"],mix.loose.coal*6./1200.) and near(wants["liquid:water"],.5),"Both stores fill together: %s"%wants)
	var coal:=put(w,"loose_store_g1",Vector2i(60,40)); Loose.set_good(coal,"coal"); expect(not Mixed.held(w).loose.has("coal"),"A Loose Store set to coal takes the coal first")
	w.stock.coal=700.; expect(near(Mixed.held(w).loose.coal,(700.-Loose.capacity(coal.kind))*Definitions.unit_weight("coal")),"and what it has no room for comes here")
	put(w,"pallet_store_g1",Vector2i(60,50)); expect(Mixed.held(w).packed.is_empty() or Pallets.total(Mixed.held(w).packed)<100.*Definitions.unit_weight("steel"),"Steel goes to the racks first")
	w.stock.berries=5.; expect(near(Mixed.held(w).packed.get("crate",0.),5.*Definitions.unit_weight("berries")),"but the racks take no berries")
	w.industry.rebuild(w); w.advance(60); expect("Settlement stock" in yard.status and "kg" in hall.status,"Status: "+yard.status)
	# In the rules they are Storage.
	for store in [yard,hall]:
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.position=Definitions.tile_center(store.entrance_tile()); s.carried_good="diesel"; s.carried_grade=1; s.carried_amount=2
		for cart in [true,false]: expect(w._delivery_target(s,cart).get("building")==store.id and w._delivery_target(s,cart).get("mode")=="storage","Anything in hand goes to %s: %s"%[store.kind,w._delivery_target(s,cart)])
		expect(w.assign(s,"Haul",store.id) or s.job=="Haul","and may be ordered there")
		for i in 40:
			if s.carried_amount==0: break
			w.advance(5)
		expect(s.carried_amount==0,"It is delivered")
		w.Water.stored(store); store.inventory_buffers.water=20.; var drink:Dictionary=w.Water.choose(w,s); expect(drink.get("kind")=="storage" and drink.get("building")==store.id,"Drinking water is fetched at %s: %s"%[store.kind,drink]); store.inventory_buffers.erase("water"); w.settlers.erase(s)
	expect(near(w.Inventory.quantity(w.stock,"diesel"),4.),"Four Diesel in stock: %s"%w.Inventory.quantity(w.stock,"diesel"))
## A full pickup drives to either grade by itself and unloads there.
func vehicles() -> void:
	for kind in Mixed.KINDS:
		var w:=fresh(); var store:=put(w,kind,Vector2i(50,40)); var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
		var from:=store.entrance_tile()+Vector2i(8,4); s.position=Definitions.tile_center(from); var truck:Dictionary=w.Carts.create(w,from,"pickup"); truck.fuel_metres=3000.
		expect(w.Carts.assign_driver(w,truck,s),kind+": a driver"); truck.cargo={"wood":w.Carts.capacity(truck)}; var load_:float=truck.cargo.wood
		for i in 300:
			if truck.cargo.is_empty(): break
			w.advance(2)
		expect(truck.cargo.is_empty() and near(w.stock.get("wood",0.),load_),"%s: a pickup unloads its %.0f Wood: %s left, %s in stock"%[kind,load_,truck.cargo,w.stock.get("wood",0.)])
	# A driver who boards with something in hand sets it down, and still goes for a load.
	var w:=fresh(); var store:=put(w,"mixed_store_g2",Vector2i(50,40)); var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
	var at:=store.entrance_tile()+Vector2i(8,4); s.position=Definitions.tile_center(at); s.carried_good="wood"; s.carried_amount=2
	var truck:Dictionary=w.Carts.create(w,at,"pickup"); truck.fuel_metres=9000.; w.drop_goods("hematite",60,at+Vector2i(10,0)); expect(w.Carts.assign_driver(w,truck,s),"A driver with full hands")
	for i in 240: # Drivers look for a load every quarter of an hour.
		if near(w.stock.get("hematite",0.),60.) and near(w.stock.get("wood",0.),2.): break
		w.advance(30)
	expect(s.carried_amount==0 and near(w.stock.get("hematite",0.),60.) and near(w.stock.get("wood",0.),2.),"Hands emptied, ore fetched: %s, %s"%[w.stock,s.activity])
func belts() -> void:
	var w:=fresh(); var cooling:=put(w,"cooling",Vector2i(50,100)); var out:=Vector2i.ZERO; var at:=Vector2i.ZERO
	for p in w.Industry.ports(cooling): if p.id=="steel": at=p.cell; out=p.direction
	var hall:=facing(w,Mixed.KINDS[1],"goods_in",at,-out); w.industry.rebuild(w)
	expect(hall!=null and w.industry.goods.lines.any(func(l): return l.to==hall.id and l["in"]=="goods_in"),"The hall joins the Cooling Station's steel outlet"); cooling.inventory_buffers.steel=50.; run_lines(w,1.); expect(near(w.stock.get("steel",0.),30.),"30 steel an hour: %s"%w.stock.get("steel",0.))
	w=fresh(); var dig:=put(w,"digsite",Vector2i(60,100))
	for p in w.Industry.ports(dig): if p.id=="ore": at=p.cell; out=p.direction
	hall=facing(w,Mixed.KINDS[1],"loose_in",at,-out); w.industry.rebuild(w); dig.inventory_buffers.hematite=50.; run_lines(w,1.); expect(near(w.stock.get("hematite",0.),30.),"Ore comes in at the loose inlet: %s"%w.stock.get("hematite",0.))
	expect(not Lines.accepts(hall,"hematite","goods_in") and Lines.accepts(hall,"hematite","loose_in") and not Lines.accepts(hall,"steel","loose_in"),"Loose goods and pallets each have their own place")
	w=fresh(); var pump:=put(w,"pump",Vector2i(70,100))
	for p in w.Industry.ports(pump): if p.id=="water_out": at=p.cell; out=p.direction
	var turn:=0 if out.x!=0 else 1; put(w,"water_pipe",at+out,turn); hall=facing(w,Mixed.KINDS[1],"liquid_in",at+out,-out); w.industry.rebuild(w)
	var over:float=w.industry.irrigate(w,pump,25.); expect(near(over,0.) and near(w.stock.get("water",0.),25.) and near(w.Water.stored(hall),25.),"A Pump's water joins the drinking water: %s left, %s in stock"%[over,w.stock.get("water",0.)])
	hall.hp=0; expect(near(w.industry.irrigate(w,pump,25.),25.),"but not in a ruin")
func run() -> void:
	models(); arranging(); stacks(); goods(); world_rules(); vehicles(); belts()
	print("MIXED_STORE_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
