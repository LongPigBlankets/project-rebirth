extends SceneTree
const Power=preload("res://scripts/power_network.gd")
const Modules=preload("res://scripts/industrial_modules.gd")
var checks:=0
var failures:=0
func expect(ok:bool,label:String) -> void:
	checks+=1
	if not ok: failures+=1; push_error(label)
func fixture(rivers:Array=[30]) -> WorldState:
	var w:=WorldState.new(); w.needs_enabled=false; w.research.cheat_unlock_all=true; w.frontier.omitted_houses.assign(w.Frontier.RUINS.keys())
	for x in rivers:
		for y in range(-25,100): w.water_tiles[Vector2i(x,y)]=true
	w.rebuild_navigation()
	return w
func place(w,kind:String,tile:Vector2i,turns:int=0) -> BuildingData:
	var b:BuildingData=w.place_building(kind,tile,turns,true)
	expect(b!=null,"Place %s at %s turn %d %s"%[kind,tile,turns,w.placement_error(kind,tile,turns,-1,true)])
	return b
func near(value,target:float) -> bool:
	return absf(DataSchema.number(value)-target)<.001
func port_layouts() -> void:
	var base:={"piston_chamber":[Vector2i.LEFT,Vector2i.RIGHT],"shaft_corner":[Vector2i.LEFT,Vector2i.DOWN],"shaft_tee":[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.DOWN],"shaft_cross":[Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]}
	var distinct:={"piston_chamber":2,"shaft_corner":4,"shaft_tee":4,"shaft_cross":1}
	for kind in Power.TRANSMISSIONS:
		expect(Definitions.BUILDINGS[kind].name.begins_with("Shaft: "),"Shaft family name "+kind)
		expect(Definitions.recipe_for(kind).id=="piston_transfer","Shared transfer recipe "+kind)
		expect(Definitions.worker_slots(kind)==0 and Definitions.BUILDING_TYPES[kind].research=="workshop_upgrade","Passive, same unlock "+kind)
		var orientations:Dictionary={}
		for turn in range(4):
			var b:=BuildingData.new(); b.kind=kind; b.tile=Vector2i(10,10); b.quarter_turns=turn
			var directions:Array=[]
			for p in Modules.ports(b):
				expect(p.kind=="two_way" and p.transport=="mechanical" and is_equal_approx(p.height,1.05),"Two-way shaft port at the standard height "+kind)
				expect(p.cell==b.tile+Vector2i(1,1)+p.direction,"Port on the middle of its side %s turn %d"%[kind,turn])
				directions.append(p.direction)
			var rotated:Array=base[kind].map(func(d): return Modules.rotate(d,turn))
			expect(directions.size()==rotated.size() and rotated.all(func(d): return d in directions),"Rotated connections %s turn %d"%[kind,turn])
			directions.sort()
			orientations[str(directions)]=true
		expect(orientations.size()==distinct[kind],"Rotation reaches every layout "+kind)
func polarity() -> void:
	var left:={"id":"left","cell":Vector2i(0,0),"direction":Vector2i.RIGHT,"transport":"mechanical"}
	var right:={"id":"right","cell":Vector2i(1,0),"direction":Vector2i.LEFT,"transport":"mechanical"}
	for pair in [["two_way","two_way",true],["two_way","in",true],["two_way","out",true],["out","in",true],["in","in",false],["out","out",false],["two_way","utility",false]]:
		var p:=left.duplicate(); p.kind=pair[0]
		var q:=right.duplicate(); q.kind=pair[1]
		expect(Modules.ports_match(p,q)==pair[2] and Modules.ports_match(q,p)==pair[2],"Port polarity %s/%s"%[pair[0],pair[1]])
	var shaft:=left.duplicate(); shaft.kind="two_way"
	var air:=right.duplicate(); air.kind="two_way"; air.transport="air"
	expect(not Modules.ports_match(shaft,air),"Two-way ports never pair across transports")
	var low:=left.duplicate(); low.kind="out"; low.height=.45
	var high:=right.duplicate(); high.kind="in"; high.height=1.05
	expect(not Modules.ports_match(low,high),"Ports at different heights do not connect")
	high.height=.46
	expect(Modules.ports_match(low,high),"Heights within 2 cm connect")
	expect(DataSchema.normalize("port",{"kind":"shaft"}).kind=="two_way","Legacy shaft kind loads as two_way")
