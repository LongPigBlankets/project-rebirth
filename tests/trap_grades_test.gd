extends SceneTree

var checks := 0
var failures := 0

func expect(ok: bool, label: String) -> void:
	checks+=1
	if not ok:
		failures+=1
		push_error(label)

func _init() -> void:
	var menu := preload("res://scripts/build_catalog.gd").grouped_buildings()
	expect(menu.defence.slice(0,2)==["trap","trap_g2"],"Both grades in Defence")
	for data in [["trap",2,3.0],["trap_g2",5,10.0]]:
		check_grade(data[0],data[1],data[2])
	var old := BuildingData.from_dict({"kind":"trap","name":"Trap","tile":[25,30],"stats":{"sprung":true}})
	expect(old.footprint()==Vector2i.ONE and old.stats.sprung,"Old trap retains state and one cell")
	expect(BuildingData.from_dict(old.to_dict()).footprint()==Vector2i.ONE,"Legacy size survives resave")
	print("TRAP_GRADES_TEST: %d checks, %d failures"%[checks,failures])
	quit(1 if failures else 0)

func check_grade(kind:String, tiles:int, size:float) -> void:
	var scene := load(Definitions.BUILDING_TYPES[kind].asset) as PackedScene
	expect(scene!=null,kind+" import")
	if scene==null: return
	var model := scene.instantiate()
	for suffix in ["near","medium","far"]:
		var pieces:=0
		for mesh in model.find_children("*_"+suffix,"MeshInstance3D",true,false):
			pieces+=1
			var box: AABB=mesh.get_aabb()
			var limit:=tiles*Definitions.TILE_SIZE*0.5+0.001
			expect(box.position.x>=-limit and box.end.x<=limit and box.position.z>=-limit and box.end.z<=limit,kind+" bounds "+suffix)
		expect(pieces==2,kind+" two parts "+suffix)
	if kind=="trap_g2":
		expect(model.find_children("Glow*","Node3D",false,false).size()==5,"Five glow anchors")
		var lights:MeshInstance3D=model.get_node("Lights/Lights_near")
		expect(lights.get_active_material(0).emission_enabled,"Emissive lights")
	model.free()
	var w:=WorldState.new()
	w.research.cheat_unlock_all=true
	for good in w.Construction.cost(kind): w.stock[good]=100
	for turn in 4:
		var tile:=Vector2i(20+turn*10,20)
		var b:=w.place_building(kind,tile,turn,turn!=0)
		expect(b!=null,kind+" placement "+str(turn))
		if b==null: continue
		expect(b.footprint()==Vector2i.ONE*tiles and Definitions.trap_width(b)==size,kind+" reservation")
		if turn==0:
			expect(b.under_construction and not w.usable_building(b),kind+" paid construction")
			for i in 2:
				var builder:=SettlerData.new()
				builder.id=w.next_id
				w.next_id+=1
				builder.position=Definitions.tile_center(b.work_tiles()[i])
				builder.job="Work"
				builder.work_tile=b.work_tiles()[i]
				builder.workplace_id=b.id
				w.settlers.append(builder)
			w.Construction.tick(w,b,w.Construction.duration(kind))
		expect(w.usable_building(b) and b.worker_capacity()==0,kind+" completed")
		expect(not w.placement_error("trap",tile+Vector2i.ONE*(tiles-1),0,-1,true).is_empty(),kind+" overlaps rejected")
		for i in tiles:
			for j in tiles: expect(w.walkable(tile+Vector2i(i,j)),kind+" walkable")
		var e:=SettlerData.new()
		e.id=w.next_id
		w.next_id+=1
		w.combat.enemies.append(e)
		e.position=b.world_position()+Vector3.RIGHT*(size*.5+.1)
		w.combat.step(w,1)
		expect(not b.stats.get("sprung",false),kind+" outside visible area")
		e.position=b.world_position()+Vector3.BACK*(size*.5-.1)
		w.combat.step(w,1)
		w.combat.step(w,1)
		expect(e.combat.hp==90 and b.stats.sprung,kind+" existing single use behaviour")
		w.combat.enemies.clear()
	var path:="res://test-results/"+kind+"_grades.json"
	DirAccess.make_dir_recursive_absolute("res://test-results")
	expect(w.save_to(path)==OK,"save")
	var saved:=WorldState.load_from(path)
	expect(saved!=null and saved.buildings.size()==4,kind+" restore")
	if not saved or saved.buildings.size()!=4: return
	for b in saved.buildings:
		expect(b.stats.sprung and b.footprint()==Vector2i.ONE*tiles,kind+" saved state and size")
	var session:=SimulationSession.new(saved)
	var first:=saved.buildings[0]
	expect(session.submit("rearm_trap",{"building":first.id}).ok and not first.stats.sprung,kind+" reset via inspector command")
