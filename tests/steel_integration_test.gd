extends SceneTree
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var n:Dictionary={}
	var offsets={"process_chamber":Vector2i.ZERO,"heat_source":Vector2i(-3,1),"carbon_feeder":Vector2i(1,-3),"rudimentary_ventilation":Vector2i(5,1),"casting_mould":Vector2i(1,5),"cooling":Vector2i(1,8)}
	for kind in offsets:
		n[kind]=w.place_building(kind,Vector2i(26,46)+offsets[kind],0,true)
		expect(n[kind]!=null,"Completed fixture "+kind)
		if n[kind]==null: quit(1); return
	w.industry.rebuild(w)
	for id in ["heat","carbon","air","molten"]: expect(w.industry.connected(w,n.process_chamber,id)!=null,"Connected chamber "+id)
	expect(w.industry.connected(w,n.casting_mould,"casting")!=null,"Mould connects Cooling")
	expect(w.walkable(Modules.outlet(n.cooling,"steel")),"Steel output tile remains accessible")
	for b in n.values():
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Assign worker "+b.kind)
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		expect(Modules.workers(w,b).size()==1,"One present worker "+b.kind)
	w.stock["iron@2"]=20; w.stock.coal=20; w.stock.charcoal=20
	w.stock.water=20
	w.set_recipe(n.carbon_feeder,"carbon_charcoal")
	# Two eight-hour Heat batches, eight-hour smelt, then two one-hour finish stages.
	for i in range(2000): w.industry.tick(w)
	expect(n.heat_source.batches>0,"Coal generates Heat")
	expect(n.carbon_feeder.batches>0,"Charcoal generates Carbon")
	expect(n.process_chamber.batches>0,"Chamber produces with one worker")
	expect(n.casting_mould.batches>0,"Mould casts steel")
	expect(n.cooling.batches>0,"Cooling finishes steel")
	var output:=false
	for pile in w.ground_goods:
		if pile.good=="steel" and pile.quantity>0: output=true
	expect(output,"Finished steel exists as haulable output")
	print("STEEL_INTEGRATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
