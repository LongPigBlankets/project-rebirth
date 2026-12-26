extends SceneTree
const Row=preload("res://scripts/recipe_row.gd")
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func building(kind: String,id: int,tile: Vector2i=Vector2i.ZERO) -> BuildingData:
	var b:=BuildingData.new(); b.kind=kind; b.id=id; b.tile=tile
	return b
func _init() -> void:
	var w:=WorldState.new(); w.research.cheat_unlock_all=true
	var b:=building("workshop",1)
	var recipe: Dictionary=Definitions.RECIPES.make_bottles
	w.stock.glass=2
	var model:=Row.availability(w,b,recipe)
	expect(not model.ready and model.inputs[0].have==2 and model.inputs[0].need==3,"Partial input quantity 2/3")
	w.stock.glass=3
	expect(Row.availability(w,b,recipe).ready,"Exact required quantity is ready")
	var steel: Dictionary=Definitions.RECIPES.steel_g1
	var chamber:=building("process_chamber",2,Vector2i(40,40))
	w.stock.iron=100; w.stock["iron@2"]=0; w.stock.charcoal=1; w.stock.coal=2
	expect(not Row.availability(w,chamber,Definitions.RECIPES.steel_g2).ready,"Iron G1 cannot satisfy Iron G2")
	expect(not Row.availability(w,chamber,steel).ready,"Steel G1 waits for molten iron")
	for item in Row.availability(w,chamber,steel).inputs+Row.availability(w,chamber,Definitions.RECIPES.steel_g2).inputs:
		var location: String="Storage" if item.entry.good=="iron" else "Connected module buffer"
		expect(item.source==location,"Steel input location for "+item.entry.good)
	chamber.stats.industrial_batch={"recipe":"steel_g1","inputs":{"molten_hematite":12,"carbon":2}}
	w.stock.charcoal=0; w.stock.coal=0
	model=Row.availability(w,chamber,steel)
	expect(model.ready and model.source=="Reserved for this batch","Reserved batch stays green after storage withdrawal")
	chamber.stats.clear()
	var mould:=building("casting_mould",3,Vector2i(30,60)); mould.quarter_turns=1
	w.buildings.append(chamber); w.buildings.append(mould)
	w.stock.molten_steel=100
	expect(not Row.availability(w,mould,Definitions.RECIPES.cast_steel_g1).ready,"Casting ignores global stock")
	chamber.inventory_buffers.molten_steel=6
	expect(Row.availability(w,mould,Definitions.RECIPES.cast_steel_g1).ready,"Casting reads connected chamber")
	chamber.enabled=false
	expect(not Row.availability(w,mould,Definitions.RECIPES.cast_steel_g1).ready,"Unavailable upstream is not ready")
	chamber.enabled=true
	mould.tile+=Vector2i.DOWN # Along the shared edge its port would only slide.
	expect(not Row.availability(w,mould,Definitions.RECIPES.cast_steel_g1).ready,"Disconnected upstream is not ready")
	var furnace:=building("furnace",4)
	w.stock.molten_hematite=100
	expect(not Row.availability(w,furnace,Definitions.RECIPES.cast_hematite).ready,"Furnace ignores remote molten hematite")
	furnace.inventory_buffers.molten_hematite=3
	expect(not Row.availability(w,furnace,Definitions.RECIPES.cast_hematite).ready,"A cold furnace is not ready")
	furnace.inventory_buffers.heat=1
	expect(not Row.availability(w,furnace,Definitions.RECIPES.cast_hematite).ready,"Low heat is not enough")
	furnace.inventory_buffers["heat@2"]=1
	expect(Row.availability(w,furnace,Definitions.RECIPES.cast_hematite).ready,"Furnace uses its local buffer")
	var pump:=building("pump",5,Vector2i(10,10))
	expect(not Row.availability(w,pump,Definitions.RECIPES.pump).ready,"Dry intake is unavailable")
	w.water_tiles[Vector2i(8,10)]=true
	expect(Row.availability(w,pump,Definitions.RECIPES.pump).ready,"Freshwater intake is ready")
	var custom:=DataSchema.normalize("recipe",{"id":"test","consumes":[{"good":"wood","qty":5}],"produces":[{"good":"charcoal","qty":1}]})
	w.stock.wood=3
	model=Row.availability(w,b,custom)
	expect(model.inputs[0].have==3 and model.inputs[0].need==5,"Requested 3/5 hover data")
	custom.consumes.append(custom.consumes[0].duplicate()); w.stock.wood=5
	expect(not Row.availability(w,b,custom).ready,"Overlapping requirements cannot double-count the same stock")
	expect(Row.amount(2)=="2" and Row.amount(0.5)=="0.5","Integer and fractional quantity labels")
	var row:=Row.new(); root.add_child(row)
	for kind in Definitions.BUILDING_TYPES:
		b=building(kind,10)
		for id in Definitions.BUILDING_TYPES[kind].allowed_recipes:
			b.current_recipe=id; row.refresh(w,b)
			expect(row.visible and row.recipe_id==id,"Equation for "+kind+" / "+id)
	row.refresh(w,null); expect(not row.visible,"Missing building hides safely")
	row.queue_free()
	print("RECIPE_ROW_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