func corner_turns_both_ways() -> void:
	for layout in [[0,Vector2i(33,33),1],[1,Vector2i(33,27),3]]:
		var w:=fixture()
		var wheel:=place(w,"water_wheel",Vector2i(30,30))
		var corner:=place(w,"shaft_corner",Vector2i(33,30),layout[0])
		var generator:=place(w,"electric_turbine",layout[1],layout[2])
		if wheel==null or corner==null or generator==null: continue
		w.industry.tick(w)
		expect(near(generator.stats.mechanical_kw,10) and near(generator.stats.electrical_kw,8),"Corner delivers wheel power, turn %d"%layout[0])
		expect(corner.status.begins_with("Transmitting 10.0 kW") and not corner.status.contains("unconnected"),"Corner fully connected, turn %d"%layout[0])
func tee_splits() -> void:
	var w:=fixture()
	var wheel:=place(w,"water_wheel",Vector2i(30,30))
	var tee:=place(w,"shaft_tee",Vector2i(33,30))
	var east:=place(w,"electric_turbine",Vector2i(36,30))
	var south:=place(w,"electric_turbine",Vector2i(33,33),1)
	if wheel==null or tee==null or east==null or south==null: return
	w.industry.tick(w)
	for g in [east,south]:
		expect(near(g.stats.mechanical_kw,5) and near(g.stats.electrical_kw,4),"One wheel shared by two generators, never duplicated")
		expect(g.status.contains("sharing the shaft with 1 other generator"),"Sharing explained")
	expect(near(tee.stats.mechanical_kw,10) and wheel.status.contains("generators use 10.0 kW"),"Tee carries the whole wheel")
	var first:Array=[east.stats.generated_mwh,south.stats.generated_mwh]
	w.buildings.reverse(); w.industry.tick(w)
	expect(is_equal_approx(east.stats.generated_mwh,2*first[0]) and is_equal_approx(south.stats.generated_mwh,2*first[1]),"Independent of building order")
	tee.enabled=false; w.industry.tick(w)
	expect(east.stats.electrical_kw==0 and south.stats.electrical_kw==0 and wheel.status.contains("1 shaft end unconnected"),"Disabled junction splits the network")
	tee.enabled=true; south.mode="paused"; w.industry.tick(w)
	expect(near(east.stats.mechanical_kw,10) and not east.status.contains("sharing"),"Remaining generator takes the whole wheel")
	south.mode="production"
	tee.display_name="Mill junction"
	var legacy:=place(w,"piston_chamber",Vector2i(50,50))
	if legacy!=null: legacy.display_name="Piston Chamber"
	var path:="/private/tmp/rebirth-shaft-network-save.json"
	expect(w.save_to(path)==OK,"Save shaft network")
	var restored:=WorldState.load_from(path)
	expect(restored!=null,"Load shaft network")
	if restored==null: return
	# The fixture's made-up field is not map data, so the loaded world gets the same river and the same level ground.
	restored.water_tiles=w.water_tiles.duplicate(); restored.terrain_heights=w.terrain_heights.duplicate()
	restored.rebuild_navigation(); restored.industry.tick(restored)
	var loaded_tee=restored.get_building(tee.id)
	expect(loaded_tee!=null and loaded_tee.kind=="shaft_tee" and loaded_tee.display_name=="Mill junction" and restored.get_building(south.id).quarter_turns==1,"Variant, custom name and rotation survive")
	expect(near(restored.get_building(south.id).stats.electrical_kw,4),"Loaded split network generates")
	if legacy!=null: expect(restored.get_building(legacy.id).display_name=="Shaft: Straight","Old default Piston Chamber name migrates")
