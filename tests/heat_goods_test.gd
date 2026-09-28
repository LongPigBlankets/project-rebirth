extends SceneTree
const Heat = preload("res://scripts/heat_contract.gd")
const Inventory = preload("res://scripts/graded_inventory.gd")
const Modules = preload("res://scripts/industrial_modules.gd")
const Icons = preload("res://scripts/good_icons.gd")
var checks := 0
var failures := 0
func expect(ok: bool, label: String) -> void:
	checks += 1
	if not ok: failures += 1; push_error(label)
func _init() -> void:
	expect(not Definitions.GOODS.has("heat"),"Generic heat is replaced, not a fifth heat type")
	for good in Heat.GOODS:
		expect(Definitions.GOODS.has(good) and Definitions.building_only(good),good+" is a local utility")
		for method in ["pipe","conveyor","chute","settler","cart","underground_pipe"]:
			expect(not Definitions.can_transport(good,method),good+" blocks "+method)
		for method in Heat.METHODS: expect(Definitions.can_transport(good,method),good+" permits "+method)
		expect(Icons.icon(good)!=null,good+" has an icon")
	expect(not Definitions.TRANSPORT_CLASSES.heat.infrastructure.heat_pipe.buildable,"Heat pipe infrastructure is not buildable")
	expect(not Definitions.BUILDING_TYPES.has("heat_pipe"),"No player-buildable heat pipe module")
	for pair in [[99.99,"low_heat"],[100,"medium_heat"],[799.99,"medium_heat"],[800,"high_heat"],[1800,"high_heat"],[1800.01,"ultra_high_heat"]]:
		expect(Heat.at_temperature(pair[0])==pair[1],"Temperature boundary "+str(pair[0]))
	expect(Heat.at_temperature(INF)=="" and Heat.at_temperature(NAN)=="","Reject invalid temperature")
	var demand: Array=[{"good":"high_heat","qty":2}]
	expect(not Inventory.plan({"low_heat":200,"medium_heat":200,"ultra_high_heat":200},demand).ok,"Wrong heat type cannot substitute at any quantity")
	expect(not Inventory.plan({"high_heat":1},demand).ok and Inventory.plan({"high_heat":2},demand).ok,"Per-process heat quantity is enforced")
	expect(not Heat.recipe_errors(demand+[{"good":"low_heat","qty":1}]).is_empty(),"Reject multiple heat types")
	expect(not Heat.recipe_errors(demand+demand).is_empty(),"Reject duplicate heat inputs")
	expect(not Heat.recipe_errors([{"good":"high_heat","qty":0}]).is_empty(),"Reject zero heat demand")
	expect(not Heat.recipe_errors([{"good":"high_heat","qty":2,"optional":true}]).is_empty(),"Cannot omit required heat")
	for recipe in Definitions.RECIPES.values(): expect(Heat.recipe_errors(recipe.consumes).is_empty(),"Recipe heat contract: "+recipe.id)
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var chamber:=w.place_building("process_chamber",Vector2i(40,30),0,true)
	var source:=w.place_building("heat_source",Vector2i(37,31),0,true)
	expect(chamber!=null and source!=null,"Adjacent heat fixture")
	if chamber==null or source==null: quit(1); return
	w.stock.high_heat=999
	expect(Inventory.quantity(Modules.input_pool(w,chamber),"high_heat")==0,"Remote heat stock cannot power a chamber")
	for good in Heat.GOODS: source.inventory_buffers[good]=3
	for good in Heat.GOODS: expect(Inventory.quantity(Modules.input_pool(w,chamber),good)==3,"Dedicated outlet carries "+good)
	source.tile.x-=1
	for good in Heat.GOODS: expect(Inventory.quantity(Modules.input_pool(w,chamber),good)==0,"Disconnected source cannot transfer "+good)
	for good in Heat.GOODS: w.drop_goods(good,5,Vector2i(60,50),true)
	expect(w.ground_goods.is_empty(),"Even cheat-tagged heat cannot become physical piles")
	var migrated:=BuildingData.from_dict({"building_type":"process_chamber","inventory_buffers":{"heat":2,"high_heat":1,"heat@2":4},"stats":{"industrial_batch":{"inputs":{"heat":2},"routes":{"heat":42},"heat":42,"carbon":43}}})
	expect(migrated.inventory_buffers.high_heat==3 and migrated.inventory_buffers["high_heat@2"]==4,"Migration preserves amounts and inventory grades")
	expect(migrated.stats.industrial_batch.inputs.high_heat==2 and migrated.stats.industrial_batch.routes.high_heat==42,"Migration preserves reserved batch goods and ownership")
	expect(migrated.stats.industrial_batch.heat==42,"Heat source building ID is not mistaken for a good")
	var twice:=BuildingData.from_dict(migrated.to_dict())
	expect(twice.inventory_buffers==migrated.inventory_buffers,"Migration is idempotent")
	w.elapsed=100
	w.GoodsAccounting.restore(w,[[50,"heat:1",2,1]])
	expect(w.goods_totals.get("high_heat:1")==[2.0,1.0],"Legacy heat accounting is preserved")
	print("HEAT_GOODS_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
