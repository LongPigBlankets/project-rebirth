extends SceneTree
const Inventory=preload("res://scripts/graded_inventory.gd")
const Orders=preload("res://scripts/production_orders.gd")
const Fixture=preload("res://tests/process_fixture.gd")
var failures:=0
var tested:=0
func expect(ok:bool,msg:String) -> void:
	if not ok: failures+=1; push_error(msg)

func _init() -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var worker:=SettlerData.new()
	worker.id=42
	worker.job="Work"
	worker.skills.mechanical=3
	var b:=BuildingData.new()
	b.id=1
	b.tile=Vector2i(40,40)
	w.buildings.append(b)
	w.settlers.append(worker)
	worker.workplace_id=b.id
	worker.inside_building=b.id
	var site_job:Dictionary={}
	var robot_job:Dictionary={}
	for id in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		var spec:Dictionary=r.production
		if spec.is_empty(): continue
		if not r.produces.is_empty():
			expect(Definitions.RECIPE_DEFS[id].validate(Definitions.GOODS).is_empty(),"Invalid typed recipe "+id)
		b.kind=r.building_type
		b.tile=Vector2i(40,40)
		if spec.get("coastal",false): b.tile=Vector2i(-900,-8701)
		if spec.has("deposit"):
			var field=Orders.Catalog.rows("underground_fields").filter(func(f):return f.type==spec.deposit)[0]
			b.tile=DataSchema.vector2i_value(field.center)-b.footprint()/2
		w.buildings.resize(1)
		Fixture.assemble(w,b,spec)
		if b.kind in Definitions.METAL_ATTACHMENTS: # A bay works only inside its refinery.
			var core:=BuildingData.new(); core.id=w.next_id; w.next_id+=1; core.kind="metal_refinery_g1"; core.tile=b.tile+Vector2i(60,0); w.buildings.append(core)
			b.stats={"refinery_core":core.id,"bay":"north"}
		w.water_tiles.clear()
		if b.kind in Definitions.LIQUID_VALVES:
			var size:Vector2i=Definitions.BUILDINGS[b.kind].size
			for y in range(b.valve_bank().size.y,size.y):
				for x in size.x: w.water_tiles[b.valve_tile(x,y)]=true
		if b.kind in Orders.Coolant.STATIONS: # A Coolant Tank on its inlet, full.
			Fixture.assemble(w,b,{"line":[{"source":0,"port":"coolant_in","peer":"coolant_out","kinds":["coolant_tank_g1"]}]})
			w.buildings[-1].inventory_buffers.water=500.
		b.stats=b.stats.duplicate() if b.kind in Definitions.METAL_ATTACHMENTS else {}
		if b.kind in Definitions.OIL_ATTACHMENTS:
			var host:=BuildingData.new()
			host.kind="petroleum_refinery_g1" if b.kind in Definitions.REFINERY_ATTACHMENTS else "petrochemical_plant_g1"
			host.id=w.next_id+1
			w.buildings.append(host)
			var site:=w.Manufacturing.layout(host,"WS")
			b.tile=site.tile
			b.quarter_turns=site.rotation
			b.stats=w.Manufacturing.mount(w,b.tile,b.quarter_turns,b.kind)
		b.inventory_buffers={}
		w.production_state={}
		w.stock={"water":0.0}
		expect(w.set_recipe(b,id),"Could not select "+id)
		for t in r.consumes+r.produces:
			expect(t.qty>0,"Missing quantity in "+id)
		for t in Orders.required(r,b,w)+([spec.catalyst] if spec.has("catalyst") else []):
			if t.good in ["steam","hot_water"]:
				Orders.Thermal.add(b,Inventory.key(t.good,t.min_grade),t.qty,100 if t.good=="steam" else 0)
			else:
				Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state if t.good in Orders.FLOWS else w.stock,t.good,t.qty,t.min_grade)
		if spec.get("retort","") in ["burn","condense"]:
			var gas_port:="gas_in" if spec.retort=="condense" else "fuel_in"
			var fixture=preload("res://tests/process_fixture.gd")
			var nodes:=fixture.assemble(w,b,{"line":[{"source":0,"port":gas_port,"peer":"gas_out","kinds":["retort"]}]})
			nodes[1].inventory_buffers.retort_gas=w.stock.retort_gas
			w.stock.erase("retort_gas")
		var before:=b.batches
		b.progress=r.duration-1
		if r.product_family=="phosgene":
			for good in ["carbon_monoxide","chlorine","electricity"]:
				var pool:Dictionary=w.production_state if good=="electricity" else w.stock
				var full:float=pool.get(good,0.); expect(full==r.consumes.filter(func(c): return c.good==good)[0].qty,"Missing catalogue input "+good)
				pool[good]=0
				var stock:=w.stock.duplicate()
				var flows:=w.production_state.duplicate()
				w._production_tick(b)
				expect(b.batches==before and b.progress==r.duration-1 and w.stock==stock and w.production_state==flows,"Incomplete bill spent inputs without "+good)
				pool[good]=full
		var expected:=Orders.outputs(w,r)
		w._production_tick(b)
		expect(b.batches==before+1,id+" batch failed · "+b.status)
		if r.product_family=="phosgene":
			expect(w.stock.carbon_monoxide==0 and w.stock.chlorine==0 and is_zero_approx(w.production_state.electricity) and w.stock.phosgene==1,"Charge the full bill once")
		if spec.has("catalyst"):
			expect(Inventory.quantity(w.stock,spec.catalyst.good,spec.catalyst.min_grade)>=spec.catalyst.qty,id+" lost catalyst")
		if spec.has("randomMix"):
			var total:=0.0
			for product in expected: total+=product.qty
			expect(is_equal_approx(total,6.0),"Rubbish conservation")
		if spec.has("installed"):
			expect(Orders.required(r,b,w).size()==r.consumes.size(),id+" charged equipment twice")
		if spec.get("repair",false): robot_job=r
		if id.begins_with("order_locomotive_1_"): site_job=r
		if id=="order_cool_iron_3":
			expect(w.stock.get("iron@3")==1,"Refined iron output")
		tested+=1
	expect(tested>900,"Missing review catalogue")
	b.kind="workshop"
	worker.skills.mechanical=2
	expect(not Orders.qualification(w,b,robot_job,[worker]).is_empty(),"G1/L2 cannot repair")
	w.stock["tool@2"]=1
	expect(Orders.fit_attachment(w,b) and w.stock["tool@2"]==0,"Fitting consumes the supplied tool")
	expect(not Orders.fit_attachment(w,b),"Prevent repeat charges")
	expect(Orders.qualification(w,b,robot_job,[worker]).is_empty(),"G2 attachment alone qualifies")
	b.stats={}
	worker.skills.mechanical=3
	expect(Orders.qualification(w,b,robot_job,[worker]).is_empty(),"L3 mechanic alone qualifies")
	w.production_state={}
	w.set_recipe(b,site_job.id)
	b.progress=site_job.duration-1
	w._production_tick(b)
	var other:=BuildingData.new()
	other.kind="workshop"
	expect(not Orders.qualification(w,other,site_job,[worker]).is_empty(),"A second workshop cannot duplicate the wreck")
	print("PRODUCTION_ORDERS_TEST: %d orders, %d failures"%[tested,failures])
	quit(1 if failures else 0)