func tee_merges() -> void:
	var w:=fixture([30,41])
	var west:=place(w,"water_wheel",Vector2i(30,30))
	var straight:=place(w,"piston_chamber",Vector2i(33,30))
	var tee:=place(w,"shaft_tee",Vector2i(36,30))
	var east:=place(w,"water_wheel",Vector2i(39,30),2)
	var generator:=place(w,"electric_turbine",Vector2i(36,33),1)
	if west==null or straight==null or tee==null or east==null or generator==null: return
	w.industry.tick(w)
	expect(near(west.stats.mechanical_kw,10) and near(east.stats.mechanical_kw,10),"Both wheels run")
	expect(near(tee.stats.mechanical_kw,20) and near(straight.stats.mechanical_kw,20),"Wheels add up on one shaft network")
	expect(near(generator.stats.mechanical_kw,10) and near(generator.stats.electrical_kw,8),"Generator takes only what it can use")
	expect(east.status.contains("generators use 10.0 kW"),"Spare shaft power reported")
	straight.condition=.5; w.industry.tick(w)
	expect(near(tee.stats.mechanical_kw,10) and near(generator.stats.electrical_kw,8) and straight.status.contains("limits the whole shaft to 50%"),"Worn piece derates the whole network")
	tee.condition=.25; w.industry.tick(w)
	expect(near(generator.stats.mechanical_kw,5) and near(generator.stats.electrical_kw,4) and tee.status.contains("25%"),"Worst piece sets the limit")
func cross_links_four_sides() -> void:
	var w:=fixture([30,38])
	var west:=place(w,"water_wheel",Vector2i(30,30))
	var cross:=place(w,"shaft_cross",Vector2i(33,30))
	var east:=place(w,"water_wheel",Vector2i(36,30),2)
	var north:=place(w,"electric_turbine",Vector2i(33,27),3)
	var south:=place(w,"electric_turbine",Vector2i(33,33),1)
	if west==null or cross==null or east==null or north==null or south==null: return
	w.industry.tick(w)
	expect(Modules.port_matches(w,cross).size()==4,"All four cross ends matched")
	expect(near(cross.stats.mechanical_kw,20),"Two wheels meet in the cross")
	for g in [north,south]: expect(near(g.stats.electrical_kw,8),"Each generator fully fed through the cross")
func sourceless_loop() -> void:
	var w:=fixture()
	var ring:Array=[place(w,"shaft_corner",Vector2i(40,40),3),place(w,"shaft_corner",Vector2i(43,40),0),place(w,"shaft_corner",Vector2i(40,43),2),place(w,"shaft_corner",Vector2i(43,43),1)]
	if null in ring: return
	w.industry.tick(w)
	for b in ring:
		expect(Modules.port_matches(w,b).size()==2,"Closed ring of corners")
		expect(b.stats.mechanical_kw==0 and b.status.begins_with("No mechanical power"),"A shaft loop cannot power itself")
func direct_wheel_generator() -> void:
	var w:=fixture()
	var wheel:=place(w,"water_wheel",Vector2i(30,30))
	var generator:=place(w,"electric_turbine",Vector2i(33,30))
	if wheel==null or generator==null: return
	w.industry.tick(w)
	expect(near(generator.stats.electrical_kw,8) and wheel.status.contains("generators use 10.0 kW") and not wheel.status.contains("unconnected"),"A generator attached straight to a wheel still works")
func _init() -> void:
	port_layouts(); polarity(); corner_turns_both_ways(); tee_splits(); tee_merges(); cross_links_four_sides(); sourceless_loop(); direct_wheel_generator()
	for kind in Power.TRANSMISSIONS: expect(kind in preload("res://scripts/build_catalog.gd").grouped_buildings().production,"Build menu "+kind)
	print("SHAFT_NETWORK_TEST: %d checks, %d failures"%[checks,failures]); quit(1 if failures else 0)
