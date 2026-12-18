extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("improvised_kitchen",Vector2i(10,10),0,true)
	expect(b!=null,"Completed oven fixture")
	if b==null: quit(1); return
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.health=6
	s.position=Definitions.tile_center(b.work_tiles()[0]); w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Cook can be assigned")
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	for pair in [["mushrooms","cooked_mushrooms"],["wild_game","cooked_meat"],["fish","cooked_fish"]]:
		w.stock[pair[0]]=3; w.stock.wood=1
		expect(w.set_recipe(b,"cook_"+pair[0]),"Recipe selectable")
		for i in range(480): w._production_tick(b)
		expect(w.stock[pair[0]]==0 and w.stock.wood==0 and w.stock[pair[1]]==3,"Eight-hour recipe preserves 3 food + 1 wood conversion")
	print("OVEN_COOKING_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
