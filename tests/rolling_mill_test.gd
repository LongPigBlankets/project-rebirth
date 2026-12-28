extends SceneTree
## The three Rolling Mills as installed: a winding table on one plot of 20 x 24 m that stands in the place of Cooling behind the casting wheel.
## They roll ingots while these still glow; only the higher grades can heat cold metal again. What is trimmed off is Waste Metal, most from the
## soft metals. On show lies what the recipe makes, in its own metal.
const Factory:=preload("res://scripts/power_factory.gd")
const Routes:=preload("res://scripts/module_routes.gd")
const Contract:=preload("res://scripts/asset_contract.gd")
const Orders:=preload("res://scripts/production_orders.gd")
const Inventory:=preload("res://scripts/graded_inventory.gd")
const HALF:=Vector2(10.01,12.01)
const AT:=Vector2i(40,40)
## Owner, 2026-12-28: six ingots of each metal: {product: amount} and the Waste Metal.
const OWNER:={"iron":[{"sheet":10,"rebar":15,"frame":6},8],"lead":[{"sheet":15},10],"copper@2":[{"copper_plates":10},6],
	"steel":[{"sheet@2":10,"rebar":30,"rebar@2":30,"frame@2":4},4],"aluminium":[{"sheet@3":15},4],"lightweight_alloy":[{"sheet@3":20},2],
	"durable_alloy":[{"sheet@3":20,"rebar@3":45},2],"durable_alloy@2":[{"sheet@3":20,"rebar@3":45},1],"high_temperature_alloy":[{"sheet@3":20,"rebar@3":45},2],
	"high_temperature_alloy@2":[{"sheet@4":15},1]}
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func bounds(root_node:Node3D,level:String) -> AABB:
	var out:=AABB(); var first:=true
	for m in root_node.find_children("*"+level,"MeshInstance3D",true,false):
		var to:=Transform3D.IDENTITY; var n:Node=m
		while n!=root_node: to=n.transform*to; n=n.get_parent()
		var box:AABB=to*m.mesh.get_aabb()
		if first: out=box; first=false
		else: out=out.merge(box)
	return out
func triangles(model:Node3D,level:String) -> int:
	var n:=0
	for m in model.find_children("*"+level,"MeshInstance3D",true,false):
		for s in m.mesh.get_surface_count(): n+=m.mesh.surface_get_array_index_len(s)/3
	return n
func models() -> void:
	for kind in Definitions.ROLLING_MILLS:
		var row:=Routes.row(kind); var model:=Factory.create(kind); expect(model!=null,kind+" has a model")
		if model==null: continue
		expect(int(row.footprint[0])==10 and int(row.footprint[1])==12,kind+" stands on 20 x 24 m")
		for level in ["_near","_medium","_far"]:
			var box:=bounds(model,level); expect(box.size.x>19.5 and box.size.z>23.5 and box.position.x>=-HALF.x and box.end.x<=HALF.x and box.position.z>=-HALF.y and box.end.z<=HALF.y,"%s%s fills its plot and stays on it: %s"%[kind,level,box])
			expect(box.end.y<=row.hit_height and box.end.y>row.hit_height-.7,"%s%s is %.1f m tall"%[kind,level,box.end.y])
		var count:=["_near","_medium","_far"].map(func(l): return triangles(model,l)); print(kind," triangles ",count)
		expect(count[0]<=130000 and count[1]<=60000 and count[2]<=22000 and count[0]>count[1] and count[1]>count[2],"%s has bounded levels of detail: %s"%[kind,count])
		for port in row.ports:
			var mark:=model.find_child("Port_"+port.id,true,false) as Node3D
			expect(mark!=null and mark.position.distance_to(Contract.position(port,row.footprint))<.001,kind+" "+port.id)
		moves(model,kind); shows(model,kind); model.free()
func moves(model:Node3D,kind:String) -> void:
	var one:Node3D=model.parts["RollingPiece0_0"][0]; model.pose(0.); var from:=one.position; model.pose(1.); expect(one.position.distance_to(from)>.05,kind+": the ingots ride down the table")
	model.rest(); model.run(0.,false); expect(model.heat==0. and fires(model).all(func(m): return m.emission_energy_multiplier==0.),kind+": nothing glows in a mill where nobody has worked")
	expect(model.materials.keys().filter(func(k): return k.ends_with("Rolling_Goods")).all(func(k): return model.materials[k].uv1_scale.x==0. and model.materials[k].uv1_offset.x>.01),kind+": all its goods are cold")
	for i in 30: model.run(.4,true)
	expect(model.clock>5.,kind+" works"); expect(model.heat==1. and not fires(model).is_empty() and fires(model).all(func(m): return m.emission_energy_multiplier>1.),kind+" glows at work")
	for i in 12: model.run(.5,false)
	expect(model.heat>0. and model.heat<1.,kind+": the metal cools slowly once the work stops")
	var stopped:float=model.clock; model.run(1.,false); expect(model.clock==stopped and model.speed==0.,kind+" stands still when work stops")
