extends SceneTree
const Migration=preload("res://scripts/data/goods_migration.gd")
const SAVE="/private/tmp/rebirth-legacy-goods.json"
var failures:=0
func check(ok:bool, message:String) -> void:
	if not ok:
		failures+=1
		push_error(message)

func _init() -> void:
	var old:={
		"version":7, "outer_rivers":true,
		"combat":{"enemies":[{"combat":{"weapon":"weapons"}}]},
		"stock":{"engine_knowledge":1,"plastic":8,"salvaged_plastic":2,"blunt_weapons@2":3,"melee_weapons@2":2,"weapons":1,
			"truck":1,"truck@2":2,"truck@3":3,"truck@4":4,"truck@5":5,"pickup_truck":1,"pickup_truck@2":3,
			"diesel":3,"fuels":7,"diesel@2":2,"iron_parts@2":2,"iron@2":4,"steel_parts":5,
			"parts":6,"moving_parts":2,"concrete_block@2":9,"basic_tools":3,"car_engine":1,"wild_game":5,
			"beeswax":2,"honey":5,"dairy_products@3":4,"frozen_raw_food":8},
		"frontier":{"shop_stock":{"tools":{"steel_parts":3,"steel":7}},"station":{"delivered":{"concrete_block":8}},
			"carts":[{"cargo":{"plastic":2,"salvaged_plastic":4,"fuels":4,"diesel":1}},null]},
		"settlers":[{"id":1,"combat":{"weapon":"blunt_weapons","weapon_grade":2,"equipment_request":{"good":"weapons","grade":1}},
			"remembered_recipes":["blunt_steel"],"good":"fuels","amount":2,"job":"wild_game","suspended_task":{"job":"wild_game"}},
			{"id":2,"good":"car_engine","amount":1}],
		"buildings":[{"inventory_buffers":{"car_engine":1},"current_recipe":"cook_wild_game"},
			{"current_recipe":"steel_parts_g1","progress":45},{"current_recipe":"blunt_from_tools","progress":20}],
		"resources":[{"good":"wild_game"}],
		"ground_goods":[{"good":"car_engine","quantity":1},{"good":"fuels","quantity":10}],
		"caches":[{"contents":[{"good":"parts","qty":10}]}],
		"goods_history":[[0,"fuels:1",10,0],[0,"truck:2",1,0], [0,"frozen_raw_food:1",5,0], null]
	}
	var casting:={"stock":{"pig_iron":9,"iron":2,"iron@2":1},
		"frontier":{"foundry_stock":{"ingot_yard":{"pig_iron":19,"iron":47}},
			"carts":[{"cargo":{"pig_iron":7}}]},
		"ground_goods":[{"good":"pig_iron","quantity":6}],"goods_history":[[0,"pig_iron:1",2,0]]}
	Migration.apply(casting)
	Migration.apply(casting)
	check(casting.stock=={"iron":11.0,"iron@2":1},"Pig Iron joins G1 once without changing forgeable stock")
	check(casting.frontier.foundry_stock.ingot_yard=={"iron":66.0} and casting.frontier.carts[0].cargo=={"iron":7.0},"Keep remaining foundry salvage and cart loads")
	check(casting.ground_goods[0].good=="iron" and casting.ground_goods[0].grade==1 and casting.goods_history[0][1]=="iron:1","Convert Pig Iron piles and history")
	var portable:={"stock":{"water":2,"hot_water":3},"frontier":{"carts":[{"cargo":{"hot_water":2}}]},
		"ground_goods":[{"good":"hot_water","quantity":4}],"settlers":[{"good":"hot_water","amount":1}]}
	Migration.apply(portable)
	Migration.apply(portable)
	check(portable.stock.water==5 and not portable.stock.has("hot_water") and portable.frontier.carts[0].cargo.water==2 and portable.ground_goods[0].good=="water" and portable.settlers[0].good=="water","Portable hot water cools once without loss")
	var converted:=old.duplicate(true)
	Migration.apply(converted)
	var stock:Dictionary=converted.stock
	check(not stock.has("engine_knowledge") and converted.research_extracted.engines_inspected==1,"Retired engine knowledge restores the inspection milestone")
	check(stock.salvaged_plastic==10 and converted.frontier.carts[0].cargo.salvaged_plastic==6,"Combine plastic stocks and loads")
	check(stock["melee_weapons@2"]==5 and stock.melee_weapons==1,"Combine weapons without dropping grades")
	check(stock.truck==13 and stock.pickup_truck==3 and stock["pickup_truck@2"]==3 and not stock.has("truck@2"),"Separate old pickups from lorries")
	check(converted.goods_history[1][1]=="pickup_truck:1","Vehicle production history")
	check(converted.combat.enemies[0].combat.weapon=="melee_weapons" and converted.settlers[0].combat.equipment_request.good=="melee_weapons","Migrate both sides and pending gear")
	check(converted.settlers[0].remembered_recipes==["melee_steel"] and converted.buildings[2].current_recipe=="melee_from_tools" and converted.buildings[2].progress==20,"Retain melee knowledge and work")
	check(stock.diesel==3 and stock["diesel@2"]==9,"Keep stale diesel separate from usable fuel")
	check(stock["iron@2"]==6 and stock.steel==5 and stock.moving_parts==8 and stock.tool==3,"Merge graded goods")
	check(stock.engine==3 and stock["concrete_block@2"]==9,"Keep heavy engines and graded blocks")
	check(stock.cheese==4 and stock.frozen_meat==8 and stock.honey==7 and stock.meat==5,"Convert retired foods")
	check(converted.frontier.shop_stock.tools.steel==10 and converted.frontier.station.delivered.concrete_block==8,"Preserve partial salvage and deliveries")
	check(converted.frontier.carts[0].cargo.get("diesel@2")==4 and converted.frontier.carts[0].cargo.diesel==1,"Cart grades")
	check(converted.settlers[0].carried_grade==2 and converted.settlers[0].suspended_task.job=="meat" and converted.resources[0].good=="meat","Carry and job records")
	check(converted.buildings[0].inventory_buffers.engine==1 and converted.buildings[0].current_recipe=="cook_meat" and converted.buildings[1].progress==0,"Equipment and recipes")
	check(converted.caches[0].contents[0].good=="moving_parts" and converted.goods_history[0][1]=="diesel:2","Caches and history")
	var twice:=converted.duplicate(true)
	Migration.apply(twice)
	check(twice==converted,"No double counting when loaded again")
	# Round-trip through the normal loader with its stock and capacity checks.
	var game:=WorldState.new()
	game.save_to(SAVE)
	var data:Dictionary=JSON.parse_string(FileAccess.get_file_as_string(SAVE))
	data.stock=old.stock
	data.settlers=old.settlers
	data.ground_goods=old.ground_goods
	for pile in data.ground_goods: pile.cell=[5,5]
	var file:=FileAccess.open(SAVE,FileAccess.WRITE)
	file.store_string(JSON.stringify(data))
	file.close()
	var loaded:=WorldState.load_from(SAVE)
	check(loaded.stock.engine==3 and loaded.stock["diesel@2"]==9 and loaded.stock["iron@2"]==6,"Old stock survives load")
	check(loaded.ground_goods.size()==2 and loaded.ground_goods[1].grade==2 and loaded.ground_goods[1].quantity==10,"Ground piles retain IDs and quantity")
	check(loaded.settlers[0].carried_grade==2 and loaded.settlers[0].carried_amount==2,"Diesel cans survive hand load limits")
	loaded.save_to(SAVE)
	var reloaded:=WorldState.load_from(SAVE)
	check(reloaded.settlers[0].combat.weapon=="melee_weapons" and reloaded.settlers[0].combat.weapon_grade==2,"Retain equipped melee grade")
	check(reloaded.stock.truck==13 and reloaded.stock.pickup_truck==3 and reloaded.stock["pickup_truck@2"]==3,"Vehicle grades survive round trip")
	check(reloaded.stock.engine==3 and reloaded.stock["diesel@2"]==9,"Save and reload are stable")
	print("GOODS_MIGRATION_TEST: ",failures," failures")
	quit(1 if failures else 0)
