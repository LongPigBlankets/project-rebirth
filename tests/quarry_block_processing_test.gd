extends "res://tests/quarry_loadout_cycle_test.gd"

const Station="block_processing_station_g1"
const Waste="mine_waste_handling_g1"
const Process=preload("res://scripts/quarry_processing.gd")

func dock(world,a,out_id: String,kind: String,in_id: String,turn: int):
	var peer=building(kind,Vector2i.ZERO,turn)
	for p in Industry.ports(a):
		for input in Industry.ports(peer):
			if p.id==out_id and input.id==in_id:
				var tile: Vector2i=p.cell+p.direction-input.cell
				var error: String=world.placement_error(kind,tile,turn,-1,true)
				if not error.is_empty(): print(kind," at ",tile,": ",error)
				return world.place_building(kind,tile,turn,true)
	return null

func run() -> void:
	var menus=preload("res://scripts/build_catalog.gd").grouped_buildings()
	check(Station in menus.extraction,"Placeable in Extraction")
	for turn in range(4):
		var w:=WorldState.new()
		w.needs_enabled=false
		w.depot=Vector2i(5,5)
		var q=w.place_building(Cut.ID,Vector2i(43,41),turn,true)
		var d=dock(w,q,"face_out",Lift.DERRICK,"face_in",turn)
		var b=dock(w,d,"cradle_out",Station,"cradle_in",turn)
		var s=dock(w,b,"mixed_out",Sorter,"mixed_in",(turn+2)%4)
		check(s!=null,"Sorter fits beyond station")
		if s==null: continue
		w.industry.rebuild(w)
		check(w.industry.connected(w,b,"mixed_out")==s,"Connected mixed feed")
		var art=Factory.create(Station)
		var screen=Factory.create(Sorter)
		check(art!=null and screen!=null,"Imported station and sorter available")
		if art==null or screen==null: continue
		root.add_child(art)
		root.add_child(screen)
		art.position=b.world_position()
		screen.position=s.world_position()
		art.rotation.y=-turn*PI/2
		screen.rotation.y=-s.quarter_turns*PI/2
		check(art.get_node("Port_mixed_out").global_position.distance_to(screen.get_node("Port_mixed_in").global_position)<.001,"The discharge meets the sorter mouth")
		var mouth=art.get_node("Port_cradle_in").global_position
		var cradle_ports=Industry.ports(d)
		check(mouth.distance_to(cradle_ports[1].position)<.001,"Receiving bed matches cradle interface")
		art.free()
		screen.free()
		var y=dock(w,s,"primary_ore_out",LOADOUT,"bulk_in_3",s.quarter_turns)
		check(y!=null,"Primary outlet docks to loadout")
		if y==null: continue
		var tip=dock(w,s,"reject_out",Waste,"rock_reject_in",s.quarter_turns)
		check(tip!=null,"Dry waste inlet fits")
		if tip==null: continue
		y.enabled=false
		tip.enabled=false
		staff(w,q,10)
		staff(w,d,11)
		staff(w,b,12)
		advance(w,310)
		check(b.inventory_buffers.get(Yard.GOOD)==1 and int(b.stats.get("break_minutes",0))>0,"Actual quarry block on splitting bed")
		q.enabled=false
		d.enabled=false
		s.enabled=false
		b.enabled=false
		var elapsed=b.stats.break_minutes
		advance(w,5)
		check(b.stats.break_minutes==elapsed,"Stopped breaker holds block and progress")
		b.enabled=true
		advance(w,48)
		check(b.stats.mixed_feed=={"limestone":8000.0,"waste_rock":2000.0} and not s.stats.has("mixed_feed"),"Finished mixed batch waits at disabled sorter")
		var temp:=OS.get_environment("TMPDIR")
		var path:=(temp if not temp.is_empty() else OS.get_user_data_dir()).path_join("quarry-breaker-%d.json"%OS.get_process_id())
		check(w.save_to(path)==OK,"Save blocked mixed feed")
		w=WorldState.load_from(path)
		DirAccess.remove_absolute(path)
		q=w.get_building(q.id);d=w.get_building(d.id);b=w.get_building(b.id);s=w.get_building(s.id)
		s.enabled=true
		advance(w,10)
		check(s.stats.has("mixed_feed") and s.batches==0,"Unstaffed sorter holds one mixed batch")
		staff(w,s,13)
		advance(w,75)
		check(s.batches==1 and s.inventory_buffers=={"limestone":8000.0,"waste_rock":2000.0},"Sorter separates one mass-conserving batch, including after reload")
		y=w.get_building(y.id)
		y.enabled=true
		staff(w,y,14)
		advance(w,45)
		check(w.stock.get("limestone",0)==8000 and s.inventory_buffers=={"waste_rock":2000.0},"Primary collected while disconnected rejects wait")
		tip=w.get_building(tip.id)
		tip.enabled=true
		q.enabled=true;d.enabled=true
		advance(w,260)
		check(s.batches>=3 and tip.inventory_buffers.get("waste_rock",0)>=6000 and w.stock.get("limestone",0)>=24000,"Repeated loading, breaking, sorting and emptying both outlets")
		check(w.stock.get(Yard.GOOD,0)==0,"Processed blocks cannot also enter stock as whole blocks")
	print("Quarry breaker, sorter, two outlet routes, repeat production, blocked and saved transfers at four rotations: ",failures," failures")
	quit(1 if failures else 0)
