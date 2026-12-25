extends SceneTree
const Frontier=preload("res://scripts/frontier.gd")
const ORE:=6 # One worker's hour.
const BLOCK:=Frontier.HEMATITE_PER_BLOCK
const HOURS:=BLOCK/ORE
var checks:=0
var failures:=0
func expect(ok: bool,label: String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func cycle(w,b) -> void:
	b.progress=Frontier.shift(b)-Definitions.TICK
	w._production_tick(b)
func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	var b:=w.place_building("digsite",Vector2i(69,56),0,true)
	var s:=SettlerData.new(); s.id=1; s.position=Definitions.tile_center(Vector2i(65,55)); w.settlers.append(s)
	expect(w.assign(s,"Work",b.id),"Assign digger")
	s.position=Definitions.tile_center(s.work_tile); s.path.clear(); s.basic_tool=true
	var session:=SimulationSession.new(w)
	expect(session.submit("focus_dig",{"plot":37,"toggle":true}).ok,"Select first plot")
	expect(session.submit("focus_dig",{"plot":38,"toggle":true}).ok,"Select second plot")
	expect(w.frontier.focused_plots==[37,38],"Second click adds instead of replacing")
	for i in range(4): cycle(w,b)
	expect(w.frontier.depths[37]==2 and w.frontier.depths[38]==2,"Both selected plots dug down to two metres")
	cycle(w,b)
	expect(b.batches==4,"Digging stops when all selected plots reach ore")
	for i in range(100):
		if i not in [37,38]: expect(w.frontier.depths[i]==0,"Unselected plot remains untouched")
	w.set_recipe(b,"mine_hematite")
	for i in range(HOURS-1):
		cycle(w,b)
		expect(w.frontier.depths[37]==2,"Partial ore block retains depth")
		expect(w.frontier.ore_remaining(37)==BLOCK-ORE*(i+1),"Current block depletes by an hour's ore")
	expect(w.ground_goods[0].quantity==BLOCK-ORE,"All the ore so far lies on the ground")
	w.save_to("/private/tmp/rebirth-multiple-dig.json")
	var loaded:=WorldState.load_from("/private/tmp/rebirth-multiple-dig.json")
	expect(loaded.frontier.focused_plots==[37,38] and loaded.frontier.ore_remaining(37)==ORE,"Selections and partially mined block survive save/load")
	w=loaded; b=w.get_building(b.id); s=w.settlers[0]; s.path.clear(); s.position=Definitions.tile_center(s.work_tile)
	cycle(w,b)
	expect(w.frontier.depths[37]==3 and w.frontier.ore_remaining(37)==BLOCK,"The last hour removes block and exposes next metre")
	expect(w.ground_goods[0].quantity==BLOCK,"Exactly one block of ore")
	cycle(w,b)
	expect(w.frontier.depths[38]==2 and w.frontier.ore_remaining(38)==BLOCK-ORE,"Next selected shallowest block is mined")
	w.frontier.toggle_plot(38)
	cycle(w,b)
	expect(w.frontier.ore_remaining(37)==BLOCK-ORE and w.frontier.ore_remaining(38)==BLOCK-ORE,"Deselecting excludes a plot from mining")
	for i in range(HOURS-1): cycle(w,b)
	expect(w.frontier.depths[37]==4 and w.frontier.ore_remaining(37)==BLOCK,"Blocks below 2m hold as much")
	w.frontier.focus_plot(-1)
	expect(w.frontier.focused_plots.is_empty(),"Clear selection returns whole-patch mode")
	cycle(w,b); expect(w.frontier.ore_remaining(38)==BLOCK-2*ORE,"Whole-patch mode resumes other exposed block")
	var before:=w.frontier.to_dict().duplicate(true)
	expect(not w.frontier.toggle_plot(-1) and not w.frontier.toggle_plot(100),"Out-of-range toggle rejected")
	expect(w.frontier.to_dict()==before,"Invalid toggle leaves state unchanged")
	var f:=Frontier.new()
	f.restore({"focused_plot":37,"depths":[4]})
	expect(f.focused_plots==[37] and f.depths[0]==4 and f.ore_remaining(0)==BLOCK,"Legacy save retains depth and focus without retroactive output")
	f.restore({"focused_plots":[null,-1,100,4,4,7,1.5,"8"],"depths":[2,1],"hematite_mined":[3,9]})
	expect(f.focused_plots==[4,7] and f.ore_remaining(0)==BLOCK-3 and f.hematite_mined[1]==0,"Malformed/duplicate selection and invalid soil ore handled safely")
	f.restore(null)
	expect(f.focused_plots.is_empty() and f.depths[0]==0 and f.hematite_mined[0]==0,"Null restore resets optional state")
	session=SimulationSession.new(w); session.publish()
	expect(session.snapshot.frontier.ore_remaining(38)==BLOCK-2*ORE,"Read-only UI exposes remaining ore")
	w.frontier.toggle_plot(37); session.publish()
	expect(session.snapshot.frontier.focused_plots==[37],"Multi-selection passes through snapshot boundary")
	print("DIGSITE_EXCAVATION_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
