extends SceneTree

const View=preload("res://scripts/craft_works_view.gd")
const Contract=preload("res://scripts/asset_contract.gd")
const Menu=preload("res://scripts/build_catalog.gd")
var failures:=0

func check(ok:bool,msg:String) -> void:
	if not ok:
		failures+=1
		push_error(msg)

func _init() -> void:
	for kind in Definitions.GAS_POWER_PLANTS:
		check_site(kind)
	quit(int(failures>0))

func check_site(kind:String) -> void:
	var w:=WorldState.new()
	w.needs_enabled=false
	w.research.cheat_unlock_all=true
	var grade:=1 if kind.ends_with("_g1") else 2
	var kw:=5000.*grade
	var site:Dictionary=Definitions.BUILDING_TYPES[kind]
	check(kind in Menu.grouped_buildings().power,"Build menu")
	check(site.grade==grade and site.tech_level==(3 if grade==1 else 5),"Tech grade")
	var pos:=Vector2i(70,102)
	for x in range(-110,128,5):
		if w.placement_error(kind,pos,0,-1,true).is_empty():break
		pos=Vector2i(x,-73)
	var b:=w.place_building(kind,pos,0,true)
	if b==null:
		check(false,kind+" placement")
		return
	check(b.current_recipe=="order_"+kind,"Default generation order")
	check(site.allowed_recipes.size()==1 and b.worker_capacity()==4,"Staff / jobs")
	var model:=Node3D.new()
	View.build(model,b)
	var shafts:Dictionary=model.get_meta("mechanisms")
	check(site.asset.ends_with(kind+".glb"),"Grade-specific mesh")
	check(model.find_children("Powershaft*","MeshInstance3D",true,false).size()==(4 if grade==1 else 2),"Turbine shafts")
	check(model.find_children("Aircoolerrotor*","MeshInstance3D",true,false).size()==(0 if grade==1 else 4),"Cooler rotors")
	if grade==2:
		check(site.hit_height==66,"G2 stack height")
		var bank:MeshInstance3D=model.find_child("Gridtransformer*",true,false)
		var colors:PackedColorArray=bank.mesh.surface_get_arrays(0)[Mesh.ARRAY_COLOR]
		var burgundy:=false
		for color in colors:
			if color.r>.2 and color.r>color.g*2 and color.r>color.b*2:
				burgundy=true
				break
		check(burgundy,"Transformer enamel survives the vertex colour bake")
		var tower:MeshInstance3D=model.find_child("Hpylonsteelandfootings",true,false)
		check(absf(tower.get_aabb().end.y-48.)<.05,"48 m grid pylon")
		for prefix in ["Vinsulatorsphase","Sixconductorbundlephase","Transformerfanbanks"]:
			check(model.find_children(prefix+"*","MeshInstance3D",true,false).size()==3,prefix)
		check(model.find_children("Controlfloor*","MeshInstance3D",true,false).size()==4,"Four occupied floors")
	check(model.find_child("Hpylonsteelandfootings",true,false)!=null,"H-frame output pylon")
	check(model.find_child("Gridtakeoff",true,false)!=null,"Three-phase connection")
	check(model.find_children("Gridtransformer*","MeshInstance3D",true,false).size()==grade+1,"Transformer banks")
	var probe:=BuildingData.new()
	probe.kind=kind
	probe.tile=pos
	for turn in 4:
		probe.quarter_turns=turn
		check(probe.footprint()==(Vector2i(20,60) if turn%2==0 else Vector2i(60,20)),"Site rotation")
		check(probe.entry_tiles().has(probe.entrance_tile()) and probe.work_tiles().size()==4,"Operator access")
		var ports:Array=w.Industry.ports(probe)
		check(ports.size()==6,"Six utility terminals")
		for p in ports:
			var marker:Node3D=model.find_child("Port_"+p.id,true,false)
			check(marker!=null and (probe.world_position()+Contract.rotate_position(marker.position,turn)).distance_to(p.position)<.001,"Port "+p.id+" turn "+str(turn))
	for edge in ["west","east"]:
		for end in ["north","south"]:
			var marker:Node3D=model.find_child("Station_"+edge+"_"+end,true,false)
			var expected:=Vector3(-20 if edge=="west" else 20,1.52,-30 if end=="north" else 30)
			check(marker!=null and marker.position.distance_to(expected)<.001,"Attachment "+edge+end)
	w.stock={"methane":100*grade}
	w._production_tick(b)
	check(b.stats.electrical_kw==0 and w.stock.methane==100*grade,"Unstaffed")
	var worker:=SettlerData.new()
	worker.id=w.next_id
	w.next_id+=1
	worker.skills.electrical_engineering=5
	worker.position=Definitions.tile_center(b.work_tiles()[0])
	w.settlers.append(worker)
	check(w.assign(worker,"Work",b.id),"Operator assignment")
	worker.path.clear()
	worker.position=Definitions.tile_center(worker.work_tile)
	w.stock.methane=0
	w._production_tick(b)
	check(b.stats.electrical_kw==0 and not b.stats.power_running,"No methane")
	w.stock.methane=100*grade
	w._production_tick(b)
	check(b.stats.electrical_kw==kw and b.stats.power_running,"Rated output")
	check(preload("res://scripts/recipe_row.gd").availability(w,b,Definitions.recipe_for(kind,b.current_recipe)).ready,"Current charge in inspector")
	check(w.stock.methane==0 and w.production_state.get("electricity",0)==0,"Unused generation discarded")
	View.sync(model,b,.2)
	for part in shafts.values():
		if part.name.begins_with("Aircoolerrotor"):check(absf(part.rotation.y)>.01,"Turning cooler")
		else:check(absf(part.rotation.z)>.01,"Turning shaft")
	b.enabled=false
	w._production_tick(b)
	check(b.stats.electrical_kw==0 and not b.stats.power_running and b.progress==60,"Pause")
	b.enabled=true
	var file:="/private/tmp/rebirth-gas-power-"+kind+".json"
	check(w.save_to(file)==OK,"Save charged plant")
	var restored:=WorldState.load_from(file)
	if restored:
		var loaded:=restored.get_building(b.id)
		# Reload creates a final movement waypoint, even at the assigned stand.
		# Run the normal movement and production phases in order.
		restored.advance(Definitions.TICK)
		check(loaded.stats.electrical_kw==kw and loaded.progress==120 and restored.stock.methane==0,"Resume paid fuel")
	else: check(false,"Reload plant")
	var consumer:=BuildingData.new()
	consumer.kind="data_centre_g1"
	consumer.id=w.next_id
	consumer.current_recipe=Definitions.BUILDING_TYPES[consumer.kind].allowed_recipes[0]
	w.buildings.append(consumer)
	for minute in range(1,60):
		w._production_tick(b)
		if minute==1:check(is_equal_approx(w.production_state.get("electricity",0.),kw/60000.),"First minute supply")
	check(is_equal_approx(b.stats.generated_mwh,kw/1000.) and b.batches==1,"Energy per hour")
	check(is_equal_approx(w.production_state.get("electricity",0.),.24),"Cap supply at consumer demand")
	check(not w.stock.has("electricity"),"No haulable electricity")
	w._production_tick(b)
	check(b.stats.electrical_kw==0 and b.progress==0,"End of fuel")
	b.condition=.5
	w.stock.methane=100*grade
	w._production_tick(b)
	check(b.stats.electrical_kw==kw*.5,"Worn generator")
	model.free()
	print(kind," ",kw," kW · failures ",failures)
