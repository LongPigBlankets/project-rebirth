extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	w.water_tiles[Vector2i(8,10)]=true
	var b:=w.place_building("pump",Vector2i(10,10),0,true)
	expect(b!=null,"Completed pump near water")
	if b==null: quit(1); return
	expect(w.placement_error("pump",Vector2i(30,30),0,-1,true).is_empty(),"Remote pump retains groundwater placement")
	var remote:=BuildingData.new(); remote.kind="pump"; remote.tile=Vector2i(30,30)
	expect(preload("res://scripts/water/water_supply.gd").source(w,remote,.004).get("kind","")=="groundwater","Remote pump uses existing finite groundwater source")
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.health=6
	s.position=Definitions.tile_center(b.work_tiles()[0]); w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Pump worker assigned")
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	w.stock.water=0
	for i in range(479): w._production_tick(b)
	expect(w.ground_goods.is_empty() and b.batches==0,"No output before full eight-hour cycle")
	w._production_tick(b)
	expect(b.batches==1 and w.ground_goods.size()==1,"One physical output pile after cycle")
	if w.ground_goods.size()==1:
		var pile=w.ground_goods[0]
		expect(pile.good=="water" and pile.quantity==4 and pile.cell==b.entrance_tile(),"Four water at pump entrance")
	expect(w.stock.water==0,"Water must still be carried into storage")
	expect(b.inventory_buffers.is_empty(),"Decorative trough adds no usable inventory")
	print("PUMP_PRODUCTION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