func fires(model:Node3D) -> Array: return model.materials.keys().filter(func(k): return k.ends_with("Fire")).map(func(k): return model.materials[k])
## What lies on the last lane, the rack and in the yard follows the recipe.
func shows(model:Node3D,kind:String) -> void:
	for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
		var r:Dictionary=Definitions.RECIPES[id]; model.show_order(r); var group:String={"frame":"frames","rebar":"rebar"}.get(r.product_family,"sheet")
		expect(model.group==group and model.LOOKS.has(r.consumes[0].good),"%s shows %s for %s"%[kind,model.group,id])
		for other in model.RACK:
			for part in ["Rack","Last","Yard"]:
				var name_:String="Rolling"+other.capitalize()+part
				if model.parts.has(name_): expect(model.parts[name_][0].visible==(other==group),"%s: %s while making %s"%[kind,name_,id])
		expect(model.parts.has("Rolling%sYard"%group.capitalize()),"%s has %s to show"%[kind,group])
func amounts() -> void:
	var seen:={}; var below:=[]
	for g in Definitions.ROLLING_MILLS.size():
		var kind:String=Definitions.ROLLING_MILLS[g]; var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		var full:Array=type.allowed_recipes.filter(func(id): return id not in type.half_speed)
		expect(type.grade==g+1 and type.worker_slots==2,kind+" has its grade and two places")
		expect(below.all(func(id): return id in full),kind+" keeps all that the grade before it makes"); expect(full.size()>below.size(),kind+" makes more: %d"%full.size())
		for id in below: expect(Definitions.RECIPES[id].production.paces.get(kind,1.)==2.*Definitions.RECIPES[id].production.paces.get(Definitions.ROLLING_MILLS[g-1],1.),"%s makes %s twice as fast"%[kind,id])
		for id in full:
			var r:Dictionary=Definitions.RECIPES[id]; var metal:=Inventory.key(r.consumes[0].good,int(r.consumes[0].min_grade)); var made:=Inventory.key(r.produces[0].good,int(r.produces[0].grade))
			if not OWNER.has(metal): expect(r.consumes[0].good in ["sheet","copper_plates"],"Only sheets are rolled a second time, and plates into foil: "+id); continue
			expect(int(r.consumes[0].qty)==6 and OWNER[metal][0].get(made,0)==int(r.produces[0].qty),"%s gives %s %s"%[metal,r.produces[0].qty,made])
			expect(r.produces.size()==2 and r.produces[1].good=="waste_metal" and int(r.produces[1].qty)==OWNER[metal][1],"%s leaves %s Waste Metal"%[metal,r.produces[1].qty]); seen[metal+" "+made]=true
		below=full
	for metal in OWNER:
		for made in OWNER[metal][0]: expect(seen.has(metal+" "+made),"Some mill rolls %s from %s"%[made,metal])
func world() -> WorldState: var w:=WorldState.new(false); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock={}; return w
func put(w:WorldState,kind:String,tile:Vector2i) -> BuildingData:
	var b:=BuildingData.new(); b.id=w.next_id; w.next_id+=1; b.kind=kind; b.tile=tile; b.current_recipe=Definitions.recipe_for(kind).id; w.buildings.append(b)
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; w.settlers.append(s); return b
## Runs one batch to its end and says whether it was delivered.
func batch(w:WorldState,b:BuildingData) -> bool:
	var had:=b.batches; w._production_tick(b)
	if not b.operation_working: return false
	b.progress=Definitions.RECIPES[b.current_recipe].duration-1.; w._production_tick(b); return b.batches==had+1
