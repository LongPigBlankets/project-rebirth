extends SceneTree
## The owner's Fastener and Frame batches of 26 December 2026: what goes in and what comes out, run at a machine.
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
]
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func _init() -> void:
	for run in RUNS:
		var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
		var b:=w.place_building(run[1],Vector2i(69,110),0,true); expect(b!=null,"Place "+run[1])
		if b==null: continue
		expect(w.set_recipe(b,run[0]),"%s offers %s"%[run[1],run[0]])
		var recipe:Dictionary=Definitions.RECIPES[run[0]]
		for slot in maxi(1,b.work_tiles().size()):
			var s:=SettlerData.new(); s.id=w.next_id; w.next_id+=1; w.settlers.append(s); s.job="Work"; s.workplace_id=b.id; s.inside_building=b.id; s.position=Definitions.tile_center(b.work_tiles()[mini(slot,b.work_tiles().size()-1)])
		w.stock=run[2].duplicate(); b.progress=0; w._production_tick(b)
		b.progress=recipe.duration-1
		for i in 4:
			w._production_tick(b)
			if b.batches>0: break
		expect(b.batches==1,"%s runs: %s"%[recipe.name,b.status])
		expect(w.stock.get(run[3],0)==run[4]+(run[5].get(run[3],0)),"%s makes %d, stock %s"%[recipe.name,run[4],w.stock])
		for good in run[5]: expect(is_equal_approx(w.stock.get(good,0),run[5][good]),"%s leaves %s %s, stock %s"%[recipe.name,run[5][good],good,w.stock])
	# Grade 2 Fasteners never take iron.
	for id in Definitions.RECIPES:
		var recipe:Dictionary=Definitions.RECIPES[id]
		if recipe.produces.any(func(p): return p.good=="fastener" and p.grade>=2): expect(not recipe.consumes.any(func(c): return c.good=="iron"),recipe.name+" takes no iron")
	print("FASTENER_FRAME_BATCHES_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
