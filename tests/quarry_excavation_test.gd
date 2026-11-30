extends "res://tests/pit_sorter_connection_test.gd"

const Cut=preload("res://scripts/quarry_excavation.gd")
const Lift=preload("res://scripts/quarry_lift.gd")

func run() -> void:
	for hill in [false,true]:
		var w:=WorldState.new()
		w.needs_enabled=false
		var anchor:=Vector2i(37,37)
		if hill:
			for x in range(35,45):
				for dz in range(-2,2):
					w.terrain_heights[Vector2i(x,anchor.y+dz)]=(2-dz)*.5
		w.rebuild_navigation()
		var q=w.place_building(Cut.ID,anchor,0,true)
		check(q!=null,"Place on natural ground")
		if q==null: continue
		var d=w.place_building(Lift.DERRICK,anchor+Vector2i(1,3),0,true)
		check(d!=null,"Place derrick on level toe")
		if d==null: continue
		var point:=Cut.point(q,Lift.FACE_CENTRE)
		var natural:float=w.Elevation.height_at(w.terrain_heights,point)
		check(is_equal_approx(w.walking_surface_height(point),natural),"Zero ground displacement at placement")
		var operator:=SettlerData.new()
		operator.id=1
		operator.position=Definitions.tile_center(d.work_tiles()[0])
		w.settlers.append(operator)
		check(w.assign(operator,"Work",d.id),"Staff derrick first")
		w.advance(Definitions.TICK)
		check(d.status=="Waiting for quarry excavation" and not q.stats.has("block_taken"),"Winch cannot take an unexposed block")
		var digger:=SettlerData.new()
		digger.id=2
		digger.position=Definitions.tile_center(q.work_tiles()[0])
		w.settlers.append(digger)
		check(w.assign(digger,"Work",q.id),"Assign quarry worker")
		for i in range(120): w.advance(Definitions.TICK)
		var halfway:=w.walking_surface_height(point)
		check(halfway<natural and Cut.stage(q)==12,"Physical cut halfway through the shift")
		q.enabled=false
		w.advance(Definitions.TICK)
		check(q.stats.excavation_minutes==120,"Paused site holds cut")
		const SAVE:="/tmp/rebirth-quarry-excavation-roundtrip.json"
		check(w.save_to(SAVE)==OK,"Save excavation")
		var loaded:=WorldState.load_from(SAVE)
		if loaded==null:
			check(false,"Load excavation")
			continue
		w=loaded
		q=w.get_building(q.id)
		d=w.get_building(d.id)
		check(q.stats.excavation_minutes==120 and is_equal_approx(w.walking_surface_height(point),halfway),"Partial cut survives world reload")
		q.enabled=true
		for i in range(121): w.advance(Definitions.TICK)
		var floor_y:=Cut.datum(w.terrain_heights,q)-float(q.stats.cut_depth_m)
		check(is_equal_approx(w.walking_surface_height(point),floor_y) and floor_y<halfway,"Final working floor is at design depth")
		check(is_equal_approx(float(d.stats.pick_depth_m),float(q.stats.cut_depth_m)) and d.stats.face_source_id==q.id,"Derrick picks from the excavated floor")
		var legacy:=BuildingData.new()
		legacy.kind=Cut.ID
		check(Cut.ready(BuildingData.from_dict(legacy.to_dict())),"Legacy face stays open")
	print("Flat and hillside quarry excavation, staff, save/load and pickup: ",failures," failures")
	quit(1 if failures else 0)
