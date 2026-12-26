extends SceneTree
## The whole steelworks on 80 by 80 m (docs/steelworks-80.md), as the "steel mill" command lays it: everything touches, two
## furnaces smelt, the chamber blows, and steel comes out of Cooling, with every fume taken away.
const Cheats:=preload("res://scripts/cheats.gd")
const AT:=Vector2i(59,107)
var checks:=0; var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	create_timer(90).timeout.connect(func(): push_error("Out of time"); quit(1))
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.stock.hematite=2000.; w.stock.coal=2000.; var made:=[]; var zone:=Rect2i(AT,Vector2i.ONE)
	for part in Cheats.MILL:
		var b=w.place_building(part[0],AT+part[1],Cheats.mill_turn(part),true); expect(b!=null,"%s: %s"%[part[0],w.placement_error(part[0],AT+part[1],Cheats.mill_turn(part),-1,true)])
		if b==null: continue
		made.append(b); zone=zone.merge(Rect2i(b.tile,b.footprint()))
		if b.kind=="furnace": w.set_recipe(b,"preheat_hematite")
		if w.Industry.Coolant.vessel(b.kind): w.Industry.Coolant.fill(b,INF)
		if b.kind=="rudimentary_ventilation": b.inventory_buffers.engine=1
	expect(zone.size==Vector2i(40,40),"On 80 by 80 m: %s"%zone.size)
	for b in made:
		if b.worker_capacity()<1 or b.kind.begins_with("loose") or b.kind in ["coolant_tank_g1","liquid_storage_g1"]: continue
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.skills.metallurgy=3; w.settlers.append(s)
		var free:Array=b.work_tiles().filter(func(t): return w.walkable(t)); expect(not free.is_empty(),b.kind+" can be reached"); if free.is_empty(): continue
		s.position=Definitions.tile_center(free[0]); w.assign(s,"Work",b.id); s.path.clear()
	var one:=func(kind:String): return made.filter(func(b): return b.kind==kind)[0]
	for i in 300: w.advance(60.)
	var furnaces:=made.filter(func(b): return b.kind=="furnace"); var chamber=one.call("process_chamber")
	expect(furnaces.all(func(b): return b.batches>=4),"Both furnaces smelt: %s"%[furnaces.map(func(b): return [b.batches,b.status])]); expect(chamber.batches>=5,"The chamber blows: %d, %s"%[chamber.batches,chamber.status])
	expect(one.call("casting_mould").batches>=4 and one.call("cooling").batches>=3,"The wheel casts and Cooling cools: %s"%one.call("cooling").status)
	expect(w.industry.connected(w,one.call("coolant_tank_g1"),"liquid_in")==one.call("liquid_storage_g1"),"The Liquid Storage fills the Coolant Tank")
	var small=one.call("exhaust_tower"); var large=one.call("exhaust_chimneys")
	for b in furnaces+made.filter(func(b): return b.kind=="heat_source")+[one.call("rudimentary_ventilation")]: expect(int(b.stats.get("exhaust_destination",-1)) in [small.id,large.id],"The fumes of %s go up a chimney"%b.kind)
	expect(int(furnaces[1].stats.exhaust_destination)==small.id and small.stats.exhaust_overflow_per_hour==0. and large.stats.exhaust_overflow_per_hour==0.,"The south furnace has the small one to itself")
	print("DENSE_STEELWORKS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
