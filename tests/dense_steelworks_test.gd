extends SceneTree
## The whole steelworks on 80 by 80 m (docs/steelworks-80.md), as the "steel mill" command lays it: everything touches, two
## furnaces smelt, the chamber blows, and a Rolling Mill in the place of Cooling rolls the ingots while they glow, with every fume taken away.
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
		if b.kind=="rolling_mill": expect(w.set_recipe(b,Cheats.MILL_ORDER),"The mill takes the order for Rebar")
		if b.kind=="rudimentary_ventilation": b.inventory_buffers.engine=1
	expect(zone.size==Vector2i(40,40),"On 80 by 80 m: %s"%zone.size)
	for b in made:
		if b.worker_capacity()<1 or b.kind.begins_with("loose"): continue
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.skills.metallurgy=3; w.settlers.append(s)
		var free:Array=b.work_tiles().filter(func(t): return w.walkable(t)); expect(not free.is_empty(),b.kind+" can be reached"); if free.is_empty(): continue
		s.position=Definitions.tile_center(free[0]); w.assign(s,"Work",b.id); s.path.clear()
	var one:=func(kind:String): return made.filter(func(b): return b.kind==kind)[0]
	for i in 300: w.advance(60.)
	var furnaces:=made.filter(func(b): return b.kind=="furnace"); var chamber=one.call("process_chamber")
	expect(furnaces.all(func(b): return b.batches>=4),"Both furnaces smelt: %s"%[furnaces.map(func(b): return [b.batches,b.status])]); expect(chamber.batches>=5,"The chamber blows: %d, %s"%[chamber.batches,chamber.status])
	var wheel=one.call("casting_mould"); var mill=one.call("rolling_mill")
	expect(w.industry.receiver(w,wheel)==mill,"The casting wheel hands its ingots to the Rolling Mill")
	expect(wheel.batches>=3 and mill.batches>=2 and w.stock.get("rebar",0)>=30 and w.stock.get("waste_metal",0)>=4,"The wheel casts and the mill rolls: %d and %d, %s, stock %s"%[wheel.batches,mill.batches,mill.status,w.stock])
	expect(w.stock.get("steel",0)==0,"No steel goes cold on the way")
	var small=one.call("exhaust_tower"); var large=one.call("exhaust_chimneys")
	for b in furnaces+made.filter(func(b): return b.kind=="heat_source")+[one.call("rudimentary_ventilation")]: expect(int(b.stats.get("exhaust_destination",-1)) in [small.id,large.id],"The fumes of %s go up a chimney"%b.kind)
	expect(int(furnaces[1].stats.exhaust_destination)==small.id and small.stats.exhaust_overflow_per_hour==0. and large.stats.exhaust_overflow_per_hour==0.,"The south furnace has the small one to itself")
	print("DENSE_STEELWORKS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
