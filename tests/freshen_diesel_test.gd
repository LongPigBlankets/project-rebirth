extends SceneTree
## Stale diesel can be freshened from Tech Level 2, in a Settling Tank with clay filters.
const ORDER := "order_diesel_2_80027911464e"
var checks:=0
var failures:=0

func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func batch(kind:String,stock:Dictionary) -> Array:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var b:=w.place_building(kind,Vector2i(69,110),0,true)
	expect(b!=null,"Place "+kind)
	if b==null: return []
	var s:=SettlerData.new()
	s.id=w.next_id
	w.next_id+=1
	w.settlers.append(s)
	expect(w.set_recipe(b,ORDER),"Choose the order at "+kind)
	s.job="Work"
	s.workplace_id=b.id
	s.inside_building=b.id
	s.position=Definitions.tile_center(b.work_tiles()[0])
	w.stock=stock.duplicate()
	b.progress=0
	w._production_tick(b)
	return [w,b]

func _init() -> void:
	var recipe:Dictionary=Definitions.RECIPES[ORDER]
	for kind in ["settling_tank_g1","settling_tank_g2"]:
		var type:Dictionary=Definitions.BUILDING_TYPES[kind]
		expect(ORDER in type.allowed_recipes,"Offered at "+kind)
		expect(ORDER not in type.half_speed,"Full speed at "+kind)
	expect(int(Definitions.BUILDING_TYPES.settling_tank_g1.tech_level)==2,"Available at Tech Level 2")
	expect("order_filter_media_1_d1da727375aa" in Definitions.BUILDING_TYPES.workshop.allowed_recipes,"The first Workshop makes the clay filters")
	var qty_in:=0.0
	var qty_out:=0.0
	for line in recipe.consumes:
		if line.good=="diesel": qty_in+=line.qty
	for line in recipe.produces: qty_out+=line.qty
	expect(qty_in==qty_out,"No oil from nothing")
	# A full batch.
	var run:=batch("settling_tank_g1",{"diesel":25,"filter_media":3})
	if not run.is_empty():
		var w:WorldState=run[0]
		var b:BuildingData=run[1]
		b.progress=recipe.duration-1
		for i in 4: w._production_tick(b)
		expect(w.stock.get("diesel@2",0)==16,"16 fresh diesel, got %s · %s"%[w.stock.get("diesel@2",0),b.status])
		expect(w.stock.get("oil_waste",0)==4,"4 oil waste")
		expect(w.stock.get("diesel",0)==5 and w.stock.get("filter_media",0)==1,"20 stale and 2 filters used, left %s"%w.stock)
	# Fresh fuel is never fed back in.
	run=batch("settling_tank_g1",{"diesel@2":50,"filter_media":3})
	if not run.is_empty():
		expect(run[0].stock.get("diesel@2",0)==50 and run[1].batches==0,"Good diesel stays in stock")
	print("FRESHEN_DIESEL_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)
