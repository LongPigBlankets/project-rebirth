extends SceneTree
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	for recipe_id in ["kiln","melt_glass","smelt_scrap","make_charcoal"]:
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
		var b:=w.place_building("kiln",Vector2i(10,10),0,true)
		expect(b!=null,"Completed kiln fixture")
		if b==null: quit(1); return
		var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; s.health=6
		s.position=Definitions.tile_center(b.work_tiles()[0]); w.settlers.append(s)
		expect(w.assign(s,"Work",b.id),"Worker can be assigned")
		s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
		expect(w.set_recipe(b,recipe_id),"Recipe selectable: "+recipe_id)
		var recipe:=Definitions.recipe_for("kiln",recipe_id)
		for key in w.stock.keys(): w.stock[key]=0
		for input in recipe.consumes: w.stock[input.good]=input.qty
		for i in range(480): w._production_tick(b)
		for input in recipe.consumes:
			expect(is_zero_approx(w.stock[input.good]),"Input consumed: "+input.good)
		for output in recipe.produces:
			expect(is_equal_approx(w.stock.get(output.good,0),output.qty),"Output produced: "+output.good)
	print("KILN_RECIPE_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
