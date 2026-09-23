extends SceneTree
## Process Heat Recovery: link rules, collar choice and buried route, the 90 % relay into a docked Process Chamber,
## the animation state, saving, and the installed model's switch parts following the links.
const Recovery=preload("res://scripts/heat_recovery.gd")
const Inventory=preload("res://scripts/graded_inventory.gd")
const Switch=preload("res://scripts/module_switch_parts.gd")
const Routes=preload("res://scripts/module_routes.gd")
const PowerFactory=preload("res://scripts/power_factory.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
## G2, the induced-draught heat main: same links and collars, twice the relay rate and buffer, the fan's coupling
## turning on its east-west shaft with the relay phase.
func g2_rung(w:WorldState) -> void:
	var row:=Routes.row("process_heat_recovery_g2")
	expect(str(row.get("ladder",""))==Recovery.LADDER and not row.get("switch_parts",{}).is_empty(),"G2 is a rung of the Recovery ladder with switch parts")
	var g2:=w.place_building("process_heat_recovery_g2",Vector2i(60,50),0,true)
	var source:=w.place_building("heat_source",Vector2i(61,44),0,true)
	var chamber:=w.place_building("process_chamber",Vector2i(63,49),0,true)
	expect(g2!=null and source!=null and chamber!=null,"G2 fixture placed")
	if g2==null or source==null or chamber==null: return
	expect(Recovery.is_recovery(g2) and Recovery.relay_per_8h(g2)==12.0 and Recovery.buffer_size(g2)==24.0,"G2 relays 12 heat per 8 hours into a 24-unit buffer")
	expect(Recovery.connect_source(w,g2,source.id).ok and Recovery.enabled_slots(g2)==["W1"],"G2 links through the same collars")
	Inventory.add(source.inventory_buffers,"heat",30,1)
	w.industry.dirty=true; w.industry.tick(w)
	expect(absf(Recovery.heat_held(g2)-12.0*Definitions.TICK/28800.0)<.0001,"G2 relays at twice G1's rate")
	for i in range(1439): w.industry.tick(w)
	expect(Recovery.heat_held(g2)<=24.0+.001 and Recovery.heat_held(g2)>23.9,"Buffer fills to 24 (%.2f)"%Recovery.heat_held(g2))
	var model:=PowerFactory.create("process_heat_recovery_g2")
	expect(model!=null and model.find_child("ModulePose",true,false)!=null,"Installed G2 model loads with its animation driver")
	if model!=null:
		Switch.apply(model,row,Recovery.enabled_slots(g2))
		expect(model.find_child("Switch_End_W1",true,false).visible and model.find_child("Switch_Hub_W",true,false).visible and not model.find_child("Switch_Hub_0",true,false).visible,"G2 shows the connected tine")
		var turning:Dictionary=preload("res://scripts/module_pose_model.gd").sample(row,.25,"active",1.25)
		expect(absf(float(turning.FanImpeller.rot_deg[0])-450.0)<.01 and absf(float(turning.OutletDampers.pos[1])-1.15)<.001,"Fan coupling turns on its east-west shaft with the relay phase; gates raised while active")
		model.free()

func _init() -> void:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true
	expect(Definitions.BUILDING_TYPES.has("process_heat_recovery"),"Recovery module in the catalog")
	var row:=Routes.row("process_heat_recovery")
	expect(row.get("factory","")=="power" and not row.get("switch_parts",{}).is_empty() and row.get("motion","")=="animated","Catalog carries factory, switch parts and animation")
	var recovery:=w.place_building("process_heat_recovery",Vector2i(40,30),0,true)
	var source:=w.place_building("heat_source",Vector2i(41,24),0,true)
	var far:=w.place_building("heat_source",Vector2i(60,30),0,true)
	expect(recovery!=null and source!=null and far!=null,"Fixture placed")
	if recovery==null or source==null or far==null: quit(1); return
	expect(Recovery.is_recovery(recovery) and not Recovery.is_recovery(source),"Recovery identified by its ladder")
	expect(Recovery.is_source(source) and not Recovery.is_source(recovery),"Heat outlets make a source; a Recovery module never does")
	expect(absf(Recovery.distance_m(recovery,source)-6.0)<.01,"Footprint-to-footprint distance 6 m")
	# The consumer docks on the east outlet: the chamber's west heat inlet on the tile beyond it.
	var chamber:=w.place_building("process_chamber",Vector2i(43,29),0,true)
	expect(chamber!=null,"Process Chamber placed on the east outlet")
	w.industry.dirty=true; w.industry.tick(w)
	expect(recovery.stats.get("phase_state")=="idle" and recovery.status.begins_with("Connect up to six"),"Unconnected module is idle and asks for sources")
	expect(Recovery.candidates(w,recovery).map(func(b): return b.id)==[source.id],"Only the in-range source is offered")
	var refused:=Recovery.connect_source(w,recovery,far.id)
	expect(not refused.ok and "12 m" in refused.message,"Out-of-range source refused")
	var connected:=Recovery.connect_source(w,recovery,source.id)
	expect(connected.ok,"In-range source connects: "+str(connected.message))
	var link:Dictionary=Recovery.links(recovery)[0]
	expect(link.slot=="W1","Nearest free collar, inner first (W1)")
	expect(link.path==[[41,26],[41,27],[41,28],[41,29]],"Orthogonal buried run from the source to the collar's inlet tile")
	expect(not Recovery.connect_source(w,recovery,source.id).ok,"A source links once")
	var second:=w.place_building("process_heat_recovery",Vector2i(46,22),0,true)
	if second!=null:
		expect("another Recovery" in str(Recovery.connect_source(w,second,source.id).message),"One Recovery module per source")
		expect("never feeds" in str(Recovery.connect_source(w,second,recovery.id).message),"No chaining Recovery to Recovery")
	# Relay: 10 heat in the source arrives as 9 in the module, and the chamber sees it on its heat port.
	Inventory.add(source.inventory_buffers,"heat",10,1)
	w.industry.dirty=true; w.industry.tick(w)
	# G1 relays up to 6 heat per 8 hours: 0.0125 arrives in one simulation minute, 0.0139 leaves the source.
	var minute:=6.0*Definitions.TICK/28800.0
	expect(absf(Recovery.heat_held(recovery)-minute)<.0001 and absf(Inventory.quantity(source.inventory_buffers,"heat")-(10.0-minute/0.9))<.0001,"Relay moves spare heat at the rung's rate with 10 % loss")
	for i in range(719): w.industry.tick(w)
	expect(absf(Recovery.heat_held(recovery)-9.0)<.01 and Inventory.quantity(source.inventory_buffers,"heat")<.01,"Over 12 hours the whole 10 arrives as 9 (%.3f held)"%Recovery.heat_held(recovery))
	expect(recovery.stats.get("phase_state")=="active","Docked consumer with relayed heat: dampers open (active)")
	expect(DataSchema.number(recovery.stats.get("power_phase"))>0,"Relay advances the animation phase")
	expect(absf(Inventory.quantity(w.Industry.input_pool(w,chamber),"heat")-Recovery.heat_held(recovery))<.001 and Recovery.heat_held(recovery)>8.9,"Process Chamber draws relayed heat through its heat port")
	expect(not chamber.status.begins_with("Connect Heat Source"),"Chamber accepts the Recovery module as its heat supplier: "+chamber.status)
	# Saved with the building.
	var restored:=BuildingData.from_dict(JSON.parse_string(JSON.stringify(recovery.to_dict())))
	var saved_path:=[]
	for tile in Recovery.links(restored)[0].path: saved_path.append([int(tile[0]),int(tile[1])])
	expect(Recovery.enabled_slots(restored)==["W1"] and int(Recovery.links(restored)[0].source)==source.id and saved_path==link.path,"Links survive a save round trip (JSON numbers)")
	# The installed model shows exactly the connected tines.
	var model:=PowerFactory.create("process_heat_recovery")
	expect(model!=null,"Installed model loads through the power factory")
	if model!=null:
		expect(model.find_child("ModulePose",true,false)!=null,"Animation driver bound")
		expect(model.find_child("Switch_Hub_0",true,false).visible and not model.find_child("Switch_End_W1",true,false).visible,"New module shows nothing connected")
		Switch.apply(model,row,Recovery.enabled_slots(recovery))
		expect(model.find_child("Switch_End_W1",true,false).visible and model.find_child("Switch_Hub_W",true,false).visible and model.find_child("Switch_Lid_E1",true,false).visible,"W1 alone: its end tine and the west elbow")
		expect(not model.find_child("Switch_Lid_W1",true,false).visible and not model.find_child("Switch_Hub_0",true,false).visible,"Its lid and the blind flange hide")
		model.free()
	# No docked consumer: gathered heat has nowhere to go, the bleeder vents (blocked).
	var lone:=w.place_building("process_heat_recovery",Vector2i(30,42),0,true)
	var lone_source:=w.place_building("heat_source",Vector2i(30,36),0,true)
	if lone!=null and lone_source!=null:
		expect(Recovery.connect_source(w,lone,lone_source.id).ok,"Second fixture connects")
		Inventory.add(lone_source.inventory_buffers,"heat",4,1)
		w.industry.dirty=true; w.industry.tick(w)
		expect(lone.stats.get("phase_state")=="blocked","Heat with no docked consumer is blocked")
		expect(absf(DataSchema.number(lone.stats.get("power_phase"))-Recovery.PHASE_STEP*.5)<.0001,"Blocked: the phase advances at half rate (the G2 fan keeps venting)")
	# Six collars at most.
	var full:=[]
	for slot in Recovery.SLOTS: full.append({"slot":slot,"source":-100-full.size(),"path":[]})
	recovery.stats.heat_links=full
	expect("six" in str(Recovery.connect_source(w,recovery,source.id).message),"Seventh connection refused")
	expect(Recovery.disconnect_source(w,recovery,-100).ok and Recovery.links(recovery).size()==5,"Disconnect removes one run")
	w.industry.tick(w)
	expect(Recovery.links(recovery).is_empty(),"Runs to sources that no longer exist are dropped")
	g2_rung(w)
	print("HEAT_RECOVERY_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures>0 else 0)
