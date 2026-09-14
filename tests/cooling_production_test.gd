extends SceneTree
const I=preload("res://scripts/graded_inventory.gd")
const Row=preload("res://scripts/recipe_row.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func fixture() -> Dictionary:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var source=w.place_building("casting_mould",Vector2i(40,30),0,true)
	var b=w.place_building("cooling",Vector2i(40,33),0,true)
	w.industry.rebuild(w)
	var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s)
	s.position=Definitions.tile_center(Vector2i(65,55)); w.assign(s,"Work",b.id)
	s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	w.stock={}
	return {"world":w,"source":source,"building":b,"worker":s}
func _init() -> void:
	for grade in [1,2]:
		var f:=fixture(); var w:WorldState=f.world; var b:BuildingData=f.building
		var token:=I.key("hot_cast_steel",grade); var recipe:Dictionary=Definitions.RECIPES["cool_steel_g"+str(grade)]
		f.source.inventory_buffers={token:4,"water":99}
		var row:=Row.availability(w,b,recipe)
		expect(not row.ready and row.inputs.size()==2,"Water is a real recipe input")
		expect(row.inputs[1].have==0 and row.inputs[1].source=="Storage","Ignore upstream water; UI identifies Storage")
		w.industry.finish_stage(w,b)
		expect(b.status.contains("Needs Water") and b.progress==0 and I.quantity(f.source.inventory_buffers,"hot_cast_steel")==4,"Missing Water doesn't steal steel or advance")
		w.stock={"water@2":2}
		expect(Row.availability(w,b,recipe).ready,"Any acceptable water grade makes UI ready")
		w.industry.finish_stage(w,b)
		expect(b.progress>0 and b.current_recipe==recipe.id,"Incoming steel selects correct grade")
		expect(I.quantity(w.stock,"water")==0 and I.quantity(b.inventory_buffers,"water")==2,"Water reserved exactly once")
		expect(I.quantity(f.source.inventory_buffers,"hot_cast_steel")==2,"Reserve only one steel batch")
		expect(Row.availability(w,b,recipe).ready,"Reserved Water remains green after Storage empties")
		var prior:=b.progress
		f.worker.job="Idle"; w.industry.finish_stage(w,b)
		expect(b.progress==prior and b.status.contains("worker"),"No worker freezes batch")
		f.worker.job="Work"
		# JSON roundtrip resumes reservation without charging water again.
		var loaded:=BuildingData.from_dict(JSON.parse_string(JSON.stringify(b.to_dict())))
		loaded.progress=recipe.duration-1
		w.buildings[w.buildings.find(b)]=loaded; b=loaded; w.industry.rebuild(w)
		w.industry.finish_stage(w,b)
		expect(b.batches==1 and I.quantity(w.stock,"water")==0,"Saved reservation completes with empty Storage")
		expect(I.quantity(b.inventory_buffers,"water")==0 and I.quantity(b.inventory_buffers,"hot_cast_steel")==0,"Reserved materials consumed")
		var quantity:=0
		for pile in w.ground_goods:
			if pile.good=="steel" and pile.grade==grade: quantity+=pile.quantity
		expect(quantity==2,"Exactly two grade-preserving Steel output, only after cooling")
		w.industry.finish_stage(w,b)
		expect(b.batches==1 and b.status.contains("Needs Water"),"Next batch needs new Water")
	# Legacy in-progress batch: hold progress until Water delivered, never consume
	# a second batch of hot steel or grant free water after loading an old save.
	var f:=fixture(); var w:WorldState=f.world; var b:BuildingData=f.building
	b.current_recipe="cool_steel_g1"; b.progress=1800
	b.stats.industrial_batch={"recipe":"cool_steel_g1","inputs":{"hot_cast_steel":2}}
	b.inventory_buffers={"hot_cast_steel":2}
	w.industry.finish_stage(w,b)
	expect(b.progress==1800 and b.status.contains("Needs Water"),"Legacy batch waits without losing progress")
	w.stock.water=2; w.industry.finish_stage(w,b)
	expect(b.progress>1800 and I.quantity(w.stock,"water")==0,"Legacy batch acquires water and resumes")
	w.industry.finish_stage(w,b)
	expect(I.quantity(b.inventory_buffers,"water")==2,"Legacy reservation not repeated")
	var solo:=b.progress; b.progress=0
	w.industry.finish_stage(w,b); solo=b.progress
	var helper:=SettlerData.new(); helper.id=w.next_id; w.next_id+=1; w.settlers.append(helper)
	helper.position=Definitions.tile_center(Vector2i(65,55)); w.assign(helper,"Work",b.id)
	helper.path.clear(); helper.position=Definitions.tile_center(helper.work_tile)
	b.progress=0; w.industry.finish_stage(w,b)
	expect(is_equal_approx(b.progress,solo*1.25),"Second cooling worker adds 25 percent throughput")
	expect(I.quantity(b.inventory_buffers,"water")==2,"Extra worker does not charge more water per batch")
	print("COOLING_PRODUCTION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
