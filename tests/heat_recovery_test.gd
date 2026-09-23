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
	# Six collars at most.
	var full:=[]
	for slot in Recovery.SLOTS: full.append({"slot":slot,"source":-100-full.size(),"path":[]})
	recovery.stats.heat_links=full
	expect("six" in str(Recovery.connect_source(w,recovery,source.id).message),"Seventh connection refused")
	expect(Recovery.disconnect_source(w,recovery,-100).ok and Recovery.links(recovery).size()==5,"Disconnect removes one run")
	w.industry.tick(w)
	expect(Recovery.links(recovery).is_empty(),"Runs to sources that no longer exist are dropped")
	print("HEAT_RECOVERY_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures>0 else 0)
