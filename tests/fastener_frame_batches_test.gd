extends SceneTree
## The owner's workshop batches of 26 December 2026: what goes in and what comes out, run at a machine.
const Inventory:=preload("res://scripts/graded_inventory.gd")
## order, machine, stock before, what it makes, what is left
const RUNS:=[
	["order_fastener_1_7e748f6760d6","press_g1",{"iron":3},"fastener",15,{"iron":1}],
	["order_fastener_1_a94b14a9eebf","press_g1",{"steel":3},"fastener",24,{"steel":1}],
	["order_fastener_2_a4528222fd32","press_g2",{"steel":5},"fastener@2",36,{"steel":1}],
	["order_fastener_2_9416fc22bc7d","press_g2",{"fastener":25,"steel":3},"fastener@2",30,{"fastener":1,"steel":1}],
	["order_fastener_2_22c1949e1afa","press_g2",{"durable_alloy":3},"fastener@2",36,{"durable_alloy":1}],
	["order_frame_1_f276f2f2d754","assembly_g1",{"sawn_lumber":9,"fastener":13},"frame",2,{"sawn_lumber":1,"fastener":1}],
	["order_frame_1_77db5ca890b5","assembly_g1",{"sawn_lumber":7,"iron":3,"fastener":13},"frame",4,{"sawn_lumber":1,"iron":1,"fastener":1}],
	["order_frame_1_7b67e856fff2","assembly_g1",{"sawn_lumber":9,"steel":3,"fastener":13},"frame",6,{"sawn_lumber":1,"steel":1,"fastener":1}],
	["order_frame_1_bfa7e4eac417","assembly_g1",{"sawn_lumber":13,"leather":5},"frame",2,{"sawn_lumber":1,"leather":1}],
	["order_frame_1_1d3b36f40ad3","assembly_g1",{"sawn_lumber":9,"scrap":5,"fastener":13},"frame",3,{"sawn_lumber":1,"scrap":1,"fastener":1}],
	["order_frame_2_f3e775c7073d","assembly_g2",{"steel":7,"fastener@2":13},"frame@2",4,{"steel":1,"fastener@2":1}],
	["order_frame_2_c4ab09785ecd","assembly_g2",{"steel":5,"durable_alloy":3,"fastener@2":13},"frame@2",6,{"steel":1,"durable_alloy":1,"fastener@2":1}],
	["order_frame_2_5131ed599f77","assembly_g2",{"frame":7,"steel":3,"fastener@2":13},"frame@2",4,{"frame":1,"steel":1,"fastener@2":1}],
	["order_piping_1_8099125b5a7a","drawing_extrusion",{"ceramics":4},"piping",2,{"ceramics":1}],
	["order_piping_1_16d7d19203b0","drawing_extrusion",{"lead":5},"piping",2,{"lead":1}],
	["order_piping_1_d534b53305e7","drawing_extrusion",{"iron":7},"piping",3,{"iron":1}],
	["order_piping_1_0fe9200e8932","drawing_extrusion",{"brick":5},"piping",1,{"brick":1}],
	["order_piping_2_74152a7803b1","drawing_extrusion_g2",{"steel":5},"piping@2",2,{"steel":1}],
	["order_piping_2_d21f7962c2f8","drawing_extrusion_g2",{"steel@2":5},"piping@2",4,{"steel@2":1}],
	["order_piping_2_6a2c9b8f2c2c","drawing_extrusion_g2",{"copper@3":7},"piping@2",2,{"copper@3":1}],
	["order_piping_2_2e106d40170c","drawing_extrusion_g2",{"copper@3":3,"piping":3},"piping@2",2,{"copper@3":1,"piping":1}],
	["order_wire_2_e47445a95529","drawing_extrusion_g2",{"copper@3":3},"wire@2",24,{"copper@3":1}],
	["order_wire_2_b70495531fcc","drawing_extrusion_g2",{"wire":13,"copper@3":3},"wire@2",30,{"wire":1,"copper@3":1}],
	["order_wire_2_61cecf4c5f59","drawing_extrusion_g2",{"wire":37,"copper@3":5},"wire@2",60,{"wire":1,"copper@3":1}],
	["order_wire_1_bbf22085e3f1","drawing_extrusion",{"iron":3},"wire",12,{"iron":1}],
	["order_wire_1_bbf22085e3f1","workshop",{"iron":3},"wire",12,{"iron":1}],
	["order_copper_plates_1_bd2e36c05265","press_g1",{"copper@2":7},"copper_plates",12,{"copper@2":1}],
	["order_sheet_1_3ae84e40b259","press_g1",{"lead":5},"sheet",8,{"lead":1}],
	["order_sheet_1_04be13b6122f","press_g1",{"iron":5},"sheet",8,{"iron":1}],
	["order_sheet_2_fbbcb13324b3","press_g2",{"steel":5},"sheet@2",12,{"steel":1}],
	["order_sheet_2_cc033a3113ea","rolling_mill_g2",{"sheet":9,"steel":3},"sheet@2",8,{"sheet":1,"steel":1}],
	["order_moving_parts_1_a667cf9006bf","machine_tool_g1",{"wood":5,"leather":5},"moving_parts",2,{"wood":1,"leather":1}],
	["order_moving_parts_1_4ba6bd93bb8a","machine_tool_g1",{"iron":3,"wood":3},"moving_parts",4,{"iron":1,"wood":1}],
	["order_moving_parts_1_c2be39f89f2f","machine_tool_g1",{"iron":5},"moving_parts",8,{"iron":1}],
	["order_moving_parts_1_998bfee6c7a6","machine_tool_g1",{"iron":3,"fastener":13},"moving_parts",8,{"iron":1,"fastener":1}],
	["order_moving_parts_2_20182ba92ac8","machine_tool_g2",{"iron":7,"fastener@2":13},"moving_parts@2",3,{"iron":1,"fastener@2":1}],
	["order_moving_parts_2_0ba34ace76fe","machine_tool_g2",{"steel":5,"fastener@2":13},"moving_parts@2",6,{"steel":1,"fastener@2":1}],
	["order_moving_parts_2_dabea47ab6dc","machine_tool_g2",{"moving_parts":9,"fastener@2":13},"moving_parts@2",4,{"moving_parts":1,"fastener@2":1}],
	["order_moving_parts_2_5981c5c78aa6","machine_tool_g2",{"zinc":5,"fastener@2":13},"moving_parts@2",6,{"zinc":1,"fastener@2":1}],
	["order_moving_parts_2_d76fb0d62df6","machine_tool_g2",{"durable_alloy":3,"fastener@2":13},"moving_parts@2",6,{"durable_alloy":1,"fastener@2":1}],
	["order_vessel_1_849e4bbfee66","joining_g1",{"iron":5},"vessel",1,{"iron":1}],
	["order_vessel_1_8bc45653a0e1","joining_g1",{"lead":5},"vessel",1,{"lead":1}],
	["order_vessel_1_a6d22382ffd3","joining_g1",{"wood":7},"vessel",1,{"wood":1}],
	["order_vessel_1_4679f21de676","kiln",{"clay":7,"heat":2},"vessel",1,{"clay":1,"heat":1}],
	["order_vessel_1_90f3ce444836","joining_g1",{"lead":3,"iron":3,"fastener":13},"vessel",2,{"lead":1,"iron":1,"fastener":1}],
	["order_vessel_2_4a8e923b9cc8","joining_g2",{"steel":5},"vessel@2",1,{"steel":1}],
	["order_vessel_2_239c6b61679e","joining_g2",{"steel":3,"fastener@2":13},"vessel@2",1,{"steel":1,"fastener@2":1}],
	["order_magnetic_core_1_ae0c203be139","press_g1",{"sheet":5},"magnetic_core",2,{"sheet":1}],
	["order_insulator_1_9289a7a310d9","press_g1",{"clay":7,"fastener":7},"insulator",6,{"clay":1,"fastener":1}],
	["order_insulator_2_a24f860d4a40","press_g2",{"rubber":7,"fastener":7},"insulator@2",6,{"rubber":1,"fastener":1}],
	["order_electrical_components_2_a1f10ea7492e","assembly_g2",{"wire@2":5,"insulator":5},"electrical_components@2",8,{"wire@2":1,"insulator":1}],
	["order_drill_1_fc29bceea425","machine_tool_g1",{"wood":2,"steel":2,"fastener":3},"drill",2,{"wood":1,"steel":1,"fastener":1}],
	["order_tool_2_0c288d0e7686","machine_tool_g1",{"steel":3,"wood":3,"drill":2},"tool@2",4,{"steel":1,"wood":1,"drill":1}],
	["order_motor_2_77ddbd632552","assembly_g2",{"wire@2":5,"magnetic_core":3,"moving_parts":3,"fastener":5},"motor@2",2,{"wire@2":1,"magnetic_core":1,"moving_parts":1,"fastener":1}],
	["order_roof_tiles_1_544c6d137fad","press_g1",{"sawn_lumber":5},"roof_tiles",16,{"sawn_lumber":1}],
	["order_tyre_1_c126b25d2003","press_g1",{"rubber":5,"sulfur":2,"steel":2},"tyre",4,{"rubber":1,"sulfur":1,"steel":1}],
	["order_concrete_1_6165371c65d1","mixer_g1",{"cement":5,"sand":9,"water":3},"concrete",12,{"cement":1,"sand":1,"water":1}],
	["order_concrete_1_3ad482172ed6","mixer_g1",{"cement":5,"sand":5,"spoil":9,"water":3},"concrete",12,{"cement":1,"sand":1,"spoil":1,"water":1}],
	["order_concrete_2_6cc1944e40c7","mixer_g2",{"cement@2":5,"sand@2":9,"water":3},"concrete@2",12,{"cement@2":1,"sand@2":1,"water":1}],
	["order_concrete_3_f5c786e53f8f","mixer_g3",{"cement@3":5,"sand@2":9,"water":3},"concrete@3",12,{"cement@3":1,"sand@2":1,"water":1}],
	["order_concrete_block_1_94ec3309ed03","press_g1",{"concrete":9,"heat":2},"concrete_block",8,{"concrete":1,"heat":1}],
	# A Workshop shapes concrete too, slowly.
	["order_concrete_1_6165371c65d1","workshop",{"cement":5,"sand":9,"water":3},"concrete",12,{"cement":1,"sand":1,"water":1}],
	["order_concrete_block_1_94ec3309ed03","workshop",{"concrete":9,"heat":2},"concrete_block",8,{"concrete":1,"heat":1}],
	["order_concrete_block_2_d138444cfce8","press_g2",{"concrete@2":9,"rebar":5,"heat":2},"concrete_block@2",8,{"concrete@2":1,"rebar":1,"heat":1}],
	["order_concrete_block_3_ef1b269ca1e7","press_g3",{"concrete@3":9,"rebar@2":5,"heat":2},"concrete_block@3",8,{"concrete@3":1,"rebar@2":1,"heat":1}],
]
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	for run in RUNS:
		w.buildings.clear(); w.settlers.clear()
		var b:=w.place_building(run[1],Vector2i(69,110),0,true); expect(b!=null,"Place "+run[1])
		if b==null: continue
		expect(w.set_recipe(b,run[0]),"%s offers %s"%[run[1],run[0]])
		var recipe:Dictionary=Definitions.RECIPES[run[0]]
		for slot in maxi(1,b.work_tiles().size()):
			var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; s.position=Definitions.tile_center(b.work_tiles()[mini(slot,b.work_tiles().size()-1)])
		# Heat waits in the machine itself, as if the one against it had just handed it over.
		w.stock=run[2].duplicate(); b.inventory_buffers={"heat":float(w.stock.get("heat",0))}; w.stock.erase("heat"); b.progress=0; w._production_tick(b)
		b.progress=recipe.duration-1
		for i in 4:
			w._production_tick(b)
			if b.batches>0: break
		expect(b.batches==1,"%s runs: %s"%[recipe.name,b.status])
		expect(w.stock.get(run[3],0)==run[4]+(run[5].get(run[3],0)),"%s makes %d, stock %s"%[recipe.name,run[4],w.stock])
		for good in run[5]: expect(is_equal_approx(b.inventory_buffers.get(good,0.) if good=="heat" else w.stock.get(good,0),run[5][good]),"%s leaves %s %s, stock %s"%[recipe.name,run[5][good],good,w.stock])
	# Grade 2 Fasteners never take iron.
	for id in Definitions.RECIPES:
		var recipe:Dictionary=Definitions.RECIPES[id]
		if recipe.produces.any(func(p): return p.good=="fastener" and p.grade>=2): expect(not recipe.consumes.any(func(c): return c.good=="iron"),recipe.name+" takes no iron")
	print("FASTENER_FRAME_BATCHES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
