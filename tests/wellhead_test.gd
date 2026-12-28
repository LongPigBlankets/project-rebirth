extends SceneTree
const View=preload("res://scripts/craft_works_view.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var failures:=0
var checks:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func xy(p:Node3D) -> Vector2:
	return Vector2(p.position.x,p.position.y)

func check_pad(kind:String) -> void:
	var b:=BuildingData.new()
	b.kind=kind
	var size:=Vector2i(15,15)
	var pad:=WorldState.new()
	expect(pad.placement_error(kind,Vector2i(20,30),0,-1,true).is_empty(),"Place "+kind)
	var outlets:={"heat_in":Vector3(-15,.45,0),"oil_out":Vector3(15,.45,6)}
	if kind=="oil_g2":
		outlets.gas_out=Vector3(8,.45,-15)
		outlets.water_out=Vector3(14,.45,-15)
	for turn in 4:
		b.quarter_turns=turn
		expect(b.footprint()==size,"30 m square")
		var ports:=Modules.ports(b)
		expect(ports.size()==outlets.size(),"Port count")
		for port in ports:
			if port.id=="gas_out":expect(port.carries==["methane","ethane"],"Both gas products on the header")
			var center:=Definitions.tile_center(b.tile+Vector2i(7,7))
			var local:Vector3=(port.position-center).rotated(Vector3.UP,turn*PI*.5)
			expect(local.distance_to(outlets[port.id])<.001,"Port alignment "+port.id+" "+str(local))
	var n:=Node3D.new()
	View.build(n,b)
	var parts:Dictionary=n.get_meta("mechanisms")
	b.operation_working=true
	if kind=="oil_g1":
		var axle:=xy(parts.Counterweights)
		var saddle:=xy(parts.Walkingbeam)
		var pin:=xy(parts.PitmanL)
		var joint:=xy(parts.Crosshead)
		var rod_top:=xy(parts.Rodclamp)
		var stroke:=0.
		for step in 72:
			View.sync(n,b,.05)
			var moving_pin:=xy(parts.PitmanL)
			var end:=xy(parts.Crosshead)
			expect(moving_pin.is_equal_approx(xy(parts.PitmanR)),"Synchronized cranks")
			expect(absf(moving_pin.distance_to(axle)-pin.distance_to(axle))<.001,"Crank radius")
			expect(absf(end.distance_to(saddle)-joint.distance_to(saddle))<.001,"Beam radius")
			expect(absf(end.distance_to(moving_pin)-joint.distance_to(pin))<.001,"Rigid link")
			expect(is_equal_approx(xy(parts.Rodclamp).x,rod_top.x),"Rod stays vertical")
			stroke=maxf(stroke,rod_top.y-xy(parts.Rodclamp).y)
		expect(stroke>3.3 and stroke<3.5 and xy(parts.Rodclamp).is_equal_approx(rod_top),"Full pump stroke")
		b.operation_working=false
		var before:Transform3D=parts.Counterweights.transform
		View.sync(n,b,.5)
		expect(parts.Counterweights.transform==before,"Idle crank parked")
	else:
		View.sync(n,b,.5)
		expect(absf(parts.Wellheadvalve.rotation.y)>1.5,"Actuator opens")
		b.operation_working=false
		View.sync(n,b,.5)
		expect(is_zero_approx(parts.Wellheadvalve.rotation.y),"Actuator closes")
	n.free()

func hosts(order:String) -> Array:
	var matches:=[]
	for kind in Definitions.BUILDING_TYPES:
		if order in Definitions.BUILDING_TYPES[kind].allowed_recipes: matches.append(kind)
	matches.sort()
	return matches

func _init() -> void:
	for kind in Definitions.WELLHEADS:check_pad(kind)
	var gases:=[]
	var crude:=[]
	for id:String in Definitions.RECIPES:
		var r:Dictionary=Definitions.RECIPES[id]
		if r.production.is_empty():continue
		if r.product_family=="crude_oil":crude.append(id)
		if r.product_family in ["methane","ethane"] and "oil_g2" in hosts(id):
			gases.append(id)
			expect(r.production.get("field",false),"Direct field extraction")
			expect(hosts(id)==["oil_g2"],"No water pump or refinery step")
			expect(r.consumes.size()==1 and r.consumes[0].good=="electricity","Electric lift only")
	expect(crude.size()==4 and gases.size()==2,"Four crude orders and two gas orders")
	expect(not Definitions.GOODS.has("wet_natural_gas"),"No intermediate gas good")
	for id in crude:
		expect(hosts(id)==Definitions.WELLHEADS,"Crude on both wellheads only")
	for order:String in gases:
		var w:=WorldState.new()
		w.needs_enabled=false
		w.research.cheat_unlock_all=true
		var worker:=SettlerData.new()
		worker.id=42
		worker.job="Work"
		w.settlers.append(worker)
		w.stock={}
		var well:=BuildingData.new()
		well.kind="oil_g2"
		well.id=1
		var deposit:String=Definitions.RECIPES[order].production.deposit
		var field=Definitions.Catalog.rows("underground_fields").filter(func(f): return f.type==deposit)[0]
		well.tile=DataSchema.vector2i_value(field.center)-Vector2i(7,7)
		w.buildings.append(well)
		worker.workplace_id=well.id
		worker.inside_building=well.id
		expect(w.set_recipe(well,order),"Select "+order)
		var recipe:Dictionary=Definitions.RECIPES[order]
		var helium:bool=recipe.produces.size()==4
		var power:float=recipe.consumes.filter(func(c): return c.good=="electricity")[0].qty
		for supply in [0.,power,0.]:
			w.production_state={"electricity":supply}
			var before:=well.batches
			well.progress=recipe.duration-1
			w._production_tick(well)
			expect(well.batches==before+int(supply>0),"Power gate")
			expect(w.production_state.get("electricity",0.)==0.,"Power consumed")
		for good in ["methane","ethane","wastewater"]:
			expect(w.stock.get(good,0)==1,"One unit from a single powered cycle · "+good)
		expect(Inventory.quantity(w.stock,"air_gas",4)==int(helium),"Helium coproduct")
	print("Wellhead ",checks," checks, ",failures," failures")
	quit(1 if failures else 0)