func feed() -> void:
	const REBAR:="order_rebar_1_a4b10d80c04d"
	# Straight behind the wheel: its ingots go first, then the ones cast to order.
	for kind in Definitions.ROLLING_MILLS:
		var w:=world(); var wheel:=put(w,"casting_mould",AT); var mill:=put(w,kind,AT+Vector2i(0,18)); w.industry.rebuild(w)
		expect(w.industry.receiver(w,wheel)==mill,"The wheel hands its ingots to "+kind); expect(w.set_recipe(mill,REBAR),"Rebar at "+kind)
		wheel.inventory_buffers.hot_cast_steel=6.; w.production_state.hot_cast_steel=6.; w.stock.steel=6.
		expect(batch(w,mill) and wheel.inventory_buffers.hot_cast_steel==0. and w.production_state.hot_cast_steel==6. and w.stock.steel==6.,kind+" takes the wheel's ingots first: "+mill.status)
		expect(w.stock.get("rebar",0)==30 and w.stock.get("waste_metal",0)==4,"%s rolls 30 bars and leaves the trimmings: %s"%[kind,w.stock])
		expect(batch(w,mill) and w.production_state.hot_cast_steel==0. and w.stock.steel==6.,kind+" then takes ingots cast elsewhere: "+mill.status)
		var cold:=batch(w,mill)
		if kind==Definitions.ROLLING_MILLS[0]: expect(not cold and w.stock.steel==6. and "glowing" in mill.status,"The first grade cannot heat cold steel: "+mill.status)
		else: expect(cold and w.stock.steel==0.,kind+" heats cold steel: "+mill.status); expect(not batch(w,mill) and "Storage" in mill.status,"Then it has none: "+mill.status)
	# Better steel keeps its grade on the way; one wheel's ingots are not enough for a grade that is not there.
	var w:=world(); var wheel:=put(w,"casting_mould",AT); var mill:=put(w,"rolling_mill",AT+Vector2i(0,18)); w.industry.rebuild(w); w.set_recipe(mill,REBAR)
	wheel.inventory_buffers={"hot_cast_steel":2.,"hot_cast_steel@2":5.}
	expect(batch(w,mill) and wheel.inventory_buffers.hot_cast_steel==0. and wheel.inventory_buffers["hot_cast_steel@2"]==1.,"Both grades are rolled, the lower first: %s"%wheel.inventory_buffers)
	# Lead is rolled cold, copper only from grade 2 on.
	w=world(); mill=put(w,"rolling_mill",AT); w.industry.rebuild(w); w.set_recipe(mill,"order_sheet_1_rolled_lead"); w.stock.lead=6.
	expect(batch(w,mill) and w.stock.lead==0. and w.stock.get("sheet",0)==15,"Cold lead at grade 1: "+mill.status)
	w.set_recipe(mill,"order_copper_plates_1_rolled"); w.production_state["hot_cast_copper"]=6.; expect(not batch(w,mill),"Recovered copper is too poor")
	w.production_state["hot_cast_copper@2"]=6.; expect(batch(w,mill) and w.stock.get("copper_plates",0)==10,"Refined copper, still glowing: "+mill.status)
	# The panel shows the same supply as the machine uses.
	w=world(); wheel=put(w,"casting_mould",AT); mill=put(w,"rolling_mill",AT+Vector2i(0,18)); w.industry.rebuild(w); w.set_recipe(mill,REBAR); wheel.inventory_buffers.hot_cast_steel=4.; w.stock.steel=50.
	expect(is_equal_approx(Inventory.quantity(Orders.pool_for(w,mill,Definitions.RECIPES[REBAR]),"steel"),4.),"Cold steel does not count at grade 1")
	mill.kind="rolling_mill_g2"; expect(is_equal_approx(Inventory.quantity(Orders.pool_for(w,mill,Definitions.RECIPES[REBAR]),"steel"),54.),"It does from grade 2 on")
## The smoke of a reheating furnace goes up a chimney that touches the mill, or into the air.
func smoke() -> void:
	var w:=world(); var mill:=put(w,"rolling_mill_g2",AT); w.set_recipe(mill,"order_rebar_1_a4b10d80c04d"); w.stock.steel=60.
	w._production_tick(mill); expect(mill.operation_working,"It rolls: "+mill.status); w.industry.tick(w); expect(int(mill.stats.get("exhaust_destination",0))==-1,"Without a chimney it escapes")
	var tower:=put(w,"exhaust_tower",AT+Vector2i(-Definitions.BUILDINGS.exhaust_tower.size.x,1)); w.industry.dirty=true; w._production_tick(mill); w.industry.tick(w)
	expect(int(mill.stats.get("exhaust_destination",-1))==tower.id and tower.stats.exhaust_flow.get("smoke",0.)>0.,"An Exhaust against the mill takes it: %s"%[tower.stats])
func _init() -> void:
	create_timer(80).timeout.connect(func(): push_error("Out of time"); quit(1))
	models(); amounts(); feed(); smoke()
	print("ROLLING_MILL_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
