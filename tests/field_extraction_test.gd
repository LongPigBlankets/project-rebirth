extends SceneTree
const Anywhere=preload("res://tests/any_map.gd")
const Fields=preload("res://scripts/underground_fields.gd")
const Row=preload("res://scripts/recipe_row.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
var failures:=0
var checks:=0

func check(ok:bool,message:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(message)

func worker(w,b) -> void:
	var person:=SettlerData.new()
	person.job="Work"
	person.workplace_id=b.id
	person.inside_building=b.id
	person.id=w.next_id
	w.next_id+=1
	w.settlers.append(person)

func machine(w,kind:String,r:Dictionary,at:Vector2i) -> BuildingData:
	var b:=BuildingData.new()
	b.kind=kind
	b.id=w.next_id
	w.next_id+=1
	b.tile=at-b.footprint()/2
	w.buildings.append(b)
	worker(w,b)
	check(w.set_recipe(b,r.id),"Select "+r.name)
	b.progress=r.duration-1
	return b

func check_order(entry:Dictionary,kind:String) -> void:
	var r:Dictionary=Definitions.RECIPES[entry.id]
	var w:=WorldState.new(false)
	w.research.cheat_unlock_all=true
	var catalog:=Fields.Catalog.rows("underground_fields")
	var field:Dictionary=catalog.filter(func(f): return f.type==r.production.deposit)[0]
	var center:=DataSchema.vector2i_value(field.center)
	var b:=machine(w,kind,r,Vector2i(40,40))
	var power:float=r.consumes[0].qty
	w.production_state.electricity=power
	for t in r.consumes:
		if t.good!="electricity": Inventory.add(b.inventory_buffers if t.good=="heat" else w.production_state,t.good,2*t.qty,t.min_grade)
	for place in catalog:
		if place.type==field.type: continue
		b.tile=DataSchema.vector2i_value(place.center)-b.footprint()/2
		w._production_tick(b)
		check(b.batches==0 and b.progress==r.duration-1 and w.production_state.electricity==power and not Row.availability(w,b,r).ready,"Wrong type "+kind+" "+r.name)
	b.tile=Vector2i(40,40)
	w._production_tick(b)
	check(b.batches==0 and w.production_state.electricity==power,"No field "+kind)
	b.tile=center-b.footprint()/2
	for turn in 4:
		b.quarter_turns=turn
		check(Fields.at_site(b)==field and Row.availability(w,b,r).ready,"Rotated "+kind+" "+r.name)
	w.production_state.electricity=0
	w._production_tick(b)
	check(Fields.left(w,field)==int(field.batches) and b.batches==0,"No electricity "+r.name)
	w.production_state.electricity=2*power
	b.progress=0
	w._production_tick(b)
	check(b.progress>0 and Fields.left(w,field)==int(field.batches),"Only completed batches spend reserves")
	b.progress=r.duration-1
	w._production_tick(b)
	check(b.batches==1 and Fields.left(w,field)==int(field.batches)-1 and w.production_state.electricity==power,"One draw "+r.name)
	for t in r.produces: check(Inventory.quantity(w.stock,t.good,t.grade)==t.qty,"Output "+t.good)
	w.production_state["draw/"+field.id]=int(field.batches)
	b.progress=r.duration-1
	w._production_tick(b)
	check(b.status.begins_with("Depleted") and w.production_state.electricity==power and b.batches==1 and not Row.availability(w,b,r).ready,"Depletion "+r.name)
	for other in catalog:
		if other.type==field.type and other!=field:
			b.tile=DataSchema.vector2i_value(other.center)-b.footprint()/2
			w._production_tick(b)
			check(b.batches==2 and Fields.left(w,other)==int(other.batches)-1,"Independent reserves "+r.name)
			break

func check_intakes() -> void:
	var sea_order:Dictionary={}
	for r in Fields.Catalog.document("production").recipes:
		if r.production.get("coastal",false): sea_order=Definitions.RECIPES[r.id]
	check(not sea_order.is_empty(),"Coastal recipe installed")
	if sea_order.is_empty():return
	for kind in Fields.PUMPS:
		var w:=WorldState.new()
		w.create_map(123)
		w.research.cheat_unlock_all=true
		var b:=machine(w,kind,sea_order,w.depot)
		var coast:=Vector2i.MAX
		for x in range(Anywhere.Land.REGION.position.x+150,Anywhere.Land.REGION.end.x-150,31):
			for back in range(1,20):
				var tile:=Vector2i(x,ceili(Anywhere.Land.shore(x*2.0+1.0)/2.0)+back)
				b.tile=tile
				if coast==Vector2i.MAX and Fields.near_sea(b) and w.placement_error(kind,tile,0,b.id,true).is_empty(): coast=tile
			if coast!=Vector2i.MAX: break
		var hills:=Vector2i.MAX
		for field in Fields.Catalog.rows("underground_fields"):
			var tile:=DataSchema.vector2i_value(field.center)-b.footprint()/2
			b.tile=tile
			if field.type=="brine" and not Fields.near_sea(b) and not Fields.fresh_water(w,b) and w.placement_error(kind,tile,0,b.id,true).is_empty(): hills=tile; break
		var bank:=Vector2i.MAX
		for tile in w.river_banks:
			b.tile=tile
			if Fields.fresh_water(w,b): bank=tile; break
		check(coast!=Vector2i.MAX and hills!=Vector2i.MAX and bank!=Vector2i.MAX,"A shore, a brine field away from water and a riverbank for "+kind)
		if coast==Vector2i.MAX or hills==Vector2i.MAX or bank==Vector2i.MAX: return
		for tile in [coast,hills]:
			var error:=w.placement_error(kind,tile,0,b.id,true)
			check(error.is_empty(),"Build intake "+kind+" "+error)
		b.inventory_buffers.heat=1.
		w.production_state.electricity=sea_order.consumes[0].qty
		for tile in [bank,w.depot,hills,coast+Vector2i(0,20)]:
			b.tile=tile
			w._production_tick(b)
			check(not Row.availability(w,b,sea_order).ready and b.batches==0 and b.inventory_buffers.heat==1 and w.production_state.electricity==sea_order.consumes[0].qty,"Reject non-sea intake "+kind)
		b.tile=hills
		check(Definitions.RECIPES[Fields.default_order(b)].production.get("deposit")=="brine","Mountain brine default")
		b.tile=coast
		check(Fields.default_order(b)==sea_order.id and Row.availability(w,b,sea_order).ready,"Coastal default")
		w._production_tick(b)
		check(b.batches==1 and Inventory.quantity(w.stock,"brine",1)==1 and b.inventory_buffers.heat==0 and w.production_state.electricity==0,"Concentrate seawater "+kind)
		if kind=="pump":
			check(w.set_recipe(b,"pump"),"Select fresh water")
			for tile in [hills,coast]:
				b.tile=tile
				w._production_tick(b)
				check(not Row.availability(w,b,Definitions.RECIPES.pump).ready and b.status.contains("fresh water"),"No freshwater bypass")
			b.tile=bank
			check(Fields.fresh_water(w,b),"River pumping still available")

func map_check() -> void:
	var w:=WorldState.new()
	w.create_map(123)
	w.research.cheat_unlock_all=true
	var seen:={}
	var ready:={}
	var cleared:={}
	for field in Fields.Catalog.rows("underground_fields"):
		check(not seen.has(field.id) and int(field.batches)>0,"Unique finite field "+field.id)
		seen[field.id]=true
		var center:=DataSchema.vector2i_value(field.center)
		var kinds:Array=Fields.PUMPS if field.type=="brine" else Definitions.WELLHEADS
		for kind in kinds:
			if not Fields.accepts(kind,field.type): continue
			var pos:Vector2i=center-Definitions.BUILDINGS[kind].size/2
			var error:=w.placement_error(kind,pos,0,-1,true)
			check(error.is_empty() or error.begins_with("Clear resources") or error.contains("Flatten it first"),"Buildable "+field.id+" "+kind+" "+error)
			if error.is_empty(): ready[field.type]=true
			elif error.begins_with("Clear resources"): cleared[field.id]=true
	for type in Fields.NAMES: check(ready.has(type),"At least one open location for "+type)
	for resource in w.resources: resource.quantity=0
	for field in Fields.Catalog.rows("underground_fields"):
		if not cleared.has(field.id): continue
		var pos:=DataSchema.vector2i_value(field.center)-Vector2i(7,7)
		check(w.placement_error("oil_g2",pos,0,-1,true).is_empty(),"Clearable "+field.id)
	var session:=SimulationSession.new(w)
	session.publish()
	for kind in ["oil_g1","oil_g2","pump"]:
		var parent:=Node3D.new()
		preload("res://scripts/field_survey_view.gd").draw(session.snapshot,parent,kind)
		for field in Fields.Catalog.rows("underground_fields"):
			check(parent.has_node(field.id)==Fields.accepts(kind,field.type),"Matching survey "+kind+" "+field.id)
		parent.free()

func shared_reserve() -> void:
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	w.needs_enabled=false
	var field:Dictionary=Fields.Catalog.rows("underground_fields")[0]
	var tile:=DataSchema.vector2i_value(field.center)-Vector2i(7,7)
	var first:=w.place_building("oil_g1",tile+Vector2i(-8,0),0,true)
	var second:=w.place_building("oil_g2",tile+Vector2i(8,0),0,true)
	check(first!=null and second!=null,"Two non-overlapping wells")
	if first==null or second==null:return
	for b in [first,second]:
		var r:Dictionary=Definitions.RECIPES[b.current_recipe]
		check(r.production.get("deposit")==field.type,"Default to local grade")
		worker(w,b)
		b.progress=r.duration-1
	w.production_state["draw/"+field.id]=int(field.batches)-1
	var draw:float=Definitions.RECIPES[first.current_recipe].consumes[0].qty
	w.production_state.electricity=2*draw
	w.advance(Definitions.TICK)
	check(first.batches+second.batches==1 and Fields.left(w,field)==0 and is_equal_approx(w.production_state.electricity,draw),"Last batch shared "+first.status+" "+second.status)
	var file:="user://field_extraction_test.json"
	check(w.save_to(file)==OK,"Save field depletion")
	var loaded:=WorldState.load_from(file)
	check(Fields.left(loaded,field)==0,"Exhaustion persists after reload")
	var replacement:=BuildingData.new()
	replacement.kind="oil_g2"
	replacement.tile=tile
	check(Fields.reason(loaded,replacement,field.type).begins_with("Depleted"),"Replacement well cannot refill field")

func _init() -> void:
	var count:=0
	for r in Fields.Catalog.document("production").recipes:
		if not r.production.has("deposit"):continue
		count+=1
		for kind in r.hosts:check_order(r,kind)
	check(count==7,"All four crude grades, two gas orders and natural brine")
	check_intakes()
	map_check()
	shared_reserve()
	print("FIELD_EXTRACTION_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
